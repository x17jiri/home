"""Conservative one-metre footing checks with an auditable component ledger.

No physical model changes: walls are evaluated without opening subtraction,
the upper ring has a 300 x 300 mm allowance, and point reactions are retained.
Run with .venv-pdf/bin/python foundation_segments.py.
"""
from __future__ import annotations

from collections import defaultdict
import argparse
from contextlib import redirect_stdout
from io import StringIO
import csv
import hashlib
import inspect
import json
import math
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

import ifcopenshell.geom
import ifcopenshell.util.shape
import numpy as np
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from foundation_loads import Estimate, FOOTINGS, GRAVITY, DENSITY, support_fractions, plan_cells
from foundation_width_study import Study, moments
from foundation_report import FOLDER, LABELS, number
from ifc_utils import House

ROOT=Path(__file__).resolve().parent
TITLE='D.2.2-02. Základy – zatížení rozhodujících úseků'
STEP=.05
WINDOW=1.0
RDT=150.


def support_integral(poly, axis, left, right, side):
    """Integral of a clipped simply-supported influence line over a polygon."""
    if poly.is_empty:return 0.
    def region(lo,hi):
        return poly.intersection(box(lo,-100,hi,100) if axis==0 else box(-100,lo,100,hi))
    middle=region(left,right)
    if side==0:
        return region(-100,left).area+(right*middle.area-
            middle.area*(middle.centroid.x if axis==0 else middle.centroid.y))/(right-left) if not middle.is_empty else region(-100,left).area
    return region(right,100).area+(middle.area*(middle.centroid.x if axis==0 else middle.centroid.y)-
        left*middle.area)/(right-left) if not middle.is_empty else region(right,100).area


def projected_profile(verts,faces,axis):
    """Shadow of a solid on station/Z; preserves a removed ring-beam band."""
    points=verts[:,(axis,2)]
    return unary_union([p for face in faces if (p:=Polygon(points[face])).area>1e-10])


class SegmentLoads:
    def __init__(self,v,whole):
        self.v,self.whole=v,whole
        self.e=Estimate(v)
        self.gross_settings=ifcopenshell.geom.settings()
        self.gross_settings.set(self.gross_settings.USE_WORLD_COORDS,True)
        self.gross_settings.set(self.gross_settings.DISABLE_OPENING_SUBTRACTIONS,True)
        self.profiles={};self.items={};self.points=[];self.audit=[]
        self.base_polys={}
        for key,f in self.e.footings.items():
            if key=='chimney':continue
            coords=np.asarray(f['line'].coords)[:,f['axis']]
            lo,hi=float(min(coords)),float(max(coords))
            count=math.ceil((hi-lo)/STEP-1e-8)
            self.profiles[key]=dict(lo=lo,hi=hi,edges=np.linspace(lo,hi,count+1),items={})
            self.base_polys[key]=f['polygon']

    def item(self,key,label,case='G',*,kind='volume',gamma=None,h=None,b=None,q=None,note=''):
        signature=(key,label,case,kind,gamma,h,b,q,note)
        if signature not in self.items:
            self.items[signature]=dict(key=key,label=label,case=case,kind=kind,gamma=gamma,h=h,b=b,q=q,note=note)
        return signature

    def bins(self,key):
        edges=self.profiles[key]['edges'];axis=self.e.footings[key]['axis']
        for i,(lo,hi) in enumerate(zip(edges,edges[1:])):
            yield i,lo,hi,(box(lo,-100,hi,100) if axis==0 else box(-100,lo,100,hi))

    def add_array(self,key,item,forces):
        target=self.profiles[key]['items']
        if item not in target:target[item]=np.zeros(len(forces))
        target[item]+=forces

    def line_profile(self,key,label,profile,width,gamma,*,case='G',h=None,kind='volume',note=''):
        item=self.item(key,label,case,kind=kind,gamma=gamma,h=h,b=width,note=note)
        forces=[]
        for _,lo,hi,_ in self.bins(key):
            forces.append(profile.intersection(box(lo,-100,hi,100)).area*width*gamma)
        self.add_array(key,item,np.asarray(forces))

    def point(self,key,label,force,station,case='G',*,variant='both',note=''):
        if force<=1e-10:return
        self.points.append(dict(key=key,label=label,force_kN=float(force),station=float(station),
                                case=case,variant=variant,note=note))

    def floor_point(self,level,label,force,point,case='G'):
        for key,fraction in self.e.floor_allocation(level,point).items():
            self.point(key,label,force*fraction,point[self.e.footings[key]['axis']],case)

    def wall(self,wall,key,level,exterior=False):
        shape=ifcopenshell.geom.create_shape(self.gross_settings,wall)
        verts=np.asarray(shape.geometry.verts).reshape(-1,3)
        faces=np.asarray(shape.geometry.faces).reshape(-1,3)
        profile=projected_profile(verts,faces,self.e.footings[key]['axis'])
        mat=self.e.element.get_material(wall,should_skip_usage=True)
        names=' '.join(layer.Material.Name for layer in getattr(mat,'MaterialLayers',()))
        density=24. if level=='1.PP' else 6. if 'Porfix' in names else 20. if level=='1.NP' else 18.
        main=profile
        if level=='1.NP':
            z0=float(verts[:,2].min())
            base=profile.intersection(box(-100,z0,100,z0+self.v['GROUND_WALL_BASE_COURSE_HEIGHT']))
            self.line_profile(key,'Zakládací řada zdiva 1.NP',base,wall.thickness,18.)
            main=profile.difference(base)
        self.line_profile(key,'Nosná stěna '+level,main,wall.thickness,density)
        facade=profile.convex_hull
        if level=='2.NP':
            # Ring replacement removes the top of an eaves wall from its body.
            # The continuous facade/inner finish also covers that concrete band.
            axis=self.e.footings[key]['axis']
            for beam in self.v['upper_ring_beams']:
                props=self.e.element.get_pset(beam,'BBIM_RingBeam')
                if props['SourceWall']!=wall.GlobalId:continue
                vertices=self.e.mesh(beam)[0]
                lo,hi=sorted((float(wall.start[axis]),float(wall.end[axis])))
                facade=facade.union(box(lo,float(vertices[:,2].min()),hi,float(vertices[:,2].max()))).convex_hull
        if level!='1.PP':
            self.line_profile(key,'Vnitřní omítka '+level,facade,.01,18.,note='Jedna plocha obvodové, dvě plochy vnitřní stěny.')
            if not exterior:self.line_profile(key,'Druhá vnitřní omítka '+level,facade,.01,18.)
        if exterior:
            if level=='1.PP':
                self.line_profile(key,'Perimetrický polystyren 1.PP',facade,.12,.30)
                self.line_profile(key,'Svislá hydroizolace 1.PP',facade,.005,12.)
            else:self.line_profile(key,'Fasádní minerální vlna '+level,facade,.20,.60)
            self.line_profile(key,'Finální fasádní vrstva '+level,facade,.01,18.)
            self.line_profile(key,'Fasádní stěrka '+level,facade,.004,20.)

    def walls(self):
        v=self.v
        for key,_,name in FOOTINGS:
            self.wall(v[name],key,'1.PP',key in ('east','west','front','back'))
        ground={w.id():w for w in v['ground_load_bearing_walls']}
        outer={v[n].id() for n in ('wall_front_g','wall_back_g','wall_east_g','wall_west_g')}
        upper_outer={w.id() for w in v['upper_exterior_walls']}
        for wall in v['house'].model.by_type('IfcWall'):
            storey=self.e.element.get_container(wall)
            if not storey or storey.id() not in (v['ground'].element.id(),v['upper'].element.id()):continue
            wrapper=next((x for x in v.values() if hasattr(x,'wrapped_data') and x.id()==wall.id() and hasattr(x,'thickness')),None)
            if wrapper is None:raise ValueError(wall.Name)
            mat=self.e.element.get_material(wall,should_skip_usage=True)
            names=' '.join(layer.Material.Name for layer in getattr(mat,'MaterialLayers',()))
            level='1.NP' if storey.id()==v['ground'].element.id() else '2.NP'
            axis=0 if abs(wrapper.end[0]-wrapper.start[0])>abs(wrapper.end[1]-wrapper.start[1]) else 1
            key=self.e.wall_keys.get(wall.id(),self.e.nearest(self.e.footprint(wall).centroid.coords[0],axis=axis))
            if wall.id() in ground or 'Porfix' in names or 'VPC' in names:
                self.wall(wrapper,key,level,wall.id() in outer|upper_outer)
            else:
                shape=ifcopenshell.geom.create_shape(self.gross_settings,wall)
                force=ifcopenshell.util.shape.get_volume(shape.geometry)/wrapper.thickness*.35
                count=max(1,math.ceil(wrapper.length/.05))
                a=np.asarray(v['wall_body_centreline_point'](wrapper));tangent=(np.asarray(wrapper.end)-wrapper.start)/wrapper.length
                for i in range(count):
                    self.floor_point('ground' if level=='1.NP' else 'upper','SDK příčky '+level,
                                     force/count,a+tangent*wrapper.length*(i+.5)/count)
        for wall in v['foundation_walls_below_base_plate']:
            key=self.e.nearest(self.e.footprint(wall).centroid.coords[0])
            verts,faces,_=self.e.mesh(wall)
            profile=projected_profile(verts,faces,self.e.footings[key]['axis'])
            self.line_profile(key,'Krátká podezdívka pod deskou',profile,wall.thickness,24.)
            if key in ('east','west','front','back'):
                for label,width,gamma in (('Perimetrický polystyren podezdívky',.12,.30),
                    ('Svislá hydroizolace podezdívky',.005,12.),('Finální fasádní vrstva podezdívky',.01,18.),
                    ('Fasádní stěrka podezdívky',.004,20.)):
                    self.line_profile(key,label,profile,width,gamma)
        for wall in v['basement_insulated_linings']:
            key=self.e.nearest(self.e.footprint(wall).centroid.coords[0])
            verts,faces,_=self.e.mesh(wall)
            self.line_profile(key,'Izolační předstěna 1.PP',projected_profile(verts,faces,self.e.footings[key]['axis']),1.,.25,
                              kind='surface',note='0,25 kN/m² svislé plochy.')

    def area_bay(self,poly,bay,label,*,case='G',q=None,h=None,gamma=None,note=''):
        rate=q if q is not None else h*gamma
        for side,key in enumerate(bay['supports']):
            item=self.item(key,label,case,kind='area',q=q,h=h,gamma=gamma,note=note)
            values=[]
            for _,_,_,strip in self.bins(key):
                part=poly.intersection(strip)
                values.append(support_integral(part,bay['axis'],*bay['stations'],side)*rate)
            self.add_array(key,item,np.asarray(values))

    def split_floor(self,poly,bays):
        remaining=poly;result=[]
        for bay in bays:
            part=remaining.intersection(bay['polygon'])
            if not part.is_empty and part.area>1e-9:
                result.append((part,bay));remaining=remaining.difference(part)
        if not remaining.is_empty and remaining.area>1e-9:
            pieces=defaultdict(list)
            for x,y,a in plan_cells(remaining,.1):
                # Preserve actual clipped polygons, not their bounding boxes.
                ix,iy=math.floor(x/.1),math.floor(y/.1)
                part=remaining.intersection(box(ix*.1,iy*.1,(ix+1)*.1,(iy+1)*.1))
                index=min(range(len(bays)),key=lambda i:bays[i]['polygon'].distance(Point(x,y)))
                pieces[index].append(part)
            result.extend((unary_union(parts),bays[i]) for i,parts in pieces.items())
        if abs(sum(p.area for p,_ in result)-poly.area)>1e-6:
            raise ValueError('Floor load area not conserved')
        return result

    def floors(self):
        for level,bays in self.e.bays.items():
            name='nad 1.PP' if level=='ground' else 'nad 1.NP'
            for bay in bays:
                self.area_bay(bay['polygon'],bay,'MIAKO 210 mm '+name,q=3.28)
                self.area_bay(bay['polygon'],bay,'Omítka stropu '+name,h=.015,gamma=18.)
            for entry in self.v['ground_room_floors' if level=='ground' else 'upper_room_floors']:
                floor=entry[0] if isinstance(entry,tuple) else entry
                poly=self.e.footprint(floor)
                if poly.geom_type=='Polygon':poly=Polygon(poly.exterior)
                for part,bay in self.split_floor(poly,bays):
                    for label,h,gamma in (("Finální podlahová vrstva ",.01,22.),
                                          ("Cementový potěr ",floor.buildup_thickness-.01,22.),
                                          ("Kročejová minerální vlna ",min(.03,floor.insulation_thickness),.60),
                                          ("Podlahový EPS ",max(0,floor.insulation_thickness-.03),.30)):
                        if h>0:self.area_bay(part,bay,label+name,h=h,gamma=gamma)
                    self.area_bay(part,bay,'Užitné zatížení '+name,case='Q',q=3.)
        for level,group in (('nad 1.PP','basement_ring_beams'),('nad 1.NP','ground_ring_beams'),('pod krovem','upper_ring_beams')):
            seen=set()
            for beam in self.v[group]:
                props=self.e.element.get_pset(beam,'BBIM_RingBeam')
                if props['SourceWall'] in seen:continue
                seen.add(props['SourceWall'])
                source=next((w for storey in (self.v['basement'],self.v['ground'],self.v['upper'])
                             for w in storey.walls if w.GlobalId==props['SourceWall']),None)
                if source is None:raise ValueError(('Missing ring source wall',beam.Name,props['SourceWall']))
                axis=0 if abs(source.end[0]-source.start[0])>abs(source.end[1]-source.start[1]) else 1
                key=self.e.wall_keys.get(source.id(),self.e.nearest(
                    self.e.footprint(source).centroid.coords[0],axis=axis))
                lo,hi=sorted((float(source.start[axis]),float(source.end[axis])))
                width=float(props['Width']);height=float(props['Height'])
                if group=='upper_ring_beams':width=max(.30,width);height=max(.30,height)
                profile=box(lo,0,hi,height)
                self.line_profile(key,'ŽB věnec '+level,profile,width,25.,h=height,
                                  note='Horní věnec nejméně 300 × 300 mm.' if group=='upper_ring_beams' else '')

    def direct_area(self,label,poly,*,q=None,h=None,gamma=None,case='G'):
        rate=q if q is not None else h*gamma
        for key,foot in self.base_polys.items():
            part=poly.intersection(foot)
            item=self.item(key,label,case,kind='area',q=q,h=h,gamma=gamma)
            self.add_array(key,item,np.array([part.intersection(strip).area*rate for _,_,_,strip in self.bins(key)]))

    def foundations(self):
        v=self.v;step=v['FOUNDATION_STREET_STEP_Y'];drop=v['FOUNDATION_STREET_STEP_DROP']
        for key,f in self.e.footings.items():
            if key=='chimney':continue
            base=self.item(key,'ŽB základový pas 600 mm',gamma=25.,h=.6,b=f['width'])
            self.add_array(key,base,np.diff(self.profiles[key]['edges'])*.6*f['width']*25)
            ramp=self.item(key,'Náběh výškového odskoku pasu',gamma=25.,b=f['width'])
            values=[]
            for _,_,_,strip in self.bins(key):
                part=f['polygon'].intersection(strip).intersection(box(-100,step,100,step+drop))
                values.append(0. if part.is_empty else ((step+drop)*part.area-part.area*part.centroid.y)*25)
            self.add_array(key,ramp,np.asarray(values))
        self.direct_area('Základová deska 150 mm',self.e.footprint(v['basement_base_plate']),h=.15,gamma=25.)
        for floor in v['basement_room_floors']:
            poly=self.e.footprint(floor)
            self.direct_area('Hydroizolace podlahy 1.PP',poly,h=.005,gamma=12.)
            for material,h in v['BASEMENT_ROOM_FLOOR_LAYERS'][floor.room_id]:
                density=.30 if material in ('Polystyrene','PIR') else 12. if material=='Gypsum fibreboard' else 22.
                label={'Floor build-up':'cementový potěr','Gypsum fibreboard':'sádrovláknitý prvek','Polystyrene':'EPS'}.get(material,material)
                self.direct_area('Podlaha 1.PP – '+label,poly,h=h,gamma=density)
            live=poly
            if floor.room_id=='S.05':live=poly.difference(unary_union([self.e.footprint(v['basement_lower_stairs'].flight),
                *(self.e.footprint(x) for x in v['basement_stair_landings'])]))
            self.direct_area('Užitné zatížení podlahy 1.PP',live,q=2.5 if floor.room_id=='S.03' else 3.,case='Q')
        soil=Study(self.whole,v).soil_fields
        for key,f in self.e.footings.items():
            if key=='chimney':continue
            item=self.item(key,'Zemina nad rozšířením pasu',gamma=20.,kind='soil')
            values=[]
            for _,_,_,strip in self.bins(key):
                part=f['polygon'].intersection(strip)
                values.append(sum(float(moments(part.intersection(poly))@coef) for poly,coef in soil))
            self.add_array(key,item,np.asarray(values))

    def beams_and_stairs(self):
        v=self.v
        for beam in v['house'].model.by_type('IfcBeam'):
            if not (beam.ObjectType or '').startswith('HEB') and not (beam.Name or '').startswith('Concrete infill -'):continue
            verts,_,vol=self.e.mesh(beam);p=verts.mean(axis=0)[:2]
            density=25. if beam.Name.startswith('Concrete infill -') else 78.5
            for x in (verts[:,0].min(),verts[:,0].max()):
                key=self.e.nearest((x,p[1]),axis=1)
                self.point(key,'Vlastní tíha HEB a výplně',vol*density/2,p[1])
        for part in (*v['stair_landing_fireboards'],*v['stair_landing_padstones']):
            verts,_,vol=self.e.mesh(part);p=verts.mean(axis=0)[:2]
            for x in (verts[:,0].min(),verts[:,0].max()):
                self.point(self.e.nearest((x,p[1]),axis=1),'Podesta – obklady a uložení',
                           vol*(25. if 'padstone' in part.Name else 9.)/2,p[1])
        flights=(v['lower_stairs'],v['upper_stairs'],v['basement_upper_stairs'])
        for flight in flights:
            g=self.e.mesh(flight.flight)[2]*4.5+.5  # 0.5 kN guardrail allowance per flight.
            for part in v['steel_stair_frame_components']:
                if not part.Name.startswith(flight.Name):continue
                material=self.e.element.get_material(part,should_skip_usage=True)
                density=78.5 if getattr(material,'Name','')=='Structural steel' else 4.5 if getattr(material,'Name','')=='Wood' else 9.
                g+=self.e.mesh(part)[2]*density
            q=flight.width*flight.length*3.
            landing_y=self.e.footprint(v['middle_stair_landing']).centroid.y
            endpoint=flight.start if flight is v['lower_stairs'] else flight.end
            level='upper' if flight is v['upper_stairs'] else 'ground'
            for case,force in (('G',g),('Q',q)):
                if flight is v['basement_upper_stairs']:
                    # The bottom end rests on the floor-supported basement
                    # landing, not on the ground-floor middle landing's HEBs.
                    poly=self.e.footprint(v['basement_middle_stair_landing'])
                    self.direct_area('Reakce ramene do suterénní podesty',poly,q=force/2/poly.area,case=case)
                else:
                    for key in ('west','s04_s05'):self.point(key,'Schodišťová ramena',force/4,landing_y,case)
                self.floor_point(level,'Schodišťová ramena',force/2,endpoint,case)
        landing=v['middle_stair_landing'];poly=self.e.footprint(landing)
        for case,force in (('G',self.e.mesh(landing)[2]*4.5+.5),('Q',poly.area*3.)):
            for key in ('west','s04_s05'):self.point(key,'Mezipodesta schodiště',force/2,poly.centroid.y,case)
        for part in (*v['basement_split_stair_supports'],v['basement_lower_stairs'].flight,*v['basement_stair_landings']):
            mat=self.e.element.get_material(part,should_skip_usage=True)
            density=9. if 'PROMATECT' in getattr(mat,'Name','') else 4.5
            poly=self.e.footprint(part)
            self.direct_area('Dolní suterénní schody',poly,q=self.e.mesh(part)[2]*density/poly.area)
        for part in (v['basement_lower_stairs'].flight,*v['basement_stair_landings']):
            self.direct_area('Užitné zatížení dolních schodů',self.e.footprint(part),q=3.,case='Q')

    def roof_and_equipment(self,roof):
        v=self.v
        for variant,case in roof.items():
            by_support={}
            for row in case['reactions']:by_support.setdefault(row['support'],{})[row['combination']]=row
            for name,rows in by_support.items():
                row=rows['SLS_dead'];p=(row['x_m'],row['y_m'])
                if row['kind']=='post_base':
                    bay=min((b for b in self.e.bays['upper'] if b['axis']==0),key=lambda b:b['polygon'].distance(Point(p)))
                    allocation=dict(zip(bay['supports'],support_fractions(p[0],*bay['stations'])))
                else:allocation={self.e.nearest(p,axis=1 if row['kind']=='wall_plate_seat' else 0):1.}
                for load,force in (('G',-row['Fz_kN']),('S',-rows['SLS_symmetric']['Fz_kN']+row['Fz_kN'])):
                    for key,fraction in allocation.items():
                        self.point(key,'Střecha – '+('stálé zatížení' if load=='G' else 'sníh'),
                            force*fraction,p[self.e.footings[key]['axis']],load,variant=variant,note=name)
        for name in ('wall_plate_east','wall_plate_west'):
            member=v[name];key='east' if name.endswith('east') else 'west'
            verts,_,volume=self.e.mesh(member);axis=self.e.footings[key]['axis']
            lo,hi=verts[:,axis].min(),verts[:,axis].max()
            self.line_profile(key,'Pozednice',box(lo,0,hi,float(np.ptp(verts[:,2]))),
                              float(np.ptp(verts[:,1-axis])),4.5,h=float(np.ptp(verts[:,2])))
        for label,point,force,level in (
            ('Plný zásobník TV 400 l',(v['bathroom_services_center_x'],v['bathroom_tuv_center_y']),5.,'ground'),
            ('Hydrobox a buffer s vodou',v['bathroom_hydrobox_center'],1.5,'ground'),
            ('Kamna',self.e.footprint(v['kamna']).centroid.coords[0],2.,'upper')):
            self.floor_point(level,label,force,point)
        equipment=(*v['ground_fan_coils'],v['bathroom_fan_coil'])
        for unit in equipment:self.floor_point('ground','FCU – hmotnostní rezerva',.5,self.e.footprint(unit).centroid.coords[0])
        for unit in v['upper_fan_coils']:self.floor_point('upper','FCU – hmotnostní rezerva',.5,self.e.footprint(unit).centroid.coords[0])
        for name in ('hallway_fan_coil','basement_recuperation'):
            if name in v:
                poly=self.e.footprint(v[name]);key=self.e.nearest(poly.centroid.coords[0])
                self.point(key,'Technologie 1.PP – hmotnostní rezerva',1.,poly.centroid.coords[0][self.e.footings[key]['axis']])

    def evaluate(self,key,start,variant):
        stop=start+WINDOW;p=self.profiles[key];edges=p['edges']
        overlap=np.maximum(0,np.minimum(edges[1:],stop)-np.maximum(edges[:-1],start))/np.diff(edges)
        ledger=[]
        for item,values in p['items'].items():
            force=float(values@overlap)
            if force>1e-8:ledger.append({**self.items[item],'force_kN':force,'kg_per_m':force*1000/GRAVITY/WINDOW})
        included=defaultdict(list)
        for point in self.points:
            if point['key']==key and point['variant'] in ('both',variant) and start-1e-9<=point['station']<stop-1e-9:
                included[(point['label'],point['case'])].append(point)
        for (label,case),points in included.items():
            force=sum(p['force_kN'] for p in points)
            ledger.append(dict(key=key,label=label,case=case,kind='point',gamma=None,h=None,b=None,q=None,
                note='; '.join(p['note'] for p in points if p['note']),force_kN=force,kg_per_m=force*1000/GRAVITY/WINDOW))
        loads={case:sum(row['force_kN'] for row in ledger if row['case']==case) for case in ('G','Q','S')}
        total=sum(loads.values());width=self.e.footings[key]['width']
        footing=self.e.footings[key]
        return dict(key=key,start=start,end=stop,variant=variant,width_m=width,loads_kN=loads,
            axis=footing['axis'],wall_centre=list(footing['line'].centroid.coords[0]),wall_span=[p['lo'],p['hi']],
            total_kN=total,pressure_kPa=total/(width*WINDOW),utilization_percent=total/(width*WINDOW)/RDT*100,
            ledger=ledger)

    def governing(self,key):
        p=self.profiles[key];lo,hi=p['lo'],p['hi']
        starts={lo,hi-WINDOW}
        starts.update(float(x) for x in p['edges'] if lo<=x<=hi-WINDOW)
        starts.update(float(x-WINDOW) for x in p['edges'] if lo<=x-WINDOW<=hi-WINDOW)
        for point in self.points:
            if point['key']!=key:continue
            for start in (point['station']-WINDOW+1e-6,point['station']-1e-6):
                if lo<=start<=hi-WINDOW:starts.add(start)
        best=None;scan=[]
        for variant in ('sliding','fixed'):
            for start in sorted(starts):
                r=self.evaluate(key,start,variant)
                scan.append({k:v for k,v in r.items() if k!='ledger'})
                if best is None or r['pressure_kPa']>best['pressure_kPa']:best=r
        return best,scan


def calculate():
    whole=json.loads((ROOT/'build/house2/foundation_loads.json').read_text())
    for name,digest in whole['source_hashes'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:raise ValueError('Stale whole-wall loads: '+name)
    with patch.object(sys,'argv',[str(ROOT/'house2.py')]),patch.object(House,'write'),redirect_stdout(StringIO()):
        v=runpy.run_path(str(ROOT/'house2.py'))
    model=SegmentLoads(v,whole)
    for name in ('walls','floors','foundations','beams_and_stairs'):
        print('Calculating segment components:',name,flush=True);getattr(model,name)()
    roof=json.loads((ROOT/'build/house2/foundation_roof_loads.json').read_text())
    model.roof_and_equipment(roof)
    results=[];scans=[]
    for key in model.profiles:
        best,scan=model.governing(key);results.append(best);scans.extend(scan)
        print(key,round(best['start'],3),round(best['end'],3),round(best['pressure_kPa'],1),round(best['utilization_percent'],1),flush=True)
    pad=model.e.footings['chimney']['footing'];pad_poly=model.e.footprint(pad)
    pad_ledger=[dict(label='Komín – sestavená hmotnost 200 kg/m',case='G',force_kN=v['chimney'].height*.2*GRAVITY,
                    factor=v['chimney'].height,rate=.2*GRAVITY),
                dict(label='ŽB patka komína',case='G',force_kN=model.e.mesh(pad)[2]*25,
                    factor=model.e.mesh(pad)[2],rate=25.)]
    plate_area=pad_poly.intersection(model.e.footprint(v['basement_base_plate'])).area
    pad_ledger.append(dict(label='Základová deska nad patkou',case='G',force_kN=plate_area*.15*25,
                          factor=plate_area*.15,rate=25.))
    for floor in v['basement_room_floors']:
        area=pad_poly.intersection(model.e.footprint(floor)).area
        if area<1e-8:continue
        q=.005*12+sum(h*(.30 if material in ('Polystyrene','PIR') else 12. if material=='Gypsum fibreboard' else 22.)
                      for material,h in v['BASEMENT_ROOM_FLOOR_LAYERS'][floor.room_id])
        for case,rate,label in (('G',q,'Podlahové vrstvy nad patkou'),('Q',2.5 if floor.room_id=='S.03' else 3.,'Užitné zatížení nad patkou')):
            pad_ledger.append(dict(label=label,case=case,force_kN=area*rate,factor=area,rate=rate))
    pad_total=sum(row['force_kN'] for row in pad_ledger)
    data=dict(window_m=WINDOW,grid_m=STEP,Rdt_kPa=RDT,residential_live_kPa=3.,gross_walls=True,
        upper_ring_allowance_m=[.30,float(v['UPPER_RING_BEAM_HEIGHT'])],results=results,scans=scans,
        point_reactions=model.points,
        chimney=dict(area_m2=pad_poly.area,total_kN=pad_total,pressure_kPa=pad_total/pad_poly.area,
                     utilization_percent=pad_total/pad_poly.area/RDT*100,ledger=pad_ledger),
        calculation_sha256=calculation_fingerprint(),
        source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
            (ROOT/'house2.py',ROOT/'foundation_loads.py',ROOT/'foundation_width_study.py',ROOT/'materials.py')})
    (ROOT/'build/house2/foundation_segments.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    return data


def calculation_fingerprint():
    code='\n'.join(inspect.getsource(x) for x in (support_integral,projected_profile,SegmentLoads,calculate))
    code+=json.dumps(dict(step=STEP,window=WINDOW,Rdt=RDT,gravity=GRAVITY),sort_keys=True)
    return hashlib.sha256(code.encode()).hexdigest()


def load_cached():
    data=json.loads((ROOT/'build/house2/foundation_segments.json').read_text())
    for name,digest in data['source_hashes'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:raise ValueError('Stale segment input: '+name)
    if data.get('calculation_sha256')!=calculation_fingerprint():raise ValueError('Segment calculation changed; recalculate before publishing')
    return data


def factors(row):
    """Editable product a*b*c*d, equal to the selected line load in kN/m."""
    force=row['force_kN']/WINDOW
    if row.get('label')=='Náhradní zatížení střechou':
        return [force*1000/GRAVITY,GRAVITY/1000,1.,1.], 'm × g / 1000'
    kind=row['kind']
    if kind=='point':return [row['force_kN'],1.,1./WINDOW,1.], 'F / L'
    if kind=='soil':return [force/row['gamma'],1.,row['gamma'],1.], 'V/L × γ'
    if kind=='area':
        if row.get('q') is not None:return [1.,force/row['q'],row['q'],1.], 'bp × q'
        return [row['h'],force/(row['h']*row['gamma']),row['gamma'],1.], 't × bp × γ'
    b,gamma=row['b'],row['gamma']
    h=row.get('h')
    if h is None:h=force/(b*gamma)
    return [h,b,gamma,force/(h*b*gamma)], 'h × b × γ × podíl délky'


def compact_ledger(ledger):
    """Group facade sublayers in the PDF; workbook retains every layer."""
    groups={};result=[]
    for row in ledger:
        if row['label'].startswith(('Vnitřní omítka ','Druhá vnitřní omítka ','Perimetrický ',
            'Svislá hydroizolace ','Finální fasádní ','Fasádní ')):
            level=row['label'].split()[-1]
            if level not in groups:
                groups[level]=dict(label='Omítky, fasáda a izolace '+level,case='G',kind='group',force_kN=0.,kg_per_m=0.,parts=[])
                result.append(groups[level])
            g=groups[level];g['force_kN']+=row['force_kN'];g['kg_per_m']+=row['kg_per_m'];g['parts'].append(row)
        else:result.append(row)
    return result


def formula_text(row):
    if row.get('label')=='Náhradní zatížení střechou':
        return f'{number(row["kg_per_m"],0)} × {number(GRAVITY,2)} / 1000'
    if row['kind']=='group':
        parts=row['parts'];h=parts[0]['force_kN']/(parts[0]['gamma']*parts[0]['b']*WINDOW)
        rate=sum(p['force_kN']/WINDOW for p in parts)/h
        return f'{number(h,3)} × {number(rate,3)}'
    values,rule=factors(row)
    if row['kind']=='point':return f'{number(values[0],3)} / {number(WINDOW,2)}'
    if row['kind']=='soil':return f'{number(values[0],3)} × {number(values[2],2)}'
    if row['kind']=='area' and row.get('q') is not None:
        return f'{number(values[1],3)} × {number(values[2],3)}'
    expression=' × '.join(number(v,3) for v in values[:3])
    if abs(values[3]-1)>1e-8:expression+=' × '+number(values[3],3)
    return expression


def position_text(row):
    origin='uličního' if row['key'] in ('east','west','s03_s04','s04_s05','s01_s02') else 'východního'
    return f"{number(row['start'],3)}–{number(row['end'],3)} m od {origin} vnějšího líce zdiva 1.NP"


def verdict(pressure):
    return '**Vyhovuje**' if pressure<=RDT else '**Nevyhovuje této kontrole**'


def make_figure(data,folder):
    import matplotlib
    matplotlib.use('Agg');matplotlib.rcParams['svg.fonttype']='none'
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    fig,ax=plt.subplots(figsize=(7.4,7.2))
    for i,row in enumerate(data['results'],1):
        k=row['key'];c=row['wall_centre'][1-row['axis']];lo,hi=row['wall_span'];w=row['width_m'];vertical=row['axis']==1
        ax.add_patch(Rectangle((c-w/2,lo) if vertical else (lo,c-w/2),w if vertical else hi-lo,
                              hi-lo if vertical else w,facecolor='#ececec',edgecolor='#888',linewidth=.6))
        start,end=row['start'],row['end'];color='#c32632' if row['pressure_kPa']>RDT else '#176ca0'
        ax.plot([c,c] if vertical else [start,end],[start,end] if vertical else [c,c],color=color,lw=5,solid_capstyle='butt')
        x,y=(c,(start+end)/2) if vertical else ((start+end)/2,c)
        dx=-.7 if k=='east' else .7 if k=='west' else .48
        dy=.52 if k in ('front','back','garden_rooms') else 0
        ax.annotate(f"K{i}: {row['pressure_kPa']:.1f} kPa",(x,y),xytext=(x+dx,y+dy),fontsize=8,
                    ha='center',bbox=dict(facecolor='white',edgecolor='none',alpha=.9),
                    arrowprops=dict(arrowstyle='-',lw=.6,color=color))
    ax.set_aspect('equal');ax.set_xlim(-1.4,10.2);ax.set_ylim(-.9,9.8)
    ax.set_xlabel('Vzdálenost od východního líce zdiva 1.NP [m]')
    ax.set_ylabel('Vzdálenost od uličního líce zdiva 1.NP [m]')
    ax.set_title('Rozhodující kontrolní metry základových pasů',fontsize=12)
    ax.text(.5,-.13,'Modrá: do 150 kPa. Červená: překročení v kontrolním modelu.\n'
            'Úsečky označují 1 m zatížení; nejde o mapu skutečných kontaktních tlaků.',
            transform=ax.transAxes,ha='center',fontsize=8)
    fig.tight_layout();target=folder/(TITLE+' – úseky.svg')
    fig.savefig(target,bbox_inches='tight');fig.savefig(ROOT/'build/house2/foundation_segments.png',dpi=150,bbox_inches='tight')
    plt.close(fig)
    return target


def make_workbook(data,target):
    # Reuse the repository's dependency-free OOXML writer and numeric caches.
    from pbr_review import Sheet,save_xlsx
    summary=Sheet('Přehled',('Pas','Šířka [m]','G [kN/m]','Q [kN/m]','S [kN/m]','Celkem [kN/m]','Tlak [kPa]','Využití [%]'))
    summary.widths={1:44,2:15,3:17,4:17,5:17,6:20,7:17,8:17}
    sheets=[summary];expected=[]
    for index,row in enumerate(data['results'],1):
        sheet=Sheet(f'K{index}')
        sheet.widths={1:48,2:9,3:17,4:17,5:17,6:16,7:17,8:17,9:29,10:65}
        sheet.freeze=8
        for r,label,value in ((1,LABELS[row['key']],None),(2,'Kontrolní délka L [m]',WINDOW),
            (3,'Šířka pasu B [m]',row['width_m']),(4,'Rdt [kPa]',RDT),(5,'g [m/s²]',GRAVITY),
            (6,'Začátek úseku [m]',row['start']),(7,'Konec úseku [m]',row['end'])):
            sheet.put(r,1,label,style=1 if r==1 else 0)
            if value is not None:sheet.put(r,2,value,style=2)
        headers=('Položka','G/Q/S','h/t/F/V/L','b nebo bp','γ/q/1/L','Podíl délky','kN/m','kg/m','Význam součinu','Poznámka')
        for c,h in enumerate(headers,1):sheet.put(8,c,h,style=1)
        for r,item in enumerate(row['ledger'],9):
            values,rule=factors(item)
            sheet.put(r,1,item['label']);sheet.put(r,2,item['case'])
            for c,value in enumerate(values,3):
                formula='1/$B$2' if item['kind']=='point' and c==5 else None
                if c==4 and item['label'] in ('ŽB základový pas 600 mm','Náběh výškového odskoku pasu'):formula='$B$3'
                if c==4 and item['label']=='Náhradní zatížení střechou':formula='$B$5/1000'
                sheet.put(r,c,value,formula=formula,style=2)
            sheet.put(r,7,item['force_kN']/WINDOW,formula=f'C{r}*D{r}*E{r}*F{r}',style=3)
            sheet.put(r,8,item['kg_per_m'],formula=f'G{r}*1000/$B$5',style=3)
            sheet.put(r,9,rule);sheet.put(r,10,item.get('note',''),style=4)
        last=8+len(row['ledger']);s=last+2
        for offset,case in enumerate(('G','Q','S')):
            sheet.put(s+offset,1,'Součet '+case,style=1)
            sheet.put(s+offset,7,row['loads_kN'][case]/WINDOW,
                      formula=f'SUMIF(B9:B{last},"{case}",G9:G{last})',style=3)
        total=s+3;pressure=s+4;utilization=s+5
        sheet.put(total,1,'Celkem [kN/m]',style=1)
        sheet.put(total,7,row['total_kN']/WINDOW,formula=f'SUM(G{s}:G{s+2})',style=3)
        sheet.put(pressure,1,'Průměrný tlak kontrolního metru [kPa]',style=1)
        sheet.put(pressure,7,row['pressure_kPa'],formula=f'G{total}/$B$3',style=3)
        sheet.put(utilization,1,'Využití [%]',style=1)
        sheet.put(utilization,7,row['utilization_percent'],formula=f'G{pressure}/$B$4*100',style=3)
        sheet.put(utilization+2,1,'Rozměry zdiva se počítají bez odečtení otvorů. G/Q/S bez dílčích součinitelů. Volumetrická γ v kN/m³, plošná q v kN/m².',style=4)
        sheet.put(utilization+3,1,'Změna B aktualizuje tíhu pasu a tlak. Připadající šířky podlah a objem zeminy je nutno podle nové geometrie upravit samostatně. Změna vstupů nepřevybírá rozhodující úsek ani nepřepočítá krov.',style=4)
        sheets.append(sheet)
        values=(LABELS[row['key']],row['width_m'],*(row['loads_kN'][case]/WINDOW for case in ('G','Q','S')),
                row['total_kN']/WINDOW,row['pressure_kPa'],row['utilization_percent'])
        links={2:'B3',3:f'G{s}',4:f'G{s+1}',5:f'G{s+2}',6:f'G{total}',7:f'G{pressure}',8:f'G{utilization}'}
        for c,value in enumerate(values,1):summary.put(index+1,c,value,
            formula=f"'{sheet.name}'!{links[c]}" if c in links else None,style=3 if c>1 else 0)
        expected.append(dict(sheet=sheet.name,pressure_cell=f'G{pressure}',pressure=row['pressure_kPa'],
                             utilization_cell=f'G{utilization}',utilization=row['utilization_percent']))
    reactions=Sheet('Bodové reakce',('Pas','Varianta','Položka','G/Q/S','Poloha [m]','Síla [kN]','Identifikace podpory'))
    reactions.widths={1:23,2:15,3:38,4:10,5:17,6:17,7:45}
    for r,point in enumerate(data['point_reactions'],2):
        for c,value in enumerate((LABELS[point['key']],{'fixed':'pevné','sliding':'posuvné','both':'společné'}[point['variant']],point['label'],point['case'],point['station'],point['force_kN'],point['note']),1):
            reactions.put(r,c,value,style=3 if c in (5,6) else 0)
    sheets.append(reactions)
    pad=data['chimney'];sheet=Sheet('P1')
    sheet.widths={1:48,2:15,3:20,4:20,5:20,6:20}
    sheet.put(1,1,'Patka komína 900 × 800 mm',style=1)
    for r,label,value in ((3,'Plocha patky [m²]',pad['area_m2']),(4,'Rdt [kPa]',RDT),(5,'g [m/s²]',GRAVITY)):
        sheet.put(r,1,label);sheet.put(r,2,value,style=2)
    for c,h in enumerate(('Položka','G/Q','Množství','Jednotková tíha','Síla [kN]','Hmotnost [kg]'),1):sheet.put(7,c,h,style=1)
    for r,item in enumerate(pad['ledger'],8):
        for c,value in enumerate((item['label'],item['case'],item['factor'],item['rate']),1):sheet.put(r,c,value,style=2 if c in (3,4) else 0)
        sheet.put(r,5,item['force_kN'],formula=f'C{r}*D{r}',style=3)
        sheet.put(r,6,item['force_kN']*1000/GRAVITY,formula=f'E{r}*1000/$B$5',style=3)
    total=9+len(pad['ledger']);pressure=total+1;util=total+2
    sheet.put(total,1,'Celkem [kN]',style=1);sheet.put(total,5,pad['total_kN'],formula=f'SUM(E8:E{total-2})',style=3)
    sheet.put(pressure,1,'Tlak [kPa]',style=1);sheet.put(pressure,5,pad['pressure_kPa'],formula=f'E{total}/$B$3',style=3)
    sheet.put(util,1,'Využití [%]',style=1);sheet.put(util,5,pad['utilization_percent'],formula=f'E{pressure}/$B$4*100',style=3)
    sheets.append(sheet)
    expected.append(dict(sheet=sheet.name,pressure_cell=f'E{pressure}',pressure=pad['pressure_kPa'],utilization_cell=f'E{util}',utilization=pad['utilization_percent']))
    notes=Sheet('Metoda',('Položka','Význam'))
    notes.widths={1:35,2:110}
    for r,pair in enumerate((('Kontrolní metr','Jednometr posouzený samostatně, bez podélného roznesení bodových reakcí do sousedních metrů.'),
        ('Nejde o vypočtený roznos','Délka 1 m je zvolená kontrolní délka, nikoli odvozená délka roznosu zdiva nebo základů.'),
        ('Bodové síly','Celá příslušná reakce se zahrne do úseku, ve kterém leží její poloha. Záporné příznivé reakce se neuplatňují.'),
        ('Otvory','Tíha zdiva není snížena o okna a dveře. Koncentrace sil do skutečných ostění nejsou tímto postupem posouzeny.'),
        ('Horní věnec',f"Šířka nejméně 0,300 m, výška nejméně {data['upper_ring_allowance_m'][1]:.3f} m. Výpočtová rezerva nemění geometrii domu."),
        ('Základová půda','Předpoklad Rdt = 150 kPa vyžaduje ověření geologických poměrů.'),
        ('Změny v sešitu','Přepočítají zde uvedený úsek. Šířka B je propojena s vlastní tíhou pasu a tlakem; připadající šířky podlah a objem zeminy se při změně geometrie upraví samostatně. Pro nové rozhodující místo je nutný nový průběh zatížení.'),
        ('Patka komína','Posouzena na listu P1 a v PDF na celé ploše, nikoli jako liniový metr.')) ,2):
        notes.put(r,1,pair[0]);notes.put(r,2,pair[1],style=4)
    if data.get('basis')=='fixed_roof':
        notes.put(10,1,'Střešní zatížení')
        notes.put(10,2,f"Náhrada {data['roof_allowance_kg_m']:g} kg/m na všech pasech kromě S.01–S.02. Skutečné bodové reakce krovu a pozednice se nepřičítají.",style=4)
        notes.put(11,1,'Sníh a shoda zpráv')
        notes.put(11,2,'Sníh je zahrnut do pevné střešní položky; samostatná složka S je nulová. Výsledky odpovídají zprávě D.2.2-01 a příloze D.2.2-02.',style=4)
    sheets.append(notes);save_xlsx(sheets,target)
    return expected


def publish(data):
    """Publish the current fixed-roof basis consistently in both official reports.

    Actual roof reactions remain available in the calculation cache for studies.
    """
    from foundation_report import publish_reports
    publish_reports()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--publish-only',action='store_true');args=parser.parse_args()
    data=load_cached() if args.publish_only else calculate()
    publish(data)


if __name__=='__main__':main()
