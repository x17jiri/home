"""Geometry-based heat-pump noise sensitivity study, independent of issued PDFs.

Run with .venv-pdf/bin/python heating_noise_paths.py. No IFC regeneration.
Uses image sources, an opaque-house approximation, ISO 9613-2:2024 edge
attenuation and energetic addition. This is a documented engineering estimate,
not a complete implementation or certified acoustic assessment of that standard.
"""
from __future__ import annotations

from dataclasses import dataclass
import argparse
from hashlib import sha256
from heapq import heappop, heappush
from itertools import product
from functools import lru_cache
import json
from math import cos, exp, hypot, log10, pi, radians, sin, sqrt
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box, shape
from shapely.ops import nearest_points, transform

from heating_equipment import HP_SOUND_POWER_DB, HP_REDUCED_SOUND_POWER_DB

ROOT = Path(__file__).resolve().parent
BANDS = np.array([125., 250., 500., 1000., 2000., 4000., 8000.])
A_WEIGHT = np.array([-16.1, -8.6, -3.2, 0., 1.2, 1., -1.1])
STANDARD_URL = ('https://gat04-live-1517c8a4486c41609369c68f30c8-aa81074.divio-media.org/'
    'filer_public/99/e7/99e73316-d797-4ed4-bc7f-60d0114e8c9f/'
    'cd843_british_standard_iso_9613-2_2024_acoustics__attenuation_of_sound_during_propagation_outdoors_part_2_engineering_method_for_the_prediction_of_sound_pressure_levels_outdoors_bsi.pdf')


def dbsum(values):
    values = np.asarray(values, float)
    return float(10*np.log10(np.power(10., values/10).sum()))


@dataclass
class Obstacle:
    name: str
    footprint: Polygon
    top: float
    bottom: float = 410.


@dataclass(eq=False)
class Face:
    name: str
    owner: str
    a: np.ndarray
    b: np.ndarray
    bottom: float
    top: float
    normal: np.ndarray  # Outward normal, plan view.
    energy_reflection: float = .9

    def mirror(self, p):
        q = np.array(p, float)
        q[:2] -= 2*np.dot(q[:2]-self.a, self.normal)*self.normal
        return q

    def hit(self, a, b):
        a, b = np.asarray(a), np.asarray(b)
        den = np.dot(b[:2]-a[:2], self.normal)
        if abs(den) < 1e-10:
            return None
        t = np.dot(self.a-a[:2], self.normal)/den
        if not 1e-8 < t < 1-1e-8:
            return None
        q = a+t*(b-a)
        u = np.dot(q[:2]-self.a, self.b-self.a)/np.dot(self.b-self.a,self.b-self.a)
        if not -1e-8 <= u <= 1+1e-8 or not self.bottom <= q[2] <= self.top:
            return None
        return q

    def front(self, p):
        return np.dot(np.asarray(p)[:2]-self.a, self.normal) >= -1e-7


def blocked(a, b, obstacles):
    """Segment/prism intersection; boundary touches at diffraction edges are allowed."""
    a,b = np.asarray(a,float),np.asarray(b,float)
    delta=b[:2]-a[:2]
    if np.dot(delta,delta)<1e-16:
        return False
    line=LineString([a[:2],b[:2]])
    for obj in obstacles:
        cut=line.intersection(obj.footprint.buffer(-1e-6))
        pieces=list(cut.geoms) if hasattr(cut,'geoms') else [cut]
        for piece in pieces:
            if piece.is_empty or piece.geom_type!='LineString':
                continue
            coords=np.asarray(piece.coords)
            t=((coords-a[:2])@delta)/np.dot(delta,delta)
            zs=a[2]+t*(b[2]-a[2])
            if min(zs)<obj.top-1e-7 and max(zs)>obj.bottom+1e-7:
                return True
    return False


def path_length(points):
    return sum(float(np.linalg.norm(b-a)) for a,b in zip(points,points[1:]))


def path_parameters(points):
    direct=float(np.linalg.norm(points[-1]-points[0]))
    lengths=[float(np.linalg.norm(b-a)) for a,b in zip(points,points[1:])]
    return dict(direct_m=direct,length_m=sum(lengths),excess_m=max(0.,sum(lengths)-direct),
                first_m=lengths[0],last_m=lengths[-1],between_m=sum(lengths[1:-1]))


def edge_attenuation(points, frequencies, lateral=False):
    """ISO 9613-2:2024 eqs18–21. C2=20; lateral Kmet=1.

    The 20dB cap is deliberately applied to all routes, including multiple
    diffraction (whose top-edge standard limit is25dB), reducing claimed benefit.
    """
    p=path_parameters(points)
    lam=340/np.asarray(frequencies,float)
    e=p['between_m']
    c3=np.ones_like(lam) if e<1e-8 else (1+(5*lam/e)**2)/(1/3+(5*lam/e)**2)
    z=p['excess_m'];zmin=-2*lam/(20*c3)
    k=np.ones_like(lam) if lateral else np.exp(-np.sqrt(
        (max(p['first_m'],p['last_m'])+e)*min(p['first_m'],p['last_m'])*p['direct_m']
        /(2*(z-zmin)))/2000)
    return np.minimum(20.,10*np.log10(1+(2+20/lam*c3*z)*k))


def top_path(s,r,obstacles):
    s,r=np.asarray(s,float),np.asarray(r,float)
    delta=r[:2]-s[:2];dh=float(np.linalg.norm(delta))
    if dh<1e-8:
        return None
    line=LineString([s[:2],r[:2]])
    profile=[(0.,s[2]),(dh,r[2])]
    for obj in obstacles:
        cut=line.intersection(obj.footprint)
        pieces=list(cut.geoms) if hasattr(cut,'geoms') else [cut]
        for piece in pieces:
            if piece.is_empty or piece.geom_type!='LineString':continue
            for xy in (piece.coords[0],piece.coords[-1]):
                t=float(np.dot(np.array(xy)-s[:2],delta)/dh)
                if 1e-7<t<dh-1e-7:profile.append((t,obj.top))
    unique={}
    for x,z in profile:unique[x]=max(unique.get(x,-1e20),z)
    hull=[]
    for p in sorted(unique.items()):
        while len(hull)>1:
            a,b=hull[-2:]
            cross=(b[0]-a[0])*(p[1]-b[1])-(b[1]-a[1])*(p[0]-b[0])
            if cross < -1e-9:break
            hull.pop()
        hull.append(p)
    pts=[np.array([*(s[:2]+delta*x/dh),z]) for x,z in hull]
    if len(pts)<3 or any(blocked(a,b,obstacles)for a,b in zip(pts,pts[1:])):return None
    return pts


def lateral_path(s,r,obstacles,side):
    s,r=np.asarray(s,float),np.asarray(r,float)
    delta=r[:2]-s[:2];den=np.dot(delta,delta)
    if den<1e-12:return None
    nodes=[s,r]
    for obj in obstacles:
        for xy in list(obj.footprint.exterior.coords)[:-1]:
            v=np.asarray(xy)-s[:2]
            cross=delta[0]*v[1]-delta[1]*v[0]
            if side*cross < -1e-7:continue
            z=s[2]+np.dot(v,delta)/den*(r[2]-s[2])
            nodes.append(np.array([*xy,z]))
    edges={i:[] for i in range(len(nodes))}
    for i in range(len(nodes)):
        for j in range(i):
            if not blocked(nodes[i],nodes[j],obstacles):
                d=float(np.linalg.norm(nodes[i]-nodes[j]))
                edges[i].append((j,d));edges[j].append((i,d))
    heap=[(0.,0,(0,))];best={0:0.}
    while heap:
        length,i,path=heappop(heap)
        if length>best.get(i,float('inf'))+1e-10:continue
        if i==1:
            pts=[nodes[j]for j in path]
            return pts if len(pts)>2 else None
        for j,d in edges[i]:
            nd=length+d
            if nd<best.get(j,float('inf'))-1e-10:
                best[j]=nd;heappush(heap,(nd,j,(*path,j)))
    return None


def transfer(s,r,obstacles,frequencies):
    """Gain relative to sound power, hard-ground half-space; no blanket wall gain."""
    direct=float(np.linalg.norm(np.asarray(r)-s))
    spreading=1/(2*pi*direct**2)
    if not blocked(s,r,obstacles):
        return np.full(len(frequencies),spreading),[dict(kind='direct',points=[s,r],**path_parameters([s,r]))]
    rays=[];energies=[]
    for kind,pts in [('top',top_path(s,r,obstacles)),
                     ('side+',lateral_path(s,r,obstacles,1)),
                     ('side-',lateral_path(s,r,obstacles,-1))]:
        if pts is None:continue
        # Ignore diffraction benefits if the whole obstacle projection is smaller
        # than the wavelength; the resulting low-frequency estimate is unshielded.
        att=edge_attenuation(pts,frequencies,lateral=kind!='top')
        energies.append(10**(-att/10))
        rays.append(dict(kind=kind,points=pts,attenuation_db=att.tolist(),**path_parameters(pts)))
    if not energies:
        raise ValueError('Blocked ray without a valid over-top or lateral route')
    insertion=np.minimum(1.,np.sum(energies,axis=0))
    delta=np.asarray(r)[:2]-s[:2];normal=np.array([-delta[1],delta[0]])/np.linalg.norm(delta)
    projected=[]
    for obj in obstacles:
        if blocked(s,r,[obj]):
            projected.extend(np.asarray(obj.footprint.exterior.coords)@normal)
    width=max(projected)-min(projected)
    insertion=np.where(340/np.asarray(frequencies)>=width,1.,insertion)
    return spreading*insertion,rays


def reflection_path(s,r,faces,obstacles):
    images=[np.asarray(s,float)]
    for f in faces:images.append(f.mirror(images[-1]))
    current=np.asarray(r,float);hits=[]
    for i in range(len(faces)-1,-1,-1):
        q=faces[i].hit(images[i+1],current)
        if q is None:return None
        hits.append(q);current=q
    pts=[np.asarray(s,float),*reversed(hits),np.asarray(r,float)]
    for i,f in enumerate(faces):
        if not f.front(pts[i]) or not f.front(pts[i+2]):return None
    if any(blocked(a,b,obstacles)for a,b in zip(pts,pts[1:])):return None
    return pts


@lru_cache(maxsize=32)
def image_sequences(source,faces,max_order):
    """Precompute alternating-object image sources; reuse across receiver grids."""
    source=np.array(source)
    found=[]
    def extend(seq,images):
        if seq:found.append((seq,images))
        if len(seq)==max_order:return
        for face in faces:
            if not seq and not face.front(source):continue
            if seq and face.owner==seq[-1].owner:continue
            extend((*seq,face),(*images,face.mirror(images[-1])))
    extend((),(source,))
    return found


def reflected_paths(s,r,faces,obstacles,max_order=4):
    result=[]
    for seq,images in image_sequences(tuple(s),tuple(faces),max_order):
        if not seq[-1].front(r):continue
        current=np.asarray(r,float);hits=[]
        for i in range(len(seq)-1,-1,-1):
            q=seq[i].hit(images[i+1],current)
            if q is None:break
            hits.append(q);current=q
        else:
            pts=[np.asarray(s),*reversed(hits),np.asarray(r)]
            if any(not f.front(pts[i])or not f.front(pts[i+2])for i,f in enumerate(seq)):continue
            if any(blocked(a,b,obstacles)for a,b in zip(pts,pts[1:])):continue
            result.append(dict(kind='reflection',faces=[f.name for f in seq],points=pts,
                length_m=path_length(pts),reflection_gain=float(np.prod([f.energy_reflection for f in seq]))))
    return result


def faces_for(obj):
    coords=list(obj.footprint.exterior.coords)
    result=[]
    for i,(a,b) in enumerate(zip(coords,coords[1:])):
        a,b=np.array(a),np.array(b);d=b-a;n=np.array([d[1],-d[0]])/np.linalg.norm(d)
        if obj.footprint.contains(Point((a+b)/2+n*.01)):n=-n
        result.append(Face(f'{obj.name}:{i}',obj.name,a,b,obj.bottom,obj.top,n))
    return result


def calculate_receiver(s,r,obstacles,faces,frequencies=BANDS):
    gains,rays=transfer(s,r,obstacles,frequencies)
    refs=reflected_paths(s,r,faces,obstacles)
    for row in refs:
        gains += row['reflection_gain']/(2*pi*row['length_m']**2)
    # One stone-wall reflection followed by diffraction around/over the house.
    # Valid unfolded paths must first meet the finite reflecting face, and all
    # physical legs must avoid opaque objects; no invisible mirror source is counted.
    combined=[]
    if blocked(s,r,obstacles):
        for face in faces:
            if not face.owner.startswith('stone') or not face.front(s) or not face.front(r):continue
            image=face.mirror(s)
            other=[o for o in obstacles if o.name!=face.owner]
            if not blocked(image,r,other):continue  # Already counted as specular, or face misses.
            _,candidates=transfer(image,r,other,frequencies)
            terms=[]
            for row in candidates:
                pts=row['points'];q=face.hit(pts[0],pts[1])
                if q is None:continue
                physical=[s,q,*pts[1:]]
                if not face.front(pts[1]) or any(blocked(a,b,obstacles)for a,b in zip(physical,physical[1:])):continue
                terms.append(10**(-np.array(row['attenuation_db'])/10))
                combined.append(dict(kind='reflection+diffraction',faces=[face.name],points=physical,
                    length_m=path_length(physical),attenuation_db=row['attenuation_db']))
            if terms:
                gains += face.energy_reflection*np.minimum(1.,np.sum(terms,axis=0))/(2*pi*np.linalg.norm(np.asarray(r)-image)**2)
    return gains,rays+refs+combined


def manufacturer_spectra():
    """Digitise the shared LG octave plot, PDF p43, and normalise to60/58dBA.

    Vector points, not a fitted spectrum. Shared plot is NOT a model-specific
    certified band table; retain a separate spectrum-independent band envelope.
    """
    import fitz
    pdf=ROOT/'manufacturer_data/lg/split-databook-2022.pdf'
    p=fitz.open(pdf)[42];drawings=p.get_drawings()
    rated=drawings[86]['items']
    points=[rated[0][1],*[line[2]for line in rated]]
    assert len(points)==7 and abs(points[0].x-248.842)<.01
    quiet=[(drawings[j]['rect'].y0+drawings[j]['rect'].y1)/2 for j in range(106,113)]
    def levels(ys,total):
        raw=10+(636.1509-np.array(ys))*110/(636.1509-406.099)
        weighted=raw+A_WEIGHT
        norm=total-dbsum(weighted)
        return dict(unweighted_plot_db=raw.tolist(),weighted_db=(weighted+norm).tolist(),normalisation_db=norm)
    return dict(frequencies_hz=BANDS.tolist(),rated=levels([p.y for p in points],60),
                quiet=levels(quiet,58),pdf_page=43,pdf_sha256=sha256(pdf.read_bytes()).hexdigest())


def load_geometry():
    import ifcopenshell,ifcopenshell.geom
    from cadastral_situation import layer_features
    from roof_frame_3d import HouseInputs
    from survey_points import (HOUSE_PLACEMENT,SurveyAxes,named_survey_groups,
        neighbour_window_point,read_survey_groups,read_survey_points)
    h=HouseInputs(ROOT/'house2.py');g=h.get;w,d=g('HOUSE_WIDTH'),g('HOUSE_DEPTH')
    groups=named_survey_groups(read_survey_groups(ROOT/'points.txt'))
    axes=SurveyAxes.from_polylines(groups['street'],groups['neighbour'])
    cx,cy=axes.to_local(*HOUSE_PLACEMENT.center)
    a=radians(HOUSE_PLACEMENT.angle_degrees);c,t=cos(a),sin(a)
    def local(sy,sx):
        u,v=axes.frame.to_local(sy,sx);u-=cx;v-=cy
        return(c*u+t*v+w/2,-t*u+c*v+d/2)
    def xy(x,y,z=None):return local(-x,-y)
    datum=g('GROUND_FINISHED_FLOOR_ELEVATION')-g('GROUND_FLOOR_THICKNESS')
    model=ifcopenshell.open(str(ROOT/'house2.ifc'))
    settings=ifcopenshell.geom.settings();settings.set(settings.USE_WORLD_COORDS,True)
    bounds={}
    for e in [*model.by_type('IfcFurniture'),*model.by_type('IfcWindow')]:
        name=''.join((e.Name or '').lower().split())
        key='pump' if name=='tepelnéčerpadlo' else 'window' if e.Name=='Pokoj 3 window' else None
        if key:
            geometry=ifcopenshell.geom.create_shape(settings,e)
            p=np.array(geometry.geometry.verts).reshape(-1,3);p[:,2]+=datum
            bounds[key]=(p.min(0),p.max(0))
    s=sum(bounds['pump'])/2
    # The masonry core is smaller/lower than the real façade/roof: less screening credit.
    house=Obstacle('house',box(0,0,w,d),datum+g('ROOF_EAVE_CUT_Z'))
    # Reflect on the finished basement façade, not on the smaller masonry core.
    # Upper-storey façade steps are omitted (about50mm): record this approximation.
    offset=(g('BASEMENT_WALL_THICKNESS')-g('BWT'))/2+g('EXTERIOR_XPS_INSULATION_THICKNESS')+g('FACADE_THICKNESS')
    house_reflector=Obstacle('house',box(-offset,-offset,w+offset,d+offset),house.top)
    # Drawing-only stone wall: location/extent/height are assumptions from elevations.
    # Height is swept later; do not pretend its projected outline is a surveyed3D mesh.
    east=g('STREET_STONE_WALL_DISTANCE')
    stone=Obstacle('stone-east',box(-east-g('STREET_STONE_WALL_WIDTH'),-2.21,-east,d+2.21),
                   g('STREET_STONE_WALL_TOP_ELEVATION'))
    root=ROOT/'katastr/679453'
    ids={str(r['ID_2']):r['TEXT_KM'] for r,_ in layer_features(root,'PARCELY_KN_DEF') if r['TEXT_KM']in('102','107')}
    parcels={ids[str(r['ID_2'])]:shape(k.__geo_interface__)for r,k in layer_features(root,'PARCELY_KN_P')if str(r['ID_2'])in ids}
    buildings=[shape(k.__geo_interface__)for _,k in layer_features(root,'BUDOVY_P')]
    sy,sx=axes.frame.to_survey(cx+c*(s[0]-w/2)-t*(s[1]-d/2),cy+t*(s[0]-w/2)+c*(s[1]-d/2))
    source_map=Point(-sy,-sx)
    neighbours={n:transform(xy,min((b for b in buildings if b.intersection(p).area>1),key=source_map.distance))for n,p in parcels.items()}
    survey={p.number:p for p in read_survey_points(ROOT/'points.txt')}
    # Use the same window reference as the shading assessment. Survey point60
    # is a nearby sill measurement, about0.57m away in plan, not that reference.
    p=neighbour_window_point(axes);window=np.array([*local(p.y,p.x),p.z])
    return dict(source=s,bounds=bounds,house=house,house_reflector=house_reflector,stone=stone,neighbours=neighbours,
        known_window_sill=window,datum_bpv=datum,
        terrain=dict(width=w,depth=d,
            street_east=g('TERRAIN_STREET_EAST_ELEVATION'),street_west=g('TERRAIN_STREET_WEST_ELEVATION'),
            garden_east=g('TERRAIN_GARDEN_EAST_ELEVATION'),garden_west=g('TERRAIN_GARDEN_WEST_ELEVATION')),
        receiver_height_ranges={'102':[survey['94'].z+.5,survey['94'].z+9.],
                                '107':[survey['13'].z+.5,422.87]})


def terrain_elevation(terrain,x,y):
    """Bilinear corner-level interpolation; outside footprint use nearest edge.

    This extends the drawing's near-house terrain sideways, not a surveyed TIN.
    """
    u=np.clip(x/terrain['width'],0,1);v=np.clip(y/terrain['depth'],0,1)
    street=(1-u)*terrain['street_east']+u*terrain['street_west']
    garden=(1-u)*terrain['garden_east']+u*terrain['garden_west']
    return float((1-v)*street+v*garden)


def relocate_source(geometry,x,y,clearance=.1,bottom_bpv=None):
    if clearance<0:raise ValueError('Ground clearance must be nonnegative')
    if geometry['house'].footprint.contains(Point(x,y)):
        raise ValueError('Experimental source lies inside the house')
    low,high=geometry['bounds']['pump']
    size=high-low
    ground=terrain_elevation(geometry['terrain'],x,y)
    bottom=ground+clearance if bottom_bpv is None else float(bottom_bpv)
    source=np.array([x,y,bottom+size[2]/2])
    geometry['bounds']['pump']=(source-size/2,source+size/2)
    geometry['source']=source
    return dict(experimental=True,center_xy_m=[x,y],estimated_ground_bpv=ground,
        bottom_bpv=bottom,center_bpv=float(source[2]),bottom_clearance_at_center_m=bottom-ground,
        orientation='Unchanged casing orientation; isotropic source, no manufacturer polar directivity',
        terrain_basis='Corner-level interpolation along nearest house edge, extended sideways; not a new survey')


def scalar_levels(gain,spectra):
    return dict(rated_db=dbsum(np.array(spectra['rated']['weighted_db'])+10*np.log10(gain)),
        quiet_db=dbsum(np.array(spectra['quiet']['weighted_db'])+10*np.log10(gain)),
        worst_band_envelope_db=60+float(10*np.log10(max(gain))))


def incident_faces(faces):
    """For our street window exclude only its receiving façade's reflection.

    Other house faces can participate in real paths, e.g. east façade → stone
    wall → street window when the source is moved to the east side.
    """
    return [f for f in faces if not(f.owner=='house' and np.allclose(f.normal,[0,-1]))]


def receiver_grid(building,heights,spacing=2.):
    ring=building.buffer(2.,quad_segs=8).exterior
    for distance in np.linspace(0,ring.length,int(ring.length/spacing)+1):
        p=ring.interpolate(distance)
        for z in np.arange(heights[0],heights[1]+.001,.75):
            yield np.array([p.x,p.y,z])


def run(x=None,y=None,bottom_clearance=.1,bottom_bpv=None):
    geometry=load_geometry()
    placement=(dict(experimental=False) if x is None else
        relocate_source(geometry,x,y,bottom_clearance,bottom_bpv))
    s=geometry['source'];spectra=manufacturer_spectra()
    scenarios={}
    for wall_top in [None,417.8,418.0,418.8]:
        obstacles=[geometry['house']]
        if wall_top is not None:
            base=geometry['stone'];obstacles.append(Obstacle(base.name,base.footprint,wall_top))
        faces=faces_for(geometry['house_reflector'])+[f for o in obstacles if o.name!='house' for f in faces_for(o)]
        label='house_only' if wall_top is None else f'stone_top_{wall_top:.1f}'
        results={}
        for parcel,building in geometry['neighbours'].items():
            best=None
            for r in receiver_grid(building,geometry['receiver_height_ranges'][parcel]):
                gain,paths=calculate_receiver(s,r,obstacles,faces)
                levels=scalar_levels(gain,spectra)
                if best is None or levels['rated_db']>best['rated_db']:
                    best=dict(**levels,receiver_bpv=r.tolist(),distance_m=float(np.linalg.norm(r-s)),
                        paths=paths,band_transfer_db=(10*np.log10(gain)).tolist())
            # Refine the controlling coarse location; keep the global coarse scan.
            ring=building.buffer(2.,quad_segs=8).exterior
            initial=np.array(best['receiver_bpv']);d0=ring.project(Point(initial[:2]))
            zmin,zmax=geometry['receiver_height_ranges'][parcel]
            for along in np.linspace(d0-2.5,d0+2.5,21):
                p=ring.interpolate(along%ring.length)
                for z in np.linspace(max(zmin,initial[2]-.75),min(zmax,initial[2]+.75),11):
                    r=np.array([p.x,p.y,z]);gain,paths=calculate_receiver(s,r,obstacles,faces)
                    levels=scalar_levels(gain,spectra)
                    if levels['rated_db']>best['rated_db']:
                        best=dict(**levels,receiver_bpv=r.tolist(),distance_m=float(np.linalg.norm(r-s)),
                            paths=paths,band_transfer_db=(10*np.log10(gain)).tolist())
            results[parcel]=best
        # Shared shading-window reference: closest cadastral segment supplies normal.
        window=geometry['known_window_sill'];building=geometry['neighbours']['107']
        border=nearest_points(Point(window[:2]),building.boundary)[1]
        toward=np.asarray(border.coords[0])-np.array(building.representative_point().coords[0])
        # Determine local façade normal using its closest straight segment.
        coords=list(building.exterior.coords)
        a,b=min(zip(coords,coords[1:]),key=lambda ab:LineString(ab).distance(border))
        delta=np.array(b)-a;normal=np.array([delta[1],-delta[0]])/np.linalg.norm(delta)
        if building.contains(Point(np.array(border.coords[0])+normal*.01)):normal=-normal
        xy=np.array(border.coords[0])+2*normal
        known=[]
        for z in np.linspace(window[2],window[2]+1.5,7):
            r=np.array([*xy,z]);gain,paths=calculate_receiver(s,r,obstacles,faces)
            known.append(dict(**scalar_levels(gain,spectra),receiver_bpv=r.tolist(),paths=paths))
        results['known_window_107']=max(known,key=lambda x:x['rated_db'])
        own=[]
        low,high=geometry['bounds']['window']
        # Incident sound on the exterior glazing: exclude reflection from the
        # receiving house façade itself, and do not place a receiver in the wall.
        for x in np.linspace(low[0],high[0],5):
            for z in np.linspace(low[2],high[2],4):
                r=np.array([x,min(-.001,low[1]-.001),z])
                gain,paths=calculate_receiver(s,r,obstacles,incident_faces(faces))
                own.append(dict(**scalar_levels(gain,spectra),receiver_bpv=r.tolist(),paths=paths))
        results['own_window']=max(own,key=lambda x:x['rated_db'])
        scenarios[label]=results
        print('Scenario',label,{p:round(x['rated_db'],2)for p,x in results.items()},flush=True)
    # Source-location sensitivity: full acoustic power at each casing corner is
    # deliberately an envelope, NOT nine simultaneous coherent full-power sources.
    obstacles=[geometry['house'],geometry['stone']]
    faces=faces_for(geometry['house_reflector'])+faces_for(geometry['stone'])
    lo,hi=geometry['bounds']['pump'];corners=[np.array(p)for p in product(*zip(lo,hi))]
    sensitivity={}
    for key,row in scenarios['stone_top_418.0'].items():
        r=np.array(row['receiver_bpv']);variants=[]
        for source in [s,*corners]:
            gain,paths=calculate_receiver(source,r,obstacles,incident_faces(faces) if key=='own_window' else faces)
            variants.append(dict(**scalar_levels(gain,spectra),source_bpv=source.tolist(),paths=paths))
        sensitivity[key]=max(variants,key=lambda v:v['rated_db'])
    return dict(source_bpv=s.tolist(),house_bounds=geometry['house'].footprint.bounds,
        placement=placement,
        house_top_bpv=geometry['house'].top,stone_bounds=geometry['stone'].footprint.bounds,
        house_reflector_bounds=geometry['house_reflector'].footprint.bounds,
        receiver_height_ranges=geometry['receiver_height_ranges'],spectra=spectra,
        scenarios=scenarios,source_location_sensitivity=sensitivity,
        input_sha256={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()for p in
            [ROOT/'house2.py',ROOT/'house2.ifc',ROOT/'points.txt',Path(__file__)]},
        limitations=['Shared manufacturer plot digitised and normalised, not a certified octave table.',
            'Finite reflections use geometric visibility; no Fresnel-size rejection, conservatively retaining small reflectors.',
            'Specular reflections to order4; also one stone reflection followed by house diffraction.',
            'Not all possible reflection/diffraction sequences or higher orders included.',
            'Hard-ground half-space, no favourable atmospheric absorption or vegetation attenuation.',
            'Opaque rectangular house core capped at lowest eave; roof ridge and overhang shielding omitted.',
            'House reflection planes follow finished basement façade; upper50mm façade steps omitted.',
            'Stone geometry is an elevation-derived scenario, not surveyed3D geometry; constant heights swept.',
            'Receiver grid2m/0.75m; controlling location refined to0.25m/0.15m; not a window inventory.',
            'Rated60/quiet58 are operating-point inputs, not verified all-weather maxima.',
            'Separate +3dB source margin is displayed as sensitivity only.'])


def serial(value):
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    raise TypeError(type(value))


def report(r,stem='heating_noise_paths'):
    labels={'102':'Levý RD, parcela102','107':'Pravý RD, parcela107',
            'known_window_107':'Okno pravého souseda z posouzení stínění, před fasádou',
            'own_window':'Vlastní okno pokoje0.03, maximum po ploše'}
    lines=['# Tepelné čerpadlo – prostorová kontrola šíření hluku','',
        '**Pracovní výpočet, 8. 12. 2026.** Není náhradou autorizovaného akustického posouzení. '
        'Vydané profesní zprávy tento průzkumný výpočet automaticky nepřebírají.','',
        'Výpočet používá rozměry LG z IFC, níže uvedenou polohu, katastrální obrysy sousedních domů a geometrii '
        'domu. Zdroj je nejprve bod ve středu skříně; samostatná kontrola přemisťuje celý '
        'akustický výkon do jednotlivých rohů skříně. Nejde o současný součet devíti zdrojů.',
        f"Střed zdroje: {r['source_bpv'][2]:.3f} m Bpv. Opaque jádro domu je ukončeno konzervativně "
        f"ve výšce {r['house_top_bpv']:.3f} m Bpv; vyšší střešní části nepřidávají útlum.",
        'Kontrolní body leží2 m před obrysem všech fasád v rozteči přibližně2 m; výšky se mění '
        'po0,75 m od známé základny+0,5 m k předpokládanému hřebeni. Rozhodující místo se zpřesní na0,25 m podél fasády a přibližně0,15 m výškově. Výsledkem je maximum '
        'této sítě, nikoli odhad přesné polohy všech oken. Samostatně se kontroluje skutečný '
        'okno z posouzení stínění s referenční výškou417,60 m Bpv a rozsah do1,5 m nad ní.','',
        '## Výsledek podle předpokladu kamenné stěny','',
        '| Místo | Jen dům | Stěna417,8 m Bpv | Stěna418,0 m Bpv | Stěna418,8 m Bpv |',
        '|---|---:|---:|---:|---:|']
    for key,label in labels.items():
        vals=[r['scenarios'][s][key]['rated_db']for s in ['house_only','stone_top_417.8','stone_top_418.0','stone_top_418.8']]
        lines.append('| '+label+' | '+' | '.join(f'{v:.1f}'for v in vals)+' |')
    lines+=['','Vše v dB(A), jmenovitý LWA60. Tichý režim se počítá samostatným tvarem spektra '
        'normalizovaným na58 dB(A). Výšky kamenné stěny jsou varianty, nikoli geodetické potvrzení.',
        '', '## Návrhová citlivost zdroje a spektra','',
        '| Místo | Střed skříně, normální | Střed skříně, tichý | Rohy skříně v rozhodujícím bodě | Rohy v rozhodujícím bodě +3 dB rezerva |',
        '|---|---:|---:|---:|---:|']
    for key,label in labels.items():
        v=r['scenarios']['stone_top_418.0'][key];q=r['source_location_sensitivity'][key]
        lines.append(f"| {label} | {v['rated_db']:.1f} | {v['quiet_db']:.1f} | {q['rated_db']:.1f} | {q['rated_db']+3:.1f} |")
    lines+=['','Rezerva+3 dB je samostatná zvolená citlivost, nikoli normová automatická přirážka '
        'k výrobnímu údaji. Přesun celého výkonu do rohu je další prostorová citlivost; '
        'nekombinuje se s dělením zdroje na více současných výkonově plných bodů. '
        'Krajní polohy jsou ověřeny v bodech rozhodujících pro střed skříně; '
        'nejde o novou globální optimalizaci sítě pro každý roh.','',
        '## Spektrum a výpočetní metoda','',
        'Tvar spektra byl odečten z vektorového společného grafu LG na straně43 databooku2022 '
        'a upraven pouze společným posunem na celkových60/58 dB(A). Graf uvádí pásma125–8000 Hz; '
        'nižší pásma a individuální provozní charakteristika konkrétního výrobku nejsou doloženy. '
        'Samostatná pásmová obálka níže alokuje veškerý A-vážený výkon60 dB(A) vždy do jediného '
        'pásma; přes pásma se tato hypotetická maxima nesčítají.','',
        '| Místo, varianta stěny418,0 | Výpočet společným spektrem | Nejhorší pásmo125–8000, celý výkon v jednom pásmu |',
        '|---|---:|---:|']
    for key,label in labels.items():
        v=r['scenarios']['stone_top_418.0'][key]
        lines.append(f"| {label} | {v['rated_db']:.1f} | {v['worst_band_envelope_db']:.1f} |")
    lines+=['','Pásmová obálka je zde pro bod rozhodující ve výpočtu společným spektrem; '
        'nejde o globální optimalizaci obálky ve všech bodech sítě.','',
        'Použito geometrické šíření do poloprostoru (odraz země již zahrnut), bez univerzální '
        'přirážky za stěnu. Viditelné konečné stěny se řeší zrcadlovými zdroji do čtvrtého řádu '
        's energetickou odrazivostí0,9. Ověřuje se konečná délka, výška a průchodnost obou '
        'úseků, ale frekvenční podmínka minimální velikosti odrazné plochy se neuplatní '
        '(malé reflektory se tedy ponechávají, což jejich příspěvek nadhodnocuje). '
        'Za domem se počítá horní a obě boční difrakční cesty; jejich energetické příspěvky '
        'se kombinují. Útlum hran vychází z rovnic18–21 a25 ISO9613-2:2024, '
        's konzervativním stropem20 dB pro každou cestu. Pro kamennou stěnu je navíc zahrnuta '
        'jedna reflexe následovaná difrakcí kolem domu. Nejde o úplnou implementaci normy.',
        '', '## Rozhodující cesty','']
    for key,label in labels.items():
        v=r['scenarios']['stone_top_418.0'][key]
        lines += [f'### {label}','',f"Kontrolní bod: x={v['receiver_bpv'][0]:.2f}, y={v['receiver_bpv'][1]:.2f} m v osách domu, z={v['receiver_bpv'][2]:.2f} m Bpv.",'']
        for ray in v['paths']:
            faces=', '.join(ray.get('faces',[]));lines.append(f"- {ray['kind']}: {ray.get('length_m',0):.2f} m"+(f', {faces}'if faces else''))
        lines.append('')
    lines+=['## Meze výsledku','',*[f'- {s}'for s in r['limitations']], '',
        f'Podrobný protokol: cache/{stem}.json. Situace: cache/{stem}.svg.',
        '', f'[ISO9613-2:2024 – použitý podklad]({STANDARD_URL})','']
    if r.get('placement',{}).get('experimental'):
        p=r['placement']
        lines[3:3]=['',f"**Zkoušená poloha:** x={p['center_xy_m'][0]:g} m, y={p['center_xy_m'][1]:g} m; "
            f"odhad terénu {p['estimated_ground_bpv']:.3f} m Bpv, spodní hrana {p['bottom_bpv']:.3f} m Bpv "
            f"({p['bottom_clearance_at_center_m']*100:.0f} cm nad terénem). "
            'Rozměry a orientace skříně zachovány. Jde pouze o výpočtovou variantu; model stavby se nepřesouvá. '
            'Terén mimo obrys domu je bočním prodloužením výšek u příslušné stěny, nikoli novým zaměřením.','']
        reference=ROOT/'cache/heating_noise_paths.json'
        if reference.exists():
            baseline=json.loads(reference.read_text())
            comparison=['## Porovnání s původní polohou','',
                '| Místo | Původní, normální | Varianta, normální | Varianta, tichý | Změna normálního režimu |',
                '|---|---:|---:|---:|---:|']
            for key,label in labels.items():
                old=baseline['scenarios']['stone_top_418.0'][key]['rated_db']
                new=r['scenarios']['stone_top_418.0'][key]
                comparison.append(f"| {label} | {old:.1f} | {new['rated_db']:.1f} | {new['quiet_db']:.1f} | {new['rated_db']-old:+.1f} |")
            comparison+=['','Hodnoty v dB(A), stejná varianta kamenné stěny418,0 m Bpv, '
                'bez zvláštní3dB rezervy zdroje. Původní hodnoty jsou ze samostatně uloženého '
                'výchozího protokolu.','']
            lines[6:6]=comparison
    return '\n'.join(lines)


def plot(r,stem='heating_noise_paths'):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    g=load_geometry();fig,ax=plt.subplots(figsize=(11,6))
    for name,p in [('Náš dům',g['house'].footprint),*[(f'RD {n}',p)for n,p in g['neighbours'].items()]]:
        x,y=p.exterior.xy;ax.fill(x,y,color='#dddddd',edgecolor='#222',alpha=.8)
        ax.text(p.centroid.x,p.centroid.y,name,ha='center',fontsize=8)
    x,y=g['stone'].footprint.exterior.xy;ax.fill(x,y,color='#786445',alpha=.7,label='Kamenná stěna – předpokládaná poloha')
    for parcel,color in [('102','#27629d'),('107','#ac3540')]:
        row=r['scenarios']['stone_top_418.0'][parcel];R=row['receiver_bpv']
        ax.scatter(R[0],R[1],c=color,s=35,label=f'Kontrolní bod RD{parcel}')
        for ray in row['paths']:
            pts=np.array(ray['points']);ax.plot(pts[:,0],pts[:,1],color=color,lw=1,alpha=.7)
    known=r['scenarios']['stone_top_418.0']['known_window_107']['receiver_bpv']
    ax.scatter(known[0],known[1],c='#773ca3',marker='s',s=30,
        label='Bod před známým oknem RD107 (stíněný)')
    s=r['source_bpv'];ax.scatter(s[0],s[1],marker='*',c='black',s=110,label='Tepelné čerpadlo')
    if r.get('placement',{}).get('experimental'):
        original=g['source']
        ax.scatter(original[0],original[1],marker='*',facecolors='none',edgecolors='#777',s=100,label='Původní poloha')
    ax.set_aspect('equal');ax.set_xlabel('x v osách domu [m]');ax.set_ylabel('y v osách domu [m]')
    ax.set_title('Výpočtové cesty k rozhodujícím kontrolním bodům – půdorys')
    ax.legend(loc='lower left',fontsize=7);ax.grid(alpha=.2);fig.tight_layout()
    for suffix in ['svg','png']:fig.savefig(ROOT/f'cache/{stem}.{suffix}',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--x',type=float)
    parser.add_argument('--y',type=float)
    parser.add_argument('--bottom-clearance',type=float,default=.1)
    parser.add_argument('--bottom-bpv',type=float)
    parser.add_argument('--output-prefix')
    args=parser.parse_args()
    if (args.x is None)!=(args.y is None):parser.error('Provide both --x and --y')
    stem=args.output_prefix or ('heating_noise_paths' if args.x is None else
        f'heating_noise_paths_x{args.x:g}_y{args.y:g}')
    if Path(stem).name!=stem:parser.error('Output prefix must be a filename stem')
    r=run(args.x,args.y,args.bottom_clearance,args.bottom_bpv)
    (ROOT/f'cache/{stem}.json').write_text(json.dumps(r,default=serial,ensure_ascii=False,indent=2)+'\n')
    (ROOT/f'{stem}.md').write_text(report(r,stem))
    plot(r,stem)
    print(f'Saved {stem}.md and cache/{stem}.{{json,svg,png}}')
