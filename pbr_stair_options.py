"""Compare preliminary stair members and flight masses; no geometry changes.

Run after pbr_stair_flights.py. Landings, railings, support girders, joints,
normal-temperature checks and axial/stability interactions are not certified
by this comparison. 'Pass' fields concern individual screening calculations.
"""
from dataclasses import asdict
import hashlib
import json
from math import atan,cos
from pathlib import Path
from pbr_stair_flights import Timber,tread_check,stringer_check

ROOT=Path(__file__).resolve().parent


def calculate():
    base=json.loads((ROOT/'build/house2/pbr_stair_flights.json').read_text())
    digest=hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest()
    if digest!=base['source_sha256']:raise ValueError('Run pbr_stair_flights.py for current geometry')
    # Deliberately conservative D30-level strength/stiffness values, not an
    # automatic material assignment for any board sold as oak. The density
    # prerequisite for beta_n .55 must be specified. Not applicable to beech.
    oak=Timber(grade='Trial: structurally graded oak, at least D30; density >=450 kg/m3',
        fm_mpa=30,fv_mpa=3,e005_mpa=8000,unit_weight_kn_m3=7.,beta_mm_min=.55)
    options={}
    for label,timber,thickness,swidth in (
        ('softwood_treads60_stringers50',Timber(),.06,.05),
        ('softwood_treads60_stringers80',Timber(),.06,.08),
        ('oak_treads40_stringers50',oak,.04,.05),
        ('oak_treads50_stringers50',oak,.05,.05),
    ):
        rows=[]
        for row in base['flights'].values():
            g=row['geometry'];b0=g['stringer_thickness'];nt=g['treads'];going=g['tread_length'];w=g['width']
            original_tread_volume=nt*going*(w-2*b0)*g['tread_thickness']
            newv=(row['timber_volume_m3']-original_tread_volume)*(swidth/b0)+nt*going*(w-2*swidth)*thickness
            tr=tread_check(w,going,thickness,swidth,timber=timber)
            sr=stringer_check({**g,'stringer_thickness':swidth},newv,timber=timber)
            angle=atan(g['riser_height']/going)
            # Conventional sloped solid RC alternative, 150mm normal waist
            # plus triangular solid steps, no finishes or landing.
            concrete_v=w*g['length']*(.15/cos(angle)+g['riser_height']/2)
            rows.append(dict(name=row['name'],volume_m3=newv,
                flight_mass_kg=newv*timber.unit_weight_kn_m3*1000/9.81,
                concrete_150mm_waist_mass_kg=concrete_v*2500,
                nominal_clear_between_stringers_mm=(w-2*swidth)*1000,
                tread_worst_bending_utilisation=max(p['bending_utilisation'] for p in tr['spans']),
                tread_section_check_pass=tr['member_section_pass'],
                stringer_section_check_pass=sr['member_section_pass'],
                stringer_unbraced_ltb_utilisation=sr['lateral_stability']['no_intermediate_bracing']['max_bending_utilisation'],
                stringer_braced_ltb_utilisation=sr['lateral_stability']['bracing_at_every_tread']['max_bending_utilisation']))
        pairs={}
        for floor,basement in [('basement',True),('ground',False)]:
            selected=[x for x in rows if x['name'].startswith('Basement')==basement]
            pairs[floor]=dict(flight_mass_kg=sum(x['flight_mass_kg'] for x in selected),
                concrete_flight_mass_kg=sum(x['concrete_150mm_waist_mass_kg'] for x in selected))
        options[label]=dict(timber=asdict(timber),tread_thickness_mm=thickness*1000,
            stringer_section_mm=[swidth*1000,300],pairs=pairs,flights=rows,
            complete_stair_R15_verified=False)
    return dict(method='Comparative member screens; no geometry change or completed fire classification',
        source_sha256=digest,mass_scope='Two flights per storey, excluding landings, railings, girders and finishes',
        concrete_density_kg_m3=2500,options=options)


if __name__=='__main__':
    result=calculate()
    target=ROOT/'build/house2/stair_material_options.json'
    target.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    for name,r in result['options'].items():
        print(name, 'flight pairs kg:',[round(v['flight_mass_kg']) for v in r['pairs'].values()],
              'worst tread:',round(max(x['tread_worst_bending_utilisation'] for x in r['flights']),2),
              'unbraced stringer:',round(max(x['stringer_unbraced_ltb_utilisation'] for x in r['flights']),2))
    print(target)
