"""Feasibility only: transverse bending of the upper wall-plate ring beam.

Does not alter geometry, reinforcement or any official document.
Assumes 5m between effective lateral supports; their existence is not proved.
"""
from pathlib import Path
import hashlib,json,math
from roof_frame_3d_house2 import House2Inputs,Layout,tributary_widths
from dataclasses import asdict

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/ring_beam_horizontal_screen'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=ROOT/'build/house2/purlin_lateral_check/results.json';r=json.loads(p.read_text())
    proof=json.loads((ROOT/'build/house2/roof_report/heb160_roof_cache_reuse_proof.json').read_text())
    assert r['source_sha256']==proof['old_house_sha256']
    assert sha(ROOT/'house2.py')==proof['new_house_sha256']
    for name,digest in r['calculation_sources'].items():assert sha(ROOT/name)==digest,name
    old=json.loads((ROOT/'build/house2/roof_report/layout_before_heb160.json').read_text())
    new=json.loads(json.dumps(asdict(Layout.from_house(ROOT/'house2.py',rafter_connectors=False)),default=str))
    old.pop('source');new.pop('source');assert old==new
    data=House2Inputs(ROOT/'house2.py')
    b=data.get('UPPER_RING_BEAM_HEIGHT')*1000 # width of compression face for lateral bending
    h=data.get('BWT')*1000                  # bending depth in X (wall thickness)
    cover,phi=45.,16.;d=h-cover-phi/2
    As=2*math.pi*phi**2/4
    fck=25.;alpha_cc=.85;fcd=alpha_cc*fck/1.5;fyd=500/1.15
    x=As*fyd/(.8*b*fcd);z=d-.4*x;MRd=As*fyd*z/1e6
    L=5.;q=2000*9.81/1000;qd=1.5*q
    widths=tributary_widths(data.get('RAFTER_Y_POSITIONS'),-data.get('ROOF_GABLE_OVERHANG'),
                           data.get('HOUSE_DEPTH')+data.get('ROOF_GABLE_OVERHANG'))
    rows=[t.copy() for t in r['cases']['fixed_rigid_walls']['supports'] if t['kind']=='wall_plate_seat'
          and t['combination'].startswith(('ULS_','SLS_'))]
    for t in rows:
        idx=int(t['member'][1:3])-1;t['tributary_width_m']=widths[idx]
        t['equivalent_local_line_kN_m']=abs(t['Fx_kN'])/widths[idx]
    all_load=[t for t in rows if t['combination']=='SLS_all' and t['member'].endswith('PLATE_E')]
    stats={}
    for limit in ['SLS','ULS']:
        subset=[t for t in rows if t['combination'].startswith(limit+'_')]
        peak=max(subset,key=lambda t:abs(t['Fx_kN']))
        sumH=max(abs(sum(t['Fx_kN'] for t in subset if t['combination']==c and t['member'].endswith(side)))
                 for c in set(t['combination'] for t in subset) for side in ['PLATE_E','PLATE_W'])
        stats[limit]=dict(peak_rafter=peak,max_total_one_wall_kN=sumH,
            average_over_8_99m_kN_m=sumH/data.get('HOUSE_DEPTH'))
    result=dict(source_sha256=sha(ROOT/'house2.py'),frame_reaction_cache_sha256=sha(p),
        reuse_proof=proof,assumptions=dict(span_m=L,lateral_restraints='Two assumed simple lateral supports; no continuity or masonry/diaphragm credit',
        section_width_mm=b,bending_depth_mm=h,cover_to_main_bar_mm=cover,
        tension_bars='2 x 16mm; opposite-face bars ignored',concrete='Assumed C25/30',steel='Assumed B500',
        alpha_cc=alpha_cc,load_factor_for_screen=1.5),
        As_mm2=As,d_mm=d,x_mm=x,z_mm=z,MRd_kNm=MRd,
        q_service_kN_m=q,M_service_kNm=q*L**2/8,qd_kN_m=qd,MEd_kNm=qd*L**2/8,
        VEd_kN=qd*L/2,utilisation=qd*L**2/8/MRd,
        SLS_cracking_moment_kNm=(.3*fck**(2/3))*b*h*h/6/1e6,
        model_forces=stats,wall_plate_reactions=rows)
    OUT.mkdir(parents=True,exist_ok=True);(OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    s=stats['SLS'];u=stats['ULS'];pk=s['peak_rafter']
    text=f'''# Věnec pod pozednicí – předběžná kontrola vodorovného ohybu

Interní podklad, 14. 12. 2026; bez zásahu do modelu nebo vydané dokumentace.

Posuzuje se hypotetický věnec mezi dvěma skutečně účinnými bočními podporami
ve vzdálenosti 5 m. V existenci takových podpor ani jejich únosnosti není
zahrnut žádný důkaz. Nejde o celkové posouzení věnce, ztužení nebo kotvení.

Model: průřez 240 mm napříč stěnou × 330 mm na výšku, čtyři rohové Ø16.
Při vodorovném ohybu je ohybová výška pouze 240 mm. V kontrolním řezu se
uplatňují dva tažené pruty Ø16, As={As:.1f} mm², d={d:.1f} mm.
Pracovní materiály C25/30 a B500, γc=1,5, γs=1,15, αcc=0,85; nejde o již
předepsanou a doloženou betonovou specifikaci domu. Protější výztuž se
konzervativně nezapočítává. Modelové pruty a krytí jsou schematické;
třmínky, kotevní délky, trhliny a dlouhodobý průhyb se zde nenavrhují.

- Vodorovné zatížení 2000 kgf/m = {q:.2f} kN/m, celkem {q*L:.1f} kN.
- Prostý nosník: M při nezvětšeném zatížení {q*L**2/8:.2f} kNm.
- Při součiniteli 1,50: MEd={qd*L**2/8:.2f} kNm, VEd={qd*L/2:.2f} kN.
- Dva Ø16 a obdélníkový tlakový blok: x={x:.1f} mm, z={z:.1f} mm,
  MRd≈{MRd:.2f} kNm. Tento jednoduchý návrh **nevyhoví** zadanému zatížení.
  Již nezvětšený moment převyšuje tento odhad únosnosti přibližně dvojnásobně.
- Závěr není tvrzení, že vhodně navržený železobetonový rám nelze zhotovit;
  jde o nevhodnost nahrazení skutečných sil plošným předpokladem 2 t/m
  bez návrhu odpovídajícího výztužného a ztužujícího systému.

## Dostupné síly z dosavadního modelu krovu

Aktuální geometrie krovu je totožná s uloženou citlivostní analýzou, což je
ověřeno úplným porovnáním prvků, kontaktů a podpor; výpočetní zdroje mají
shodné kontrolní součty. Použita varianta příčně pevného osedlání krokví,
plné stálé vrstvy 150 kg/m², skutečné čtyři spojovací trámy a tlaková sedla.
Zatěžovací případy: tíha, plný sníh, jen východní nebo jen západní sníh;
nejde o úplnou 64vzorovou obálku ani o zatížení větrem. V reakci je zachován
skutečný směr: východní pozednice tlačí ven do −X, západní do +X.

- Největší síla od jedné krokve: MSP {abs(pk['Fx_kN']):.2f} kN;
  MSÚ {abs(u['peak_rafter']['Fx_kN']):.2f} kN.
- Místní ekvivalent na šířku {pk['tributary_width_m']:.3f} m:
  MSP {pk['equivalent_local_line_kN_m']:.2f} kN/m
  (≈{pk['equivalent_local_line_kN_m']/9.81*1000:.0f} kgf/m);
  nejde o konstantní zatížení po celé délce.
- Na celou jednu pozednici: MSP {s['max_total_one_wall_kN']:.2f} kN,
  MSÚ {u['max_total_one_wall_kN']:.2f} kN.
- Průměr po délce domu 8,99 m: MSP {s['average_over_8_99m_kN_m']:.2f} kN/m
  (≈{s['average_over_8_99m_kN_m']/9.81*1000:.0f} kgf/m),
  MSÚ {u['average_over_8_99m_kN_m']:.2f} kN/m.

Skutečné síly nejsou rovnoměrné: pro návrh věnce je třeba zachovat jejich
polohy a určit skutečné boční podpory, jejich tuhost a kotvení. Průměr sám
není návrhovou obálkou. Změkčení podpory by přerozdělilo reakce v krovu;
nelze bez návrhu styku a ostatních podpor přejít na nulový vodorovný tlak.

## Zdroje

- [EC2 – betonové vlastnosti](https://cdn.eurocodeapplied.com/design/en1992/concrete-design-properties).
- [The Concrete Centre – deflection, cracking and creep](https://www.concretecentre.com/Codes/Design-Codes/Eurocode-2/Deflection.aspx).
- Geometrie a schematická výztuž: `house2.py`, `ifc_utils.py`, `house2.ifc`.
- Uložené rámové síly: `build/house2/purlin_lateral_check/results.json`.
'''
    (ROOT/'ring_beam_horizontal_screen.md').write_text(text)
    print(json.dumps({k:v for k,v in result.items() if k not in ['wall_plate_reactions','model_forces','reuse_proof']},indent=2))
    print('SLS mean / peak local kN/m:',s['average_over_8_99m_kN_m'],pk['equivalent_local_line_kN_m'])


if __name__=='__main__':main()
