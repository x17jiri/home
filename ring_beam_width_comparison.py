"""Horizontal bending: 240/300mm ring width, unchanged four corner Ø16.

Internal comparison only. No model or official document changes.
"""
from pathlib import Path
import hashlib,json,math
from roof_frame_3d_house2 import House2Inputs

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/ring_beam_width_comparison'


def section(width_mm,height_mm,phi=16.,cover=45.,*,gamma_c=1.5,gamma_s=1.15,alpha_cc=.85):
    # Sideways bending: horizontal width is bending depth; vertical height
    # is the compression-face breadth. Opposite-face bars conservatively ignored.
    b=height_mm;d=width_mm-cover-phi/2;As=2*math.pi*phi**2/4
    fcd=alpha_cc*25/gamma_c;fyd=500/gamma_s
    x=As*fyd/(.8*b*fcd);z=d-.4*x
    E=31476.;n=200000/E;nAs=n*As
    xcr=(-nAs+math.sqrt(nAs*nAs+2*b*nAs*d))/b
    Icr=b*xcr**3/3+nAs*(d-xcr)**2
    return dict(width_mm=width_mm,height_mm=height_mm,d_mm=d,As_tension_mm2=As,
        x_uls_mm=x,z_mm=z,MRd_kNm=As*fyd*z/1e6,
        gross_I_mm4=b*width_mm**3/12,cracked_I_mm4=Icr,
        cracking_moment_kNm=(.3*25**(2/3))*b*width_mm**2/6/1e6,
        uncracked_E_GPa=E/1000)


def main():
    data=House2Inputs(ROOT/'house2.py')
    height=data.get('UPPER_RING_BEAM_HEIGHT')*1000
    path=ROOT/'build/house2/ring_beam_roof_forces/results.json'
    loads=json.loads(path.read_text())
    for name,digest in loads['source_hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    M=max(abs(t['continuous_negative']['M_negative_kNm']) for t in loads['summary']['ULS']['spans'])
    Msimple=max(t['simple_positive']['M_positive_kNm'] for t in loads['summary']['ULS']['spans'])
    old=section(240.,height);new=section(300.,height)
    for r in [old,new]:
        r.update(continuous_utilisation=M/r['MRd_kNm'],simple_utilisation=Msimple/r['MRd_kNm'])
    ratio=lambda key:new[key]/old[key]
    result=dict(source_sha256=hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest(),
        load_cache_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        assumptions=dict(materials='C25/30, B500, alpha_cc=0.85, gamma_c=1.5, gamma_s=1.15',
        reinforcement='Four Ø16 total, two per side face; same 45mm cover to main bars; bars move to section corners',
        scope='Horizontal bending, same fixed-seat roof loads and lateral support assumptions; no torsion/shear/anchorage/crack-width or final-deflection design'),
        old=old,new=new,MEd_continuous_kNm=M,MEd_simple_kNm=Msimple,
        strength_ratio=ratio('MRd_kNm'),gross_stiffness_ratio=ratio('gross_I_mm4'),
        cracked_stiffness_ratio=ratio('cracked_I_mm4'),
        gross_deflection_ratio=1/ratio('gross_I_mm4'),
        extra_concrete_m3=2*data.get('HOUSE_DEPTH')*.06*(height/1000))
    # Same tensile force; 60mm extra lever arm must explain all capacity gain.
    assert math.isclose(new['MRd_kNm']-old['MRd_kNm'],old['As_tension_mm2']*(500/1.15)*60/1e6,rel_tol=1e-12)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    f=lambda x,n=2:f'{x:.{n}f}'.replace('.',',')
    text=f'''# Věnec na bočních stěnách – šířka 240 / 300 mm

Interní srovnání, 14. 12. 2026. Bez změny modelu a vydané dokumentace.

Vodorovný ohyb věnce 330 mm vysokého; čtyři rohové Ø16 celkem, dva tažené
na příslušném líci. C25/30, B500, αcc=0,85, γc=1,5, γs=1,15. Jde o stejné
pracovní předpoklady jako v předchozí kontrole. Krytí hlavních prutů 45 mm
je převzato ze schematického modelu, není hotovým výztužným detailem.
Při rozšíření se musí zvětšit také šířka výztužného koše, aby pruty zůstaly
u líců se stejným krytím. Pouhé přidání betonu kolem úzkého koše neposkytne
tento nárůst ramene vnitřních sil.

| Veličina | 240 mm | 300 mm |
|---|---:|---:|
| Účinná výška pro vodorovný ohyb d [mm] | {f(old['d_mm'],1)} | {f(new['d_mm'],1)} |
| Rameno vnitřních sil z [mm] | {f(old['z_mm'],1)} | {f(new['z_mm'],1)} |
| Předběžná ohybová únosnost MRd [kNm] | {f(old['MRd_kNm'])} | {f(new['MRd_kNm'])} |
| Využití při MEd={f(M)} kNm, průběžný věnec | {f(old['continuous_utilisation']*100,1)} % | {f(new['continuous_utilisation']*100,1)} % |
| Využití při MEd={f(Msimple)} kNm, prostá pole | {f(old['simple_utilisation']*100,1)} % | {f(new['simple_utilisation']*100,1)} % |
| Hrubý moment setrvačnosti [10⁶ mm⁴] | {f(old['gross_I_mm4']/1e6)} | {f(new['gross_I_mm4']/1e6)} |

- Ohybová únosnost **+{f((result['strength_ratio']-1)*100,1)} %** se stejným množstvím výztuže.
- Hrubá nepopraskaná tuhost **×{f(result['gross_stiffness_ratio'],3)}**,
  tedy při stejné statické soustavě a předepsaných silách nepopraskaný
  pružný průhyb **×{f(result['gross_deflection_ratio'],3)}**.
- Zjednodušený plně popraskaný transformovaný průřez pouze se dvěma taženými
  pruty dává poměr tuhostí ×{f(result['cracked_stiffness_ratio'],3)}.
  Nejde o výpočet skutečného průhybu; dotvarování, tahové zpevnění mezi
  trhlinami, protilehlá výztuž a rozdílné popraskání po délce nejsou zahrnuty.
- Geometrický moment při vzniku trhlin roste o56,25 % při stejném betonu.
- Beton navíc na obou bočních stěnách délky {f(data.get('HOUSE_DEPTH'))} m:
  **{f(result['extra_concrete_m3'],3)} m³**, orientačně
  **{f(result['extra_concrete_m3']*2.5)} t**. Tento přírůstek nebyl doplněn
  do žádného vydaného modelu nebo výkazu, protože jde zatím o variantu.

Momentová obálka26,34 kNm je převzata z prostorového krovu s příčně pevnými
osedláními a samostatného průběžného věnce. Rovnoměrné zvýšení EI obou
polí při tuhých podporách nemění v této lineární soustavě rozdělení sil,
jen průhyby; nejde o nový spřažený výpočet poddajného krovu a věnce.
Skutečná tuhost podpor a popraskání mohou rozdělení změnit.
Toto srovnání nedokládá celý věnec včetně kroucení, třmínků, kotvení a větru.

Podklady:
- [EC2 – betonové vlastnosti](https://cdn.eurocodeapplied.com/design/en1992/concrete-design-properties).
- [The Concrete Centre – deflection, cracking and creep](https://www.concretecentre.com/Codes/Design-Codes/Eurocode-2/Deflection.aspx).
- [Výpočet skutečných sil](ring_beam_roof_forces.md).
'''
    (ROOT/'ring_beam_width_comparison.md').write_text(text)
    print(json.dumps({k:v for k,v in result.items() if k not in ['source_sha256','load_cache_sha256']},indent=2))


if __name__=='__main__':main()
