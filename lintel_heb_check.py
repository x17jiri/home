"""Internal comparison: upper living-room lintel, 100 kN design point load.

No house or official document changes. Run with .venv-roof3d/bin/python.
"""
from pathlib import Path
import hashlib,json,math
from roof_frame_3d_house2 import House2Inputs
from roof_heb_check import beam_effects,patch_resistance
from steel_profiles import HEB_DESIGN_PROPERTIES,heb_section

ROOT=Path(__file__).resolve().parent
# SWT HE details p.2: HE 200 B; retain locally to avoid changing unrelated caches.
PROPERTIES={**HEB_DESIGN_PROPERTIES,200:dict(mass=61.3,A_cm2=78.1,Iy_cm4=5696.,Wel_cm3=569.6,
              Av_cm2=24.83,Iz_cm4=2003.,It_cm4=59.28,Iw_1e9mm6=171.1)}


def calculate(size):
    data=House2Inputs(ROOT/'house2.py');p=PROPERTIES[size];s=heb_section(size)
    clear=data.get('LIVING_ROOM_OPENING_WIDTH');bearing=.25;L=clear+bearing
    left=data.get('BWT')+data.get('LIVING_ROOM_OPENING_EAST_CLEARANCE')
    a=data.get('PURLIN_X_POSITIONS')[0]-(left-bearing/2)
    # Full bounding rectangle of masonry above opening, without subtracting
    # the beam or the roof slope. Intentionally conservative, no arching credit.
    height=data.get('PURLIN_Z')-data.get('PURLIN_SIZE')[1]/2-(data.get('UPPER_FLOOR_START')+data.get('UPPER_DOOR_TOP_HEIGHT'))
    wall=.3*height*6+2*.01*height*18
    steel=p['mass']*9.81/1000;infill=(s.width*s.height-p['A_cm2']*1e-4)*25
    g=(wall+steel+infill)*(clear+2*bearing)/L
    effects=beam_effects(L,a,100.,1.35*g,I=p['Iy_cm4']*1e-8,Av=p['Av_cm2']*1e-4)
    service_bound=beam_effects(L,a,100.,g,I=p['Iy_cm4']*1e-8,Av=p['Av_cm2']*1e-4)
    MR=p['Wel_cm3']*235/1000;VR=p['Av_cm2']*1e-4*235000/math.sqrt(3)
    E=210e6;G=E/2.6;Iz=p['Iz_cm4']*1e-8;It=p['It_cm4']*1e-8;Iw=p['Iw_1e9mm6']*1e-9
    # Same deliberately conservative LTB screen as the existing roof HEB
    # comparison: full free span, fork ends, elastic section, C1=1, C2=2.
    zg=s.height/2;C2=2.
    pref=math.pi**2*E*Iz/L**2
    Mcr=pref*(math.sqrt(Iw/Iz+L**2*G*It/(math.pi**2*E*Iz)+(C2*zg)**2)-C2*zg)
    lam=math.sqrt(MR/Mcr);phi=.5*(1+.34*(lam-.2)+lam*lam)
    chi=min(1.,1/(phi+math.sqrt(phi*phi-lam*lam)))
    patch=patch_resistance(180.,nominal=size);end=patch_resistance(bearing*1000,True,nominal=size)
    return dict(size=size,steel='S235',properties=p,clear_span_m=clear,bearing_m=bearing,
        span_m=L,total_length_m=clear+2*bearing,a_m=a,b_m=L-a,wall_height_bound_m=height,
        load_point_design_kN=100.,point_load_refactored=False,g_wall_kN_m=wall,g_steel_kN_m=steel,
        g_infill_kN_m=infill,g_total_kN_m=g,ULS=effects,MRd_kNm=MR,VRd_kN=VR,
        bending_utilisation=effects['M_kNm']/MR,shear_utilisation=effects['V_kN']/VR,
        LTB=dict(C1=1.,C2=2.,Mcr_kNm=Mcr,MbRd_kNm=chi*MR,chi=chi,
                 utilisation=effects['M_kNm']/(chi*MR)),
        patch=patch,end_patch=end,patch_bending_interaction=max(100/patch['FRd_kN'],effects['V_kN']/end['FRd_kN'])+.8*effects['M_kNm']/MR,
        unreduced_100kN_deflection_bound_mm=service_bound['deflection_mm'],L300_mm=L/300*1000,
        support_pressure_MPa=effects['V_kN']/(s.width*bearing)/1000,
        scope='Ambient member screen only. Fire protection, masonry/pads and restraint connections not verified.')


def independent_check(row):
    from Pynite import FEModel3D
    p=row['properties'];L,a=row['span_m'],row['a_m'];q=1.35*row['g_total_kN_m']
    model=FEModel3D();E=210e6
    model.add_material('S',E,E/2.6,.3,0.)
    model.add_section('HEB',p['A_cm2']*1e-4,p['Iz_cm4']*1e-8,p['Iy_cm4']*1e-8,p['It_cm4']*1e-8)
    for name,x in [('A',0.),('P',a),('B',L)]:
        model.add_node(name,x,0.,0.)
        model.def_support(name,name=='A',name in ('A','B'),True,True,True,False)
    model.add_member('beam','A','B','S','HEB')
    model.add_member_pt_load('beam','FY',-100.,a,case='Q')
    model.add_member_dist_load('beam','FY',-q,-q,0.,L,case='Q')
    model.add_load_combo('U',{'Q':1.});model.analyze_linear(check_stability=True)
    for name,key in [('A','RA_kN'),('B','RB_kN')]:
        assert math.isclose(model.nodes[name].RxnFY['U'],row['ULS'][key],rel_tol=1e-8)
    m=model.members['beam'];M=max(abs(m.max_moment('Mz','U')),abs(m.min_moment('Mz','U')))
    assert math.isclose(M,row['ULS']['M_kNm'],rel_tol=1e-8)


if __name__=='__main__':
    rows=[calculate(size) for size in (140,160,180,200)]
    for row in rows:independent_check(row)
    result=dict(source_sha256=hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest(),
                point_load_assumption='100 kN already a design load; only additional permanent loads receive 1.35',
                independent_reactions_and_moments_verified=True,rows=rows)
    out=ROOT/'build/house2/lintel_heb_check';out.mkdir(parents=True,exist_ok=True)
    (out/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    table='\n'.join(f'| HEB{r["size"]} | {r["ULS"]["M_kNm"]:.2f} | {r["MRd_kNm"]:.2f} | {r["LTB"]["MbRd_kNm"]:.2f} | {r["LTB"]["utilisation"]*100:.1f} % | {r["unreduced_100kN_deflection_bound_mm"]:.2f} |' for r in rows)
    (ROOT/'lintel_heb_check.md').write_text(f'''# Překlad pod vaznicí – porovnání HEB při 100 kN

Interní podklad, 14. 12. 2026. Žádná změna modelu ani vydané dokumentace.

Otvor 2625 mm, předběžně uložení 250 mm na obou koncích, výpočtové rozpětí
2875 mm, celková délka 3125 mm. Síla vaznice 1230 mm od středu východního
uložení. Ocel S235. **100 kN je již návrhová síla**; znovu se nenásobí.

Navíc celý obdélník zdiva tl.300 mm, výšky 1,210 m nad otvorem při 6 kN/m³,
bez příznivého klenbového přenosu a bez odečtu otvorů nebo objemu překladu;
omítka 10 mm z obou stran při 18 kN/m³. Vlastní tíha HEB a beton mezi pásnicemi
při 25 kN/m³ bez spolupůsobení. Dodatečné stálé zatížení násobeno 1,35.
Tíha koncových přesahů je konzervativně přesunuta do rozpětí.

| Profil | MEd [kNm] | MRd,el [kNm] | Mb,Rd, konzervativní klopení [kNm] | Klopení | Průhyb při plných 100 kN [mm] |
|---|---:|---:|---:|---:|---:|
{table}

Pro průhyb se úmyslně ponechává celých 100 kN, přestože jde o návrhovou
sílu; jde o horní kontrolní mez, nikoli odvozenou MSP kombinaci. Mez L/300
je 9,58 mm. Přičtena horní mez smykového průhybu. Okamžitý a konečný
pružný průhyb samotné oceli jsou při běžné teplotě shodné.

Klopení: plná nezajištěná délka mezi středy podpor, vidlicové zajištění na obou
koncích, volná deplanace, zatížení na horní pásnici, C1=1, konzervativní C2=2,
křivka b, γM0=γM1=1. Nejde o přesné hledání nejmenšího použitelného profilu:
HEB180 může vyhovět při konkrétním bočním zajištění nebo přesnějším výpočtu
kritického momentu pro skutečný průběh momentu. HEB160 v této elastické
kontrole nevyhoví už samotnému ohybu; plastická rezerva se neuplatňuje.

HEB200 má únosnost ocelového průřezu a rezervu i v uvedené konzervativní
kontrole klopení. Platí uvedené koncové zajištění a centrické zavedení síly.
Místní tlak do stojiny se kontroluje pro délku přenosu síly 180 mm nahoře,
uložení 250 mm na koncích; interakce s ohybem je uchována v JSON.
**Není doložena únosnost Porfixu, roznášecích podkladů ani požární odolnost.**
Předběžný tlak pod samotnou pásnicí HEB200 dosahuje přibližně
{rows[-1]['support_pressure_MPa']:.2f} MPa; podklad nelze považovat za ověřený
jen proto, že vyhověl ocelový nosník. R30 je nutné řešit jako samostatnou
chráněnou sestavu s potřebným kotvením ochrany.

Reakce a ohyb všech čtyř variant ověřeny nezávislým modelem PyNite.

Zdroje:
- [SWT – HE B rozměry a statické vlastnosti, str.1–2](https://www.stahlwerk-thueringen.de/wp-content/uploads/2025/06/SWT-HE-Details.pdf).
- [JRC – Commentary EN1993-1-5, místní tlak do stojiny](https://eurocodes.jrc.ec.europa.eu/sites/default/files/2021-12/EUR22898EN.pdf).
- Výpočtové vztahy a stejný konzervativní model klopení jako `roof_heb_check.py`.
''')
    for r in rows:
        print(r['size'],{k:r[k] for k in ['bending_utilisation','shear_utilisation','patch_bending_interaction','support_pressure_MPa']},r['LTB'],r['unreduced_100kN_deflection_bound_mm'])
