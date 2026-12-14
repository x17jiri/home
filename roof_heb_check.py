"""Longer HEB below roof post POST1.1; ambient-temperature gravity checks.

Reuses checked ULS reactions, solves only SLS roof cases still needed for the
steel deflection. Does not execute house2.py or regenerate any drawings/IFC.
"""
from pathlib import Path
import hashlib
import json
import math

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/roof_report/heb_results.json'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked_roof():
    path=OUT.parent/'results.json';data=json.loads(path.read_text())
    for name,digest in data['source_hashes'].items():
        if sha(ROOT/name)!=digest:raise ValueError('Stale roof cache: '+name)
    if sha(ROOT/'build/house2/purlin_check/results.json')!=data['purlins']['source_sha256']:
        raise ValueError('Changed purlin cache')
    return data


def service_post_reactions():
    from roof_frame_3d_house2 import House2Inputs,Layout,Settings,build_roof_model,solve_roof_model,support_rows
    from purlin_check import patterned_snow
    inputs=House2Inputs(ROOT/'house2.py');rows=[]
    for label,restraint in [('sliding',0.),('fixed',None)]:
        layout=Layout.from_house(ROOT/'house2.py',rafter_connectors=False)
        roof=build_roof_model(layout,Settings(roof_mass_outside_supports_factor=1.,
            rafter_connectors=False,gravity=9.81,horizontal_stiffness_kn_mm=restraint))
        patterned_snow(roof,inputs)
        for name in list(roof.model.load_combos):
            if not name.startswith('SLS'):del roof.model.load_combos[name]
        print('HEB: solving SLS post reactions, '+label,flush=True)
        residual=solve_roof_model(roof)
        if max(residual.values())>1e-5:raise ValueError('Roof equilibrium failed')
        for r in support_rows(roof):
            if r['kind']=='post_base' and r['member']=='POST1.1':
                rows.append(dict(variant=label,combination=r['combination'],F_kN=-r['Fz_kN']))
    return rows


def beam_effects(L,a,P,q,E=210e6,I=3831e-8,G=210e6/2.6,Av=20.24e-4):
    """kN,m; exact Euler beam + conservative additive Timoshenko shear bound."""
    import numpy as np
    b=L-a;RA=P*b/L+q*L/2;RB=P*a/L+q*L/2
    candidates=[0.,a,L]
    if q:
        for x in [RA/q,(RA-P)/q]:
            if 0<=x<=L:candidates.append(x)
    moment=lambda x:RA*x-q*x*x/2-P*max(0.,x-a)
    M=max(moment(x) for x in candidates)
    # Macaulay integration; downward-positive deflection, zero at supports.
    C=(RA*L**3/6-q*L**4/24-P*b**3/6)/L
    def bend(x):return (C*x-RA*x**3/6+q*x**4/24+P*max(0.,x-a)**3/6)/(E*I)
    def slope(x):return C-RA*x*x/2+q*x**3/6+P*max(0.,x-a)**2/2
    points=[0.,a,L]
    for lo,hi in [(0.,a),(a,L)]:
        # Cubic slope, independently solved on both sides of the point load.
        coeff=([q/6,-RA/2,0.,C] if lo==0 else
               [q/6,(-RA+P)/2,-P*a,C+P*a*a/2])
        for root in np.roots(np.trim_zeros(coeff,'f')):
            if abs(root.imag)<1e-8 and lo<=root.real<=hi:points.append(float(root.real))
    xmax=max(points,key=bend)
    # Sum separate maxima is an upper bound, since maxima need not coincide.
    ushear=P*a*b/(L*G*Av)+q*L*L/(8*G*Av)
    return dict(M_kNm=M,V_kN=max(abs(RA),abs(RB)),RA_kN=RA,RB_kN=RB,
        bending_deflection_mm=bend(xmax)*1000,shear_bound_mm=ushear*1000,
        deflection_mm=(bend(xmax)+ushear)*1000,deflection_x_m=xmax)


def patch_resistance(ss,end=False,*,nominal=180):
    """EN1993-1-5 §6: flat contact, no flange or infill strengthening credit."""
    from steel_profiles import heb_section
    section=heb_section(nominal)
    E=210000.;fy=235.
    tw,tf,bf=[v*1000 for v in (section.web,section.flange,section.width)]
    hw=(section.height-2*section.flange)*1000
    # kF=2 is below all three unstiffened-web loading cases. End contact
    # is also checked with ss=0 in the alternative interior yield mechanism.
    kF=2.;m1=bf/tw
    Fcr=.9*kF*E*tw**3/hw
    le=min(kF*E*tw**2/(2*fy*hw),ss)
    def effective(m2):
        return (min(2*tf*(1+math.sqrt(m1+m2)),
                    le+tf*math.sqrt(m1/2+(le/tf)**2+m2),le+tf*math.sqrt(m1+m2))
                if end else ss+2*tf*(1+math.sqrt(m1+m2)))
    ly=effective(0.);lam=math.sqrt(ly*tw*fy/Fcr)
    if lam>.5:
        ly=effective(.02*(hw/tf)**2);lam=math.sqrt(ly*tw*fy/Fcr)
    chi=min(1.,.5/lam)
    return dict(loaded_length_mm=ss,effective_length_mm=ly,
        kF=kF,Fcr_kN=Fcr/1000,slenderness=lam,chi=chi,FRd_kN=chi*ly*tw*fy/1000)


def calculate(roof,service,data):
    from steel_profiles import heb_section,HEB_DESIGN_PROPERTIES
    section=heb_section(data.get('PURLIN_SUPPORT_GIRDER_HEB'))
    props=HEB_DESIGN_PROPERTIES[section.nominal]
    bearing=data.get('PURLIN_SUPPORT_GIRDER_BEARING')
    left=data.get('BWT');right=data.get('THIRD_ROOM_WALL_X')-data.get('MID_WALL_THICKNESS')
    L=right-left+bearing;a=data.get('PURLIN_X_POSITIONS')[0]-(left-bearing/2)
    if not 0<a<L:raise ValueError('Post outside span')
    uls=max((row for case in roof['bearing_cases'].values() for row in case['rows']
             if row['kind']=='post' and row['member']=='POST1.1'),key=lambda r:r['F_vertical_kN'])
    sls=max(service,key=lambda r:r['F_kN'])
    # Full depth concrete is a conservative weight bound; no composite action.
    steel_area=props['A_cm2']*1e-4;infill_area=section.width*section.height-steel_area
    # Keep the 280mm floor strip used in the original HEB180 check: MIAKO
    # layouts remain in place when the flange becomes narrower.
    strip=.28
    floor_q=3.28+.015*18+.01*22+(data.get('CEMFLOW_AND_FINISH_THICKNESS')-.01)*22+.03*.6
    line=[('Ocel '+section.name,props['mass']*9.81/1000),('Betonová výplň mezi pásnicemi',infill_area*25),
          ('Strop a podlaha – pás 280 mm',strip*floor_q)]
    g=sum(q for _,q in line);q=strip*3.
    # Omitted tiny end overhang weights bounded by moving them onto the span.
    g*= (L+bearing)/L
    beam_props=dict(I=props['Iy_cm4']*1e-8,Av=props['Av_cm2']*1e-4)
    strength=beam_effects(L,a,uls['F_vertical_kN'],1.35*g+1.5*q,**beam_props)
    service_effect=beam_effects(L,a,sls['F_kN'],g+q,**beam_props)
    fy=235.;MRd=props['Wel_cm3']*1e-6*fy*1000;VRd=props['Av_cm2']*1e-4*fy*1000/math.sqrt(3)
    # Whole-span conservative LTB screen, fork ends and free warping.
    E=210e6;G=E/2.6;Iz=props['Iz_cm4']*1e-8;It=props['It_cm4']*1e-8
    Iw=props['Iw_1e9mm6']*1e-9;zg=section.height/2
    pref=math.pi**2*E*Iz/L**2
    # C1=1 omits beneficial moment gradient; C2=2 is an upper envelope
    # for the destabilising term for simple-span downward point/UDL loading.
    C2=2.
    Mcr=pref*(math.sqrt(Iw/Iz+L**2*G*It/(math.pi**2*E*Iz)+(C2*zg)**2)-C2*zg)
    # Use elastic resistance consistently; no plastic section reserve.
    lam=math.sqrt(MRd/Mcr);alpha=.34
    phi=.5*(1+alpha*(lam-.2)+lam*lam)
    chi=min(1.,1/(phi+math.sqrt(phi*phi-lam*lam)))
    internal=patch_resistance(data.get('PURLIN_SUPPORT_SIZE')[0]*1000,nominal=section.nominal)
    end=patch_resistance(bearing*1000,True,nominal=section.nominal)
    post_area=math.prod(data.get('PURLIN_SUPPORT_SIZE'))
    return dict(section=section.name,section_properties=props,steel='S235',clear_span_m=right-left,span_m=L,
        flange_width_mm=section.width*1000,
        total_length_m=L+bearing,bearing_m=bearing,left_face_x_m=left,right_face_x_m=right,
        post_x_m=data.get('PURLIN_X_POSITIONS')[0],post_a_m=a,post_b_m=L-a,
        P_ULS=uls,P_SLS=sls,service_rows=service,line_G_items_kN_m=line,
        floor_strip_m=strip,floor_G_kN_m2=floor_q,g_kN_m=g,q_kN_m=q,
        ULS=strength,SLS=service_effect,MRd_kNm=MRd,VRd_kN=VRd,
        bending_utilisation=strength['M_kNm']/MRd,shear_utilisation=strength['V_kN']/VRd,
        LTB=dict(C1=1.,C2=C2,zg_m=zg,Mcr_kNm=Mcr,lambda_LT=lam,chi_LT=chi,
                 MbRd_kNm=chi*MRd,utilisation=strength['M_kNm']/(chi*MRd)),
        internal_patch=internal,end_patch=end,
        internal_patch_utilisation=uls['F_vertical_kN']/internal['FRd_kN'],
        end_patch_utilisation=strength['V_kN']/end['FRd_kN'],
        patch_bending_interaction=max(uls['F_vertical_kN']/internal['FRd_kN'],
            strength['V_kN']/end['FRd_kN'])+.8*strength['M_kNm']/MRd,
        post_sigma_MPa=uls['F_vertical_kN']/post_area/1000,post_fc0d_MPa=.8*20/1.3,
        support_pressure_MPa=strength['V_kN']/(section.width*bearing)/1000,
        L300_mm=L*1000/300,L250_mm=L*1000/250,
        note='Noncomposite steel. Local infill weight + conservative full MIAKO strip. No MIAKO beam-end reactions: beams parallel to HEB. Masonry and fire checks separate.')


def main():
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--reuse-service',action='store_true');args=parser.parse_args()
    from roof_frame_3d_house2 import House2Inputs
    roof=checked_roof()
    sources={name:sha(ROOT/name) for name in ['house2.py','roof_heb_check.py','steel_profiles.py',
        'roof_frame_3d_house2.py','roof_frame_3d.py','purlin_check.py','materials.py']}
    if args.reuse_service:
        old=json.loads(OUT.read_text())
        for name in ['house2.py','roof_frame_3d_house2.py','roof_frame_3d.py','purlin_check.py','materials.py']:
            if old['source_hashes'][name]!=sources[name]:raise ValueError('Stale SLS reactions: '+name)
        service=old['heb']['service_rows']
    else:service=service_post_reactions()
    result=dict(source_hashes=sources,roof_cache_sha256=sha(OUT.parent/'results.json'),
        heb=calculate(roof,service,House2Inputs(ROOT/'house2.py')))
    OUT.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result['heb'].items() if k not in ['service_rows']},indent=2))


if __name__=='__main__':main()
