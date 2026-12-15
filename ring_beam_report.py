"""Reproducible, limited ULS check of the upper side ring beams.

Run with .venv-pdf/bin/python ring_beam_report.py after updating the roof
reactions using ring_beam_roof_forces.py. Full force rows remain internal.
"""
from __future__ import annotations

from itertools import product
from pathlib import Path
import hashlib
import json
import math

from roof_frame_3d_house2 import House2Inputs
from ring_beam_width_comparison import section

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'build/house2/ring_beam_design'
FOLDER = ROOT / 'official/SO01/D.2. Základní stavebně konstrukční řešení'
TITLE = 'D.2.2-04. Věnec pod pozednicí – vodorovný ohyb'
CSS = '''
@page { @bottom-left { content: "SO 01 – RD Lažánky · D.2.2-04"; font-size: 8pt; color: #555; }
        @bottom-center { content: none; }
        @bottom-right { content: counter(page); font-size: 8pt; } }
body { font-size: 9.2pt; line-height: 1.25; }
h1 { font-size: 16pt; margin-bottom: 3mm; }
h2 { font-size: 12pt; margin: 3mm 0 1.5mm; }
h2:nth-of-type(4) { break-before: page; margin-top: 0; }
p { margin: 1.6mm 0; }
table { font-size: 8.5pt; margin: 2mm 0; }
th,td { padding: 1.2mm 1.5mm; }
img { display:block; width:100%; margin:2mm 0; }
li { margin: .8mm 0; }
'''
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
n = lambda x, digits=2: f'{x:.{digits}f}'.replace('.', ',')


def uniform_case(l1, l2, q1, q2):
    """Three-moment theorem, prismatic beam, rotations free at end supports.

    Positive q acts outward in plan. Moment signs use sagging positive.
    Uniform load can independently vary from 0 to qd on either span.
    """
    mb = -(q1*l1**3 + q2*l2**3)/(8*(l1+l2))
    spans = []
    for L, q, ml, mr in ((l1, q1, 0., mb), (l2, q2, mb, 0.)):
        ra = q*L/2+(mr-ml)/L
        points = [0., L]
        if q and 0 < ra/q < L:
            points.append(ra/q)
        moments = [ml+ra*x-q*x*x/2 for x in points]
        spans.append(dict(L_m=L, q_kN_m=q, M_positive_kNm=max(moments),
                          M_negative_kNm=min(moments),
                          V_kN=max(abs(ra), abs(ra-q*L)),
                          R_left_kN=ra, R_right_kN=q*L-ra))
    return dict(q1=q1, q2=q2, middle_moment_kNm=mb, spans=spans,
                reactions_kN=[spans[0]['R_left_kN'],
                              spans[0]['R_right_kN']+spans[1]['R_left_kN'],
                              spans[1]['R_right_kN']])


def shear_resistance(s, link_diameter_mm=8., spacing_mm=150.):
    """EC2 6.2.3, two effective link legs, theta=45 degrees, no axial credit."""
    b, d = s['height_mm'], s['d_mm']
    z = .9*d
    asw = 2*math.pi*link_diameter_mm**2/4
    fyd = 500/1.15
    fcd = .85*25/1.5
    vrd_s = asw/spacing_mm*z*fyd/1000
    vrd_max = b*z*.6*(1-25/250)*fcd/2/1000
    minimum_asw_per_s = .08*math.sqrt(25)/500*b
    return dict(Asw_mm2=asw, z_mm=z, VRds_kN=vrd_s, VRdmax_kN=vrd_max,
                VRd_kN=min(vrd_s, vrd_max), spacing_mm=spacing_mm,
                maximum_spacing_mm=.75*d,
                minimum_Asw_per_s=minimum_asw_per_s, Asw_per_s=asw/spacing_mm,
                minimum_reinforcement_ok=asw/spacing_mm >= minimum_asw_per_s,
                spacing_ok=spacing_mm <= .75*d)


def calculate():
    force_path = ROOT/'build/house2/ring_beam_roof_forces/results.json'
    loads = json.loads(force_path.read_text())
    for name, digest in loads['source_hashes'].items():
        if sha(ROOT/name) != digest:
            raise ValueError('Stale roof force calculation: '+name)
    data = House2Inputs(ROOT/'house2.py')
    supports = loads['supports_m']
    l1, l2 = [b-a for a, b in zip(supports, supports[1:])]
    s = section(data.get('UPPER_SIDE_RING_BEAM_WIDTH')*1000,
                data.get('UPPER_RING_BEAM_HEIGHT')*1000,
                phi=data.get('UPPER_SIDE_RING_BEAM_BAR_DIAMETER')*1000)
    shear = shear_resistance(s, spacing_mm=data.get('UPPER_SIDE_RING_BEAM_STIRRUP_SPACING')*1000)
    qd = 20.  # Rounded up from the complete local ULS envelope, not refactored.
    rows = [r for r in loads['rafter_forces'] if r['limit'] == 'ULS']
    peak_line = max(abs(r['equivalent_line_kN_m']) for r in rows)
    if peak_line > qd:
        raise ValueError('Rounded line load does not cover local roof force envelope')
    cases = [uniform_case(l1, l2, q1, q2) for q1, q2 in product((0., qd), repeat=2)]
    uniform = []
    actual = []
    for i in range(2):
        fields = [c['spans'][i] for c in cases]
        u = dict(span_m=(l1, l2)[i],
                 M_positive_kNm=max(r['M_positive_kNm'] for r in fields),
                 M_negative_kNm=min(r['M_negative_kNm'] for r in fields),
                 V_kN=max(r['V_kN'] for r in fields))
        r = loads['summary']['ULS']['spans'][i]
        a = dict(M_positive_kNm=r['continuous_positive']['M_positive_kNm'],
                 M_negative_kNm=r['continuous_negative']['M_negative_kNm'],
                 V_kN=r['continuous_shear']['V_abs_kN'],
                 simple_M_positive_kNm=r['simple_positive']['M_positive_kNm'])
        # A local P/tributary-width bound alone is not a proof that a UDL
        # covers concentrated loads, reversals or overhang moments. Check
        # each complete set of concurrent rafter forces against the extrema.
        for case in loads['cases']:
            if case['limit'] != 'ULS':
                continue
            force = case['response']['spans'][i]
            if not (force['M_positive_kNm'] <= u['M_positive_kNm']+1e-8
                    and force['M_negative_kNm'] >= u['M_negative_kNm']-1e-8
                    and force['V_abs_kN'] <= u['V_kN']+1e-8):
                raise ValueError('Uniform load does not cover actual concentrated roof loads')
        u['bending_utilisation'] = max(u['M_positive_kNm'], abs(u['M_negative_kNm']))/s['MRd_kNm']
        u['shear_utilisation'] = u['V_kN']/shear['VRd_kN']
        a['bending_utilisation'] = max(a['M_positive_kNm'], abs(a['M_negative_kNm']))/s['MRd_kNm']
        uniform.append(u)
        actual.append(a)
    table = []
    for y in sorted(set(r['y_m'] for r in rows)):
        rr = [r for r in rows if r['y_m'] == y]
        peak = max(rr, key=lambda r: abs(r['outward_kN']))
        table.append(dict(y_m=y, tributary_width_m=peak['tributary_width_m'],
                          HEd_kN=peak['outward_kN'],
                          line_kN_m=peak['equivalent_line_kN_m']))
    result = dict(source_hashes={p: sha(ROOT/p) for p in
                  ['house2.py', 'ring_beam_report.py', 'ring_beam_width_comparison.py']},
                  force_cache_sha256=sha(force_path), supports_m=supports,
                  section=s, shear=shear, qd_kN_m=qd, peak_line_kN_m=peak_line,
                  uniform_cases=cases, uniform=uniform, actual=actual, rafter_table=table,
                  roof_settings=json.loads((force_path.parent/'roof_reactions.json').read_text())['settings'],
                  actual_supports=[r['force_kN'] for r in loads['summary']['ULS']['support_forces']],
                  uniform_supports=[max(abs(c['reactions_kN'][i]) for c in cases) for i in range(3)],
                  load_factors=dict(permanent=1.35, snow=1.5),
                  strength_factors=dict(gamma_c=1.5, gamma_s=1.15, alpha_cc=.85),
                  verified_concentrated_load_envelope=True,
                  scope='ULS horizontal bending and horizontal shear under gravity and snow; not torsion, wind, anchors or SLS')
    result['passes'] = (all(max(u['bending_utilisation'], u['shear_utilisation']) <= 1 for u in uniform)
                        and shear['minimum_reinforcement_ok'] and shear['spacing_ok'])
    return result


def schematic():
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="174mm" height="42mm" viewBox="0 0 870 210">
<defs><marker id="a" refX="6" refY="3" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L6 3L0 6Z"/></marker></defs>
<g font-family="DejaVu Sans" font-size="17" fill="#111" stroke="#111" stroke-width="2">
<path d="M45 95H805" stroke-width="4"/>
<path d="M45 95l-12 22h24Z M501 95l-12 22h24Z M805 95l-12 22h24Z" fill="white"/>
<path d="M27 123h36 M483 123h36 M787 123h36"/>
<g marker-end="url(#a)"><path d="M65 45V87 M115 45V87 M165 45V87 M215 45V87 M265 45V87 M315 45V87 M365 45V87 M415 45V87 M465 45V87 M535 45V87 M585 45V87 M635 45V87 M685 45V87 M735 45V87 M785 45V87"/></g>
<g stroke="none" text-anchor="middle"><text x="435" y="27">Půdorysný ohyb · qEd = 20,00 kN/m směrem ven</text>
<text x="273" y="155">5,25 m</text><text x="653" y="155">3,50 m</text>
<text x="65" y="190" font-size="14">Uliční stěna</text><text x="501" y="190" font-size="14">Stěna zahradních pokojů</text><text x="785" y="190" font-size="14">Zahradní stěna</text></g></g></svg>'''


def document(r):
    s, v = r['section'], r['shear']
    u1, u2 = r['uniform']
    p = max(r['rafter_table'], key=lambda row: abs(row['line_kN_m']))
    actual_rows = '\n'.join(
        f'| {n(u["span_m"])} | {n(a["M_positive_kNm"])} | {n(abs(a["M_negative_kNm"]))} | {n(a["V_kN"])} |'
        for u, a in zip(r['uniform'], r['actual']))
    checks = '\n'.join(
        f'| {n(u["span_m"])} | {n(u["M_positive_kNm"])} | {n(abs(u["M_negative_kNm"]))} | {n(u["V_kN"])} | '
        f'{n(u["bending_utilisation"]*100,1)} % | {n(u["shear_utilisation"]*100,1)} % | **Vyhovuje** |'
        for u in r['uniform'])
    reactions = ' / '.join(n(x) for x in r['uniform_supports'])
    actual_reactions = ' / '.join(n(x) for x in r['actual_supports'])
    return f'''# Věnec pod pozednicí – vodorovný ohyb

**RD Lažánky · SO 01 · D.2.2-04 · dokumentace pro povolení stavby**

## 1. Konstrukce a materiály

Věnce na východní a západní stěně: **320 × 330 mm**, vystředěné na zdivu
šířky 240 mm, přesah **40 mm na každou stranu**. Ostatní části horního věnce
mají šířku zdiva pod nimi. Beton **C25/30**, výztuž **B500B, 4 Ø20**
v rozích průřezu; dva podélné pruty u každého bočního líce.
Uzavřené třmínky **Ø8 po 150 mm**. Krytí hlavních prutů 45 mm odpovídá
krytí vnějšího líce třmínků 37 mm.

Posuzuje se vodorovný ohyb a smyk od tíhy a sněhu. Věnec je průběžný
přes účinné boční podpory u uliční, příčné stěny zahradních pokojů
a zahradní stěny. Rozpětí mezi osami podpor **5,25 + 3,50 m**.
Výztuž je spojitá a řádně kotvená přes prostřední podporu i v nárožích;
neuvažuje se vetknutí konců.

![Statické schéma](<{TITLE} – schéma.svg>)

## 2. Zatížení a odvození náhradního zatížení

Pro prostorový krov se uvažují stálé vrstvy **150 kg/m² skutečné šikmé
plochy**, navíc vlastní tíha nosného dřeva 450 kg/m³; sníh
**1,50 kN/m² vodorovného průmětu střechy**. Použity skutečné krokve,
průběžné vaznice, sloupky, sedla a příčné trámy; příčně pevná osedlání
na pozednicích. Vyhodnoceno 64 nezávislých vzorů sněhu při
**1,35G + 1,50S**, včetně jednostranného zatížení střechy.

Vodorovná síla každé krokve HEd se dělí její zatěžovací šířkou
ai = (rozteč vlevo + rozteč vpravo)/2. Nejvyšší místní hodnota na obou
stěnách je **{n(p['HEd_kN'])} / {n(p['tributary_width_m'],3)} = {n(r['peak_line_kN_m'])} kN/m**.
Pro přehledné ruční posouzení se zaokrouhluje nahoru na
**qEd = {n(r['qd_kN_m'])} kN/m**, rovnoměrně směrem ven z domu.
Jde již o **návrhové** zatížení; znovu se nenásobí součinitelem 1,50.

Samotné rozdělení síly na zatěžovací šířku nenahrazuje kontrolu bodových sil.
Proto byla navíc pro oba věnce ověřena každá současná sada skutečných
reakcí krokví včetně přesahů za koncové stěny. Náhradní zatížení pokrývá
největší kladné i záporné momenty a smyk v obou polích.

| Skutečné síly – pole [m] | MEd+ [kNm] | MEd−, abs. [kNm] | VEd [kN] |
|---|---:|---:|---:|
{actual_rows}

## 3. Výpočet náhradního spojitého nosníku

Pro konstantní tuhost a zatížení q1, q2 v jednotlivých polích:

MB = −(q1 L1³ + q2 L2³) / [8(L1 + L2)].

Pro obě plně zatížená pole je **MB = −20 × 2,6796875 = −53,59 kNm**.
Pro obálku kladných momentů a smyků se kromě obou plných polí zahrnují
také obě možnosti plného zatížení pouze jednoho pole. Nejde pouze
o kontrolu rovnoměrně zasněžené střechy.

## 4. Průřezová únosnost

Vodorovný ohyb: tlačená šířka b = 330 mm, účinná výška
**d = 320 − 45 − 20/2 = {n(s['d_mm'],0)} mm**.
Tažená výztuž **As = 2 × π × 20²/4 = {n(s['As_tension_mm2'],1)} mm²**;
příznivý účinek protilehlých prutů se nezapočítává.
Podle ČSN EN 1992-1-1 se použije γc = 1,50, γs = 1,15 a konzervativně
αcc = 0,85: **fcd = 14,17 MPa**, **fyd = 434,78 MPa**.

x = As fyd / (0,8 b fcd) = **{n(s['x_uls_mm'])} mm**;
z = d − 0,4x = **{n(s['z_mm'])} mm**.

**MRd = As fyd z = {n(s['MRd_kNm'])} kNm**;
x/d = {n(s['x_uls_mm']/s['d_mm'],3)} < 0,45.
Stejná únosnost je pro oba směry ohybu díky symetrické výztuži.

Smyk v půdorysné rovině: dva účinné úseky uzavřeného třmínku Ø8,
Asw = **{n(v['Asw_mm2'])} mm²**, s = **{n(v['spacing_mm'],0)} mm**,
z = 0,9d = **{n(v['z_mm'],1)} mm**. Pro θ = 45°:

**VRd,s = (Asw/s) z fyd cot θ = {n(v['VRds_kN'])} kN**.

Tlaková diagonála: ν1 = 0,6(1 − fck/250) = 0,54;
**VRd,max = b z ν1 fcd / (cot θ + tan θ) = {n(v['VRdmax_kN'])} kN**.
Použije se nižší hodnota **VRd = {n(v['VRd_kN'])} kN**.
Minimální smyková výztuž: Asw/s = {n(v['Asw_per_s'],3)} ≥
{n(v['minimum_Asw_per_s'],3)} mm²/mm; rozteč 150 ≤ 0,75d =
{n(v['maximum_spacing_mm'],1)} mm. Uzavřené třmínky musí být řádně zakotveny.

## 5. Výsledky pro náhradní zatížení 20 kN/m

| Pole [m] | MEd+ [kNm] | MEd−, abs. [kNm] | VEd [kN] | Ohyb | Smyk | Závěr |
|---|---:|---:|---:|---:|---:|---|
{checks}

Náhradní zatížení má proti skutečné obálce krovu rezervu:
největší skutečný moment **26,34 kNm** využívá průřez na
**{n(max(a['bending_utilisation'] for a in r['actual'])*100,1)} %**;
vyšší moment od zjednodušeného zatížení **53,59 kNm** na
**{n(max(u['bending_utilisation'] for u in r['uniform'])*100,1)} %**.

Kontrola citlivosti bez přenosu momentu přes prostřední podporu:
skutečné bodové reakce dávají pro prosté uliční pole
**{n(r['actual'][0]['simple_M_positive_kNm'])} kNm < {n(s['MRd_kNm'])} kNm**.
U náhradního rovnoměrného zatížení 20 kN/m je však průběžnost součástí
výše použité statické soustavy a konstrukčního návrhu.

## 6. Závěr a přenos sil

**Věnec 320 × 330 mm, 4 Ø20, třmínky Ø8/150, C25/30:
vodorovný ohyb a smyk od tíhy krovu a sněhu vyhovují.**
Návrhové reakce náhradního zatížení do uliční / prostřední / zahradní
boční podpory jsou nejvýše **{reactions} kN na jednu stranu domu**;
skutečný model krovu dává **{actual_reactions} kN**.
Síly se přenesou spojitým vyztužením věnců a napojením příčných stěn;
protisměrné reakce obou stran domu nenahrazují kotvení.

Rozsah této dílčí kontroly je **mezní stav únosnosti vodorovného ohybu
a smyku**. Nezahrnuje kroucení od výškové excentricity pozednice,
kombinaci se svislými účinky, vítr, únosnost kotev a příčných podpor
ani mezní stavy použitelnosti. Tyto návaznosti nejsou doloženy samotným
výsledkem této průřezové kontroly.

Podklady: ČSN EN 1990, ČSN EN 1991-1-3, ČSN EN 1992-1-1
(ohyb čl. 6.1, smyk čl. 6.2.3, konstrukční zásady kap. 8 a 9);
D.2.2-03 Krov – základní posouzení.
'''


def publish(r):
    if not r['passes']:
        raise ValueError('Ring beam fails the selected strength check; do not publish a passing report')
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'results.json').write_text(json.dumps(r, indent=2)+'\n')
    src = FOLDER/'src'
    src.mkdir(parents=True, exist_ok=True)
    (src/(TITLE+' – schéma.svg')).write_text(schematic())
    source = src/(TITLE+'.md')
    source.write_text(document(r))
    from pdf_utils import markdown_to_pdf
    markdown_to_pdf(source, FOLDER/(TITLE+'.pdf'), margin=16, extra_css=CSS)
    rows = '\n'.join(f'| {n(a["y_m"])} | {n(a["tributary_width_m"],3)} | {n(a["HEd_kN"])} | {n(a["line_kN_m"])} |' for a in r['rafter_table'])
    (ROOT/'ring_beam_report_sources.md').write_text(f'''# Věnec 320 × 330, 4 Ø20 – výpočtové podklady

14. 12. 2026. Interní soubor, mimo vydávaný balík.

Generování: `.venv-pdf/bin/python ring_beam_report.py`.
Reakce: `ring_beam_roof_forces.py`, 64 vzorů MSP/MSÚ, výsledky v
`build/house2/ring_beam_roof_forces/`; průřezové výsledky v
`build/house2/ring_beam_design/results.json`. Oficiální výstup D.2.2-04.

Změna pouze ŽB věnce nemění předepsaný pevně podepřený model krovu.
Shoda úplného Layout (všechny prvky, podpory, materiály, kontakty) se zdrojovým
souborem před změnou byla prokázána a zachována v `verified_geometry_reuse`
u cache reakcí. Širší věnec byl samostatně znovu analyzován.

## Obálka jednotlivých krokví, obě pozednice a všechny vzory MSÚ

| y [m] | ai [m] | HEd [kN] | HEd/ai [kN/m] |
|---|---:|---:|---:|
{rows}

Tyto jednotlivé obálky se nesčítají jako současný stav. Úplné současné
sady jsou v původním JSON a CSV. Součet největších bodových sil nebo
samotné vyhlazení na ai by nemusely konzervativně pokrývat ohyb.
Proto se proti náhradní obálce qEd=20 kN/m výslovně porovnává každá
sada: největší kladný/záporný moment a absolutní smyk v každém poli.
Krátké záporné síly u krajních krokví a přesahy jsou v této kontrole zahrnuty.
Nejde o univerzální převod tíhy střechy na vodorovný tlak: ten závisí na
statické soustavě a styčnících. qEd je zjednodušená návrhová obálka této střechy.

## Materiály a konstrukční podmínky

C25/30, B500B, αcc=0,85, γc=1,5, γs=1,15. Dva tažené Ø20,
protilehlá výztuž ignorována. Krytí k hlavní výztuži 45 mm / k třmínku 37 mm.
Vyztužovací koš musí skutečně využívat šířku 320 mm.
Třmínky Ø8/150 jsou předepsány v modelovém Psetu i zprávě; IFC je kreslí
schematicky v řezu, nejde o výrobní výkres prostorových třmínků nebo přesahů.
Použit standardní příhradový model smyku se z=0,9d, cotθ=1, bez příznivého
osového tlaku. Splněna minimální smyková výztuž i maximální podélná rozteč.

Závěr zůstává dílčí: ohyb a smyk v půdorysu při tíze a sněhu.
Nerozšířit jej bez výpočtu na kroucení, vítr, kotevní a podporové prvky,
trhliny a dlouhodobé deformace. Současný model neřeší zpětnou vazbu
deformovaného / popraskaného věnce na rozdělení sil krovu.

## Zdroje

- [EN 1992-1-1, čl. 6.1, 6.2.3 a 9.2](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.1.2004.pdf).
- [Concrete Centre – Concise EC2](https://www.concretecentre.com/TCC/media/TCCMediaLibrary/Events/Online%20course/CCIP_Concise_EC2.pdf).
- [Beton C25/30 a součinitele](https://cdn.eurocodeapplied.com/design/en1992/concrete-design-properties).

ČSN a použité konstrukční předpoklady jsou ve zprávě; externí webové
odkazy a interní názvy souborů zůstávají pouze zde.
''')
    print(json.dumps(dict(passes=r['passes'], MRd_kNm=r['section']['MRd_kNm'],
                         VRd_kN=r['shear']['VRd_kN'], uniform=r['uniform'],
                         actual=r['actual'], pdf=str(FOLDER/(TITLE+'.pdf'))), indent=2))


if __name__ == '__main__':
    publish(calculate())
