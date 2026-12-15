"""Preliminary NOP300-2250 check for both 1675mm ground openings.

Uses current IFC beam grids; no regeneration or model/official changes.
"""
from pathlib import Path
import hashlib,json,math
from roof_frame_3d_house2 import House2Inputs
ROOT=Path(__file__).resolve().parent


def effects(points,loads,start,end,supports,q,faces):
 a,b=supports;L=b-a
 rb=(sum(P*(y-a) for y,P in zip(points,loads))+q*(end-start)*((start+end)/2-a))/L
 ra=sum(loads)+q*(end-start)-rb
 moment=lambda y:ra*max(0,y-a)+rb*max(0,y-b)-sum(P*max(0,y-x) for x,P in zip(points,loads))-q*max(0,y-start)**2/2
 shear=lambda y:ra*(y>a)+rb*(y>b)-sum(P for x,P in zip(points,loads) if x<y)-q*(y-start)
 stations=sorted(set([start,end,a,b,*faces,*points]))
 candidates=stations.copy()
 for lo,hi in zip(stations,stations[1:]):
  mid=(lo+hi)/2
  x=start+(ra*(mid>a)+rb*(mid>b)-sum(P for y,P in zip(points,loads) if y<mid))/q
  if lo<x<hi:candidates.append(x)
 vv=[]
 for lo,hi in zip(stations,stations[1:]):
  if lo>=faces[0]-1e-8 and hi<=faces[1]+1e-8:
   vv.extend([shear(lo+1e-7),shear(hi-1e-7)])
 return dict(MEd_kNm=max(abs(moment(y)) for y in candidates),
             VEd_at_or_inside_support_faces_kN=max(abs(v) for v in vv),
             reactions_kN=[ra,rb],force_residual_kN=ra+rb-sum(loads)-q*(end-start))


def calculate():
 data=House2Inputs(ROOT/'house2.py');inp=json.loads((ROOT/'build/house2/ytong_lintel_check/inputs.json').read_text())
 assert inp['house_source_sha256']==hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest()
 slabs={x['name']:x for x in inp['slabs']};results=[]
 lo=data.get('STAIRWAY_OPENING_FRONT_Y');clear=data.get('HALLWAY_OPENING_LENGTH');hi=lo+clear
 bearing=(2.25-clear)/2;start=lo-bearing;end=hi+bearing;supports=[lo-bearing/2,hi+bearing/2]
 floor_g=3.28+.015*18+data.get('CEMFLOW_AND_FINISH_THICKNESS')*22+.03*.6
 for corrected in [False,True]:
  for partition in [0.,.5]:
   design_area=1.35*(floor_g+partition)+1.5*3.
   for name,keys in [('room3',['Ceiling - 0.03 Pokoj 3','Ceiling - 0.05 Koupelna a chodba']),
                     ('stairs',['Ceiling - 0.05 Koupelna a chodba','Ceiling - Schodiště'])]:
    pp=[];yy=[];qequiv=1.35*.3*.21*25
    for key in keys:
     slab=slabs[key];span=3.75 if corrected and '0.03' in key else slab['span_m']
     qequiv+=design_area*span/2
     for y,width in zip(slab['y_m'],slab['tributary_width_m']):
      if start<=y<=end:
       yy.append(y);pp.append(design_area*span*width/2)
    q=1.35*(.3*.21*25+141*9.81/1000/2.25)
    r=effects(yy,pp,start,end,supports,q,[lo,hi])
    r.update(opening=name,room3_bearing_corrected=corrected,partition_allowance_kPa=partition,
             equivalent_external_uniform_kN_m=qequiv,points_y_m=yy,point_loads_kN=pp,
             M_utilisation=r['MEd_kNm']/26.04,V_utilisation=r['VEd_at_or_inside_support_faces_kN']/30.41)
    results.append(r)
 return dict(house_source_sha256=inp['house_source_sha256'],opening_m=clear,stock_length_m=2.25,
             bearing_each_m=bearing,calc_span_m=supports[1]-supports[0],
             product='Ytong NOP300-2250, 2250x300x249',MRd_kNm=26.04,VRd_kN=30.41,
             tabulated_external_design_UDL_kN_m=30.6,floor_dead_kN_m2=floor_g,
             assumptions='Full beam-length tributary strip conservative; no near-support direct-strut reduction, no composite ring-beam or masonry arching credit; roof/HEB forces outside opening; bearings not verified',
             cases=results)


if __name__=='__main__':
 r=calculate();out=ROOT/'build/house2/ytong_lintel_check/results.json';out.write_text(json.dumps(r,indent=2)+'\n')
 for x in r['cases']:
  print(x['opening'],'corrected',x['room3_bearing_corrected'],'partitions',x['partition_allowance_kPa'],
        'M',x['MEd_kNm'],'V',x['VEd_at_or_inside_support_faces_kN'],'util M/V',x['M_utilisation'],x['V_utilisation'],'q',x['equivalent_external_uniform_kN_m'])
