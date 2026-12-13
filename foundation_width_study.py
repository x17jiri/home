"""Footing-width sensitivity at 3 kPa residential live load; no model edits.

Reuses the checked superstructure reactions, but recomputes overlapping base
areas, footing weight, soil cover and directly supported basement-floor loads.
Run with .venv-pdf/bin/python foundation_width_study.py.
"""
from collections import defaultdict
from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

import numpy as np
from scipy.optimize import least_squares
from shapely.geometry import box
from shapely.ops import polygonize, unary_union

from foundation_loads import Estimate, DENSITY
from ifc_utils import House

ROOT=Path(__file__).resolve().parent
TARGET=120.0
DYNAMIC={'Vlastní tíha základových pasů','Zemina nad pasy','Základová deska',
         'Suterénní podlahy','Suterénní užitné','Dolní suterénní schody'}


def moments(poly):
    """Area, integral(x), integral(y), integral(x*y), with holes removed."""
    if poly.is_empty or poly.area<1e-12:return np.zeros(4)
    if poly.geom_type!='Polygon':return sum((moments(p) for p in poly.geoms),np.zeros(4))
    def ring(coords):
        a=np.asarray(coords);x,y=a[:-1,0],a[:-1,1];xx,yy=a[1:,0],a[1:,1]
        cross=x*yy-xx*y
        return np.sign(sum(cross))*sum(cross*(2*x*y+x*yy+xx*y+2*xx*yy))/24
    return np.array([poly.area,poly.area*poly.centroid.x,poly.area*poly.centroid.y,
                     ring(poly.exterior.coords)-sum(ring(r.coords) for r in poly.interiors)])


class Study:
    def __init__(self,data,v):
        self.data,self.v=data,v
        self.e=Estimate(v)
        self.keys=list(self.e.footings)
        self.rows={r['key']:r for r in data['footings']}
        self.current={k:f['width'] for k,f in self.e.footings.items()}
        self.floor_multiplier=3./data.get('assumptions',{}).get('residential_live_kPa',2.)
        self.fixed=defaultdict(lambda:defaultdict(float))
        for t in data['terms']:
            if t['category'] in DYNAMIC:continue
            force=t['force_kN']*(self.floor_multiplier if t['category']=='Užitné zatížení obytných podlaží' else 1.)
            for k,f in t['allocation'].items():self.fixed[k][t['case']]+=force*f
        self.fields=[]
        self.field(self.e.footprint(v['basement_base_plate']),3.75,0.)
        for floor in v['basement_room_floors']:
            poly=self.e.footprint(floor);q=.005*12
            for mat,t in v['BASEMENT_ROOM_FLOOR_LAYERS'][floor.room_id]:
                q+=t*(DENSITY['eps'] if mat in ('Polystyrene','PIR') else DENSITY['gypsum_fibre']
                      if mat=='Gypsum fibreboard' else DENSITY['screed'])
            self.field(poly,q,0.)
            live=poly
            if floor.room_id=='S.05':
                live=live.difference(unary_union([self.e.footprint(v['basement_lower_stairs'].flight),
                    *(self.e.footprint(p) for p in v['basement_stair_landings'])]))
            self.field(live,0.,2.5 if floor.room_id=='S.03' else 3.)
        for part in (*v['basement_split_stair_supports'],v['basement_lower_stairs'].flight,
                     *v['basement_stair_landings']):
            mat=self.e.element.get_material(part,should_skip_usage=True)
            density=DENSITY['fireboard'] if 'PROMATECT' in getattr(mat,'Name','') else DENSITY['timber']
            poly=self.e.footprint(part)
            self.field(poly,self.e.mesh(part)[2]*density/poly.area,0.)
        for part in (v['basement_lower_stairs'].flight,*v['basement_stair_landings']):
            self.field(self.e.footprint(part),0.,3.)
        self.soil_fields=[]
        plate=self.e.footprint(v['basement_base_plate'])
        walls=unary_union([self.e.footprint(w) for w in v['foundation_walls_below_base_plate']])
        step=v['FOUNDATION_STREET_STEP_Y'];drop=v['FOUNDATION_STREET_STEP_DROP']
        self.soil_fields.append((plate.difference(walls).intersection(box(-100,-100,100,step)),
                                np.array([drop*20,0.,0.,0.])))
        outside=box(-100,-100,100,100).difference(plate.buffer(
            v['EXTERIOR_XPS_INSULATION_THICKNESS']+v['FACADE_THICKNESS'],join_style=2)).difference(walls)
        w,d=v['HOUSE_WIDTH'],v['HOUSE_DEPTH']
        se,sw,ge,gw=[v['earth_to_z'](v[n]) for n in ('TERRAIN_STREET_EAST_ELEVATION',
            'TERRAIN_STREET_WEST_ELEVATION','TERRAIN_GARDEN_EAST_ELEVATION','TERRAIN_GARDEN_WEST_ELEVATION')]
        dx,dy,dxy=sw-se,ge-se,gw-sw-ge+se
        for x0,x1,ax,bx in ((-100,0,0,0),(0,w,1/w,0),(w,100,0,1)):
            for y0,y1,ay,by in ((-100,0,0,0),(0,d,1/d,0),(d,100,0,1)):
                for lo,hi,fall in ((-100,step,drop),(step,100,0)):
                    poly=outside.intersection(box(x0,max(y0,lo),x1,min(y1,hi))) if min(y1,hi)>max(y0,lo) else None
                    if poly is None or poly.is_empty:continue
                    top=v['BASEMENT_SLAB_BOTTOM_Z']-fall
                    coef=np.array([se+dx*bx+dy*by+dxy*bx*by-top,
                        dx*ax+dxy*ax*by,dy*ay+dxy*bx*ay,dxy*ax*ay])*20
                    self.soil_fields.append((poly,coef))

    def field(self,poly,g,q):
        self.fields.append((poly,g,q))

    def polygons(self,widths):
        polys={}
        for k,f in self.e.footings.items():
            if k=='chimney':polys[k]=f['polygon'];continue
            x0,y0,x1,y1=f['polygon'].bounds
            half=(widths[k]-f['width'])/2
            polys[k]=box(x0-half,y0-half,x1+half,y1+half)
        # Retain square outside corners as the adjacent strip widths change.
        east,west,front,back=(polys[k].bounds for k in ('east','west','front','back'))
        polys['east']=box(east[0],front[1],east[2],back[3])
        polys['west']=box(west[0],front[1],west[2],back[3])
        polys['front']=box(east[0],front[1],west[2],front[3])
        polys['back']=box(east[0],back[1],west[2],back[3])
        return polys

    def evaluate(self,widths):
        polys=self.polygons(widths)
        areas=defaultdict(float);dyn=defaultdict(lambda:np.zeros(2))
        step=self.v['FOUNDATION_STREET_STEP_Y'];drop=self.v['FOUNDATION_STREET_STEP_DROP']
        for face in polygonize(unary_union([p.boundary for p in polys.values()])):
            point=face.representative_point();keys=[k for k,p in polys.items() if p.covers(point)]
            if not keys:continue
            # Constant minimum depth + 1:1 transition below the normal-level top.
            ramp=face.intersection(box(-100,step,100,step+drop))
            volume=.6*face.area+(step+drop)*ramp.area-ramp.area*ramp.centroid.y if not ramp.is_empty else .6*face.area
            g=25*volume;q=0.
            for poly,fg,fq in self.fields:
                a=face.intersection(poly).area
                g+=a*fg;q+=a*fq
            for poly,coef in self.soil_fields:
                g+=float(moments(face.intersection(poly))@coef)
            for k in keys:
                areas[k]+=face.area/len(keys)
                dyn[k]+=np.array([g,q])/len(keys)
        result={}
        for k in self.keys:
            candidates={}
            for variant in ('sliding','fixed'):
                roof=self.data['roof'][variant].get(k,{})
                g=self.fixed[k]['G']+dyn[k][0]+roof.get('G',0.)
                q=self.fixed[k]['Q']+dyn[k][1];s=roof.get('S',0.)
                candidates[variant]=dict(G_kN=g,Q_kN=q,S_kN=s,total_kN=g+q+s,
                    pressure_kPa=(g+q+s)/areas[k],utilization_percent=(g+q+s)/areas[k]/1.5)
            variant=max(candidates,key=lambda k:candidates[k]['total_kN'])
            result[k]=dict(width_m=widths[k],shared_area_m2=areas[k],variant=variant,**candidates[variant])
        return result


def main():
    # Check the moment integral independently against a rectangular domain.
    assert np.allclose(moments(box(-1,2,3,5)),[12,12,42,42])
    assert np.allclose(moments(box(0,0,2,2).difference(box(.5,.5,1.5,1.5))),[3,3,3,3])
    data=json.loads((ROOT/'build/house2/foundation_loads.json').read_text())
    for name,digest in data['source_hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Stale loads: '+name
    with patch.object(sys,'argv',[str(ROOT/'house2.py')]),patch.object(House,'write'),redirect_stdout(StringIO()):
        v=runpy.run_path(str(ROOT/'house2.py'))
    study=Study(data,v)
    current=study.evaluate(study.current)
    # At unchanged widths, direct geometry integration should reproduce the
    # previous 50 mm quadrature result; allow its measured discretization error.
    errors={}
    for k,row in study.rows.items():
        extra=sum(t['force_kN']*(study.floor_multiplier-1)*t['allocation'].get(k,0) for t in data['terms']
                  if t['category']=='Užitné zatížení obytných podlaží')
        expected=max(x['total_kN'] for x in row['variants'].values())+extra
        errors[k]=current[k]['total_kN']-expected
    print('Baseline reproduction residuals kN:',errors,flush=True)
    # Exact polygon intersections replace the former centroid grid at the
    # strip boundaries; compare relative error rather than a fixed 1 kN limit.
    assert all(abs(errors[k])/current[k]['total_kN']<.005 for k in errors),errors
    keys=[k for k in study.keys if k!='chimney']
    def residual(x):
        r=study.evaluate({**study.current,**dict(zip(keys,x))})
        return np.array([r[k]['pressure_kPa']/TARGET-1 for k in keys])
    fit=least_squares(residual,[study.current[k]*current[k]['pressure_kPa']/TARGET for k in keys],
                      bounds=(.35,1.2),xtol=1e-7,ftol=1e-7,gtol=1e-7)
    assert fit.success and max(abs(residual(fit.x)))<1e-4,fit.message
    exact_widths={**study.current,**dict(zip(keys,map(float,fit.x)))}
    rounded_widths={**study.current,**{k:float(np.ceil(w/.05-1e-8)*.05) for k,w in zip(keys,fit.x)}}
    result=dict(residential_live_kPa=3.,target_pressure_kPa=TARGET,Rdt_kPa=150.,
                current=current,target=study.evaluate(exact_widths),rounded=study.evaluate(rounded_widths),
                baseline_residuals_kN=errors,source_hashes=data['source_hashes'])
    (ROOT/'build/house2/foundation_width_study.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    lines=['# Variantní šířky základových pasů při cílovém využití 80 %','',
           'Neprovedená varianta; aktuální model ani oficiální zpráva nejsou změněny. '
           'Obytné podlahy 3,0 kN/m²; Rdt 150 kPa; cílový průměrný tlak 120 kPa. '
           'Superstruktura a oba modely krovu zůstávají stejné. Přepočteny jsou půdorysy '
           'pasů, sdílené průniky, vlastní tíha včetně stupně, zemina nad pasy a '
           'přímé zatížení základovou deskou a suterénními podlahami. '
           'Výška pasů zůstává 600 mm. Patka komína zůstává 900 × 800 mm.','',
           '| Pas | Nyní [mm] | Cíl 80 % [mm] | Zaokrouhlení nahoru [mm] | Využití po zaokrouhlení |',
           '|---|---:|---:|---:|---:|']
    for k in keys:
        a,b=result['target'][k],result['rounded'][k]
        lines.append(f"| {study.rows[k]['label']} | {study.current[k]*1000:.0f} | {a['width_m']*1000:.0f} | {b['width_m']*1000:.0f} | {b['utilization_percent']:.1f} % |")
    lines+=['','Nejde o návrh únosnosti betonových pasů ani místních maxim tlaku. '
            'Zmenšení půdorysu vyžaduje samostatné zohlednění excentricit, zemního tlaku, '
            'koncentrací pod pilíři a HEB a sedání. Závěr platí pro předpokládanou půdu '
            'a dosavadní průměrový přenos sil.']
    (ROOT/'foundation_width_study.md').write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines))


if __name__=='__main__':main()
