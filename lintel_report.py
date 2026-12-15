"""Publish D.2.2-05: garage, purlin and ground-floor RC lintels.

Run .venv-pdf/bin/python lintel_report.py. --render-only preserves manual
Markdown edits and only re-exports the existing document.
"""
from __future__ import annotations

from pathlib import Path
import argparse
import hashlib
import json
import math

from garage_rc_lintel_check import calculate
from ground_rc_lintel_check import calculate as calculate_ground
from purlin_rc_lintel_check import calculate as calculate_purlin
from pdf_utils import markdown_to_pdf

ROOT = Path(__file__).resolve().parent
FOLDER = ROOT/'official/SO01/D.2. Základní stavebně konstrukční řešení'
TITLE = 'D.2.2-05. Překlady'
CSS = '''
@page { @bottom-left { content: "SO 01 – RD Lažánky · D.2.2-05"; font-size: 8pt; color: #555; }
        @bottom-center { content: none; }
        @bottom-right { content: counter(page); font-size: 8pt; } }
body { font-size: 9.2pt; line-height: 1.25; }
h1 { font-size: 17pt; margin-bottom: 3mm; }
h2 { font-size: 12pt; margin: 3mm 0 1.5mm; }
h2:nth-of-type(2), h2:nth-of-type(3) { break-before: page; margin-top: 0; }
h3 { font-size: 10.5pt; margin: 2.5mm 0 1mm; }
h3:nth-of-type(4) { break-before: page; margin-top: 0; }
p { margin: 1.6mm 0; }
table { font-size: 8.5pt; margin: 2mm 0; }
th,td { padding: 1.2mm 1.4mm; }
img { display:block; width:100%; margin:2mm 0; }
li { margin: .8mm 0; }
'''
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
n = lambda x, digits=2: f'{x:.{digits}f}'.replace('.', ',')


def load():
    # Recalculate the inexpensive section and beam checks against the checked
    # load cache. Do not solve the whole roof, run IFC or regenerate plans.
    r = calculate(width=200.)
    v = next(x for x in r['variants'] if x['height_mm'] == 460.)
    if not v['strength_screen_pass']:
        raise ValueError('Garage lintel does not pass the selected strength checks')
    path = ROOT/'build/house2/garage_lintel_heb_check/results.json'
    garage = json.loads(path.read_text())
    L, total = garage['span_m'], garage['total_length_m']
    by_name = dict(garage['base_items_kN_m'])
    groups = [
        ('Zdivo 1.NP, povrchy a věnec', sum(by_name[k] for k in (
            'Plný pruh zdiva 1.NP bez odečtu okna', 'Povrchy a izolace 1.NP', 'ŽB věnec nad 1.NP'))),
        ('Horní štít, povrchy a věnec', sum(value for _, value in garage['upper_items_kN_m'])),
        ('Pruh nad vraty a věnec nad 1.PP', sum(by_name[k] for k in (
            'Pruh nad garážovým otvorem', 'Povrchy pruhu nad vraty', 'ŽB věnec nad 1.PP'))),
        ('Okrajové pásy obou stropů s podlahami', by_name['Okrajový pás obou stropů a podlah, 2×0,5 m']),
        ('Vlastní tíha ŽB překladu 200 × 460 mm', .2*.46*25.),
    ]
    g = sum(x for _, x in groups)*total/L
    q = garage['live_edge_load_kN_m']
    q_reference = garage['cases'][0]['qd_kN_m'] + 1.35*(
        .2*.46*25-sum(by_name[k] for k in ('HEB200', 'Beton mezi pásnicemi')))*total/L
    assert math.isclose(1.35*g+1.5*q, q_reference, rel_tol=1e-12)
    ground = calculate_ground()
    if any(max(c['bending_utilisation'], c['shear_utilisation'],
               c['tension_with_shear_shift_utilisation']) > 1 for c in ground['cases']):
        raise ValueError('Ground-floor lintel does not pass the selected strength checks')
    purlin = calculate_purlin()
    if max(purlin['bending_utilisation'], purlin['shear_utilisation'],
           purlin['tension_with_shear_shift_utilisation']) > 1:
        raise ValueError('Purlin lintel does not pass the selected strength checks')
    result = dict(
        source_hashes={p: sha(ROOT/p) for p in
            ['house2.py', 'garage_rc_lintel_check.py', 'roof_heb_check.py',
             'ground_rc_lintel_check.py', 'purlin_rc_lintel_check.py', 'lintel_report.py']},
        garage_load_cache_sha256=sha(path), garage=v, geometry=r,
        g_groups=groups, g_line_kN_m=g, q_line_kN_m=q, qd_line_kN_m=1.35*g+1.5*q,
        roof_design_bound_kN=garage['roof_load_design_bound_kN'],
        upper_height_m=garage['upper_wall_height_bound_m'],
        ground=ground, purlin=purlin,
        scope='Garage, purlin and two ground-floor openings: ULS bending/shear/longitudinal tension. Purlin roof envelope verified; detailing and complete SLS/fire separate.')
    return result


def schematic():
    """Editable section/elevation sketches, schematic rather than shop details."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="174mm" height="50mm" viewBox="0 0 1044 300">
<defs><marker id="a" refX="6" refY="3" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L6 3L0 6Z"/></marker></defs>
<g font-family="DejaVu Sans" font-size="17" fill="#111" stroke="#222" stroke-width="1.7">
<g stroke="none" text-anchor="middle"><text x="318" y="23">Podélné schéma – prosté uložení</text><text x="868" y="23">Příčný řez</text></g>
<path d="M40 104H595V196H40Z" fill="#ededed"/>
<path d="M40 196V244H90V196 M545 196V244H595V196" fill="#fafafa"/>
<path d="M42 146H593" stroke-dasharray="6 5"/>
<g stroke="none" font-size="14"><text x="603" y="125">210</text><text x="603" y="180">250</text><text x="428" y="142">Spodek stropu</text></g>
<g marker-end="url(#a)"><path d="M70 66V96 M120 66V96 M170 66V96 M220 66V96 M270 66V96 M320 66V96 M370 66V96 M420 66V96 M470 66V96 M520 66V96 M570 66V96"/></g>
<text x="318" y="51" text-anchor="middle" stroke="none" font-size="15">qEd + samostatné bodové síly podle zatěžovacích případů</text>
<path d="M40 261H595 M40 252V270 M90 252V270 M545 252V270 M595 252V270"/>
<g stroke="none" text-anchor="middle" font-size="15"><text x="65" y="286">250</text><text x="318" y="286">2 275</text><text x="570" y="286">250</text></g>
<path d="M814 57H894V241H814Z" fill="#ededed"/>
<rect x="828" y="71" width="52" height="156" rx="4" fill="none" stroke-width="4"/>
<g fill="#222"><circle cx="835.2" cy="78.2" r="3.2"/><circle cx="872.8" cy="78.2" r="3.2"/>
<circle cx="836" cy="219" r="4"/><circle cx="854" cy="219" r="4"/><circle cx="872" cy="219" r="4"/></g>
<path d="M814 42H894 M814 35V49 M894 35V49 M909 57V241 M902 57H916 M902 241H916"/>
<g stroke="none" font-size="15"><text x="854" y="37" text-anchor="middle">200</text><text x="919" y="154">460</text>
<text x="738" y="81">2Ø16</text><text x="738" y="222">3Ø20</text>
<text x="854" y="270" text-anchor="middle">Třmínky Ø10/125</text><text x="854" y="290" text-anchor="middle">Krytí třmínků 35 mm</text></g>
<path d="M783 77H830 M783 218H831"/></g></svg>'''


def purlin_document(r):
    section = r['section']
    geometry = r['geometry']
    return f'''## 2. Překlad pod vaznicí

### 2.1 Konstrukce a materiály

Nad velkým otvorem mezi kuchyní a obývacím pokojem se navrhuje
**plný železobetonový překlad 200 × 500 mm**, beton **C25/30**, výztuž
**B500B: 3Ø20 dole, 2Ø16 nahoře, uzavřené dvoustřižné třmínky Ø8
po 100 mm**. Krytí vnějšího líce třmínků **35 mm**, největší zrno kameniva
**16 mm**. Spodní světlé mezery mezi pruty jsou **27 mm**.

Světlost otvoru **2 625 mm**, uložení **250 mm na každém konci**,
celková délka **3 125 mm**, výpočtové rozpětí mezi středy uložení **2 875 mm**.
Překlad se vystředí v 300mm stěně; jeho účinná betonová šířka je 200 mm.

### 2.2 Zatížení a průřezová únosnost

Vaznice zatěžuje překlad v ose X = 3,100 m, tedy **1 230 mm od středu
východního uložení**. Použije se horní návrhová mez **PEd = 100 kN**,
zahrnující také dříve posuzovaný stav bez podpěrného sloupku vaznice.
Síla již obsahuje součinitele zatížení a znovu se nenásobí.

Navíc se započítává celý obdélník horního zdiva tloušťky 300 mm do spodku
vaznice, výšky **{n(r['full_masonry_height_bound_m'],3)} m**, při 6 kN/m³,
a omítka 10 mm z obou stran při 18 kN/m³. Neodečítá se sklon střechy ani
objem překladu. Tíha tohoto pruhu je **{n(r['g_masonry_kN_m'],3)} kN/m**,
vlastní tíha překladu **{n(r['g_beam_kN_m'],3)} kN/m**. Tíha koncových
přesahů se přesune do rozpětí násobkem 3,125/2,875:
**gk = {n(r['g_redistributed_kN_m'],3)} kN/m**,
**qEd = 1,35gk = {n(1.35*r['g_redistributed_kN_m'],3)} kN/m**.
Uložení je prosté, bez příznivého klenbového přenosu zdiva.

Podle ČSN EN 1992-1-1, γc = 1,50, γs = 1,15 a αcc = 0,85:
fcd = **{n(section['fcd_MPa'])} MPa**, fyd = **{n(section['fyd_MPa'])} MPa**,
As = **{n(section['As_mm2'],1)} mm²**, As′ = **{n(section['Asp_mm2'],1)} mm²**,
d = **{n(section['d_mm'],0)} mm**.
Kompatibilitou přetvoření včetně horní výztuže vychází
**MRd = {n(section['MRd_kNm'])} kNm**. Pro třmínky Ø8/100,
z = 0,9d a cotθ = 1 je **VRd,s = {n(section['VRds_kN'])} kN**,
**VRd,max = {n(section['VRdmax_kN'])} kN**; rozhodují třmínky.

| Kontrola | Návrhový účinek | Únosnost | Využití |
|---|---:|---:|---:|
| Ohyb | {n(r['ULS']['M_kNm'])} kNm | {n(section['MRd_kNm'])} kNm | **{n(r['bending_utilisation']*100,1)} %** |
| Smyk | {n(r['ULS']['V_kN'])} kN | {n(section['VRd_kN'])} kN | **{n(r['shear_utilisation']*100,1)} %** |

Dodatečný tah spodní výztuže od smyku ΔFtd = 0,5VEd cotθ je zahrnut;
konzervativní součet MEd/zM + ΔFtd využívá
**{n(r['tension_with_shear_shift_utilisation']*100,1)} %** únosnosti tažených prutů.
**Překlad vyhovuje v mezním stavu únosnosti na podélný ohyb, smyk
a dodatečný tah od smyku.**

### 2.3 Výška a návaznost na šikminu

Spodek překladu je ve stávající horní hraně otvoru **Z = {n(geometry['beam_bottom_z_m'],3)} m**,
vršek **Z = {n(geometry['beam_top_z_m'],3)} m**. Nad hotovou podlahou
Z = 3,155 m zůstává otvor **{n(geometry['opening_height_above_finished_floor_mm'],0)} mm**,
před povrchovou úpravou spodku překladu.

Na nejnižším východním konci, včetně celého uložení, je X = 1,745 m
a horní hrana stávajícího zdiva pod šikminou Z = 5,988 m.
Pro překlad je zde dostupná výška **663 mm**, takže nad jeho vrškem zbývá
**{n(geometry['minimum_wall_top_gap_mm'],0)} mm** do této hrany zdiva.
Nejde o tloušťku vzduchové mezery ani střešní izolace.
Překlad se po celé délce i šířce vejde do stávajícího profilu stěny;
nekoliduje s krokvemi, vaznicemi ani příčnými spojovacími trámy.
Střechu není třeba zvyšovat ani otvor snižovat.

Reakce do podpor jsou **{n(r['ULS']['RA_kN'])} / {n(r['ULS']['RB_kN'])} kN**.
Konstrukční detail musí zajistit roznos do Porfixu, přenos soustředěné síly
vaznice a zakotvení prutů. Uložení 250 mm není samo o sobě kotevní délkou.
Tato část neuzavírá podkladní zdivo a podporové oblasti, úplné MSP ani
požární odolnost; požární požadavky stanovuje PBŘ.

Podklady: ČSN EN 1990; ČSN EN 1992-1-1, čl. 6.1, 6.2.3, 8.2, 8.4 a 9.2;
D.2.2-03 Krov – základní posouzení; půdorys a řezy 2.NP.
'''


def ground_document(r):
    section = r['section']
    labels = ['Pokoj 0.03 / koupelna a chodba', 'Koupelna a chodba / schodiště']
    rows = '\n'.join(
        f'| {label} | {n(c["equivalent_ceiling_strip_m"],3)} | '
        f'{n(c["ULS"]["MEd_kNm"])} | {n(c["ULS"]["VEd_at_or_inside_support_faces_kN"])} | '
        f'{n(c["bending_utilisation"]*100,1)} % | {n(c["shear_utilisation"]*100,1)} % |'
        for label, c in zip(labels, r['cases']))
    tension = max(c['tension_with_shear_shift_utilisation'] for c in r['cases'])
    reaction = max(max(c['ULS']['reactions_kN']) for c in r['cases'])
    return f'''## 3. Překlady otvorů šířky 1 675 mm v 1.NP

### 3.1 Konstrukce a materiály

Pro oba otvory ve stěnách mezi pokojem 0.03, koupelnou s chodbou a schodištěm
se navrhují **plné železobetonové překlady 200 × 250 mm**, beton **C25/30**,
výztuž **B500B: 2Ø16 dole, 2Ø12 nahoře, uzavřené dvoustřižné třmínky Ø8
po 100 mm**. Krytí vnějšího líce třmínků **35 mm**, největší zrno kameniva
**16 mm**. Světlost **1 675 mm**, uložení **250 mm na obou koncích**,
celková délka **2 175 mm**, výpočtové rozpětí mezi středy uložení **1 925 mm**.

Překlad vyplňuje 250mm pás pod stropem a navazuje na stropní věnec.
Betonová podpora nosníků MIAKO nad překladem zachová **šířku 300 mm**;
její spolupůsobení pro podélnou ohybovou únosnost překladu se nezapočítává.
Příčné vyztužení zajistí přenos excentrických reakcí do užšího překladu.

### 3.2 Zatížení a výpočet

Překlady zatěžují jednotlivé reakce MIAKO podle roztečí nosníků.
U pokojového překladu je náhradní zatěžovací šířka
**3,750/2 + 2,250/2 = 3,000 m**; u schodišťového
**2,250/2 + 2,500/2 = 2,375 m**. Konzervativně se započítává celá délka
nosníků včetně uložení.

Stálé plošné zatížení stropu s podlahou, omítkou a rezervou na příčky
0,50 kN/m² je **gk = {n(r['g_area_including_partition_kPa'],3)} kN/m²**;
užitné zatížení **qk = 3,00 kN/m²**. Tíha překladu a plného věnce
300 × 210 mm dohromady **{n(r['g_line_kN_m'],3)} kN/m**.
Kombinace **1,35G + 1,50Q**, prosté uložení bez příznivého klenbového
účinku zdiva. Přímé síly HEB pod sloupky vaznic leží mimo posuzované otvory.

Podle ČSN EN 1992-1-1, γc = 1,50, γs = 1,15 a αcc = 0,85:
**fcd = {n(section['fcd_MPa'])} MPa**, **fyd = {n(section['fyd_MPa'])} MPa**,
As = **{n(section['As_mm2'],1)} mm²**, As′ = **{n(section['Asp_mm2'],1)} mm²**,
d = **{n(section['d_mm'],0)} mm**.
Kompatibilitou přetvoření včetně horní výztuže vychází
**MRd = {n(section['MRd_kNm'])} kNm**. Pro třmínky Ø8/100, z = 0,9d a cotθ = 1
je **VRd,s = {n(section['VRds_kN'])} kN**,
**VRd,max = {n(section['VRdmax_kN'])} kN**; rozhodují třmínky.
Rozteč 100 mm vyhovuje mezní hodnotě 0,75d = {n(section['link_max_spacing_mm'])} mm.

### 3.3 Výsledky a rozsah posouzení

| Překlad | Zatěžovací šířka [m] | MEd [kNm] | VEd [kN] | Ohyb | Smyk |
|---|---:|---:|---:|---:|---:|
{rows}

Smyk se hodnotí od líce podpory do světlosti otvoru; zatížení přímo nad
uložením se nepovažuje za smyk překladu v poli. Dodatečný tah spodní výztuže
od smyku ΔFtd = 0,5VEd cotθ je zahrnut. Konzervativní součet MEd/zM + ΔFtd
využívá nejvýše **{n(tension*100,1)} %** únosnosti tažených prutů.

**Oba překlady 200 × 250 mm s uvedenou výztuží vyhovují v mezním stavu
únosnosti na podélný ohyb, smyk a dodatečný tah od smyku.**

Největší reakce od uvedeného zatížení je **{n(reaction)} kN**. Konstrukční
detail musí zajistit její roznesení do zdiva, kotvení prutů a příčný přenos
v širší betonové hlavě; uložení 250 mm není samo o sobě kotevní délkou.
Tato část neuzavírá únosnost podporového styku se zahradní příčnou stěnou,
kompletní MSP ani požární odolnost. Požární požadavky stanovuje PBŘ.

Podklady: ČSN EN 1990; ČSN EN 1991-1-1; ČSN EN 1992-1-1,
čl. 6.1, 6.2.3, 8.2, 8.4 a 9.2; kladečský plán stropu nad 1.NP.
'''


def document(r):
    v = r['garage']
    groups = '\n'.join(f'| {label} | {n(value,3)} |' for label, value in r['g_groups'])
    labels = ['Plný pruh stěn; obě střešní síly uprostřed',
              'Horní zatížení do východního ostění okna',
              'Horní zatížení do západního ostění okna']
    # The different cases are independently conservative bounds; M and V
    # envelopes must not be presented as one concurrent set of reactions.
    rows = '\n'.join(
        f'| {label} | {n(c["MEd_kNm"])} | {n(c["VEd_kN"])} | {n(c["bending_utilisation"]*100,1)} % | {n(c["shear_utilisation"]*100,1)} % |'
        for label, c in zip(labels, v['cases']))
    m = max(c['MEd_kNm'] for c in v['cases'])
    shear = max(c['VEd_kN'] for c in v['cases'])
    z = v['lever_arm_mm']
    return f'''# Překlady

**RD Lažánky · SO 01 · D.2.2-05 · dokumentace pro povolení stavby**

Zpráva postupně zahrnuje překlad garážových vrat, překlad pod vaznicí
nad velkým otvorem mezi kuchyní a obývacím pokojem a překlady otvorů
šířky 1 675 mm v 1.NP. Pro všechny uvedené překlady obsahuje materiálovou
specifikaci a dílčí posouzení průřezové únosnosti.

## 1. Překlad nad garážovými vraty

### 1.1 Konstrukce a materiály

**Plný souvislý železobetonový průřez 200 × 460 mm**, beton **C25/30**,
výztuž **B500B: 3Ø20 dole, 2Ø16 nahoře, uzavřené třmínky Ø10 po 125 mm**.
Krytí vnějšího líce třmínků **35 mm**. Beton s největším zrnem kameniva
**16 mm**. Světlost vrat **2 275 mm**, uložení na obou koncích **250 mm**,
výpočtové rozpětí mezi středy uložení **2 525 mm**, celková délka **2 775 mm**.

Výška 460 mm zahrnuje 250 mm nad otvorem a 210 mm v úrovni stropního věnce.
Překlad a stropní věnec tvoří společně betonovaný a vyztužený nosník.
Po celé délce musí být zachován plný betonový průřez alespoň 200 × 460 mm;
žebra bednicích tvárnic nesmějí tuto účinnou šířku zmenšovat.
Příznivý účinek případného širšího betonu věnce se nezapočítává.

![Schéma překladu](<{TITLE} – garáž.svg>)

### 1.2 Zatížení

Nosníky MIAKO nad S.03 a pokojem 0.03 jsou rovnoběžné s uliční stěnou.
Neuvažuje se jejich celá koncová reakce do překladu; konzervativně se přidává
okrajový pás šířky 0,50 m z každého stropu včetně podlah a omítek.
Užitné zatížení je 3,00 kN/m², tedy celkem qk = **{n(r['q_line_kN_m'])} kN/m**.

Zdivo 1.NP se ponechává bez odečtu okna a horní štít jako obdélník výšky
{n(r['upper_height_m'],3)} m bez odečtu otvorů a střešního sklonu.
Objemové tíhy: VPC 1.NP / 2.NP 20 / 18 kN/m³, vyplněné bednění 24 kN/m³,
železobeton 25 kN/m³. Věnce a plné pruhy zdiva jsou sčítány konzervativně.

| Stálé zatížení před přerozdělením koncových přesahů | gk [kN/m] |
|---|---:|
{groups}

Tíha koncových přesahů je přesunuta do rozpětí násobkem 2,775 / 2,525.
Pro první zatěžovací případ vychází gk = **{n(r['g_line_kN_m'],3)} kN/m**,
qEd = 1,35gk + 1,50qk = **{n(r['qd_line_kN_m'],3)} kN/m**.

### 1.3 Střešní reakce a zatěžovací případy

Krov: vrstvy 150 kg/m² skutečné šikmé plochy, navíc tíha nosného dřeva,
sníh 1,50 kN/m² vodorovného průmětu; 64 vzorů sněhu a obě varianty
příčného uložení krokví. Nejvyšší návrhová reakce na štítech každé vaznice
je 30,505 kN. Obě nezávislá maxima se konzervativně přiřadí tomuto jedinému
překladu: **PEd = 2 × 30,505 = {n(r['roof_design_bound_kN'])} kN**.
Tato síla již zahrnuje součinitele zatížení a znovu se nenásobí.

První případ umísťuje obě střešní síly do středu rozpětí a ponechává plné
stěny jako rovnoměrné zatížení. Dva další případy připisují celé zatížení
horního štítu a obě střešní síly postupně jednomu z ostění okna pokoje 0.03,
v osách X = 1,370 / 3,120 m. Tím se prověří i soustředění sil nad vraty.
Jde o samostatné horní odhady; jejich maxima se mezi sebou nesčítají.

### 1.4 Průřezová únosnost

Podle ČSN EN 1992-1-1: γc = 1,50, γs = 1,15 a konzervativně αcc = 0,85.
**fcd = 14,17 MPa**, **fyd = 434,78 MPa**. Uložení je prosté, bez příznivého
vetknutí a bez redistribuce momentů.

Tažená výztuž As = **{n(v['As_mm2'],1)} mm²**, horní výztuž As′ =
**{n(v['Asp_mm2'],1)} mm²**. Účinná výška d = 460 − 35 − 10 − 20/2 =
**{n(v['d_mm'],0)} mm**, d′ = **{n(v['dp_mm'],0)} mm**.
V dolní řadě jsou 25 mm světlé mezery; pro kamenivo 16 mm je minimální
mezera max(20; 16 + 5; 20) = 21 mm, takže výztuž se do průřezu vejde.

Ohyb se počítá kompatibilitou přetvoření s účinným obdélníkovým tlakovým
blokem 0,8x a s tlačenou horní výztuží; z její síly se odečítá vytlačený
tlačený beton. Pro εcu = 3,5 ‰ vychází **x = {n(v['x_mm'])} mm**,
x/d = **{n(v['x_over_d'],3)}** a tažené pruty dosahují meze kluzu.
Výsledné rameno vnitřních sil zM = **{n(z)} mm**:

**MRd = As fyd zM = {n(v['MRd_kNm'])} kNm**.

Smyk: dvě účinné větve třmínku Ø10, Asw = 157,08 mm², s = 125 mm;
zV = 0,9d = 364,5 mm, θ = 45° a cotθ = 1:

**VRd,s = (Asw/s) zV fyd cotθ = {n(v['VRds_kN'])} kN**.

Tlaková diagonála: ν1 = 0,6(1 − fck/250) = 0,54;
**VRd,max = b zV ν1 fcd / (cotθ + tanθ) = {n(v['VRdmax_kN'])} kN**.
Rozhoduje **VRd = {n(v['VRd_kN'])} kN**. Poskytnutá smyková výztuž
Asw/s = 1,257 mm²/mm překračuje minimum 0,160 mm²/mm;
rozteč 125 mm je menší než 0,75d = 303,75 mm.

### 1.5 Výsledky

| Zatěžovací případ | MEd [kNm] | VEd [kN] | Ohyb | Smyk |
|---|---:|---:|---:|---:|
{rows}

Největší moment a smyk nejsou ze stejného případu:
**MEd,max = {n(m)} kNm**, **VEd,max = {n(shear)} kN**.
Ve smykovém modelu je zahrnut i dodatečný tah spodní výztuže
ΔFtd = 0,5VEd cotθ. Konzervativní součet MEd/zM + ΔFtd je pro každý
případ nejvýše **{n(v['tension_screen_utilisation']*100,1)} %** únosnosti tažených prutů.

**Průřez 200 × 460 mm s uvedenou výztuží vyhovuje v mezním stavu únosnosti
na ohyb a smyk, včetně dodatečného tahu od smyku.** Reakce do podpor
dosahuje nejvýše **{n(shear)} kN**; jde o vstup pro návrh podporové oblasti.

Uložení 250 mm není samo o sobě kotevní délkou hlavních prutů. Kotvení,
roznos do vyplněného bednění a společné vyztužení věnce musí odpovídat
uvedeným silám. Tato část ověřuje průřezovou únosnost při běžné teplotě;
neobsahuje ověření trhlin, dlouhodobého průhybu, kotevních a podporových
oblastí ani požární odolnosti. Požární požadavky stanovuje PBŘ.

Podklady: ČSN EN 1990, ČSN EN 1991-1-1 a ČSN EN 1991-1-3;
ČSN EN 1992-1-1, čl. 6.1, 6.2.3, 8.2, 8.4 a 9.2;
D.2.2-03 Krov – základní posouzení.

{purlin_document(r['purlin'])}

{ground_document(r['ground'])}
'''


def publish():
    r = load()
    out = ROOT/'build/house2/lintel_report'
    out.mkdir(parents=True, exist_ok=True)
    (out/'results.json').write_text(json.dumps(r, indent=2)+'\n')
    src = FOLDER/'src'
    src.mkdir(parents=True, exist_ok=True)
    (src/(TITLE+' – garáž.svg')).write_text(schematic())
    source = src/(TITLE+'.md')
    source.write_text(document(r))
    (ROOT/'lintel_report_sources.md').write_text('''# Překlady – regenerace a výpočtové podklady

15. 12. 2026. Interní soubor mimo vydávaný balík.

Zpráva D.2.2-05 obsahuje garáž, plný souvislý průřez 200 ×460 mm,
překlad pod vaznicí 200 ×500 mm a oba otvory 1675 mm v 1.NP, plné ŽB
200 ×250 mm. Model domu se tímto úkolem nemění.

Generování zdrojů a PDF: `.venv-pdf/bin/python lintel_report.py`.
Samotný export po ruční editaci Markdownu bez jeho přepsání:
`.venv-pdf/bin/python lintel_report.py --render-only`.
Oba příkazy zpracují pouze tento dokument.

Sekce a bodové účinky se levně přepočítají z ověřené cache pomocí
`garage_rc_lintel_check.calculate(width=200)`, bez nového řešení krovu nebo
IFC. Přízemní překlady se levně přepočítají z aktuálního IFC pomocí
`ground_rc_lintel_check.calculate()`, včetně skutečných roztečí a délek
nosníků. Výsledky a kontrolní součty jsou v `build/house2/lintel_report/results.json`.
Překlad pod vaznicí se přepočítá pomocí `purlin_rc_lintel_check.calculate()`;
prostorové rezervy načítá z aktuální triangulace IFC a kontroluje kolize
s krokvemi a ostatními nosnými prvky krovu.
Podrobné původní zatížení a nezávislá kontrola reakcí/momentů PyNite jsou v
`garage_lintel_heb_check.py` a `build/house2/garage_lintel_heb_check/results.json`.

Stálé zatížení obsahuje záměrné dvojí započtení některých objemů plných stěn
a věnců. Zátěž obou štítů a obou nezávislých maxim vaznic se připisuje jedinému
překladu. Nejde o tvrzení, že jde o skutečnou současnou sadu sil.
Do jednotlivých ostění okna jsou alternativně přesunuta všechna horní
zatížení. Žádné příznivé klenbové nebo prostorové roznášení se neuplatňuje.

Šířka je plných souvislých 200 mm, ne objemový průměr dutin bednění.
Tvarová zúžení u příčných žeber bloků nejsou zahrnuta; podmínka plného
průřezu je proto přímo ve zprávě. Nosník se integruje do 210mm věnce.

Rebar detail: 3Ø20 +2Ø16, Ø10/125, cnom=35 mm. Spodní mezery25 mm,
Dmax=16 mm (vůči dřívějšímu hornímu limitu20 mm je zvoleno menší kamenivo
pro rezervu při ukládání). Není to nová fyzická geometrie ani prováděcí výkaz.

Přízemní překlady: 200 ×250 mm, C25/30, 2Ø16 +2Ø12, Ø8/100,
cnom=35 mm, uložení250 mm, celková délka2175 mm. Betonová hlava zachová
300mm podporu MIAKO; její příznivá podélná únosnost se nepočítá.
Podrobnosti v `ground_rc_lintel_check.md` a `.py`.
Orientační popraskané průhyby a trhliny zůstávají v interním podkladu;
ve zprávě se netvrdí úplné posouzení MSP.

Překlad pod vaznicí: 200 ×500 mm, C25/30, 3Ø20 +2Ø16, Ø8/100,
cnom=35 mm, uložení250 mm, celková délka3125 mm. Předepsaných100 kN
je již návrhová síla, další1,35 se použije pouze na přidané tíhy.
Ohyb47,7 %, smyk38,7 %, tah včetně smyku55,9 %. Pod šikminou se vejde
do stávajícího zdiva s nejmenší rezervou162,89 mm; otvor zůstává2170 mm
nad hotovou podlahou před povrchovou úpravou. Podrobnosti a nezávislé
kontroly v `purlin_rc_lintel_check.md` a `.py`.
Únosnost Porfixu, roznášecí oblasti a kotvení nejsou tímto průřezem uzavřeny.

Rozsah: MSÚ průřezu v ohybu, smyku a dodatečném tahu. MSP, zakotvení,
uložení, konstrukční návaznost na věnec a požární odolnost jsou výslovně
odděleny od dílčího vyhovujícího závěru. Neměnit jej na souhrnné vyhovění.

Zdroje:
- [EC2, kap.6 a8](https://www.betonvecimento.com/wp-content/uploads/2015/04/eurocode-2-part-1-1-general-rules-building-2004.pdf).
- [EC2 – rozteče a kamenivo](https://www.eurocodes.fi/wp-content/uploads/1992/sahkoinen1992/Guide_EC2_EN.pdf).
- Podrobnosti předchozích kontrol: `garage_rc_lintel_200mm.md`,
  `garage_rc_lintel_check.md`, `garage_lintel_heb_check.md`.

Číselné kontroly: shoda s již ověřeným 200mm průřezem, 942,48 mm² spodní
výztuže, 402,12 mm² horní výztuže, rovnováha obdélníkového bloku a tlačené
oceli, ukončený ohybový diagram nosníku, skupinový součet liniových tíh.
''')
    return source


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--render-only', action='store_true')
    args = parser.parse_args()
    source = FOLDER/'src'/(TITLE+'.md') if args.render_only else publish()
    target = FOLDER/(TITLE+'.pdf')
    markdown_to_pdf(source, target, margin=16, extra_css=CSS)
    print(target)


if __name__ == '__main__':
    main()
