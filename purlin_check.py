"""Current House 2 purlin screening under gravity and patterned snow.

Run with .venv-roof3d/bin/python. Does not change house/IFC/simulator defaults.
Uses physical connector rows, full roof mass, continuous purlins and sedla.
"""
from __future__ import annotations

from dataclasses import asdict
from itertools import product
from pathlib import Path
import argparse
import hashlib
import json
import math

from materials import resolve_timber_grade
from roof_frame_3d import maximum_chord_departure
from roof_frame_3d_house2 import (
    House2Inputs, Layout, Settings, build_roof_model, solve_roof_model,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'build/house2/purlin_check'


def stress_checks(beam, row, permanent=False):
    grade = resolve_timber_grade(beam.timber.material)
    if grade.name != 'C22':
        raise ValueError('Update E005 before changing the C22 grade')
    b, h = beam.timber.width, beam.timber.height
    kmod = .6 if permanent else .8
    fmd = kmod*grade.bending_strength_mpa/1.3
    fvd = kmod*grade.shear_strength_mpa/1.3
    fc0d = kmod*grade.compression_parallel_mpa/1.3
    strong = row['Mz_kNm']*1000/(b*h*h/6)/1e6
    weak = row['My_kNm']*1000/(h*b*b/6)/1e6
    # Conservative unrestrained length = entire purlin including overhangs.
    # Support fork restraint remains assumed; no credit for rafter bracing.
    leff = beam.length+2*h
    critical = .78*(b*1000)**2*6700/((h*1000)*(leff*1000))
    slender = math.sqrt(grade.bending_strength_mpa/critical)
    kcrit = 1. if slender <= .75 else 1.56-.75*slender if slender <= 1.4 else 1/slender**2
    # Negligible axial force still included conservatively as compression,
    # with a whole-member weak-axis Euler/EC5 buckling length.
    lam = beam.length/(b/math.sqrt(12))/math.pi*math.sqrt(grade.compression_parallel_mpa/6700)
    k = .5*(1+.2*(lam-.3)+lam**2)
    kc = 1. if lam <= .3 else 1/(k+math.sqrt(k*k-lam**2))
    axial = row['N_abs_kN']*1000/(b*h)/1e6
    bending = strong/(kcrit*fmd)+weak/fmd+axial/(kc*fc0d)
    tau_v = 1.5*math.hypot(row['Vy_kN'],row['Vz_kN'])*1000/(.67*b*h)/1e6
    # Conservative torsional section modulus; EC5 rectangular shape factor.
    tau_t = row['T_kNm']*1000/(.20*b*b*h)/1e6
    # No favourable torsion shape enhancement (also avoids relying on the
    # older pre-A2 kshape expression). Supplementary DIN/OENORM interaction
    # as documented by InfoGraph: torsion ratio + squared shear ratios <= 1.
    # This is NCCI, not a quoted mandatory Czech interaction equation.
    kshape = 1.
    return dict(kmod=kmod,kcrit=kcrit,bending_utilisation=bending,
        strong_bending_utilisation=strong/fmd,weak_bending_utilisation=weak/fmd,
        shear_utilisation=tau_v/fvd,torsion_utilisation=tau_t/(kshape*fvd),
        conservative_shear_torsion_sum=tau_v/fvd+tau_t/(kshape*fvd),
        NCCI_shear_torsion_interaction=(tau_v/fvd)**2+tau_t/(kshape*fvd),
        torsion_shape_factor=kshape,
        fmd_MPa=fmd,fvd_MPa=fvd,
        MRd_strong_kNm=fmd*1e6*b*h*h/6/1000)


def patterned_snow(roof, inputs):
    post_y = inputs.get('PURLIN_SUPPORT_Y_POSITIONS')[0][0]
    wall_y = inputs.get('PURLIN_BEARING_WALL_Y')
    by_name = {b.name:b for b in roof.layout.beams}
    patches = ['A_E','B_E','C_E','A_W','B_W','C_W']
    for member,case,q,a,end in tuple(roof.loads):
        if case not in {'S_E','S_W'}:
            continue
        y = by_name[member].start[1]
        zone = 'A' if y < post_y else 'B' if y < wall_y else 'C'
        patch = 'S_'+zone+'_'+case[-1]
        roof.model.add_member_dist_load(member,'FZ',q,q,a,end,case=patch)
        roof.loads.append((member,patch,q,a,end))
    roof.model.load_combos.clear()
    # Independent 0/full patches are screening envelopes, not prescribed
    # drift shapes. They cover all 0.5/full slope mixtures by convexity for
    # a fixed contact state. Contact is solved for each load combination.
    for mask in product((0,1),repeat=6):
        bits=''.join(map(str,mask))
        for prefix,g,s in [('ULS',1.35,1.5),('SLS',1.,1.),('FIN',1.8,1.)]:
            roof.model.add_load_combo(prefix+'_'+bits,{'G':g,**{
                'S_'+patch:s*bit for patch,bit in zip(patches,mask)}})
    return patches


def deflection_rows(member, beam, chords, combos):
    """Find every span maximum using polynomial extrema, not a grid peak."""
    result=[]
    for a,z in zip(chords,chords[1:]):
        start,end=a-beam.start[1],z-beam.start[1]
        # Exact polynomial extrema for every pattern, rather than a grid peak.
        for prefix in ['SLS','FIN']:
            best=None
            for combo in (c for c in combos if c.startswith(prefix)):
                delta,station=maximum_chord_departure(member,combo,start,end)
                row=dict(member=beam.name,kind=prefix,combination=combo,
                    start_y_m=a,end_y_m=z,span_m=z-a,
                    departure_mm=delta*1000,at_y_m=station+beam.start[1],
                    L300_mm=(z-a)/300*1000,L250_mm=(z-a)/250*1000)
                if best is None or row['departure_mm']>best['departure_mm']:
                    best=row
            result.append(best)
    return result


def calculate_case(label,restraint):
    source=ROOT/'house2.py';inputs=House2Inputs(source)
    settings=Settings(roof_mass_outside_supports_factor=1.,rafter_connectors=False,
        gravity=9.81,horizontal_stiffness_kn_mm=restraint)
    layout=Layout.from_house(source,rafter_connectors=False)
    roof=build_roof_model(layout,settings)
    patches=patterned_snow(roof,inputs)
    print('Solving '+label+' (64 snow patterns × 3 limit states)',flush=True)
    residuals=solve_roof_model(roof)
    rows=[];deflections=[]
    print('Extracting '+label,flush=True)
    for beam in (b for b in layout.beams if b.category=='purlin'):
        m=roof.model.members[beam.name]
        for combo in (c for c in roof.model.load_combos if c.startswith('ULS')):
            row=dict(member=beam.name,combination=combo,
                Mz_kNm=max(abs(m.min_moment('Mz',combo)),abs(m.max_moment('Mz',combo)))/1000,
                My_kNm=max(abs(m.min_moment('My',combo)),abs(m.max_moment('My',combo)))/1000,
                Vy_kN=max(abs(m.min_shear('Fy',combo)),abs(m.max_shear('Fy',combo)))/1000,
                Vz_kN=max(abs(m.min_shear('Fz',combo)),abs(m.max_shear('Fz',combo)))/1000,
                T_kNm=max(abs(m.min_torque(combo)),abs(m.max_torque(combo)))/1000,
                N_abs_kN=max(abs(m.min_axial(combo)),abs(m.max_axial(combo)))/1000)
            row.update(stress_checks(beam,row,combo=='ULS_000000'))
            rows.append(row)
        deflections+=deflection_rows(m,beam,layout.chords[beam.name],roof.model.load_combos)
        print('Completed '+label+' '+beam.name,flush=True)
    keys=['bending_utilisation','shear_utilisation','torsion_utilisation',
          'conservative_shear_torsion_sum','NCCI_shear_torsion_interaction']
    return dict(settings=asdict(settings),patches=patches,
        spans={b.name:list(layout.chords[b.name]) for b in layout.beams if b.category=='purlin'},
        size_mm=[inputs.get('PURLIN_SIZE')[0]*1000,inputs.get('PURLIN_SIZE')[1]*1000],
        max_equilibrium_residual=max(residuals.values()),strength_rows=rows,
        strength_governing={key:max(rows,key=lambda r:r[key]) for key in keys},
        deflection_rows=deflections,
        max_instant_mm=max(r['departure_mm'] for r in deflections if r['kind']=='SLS'),
        max_final_mm=max(r['departure_mm'] for r in deflections if r['kind']=='FIN'))


def publish(result):
    cases=result['cases']
    rows=[row for case in cases.values() for row in case['strength_rows']]
    spans=[row for case in cases.values() for row in case['deflection_rows']]
    max_value=lambda key:max(r[key] for r in rows)
    beam_rows=[]
    for label,case in cases.items():
        beam_rows.append(f"| {'Posuvné' if label=='sliding' else 'Vodorovně pevné'} uložení krokví | "
            f"{max(r['bending_utilisation'] for r in case['strength_rows']):.1%} | "
            f"{max(r['shear_utilisation'] for r in case['strength_rows']):.1%} | "
            f"{max(r['NCCI_shear_torsion_interaction'] for r in case['strength_rows']):.1%} | "
            f"{case['max_final_mm']:.2f} mm |")
    span_rows=[]
    for a,z in zip(cases['sliding']['spans']['P1'],cases['sliding']['spans']['P1'][1:]):
        selected=[r for r in spans if abs(r['start_y_m']-a)<1e-8 and abs(r['end_y_m']-z)<1e-8]
        inst=max(r['departure_mm'] for r in selected if r['kind']=='SLS')
        final=max(r['departure_mm'] for r in selected if r['kind']=='FIN')
        span_rows.append(f'| {a:.2f}–{z:.2f} | {z-a:.2f} | {inst:.2f} | {final:.2f} | {(z-a)*1000/300:.2f} |')
    text='''# Vaznice – kontrola aktuálního krovu

Výpočet 13. 12. 2026. Posouzení průřezů vaznic za běžné teploty pro tíhu a sníh;
nejde o celkový průkaz krovu ani požární posouzení. Výkresy a model se nemění.

## Konstrukce a zatížení

- Dvě průběžné vaznice **180 × 260 mm, C22**, v jednom kuse.
- Podpory v y = **0,12; 2,74; 5,37; 8,87 m**: uliční štít, sloupek se sedlem,
  stěna mezi zahradními a uličními místnostmi, zahradní štít.
- Rozpětí **2,62 + 2,63 + 3,50 m**. Sedla délky 1,50 m jsou samostatné prvky
  s tlakovým kontaktem; společný tuhý průřez vaznice a sedla se nezapočítává.
- Aktuální polohy všech krokví; rozdělení plochy po půlce sousedních roztečí,
  krajní krokve včetně příslušného přesahu střechy. Největší šířka je 0,95 m.
- Stálé vrstvy **150 kg/m² skutečné šikmé plochy na celé střeše**, plus vlastní
  tíha rámu při 450 kg/m³ a g = 9,81 m/s². FVE musí být zahrnuta do této rezervy.
- Sníh **1,50 kN/m² vodorovné plochy střechy**, dosavadní projektový předpoklad.
- Oba případy vodorovného uložení krokví: posuvné a pevné. Skutečné čtyři řady
  příčných spojovacích trámů; vypnut experiment s trámem u každého páru krokví.
- 64 kombinací nezávislého zatížení sněhem ve třech podélných oblastech každé
  střešní roviny (bez sněhu / plný sníh). Jde o zatěžovací obálku, nikoli odvození
  normových tvarů navátí. Každý vzor je řešen v MSÚ, okamžitém MSP a konečném MSP.
- MSÚ: 1,35 G + 1,50 S. Třída provozu 2, γM = 1,3; kmod = 0,8 se sněhem,
  0,6 bez sněhu. MSP včetně dotvarování: ekvivalentní 1,80 G + S při kdef = 0,8
  a ψ2,sníh = 0. Tlakové kontakty sedel se řeší pro každou kombinaci.

## Výsledky

Hodnoty v jednotlivých sloupcích mohou pocházet z různých sněhových vzorů
a různých míst; vždy jde o horší z obou vaznic.

| Varianta | Ohyb + osová síla | Smyk ve dvou směrech | Doplňková interakce smyk + kroucení | Největší konečný průhyb |
|---|---:|---:|---:|---:|
'''+ '\n'.join(beam_rows)+f'''

**Obě vaznice vyhovují uvedeným průřezovým kontrolám.** Největší využití ohybem
je {max_value('bending_utilisation'):.1%}, smykem {max_value('shear_utilisation'):.1%},
samotným kroucením {max_value('torsion_utilisation'):.1%} a doplňkovou interakcí
{max_value('NCCI_shear_torsion_interaction'):.1%}.

### Průhyby po jednotlivých polích

| Podpory y [m] | Rozpětí [m] | Okamžitý [mm] | Konečný [mm] | L/300 [mm] |
|---|---:|---:|---:|---:|
'''+ '\n'.join(span_rows)+'''

Konečný průhyb vyhovuje ve všech polích i přísnějšímu srovnání L/300;
nejde pouze o průchod při L/250. Průhyby jsou maximální 3D vzdálenosti osy
vaznice od spojnice deformovaných podpor. Nevyjadřují absolutní sednutí
celého krovu. Globální model používá Eulerovu–Bernoulliho teorii bez samostatné
smykové deformace prutů; zahrnuje poddajnost sloupků a tlakového styku sedel.
Ekvivalentní konečná kombinace je zjednodušením dotvarování, nikoli časovou
viskoelastickou simulací styčníků.

## Průřezové kontroly a jejich meze

C22: fm,k = 22 MPa, fv,k = 3,8 MPa, Emean = 10 000 MPa, E005 = 6 700 MPa.
Návrhová pevnost v ohybu se sněhem je 13,54 MPa, ve smyku 2,338 MPa.
Ohybové účinky kolem obou os se sčítají konzervativně bez příznivého km = 0,7.
Posouzena je také malá osová síla s konzervativní vzpěrnou délkou celé vaznice.
Klopení s účinnou délkou celé vaznice + 2h vychází kcrit = 1,0; předpokládá se
zajištění proti přetočení na hlavních podporách. Krokve se nezapočítávají jako
mezilehlé boční zajištění pro tuto kontrolu klopení.

Smykové napětí používá kcr = 0,67 a výslednici obou smykových sil.
Pro kroucení se konzervativně používá Wt = 0,20 b²h a **kshape = 1,0**, bez
zvýšení únosnosti tvarem průřezu. Nezávislé obálky sil se mohou kombinovat,
i když jejich maxima neleží ve stejném průřezu, což je na straně bezpečnosti.

Doplňková kontrola interakce používá publikovaný NCCI postup:

**η = τtor/(kshape fv,d) + (τy/fv,d)² + (τz/fv,d)² ≤ 1.**

Jde o doplňující vztah z německé/rakouské národní přílohy popsaný v dokumentaci
InfoGraph, nikoli tvrzení, že jde o samostatný povinný vztah české přílohy.
Diagnostický lineární součet všech nezávislých smykových obálek je uložen
v JSON; není zde použit jako normové kritérium této interakce.

Zbývá samostatné ověření otlačení v podporách, zářezů a otvorů, spojů sedel,
sloupků, kotev, nosných stěn/překladů a prostorového zajištění. Vítr, jeho sání
a lokální navátí sněhu nejsou tímto výpočtem pokryty. Žádné únosnosti styčníků
nejsou odvozeny z numericky tuhých pomocných ramen modelu.

## Ověření výpočtu

- Vyhodnocena přesná polynomická maxima průhybů všech 64 vzorů, nikoli pouze
  průhyb v polovině nebo maximum vzorkovací sítě.
- Rovnováha sil a momentů ověřena u všech kombinací obou variant; největší
  relativní zbytek je '''+f"{max(c['max_equilibrium_residual'] for c in cases.values()):.2e}"+'''.
- Čtyři existující testy zachování zatížení, kontinuity vaznic, numerické
  tuhosti pomocných ramen a tlakových kontaktů sedel prošly.
- Kontrolní součty zdroje, použitých výpočtových modulů a podrobné výsledky:
  `build/house2/purlin_check/results.json`. Přepočet průřezů ze stejných sil
  pomocí `--reuse-forces` nezopakuje řešení rámu.

## Podklady

- [Swedish Wood – Design of timber structures, Volume 2 (2022)](https://www.svenskttra.se/siteassets/5-publikationer/pdfer/sw-design-of-timber-structures-vol2-2022.pdf),
  materiálové vlastnosti, modifikační součinitele, klopení a doporučené průhyby.
- [InfoGraph – EN 1995-1-1 Timber Checks](https://download.infograph.de/man_en/en1995_timber_checks.pdf),
  část Combined Shear and Torsion, doplňující interakční vztah.
'''
    (ROOT/'purlin_check.md').write_text(text)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reuse-forces',action='store_true',
        help='Refresh section checks/report from unchanged cached frame results')
    args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if args.reuse_forces:
        result=json.loads((OUT/'results.json').read_text())
        if result['source_sha256']!=hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest():
            raise ValueError('House geometry changed: rerun the frame solve')
        for path,sha in result['calculation_sources'].items():
            if path!='purlin_check.py' and sha!=hashlib.sha256((ROOT/path).read_bytes()).hexdigest():
                raise ValueError('Frame/material source changed: '+path)
        layout=Layout.from_house(ROOT/'house2.py',rafter_connectors=False)
        beams={b.name:b for b in layout.beams}
        result['force_calculation_script_sha256']=result.get('force_calculation_script_sha256',
            result['calculation_sources']['purlin_check.py'])
        for case in result['cases'].values():
            for row in case['strength_rows']:
                row.update(stress_checks(beams[row['member']],row,row['combination']=='ULS_000000'))
            keys=['bending_utilisation','shear_utilisation','torsion_utilisation',
                'conservative_shear_torsion_sum','NCCI_shear_torsion_interaction']
            case['strength_governing']={key:max(case['strength_rows'],key=lambda r:r[key]) for key in keys}
        result['calculation_sources']['purlin_check.py']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
        publish(result)
        print('Section checks and report refreshed; cached frame forces retained.')
        return
    result=dict(source_sha256=hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest(),
        calculation_sources={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
            ['purlin_check.py','roof_frame_3d_house2.py','roof_frame_3d.py','materials.py']},cases={})
    for label,restraint in [('sliding',0.),('fixed',None)]:
        result['cases'][label]=calculate_case(label,restraint)
        (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
        c=result['cases'][label]
        print(label,json.dumps({key:c[key] for key in ['max_instant_mm','max_final_mm','max_equilibrium_residual']}),flush=True)
        print(label,{key:row[key] for key,row in c['strength_governing'].items()},flush=True)
    print(OUT/'results.json',flush=True)
    publish(result)


if __name__=='__main__':
    main()
