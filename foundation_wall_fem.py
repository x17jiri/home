"""Exploratory in-plane load paths for two wall/strip-footing elevations.

No IFC, foundation dimensions or official documents are changed.  Units: m, kN.
Run with OPENBLAS_NUM_THREADS=1 .venv-pdf/bin/python foundation_wall_fem.py.
The small-strain, plane-stress T3 solver below is independently checked by
patch, equilibrium, contact and analytical beam tests; it is not a masonry
cracking model or a structural/geotechnical design verification.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
import hashlib
from io import StringIO
import json
import math
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from shapely import constrained_delaunay_triangles, set_precision
from shapely.geometry import Polygon, Point, box, shape, mapping, LineString
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'build/house2/foundation_wall_fem'
SOILS = (5000., 20000., 80000.)  # kN/m³: sensitivity bounds, NOT measured ground.
KEYS = ('front', 's03_s04')
EFFECTIVE_E = {
    'stiff': dict(concrete=30e6, basement=20e6, vpc=6e6, aac=1.5e6, lintel=10e6),
    'reduced': dict(concrete=10e6, basement=7e6, vpc=2e6, aac=.5e6, lintel=3e6),
}


def polygons(g):
    if g.is_empty:
        return []
    return [g] if g.geom_type == 'Polygon' else [p for a in g.geoms for p in polygons(a)]


def vertices(g):
    return [xy for p in polygons(g) for ring in (p.exterior, *p.interiors) for xy in ring.coords]


def spaced(values, step):
    values = sorted(set(round(float(x), 7) for x in values))
    return np.array([a+(b-a)*i/max(1, math.ceil((b-a)/step))
                     for a,b in zip(values, values[1:])
                     for i in range(max(1, math.ceil((b-a)/step)))] + [values[-1]])


def triangle_matrix(xy, young, nu, thickness):
    """Constant-strain triangle: K=t*A*B.T*D*B, engineering shear strain."""
    x, y = np.asarray(xy).T
    det = float(np.linalg.det(np.array([[1., x[i], y[i]] for i in range(3)])))
    if det <= 1e-14:
        raise ValueError(('Non-positive triangle', xy, det))
    b = np.roll(y, -1)-np.roll(y, 1)
    c = np.roll(x, 1)-np.roll(x, -1)
    B = np.array([[b[0],0,b[1],0,b[2],0], [0,c[0],0,c[1],0,c[2]],
                  [c[0],b[0],c[1],b[1],c[2],b[2]]])/det
    D = young/(1-nu**2)*np.array([[1,nu,0],[nu,1,0],[0,0,(1-nu)/2]])
    area = det/2
    return thickness*area*(B.T@D@B), D@B, area


@dataclass
class Mesh:
    nodes: np.ndarray
    elements: np.ndarray
    regions: list
    region_ids: np.ndarray


def mesh_regions(regions, step, controls=()):
    """Conforming clipped Cartesian cells, with exact polygon/opening edges."""
    regions = [{**r,'poly':set_precision(r['poly'],1e-7)} for r in regions]
    xy = np.array([v for r in regions for v in vertices(r['poly'])])
    xs = spaced([*xy[:,0], *[p[0] for p in controls]], step)
    ys = spaced([*xy[:,1], *[p[1] for p in controls]], step)
    lookup, nodes, elements, ids = {}, [], [], []
    def node(p):
        key = tuple(round(float(c), 7) for c in p)
        if key not in lookup:
            lookup[key] = len(nodes)
            nodes.append(key)
        return lookup[key]
    for ri,r in enumerate(regions):
        x0,y0,x1,y1 = r['poly'].bounds
        ix = np.flatnonzero((xs[:-1] < x1-1e-9) & (xs[1:] > x0+1e-9))
        iy = np.flatnonzero((ys[:-1] < y1-1e-9) & (ys[1:] > y0+1e-9))
        area = 0.
        for i in ix:
            for j in iy:
                cell = r['poly'].intersection(box(xs[i],ys[j],xs[i+1],ys[j+1]))
                if cell.area < 1e-12:
                    continue
                for part in polygons(cell):
                    if part.area < 1e-12:
                        continue
                    for tri in constrained_delaunay_triangles(part).geoms:
                        pts = np.array(tri.exterior.coords[:3])
                        if np.linalg.det(np.column_stack((pts[1]-pts[0],pts[2]-pts[0]))) < 0:
                            pts = pts[[0,2,1]]
                        idx = [node(p) for p in pts]
                        if len(set(idx)) < 3 or tri.area < 1e-12:
                            continue
                        elements.append(idx); ids.append(ri); area += tri.area
        if abs(area-r['poly'].area) > 1e-7:
            raise ValueError(('Meshing area not conserved',r['name'],area,r['poly'].area))
    mesh = Mesh(np.array(nodes),np.array(elements),regions,np.array(ids))
    # A hanging node would transmit forces incorrectly; every shared edge must
    # have matching endpoints. Boundary edges lying inside the union are errors.
    counts = Counter(tuple(sorted((int(a),int(b)))) for t in mesh.elements
                     for a,b in zip(t,np.roll(t,-1)))
    domain = unary_union([r['poly'] for r in regions])
    for (a,b),count in counts.items():
        if count > 2:
            raise ValueError('Overlapping mesh elements')
        if count == 1:
            middle = (mesh.nodes[a]+mesh.nodes[b])/2
            if domain.boundary.distance(Point(middle)) > 2e-6:
                raise ValueError(('Nonconforming internal edge',middle.tolist()))
    return mesh


def assemble(mesh, stiffness):
    rows,cols,data,DBs,areas = [],[],[],[],[]
    for tri,ri in zip(mesh.elements,mesh.region_ids):
        r = mesh.regions[ri]
        ke,DB,a = triangle_matrix(mesh.nodes[tri],stiffness[r['material']],.2,r['thickness'])
        dofs = np.column_stack((tri*2,tri*2+1)).ravel()
        rows.extend(np.repeat(dofs,6));cols.extend(np.tile(dofs,6));data.extend(ke.ravel())
        DBs.append(DB);areas.append(a)
    n = 2*len(mesh.nodes)
    K = coo_matrix((data,(rows,cols)),shape=(n,n)).tocsr()
    return K,np.array(DBs),np.array(areas)


def contact_edges(mesh):
    """Underside of the footing; spring weights use horizontal plan area."""
    counts = Counter(tuple(sorted((int(a),int(b)))) for t in mesh.elements
                     for a,b in zip(t,np.roll(t,-1)))
    footing = unary_union([r['poly'] for r in mesh.regions if r['material_tag']=='footing'])
    result = []
    for (a,b),count in counts.items():
        if count != 1:
            continue
        p,q = mesh.nodes[[a,b]]
        mid = (p+q)/2
        if abs(p[0]-q[0]) < 1e-9 or footing.boundary.distance(Point(mid)) > 2e-6:
            continue
        if footing.contains(Point(mid[0],mid[1]+1e-5)) and not footing.contains(Point(mid[0],mid[1]-1e-5)):
            result.append((a,b,abs(float(q[0]-p[0]))))
    if not result:
        raise ValueError('No footing contact')
    return result


def solve_contact(K, F, nodes, edges, width, soil, fixed=None):
    weights = np.zeros(len(nodes))
    for a,b,dx in edges:
        weights[a] += dx/2;weights[b] += dx/2
    spring_nodes = np.flatnonzero(weights)
    if fixed is None:
        # One horizontal reference, not a row of laterally restrained nodes.
        fixed = [2*int(spring_nodes[np.argmin(nodes[spring_nodes,0])])]
    free = np.setdiff1d(np.arange(len(F)),fixed)
    active = np.ones(len(spring_nodes),dtype=bool)
    for iteration in range(60):
        k = np.zeros(len(F))
        n = spring_nodes[active]
        k[2*n+1] = weights[n]*width*soil
        A = K+diags(k)
        u = np.zeros(len(F));u[free] = spsolve(A[free][:,free],F[free])
        if not np.all(np.isfinite(u)):
            raise ValueError('Unstable/disconnected elastic model')
        new = u[2*spring_nodes+1] < 1e-10
        if np.array_equal(new,active):
            break
        active = new
    else:
        raise ValueError('Compression-only contact did not converge')
    reaction = -k*u
    residual = K@u-F-reaction
    reaction[fixed] += residual[fixed]
    total = F+reaction
    balance = [float(total[::2].sum()),float(total[1::2].sum()),
               float(nodes[:,0]@total[1::2]-nodes[:,1]@total[::2])]
    if max(abs(x) for x in balance) > max(1e-6,abs(F.sum())*1e-7):
        raise ValueError(('Force/moment equilibrium',balance))
    pressure = np.zeros(len(nodes))
    pressure[spring_nodes] = reaction[2*spring_nodes+1]/(weights[spring_nodes]*width)
    if pressure.min() < -1e-6:
        raise ValueError('Tensile soil reaction')
    return dict(u=u,reaction=reaction,pressure=pressure,weights=weights,
                spring_nodes=spring_nodes,balance=balance,iterations=iteration+1)


def place_vertical_load(F,mesh,x,z,force,ledger,label):
    """Linear nodal interpolation preserves vertical force AND its moment."""
    levels = np.unique(mesh.nodes[:,1])
    candidates = np.flatnonzero(np.abs(mesh.nodes[:,1]-levels[np.argmin(abs(levels-z))]) < 1e-7)
    left = candidates[mesh.nodes[candidates,0] <= x+1e-7]
    right = candidates[mesh.nodes[candidates,0] >= x-1e-7]
    if not len(left) or not len(right):
        raise ValueError(('No receiving structure at load station',label,x,z))
    a = left[np.argmax(mesh.nodes[left,0])];b = right[np.argmin(mesh.nodes[right,0])]
    if mesh.nodes[b,0]-mesh.nodes[a,0] > .40:
        raise ValueError(('Load would bridge an unmodelled void',label,x,z))
    actual_z = float(mesh.nodes[a,1])
    if abs(actual_z-z) > .21:
        raise ValueError(('Load snapped too far vertically',label,z,actual_z))
    if a==b:
        F[2*a+1] -= force
    else:
        f = (x-mesh.nodes[a,0])/(mesh.nodes[b,0]-mesh.nodes[a,0])
        F[2*a+1] -= force*(1-f);F[2*b+1] -= force*f
    ledger.append(dict(label=label,force_kN=float(force),station_m=float(x),
                       requested_z_m=float(z),applied_z_m=actual_z))


def rolling_pressure(xs,pressures,length):
    """Maximum exact integral of a continuous piecewise-linear pressure curve."""
    xs,p = np.asarray(xs),np.asarray(pressures)
    cum = np.r_[0,np.cumsum(np.diff(xs)*(p[:-1]+p[1:])/2)]
    def integral(x):
        i = np.clip(np.searchsorted(xs,x,side='right')-1,0,len(xs)-2)
        d = x-xs[i]
        return cum[i]+p[i]*d+(p[i+1]-p[i])/np.diff(xs)[i]*d*d/2
    lo,hi = xs[0],xs[-1]-length
    if hi < lo:
        return dict(start_m=float(xs[0]),pressure_kPa=float(cum[-1]/(xs[-1]-xs[0])))
    breaks = sorted({lo,hi,*[float(x) for x in xs if lo<x<hi],
                      *[float(x-length) for x in xs if lo<x-length<hi]})
    candidates = list(breaks)
    for a,b in zip(breaks,breaks[1:]):
        da = float(np.interp(a+length,xs,p)-np.interp(a,xs,p))
        db = float(np.interp(b+length,xs,p)-np.interp(b,xs,p))
        if da*db < 0:
            candidates.append(a+(b-a)*da/(da-db))
    values = [float((integral(x+length)-integral(x))/length) for x in candidates]
    best = int(np.argmax(values))
    return dict(start_m=float(candidates[best]),pressure_kPa=values[best])


def extract_inputs():
    """Build geometry in memory, reuse existing tributary loads, remove gross walls."""
    from ifc_utils import House
    from foundation_loads import Estimate
    from foundation_segments import SegmentLoads, projected_profile, load_cached
    cached = load_cached()  # Reject outdated existing roof/load take-down.
    whole = json.loads((ROOT/'build/house2/foundation_loads.json').read_text())
    roof = json.loads((ROOT/'build/house2/foundation_roof_loads.json').read_text())
    with patch.object(sys,'argv',[str(ROOT/'house2.py')]),patch.object(House,'write'),redirect_stdout(StringIO()):
        v = runpy.run_path(str(ROOT/'house2.py'))
    model = SegmentLoads(v,whole)
    for method in ('walls','floors','foundations','beams_and_stairs'):
        print('Extracting',method,flush=True);getattr(model,method)()
    model.roof_and_equipment(roof)
    e = model.e
    inputs = {}
    for key in KEYS:
        axis = e.footings[key]['axis'];foot = e.footings[key]
        regions,occupied = [],Polygon()
        def add(name,p,t,material,gamma,tag):
            nonlocal occupied
            p = p.difference(occupied)
            if p.area < 1e-9:return
            regions.append(dict(name=name,poly=p,thickness=float(t),material=material,
                                gamma=float(gamma),material_tag=tag))
            occupied = occupied.union(p)
        def profile(obj):
            verts,faces,_ = e.mesh(obj)
            return projected_profile(verts,faces,axis).simplify(1e-7)
        # Footing and local strip of slab are structural elements, not duplicate loads.
        add('Základový pas',profile(foot['footing']),foot['width'],'concrete',25.,'footing')
        span = (foot['polygon'].bounds[axis],foot['polygon'].bounds[axis+2])
        plate = profile(v['basement_base_plate']).intersection(box(span[0],-100,span[1],100))
        add('Lokální pruh základové desky',plate,foot['width'],'concrete',25.,'plate')
        for w in v['foundation_walls_below_base_plate']:
            if e.nearest(e.footprint(w).centroid.coords[0])==key:
                add('Podezdívka pod deskou',profile(w),w.thickness,'basement',24.,'basement')
        wallsets = [('1.PP',v['basement'],{foot['wall'].id()})]
        if key=='front':
            wallsets += [('1.NP',v['ground'],{v['wall_front_g'].id()}),
                         ('2.NP',v['upper'],{v['upper_front_wall'].id()} if 'upper_front_wall' in v else set())]
            # Variable names are not stable; locate the upper front structural wall geometrically.
            wallsets[-1] = ('2.NP',v['upper'],{w.id() for w in v['upper_exterior_walls']
                if abs(w.end[0]-w.start[0])>abs(w.end[1]-w.start[1]) and
                e.nearest(e.footprint(w).centroid.coords[0],axis=0)==key})
        else:
            wallsets += [('1.NP',v['ground'],{v['wall_third_room_g'].id()})]
        chosen = {w.id(): (level,w) for level,s,ids in wallsets for w in s.walls if w.id() in ids}
        lintel_notes = []
        # Actual ring strips take precedence over masonry; no invented full ring across windows.
        for group in ('basement_ring_beams','ground_ring_beams','upper_ring_beams'):
            for b in v[group]:
                props = e.element.get_pset(b,'BBIM_RingBeam')
                if props['SourceWall'] not in {w.GlobalId for _,w in chosen.values()}:continue
                add('ŽB věnec '+group,profile(b),float(props['Width']),'concrete',25.,'ring')
        for level,w in chosen.values():
            p = profile(w)
            material = 'basement' if level=='1.PP' else 'aac' if key=='s03_s04' else 'vpc'
            gamma = 24. if level=='1.PP' else 6. if material=='aac' else 20. if level=='1.NP' else 18.
            for rel in w.HasOpenings:
                opening = profile(rel.RelatedOpeningElement)
                x0,z0,x1,z1 = opening.bounds
                if x1-x0 < .25:continue
                # Lintels are plan annotations rather than IFC load-bearing solids.
                # Explicit trial concrete-equivalent strip, 250 mm deep, 250 mm bearings.
                lintel = p.intersection(box(x0-.25,z1,x1+.25,z1+.25))
                add('Překlad – modelový pruh '+level,lintel,w.thickness,'lintel',25.,'lintel')
                lintel_notes.append(dict(level=level,opening=[x0,z0,x1,z1],
                                         assumed_depth_m=.25,assumed_bearing_m=.25))
            base = box(-100,p.bounds[1],100,p.bounds[1]+v['GROUND_WALL_BASE_COURSE_HEIGHT'])
            if level=='1.NP':
                add('Zakládací řada 1.NP',p.intersection(base),w.thickness,material,18.,material)
            # Finishes count on remaining net wall area; do not fill holes with their weight.
            finish = 0. if level=='1.PP' else .01*18*(2 if key=='s03_s04' else 1)
            if key=='front':finish += (.12*.30+.005*12 if level=='1.PP' else .20*.60)+.01*18+.004*20
            add('Nosná stěna '+level,p,w.thickness,material,gamma+finish/w.thickness,material)
        # Perpendicular wall intersection at the end of the large room-3 opening.
        # Include only its physical local slice, not its remote flange stiffness/loads.
        if key=='s03_s04':
            for level,name,ringgroup in [('1.PP','wall_basement_garden_rooms','basement_ring_beams'),
                                        ('1.NP','wall_garden_rooms_g','ground_ring_beams'),
                                        ('1.PP','wall_basement_front','basement_ring_beams'),
                                        ('1.NP','wall_front_g','ground_ring_beams')]:
                w = v[name];p = profile(w)
                for b in v[ringgroup]:
                    props=e.element.get_pset(b,'BBIM_RingBeam')
                    if props['SourceWall']==w.GlobalId:
                        add('Lokální průnik příčného věnce '+level,
                            profile(b).intersection(box(span[0],-100,span[1],100)),.30,'concrete',25.,'junction')
                add('Lokální průnik příčné stěny '+level,p.intersection(box(span[0],-100,span[1],100)),
                    .30,'basement' if level=='1.PP' else 'aac',24. if level=='1.PP' else 6.,'junction')
        roof_rows = {r['support']:r for r in roof['sliding']['reactions'] if r['combination']=='SLS_dead'}
        loads = []
        # Wall/ring/footing/slab self-weight is now generated by net FE geometry.
        for signature,values in model.profiles[key]['items'].items():
            item = model.items[signature];label = item['label']
            if not (item['kind']=='area' or item['kind']=='soil') or label.startswith('ŽB'):
                continue
            if label=='Základová deska 150 mm':continue
            z = 2.95 if 'nad 1.NP' in label else -.10 if 'nad 1.PP' in label else -2.58
            if item['kind']=='soil':z = -3.13 if key=='front' else -2.73
            edges = model.profiles[key]['edges']
            for a,b,force in zip(edges,edges[1:],values):
                if force>1e-10:
                    loads.append(dict(label=label,station=(a+b)/2,z=z,force_kN=float(force),
                                      case=item['case'],variant='both'))
        for p in model.points:
            if p['key']!=key:continue
            label = p['label']
            z = 2.95 if label=='SDK příčky 2.NP' else -.10
            if label.startswith('Střecha'):
                row = roof_rows[p['note']]
                z = 2.95 if row['kind']=='post_base' else float(row['z_m'])-.10
            loads.append({**p,'z':z})
        inputs[key] = dict(label=foot['label'],axis=axis,width_m=float(foot['width']),
            regions=[{**r,'poly':mapping(r['poly'])} for r in regions],loads=loads,
            lintel_assumptions=lintel_notes,previous_1m=next(r for r in cached['results'] if r['key']==key))
        print(key,'regions',len(regions),'loads',len(loads),flush=True)
    data = dict(walls=inputs,source_hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
                    for p in ('house2.py','foundation_loads.py','foundation_segments.py','foundation_width_study.py','materials.py')})
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'inputs.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    return data


def build_forces(mesh,wall,variant):
    F = np.zeros(2*len(mesh.nodes));ledger=[]
    for tri,ri in zip(mesh.elements,mesh.region_ids):
        r = mesh.regions[ri];pts=mesh.nodes[tri]
        area=abs(float(np.linalg.det(np.column_stack((pts[1]-pts[0],pts[2]-pts[0])))))/2
        force=area*r['thickness']*r['gamma']
        F[2*tri+1]-=force/3
    for r in mesh.regions:
        ledger.append(dict(label=r['name'],force_kN=r['poly'].area*r['thickness']*r['gamma'],
                           station_m=r['poly'].centroid.x,applied_z_m=r['poly'].centroid.y))
    for p in wall['loads']:
        if p['variant'] not in ('both',variant):continue
        place_vertical_load(F,mesh,p['station'],p['z'],p['force_kN'],ledger,p['label'])
    return F,ledger


def footing_actions(mesh,stress):
    """Section resultants of FE stress in the footing only; no capacity claim."""
    ids=[i for i,ri in enumerate(mesh.region_ids) if mesh.regions[ri]['material_tag']=='footing']
    lo=min(mesh.nodes[mesh.elements[ids]].reshape(-1,2)[:,0]);hi=max(mesh.nodes[mesh.elements[ids]].reshape(-1,2)[:,0])
    output=[]
    for x in np.linspace(lo+.015,hi-.015,120):
        pieces=[]
        for i in ids:
            poly=Polygon(mesh.nodes[mesh.elements[i]])
            part=poly.intersection(LineString(((x,-20),(x,20))))
            if part.length>1e-10:
                pieces.append((i,part.length,part.centroid.y))
        if not pieces:continue
        centre=sum(l*z for _,l,z in pieces)/sum(l for _,l,z in pieces)
        N=M=V=0.
        for i,l,z in pieces:
            t=mesh.regions[mesh.region_ids[i]]['thickness']
            N+=stress[i,0]*l*t;M+=stress[i,0]*l*t*(z-centre);V+=stress[i,2]*l*t
        output.append(dict(station_m=float(x),N_kN=float(N),M_kNm=float(M),V_kN=float(V)))
    return output


def wall_section(mesh,stress,z=-1.,window=.25):
    """Vertical force through a horizontal cut; exact piecewise-constant integral."""
    segments=[]
    cut=LineString(((-100,z),(100,z)))
    for tri,ri,s in zip(mesh.elements,mesh.region_ids,stress):
        r=mesh.regions[ri]
        if r['material_tag'] not in ('basement','lintel','junction'):continue
        part=Polygon(mesh.nodes[tri]).intersection(cut)
        if part.length>1e-10:
            a,_,b,_=part.bounds
            segments.append((a,b,float(-s[1]*r['thickness'])))
    if not segments:return dict(z_m=z,segments=[])
    lo=min(a for a,_,_ in segments);hi=max(b for _,b,_ in segments)
    starts=sorted({lo,hi-window,*[a for a,_,_ in segments if lo<=a<=hi-window],
                   *[b-window for _,b,_ in segments if lo<=b-window<=hi-window]})
    values=[sum(max(0,min(b,x+window)-max(a,x))*q for a,b,q in segments)/window for x in starts]
    i=int(np.argmax(values))
    return dict(z_m=z,segments=segments,max_025m_kN_m=values[i],start_m=starts[i],
                total_kN=sum((b-a)*q for a,b,q in segments))


def analyse(wall,step,width=None,only_representative=False):
    regions=[{**r,'poly':shape(r['poly'])} for r in wall['regions']]
    width=wall['width_m'] if width is None else width
    for r in regions:
        if r['material_tag'] in ('footing','plate'):r['thickness']=width
    # Heights for force placement must exist in the mesh, including actual roof seats.
    controls=[(p['station'],p['z']) for p in wall['loads']]
    # Avoid adding all 50-mm tributary-bin midpoints as geometry constraints.
    controls=[(p['station'],p['z']) for p in wall['loads'] if p.get('note') or p['label'].startswith('Střecha')]
    controls += [(regions[0]['poly'].bounds[0],z) for z in {p['z'] for p in wall['loads']}]
    mesh=mesh_regions(regions,step,controls)
    edges=contact_edges(mesh);rows=[];details={}
    for structure,stiffness in EFFECTIVE_E.items():
        if only_representative and structure!='reduced':continue
        K,DB,areas=assemble(mesh,stiffness)
        for variant in ('sliding','fixed'):
            if only_representative and variant!='sliding':continue
            F,ledger=build_forces(mesh,wall,variant)
            for soil in SOILS:
                if only_representative and soil!=20000.:continue
                solved=solve_contact(K,F,mesh.nodes,edges,width,soil)
                ix=solved['spring_nodes'];order=np.argsort(mesh.nodes[ix,0]);ix=ix[order]
                xs=mesh.nodes[ix,0];pressure=solved['pressure'][ix]
                u=solved['u'];dofs=np.stack((mesh.elements*2,mesh.elements*2+1),axis=2).reshape(-1,6)
                stress=np.einsum('eij,ej->ei',DB,u[dofs])
                principal=(stress[:,0]+stress[:,1])/2+np.sqrt(((stress[:,0]-stress[:,1])/2)**2+stress[:,2]**2)
                tag=f'{structure}-{variant}-k{soil:g}'
                row=dict(id=tag,structure=structure,roof_variant=variant,soil_kN_m3=soil,width_m=width,
                    total_kN=float(-F[1::2].sum()),soil_reaction_kN=float(solved['reaction'][1::2].sum()),
                    equilibrium=solved['balance'],contact_iterations=solved['iterations'],
                    peak_kPa=float(max(pressure)),mean_kPa=float(-F[1::2].sum()/width/(xs[-1]-xs[0])),
                    max_1m=rolling_pressure(xs,pressure,1.),max_025m=rolling_pressure(xs,pressure,.25),
                    settlement_mm=float(-min(u[1::2])*1000),
                    wall_tension_area_fraction=float(np.sum(areas[(principal>50)&np.isin(mesh.region_ids,
                       [i for i,r in enumerate(regions) if r['material'] in ('aac','vpc')])]) /
                       max(1e-9,np.sum(areas[np.isin(mesh.region_ids,[i for i,r in enumerate(regions) if r['material'] in ('aac','vpc')])]))),
                    pressure_x_m=xs.tolist(),pressure_kPa=pressure.tolist())
                rows.append(row)
                details[tag]=dict(stress=stress,u=u,ledger=ledger)
                if tag=='reduced-sliding-k20000':
                    # Incremental soil reaction from the roof, with the same
                    # compression-only contact model and all other loads held.
                    baseline=F.copy();roof_force=0.
                    for p in wall['loads']:
                        if p['label'].startswith('Střecha') and p['variant'] in ('both',variant):
                            place_vertical_load(baseline,mesh,p['station'],p['z'],-p['force_kN'],[],p['label'])
                            roof_force+=p['force_kN']
                    without_roof=solve_contact(K,baseline,mesh.nodes,edges,width,soil)
                    dp=pressure-without_roof['pressure'][ix]
                    integrated=float((solved['reaction']-without_roof['reaction'])[1::2].sum())
                    if abs(integrated-roof_force)>1e-5:raise ValueError('Roof increment lost force')
                    row['roof_increment']=dict(force_kN=roof_force,pressure_kPa=dp.tolist(),
                        pressure_x_m=xs.tolist(),effective_length_m=roof_force/(width*max(dp)))
                    row['wall_section']=wall_section(mesh,stress)
                print(wall['label'],width,tag,'p1m',round(row['max_1m']['pressure_kPa'],1),
                      'pmax',round(row['peak_kPa'],1),flush=True)
    # Persist one representative stress field; all cases retain pressure curves and balance.
    representative='reduced-sliding-k20000'
    best=details[representative]
    output=dict(label=wall['label'],step_m=step,width_m=width,nodes=len(mesh.nodes),elements=len(mesh.elements),
        cases=rows,representative=representative,ledger=best['ledger'],
        footing_actions=footing_actions(mesh,best['stress']),
        mesh=dict(nodes=mesh.nodes.tolist(),elements=mesh.elements.tolist(),region_ids=mesh.region_ids.tolist(),
                  stress_kPa=best['stress'].tolist(),u_m=best['u'].tolist(),
                  regions=[{k:v for k,v in r.items() if k!='poly'} for r in regions]))
    return output


def write_plots(results):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.tri import Triangulation
    for key,r in results.items():
        xy=np.array(r['mesh']['nodes']);tri=np.array(r['mesh']['elements']);stress=np.array(r['mesh']['stress_kPa'])
        fig,(ax,bx)=plt.subplots(2,1,figsize=(11.7,11.7),gridspec_kw={'height_ratios':[2,1]},layout='constrained')
        vmax=float(np.quantile(np.maximum(0,-stress[:,1]),.97))
        t=Triangulation(xy[:,0],xy[:,1],tri)
        m=ax.tripcolor(t,facecolors=np.maximum(0,-stress[:,1]),cmap='YlOrRd',vmin=0,vmax=vmax)
        fig.colorbar(m,ax=ax,label='Svislé tlakové napětí [kPa]; barevná škála omezena na 97. percentil')
        ax.set_aspect('equal');ax.set_title(r['label']+f" — šířka pasu {r['width_m']*1000:.0f} mm\n"+
            'Pružný model, snížené tuhosti, k = 20 MN/m³, posuvné uložení krovu')
        ax.set_ylabel('Z modelu [m]');ax.set_xlabel('Poloha podél stěny [m]')
        for row in r['cases']:
            bx.plot(row['pressure_x_m'],row['pressure_kPa'],alpha=.55,
                    label=f"{row['structure']}, {row['roof_variant']}, k={row['soil_kN_m3']/1000:g}")
        bx.axhline(150,color='red',ls='--',label='Předpoklad Rdt = 150 kPa')
        bx.set_xlabel('Poloha podél pasu [m]');bx.set_ylabel('Kontaktní tlak [kPa]');bx.grid(alpha=.2)
        bx.legend(fontsize=6,ncol=3)
        fig.savefig(OUT/(key+'.png'),dpi=150);fig.savefig(OUT/(key+'.svg'));plt.close(fig)


def write_report(inputs,results,refinements,comparisons):
    lines=['# Roznášení zatížení ve dvou stěnách – první 2D model',
        '', 'Datum: 12. 12. 2026. **Průzkumný pružný výpočet; nemění návrh základů ani oficiální dokumentaci.**',
        '', '## Metoda a rozsah', '',
        'Rovinná napjatost, lineárně pružné trojúhelníkové prvky T3; dva posuny v uzlu. '
        'Geometrie stěn, skutečných otvorů, věnců, podezdívek a výškového odskoku pasu pochází z modelu. '
        'Plošná tíha vychází z čisté geometrie s otvory. ŽB deska se uvažuje pouze v lokálním pruhu šířky pasu. '
        'Příčné stěny nemají přidělenou vzdálenou přírubovou tuhost; u obou konců stěny S.03–S.04 je zahrnut pouze fyzický lokální průnik příčné stěny a věnce.',
        '', 'Reakce MIAKO, podlah a vybavení se přebírají z dosavadního sestupu zatížení, po jednotlivých polohách a podlažích. '
        'Dvě varianty uložení krovu se posuzují odděleně. Zatížení G + Q + S je provozní porovnání s předpokladem Rdt = 150 kPa, nikoli nová geotechnická únosnost Rd.',
        '', 'Podloží: svislé Winklerovy pružiny pouze v tlaku; k = 5, 20 a 80 MN/m³. '
        '**Tyto tuhosti jsou zvolené citlivostní scénáře, nikoli výsledky průzkumu.** '
        'Pružiny na šikmém spodním líci mají tíhovou plochu podle vodorovného průmětu; boční odpor zeminy se neuvažuje. '
        'Jeden vodorovný posun je zajištěn proti tuhému posunu modelu.',
        '', '### Pracovní tuhosti a překlady', '',
        '| Materiál | Vyšší E [MPa] | Snížené E [MPa] |', '|---|---:|---:|']
    for mat in EFFECTIVE_E['stiff']:
        lines.append(f"| {mat} | {EFFECTIVE_E['stiff'][mat]/1000:g} | {EFFECTIVE_E['reduced'][mat]/1000:g} |")
    lines += ['', 'Poissonovo číslo 0,20. Tuhosti jsou pracovní předpoklady. Snížení E je citlivostní scénář; '
        '**nenahrazuje výpočet vzniku trhlin a ztráty tahové únosnosti zdiva.** '
        'Překlady nejsou v IFC samostatnými nosnými objemy. Nad otvory je proto pro tento pokus vyčleněn '
        'betonový ekvivalentní pruh výšky 250 mm s uložením do 250 mm, omezený skutečnou dostupnou geometrií. '
        'Jeho proveditelnost, výztuž a skutečná tuhost se tím nedokládají.',
        '', '## Výsledky', '',
        'Uvedené rozsahy zahrnují obě tuhosti konstrukce, tři tuhosti zeminy a dvě varianty krovu. '
        'Maximum průměru přes 1 m není totéž co špička kontaktního tlaku. '
        'Zkrácené průměrování přes 0,25 m pomáhá odlišit lokální koncentraci od rozprostřeného zatížení.', '']
    for key,r in results.items():
        cs=r['cases'];old=inputs['walls'][key.split('_b')[0]]['previous_1m']
        lines += ['### '+r['label']+f" – pas {r['width_m']*1000:.0f} mm",'',
            f"Síť {r['nodes']} uzlů / {r['elements']} prvků, cílová velikost {r['step_m']*1000:.0f} mm. "
            f"Dosavadní metoda bez roznesení: {old['pressure_kPa']:.1f} kPa na 1 m při šířce {old['width_m']*1000:.0f} mm.", '',
            '| Konstrukce | Krov | k [MN/m³] | Celkem [kN] | Průměr pasu [kPa] | Max. 1 m [kPa] | Max. 0,25 m [kPa] | Špička [kPa] |',
            '|---|---|---:|---:|---:|---:|---:|---:|']
        for c in cs:
            lines.append(f"| {c['structure']} | {c['roof_variant']} | {c['soil_kN_m3']/1000:g} | {c['total_kN']:.1f} | {c['mean_kPa']:.1f} | {c['max_1m']['pressure_kPa']:.1f} | {c['max_025m']['pressure_kPa']:.1f} | {c['peak_kPa']:.1f} |")
        maxbalance=max(max(abs(x) for x in c['equilibrium']) for c in cs)
        rep=next(c for c in cs if c['id']==r['representative'])
        roof=rep['roof_increment'];actions=r['footing_actions']
        lines += ['',f"Největší odchylka rovnováhy sil / momentu: {maxbalance:.3g} kN / kNm. "
            f"Podíl plochy zdiva s pružným hlavním tahem > 0,05 MPa: "
            f"{min(c['wall_tension_area_fraction'] for c in cs)*100:.1f}–{max(c['wall_tension_area_fraction'] for c in cs)*100:.1f} %. "
            'Tah je upozornění na omezení pružného modelu, nikoli přiznaná únosnost zdiva.', '',
            f"V reprezentativním scénáři vytváří střešní reakce {roof['force_kN']:.2f} kN přírůstek tlaku "
            f"s maximem {max(roof['pressure_kPa']):.2f} kPa. Ekvivalentní délka F/(B × maximum přírůstku) "
            f"je {roof['effective_length_m']:.2f} m. Jde o popis vypočtené nerovnoměrné křivky, nikoli o skutečnou "
            'rovnoměrně zatíženou délku nebo normově předepsaný rozměr.', '',
            f"Tentýž scénář vyžaduje v pasu podélný ohyb až |M| = {max(abs(a['M_kNm']) for a in actions):.1f} kNm "
            f"a smyk |V| = {max(abs(a['V_kN']) for a in actions):.1f} kN. "
            'To jsou požadované vnitřní síly pružného modelu; únosnost pasu a jeho výztuže se zde neověřuje.', '',
            f'![Napětí a tlak v podloží](build/house2/foundation_wall_fem/{key}.png)', '']
    lines += ['## Kontrolované porovnání otvorů', '',
        'Pouze otvory v 1.PP jsou ve srovnávací variantě pomyslně vyplněny betonovým zdivem. '
        'Přibude jejich vlastní tíha; ostatní geometrie a vnější zatížení jsou stejné. '
        'Oba výpočty používají snížené tuhosti, posuvné uložení krovu a k = 20 MN/m³. '
        'Síla ve stěně se kontroluje vodorovným řezem v Z = −1,00 m, tedy přes pilíře mezi otvory. '
        'Lokální hodnota je průměrována přes 0,25 m; tlak pod pasem přes 1,00 m.', '',
        '| Stěna | Otvory | Celkem [kN] | Max. síla v řezu stěny [kN/m] | Max. tlak pod pasem na 1 m [kPa] |',
        '|---|---|---:|---:|---:|']
    for key,r in results.items():
        actual=next(c for c in r['cases'] if c['id']==r['representative'])
        for label,c in [('Skutečné',actual),('1.PP vyplněno',comparisons[key])]:
            lines.append(f"| {r['label']} | {label} | {c['total_kN']:.1f} | {c['wall_section']['max_025m_kN_m']:.1f} | {c['max_1m']['pressure_kPa']:.1f} |")
    lines += ['## Kontrola sítě', '',
        '| Stěna | Tuhost / krov / k | Max. 1 m, hrubá [kPa] | Jemná [kPa] | Změna |',
        '|---|---|---:|---:|---:|']
    for key,fine in refinements.items():
        coarse=next(c for c in results[key]['cases'] if c['id']==fine['id'])
        lines.append(f"| {results[key]['label']} | {fine['id']} | {coarse['max_1m']['pressure_kPa']:.2f} | {fine['max_1m']['pressure_kPa']:.2f} | {(fine['max_1m']['pressure_kPa']/coarse['max_1m']['pressure_kPa']-1)*100:.2f} % |")
    lines += ['', '## Co lze a nelze z výsledku vyvodit', '',
        '- Model zachovává polohy a velikosti sil a přesměrovává je kolem otvorů. Není předepsán úhel roznesení 60° ani délka jednoho metru.',
        '- Výsledky jsou závislé na pružném spojení jednotlivých materiálů; stavební spáry, odtržení zdiva a tahové trhliny nejsou řešeny.',
        '- Pružný model nesmí být použit jako doklad únosnosti zdiva, překladů, stěn ani pasu. Modelové tahy, ohyb a smyk je nutné pokrýt skutečným nosným řešením.',
        '- Nejsou modelovány prostorové účinky celého domu, boční zemní tlak, excentricita napříč pasem ani redistribuce zatížení mezi všemi křížícími se pasy. Jednotlivé modely nelze sečíst jako nezávislé části domu.',
        '- Vrcholová napětí u ostrých koutů a na hranách podloží závisejí na síti. Žádné automatické „vyhovuje“ se z tohoto pokusu nevydává a žádná šířka pasu se nemění.',
        '', '## Úhly roznesení', '',
        '60° od vodorovné znamená boční rozšíření h / tan(60°) = 0,577 h na každé straně. '
        'Poměr 2 svisle : 1 vodorovně znamená 0,5 h na každé straně, tedy 63,435° od vodorovné. '
        'Geometricky jsou blízké. Pravidlo pro místní tlak ve zdivu a pravidlo pro vyložení základového pasu '
        'jsou však různé kontroly a nelze jimi bez dalšího nahradit podélný ohyb pasu a interakci se zeminou.',
        '', '## Reprodukce', '',
        '`OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/foundation-matplotlib .venv-pdf/bin/python foundation_wall_fem.py`',
        '', 'Vstupy, zdrojové kontrolní součty, tlaky všech variant, zatěžovací soupis a reprezentativní síť / napětí jsou uloženy v `build/house2/foundation_wall_fem/`. '
        'Přepínač `--reuse-inputs` dovoluje opakovat výpočet bez nové tvorby IFC v paměti; kontroluje aktuálnost zdrojů.']
    (ROOT/'foundation_wall_fem.md').write_text('\n'.join(lines)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reuse-inputs',action='store_true')
    parser.add_argument('--step',type=float,default=.16)
    parser.add_argument('--no-refinement',action='store_true')
    args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if args.reuse_inputs:
        inputs=json.loads((OUT/'inputs.json').read_text())
        for name,digest in inputs['source_hashes'].items():
            if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:raise ValueError('Stale inputs: '+name)
    else:inputs=extract_inputs()
    results={key:analyse(wall,args.step) for key,wall in inputs['walls'].items()}
    comparisons={}
    for key,wall in inputs['walls'].items():
        # A controlled comparison with ONLY the basement openings filled in;
        # actual floor/roof reactions and all other geometry stay unchanged.
        filled={**wall,'regions':list(wall['regions'])}
        for lintel in wall['lintel_assumptions']:
            if lintel['level']!='1.PP':continue
            x0,z0,x1,z1=lintel['opening']
            filled['regions'].append(dict(name='Pomyslná výplň otvoru 1.PP',poly=mapping(box(x0,z0,x1,z1)),
                thickness=.3,material='basement',gamma=24.,material_tag='basement'))
        f=analyse(filled,args.step,only_representative=True)
        comparisons[key]=f['cases'][0]
    refinements={}
    if not args.no_refinement:
        for key in KEYS:
            fine=analyse(inputs['walls'][key],args.step/2,only_representative=True)
            refinements[key]=next(c for c in fine['cases'] if c['id']==fine['representative'])
            (OUT/(key+'_fine.json')).write_text(json.dumps(fine,ensure_ascii=False)+'\n')
    data=dict(source_hashes=inputs['source_hashes'],solver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              results=results,refinements=refinements,opening_comparisons=comparisons)
    (OUT/'results.json').write_text(json.dumps(data,ensure_ascii=False)+'\n')
    write_plots(results);write_report(inputs,results,refinements,comparisons)
    print('Report:',ROOT/'foundation_wall_fem.md',flush=True)


if __name__=='__main__':main()
