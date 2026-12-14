"""Calculation data for the short D.2.2-03 roof-member report.

Run with .venv-roof3d/bin/python. No house/IFC/drawing changes.
Rafter field: 135 kg/m² at 1 m. Purlin frame/bearing envelope: 150 kg/m².
"""
from __future__ import annotations

from pathlib import Path
import hashlib
import json
import math

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/roof_report'
SOURCES=['house2.py','roof_report_calculations.py','roof_frame_3d_house2.py',
         'roof_frame_3d.py','materials.py','purlin_check.py']


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rafter(data):
    b,h=data.get('RAFTER_SIZE');a=b*h;I=b*h**3/12;W=b*h**2/6
    c=1/math.sqrt(1+data.get('ROOF_REFERENCE_SLOPE')**2)
    L=(data.get('PURLIN_X_POSITIONS')[0]-data.get('BWT')/2)/c
    qGv=135*9.81/1000+450*a*9.81/1000;qSv=1.5*c
    qG,qS=qGv*c,qSv*c;qd=1.35*qG+1.5*qS
    u=lambda q:1000*(5*q*L**4/(384*1e7*I)+q*L**2/(8*(5/6)*630000*a))
    fm=.8*22000/1.3;fv=.8*3800/1.3
    return dict(width_m=b,height_m=h,span_m=L,spacing_m=1.,layers_kg_m2=135.,
        horizontal_span_m=L*c,angle_deg=math.degrees(math.acos(c)),
        qG_vertical_kN_m=qGv,qS_vertical_kN_m=qSv,
        qG_normal_kN_m=qG,qS_normal_kN_m=qS,
        MEd_kNm=qd*L**2/8,MRd_kNm=fm*W,
        sigma_bending_MPa=(qd*L**2/8)/W/1000,fmd_MPa=fm/1000,
        bending_utilisation=(qd*L**2/8)/(fm*W),
        VEd_kN=qd*L/2,tau_MPa=1.5*(qd*L/2)/(.67*a)/1000,
        fvd_MPa=fv/1000,shear_utilisation=1.5*(qd*L/2)/(.67*a)/fv,
        instantaneous_mm=u(qG+qS),final_mm=1.8*u(qG)+u(qS),
        deflection_G_mm=u(qG),deflection_S_mm=u(qS),
        L300_mm=L/300*1000,L250_mm=L/250*1000,
        isolated_support_vertical_kN=(1.35*qGv+1.5*qSv)*L/2)


def layer_audit(data):
    from roof_frame_3d_house2 import tributary_widths
    ys=data.get('RAFTER_Y_POSITIONS')
    widths=tributary_widths(ys,-data.get('ROOF_GABLE_OVERHANG'),
        data.get('HOUSE_DEPTH')+data.get('ROOF_GABLE_OVERHANG'))
    bat=data.get('TILE_BATTEN_SIZE');lining=data.get('ROOF_LINING_BATTEN_SIZE')
    counter=data.get('COUNTER_BATTEN_SIZE')
    rows=[('Krytina',60.),('Latě',bat[0]*bat[1]/data.get('TILE_BATTEN_SPACING')*450),
        ('Záklop',data.get('ROOF_BOARDING_THICKNESS')*450),
        ('Kamenná vata',(data.get('RAFTER_HEIGHT')+data.get('THERMAL_INSULATION_UNDER_RAFTERS'))*60),
        ('Fermacell',data.get('ROOF_FERMACELL_LAYER_COUNT')*data.get('ROOF_FERMACELL_LAYER_THICKNESS')*1200),
        ('Rošt',lining[0]*lining[1]/data.get('ROOF_LINING_BATTEN_SPACING')*450),
        ('Membrány',.15+.085),('Doplňky',3.)]
    per_m2=sum(v for _,v in rows)
    fixed_counter=counter[0]*counter[1]*450
    maximum=max(widths)*per_m2+fixed_counter
    if maximum>135.+1e-8:
        raise ValueError(f'Current upper local layer allowance {maximum:.3f} kg/m exceeds the 135 kg/m design strip')
    return dict(max_tributary_width_m=max(widths),rows_kg_m2=rows,
        counter_batten_kg_m=fixed_counter,local_layers_kg_m2_at_1m=per_m2+fixed_counter,
        upper_layer_line_mass_kg_m=maximum,design_line_mass_kg_m=135.,
        margin_kg_m=135-maximum,
        note='Full sloped lining and full 400mm wool at 60 kg/m³; no timber displacement deduction. Counter-batten counted once per rafter. No extra PV.')


def load_purlins():
    path=ROOT/'build/house2/purlin_check/results.json';r=json.loads(path.read_text())
    if r['source_sha256']!=sha(ROOT/'house2.py'):raise ValueError('Purlin geometry cache is stale')
    for file,h in r['calculation_sources'].items():
        if sha(ROOT/file)!=h:raise ValueError('Purlin calculation cache is stale: '+file)
    return dict(source_sha256=sha(path),cases=r['cases'])


def frame_bearings(label,restraint):
    from roof_frame_3d_house2 import (
        House2Inputs,Layout,Settings,build_roof_model,solve_roof_model,support_rows,
    )
    from purlin_check import patterned_snow
    inputs=House2Inputs(ROOT/'house2.py')
    settings=Settings(roof_mass_outside_supports_factor=1.,rafter_connectors=False,
        gravity=9.81,horizontal_stiffness_kn_mm=restraint)
    layout=Layout.from_house(ROOT/'house2.py',rafter_connectors=False)
    roof=build_roof_model(layout,settings)
    patterned_snow(roof,inputs)
    for key in list(roof.model.load_combos):
        if not key.startswith('ULS'):del roof.model.load_combos[key]
    # Identify the actual arm between each rafter axis and its purlin contact.
    arms={}
    for name,pin in ((p.name,p) for p in layout.pins if p.name.endswith('_purlin')):
        axis=pin.axes[0]
        arm=next(m for m in roof.model.members.values() if m.name.startswith('JOINT')
            and max(abs(a-b) for a,b in zip((m.i_node.X,m.i_node.Y,m.i_node.Z),axis))<1e-8
            and max(abs(a-b) for a,b in zip((m.j_node.X,m.j_node.Y,m.j_node.Z),pin.contact))<1e-8)
        arms[name.removesuffix('_purlin')]=arm.name
    if len(arms)!=2*len(layout.rafter_y):raise ValueError('Missing rafter bearing joints')
    print('Solving bearing envelope:',label,flush=True)
    equilibrium=solve_roof_model(roof)
    rows=[]
    for r in support_rows(roof):
        if r['kind']=='wall_plate_seat':kind='rafter_plate'
        elif r['kind']=='post_base':kind='post'
        elif r['kind']=='wall_bearing':kind='purlin_midwall'
        elif r['kind']=='gable_bearing':kind='purlin_gable'
        else:continue
        rows.append(dict(kind=kind,member=r['member'],combination=r['combination'],
            variant=label,F_vertical_kN=max(0.,-r['Fz_kN'])))
    for rafter_name,arm in arms.items():
        for combo in roof.model.load_combos:
            F=roof.model.members[arm].F(combo)
            rows.append(dict(kind='rafter_purlin',member=rafter_name,combination=combo,
                variant=label,F_vertical_kN=abs(float(F[2,0]))/1000))
    return dict(rows=rows,max_equilibrium_residual=max(equilibrium.values()))


def bearing_checks(data,cases):
    rows=[r for c in cases.values() for r in c['rows']]
    def worst(kind):return max((r for r in rows if r['kind']==kind),key=lambda r:r['F_vertical_kN'])
    fc0=.8*20/1.3;fc90=.8*2.4/1.3
    alpha=math.pi/2-math.atan(data.get('ROOF_REFERENCE_SLOPE'))
    # EC5 6.1.5 discrete rafter supports; current spans/overhangs exceed 2h.
    # Use actual contact area for the inclined rafter, no Aef extension.
    fca=fc0/(fc0/(1.5*fc90)*math.sin(alpha)**2+math.cos(alpha)**2)
    b,h=data.get('RAFTER_SIZE');pb,ph=data.get('PURLIN_SIZE')
    postb,posth=data.get('PURLIN_SUPPORT_SIZE')
    definitions=[
        ('rafter_plate_rafter','Krokev na pozednici – dřevo krokve','rafter_plate',b,.100,fca,'Plné vodorovné osazení min. 100 mm; tlak pod úhlem k vláknům, kc,90=1,5 pro diskrétní podporu.'),
        ('rafter_plate_plate','Krokev na pozednici – dřevo pozednice','rafter_plate',.100,b+.060,1.25*fc90,'Účinná délka podél vláken 80+30+30 mm. kc,90=1,25 pro pozednici na souvislé podpoře; na přesazích kc,90=1.'),
        ('rafter_purlin_rafter','Krokev na vaznici – dřevo krokve','rafter_purlin',b,.100,fca,'Plné vodorovné osazení min. 100 mm; tlak pod úhlem k vláknům, kc,90=1,5 pro diskrétní podporu.'),
        ('rafter_purlin_purlin','Krokev na vaznici – dřevo vaznice','rafter_purlin',.100,b+.060,fc90,'Účinná délka podél vláken 80+30+30 mm, kc,90=1.'),
        ('purlin_gable','Vaznice na štítu – dřevo vaznice','purlin_gable',pb,data.get('BWT'),fc90,'Skutečná úložná plocha, bez zvětšení Aef; posouzení dřeva, nikoli zdiva.'),
        ('purlin_midwall','Vaznice na prostřední stěně – dřevo vaznice','purlin_midwall',pb,data.get('UPPER_BEARING_WALL_THICKNESS'),fc90,'Skutečná úložná plocha, bez zvětšení Aef; posouzení dřeva, nikoli zdiva.'),
        ('purlin_saddle','Vaznice na sedle – dřevo vaznice a sedla','post',pb,.300,fc90,'Požadovaný souvislý kontakt min. 300 mm uvnitř sedla délky 1500 mm; konzervativně celá reakce sloupku včetně vlastní tíhy sedla.'),
        ('saddle_post','Sedlo na sloupku – dřevo sedla','post',postb,posth+.060,fc90,'Skutečný kontakt 160×160 mm, Aef=160×(160+30+30) mm; kc,90=1.'),
    ]
    checks=[]
    for key,label,kind,width,length,strength,note in definitions:
        area=width*length
        candidates=[]
        for row in (r for r in rows if r['kind']==kind):
            local_strength=strength
            if key=='rafter_plate_plate':
                index=int(row['member'][1:3])-1
                y=data.get('RAFTER_Y_POSITIONS')[index]
                local_strength=1.25*fc90 if 0<=y<=data.get('HOUSE_DEPTH') else fc90
            if row['combination']=='ULS_000000':local_strength*=.6/.8
            candidates.append((row['F_vertical_kN']/1000/area/local_strength,row,local_strength))
        _,demand,strength=max(candidates,key=lambda item:item[0])
        stress=demand['F_vertical_kN']/1000/area
        checks.append(dict(key=key,label=label,demand=demand,area_m2=area,
            width_mm=width*1000,effective_length_mm=length*1000,
            stress_MPa=stress,strength_MPa=strength,utilisation=stress/strength,note=note))
    return checks


def main():
    from roof_frame_3d_house2 import House2Inputs
    inputs=House2Inputs(ROOT/'house2.py');OUT.mkdir(parents=True,exist_ok=True)
    result=dict(date='14. 12. 2026',source_hashes={p:sha(ROOT/p) for p in SOURCES},
        rafter=rafter(inputs),layer_audit=layer_audit(inputs),purlins=load_purlins(),
        bearing_cases={})
    print('Rafter:',result['rafter']['final_mm'],'mm final;',
        'local layer upper estimate:',result['layer_audit']['upper_layer_line_mass_kg_m'],'kg/m',flush=True)
    for label,restraint in [('sliding',0.),('fixed',None)]:
        result['bearing_cases'][label]=frame_bearings(label,restraint)
        (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    result['bearing_checks']=bearing_checks(inputs,result['bearing_cases'])
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    for row in result['bearing_checks']:
        print(row['label'],row['demand']['F_vertical_kN'],'kN;',row['utilisation'],flush=True)


if __name__=='__main__':main()
