"""Opening + timber-overhang radiation, with the roof-assembly exemption.

Use the IFC edge-board profiles and a fully radiating lower skin enclosing the
overhang volume. This is a conservative specified-source radiation calculation,
not flame modelling, a product classification or reverse-neighbour assessment.
"""
from dataclasses import asdict, dataclass
import hashlib
import json
import re

import numpy as np
from shapely.geometry import MultiPoint, box, shape

from pbr_distances import (ROOT, CRITICAL_FLUX, DESIGN_FIRE_LOAD, contour_polygon,
                           emitted_flux, prepare_site, read_openings, rectangle_factors,
                           transformed_geometry)
from pbr_roof_refined import faces_receiver, polygon_horizontal_vector
from pbr_roof_sensitivity import evaluate, parcel_impacts, plot_results
from roof_frame_3d_house2 import House2Inputs

OUTPUT = ROOT/'build/house2/pbr_overhangs'
STRESS_EDGE_FLUX = 150.  # Extra comparison only; not a new material classification.


@dataclass(frozen=True)
class Surface:
    name: str
    group: str
    vertices: tuple
    normal: tuple
    emission_kw_m2: float

    @property
    def area(self):
        v = np.asarray(self.vertices)
        return float(np.linalg.norm(np.cross(v, np.roll(v, -1, axis=0)).sum(axis=0))/2)


def surface(name, group, vertices, normal, flux):
    v = np.asarray(vertices, dtype=float)
    n = np.asarray(normal, dtype=float)
    n /= np.linalg.norm(n)
    if np.max(np.abs((v-v[0])@n)) > 1e-7:
        raise ValueError(f'Nonplanar radiator: {name}')
    if np.cross(v, np.roll(v, -1, axis=0)).sum(axis=0)@n < 0:
        v = v[::-1]
    return Surface(name, group, tuple(map(tuple, v)), tuple(n), float(flux))


def edge_vector(a, b):
    """Contribution of a directed spherical edge to horizontal irradiance."""
    ax, ay, az = a
    bx, by, bz = b
    cx, cy, cz = ay*bz-az*by, az*bx-ax*bz, ax*by-ay*bx
    length = np.sqrt(cx*cx+cy*cy+cz*cz)
    angle = np.arctan2(length, ax*bx+ay*by+az*bz)
    weight = np.divide(angle, length, out=np.zeros_like(length), where=length > 1e-14)
    return -cx*weight/(2*np.pi), -cy*weight/(2*np.pi)


def clipped_factor(vertices, x, y, z, azimuth):
    """Exact front-of-receiver polygon clipping for a fixed vertical normal."""
    nx, ny = np.cos(azimuth), np.sin(azimuth)
    mx, my = np.zeros_like(x), np.zeros_like(x)
    entry = [np.zeros_like(x) for _ in range(3)]
    exit = [np.zeros_like(x) for _ in range(3)]
    has_entry, has_exit = np.zeros_like(x, bool), np.zeros_like(x, bool)
    for a, b in zip(vertices, (*vertices[1:], vertices[0])):
        ra = (a[0]-x, a[1]-y, np.full_like(x, a[2]-z))
        rb = (b[0]-x, b[1]-y, np.full_like(x, b[2]-z))
        ta, tb = nx*ra[0]+ny*ra[1], nx*rb[0]+ny*rb[1]
        ina, inb = ta >= 0., tb >= 0.
        crossing = ina != inb
        t = np.divide(ta, ta-tb, out=np.zeros_like(ta), where=crossing)
        intersection = tuple(aa+t*(bb-aa) for aa, bb in zip(ra, rb))
        first = tuple(np.where(ina, aa, pp) for aa, pp in zip(ra, intersection))
        last = tuple(np.where(inb, bb, pp) for bb, pp in zip(rb, intersection))
        vx, vy = edge_vector(first, last)
        keep = ina | inb
        mx += np.where(keep, vx, 0.)
        my += np.where(keep, vy, 0.)
        entering, leaving = ~ina & inb, ina & ~inb
        for i, p in enumerate(intersection):
            entry[i] = np.where(entering, p, entry[i])
            exit[i] = np.where(leaving, p, exit[i])
        has_entry |= entering
        has_exit |= leaving
    vx, vy = edge_vector(exit, entry)
    closed = has_entry & has_exit
    mx += np.where(closed, vx, 0.)
    my += np.where(closed, vy, 0.)
    return np.maximum(0., nx*mx+ny*my)


def vertical_bound(s, x, y, z, angular_steps=36):
    """Bound the maximum for one vertical receiver, without a near-field jump.

    Where all rays face the resultant, the vector norm is exact. Else evaluate
    clipped polygons at 10-degree azimuth intervals. Positively homogeneous,
    subadditive irradiance gives an upper bound max(samples)/cos(half interval),
    including orientations between samples (at most +0.382% for 36 samples).
    """
    n = s.normal
    a = s.vertices[0]
    front = n[0]*(x-a[0])+n[1]*(y-a[1])+n[2]*(z-a[2]) > 1e-8
    v = np.asarray(s.vertices)
    axis = 0 if abs(n[0]) > .999999 else 1 if abs(n[1]) > .999999 else None
    rectangular = (axis is not None and len(v) == 4 and
                   len(np.unique(np.round(v[:, 1-axis], 9))) == 2 and
                   len(np.unique(np.round(v[:, 2], 9))) == 2)
    if rectangular:
        u = y if axis == 0 else x
        d = np.maximum(n[axis]*((x if axis == 0 else y)-a[axis]), 1e-6)
        normal, tangent = rectangle_factors(v[:,1-axis].min()-u, v[:,1-axis].max()-u,
                                            v[:,2].min()-z, v[:,2].max()-z, d)
        vx, vy = ((-n[0]*normal, tangent) if axis == 0 else (tangent, -n[1]*normal))
    else:
        vx, vy = polygon_horizontal_vector(s.vertices, x, y, z)
    result = np.hypot(vx, vy)
    fallback = front & ~faces_receiver(s.vertices, vx, vy, x, y)
    if np.any(fallback):
        fx, fy = x[fallback], y[fallback]
        sampled = np.zeros_like(fx)
        for angle in np.linspace(0., 2*np.pi, angular_steps, endpoint=False):
            sampled = np.maximum(sampled, clipped_factor(s.vertices, fx, fy, z, angle))
        result[fallback] = sampled/np.cos(np.pi/angular_steps)
    return np.where(front, np.minimum(1., result), 0.)


def opening_sources(openings):
    sources = []
    directions = {'street': (1, -1), 'garden': (1, 1), 'entry': (0, 1)}
    for o in openings:
        axis, sign = directions[o.facade]
        normal = [0., 0., 0.]
        normal[axis] = sign
        vertices = []
        for u, z in ((o.u0,o.z0), (o.u1,o.z0), (o.u1,o.z1), (o.u0,o.z1)):
            p = [0., 0., z]
            p[axis], p[1-axis] = o.plane, u
            vertices.append(p)
        sources.append(surface(o.name, 'windows', vertices, normal, emitted_flux(DESIGN_FIRE_LOAD)))
    return sources


def read_edge_sources(ifc_path, source, width, depth):
    """Actual edge-board silhouettes plus a lower skin enclosing all timber."""
    import ifcopenshell
    import ifcopenshell.geom
    model = ifcopenshell.open(str(ifc_path))
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    g = House2Inputs(source).get
    f = g('FACADE_INSULATION_THICKNESS')+g('FACADE_THICKNESS')
    bounds = (-g('ROOF_EAVE_OVERHANG'), -g('ROOF_GABLE_OVERHANG'),
              width+g('ROOF_EAVE_OVERHANG'), depth+g('ROOF_GABLE_OVERHANG'))
    ridge = width/2
    edge_products = [p for p in model.by_type('IfcProduct') if p.ObjectType == 'ROOF_EDGE_CLADDING']
    if len(edge_products) != 22:
        raise ValueError(f'Expected 22 edge boards/trims, found {len(edge_products)}')

    def mesh(product):
        obj = ifcopenshell.geom.create_shape(settings, product)
        return (np.asarray(obj.geometry.verts).reshape(-1,3).copy(),
                np.asarray(obj.geometry.faces).reshape(-1,3).copy())

    sources, inventory = [], []
    groups = [('East', None, 0, -1), ('West', None, 0, 1)]
    groups += [(side, slope, 1, sign) for side, sign in (('Street',-1),('Garden',1))
               for slope in ('east','west')]
    flux = emitted_flux(DESIGN_FIRE_LOAD)
    for side, slope, axis, sign in groups:
        prefix = side+' '+(slope+' ' if slope else '')
        products = [p for p in edge_products if p.Name.startswith(prefix)]
        if not products:
            raise ValueError(f'Missing edge products for {prefix}')
        vertices = np.vstack([mesh(p)[0] for p in products])
        outline = MultiPoint(vertices[:,[1-axis,2]]).convex_hull
        plane = vertices[:,axis].min() if sign < 0 else vertices[:,axis].max()
        polygon = []
        for u, z in list(outline.exterior.coords)[:-1]:
            p = [0.,0.,z]
            p[axis],p[1-axis] = plane,u
            polygon.append(p)
        normal = [0.,0.,0.]
        normal[axis] = sign
        sources.append(surface(prefix.strip()+' fascia bounding face','roof',polygon,normal,flux))
        inventory.append(dict(name=sources[-1].name, products=[p.Name for p in products],
                              area_m2=sources[-1].area))

    planes = {}
    for side in ('East','West'):
        board = next(p for p in model.by_type('IfcSlab') if p.Name == side+' Timber boarding')
        vertices, faces = mesh(board)
        candidates = []
        for indices in faces:
            points = vertices[indices]
            n = np.cross(points[1]-points[0],points[2]-points[0])
            if np.linalg.norm(n) > 1e-10 and abs(n[2])/np.linalg.norm(n) > .7:
                a,b,c = np.linalg.solve(np.column_stack((points[:,:2], np.ones(3))), points[:,2])
                if abs(a) > .1 and abs(b) < 1e-6:
                    candidates.append((a,b,c))
        if not candidates:
            raise ValueError('Cannot find boarding slope')
        a,b,c = min(candidates, key=lambda p:p[2])
        # A lower envelope, not a claim that Fermacell exists outside the wall.
        c -= (g('ROOF_BOARDING_BOTTOM')-g('GYPSUM_PLASTERBOARD_BOTTOM'))*np.sqrt(1+a*a+b*b)
        planes[side] = (float(a),float(b),float(c))
        x0,x1 = (bounds[0],ridge) if side == 'East' else (ridge,bounds[2])
        inner0,inner1 = (-f,ridge) if side == 'East' else (ridge,width+f)
        eave0,eave1 = (x0,-f) if side == 'East' else (width+f,x1)
        domains = [('eave',(eave0,bounds[1],eave1,bounds[3])),
                   ('street',(inner0,bounds[1],inner1,-f)),
                   ('garden',(inner0,depth+f,inner1,bounds[3]))]
        cut = (g('ROOF_EAVE_CUT_Z')-c)/a
        for label,(left,front,right,back) in domains:
            breaks = sorted({left,right,*([cut] if left < cut < right else [])})
            for i,(lo,hi) in enumerate(zip(breaks,breaks[1:]),1):
                clipped = a*((lo+hi)/2)+c < g('ROOF_EAVE_CUT_Z')
                z_at = (lambda x:g('ROOF_EAVE_CUT_Z')) if clipped else (lambda x:a*x+c)
                polygon = [(x,y,z_at(x)) for x,y in ((lo,front),(hi,front),(hi,back),(lo,back))]
                normal = (0.,0.,-1.) if clipped else (a,b,-1.)
                sources.append(surface(f'{side} {label} underside bound {i}', 'roof', polygon, normal, flux))
    return sources, dict(roof_bounds=bounds, facade_thickness=f, lower_slope_planes=planes,
                         fascia_inventory=inventory, cladding_thickness_m=g('ROOF_EAVE_SETBACK'),
                         eave_projection_from_finished_wall_m=g('ROOF_EAVE_OVERHANG')-f,
                         gable_projection_from_finished_wall_m=g('ROOF_GABLE_OVERHANG')-f)


def height_samples(sources, step):
    zs = [p[2] for s in sources for p in s.vertices]
    # Outside this lower bound, even cosines=1 and all source powers combined
    # cannot reach the critical irradiance. Above all sources contributions of
    # vertical and downward-facing faces cannot increase with further height.
    power = sum(s.area*(STRESS_EDGE_FLUX if s.group == 'roof' else s.emission_kw_m2) for s in sources)
    margin = np.sqrt(power/(np.pi*CRITICAL_FLUX))*1.01
    low, high = min(zs)-margin, max(zs)
    return np.unique(np.r_[np.arange(low,high,step),zs,high,
        [np.mean([p[2] for p in s.vertices]) for s in sources]])


def fields_at_points(sources, x, y, z_step, *, progress=False, prune=True):
    keys = ('windows','roof','combined','stress')
    maxima = {k:np.zeros_like(x) for k in keys}
    heights = {k:np.zeros_like(x) for k in keys}
    zs = height_samples(sources,z_step)
    # Start near the dominant sources. Exact area/distance bounds can then skip
    # heights that cannot exceed maxima already evaluated, without changing
    # any grid value. This is especially useful far below the overhangs.
    centres = [np.mean([p[2] for p in s.vertices]) for s in sources]
    weights = [s.area*s.emission_kw_m2 for s in sources]
    seed = float(np.average(centres,weights=weights))
    order = sorted(zs,key=lambda z:abs(z-seed))
    bounds = []
    for s in sources:
        v = np.asarray(s.vertices)
        dx = np.maximum(np.maximum(v[:,0].min()-x,x-v[:,0].max()),0.)
        dy = np.maximum(np.maximum(v[:,1].min()-y,y-v[:,1].max()),0.)
        n,a = s.normal,s.vertices[0]
        front0 = n[0]*(x-a[0])+n[1]*(y-a[1])-n[2]*a[2]
        horizontal_max = np.sqrt(np.maximum.reduce([(sx-x)**2+(sy-y)**2 for sx,sy,_ in s.vertices]))
        bounds.append((s,dx*dx+dy*dy,float(v[:,2].min()),float(v[:,2].max()),front0,horizontal_max))
    stress_ratio = STRESS_EDGE_FLUX/emitted_flux(DESIGN_FIRE_LOAD)
    for i,z in enumerate(order):
        active = np.ones_like(x,dtype=bool)
        if prune:
            wu,eu = np.zeros_like(x),np.zeros_like(x)
            for s,h2,z0,z1,front0,horizontal_max in bounds:
                dz = max(z0-z,z-z1,0.)
                r2 = np.maximum(h2+dz*dz,1e-14)
                r = np.sqrt(r2)
                front_distance = front0+s.normal[2]*z
                # Plane distance bounds the emitter cosine. Horizontal ray
                # distance bounds any vertical receiver's positive cosine.
                factor_upper = (s.area/(np.pi*r2)*np.minimum(1.,np.maximum(front_distance,0.)/r)
                                *np.minimum(1.,horizontal_max/r)/np.cos(np.pi/36))
                upper = np.where(front_distance > 1e-8,
                                 s.emission_kw_m2*np.minimum(1.,factor_upper),0.)
                if s.group == 'windows': wu += upper
                else: eu += upper
            upper = dict(windows=wu,roof=eu,combined=wu+eu,stress=wu+stress_ratio*eu)
            active = np.logical_or.reduce([upper[k] > maxima[k]+1e-12 for k in keys])
        if not np.any(active):
            continue
        ax,ay = x[active],y[active]
        w,e = np.zeros_like(ax),np.zeros_like(ax)
        for s in sources:
            factor = vertical_bound(s,ax,ay,z)
            if s.group == 'windows':
                w += factor*s.emission_kw_m2
            else:
                e += factor*s.emission_kw_m2
        values = dict(windows=w,roof=e,combined=w+e,stress=w+e*stress_ratio)
        for k,value in values.items():
            higher = value > maxima[k][active]
            heights[k][active] = np.where(higher,z,heights[k][active])
            maxima[k][active] = np.maximum(maxima[k][active],value)
        if progress and i % 40 == 0:
            print(f'  height {i+1}/{len(zs)}, Z={z:.2f} m; active points {active.sum()}',flush=True)
    return maxima,heights


def calculate(sources,width,depth,step,z_step):
    x,y = np.arange(-8.,width+8.+step/2,step),np.arange(-8.,depth+8.+step/2,step)
    xx,yy = np.meshgrid(x,y)
    values,heights = fields_at_points(sources,xx,yy,z_step,progress=True)
    for value in values.values():
        if np.max(np.r_[value[0],value[-1],value[:,0],value[:,-1]]) >= CRITICAL_FLUX:
            raise ValueError('Overhang envelope reaches the grid boundary')
    polygons = {k:contour_polygon(x,y,value,CRITICAL_FLUX) for k,value in values.items()}
    return polygons,(x,y,values,heights)


def write_notes(result):
    """Keep the study assumptions and results beside its reproducible script."""
    def f(value): return f'{value:.2f}'.replace('.',',')
    cases = result['cases']
    areas = {s['name']:s['area_m2'] for s in result['sources'] if s['group'] == 'roof'}
    g = result['geometry']
    lines = ['# Okna, dveře a dřevěné přesahy – kontrola sálání', '',
        '**12. 12. 2026. Výpočtový podklad pro PBŘ.** Střešní plášť se podle přijaté '
        'výjimky nezadává jako celá požárně otevřená plocha. Posuzují se otvory a '
        'odhalené části přesahů. Jde o výpočet sálání pro níže vymezené zdroje, '
        'nikoli samostatné úplné nebo autorizované PBŘ.', '',
        '## Geometrie a návrhový požár', '',
        f'- Přesah za hotovou fasádu: okap {g["eave_projection_from_finished_wall_m"]*1000:.0f} mm, '
        f'štít {g["gable_projection_from_finished_wall_m"]*1000:.0f} mm.',
        '- Deset otvorů je převzato z aktuálního IFC. Jejich zatížení je pᵥ = 40 kg/m².',
        '- Šest svislých okrajových profilů vychází z geometrie 22 modelovaných prken '
        'a lemovacích prvků. Profily jednotlivých stran a střešních sklonů jsou '
        'nahrazeny jejich konvexními obálkami. Červené lemování je také zahrnuto jako '
        'hořlavé; jeho případná nehořlavost se nevyužívá.',
        '- Spodní povrch pokrývá celý půdorys přesahů mimo hotové fasády. Je veden '
        'po dolní obálce objemu střechy, odvozené od roviny vnitřního podhledu a '
        'vodorovného okapového řezu. Nejde o tvrzení, že zde v modelu či stavbě '
        'existuje Fermacell. Jde o náhradní plně sálající spodní uzavření; mezery '
        'mezi krokvemi ani dutiny nepřinášejí snížení.',
        f'- Celková plocha okrajových a spodních zdrojů je **{f(sum(areas.values()))} m²**. '
        'Její skutečné prostorové polohy a normály jsou zachovány; celé štítové '
        'trojúhelníky ani svislé plochy od okapu po hřeben se jako zdroje nepřidávají.',
        f'- Návrhový tok všech zdrojů je **{f(result["edge_flux_kw_m2"])} kW/m²**, '
        'stejný jako u plně otevřeného otvoru při pᵥ = 40 kg/m². Nejde o naměřenou '
        'vlastnost konkrétního dřeva nebo o výpočet doby prohoření prken.',
        f'- Dodatečná zátěžová varianta zvyšuje pouze tok přesahů na '
        f'**{f(result["stress_edge_flux_kw_m2"])} kW/m²**. Nejde o novou normovou klasifikaci.',
        '- Všechny zdroje se uvažují současně při jedné společné výšce příjmu. '
        'Sčítají se jednotlivé horní meze přes natočení svislé přijímací plochy. '
        'Není uplatněno stínění domem, krytinou, terénem ani opěrnou zdí nebo omezení '
        'na výšku konkrétního sousedního okna.', '',
        '## Půdorysná obálka při 18,5 kW/m²', '',
        f'Vzdálenosti od hotových fasád zahrnují vnější numerický přídavek '
        f'**{f(result["allowance_m"])} m**. Pro porovnání se stejnou sítí a přídavkem '
        'je uveden také výpočet samotných otvorů; není to změna vstupních rozměrů oken.', '',
        '| Směr od domu | Pouze otvory | Otvory + přesahy | Zátěžová varianta |',
        '|---|---:|---:|---:|']
    for key,label in (('east','Východ'),('west','Západ / vstup'),('street','Ulice'),('garden','Zahrada')):
        values = [f(cases[k]['distances_from_facades_m'][key]) for k in ('windows','combined','stress')]
        lines.append(f'| {label} | {values[0]} m | **{values[1]} m** | {values[2]} m |')
    lines += ['', '## Vztah k okolí', '',
        '| Varianta | Přesah mimo vlastní parcely | Průnik do sousedních budov |',
        '|---|---:|---|']
    for key,label in (('combined','Návrhová'),('stress','Zátěžová')):
        c = cases[key]
        hits = ', '.join(n['parcel'] for n in c['neighbours'] if n['intersects']) or 'Žádný'
        lines.append(f'| {label} | {f(c["outside_owned_parcels_m2"])} m² | {hits} |')
    lines += ['', '| Sousední dům | Mezera k návrhové obálce | Mezera k zátěžové obálce |',
              '|---|---:|---:|']
    for a,b in zip(cases['combined']['neighbours'],cases['stress']['neighbours']):
        lines.append(f'| Parcela {a["parcel"]} | {f(a["clearance_m"])} m | {f(b["clearance_m"])} m |')
    clear = all(cases[k]['outside_owned_parcels_m2'] < .005 and
                not any(n['intersects'] for n in cases[k]['neighbours']) for k in ('combined','stress'))
    lines += ['', ('**Výsledek:** obě posuzované obálky se vejdou na vlastní parcely '
        'a neprotínají katastrální obrysy sousedních domů. Pro tento výpočet sálání '
        'není nutná změna dřevěných přesahů.' if clear else
        '**Výsledek:** alespoň jedna varianta přesahuje vlastní parcely nebo '
        'protíná sousední budovu; před uzavřením návrhu je nutné vyřešit tento přesah.'), '',
        '## Odpadávání a rozsah závěru', '',
        'Střecha má sklon přibližně 36° a vyložení okrajů je menší než 1 m. '
        'Publikovaná pomůcka uvádí výjimku z posuzování odpadávání pro střešní '
        'pláště do 45° a římsy s hořlavým obkladem s vyložením nejvýše 1 m. '
        'To je samostatný důvod, nikoli výsledek radiační integrace. '
        '[ČVUT, kapitola 6, strana 5](https://kps.fsv.cvut.cz/upload/files/kp7a_5-.pdf#page=5).', '',
        'Zůstává samostatné působení požáru sousedních staveb směrem k domu, '
        'požadavky na únik a požární odolnost nosné konstrukce. Výpočet neurčuje '
        'tvar plamenů ani nedokládá klasifikaci výrobku či sestavy. Katastrální '
        'obrysy sousedů neobsahují nezaměřené přesahy jejich střech.', '',
        '## Numerická kontrola', '',
        'Polohové faktory polygonů jsou integrovány analyticky pomocí sférické '
        'hranice. Záporné kosiny příjmu se ořezávají v geometrii zdroje. Pokud '
        'nelze přímo použít výsledný vektor, vzorkování natočení po 10° má '
        'dodatečnou horní mez 1/cos(5°), nejvýše +0,382 %. Samostatné zdroje '
        'mohou mít různá nejhorší natočení; jejich součet je horním odhadem '
        'jediné společné svislé přijímací plochy.', '',
        'Hrubá síť XY/Z = 0,20/0,10 m; jemnější 0,10/0,05 m. '
        'Rozsah přijímacích výšek je odvozen i z horní meze součtu výkonů '
        'zdrojů, aby se nevynechalo maximum pod spodním povrchem. '
        'Výpočetní zkrácení používá horní meze plocha/vzdálenost a oba '
        'kosiny; přeskočí jen příspěvky, které nemohou překonat již dosaženou mez.', '',
        'Hausdorffova změna obálek při zjemnění: '+', '.join(
            f'{key} {value:.3f} m' for key,value in result['mesh_change_m'].items())+'. '
        'Numerický přídavek nekryje chyby fyzikálních vstupů.', '',
        '```bash',
        'MPLCONFIGDIR=/tmp/pbr-roof-matplotlib OPENBLAS_NUM_THREADS=1 .venv-pdf/bin/python pbr_overhangs.py',
        '.venv-pdf/bin/python -m unittest test_pbr_review test_pbr_overhangs test_pbr_distances test_pbr_roof_refined test_pbr_roof_sensitivity',
        '```', '',
        '[Porovnávací mapa PDF](build/house2/pbr_overhangs.pdf) · '
        '[Editovatelná mapa SVG](build/house2/pbr_overhangs.svg). '
        'Podrobné zdroje, otisky vstupů a kontury: `build/house2/pbr_overhangs.json`; '
        'pole a výšky maxim: `build/house2/pbr_overhangs.npz`.', '',
        '## Kontrolní příloha pro specialistu', '',
        'D.3-02 kapitola 8 obsahuje očíslované zdroje, geometrii, původ 101,87 kW/m² '
        'a rozpis příspěvků ve čtyřech kontrolních bodech. Vedle zdrojového Markdownu '
        'je `D.3-02. Kontrola sálání.xlsx`, bez maker a externích dat, s editovatelnými '
        'vstupy a viditelnými vzorci. Sešit po změně vstupů přepočítá zadané body; '
        'nepřekreslí celou obálku. Používá 36 azimutů a horní mez max/cos(5°) u '
        'všech ploch, takže vůči přímému analytickému maximu může přidat nejvýše 0,382 %.', '',
        'Přílohu lze obnovit z hotového výpočtu bez regenerace IFC a celé sítě:', '',
        '```bash',
        'MPLCONFIGDIR=/tmp/pbr-roof-matplotlib OPENBLAS_NUM_THREADS=1 .venv-pdf/bin/python pbr_review.py',
        '# Ověření součtů po nezávislém přepočtení souboru v Excelu/LibreOffice:',
        '.venv-pdf/bin/python pbr_review.py --verify /cesta/k/prepoctenemu-sesitu.xlsx',
        '```', '']
    (ROOT/'pbr_overhangs.md').write_text('\n'.join(lines))


def publish(result, *, write_reports=True):
    """Append the timber check and publish its combined situation, preserving prose.

    The opening-only tables remain labelled as such; they are useful controls.
    Repeated publication replaces only the generated overhang blocks.
    """
    from pbr_distances import (FOLDER, WORK_DIR, CALC_TITLE, render_drawing,
                               rounded_up, fmt)
    from pdf_utils import markdown_to_pdf
    cases = result['cases']
    combined = cases['combined']
    edge_area = sum(s['area_m2'] for s in result['sources'] if s['group'] == 'roof')
    openings,w,d = read_openings()
    work = ROOT/WORK_DIR
    current = json.loads((work/'pbr_odstupy.json').read_text())
    if current['openings'] != [asdict(o) for o in openings]:
        raise ValueError('Opening inventory changed; run pbr_distances.py before publishing overhangs')
    mapped = dict(east=combined['distances_from_facades_m']['east'],
                  entry=combined['distances_from_facades_m']['west'],
                  street=combined['distances_from_facades_m']['street'],
                  garden=combined['distances_from_facades_m']['garden'])
    rows = ['| Směr od hotové fasády | Otvory + dřevěné přesahy [m] |', '|---|---:|']
    for key,label in (('east','Východní fasáda'),('entry','Boční vstupní fasáda'),
                      ('street','Uliční fasáda'),('garden','Zahradní fasáda')):
        rows.append(f'| {label} | **{fmt(rounded_up(mapped[key]))}** |')
    table = '\n'.join(rows)
    a,b = '[pbr-overhang-results-start]: #','[pbr-overhang-results-end]: #'

    def replace_block(document, body, *, after=None):
        block = a+'\n\n'+body.strip()+'\n\n'+b
        if a in document:
            if document.count(a) != 1 or document.count(b) != 1:
                raise ValueError('Ambiguous overhang results block')
            return re.sub(re.escape(a)+'.*?'+re.escape(b),lambda _:block,document,count=1,flags=re.S)
        if after is not None:
            if document.count(after) != 1:
                raise ValueError('Cannot locate insertion point for overhang results')
            return document.replace(after,after+'\n\n'+block,1)
        return document.rstrip()+'\n\n'+block+'\n'

    clear = combined['outside_owned_parcels_m2'] < .005 and not any(
        n['intersects'] for n in combined['neighbours'])
    stress_clear = cases['stress']['outside_owned_parcels_m2'] < .005 and not any(
        n['intersects'] for n in cases['stress']['neighbours'])
    verdict = ('Společná návrhová obálka se vejde na pozemky stavebníka a '
               'neprotíná katastrální obrysy sousedních budov.' if clear else
               'Společná obálka přesahuje vlastní pozemky nebo protíná sousední budovu; '
               'přesah musí být vyřešen před dokončením PBŘ.')
    body = ('**Společná obálka otvorů a dřevěných přesahů.** Výše uvedená tabulka '
        'otvorů je kontrolou samotných oken, dveří a vrat. Pro zakreslení D.3-03 '
        'se použije následující rozšířená obálka, zahrnující také okrajová prkna '
        'a plnou náhradní spodní plochu přesahů. Střešní plášť jako celek '
        'zůstává vyňat podle čl. 8.15.4 b)1) ČSN 73 0802.\n\n'+table+'\n\n'
        'Vzdálenosti obsahují numerický přídavek 0,20 m a zaokrouhlení nahoru '
        'na 0,05 m. Podrobnosti výpočtu přesahů obsahuje kapitola 7 D.3-02; '
        'kapitola 8 obsahuje označené zdroje, souřadnice, vzorce a kontrolní součty '
        'pro reprodukci v tabulkovém procesoru. '+verdict)
    main_source = FOLDER/'src'/'D.3-01. Požárně bezpečnostní řešení.md'
    doc = main_source.read_text()
    doc = replace_block(doc,body,after='[pbr-opening-tables-end]: #')
    doc = doc.replace('Odhalené dřevěné okraje a přesahy se hodnotí samostatně.',
        'Sálání odhalených okrajů a přesahů je zahrnuto ve společné obálce podle kapitoly 7 a D.3-02.')
    doc = doc.replace('Samostatně navazuje posouzení odhalených dřevěných okrajů a přesahů střechy včetně případného dopadu hořících částí; tyto prvky nejsou zahrnuty do obálky otvorů v D.3-02/03.',
        'Odhalená okrajová prkna a plná spodní obálka přesahů jsou zahrnuty ve společném výpočtu sálání. '
        'Sklon střechy je přibližně 36° a vyložení za hotovou fasádu je 390 mm u okapu a 165 mm u štítu. '
        'Uplatní se výjimka z hodnocení odpadávání podle poznámky k čl. 10.4.7 ČSN 73 0802 '
        'pro střešní pláště do 45° a římsy s hořlavým obkladem s vyložením nejvýše 1 m.')
    doc = doc.replace('Vypočtená obálka sálání z oken, dveří a garážových vrat nezasahuje na sousední pozemky ani do katastrálních obrysů sousedních budov. Tento výsledek se vztahuje k uvedeným sálavým zdrojům; konečné vymezení PNP zahrne navazující posouzení okrajů a přesahů a působení požáru od sousedních staveb.',
        verdict+' Výsledek se vztahuje k uvedeným sálavým zdrojům; samostatně zůstává '
        'působení požáru od sousedních staveb směrem k domu.')
    doc = re.sub(r'^\| K3 – Konečný PNP a sousedé \|.*$',
        '| K3 – Konečný PNP a sousedé | D.3-02/03 zahrnují otvory při pᵥ = 40 kg/m² i '
        'sálání okrajových prken a plné spodní obálky přesahů. Střešní plášť je vyňat podle '
        'čl. 8.15.4 b)1) ČSN 73 0802; sklon a vyložení splňují uvedenou výjimku z odpadávání. '
        'Dokončit opačný směr požáru včetně skutečných sousedních otvorů a přesahů střech, '
        'návaznost na únik a vliv plamenů. Katastrální obrys a fotografie nejsou náhradou těchto vstupů. |',
        doc,flags=re.M)
    doc = doc.replace('revize 11. 12. 2026','revize 12. 12. 2026').replace(
        '| Datum podkladu | 11. 12. 2026 |','| Datum podkladu | 12. 12. 2026 |')
    if write_reports:
        main_source.write_text(doc)

    calc_source = FOLDER/'src'/f'{CALC_TITLE}.md'
    doc = calc_source.read_text()
    appendix = ('## 7. Dřevěné přesahy – společná návrhová obálka\n\n'
        'Výše uvedené samostatné otvory a jejich společná obálka jsou kontrolní '
        'výpočty bez přesahů. Výkres D.3-03 zobrazuje rozšířený výpočet v této kapitole. '
        'Zatížení otvorů zůstává 40 kg/m²; střešní plášť jako celek se nepřidává.\n\n'
        'Z modelu jsou převzaty okrajové profily prken; obálky šesti stran zahrnují '
        'i lemování. Pod přesahy je pro výpočet přidán plný náhradní sálavý povrch '
        'na dolní hranici objemu střechy. Jde o výpočtovou obálku, nikoli nově navržený '
        'podhled. Mezery mezi krokvemi a stínění domem, krytinou, terénem či opěrnou '
        f'zdí se nevyužívají. Celková sálavá plocha těchto zdrojů je **{fmt(edge_area)} m²**.\n\n'
        f'Tok přesahů je zvolen stejně jako u plně otevřených otvorů, **{fmt(result["edge_flux_kw_m2"])} kW/m²**. '
        'Nejde o naměřenou charakteristiku konkrétního dřeva. Polygonální faktory '
        'jsou integrovány analyticky v jejich skutečných rovinách. Příjem se maximalizuje '
        'přes výšku a sčítají se horní meze natočení svislé plochy jednotlivých zdrojů. '
        'Záporné kosiny příjmu jsou oříznuty; vzorkované natočení má dodatečnou '
        'horní mez nejvýše +0,382 %.\n\n'+table+'\n\n'
        'Jemnější síť má XY = 0,10 m a Z = 0,05 m. Změna společné obálky '
        f'proti XY = 0,20 m a Z = 0,10 m je **{fmt(result["mesh_change_m"]["combined"],3)} m**. '
        'Použit je vnější přídavek **0,20 m** a zaokrouhlení nahoru na 0,05 m.\n\n'+verdict+'\n\n'
        '| Sousední dům | Mezera k rozšířené obálce |\n|---|---:|\n'+
        '\n'.join(f'| Parcela {n["parcel"]} | {fmt(n["clearance_m"])} m |' for n in combined['neighbours'])+
        '\n\nDodatečná zátěžová varianta zvýší pouze tok přesahů na **150 kW/m²**. '
        f'Tato obálka má přesah mimo vlastní parcely **{fmt(cases["stress"]["outside_owned_parcels_m2"])} m²**. '+
        ('Ani zátěžová obálka neprotíná sousední domy. ' if stress_clear else
         'Zátěžová varianta vyžaduje samostatné vyřešení přesahu. ')+
        ('Pro uvedené radiační vstupy není nutné měnit dřevěné provedení přesahů. ' if clear else
         'Návrhový přesah obálky musí být vyřešen před dokončením PBŘ. ')+
        'Odpadávání se podle sklonu a vyložení řeší '
        'výjimkou uvedenou v kapitole 7 D.3-01.\n\n'
        'Výpočet neřeší tvar plamenů, konkrétní únikové podmínky nebo opačný '
        'směr požáru od sousedů; nejde o výrobkovou požární klasifikaci.')
    doc = replace_block(doc,appendix)
    doc = doc.replace('| Okraje a přesahy střechy | Samostatné navazující posouzení; nejsou zahrnuty do obálky otvorů |',
        '| Okraje a přesahy střechy | Zahrnuty v rozšířené obálce podle kapitoly 7; původní tabulky otvorů zůstávají kontrolní |')
    doc = doc.replace('Samostatně navazuje posouzení odhalených dřevěných okrajů a přesahů, případného dopadu hořících částí, vlivu plamenů, požáru sousedních staveb a požadavků na únik osob.',
        'Okraje a spodní obálka přesahů jsou zahrnuty v rozšířeném výpočtu kapitoly 7. '
        'Odpadávání se řeší podle sklonu a vyložení v D.3-01. Samostatně zůstává '
        'vliv plamenů, požár sousedních staveb a požadavky na únik osob.')
    doc = doc.replace('odhalené okraje a přesahy se hodnotí samostatně.',
        'odhalené okraje a přesahy jsou zahrnuty v kapitole 7.')
    doc = doc.replace('odhalené okraje a přesahy, případné další zdroje a dopad hořících částí,',
        'výpočet přesahů v kapitole 7, případné další zdroje a dopad hořících částí,')
    doc = re.sub(r'^Datum: .*$', 'Datum: 12. 12. 2026',doc,count=1,flags=re.M)
    if write_reports:
        calc_source.write_text(doc)
        markdown_to_pdf(main_source,FOLDER/'D.3-01. Požárně bezpečnostní řešení.pdf')
        markdown_to_pdf(calc_source,FOLDER/f'{CALC_TITLE}.pdf')

    f = result['geometry']['facade_thickness']
    house = box(-f,-f,w+f,d+f)
    site = prepare_site(w,d)
    published = {**current, 'facade_distances_m':mapped,
        'facade_planes_m':dict(east=-f,entry=w+f,street=-f,garden=d+f),
        'overhangs':dict(edge_flux_kw_m2=result['edge_flux_kw_m2'],area_m2=edge_area,
                         sources=[s for s in result['sources'] if s['group'] == 'roof']),
        'geometry_model_m':combined['geometry_model'], 'geometry_local_m':combined['geometry_map'],
        'outward_numerical_allowance_m':result['allowance_m'],
        'grid_xy_m':result['grid_xy_m'],'grid_z_m':result['grid_z_m'],
        'mesh_change_m':result['mesh_change_m']['combined'],
        'roof_edges_assessment':'included as IFC fascia bounds and full lower overhang skin',
        'outside_site_area_m2':combined['outside_owned_parcels_m2'],
        'opening_only_sensitivity_distances_m':current.get('opening_only_sensitivity_distances_m') or current['sensitivity_distances_m']}
    published.pop('sensitivity_distances_m',None)
    for n in published['neighbours']:
        new = next(v for v in combined['neighbours'] if v['parcel'] == n['parcel'])
        n['radiation_gap_m'],n['intersects_radiation'] = new['clearance_m'],new['intersects']
    (work/'pbr_odstupy.json').write_text(json.dumps(published,ensure_ascii=False,indent=2)+'\n')
    render_drawing(published,site,transformed_geometry(house,site['placed']),
                   shape(combined['geometry_map']),openings)


def main(*, write_reports=True):
    source,ifc = ROOT/'house2.py',ROOT/'house2.ifc'
    openings,width,depth = read_openings(ifc,source)
    edges,geometry = read_edge_sources(ifc,source,width,depth)
    sources = opening_sources(openings)+edges
    print('Sources:',len(sources),'edge area:',sum(s.area for s in edges),flush=True)
    print('Coarse XY 0.20 / Z 0.10 m',flush=True)
    coarse,_ = calculate(sources,width,depth,.20,.10)
    print('Fine XY 0.10 / Z 0.05 m',flush=True)
    fine,raster = calculate(sources,width,depth,.10,.05)
    changes = {k:coarse[k].hausdorff_distance(fine[k]) for k in fine}
    if max(changes.values()) > .15:
        raise ValueError(f'Grid refinement exceeds tolerance: {changes}')
    f = geometry['facade_thickness']
    house,roof = box(-f,-f,width+f,depth+f),box(*geometry['roof_bounds'])
    site = prepare_site(width,depth)
    cases = evaluate(fine,house,roof,site,.20)
    result = dict(status='opening + timber-overhang radiation study; not final PNP',
        geometry=geometry, allowance_m=.20, grid_xy_m=.10, grid_z_m=.05, mesh_change_m=changes,
        selected_fire_load_kg_m2=DESIGN_FIRE_LOAD, edge_flux_kw_m2=emitted_flux(DESIGN_FIRE_LOAD),
        stress_edge_flux_kw_m2=STRESS_EDGE_FLUX, critical_flux_kw_m2=CRITICAL_FLUX,
        receiver_height_limits_m=[float(height_samples(sources,.05)[0]),float(height_samples(sources,.05)[-1])],
        sources=[{**asdict(s),'area_m2':s.area} for s in sources],cases=cases,
        source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,ifc)},
        assumptions=['Roof covering/assembly excluded under the adopted roof exemption.',
            'Outer board silhouettes extracted from IFC; red trims included as timber conservatively.',
            'Full underside skin at the lower roof-volume limit outside finished facades, including voids.',
            'All edge/underside faces assigned the opening design-fire irradiance; not a measured timber value.',
            'One shared receiver height; sum of individually bounded vertical receiving orientations.',
            'No shadowing by house, roof, retaining wall or terrain; no neighbour-height benefit.',
            'Stress case raises only overhang emission to 150 kW/m2.',
            'No flame-shape, escape-route, reverse-neighbour or final normative classification assessment.'])
    result['outside_area_by_parcel_m2'] = {k:parcel_impacts(shape(v['outside_geometry_map']),site)
                                         for k,v in cases.items()}
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    OUTPUT.with_suffix('.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    if write_reports:
        write_notes(result)
    x,y,values,heights = raster
    np.savez_compressed(OUTPUT.with_suffix('.npz'),x=x,y=y,**values,maximizing_height=heights['combined'])
    plot_results(result,house,roof,site,output=OUTPUT,
        baseline=shape(cases['stress']['geometry_map']),
        title='Okna, dveře a dřevěné přesahy – obálka sálání\n'
              'Skutečné okrajové profily + plná spodní obálka přesahů; bez celé střechy',
        legend_labels=dict(windows='Okna a dveře, 40 kg/m²',combined='Otvory + přesahy, 101,87 kW/m²',
                           baseline='Zátěžová varianta přesahů 150 kW/m²'))
    for k,c in cases.items():
        print(k,json.dumps({key:value for key,value in c.items() if not key.startswith('geometry')
                            and not key.startswith('outside_geometry')},ensure_ascii=False),flush=True)
    print('Mesh changes:',changes,flush=True)
    print('Parcel impacts:',result['outside_area_by_parcel_m2'],flush=True)
    print('Outputs:',OUTPUT,flush=True)
    publish(result, write_reports=write_reports)
    if write_reports:
        from pbr_review import main as publish_review
        publish_review()


if __name__ == '__main__':
    main()
