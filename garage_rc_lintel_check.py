"""Feasibility of a 250mm-deep garage RC lintel vs a 460mm integrated beam.

No house or official report changes. ULS flexure/shear screens only; no
crack/long-term deflection, anchorage, joint or fire design is claimed.
"""
from pathlib import Path
import hashlib,json,math
from scipy.optimize import brentq
from roof_heb_check import beam_effects
ROOT=Path(__file__).resolve().parent


def capacity(h, fck, bottom_n, bottom_phi, top_n, top_phi, *, width=300., links=10., cover=35., spacing=100., cot_theta=1.5):
 b=float(width);Es=200000.;fyd=500/1.15;fcd=.85*fck/1.5;ecu=.0035
 As=bottom_n*math.pi*bottom_phi**2/4;Asp=top_n*math.pi*top_phi**2/4
 d=h-cover-links-bottom_phi/2;dp=cover+links+top_phi/2
 def forces(x):
  sigma_bottom=min(fyd,Es*ecu*(d-x)/x)
  sigma_top=max(-fyd,min(fyd,Es*ecu*(x-dp)/x))
  # Deduct concrete displaced by compression reinforcement inside the
  # equivalent rectangular block. Force is signed positive compression.
  top_net=Asp*(sigma_top-(fcd if dp<.8*x else 0.))
  concrete=.8*b*x*fcd
  return As*sigma_bottom,concrete,top_net
 x=brentq(lambda x:forces(x)[1]+forces(x)[2]-forces(x)[0],dp*.5,d*.999)
 T,C,Cs=forces(x);M=(C*(d-.4*x)+Cs*(d-dp))/1e6
 z=.9*d;Asw=2*math.pi*links**2/4
 VRds=Asw/spacing*z*fyd*cot_theta/1000
 VRdmax=b*z*.6*(1-fck/250)*fcd/(cot_theta+1/cot_theta)/1000
 clear_bottom=(b-2*(cover+links)-bottom_n*bottom_phi)/(bottom_n-1)
 clear_top=(b-2*(cover+links)-top_n*top_phi)/(top_n-1)
 return dict(width_mm=b,height_mm=h,fck_MPa=fck,fcd_MPa=fcd,fyd_MPa=fyd,
             bottom_n=bottom_n,bottom_phi_mm=bottom_phi,As_mm2=As,top_n=top_n,top_phi_mm=top_phi,
             Asp_mm2=Asp,link_diameter_mm=links,link_spacing_mm=spacing,cot_theta=cot_theta,
             d_mm=d,dp_mm=dp,x_mm=x,x_over_d=x/d,tension_strain=ecu*(d-x)/x,
             yield_strain=fyd/Es,tension_force_kN=T/1000,MRd_kNm=M,lever_arm_mm=M*1e6/T,
             VRds_kN=VRds,VRdmax_kN=VRdmax,VRd_kN=min(VRds,VRdmax),
             bottom_clear_spacing_mm=clear_bottom,top_clear_spacing_mm=clear_top,
             link_max_spacing_mm=.75*d,shift_z_mm=z,
             notes='Strain compatibility, no moment redistribution; compression steel explicitly included. Not a complete design.')


def calculate(width=300.):
 p=ROOT/'build/house2/garage_lintel_heb_check/results.json';garage=json.loads(p.read_text())
 assert garage['source_sha256']==hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest()
 oldself=sum(v for label,v in garage['base_items_kN_m'] if label in ['HEB200','Beton mezi pásnicemi'])
 L=garage['span_m'];total=garage['total_length_m']
 variants=[capacity(250.,25.,4,20.,2,16.,width=width,spacing=80.),
           capacity(250.,30.,4,25.,4,20.,width=width,spacing=80.),
           capacity(460.,25.,3,20.,2,16.,width=width,spacing=125.,cot_theta=1.)]
 for r in variants:
  # Keep all old full-wall/ring bounds, only exchange steel+infill for a
  # complete RC beam. Ring/stub double counting is intentionally retained.
  delta=(r['width_mm']/1000*r['height_mm']/1000*25-oldself)*total/L
  cases=[]
  for c in garage['cases']:
   qd=c['qd_kN_m']+1.35*delta
   e=beam_effects(L,c['a_m'],c['P_design_kN'],qd)
   extra_tension=.5*e['V_kN']*r['cot_theta']
   demand_tension=e['M_kNm']*1000/r['lever_arm_mm']+extra_tension
   # M[kNm]*1000/z[mm] = kN, both M and V are independently enveloped.
   cases.append(dict(label=c['label'],ULS={key:e[key] for key in ['M_kNm','V_kN','RA_kN','RB_kN']},MEd_kNm=e['M_kNm'],VEd_kN=e['V_kN'],
                     bending_utilisation=e['M_kNm']/r['MRd_kNm'],
                     shear_utilisation=e['V_kN']/r['VRd_kN'],
                     additional_tension_kN=extra_tension,
                     conservative_flexure_shear_tension_utilisation=demand_tension/r['tension_force_kN']))
  r['cases']=cases
  r['bending_utilisation']=max(c['bending_utilisation'] for c in cases)
  r['shear_utilisation']=max(c['shear_utilisation'] for c in cases)
  r['tension_screen_utilisation']=max(c['conservative_flexure_shear_tension_utilisation'] for c in cases)
  r['reinforcement_fits_single_rows']=min(r['bottom_clear_spacing_mm'],r['top_clear_spacing_mm'])>=max(r['bottom_phi_mm'],r['top_phi_mm'],25.)
  r['strength_screen_pass']=max(r['bending_utilisation'],r['shear_utilisation'],r['tension_screen_utilisation'])<=1 and r['reinforcement_fits_single_rows']
 return dict(source_sha256=garage['source_sha256'],garage_load_cache_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
             clear_span_m=garage['clear_span_m'],span_m=L,bearing_assumed_m=.25,
             variants=variants,
             scope='Feasibility and ULS section screens only. Serviceability, anchorage/end ties, masonry bearing, joint integration and fire resistance remain unverified.')


if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument('--width',type=float,default=300.)
 args=parser.parse_args()
 r=calculate(args.width);out=ROOT/'build/house2/garage_rc_lintel_check';out.mkdir(parents=True,exist_ok=True)
 filename='results.json' if args.width==300 else f'results_{args.width:g}mm.json'
 (out/filename).write_text(json.dumps(r,indent=2)+'\n')
 for x in r['variants']:
  print(x['height_mm'],x['fck_MPa'],'bottom',x['bottom_n'],x['bottom_phi_mm'],'top',x['top_n'],x['top_phi_mm'],
        {k:x[k] for k in ['d_mm','x_over_d','MRd_kNm','VRd_kN','bending_utilisation','shear_utilisation','tension_screen_utilisation','strength_screen_pass']})
