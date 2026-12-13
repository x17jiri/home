"""Two-support wall-plate/purlin rafter check; does not change the house model.

Run with .venv-roof3d/bin/python. Loads apply only between the supports.
This is a member screening calculation, not a complete roof verification.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

from roof_frame_3d_house2 import House2Inputs

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'build/house2/rafter_simple_check'


def calculate():
    source = ROOT / 'house2.py'
    data = House2Inputs(source)
    b, h = data.get('RAFTER_SIZE')
    slope = data.get('ROOF_REFERENCE_SLOPE')
    cosine = 1 / math.sqrt(1 + slope**2)
    dx = data.get('PURLIN_X_POSITIONS')[0] - data.get('BWT') / 2
    span = dx / cosine
    spacing = 1.0  # User's assumed distance between rafters, not support span.
    area, inertia, modulus = b*h, b*h**3/12, b*h**2/6
    # C22: EN 338 strengths in kN/m², mean stiffness in kN/m².
    fm, fv, elastic, shear = 22000., 3800., 10_000_000., 630_000.
    gamma_m, kmod_snow, kmod_permanent, kdef = 1.3, .8, .6, .8
    # Service class 2; medium-duration snow; psi2,snow = 0 assumed.
    # 150 kg/m² slope includes any PV within that allowance; do not add PV twice.
    qg_vertical = 150*9.81/1000*spacing + 450*area*9.81/1000
    qs_vertical = 1.5*spacing*cosine  # Roof snow per horizontal projection.
    qg, qs = qg_vertical*cosine, qs_vertical*cosine
    qd = 1.35*qg + 1.5*qs
    moment, shear_force = qd*span**2/8, qd*span/2
    capacity = kmod_snow*fm/gamma_m*modulus

    def displacement(q):
        bending = 5*q*span**4/(384*elastic*inertia)
        shear_part = q*span**2/(8*(5/6)*shear*area)
        return (bending + shear_part)*1000

    dg, ds = displacement(qg), displacement(qs)
    return dict(
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        size_mm=[b*1000, h*1000], timber='C22', spacing_m=spacing,
        horizontal_span_m=dx, slope_span_m=span,
        roof_angle_deg=math.degrees(math.atan(slope)),
        qG_vertical_kN_m=qg_vertical, qS_vertical_kN_m=qs_vertical,
        qG_normal_kN_m=qg, qS_normal_kN_m=qs, qULS_normal_kN_m=qd,
        service_total_vertical_kN=(qg_vertical+qs_vertical)*span,
        ULS_vertical_reaction_each_kN=(1.35*qg_vertical+1.5*qs_vertical)*span/2,
        MEd_kNm=moment, MRd_kNm=capacity,
        bending_utilisation=moment/capacity,
        permanent_only_bending_utilisation=(1.35*qg*span**2/8)/(
            kmod_permanent*fm/gamma_m*modulus),
        VEd_kN=shear_force,
        shear_utilisation=(1.5*shear_force/(.67*area))/(kmod_snow*fv/gamma_m),
        deflection_G_mm=dg, deflection_S_mm=ds,
        instantaneous_deflection_mm=dg+ds,
        final_deflection_mm=dg*(1+kdef)+ds,
        L300_mm=span/300*1000, L250_mm=span/250*1000,
        kmod_snow=kmod_snow, gamma_m=gamma_m, kdef=kdef,
    )


def main():
    r = calculate()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'results.json').write_text(json.dumps(r, indent=2)+'\n')
    text = f'''# Krokev – prostý nosník mezi pozednicí a vaznicí

Kontrola 13. 12. 2026. Geometrie z aktuálního `house2.py`; model se nemění.

- Průřez {r['size_mm'][0]:.0f} × {r['size_mm'][1]:.0f} mm, C22.
- Rozteč krokví 1,000 m. Vodorovná vzdálenost podpor {r['horizontal_span_m']:.3f} m;
  rozpětí po sklonu {r['slope_span_m']:.3f} m; sklon {r['roof_angle_deg']:.2f}°.
- Dvě neposuvné svislé podpory, volné natočení; bez rámového působení.
  Zatížení působí pouze mezi podporami, bez přesahů a části nad vaznicí.
- Stálé vrstvy 150 kg/m² šikmé plochy + vlastní tíha krokve (450 kg/m³).
  FVE je případně součástí tohoto limitu 150 kg/m², není přidána navíc.
- Sníh 1,50 kN/m² vodorovného průmětu střechy – dosavadní projektový předpoklad.
- Třída provozu 2; kmod = 0,8 pro kombinaci se sněhem, 0,6 pro samotné stálé
  zatížení; γM = 1,3; kdef = 0,8; ψ2,sníh = 0.
- C22: fm,k = 22 MPa, fv,k = 3,8 MPa, Emean = 10 000 MPa, Gmean = 630 MPa.
  Bez zvýšení pevnosti společným působením krokví; kcr = 0,67 pro smyk.

Svislé zatížení na metr šikmé krokve: G = {r['qG_vertical_kN_m']:.4f} kN/m,
S = {r['qS_vertical_kN_m']:.4f} kN/m. Pro ohyb se obě hodnoty násobí cos(sklon).
Návrhová kombinace 1,35 G + 1,50 S. Celková svislá provozní síla na úseku
je {r['service_total_vertical_kN']:.2f} kN; návrhová svislá reakce každé podpory
{r['ULS_vertical_reaction_each_kN']:.2f} kN.

| Kontrola | Výsledek | Srovnání |
|---|---:|---|
| Ohyb MEd / MRd | {r['MEd_kNm']:.2f} / {r['MRd_kNm']:.2f} kNm | {r['bending_utilisation']:.1%}, vyhovuje |
| Smyk, plný průřez | {r['shear_utilisation']:.1%} | vyhovuje |
| Okamžitý průhyb kolmo ke krokvi | {r['instantaneous_deflection_mm']:.2f} mm | L/300 = {r['L300_mm']:.2f} mm, vyhovuje |
| Konečný průhyb včetně dotvarování | {r['final_deflection_mm']:.2f} mm | L/250 = {r['L250_mm']:.2f} mm, mírně překročeno |

Vzorce: M = qL²/8, V = qL/2, W = bh²/6, I = bh³/12.
Průhyb = 5qL⁴/(384EI) + qL²/[8(5/6)GA]. Konečný průhyb = 1,8 uG + uS.
Uvedené průhyby jsou kolmo k ose krokve, bez nadvýšení a bez sedání podpor.
L/300 a L/250 jsou zde zvolená srovnávací kritéria; nejsou tvrzením o jediném
povinném limitu pro všechny střechy a podhledy.

**Závěr:** plný průřez vyhovuje ohybu a smyku za uvedených předpokladů.
Konečný průhyb je na hranici a pro zvolený cíl L/250 mírně nevyhovuje.
Celkové ověření krokve dosud nezahrnuje zářezy, otlačení, spoje, stabilitu,
osovou sílu a její interakci s ohybem, poddajnost vaznice, zatížení mimo podporovaný
úsek, vítr ani lokální navátí sněhu. Při posuzování stability je nutné doložit
boční zajištění krokve. Výsledek není průkazem celého krovu.

Podklady pro materiál a postup: [Swedish Wood – Design of timber structures,
Volume 2, EN 338 / Eurocode 5](https://www.svenskttra.se/siteassets/5-publikationer/pdfer/sw-design-of-timber-structures-vol2-2022.pdf).
Konkrétní české národní parametry a kritéria podhledu patří do konečného posouzení.
'''
    (ROOT/'rafter_simple_check.md').write_text(text)
    print(json.dumps(r, indent=2))


if __name__ == '__main__':
    main()
