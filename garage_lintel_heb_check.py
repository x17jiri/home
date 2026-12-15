"""Conservative preliminary HEB200 comparison for the current garage opening.

Includes a uniform full-wall bound and alternatives transferring upper loads
through the room 0.03 window jambs. No model or official report changes.
"""
from pathlib import Path
from dataclasses import asdict
import json,hashlib,math
from roof_frame_3d_house2 import House2Inputs,Layout
from lintel_heb_check import PROPERTIES
from roof_heb_check import beam_effects
from steel_profiles import heb_section
ROOT=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def calculate():
 d=House2Inputs(ROOT/'house2.py');p=PROPERTIES[200];s=heb_section(200)
 cache=json.loads((ROOT/'build/house2/roof_report/results.json').read_text())
 previous=ROOT/'build/house2/ring_beam_design/before/house2.py'
 assert sha(previous)==cache['source_hashes']['house2.py']
 for name,h in cache['source_hashes'].items():
  if name!='house2.py':assert sha(ROOT/name)==h,name
 layout=lambda p:json.loads(json.dumps(asdict(Layout.from_house(p,rafter_connectors=False)),default=str))
 before,now=layout(previous),layout(ROOT/'house2.py');before.pop('source');now.pop('source');assert before==now
 # Maximum from EITHER gable of each purlin, both restraint variants, all
 # 64 snow patterns. Deliberately assign both independent peaks to this one
 # garage header; no load is deducted for a peak occurring at the back gable.
 roof_points=[max(x['F_vertical_kN'] for c in cache['bearing_cases'].values()
              for x in c['rows'] if x['kind']=='purlin_gable' and x['member']==member)
              for member in ['P1','P2']]
 roof=sum(roof_points)
 clear=d.get('GARAGE_FRONT_OPENING_WIDTH');bearing=.25;L=clear+bearing;total=clear+2*bearing
 # Preserve centre alignment of 300mm basement and 240mm above-ground walls.
 basement_east_inner=d.get('BWT')/2+d.get('BASEMENT_WALL_THICKNESS')/2
 opening_left=basement_east_inner+d.get('GARAGE_FRONT_OPENING_SIDE_CLEARANCE')
 support_left=opening_left-bearing/2
 height_ground=d.get('ground_floor_height')
 height_upper=d.get('PURLIN_Z')-d.get('PURLIN_SIZE')[1]/2-d.get('UPPER_FLOOR_START')
 ring=d.get('UPPER_RING_BEAM_HEIGHT')
 floor_ground=3.28+.015*18+d.get('CEMFLOW_AND_FINISH_THICKNESS')*22+.12*.3+.03*.6
 floor_upper=3.28+.015*18+d.get('CEMFLOW_AND_FINISH_THICKNESS')*22+.03*.6
 items_base=[('Plný pruh zdiva 1.NP bez odečtu okna',height_ground*.24*20),
             ('Povrchy a izolace 1.NP',height_ground*.560),
             ('ŽB věnec nad 1.NP',.21*.24*25),
             ('Pruh nad garážovým otvorem',.25*.30*24),
             ('Povrchy pruhu nad vraty',.25*.356),
             ('ŽB věnec nad 1.PP',.21*.30*25),
             ('Okrajový pás obou stropů a podlah, 2×0,5 m',.5*(floor_ground+floor_upper)),
             ('HEB200',p['mass']*9.81/1000),
             ('Beton mezi pásnicemi',(s.width*s.height-p['A_cm2']*1e-4)*25)]
 items_upper=[('Plný obdélník horního štítu, bez odečtu oken a sklonu',height_upper*.24*18),
              ('Povrchy a izolace horního štítu',height_upper*.560),
              ('Horní věnec',ring*.24*25)]
 gbase=sum(v for _,v in items_base)*total/L;gupper=sum(v for _,v in items_upper)*total/L
 qlive=2*.5*3.
 # Coordinates of ground room 0.03 window from current constants, transferred
 # to centres of assumed 250mm-wide masonry jamb strips.
 window_left=d.get('BWT')+d.get('THIRD_ROOM_WINDOW_EAST_CLEARANCE')
 window_width=d.get('ROOM_WINDOW_WIDTH')
 jambs=[window_left-bearing/2,window_left+window_width+bearing/2]
 cases=[]
 for label,point,a,g in [('Full rectangular walls + both roof forces at centre',roof,L/2,gbase+gupper),
                       ('All upper-wall and roof load at east window jamb',roof+1.35*gupper*L,jambs[0]-support_left,gbase),
                       ('All upper-wall and roof load at west window jamb',roof+1.35*gupper*L,jambs[1]-support_left,gbase)]:
  assert 0<a<L
  qd=1.35*g+1.5*qlive
  effect=beam_effects(L,a,point,qd,I=p['Iy_cm4']*1e-8,Av=p['Av_cm2']*1e-4)
  # Full factored force and load retained: numerical upper deflection bound,
  # not a service load combination and not presented as the actual deflection.
  cases.append(dict(label=label,P_design_kN=point,a_m=a,g_kN_m=g,qd_kN_m=qd,ULS=effect))
 E=210e6;G=E/2.6;Iz=p['Iz_cm4']*1e-8;It=p['It_cm4']*1e-8;Iw=p['Iw_1e9mm6']*1e-9
 MR=p['Wel_cm3']*235/1000;VR=p['Av_cm2']*235/10/math.sqrt(3)
 pref=math.pi**2*E*Iz/L**2;zg=s.height/2;C2=2.
 Mcr=pref*(math.sqrt(Iw/Iz+L**2*G*It/(math.pi**2*E*Iz)+(C2*zg)**2)-C2*zg)
 lam=math.sqrt(MR/Mcr);phi=.5*(1+.34*(lam-.2)+lam*lam);chi=min(1.,1/(phi+math.sqrt(phi*phi-lam*lam)))
 for c in cases:
  # Reuse an independent FE check for each point + UDL load system, mapping
  # its actual force to an equivalent q for that checker through explicit solve below.
  from Pynite import FEModel3D
  m=FEModel3D();m.add_material('S',E,G,.3,0);m.add_section('HEB',p['A_cm2']*1e-4,Iz,p['Iy_cm4']*1e-8,It)
  for name,x in [('A',0.),('B',L)]:m.add_node(name,x,0,0);m.def_support(name,name=='A',True,True,True,True,False)
  m.add_member('B','A','B','S','HEB');m.add_member_pt_load('B','FY',-c['P_design_kN'],c['a_m'],case='Q')
  m.add_member_dist_load('B','FY',-c['qd_kN_m'],-c['qd_kN_m'],case='Q');m.add_load_combo('U',{'Q':1});m.analyze_linear(check_stability=True)
  assert math.isclose(m.nodes['A'].RxnFY['U'],c['ULS']['RA_kN'],rel_tol=1e-8)
  assert math.isclose(max(abs(m.members['B'].min_moment('Mz','U')),abs(m.members['B'].max_moment('Mz','U'))),c['ULS']['M_kNm'],rel_tol=1e-8)
  c['bending_utilisation']=c['ULS']['M_kNm']/MR;c['LTB_utilisation']=c['ULS']['M_kNm']/(chi*MR)
  c['shear_utilisation']=c['ULS']['V_kN']/VR
  c['support_pressure_MPa']=c['ULS']['V_kN']/(s.width*bearing)/1000
 return dict(source_sha256=sha(ROOT/'house2.py'),size=200,steel='S235',clear_span_m=clear,
             bearing_m=bearing,span_m=L,total_length_m=total,opening_left_x_m=opening_left,
             upper_wall_height_bound_m=height_upper,roof_independent_peak_kN=roof_points,
             roof_load_design_bound_kN=roof,base_items_kN_m=items_base,upper_items_kN_m=items_upper,
             live_edge_load_kN_m=qlive,cases=cases,MRd_kNm=MR,VRd_kN=VR,Mcr_kNm=Mcr,MbRd_kNm=chi*MR,
             LTB_assumptions='Fork ends, free warping, full unrestrained span, C1=1 C2=2, top flange loading; curve b',
             scope='Preliminary ambient steel member check. Masonry/concrete bearing, full opening load path and fire resistance not verified.',
             independent_checks_pass=True)


if __name__=='__main__':
 r=calculate();out=ROOT/'build/house2/garage_lintel_heb_check';out.mkdir(parents=True,exist_ok=True)
 (out/'results.json').write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps({k:v for k,v in r.items() if k not in ['base_items_kN_m','upper_items_kN_m']},indent=2))
