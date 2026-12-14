"""Preliminary gravity loads on House 2 footings; no IFC or drawing changes.

Run with .venv-pdf/bin/python foundation_loads.py. The roof sub-process uses
.venv-roof3d, actual IFC connector positions, and both sliding/fixed seats.
This is a tributary-load estimate, not a foundation bearing/settlement design.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from contextlib import redirect_stdout
from dataclasses import asdict
import csv
import hashlib
from io import StringIO
import json
import math
from pathlib import Path
import runpy
import subprocess
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'build/house2'
GRAVITY = 9.81
# kN/m³; deliberately rounded working assumptions, not product declarations.
DENSITY = dict(concrete=25., filled_blocks=24., vpc_ground=20., vpc_upper=18.,
               porfix=6., base_course=18., timber=4.5, steel=78.5,
               fireboard=9., screed=22., eps=.30, wool=.60, gypsum_fibre=12., soil=20.)
FLOOR_LIVE = 3.0
STAIR_LIVE = 3.0
MIAKO_DEAD = 3.28  # 210 mm, 500 mm spacing; also conservatively used for 625 mm.
FOOTINGS = (
    ('east', 'Východní obvodová', 'wall_basement_east'),
    ('west', 'Západní obvodová', 'wall_basement_west'),
    ('front', 'Uliční obvodová', 'wall_basement_front'),
    ('back', 'Zahradní obvodová', 'wall_basement_back'),
    ('s03_s04', 'S.03–S.04', 'wall_basement_s03_s04'),
    ('s04_s05', 'S.04–S.05', 'wall_basement_s04_s05'),
    ('garden_rooms', 'Příčná stěna zahradních pokojů', 'wall_basement_garden_rooms'),
    ('s01_s02', 'S.01–S.02', 'wall_basement_s01_s02'),
)


def support_fractions(x, left, right):
    """Two simply-supported reactions; clipped only for a bearing overhang."""
    if right <= left:
        raise ValueError('Support stations must increase')
    t = min(1., max(0., (x-left)/(right-left)))
    return 1-t, t


def roof_calculation(output):
    from roof_frame_3d_house2 import Layout, Settings, build_roof_model, solve_roof_model, support_rows
    cases = {}
    for label, stiffness in (('sliding', 0.), ('fixed', None)):
        settings = Settings(roof_mass=150., roof_mass_outside_supports_factor=1.,
                            snow_load=1.5, gravity=GRAVITY, rafter_connectors=False,
                            horizontal_stiffness_kn_mm=stiffness)
        layout = Layout.from_house(ROOT/'house2.py', settings.rafter_material,
            settings.beam_material, saddles=settings.saddles, wall_bearings=settings.wall_bearings,
            saddle_contact_points=settings.saddle_contact_points,
            rafter_connectors=settings.rafter_connectors)
        roof = build_roof_model(layout, settings)
        equilibrium = solve_roof_model(roof)
        rows = [r for r in support_rows(roof) if r['combination'] in ('SLS_dead', 'SLS_symmetric')]
        cases[label] = dict(settings=asdict(settings), reactions=rows, equilibrium=equilibrium,
            source_sha256=hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest(),basis_version=1,
            calculation_sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                (Path(__file__),ROOT/'roof_frame_3d_house2.py',ROOT/'roof_frame_3d.py',ROOT/'materials.py')})
        print('Roof reactions completed:', label, flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(cases, indent=2)+'\n')


def plan_cells(poly, step=.10):
    """Exact clipped cell areas; centroid quadrature for support allocation."""
    from shapely.geometry import box
    if poly.is_empty:
        return
    x0,y0,x1,y1=poly.bounds
    for ix in range(math.floor(x0/step), math.ceil(x1/step)):
        for iy in range(math.floor(y0/step), math.ceil(y1/step)):
            part = poly.intersection(box(ix*step,iy*step,(ix+1)*step,(iy+1)*step))
            if part.area > 1e-10:
                yield part.centroid.x, part.centroid.y, part.area


def shared_areas(polygons):
    """Split overlapping foundation bearing areas equally, preserving their union."""
    from shapely.ops import polygonize, unary_union
    result=defaultdict(float)
    boundaries=unary_union([p.boundary for p in polygons.values()])
    for part in polygonize(boundaries):
        point=part.representative_point()
        keys=[k for k,p in polygons.items() if p.covers(point)]
        for key in keys: result[key]+=part.area/len(keys)
    if abs(sum(result.values())-unary_union(list(polygons.values())).area)>1e-7:
        raise ValueError('Footing area double count')
    return dict(result)


class Estimate:
    def __init__(self, v, grid=.10):
        import ifcopenshell.geom
        import ifcopenshell.util.element as element
        from shapely.geometry import LineString, Polygon
        self.v, self.element, self.grid = v, element, grid
        self.settings = ifcopenshell.geom.settings()
        self.settings.set(self.settings.USE_WORLD_COORDS, True)
        self.mesh_cache, self.terms, self.footings = {}, [], {}
        self.wall_keys = {}
        for key,label,name in FOOTINGS:
            wall = v[name]
            a,b = map(tuple, (wall.start,wall.end))
            footing = v['footings_by_source_wall'][wall.GlobalId]
            from foundations import strip_footing_footprint
            poly = strip_footing_footprint(footing)
            props = element.get_pset(footing, 'BBIM_StripFooting')
            self.footings[key] = dict(label=label,wall=wall,footing=footing,line=LineString((a,b)),
                polygon=poly,width=props['Width'],length=wall.length,
                axis=0 if abs(a[0]-b[0])>abs(a[1]-b[1]) else 1)
            self.wall_keys[wall.id()]=key
            self.wall_keys[wall.source_wall.id()]=key
        pad=v['chimney_footing'];poly=self.footprint(pad)
        self.footings['chimney']=dict(label='Samostatná patka komína',polygon=poly,footing=pad,
            width=poly.bounds[2]-poly.bounds[0],length=poly.bounds[3]-poly.bounds[1],axis=None)
        self.bays = {}
        for level,slabs in (('ground',v['basement_ceiling_slabs']),('upper',v['ceiling_slabs'])):
            self.bays[level] = []
            for slab in slabs:
                poly = Polygon(slab.footprint)
                beam_axis=0 if abs(slab.end[0]-slab.start[0])>abs(slab.end[1]-slab.start[1]) else 1
                ends=sorted((slab.start,slab.end),key=lambda p:p[beam_axis])
                supports=[self.nearest(p, axis=1-beam_axis) for p in ends]
                stations=[self.footings[k]['line'].centroid.coords[0][beam_axis] for k in supports]
                if stations[1] <= stations[0]:
                    raise ValueError((slab.Name,supports,stations))
                self.bays[level].append(dict(slab=slab,polygon=poly,axis=beam_axis,
                    supports=supports,stations=stations))

    def mesh(self, product):
        import ifcopenshell.geom
        import ifcopenshell.util.shape
        import numpy as np
        if product.id() not in self.mesh_cache:
            shape = ifcopenshell.geom.create_shape(self.settings, product)
            verts=np.asarray(shape.geometry.verts).reshape(-1,3).copy()
            faces=np.asarray(shape.geometry.faces).reshape(-1,3).copy()
            volume=float(ifcopenshell.util.shape.get_volume(shape.geometry))
            self.mesh_cache[product.id()] = (verts,faces,volume)
        return self.mesh_cache[product.id()]

    def footprint(self, product):
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
        verts,faces,_=self.mesh(product)
        triangles=[Polygon(verts[f,:2]) for f in faces]
        return unary_union([p for p in triangles if p.area>1e-10])

    def nearest(self, point, axis=None):
        from shapely.geometry import Point
        return min((k for k,f in self.footings.items() if 'line' in f and (axis is None or f['axis']==axis)),
                   key=lambda k:self.footings[k]['line'].distance(Point(point)))

    def add(self, name, category, case, force, allocation):
        if abs(force)<1e-10:
            return
        if abs(sum(allocation.values())-1)>1e-8:
            raise ValueError(('Load allocation is not conservative',name,allocation))
        self.terms.append(dict(source=name,category=category,case=case,force_kN=float(force),
                               allocation={k:float(x) for k,x in allocation.items()}))

    def floor_allocation(self, level, point):
        from shapely.geometry import Point
        p=Point(point)
        # A load directly above a supporting masonry axis follows that wall.
        k=self.nearest(point)
        if self.footings[k]['line'].distance(p)<self.footings[k]['wall'].thickness/2-1e-8:
            return {k:1.}
        bay=min(self.bays[level],key=lambda b:b['polygon'].distance(p))
        fractions=support_fractions(point[bay['axis']],*bay['stations'])
        return dict(zip(bay['supports'],fractions))

    def area_load(self, poly, name, category, case, q, *, level=None, step=None, direct=None):
        allocation=defaultdict(float)
        for x,y,a in plan_cells(poly,self.grid if step is None else step):
            weights=direct((x,y)) if direct else self.floor_allocation(level,(x,y))
            for k,f in weights.items(): allocation[k]+=a*f
        if poly.area>1e-10:
            self.add(name,category,case,poly.area*q,{k:a/poly.area for k,a in allocation.items()})

    def line_load(self, wall, force, category, *, level):
        a=self.v['wall_body_centreline_point'](wall)
        # The helper returns the start; translation along the wall gives its midpoint.
        import numpy as np
        tangent=(np.asarray(wall.end)-wall.start)/wall.length
        a=np.asarray(a)
        weights=defaultdict(float)
        count=max(1,math.ceil(wall.length/.1))
        for i in range(count):
            point=a+tangent*wall.length*(i+.5)/count
            for k,w in self.floor_allocation(level,point).items(): weights[k]+=w/count
        self.add(wall.Name,category,'G',force,weights)

    def structural_walls(self):
        v=self.v
        for key,_,name in FOOTINGS:
            wall=v[name];vol=self.mesh(wall)[2]
            self.add(wall.Name,'Suterénní nosné stěny','G',vol*DENSITY['filled_blocks'],{key:1.})
        ground_ids={w.id() for w in v['ground_load_bearing_walls']}
        exterior_ids={v[k].id() for k in ('wall_front_g','wall_back_g','wall_east_g','wall_west_g')}
        upper_ext={w.id() for w in v['upper_exterior_walls']}
        # Determine upper masonry by material rather than mutable variable names.
        for wall in v['house'].model.by_type('IfcWall'):
            storey=self.element.get_container(wall)
            if not storey or storey.id() not in (v['ground'].element.id(),v['upper'].element.id()):
                continue
            material=self.element.get_material(wall,should_skip_usage=True)
            materials=' '.join(layer.Material.Name for layer in getattr(material,'MaterialLayers',()))
            vol=self.mesh(wall)[2]
            # Wrappers in the source globals retain geometry helpers.
            wrapper=next((x for x in v.values() if hasattr(x,'wrapped_data') and x.id()==wall.id()
                          and hasattr(x,'thickness')),None)
            if wrapper is None:
                raise ValueError('Missing source wall wrapper: '+wall.Name)
            wall=wrapper;area=vol/wall.thickness
            level='ground' if storey.id()==v['ground'].element.id() else 'upper'
            masonry=wall.id() in ground_ids or 'Porfix' in materials or 'VPC' in materials
            if masonry:
                base=0.
                if level=='ground':
                    base=min(vol,wall.length*wall.thickness*v['GROUND_WALL_BASE_COURSE_HEIGHT'])
                density=(DENSITY['porfix'] if 'Porfix' in materials else
                         DENSITY['vpc_ground' if level=='ground' else 'vpc_upper'])
                force=(vol-base)*density+base*DENSITY['base_course']
                # Two plaster faces internally; exterior insulation + finish on external walls.
                exterior=wall.id() in exterior_ids|upper_ext
                force+=area*(.18+.38 if exterior else .36)
                # Match parallel axes at the wall body's centroid. Using its
                # start point can select the crossing wall at a shared corner.
                wall_axis=0 if abs(wall.end[0]-wall.start[0])>abs(wall.end[1]-wall.start[1]) else 1
                key=self.wall_keys.get(wall.id(),self.nearest(
                    self.footprint(wall).centroid.coords[0],axis=wall_axis))
                self.add(wall.Name,'Zdivo a povrchové vrstvy','G',force,{key:1.})
            else:
                self.line_load(wall,area*.35,'SDK příčky',level=level)
        # Foundations' short infill walls at the lowered street step.
        for wall in v['foundation_walls_below_base_plate']:
            key=self.nearest(self.footprint(wall).centroid.coords[0])
            self.add(wall.Name,'Podezdívka stupně základů','G',self.mesh(wall)[2]*DENSITY['filled_blocks'],{key:1.})
        for wall in v['basement_insulated_linings']:
            key=self.nearest(self.footprint(wall).centroid.coords[0])
            self.add(wall.Name,'Suterénní předstěny','G',self.mesh(wall)[2]/v['BASEMENT_LINING_THICKNESS']*.25,{key:1.})

    def floors(self):
        v=self.v
        for level,bays in self.bays.items():
            for bay in bays:
                slab=bay['slab']
                poly=bay['polygon'].difference(v['chimney_ceiling_opening_region'])
                self.area_load(poly,slab.Name,'MIAKO stropy','G',MIAKO_DEAD,level=level)
            floor_list=v['ground_room_floors' if level=='ground' else 'upper_room_floors']
            for entry in floor_list:
                floor=entry[0] if isinstance(entry,tuple) else entry
                poly=self.footprint(floor)
                wool=min(.03,floor.insulation_thickness)
                q=(floor.buildup_thickness*DENSITY['screed']+wool*DENSITY['wool']
                   +(floor.insulation_thickness-wool)*DENSITY['eps'])
                # Floor build-up contains the finish and screed: no duplicate extra finish.
                self.area_load(poly,floor.Name+' podlaha','Podlahové vrstvy','G',q,level=level)
                self.area_load(poly,floor.Name+' užitné','Užitné zatížení obytných podlaží','Q',FLOOR_LIVE,level=level)
        for group in ('basement_ring_beams','ground_ring_beams','upper_ring_beams'):
            for beam in v[group]:
                poly=self.footprint(beam);key=self.nearest(poly.centroid.coords[0])
                self.add(beam.Name,'Železobetonové věnce','G',self.mesh(beam)[2]*DENSITY['concrete'],{key:1.})

    def steel_and_stairs(self):
        v=self.v
        # These parts have a common east/west span, hence the same two strip supports.
        # Include every non-MIAKO steel HEB and its concrete infill exactly once.
        for beam in v['house'].model.by_type('IfcBeam'):
            if not (beam.ObjectType or '').startswith('HEB') and not (beam.Name or '').startswith('Concrete infill -'):
                continue
            verts,_,vol=self.mesh(beam)
            point=verts.mean(axis=0)[:2]
            ends=((float(verts[:,0].min()),float(point[1])),(float(verts[:,0].max()),float(point[1])))
            ks=[self.nearest(p,axis=1) for p in ends]
            density=DENSITY['concrete'] if beam.Name.startswith('Concrete infill -') else DENSITY['steel']
            self.add(beam.Name,'Ocelové HEB a betonová výplň','G',vol*density,{k:ks.count(k)/2 for k in set(ks)})
        for part in (*v['stair_landing_fireboards'],*v['stair_landing_padstones']):
            verts,_,vol=self.mesh(part);p=verts.mean(axis=0)[:2]
            ks=[self.nearest((verts[:,0].min(),p[1]),axis=1),self.nearest((verts[:,0].max(),p[1]),axis=1)]
            density=DENSITY['concrete'] if 'padstone' in part.Name else DENSITY['fireboard']
            self.add(part.Name,'Podesta – obklady a uložení','G',vol*density,{k:ks.count(k)/2 for k in set(ks)})
        flights=(v['lower_stairs'],v['upper_stairs'],v['basement_upper_stairs'])
        flight_weights={}
        for flight in flights:
            # Stair reactions: half onto the middle landing, half onto the floor at the other end.
            middle={k:.5 for k in ('s04_s05','west')}
            level='ground' if flight is v['lower_stairs'] or flight is v['basement_upper_stairs'] else 'upper'
            endpoint=flight.start if flight is v['lower_stairs'] else flight.end
            other=self.floor_allocation(level,endpoint)
            weights=defaultdict(float)
            for alloc in (middle,other):
                for k,f in alloc.items(): weights[k]+=.5*f
            flight_weights[flight.Name]=weights
            self.add(flight.Name+' stupnice','Schodiště','G',self.mesh(flight.flight)[2]*DENSITY['timber'],weights)
            self.add(flight.Name+' užitné','Schodiště','Q',flight.width*flight.length*STAIR_LIVE,weights)
        for part in v['steel_stair_frame_components']:
            mat=self.element.get_material(part,should_skip_usage=True)
            name=getattr(mat,'Name','')
            density=DENSITY['steel'] if name=='Structural steel' else DENSITY['timber'] if name=='Wood' else DENSITY['fireboard']
            weights=next(w for prefix,w in flight_weights.items() if part.Name.startswith(prefix))
            self.add(part.Name,'Schodiště – IPE a obklady','G',self.mesh(part)[2]*density,weights)
        landing=v['middle_stair_landing']
        self.add(landing.Name,'Schodišťová podesta','G',self.mesh(landing)[2]*DENSITY['timber'],{'s04_s05':.5,'west':.5})
        self.add(landing.Name+' užitné','Schodišťová podesta','Q',self.footprint(landing).area*STAIR_LIVE,{'s04_s05':.5,'west':.5})
        # Floor-supported lower basement stairs are assigned with the basement slab below.
        cells=(*v['basement_split_stair_supports'],v['basement_lower_stairs'].flight,*v['basement_stair_landings'])
        for part in cells:
            mat=self.element.get_material(part,should_skip_usage=True)
            density=DENSITY['fireboard'] if 'PROMATECT' in getattr(mat,'Name','') else DENSITY['timber']
            self.area_load(self.footprint(part),part.Name,'Dolní suterénní schody','G',
                self.mesh(part)[2]*density/self.footprint(part).area,direct=self.ground_allocation)
        for flight in (v['basement_lower_stairs'],):
            self.area_load(self.footprint(flight.flight),flight.Name+' užitné','Dolní suterénní schody','Q',
                           STAIR_LIVE,direct=self.ground_allocation)
        for landing in v['basement_stair_landings']:
            self.area_load(self.footprint(landing),landing.Name+' užitné','Dolní suterénní schody','Q',
                           STAIR_LIVE,direct=self.ground_allocation)

    def ground_allocation(self, point):
        from shapely.geometry import Point
        p=Point(point)
        covered=[k for k,f in self.footings.items() if f['polygon'].covers(p)]
        return {k:1/len(covered) for k in covered} if covered else {'ground':1.}

    def ground_and_footings(self):
        from shapely.geometry import box
        from shapely.ops import unary_union
        v=self.v
        areas=shared_areas({k:f['polygon'] for k,f in self.footings.items()})
        union=unary_union([f['polygon'] for f in self.footings.values()])
        if abs(sum(areas.values())-union.area)>1e-7: raise ValueError('Footing area double count')
        for k,f in self.footings.items():
            f['effective_area']=areas[k]
            vol=self.mesh(f['footing'])[2]*areas[k]/f['polygon'].area
            self.add(f['footing'].Name,'Vlastní tíha základových pasů','G',vol*DENSITY['concrete'],{k:1.})
        plate=v['basement_base_plate']
        self.area_load(self.footprint(plate),plate.Name,'Základová deska','G',
                       v['BASEMENT_SLAB_THICKNESS']*DENSITY['concrete'],direct=self.ground_allocation)
        for floor in v['basement_room_floors']:
            poly=self.footprint(floor)
            q=.005*12
            for mat,t in v['BASEMENT_ROOM_FLOOR_LAYERS'][floor.room_id]:
                q+=t*(DENSITY['eps'] if mat in ('Polystyrene','PIR') else DENSITY['gypsum_fibre'] if mat=='Gypsum fibreboard' else DENSITY['screed'])
            self.area_load(poly,floor.Name+' podlaha','Suterénní podlahy','G',q,direct=self.ground_allocation)
            qlive=2.5 if floor.room_id=='S.03' else 3.
            live_poly=poly
            if floor.room_id=='S.05':
                live_poly=poly.difference(unary_union([self.footprint(v['basement_lower_stairs'].flight),
                    *(self.footprint(p) for p in v['basement_stair_landings'])]))
            self.area_load(live_poly,floor.Name+' užitné','Suterénní užitné','Q',qlive,direct=self.ground_allocation)
        # Vertical soil weight on exposed footing shoulders; not lateral earth pressure.
        envelope=self.footprint(plate)
        outside=envelope.buffer(v['EXTERIOR_XPS_INSULATION_THICKNESS']+v['FACADE_THICKNESS'],join_style=2)
        wall_shapes=unary_union([self.footprint(w) for w in v['foundation_walls_below_base_plate']])
        # Clip at the insulation boundary before quadrature; classifying whole
        # 100 mm cells by their centroids overcounts the narrow soil shoulders.
        soil=defaultdict(float)
        regions=(('inside',union.intersection(envelope).difference(wall_shapes)),
                 ('outside',union.difference(outside).difference(wall_shapes)))
        for kind,region in regions:
            for low,high,drop in ((-100,v['FOUNDATION_STREET_STEP_Y'],v['FOUNDATION_STREET_STEP_DROP']),
                                  (v['FOUNDATION_STREET_STEP_Y'],100,0.)):
                poly=region.intersection(box(-100,low,100,high))
                top=v['BASEMENT_SLAB_BOTTOM_Z']-drop
                for x,y,area in plan_cells(poly,self.grid):
                    height=drop
                    if kind=='outside':
                        tx=min(1.,max(0.,x/v['HOUSE_WIDTH']));ty=min(1.,max(0.,y/v['HOUSE_DEPTH']))
                        street=(1-tx)*v['TERRAIN_STREET_EAST_ELEVATION']+tx*v['TERRAIN_STREET_WEST_ELEVATION']
                        garden=(1-tx)*v['TERRAIN_GARDEN_EAST_ELEVATION']+tx*v['TERRAIN_GARDEN_WEST_ELEVATION']
                        height=max(0.,v['earth_to_z']((1-ty)*street+ty*garden)-top)
                    for k,f in self.ground_allocation((x,y)).items():soil[k]+=area*height*DENSITY['soil']*f
        for k,force in soil.items():
            self.add('Zemina nad rozšířením pasu '+k,'Zemina nad pasy','G',force,{k:1.})

    def equipment_and_chimney(self):
        v=self.v
        for name,point,weight in (
            ('Plný zásobník TV 400 l',(v['bathroom_services_center_x'],v['bathroom_tuv_center_y']),5.0),
            ('Hydrobox a buffer s vodou',v['bathroom_hydrobox_center'],1.5),
            ('Kamna nad rámec užitného zatížení',self.footprint(v['kamna']).centroid.coords[0],2.0),
        ):
            self.add(name,'Technologie a kamna','G',weight,self.floor_allocation('upper' if 'Kamna' in name else 'ground',point))
        # Explicit glazing/door allowance; masonry volumes already have openings removed.
        model=v['house'].model
        for product in (*model.by_type('IfcWindow'),*model.by_type('IfcDoor')):
            rels=product.FillsVoids
            if not rels or not rels[0].RelatingOpeningElement.VoidsElements: continue
            wall=rels[0].RelatingOpeningElement.VoidsElements[0].RelatingBuildingElement
            if not wall.is_a('IfcWall'): continue
            h,w=product.OverallHeight,product.OverallWidth
            if not h or not w: continue
            if wall.id() in self.wall_keys: alloc={self.wall_keys[wall.id()]:1.}
            else:
                storey=self.element.get_container(wall)
                if storey and storey.id()==v['upper'].element.id():
                    alloc={self.nearest(self.footprint(wall).centroid.coords[0]):1.}
                else:
                    alloc=self.floor_allocation('ground',self.footprint(wall).centroid.coords[0])
            self.add(product.Name,'Okna a dveře','G',h*w*.5,alloc)
        # 0.50 × 0.40 m system chimney: adopted assembled mass 200 kg per metre.
        height=v['chimney'].height
        self.add('Komín Schiedel – odhad 200 kg/m','Komín','G',height*.2*GRAVITY,{'chimney':1.})
        for name in ('wall_plate_east','wall_plate_west'):
            member=v[name];k='east' if name.endswith('east') else 'west'
            self.add(member.Name,'Pozednice','G',self.mesh(member)[2]*DENSITY['timber'],{k:1.})

    def roof_allocations(self, data):
        results={}
        for variant,case in data.items():
            totals=defaultdict(lambda:defaultdict(float))
            by_support={}
            for r in case['reactions']:
                by_support.setdefault(r['support'],{})[r['combination']]=r
            for support,rows in by_support.items():
                r=rows['SLS_dead'];point=(r['x_m'],r['y_m'])
                if r['kind']=='post_base':
                    # The post is carried by the transverse HEB spanning its room.
                    from shapely.geometry import Point
                    pair=min((b for b in self.bays['upper'] if b['axis']==0),
                             key=lambda b:b['polygon'].distance(Point(point)))
                    alloc=dict(zip(pair['supports'],support_fractions(point[0],*pair['stations'])))
                else:
                    alloc={self.nearest(point,axis=1 if r['kind']=='wall_plate_seat' else 0):1.}
                for load,p in (('G',-r['Fz_kN']),('S',-rows['SLS_symmetric']['Fz_kN']+r['Fz_kN'])):
                    for k,f in alloc.items(): totals[k][load]+=p*f
            expected_g=-sum(r['Fz_kN'] for r in case['reactions'] if r['combination']=='SLS_dead')
            expected_s=-sum(r['Fz_kN'] for r in case['reactions'] if r['combination']=='SLS_symmetric')-expected_g
            for name,expected in (('G',expected_g),('S',expected_s)):
                if abs(sum(x[name] for x in totals.values())-expected)>1e-6:
                    raise ValueError('Roof reactions lost during transfer: '+variant+'/'+name)
            results[variant]={k:dict(x) for k,x in totals.items()}
        return results


def publish(est,roof,grid_check=None):
    v=est.v
    categories=defaultdict(lambda:defaultdict(float)); loads=defaultdict(lambda:defaultdict(float))
    for term in est.terms:
        for key,f in term['allocation'].items():
            loads[key][term['case']]+=term['force_kN']*f
            categories[key][term['case']+' — '+term['category']]+=term['force_kN']*f
    conservation={}
    for case in ('G','Q'):
        expected=sum(t['force_kN'] for t in est.terms if t['case']==case)
        conservation[case]=sum(x[case] for x in loads.values())-expected
        if abs(conservation[case])>1e-6:
            raise ValueError('Unbalanced building load case: '+case)
    results=[]
    for key,f in est.footings.items():
        variants={}
        for variant,r in roof.items():
            G=loads[key]['G']+r.get(key,{}).get('G',0.)
            Q=loads[key]['Q'];S=r.get(key,{}).get('S',0.)
            variants[variant]=dict(G_kN=G,Q_kN=Q,S_kN=S,total_kN=G+Q+S,
                gravity_equivalent_t=(G+Q+S)/GRAVITY,
                average_kN_per_m=(G+Q+S)/f['length'],
                average_kPa=(G+Q+S)/f['effective_area'],
                unfavourable_factored_envelope_kN=1.35*G+1.5*(Q+S))
        results.append(dict(key=key,label=f['label'],width_m=f['width'],wall_length_m=f['length'],
                            shared_base_area_m2=f['effective_area'],variants=variants,
                            categories_kN=dict(categories[key])))
    result=dict(status='Preliminary gravity-load take-down; no foundation adequacy conclusion',
        densities_kN_m3=DENSITY,footings=results,roof=roof,
        assumptions=dict(residential_live_kPa=FLOOR_LIVE,stair_live_kPa=STAIR_LIVE,
                         miako_dead_kPa=MIAKO_DEAD),
        load_conservation_residual_kN=conservation,
        numerical_grid_check=grid_check,
        ground_supported_loads_kN=dict(loads['ground']),terms=est.terms,
        source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'house2.py',Path(__file__))})
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'foundation_loads.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    with (OUT/'foundation_loads.csv').open('w',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(('Footing','Width m','Wall length m','G kN','Q kN','Snow kN','Total kN','Equivalent tonnes','Average kN/m','Alternative roof total kN'))
        for row in results:
            a=row['variants']['sliding'];b=row['variants']['fixed']
            writer.writerow((row['label'],row['width_m'],row['wall_length_m'],a['G_kN'],a['Q_kN'],a['S_kN'],a['total_kN'],a['gravity_equivalent_t'],a['average_kN_per_m'],b['total_kN']))
    rows='\n'.join(f"| {r['label']} | {r['width_m']:.2f} | {r['wall_length_m']:.2f} | {r['variants']['sliding']['G_kN']:.1f} | {r['variants']['sliding']['Q_kN']:.1f} | {r['variants']['sliding']['S_kN']:.1f} | {r['variants']['sliding']['total_kN']:.1f} | {r['variants']['sliding']['gravity_equivalent_t']:.1f} | {r['variants']['sliding']['average_kN_per_m']:.1f} |" for r in results)
    text=f'''# Odhad svislého zatížení základových pasů

Pracovní početní podklad, 12. 12. 2026. **Nejde o posouzení únosnosti základů, sedání ani o konečný statický výpočet.** Aktuální model a vydané výkresy nebyly změněny.

## Výsledky

Základní varianta používá příčně posuvné uložení krokví. G zahrnuje konstrukce, technologie, vlastní tíhu pasů a odhad zeminy nad jejich rozšířením. Q je plné užitné zatížení bez redukce mezi podlažími; S je plný sníh. Tuny jsou pouze hmotnostní ekvivalent svislé síly při g=9,81 m/s². Délka je délka podporované suterénní stěny; průměr kN/m **není místní maximum pod pilířem nebo nosníkem**.

| Pas / patka | Šířka [m] | Délka stěny [m] | G [kN] | Q [kN] | S [kN] | G+Q+S [kN] | Ekvivalent [t] | Průměr [kN/m] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{rows}

## Způsob přenosu zatížení

- Nosné stěny jsou zváženy z jejich skutečných IFC objemů po odečtení otvorů. Zdivo nad sebou se přenáší přímo do příslušného pasu. SDK příčky se rozdělují přes strop pod nimi.
- MIAKO nad S.01/S.02 přenáší zatížení ve směru X do bočních stěn a stěny S.01–S.02. MIAKO nad pokoji0.01/0.02 přenáší zatížení ve směru Y do zahradní obvodové a příčné zahradní stěny. U ostatních polí se používá skutečný směr nosníků a dvě koncové podpory. Reakce bodového zatížení se dělí podle vzdálenosti od podpor.
- Zatížení na ploše je integrováno po buňkách{est.grid*1000:g}mm s přesnými oříznutými plochami. Stěny jsou vzorkovány po nejvýše100mm. Nejde o prostorový model tuhostí celého domu.
- Stropní hmotnost je konzervativně3,28kN/m² pro všechna210mm pole. U běžných625mm polí je tabulková hodnota3,14kN/m². Věnce jsou přidány samostatně; malé překrytí hmoty v uložení MIAKO/věnec je konzervativně ponecháno.
- Podlahové vrstvy se přebírají z modelu. Obytné plochy: Q={FLOOR_LIVE:.1f} kN/m²; schodiště3,0kN/m². Suterénní sklady3,0kN/m², garáž2,5kN/m² jsou pracovní plošné předpoklady.
- Základová deska a suterénní podlahy nad půdorysem pasů zatěžují pasy; zbývající část je vykázána jako přímo podepřená zeminou. Přesná interakce desky, zeminy a pasů zde není modelována.
- Průniky pasů se při vlastní tíze rozdělí rovným dílem, aby se beton nepočítal dvakrát. Komín má vlastní patku; jeho sestavená hmotnost je odhadnuta200kg/bm. Plný400l zásobník je uvažován5,0kN, hydrobox+buffer1,5kN a kamna2,0kN.
- Zemina na rozšířeních pasů je uvažována20kN/m³ podle zjednodušeného průběhu terénu. Vyhloubené vstupy nejsou odčítány. Zhutněný zásyp nad sníženými pasy je započten; vodorovný zemní tlak, voda, tření a momenty se neposuzují.

## Střecha a nejistota podpor

Samostatně přepočten prostorový model krovu se skutečnými polohami příčných trámů z domu (`rafter_connectors=False`). Pracovní tíha střešních vrstev150kg/m² šikmé plochy platí **po celé střeše**, bez experimentální redukce na1/3; modelované dřevo je přidáno zvlášť. Pozednice jsou doplněny z geometrie. Sníh1,5kN/m² půdorysu je pracovní zatížení na střeše, nikoli nově ověřená hodnota z mapy lokality.

Reakce sloupků se rozdělují přes HEB do jeho dvou podpěrných zdí. Reakce vaznic na štítech a příčné vnitřní stěně i krokví na pozednicích se přenášejí do odpovídajících pasů. Výpočet je zopakován s příčně pevnými uloženími; výsledky obou variant jsou v JSON/CSV. Obě varianty mají stejné vstupní tíhy, rozdělení mezi podporami se může lišit.

## Materiálové předpoklady

Objemové tíhy v kN/m³: beton25; betonem vyplněné bednění24; VPC1.NP20, VPC2.NP18; Porfix6 včetně rezervy na provozní vlhkost a maltu; zakládací řada18; dřevo4,5; ocel78,5; cementový potěr22; EPS0,30; minerální vlna0,60; sádrovlákno12. SDK příčka0,35kN/m² svislé plochy; přidány orientační hmotnosti omítek, fasády a výplní otvorů. Jde o zatěžovací předpoklady, nikoli zaměnění suché katalogové hustoty za garantovanou návrhovou hodnotu.

## Omezení a další použití

Výsledky jsou vhodné pro porovnání zatížení jednotlivých pasů. Před dimenzováním je nutné doplnit skutečné geotechnické parametry, excentricity, místní tlaky pod pilíři a reakcemi nosníků, přenos přes překlady a základovou desku, vyztužení a zatěžovací kombinace. Není započten vítr a případný vztlak vody. Tíha venkovního schodiště a opěrných stěn mimo nosný systém domu není v pasových zatíženích zahrnuta.

V JSON je pro orientaci také nepříznivá obálka1,35G+1,5(Q+S) bez redukce vedlejšího proměnného zatížení; není vydávána za konečnou kombinaci podle české národní přílohy. Průměrné tlaky N/A nejsou průkazem únosnosti zeminy.

Podklady: [Porotherm – vlastní tíha210mm stropu](https://www.wienerberger.cz/content/dam/wienerberger/czech-republic/marketing/documents-magazines/technical/technical-product-info-sheet/wall/CZ_POR_TEC_Pth_strop.pdf), [Porfix P2-440 – suchá hustota440kg/m³](https://www.porfix.cz/produkty/porobetonove-zdivo/tvarnice-porfix-p10/). Podrobný rozpad: `build/house2/foundation_loads.json`; přehled pro tabulkový procesor: `build/house2/foundation_loads.csv`.

Reprodukce: `.venv-pdf/bin/python foundation_loads.py`. Skript nespouští Blender a nepřepisuje IFC ani oficiální výkresy.
'''
    (ROOT/'foundation_loads.md').write_text(text)
    # A component breakdown distinguishes the actual building from the strips and soil.
    with (OUT/'foundation_load_components.csv').open('w',newline='') as stream:
        writer=csv.writer(stream);names=sorted({t['case']+' — '+t['category'] for t in est.terms})
        writer.writerow(('Footing',*names,'Roof permanent','Roof snow','Total permanent','Total including live+snow'))
        for row in results:
            key=row['key'];a=row['variants']['sliding'];r=roof['sliding'].get(key,{})
            writer.writerow((row['label'],*(categories[key][n] for n in names),r.get('G',0),r.get('S',0),a['G_kN'],a['total_kN']))
    with (ROOT/'foundation_loads.md').open('a') as stream:
        stream.write('\n[Půdorys zatížení – PDF](build/house2/foundation_loads.pdf) · [Editovatelný SVG](build/house2/foundation_loads.svg) · [Rozpad složek do CSV](build/house2/foundation_load_components.csv)\n')
        stream.write('\n## Citlivost na uložení krokví\n\n| Pas | Celkem, posuvné [kN] | Celkem, pevné [kN] | Rozdíl [kN] |\n|---|---:|---:|---:|\n')
        for row in results:
            a,b=(row['variants'][k]['total_kN'] for k in ('sliding','fixed'))
            stream.write(f"| {row['label']} | {a:.1f} | {b:.1f} | {b-a:+.1f} |\n")
        if grid_check:
            stream.write(f"\nZjemnění plošné integrace ze100 na50mm: největší změna výsledku jednoho základu {grid_check['max_absolute_kN']:.3f}kN / {grid_check['max_relative_percent']:.3f}%. Tento údaj popisuje jen numerickou citlivost, nikoli přesnost předpokladů.\n")
    draw(est,results)
    print(rows)


def draw(est,rows):
    import matplotlib
    matplotlib.use('Agg')
    matplotlib.rcParams['svg.fonttype']='none'
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as Patch
    fig,ax=plt.subplots(figsize=(11,9))
    for row in rows:
        f=est.footings[row['key']];poly=f['polygon'];value=row['variants']['sliding']['total_kN']
        parts=poly.geoms if poly.geom_type=='MultiPolygon' else (poly,)
        for part in parts:
            ax.add_patch(Patch(list(part.exterior.coords),facecolor=plt.cm.YlOrRd(.15+.65*value/800),
                               edgecolor='#333',linewidth=1))
        if 'line' in f:
            line=f['line'];ax.plot(*line.xy,color='#888',linewidth=.6,linestyle='--')
            x,y=line.centroid.coords[0]
        else:x,y=poly.centroid.coords[0]
        rotation=90 if f.get('axis')==1 else 0
        if row['key']=='front':y-=.70
        elif row['key']=='back':y+=.70
        elif row['key']=='east':x-=.75
        elif row['key']=='west':x+=.75
        elif row['key']=='chimney':x+=.5;y-=.55
        else:x+=.05;y+=.05
        ax.text(x,y,f"{row['label']}\n{value:.0f} kN ≈ {value/GRAVITY:.0f} t",ha='center',va='center',
                fontsize=8,rotation=rotation,bbox=dict(facecolor='white',alpha=.9,edgecolor='none',pad=2))
    ax.set_aspect('equal');ax.set_xlim(-1.6,est.v['HOUSE_WIDTH']+1.6)
    ax.set_ylim(-1.1,est.v['HOUSE_DEPTH']+1.1)
    ax.set_title('Orientační svislé zatížení základů: G + plné užitné + plný sníh',fontsize=12)
    ax.set_xlabel('X [m] — východ vlevo, západ vpravo');ax.set_ylabel('Y [m] — ulice dole, zahrada nahoře')
    ax.text(.5,-.10,'Pracovní odhad, posuvné uložení krokví. Barva nevyjadřuje využití únosnosti.\n'
            'Zahrnuta tíha pasů a zeminy nad rozšířením; bez průkazu místního tlaku, sedání a únosnosti půdy.',
            transform=ax.transAxes,ha='center',fontsize=8)
    fig.tight_layout()
    for suffix in ('svg','png','pdf'):
        fig.savefig(OUT/f'foundation_loads.{suffix}',dpi=150,bbox_inches='tight')
    plt.close(fig)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--roof-only',action='store_true')
    parser.add_argument('--output',type=Path,default=OUT/'foundation_roof_loads.json')
    parser.add_argument('--check-grid',action='store_true')
    args=parser.parse_args()
    if args.roof_only:
        roof_calculation(args.output);return
    from ifc_utils import House
    with patch.object(sys,'argv',[str(ROOT/'house2.py')]),patch.object(House,'write'),redirect_stdout(StringIO()):
        v=runpy.run_path(str(ROOT/'house2.py'))
    print('House loaded without IFC export.',flush=True)
    source_sha=hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest()
    cached=json.loads(args.output.read_text()) if args.output.exists() else {}
    calc_sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
        (Path(__file__),ROOT/'roof_frame_3d_house2.py',ROOT/'roof_frame_3d.py',ROOT/'materials.py')}
    if not cached or any(r.get('source_sha256')!=source_sha or r.get('basis_version')!=1
                         or r.get('calculation_sources')!=calc_sources for r in cached.values()):
        subprocess.run([str(ROOT/'.venv-roof3d/bin/python'),str(Path(__file__)),
                        '--roof-only','--output',str(args.output)],check=True,cwd=ROOT)
    est=Estimate(v,grid=.10 if args.check_grid else .05)
    for method in ('structural_walls','floors','ground_and_footings','steel_and_stairs','equipment_and_chimney'):
        print('Calculating:',method,flush=True);getattr(est,method)()
    grid_check=None
    if args.check_grid:
        fine=Estimate(v,grid=.05)
        for method in ('structural_walls','floors','ground_and_footings','steel_and_stairs','equipment_and_chimney'):
            getattr(fine,method)()
        def sums(e):
            r=defaultdict(float)
            for term in e.terms:
                for key,fraction in term['allocation'].items():r[key]+=term['force_kN']*fraction
            return r
        a,b=sums(est),sums(fine)
        grid_check=dict(coarse_m=.1,fine_m=.05,
            max_absolute_kN=max(abs(a[k]-b[k]) for k in a),
            max_relative_percent=max(abs(a[k]-b[k])/max(abs(b[k]),1e-8)*100 for k in a),
            differences_kN={k:b[k]-a[k] for k in a})
        print('Grid check:',grid_check,flush=True)
        est=fine
    publish(est,est.roof_allocations(json.loads(args.output.read_text())),grid_check)


if __name__=='__main__':
    main()
