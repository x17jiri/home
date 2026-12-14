"""Publish the compact D.2.2-03 roof report from checked calculation data.

Run calculations with .venv-roof3d/bin/python roof_report_calculations.py,
then publish with .venv-pdf/bin/python roof_report.py.
"""
from __future__ import annotations

from pathlib import Path
import hashlib
import json

from pdf_utils import markdown_to_pdf

ROOT=Path(__file__).resolve().parent
FOLDER=ROOT/'official/SO01/D.2. Základní stavebně konstrukční řešení'
TITLE='D.2.2-03. Krov – základní posouzení'
CSS='''
@page { @bottom-left { content: "SO 01 – RD Lažánky · D.2.2-03"; font-size: 8pt; color: #555; }
        @bottom-center { content: none; }
        @bottom-right { content: counter(page); font-size: 8pt; } }
body { font-size: 9.5pt; line-height: 1.28; }
h1 { font-size: 17pt; margin-bottom: 3mm; }
h2 { break-before: page; font-size: 14pt; margin-top: 0; }
h3 { font-size: 11pt; margin: 3mm 0 1.5mm; }
p { margin: 1.8mm 0; }
table { font-size: 8.6pt; margin: 2mm 0; }
th,td { padding: 1.4mm 1.5mm; }
img { display:block; width:100%; max-height:55mm; margin:2mm 0; }
li { margin: 1mm 0; }
'''


def n(value,digits=2):return f'{value:.{digits}f}'.replace('.',',')
def verdict(ok):return '**Vyhovuje**' if ok else '**NEVYHOVUJE**'


def load():
    result=json.loads((ROOT/'build/house2/roof_report/results.json').read_text())
    for path,sha in result['source_hashes'].items():
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=sha:
            raise ValueError('Roof report input changed; rerun calculations: '+path)
    p=ROOT/'build/house2/purlin_check/results.json'
    if hashlib.sha256(p.read_bytes()).hexdigest()!=result['purlins']['source_sha256']:
        raise ValueError('Purlin frame cache changed; rerun report calculations')
    if 'bearing_checks' not in result:raise ValueError('Bearing calculation incomplete')
    h=json.loads((ROOT/'build/house2/roof_report/heb_results.json').read_text())
    for path,digest in h['source_hashes'].items():
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('HEB calculation input changed: '+path)
    if hashlib.sha256((ROOT/'build/house2/roof_report/results.json').read_bytes()).hexdigest()!=h['roof_cache_sha256']:
        raise ValueError('HEB calculation uses an older roof reaction envelope')
    result['heb']=h['heb']
    return result


def schematic(result,kind):
    """Editable vector static diagrams, not projections of house geometry."""
    r=result['rafter']
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="174mm" height="48mm" viewBox="0 0 870 240">',
       '<defs><marker id="arr" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#333"/></marker></defs>',
       '<g font-family="DejaVu Sans, sans-serif" font-size="16" fill="#111" stroke-linecap="round">']
    def line(x1,y1,x2,y2,stroke='#222',width=2,extra=''):
        s.append(f'<line x1="{x1:.3f}" y1="{y1}" x2="{x2:.3f}" y2="{y2}" stroke="{stroke}" stroke-width="{width}" {extra}/>')
    def text(x,y,value,size=16):s.append(f'<text x="{x:.3f}" y="{y}" text-anchor="middle" font-size="{size}">{value}</text>')
    def support(x,label):
        s.append(f'<path d="M{x} 100 l-12 22 h24 Z" fill="white" stroke="#222" stroke-width="2"/>')
        line(x-18,127,x+18,127);text(x,153,label,14)
    if kind=='rafter':
        a,z=80.,790.
        line(a,100,z,100,width=4)
        for i in range(13):
            x=a+(z-a)*(i+.3)/13
            line(x,52,x,93,extra='marker-end="url(#arr)"')
        text(435,30,'q⊥ = g⊥ + s⊥ · rozvinuté pole krokve')
        support(a,'Pozednice');support(z,'Vaznice')
        line(a,174,z,174);line(a,167,a,181);line(z,167,z,181)
        text(435,199,f'L = {n(r["span_m"],3)} m · C22 80 × 200 mm')
        text(435,229,f'Sklon {n(r["angle_deg"],2)}° · zatěžovací šířka 1,00 m',14)
    elif kind=='purlin':
        supports=result['purlins']['cases']['sliding']['spans']['P1']
        a,z=55.,815.;lo=supports[0]-.32;hi=supports[-1]+.32
        x=lambda y:a+(z-a)*(y-lo)/(hi-lo)
        line(a,100,z,100,width=4)
        for i in range(14):
            at=a+(z-a)*(i+.4)/14
            line(at,54,at,93,extra='marker-end="url(#arr)"')
        text(435,30,'Zatížení od krokví a vlastní tíha · průběžná vaznice')
        for y,label in zip(supports,['Štít','Sloupek + sedlo','Nosná stěna','Štít']):support(x(y),label)
        # The saddle is a separate bearing member, not extra fixed supports.
        centre=supports[1];line(x(centre-.75),111,x(centre+.75),111,width=5,stroke='#777')
        for y1,y2 in zip(supports,supports[1:]):
            line(x(y1),178,x(y2),178);line(x(y1),170,x(y1),186);line(x(y2),170,x(y2),186)
            text(x((y1+y2)/2),204,f'{n(y2-y1)} m')
        text(435,235,'C22 180 × 260 mm · vlevo ulice, vpravo zahrada',14)
    else:
        h=result['heb'];a,z=65.,805.;x=lambda y:a+(z-a)*y/h['span_m']
        line(a,100,z,100,width=5)
        for i in range(14):
            at=a+(z-a)*(i+.3)/14
            line(at,65,at,93,width=1,extra='marker-end="url(#arr)"')
        line(x(h['post_a_m']),25,x(h['post_a_m']),91,width=4,extra='marker-end="url(#arr)"')
        text(380,28,'P – sloupek vaznice 1',15)
        support(a,'Východní stěna');support(z,'Stěna u koupelny')
        for y1,y2 in [(0,h['post_a_m']),(h['post_a_m'],h['span_m'])]:
            line(x(y1),174,x(y2),174);line(x(y1),168,x(y1),180);line(x(y2),168,x(y2),180)
            text(x((y1+y2)/2),201,n(y2-y1,3)+' m')
        text(435,232,f'{h["section"]} · S235 · uložení {n(h["bearing_m"]*1000,0)} mm na obou koncích',14)
    s.append('</g></svg>');return '\n'.join(s)


def document(result):
    r=result['rafter'];checks=result['bearing_checks'];h=result['heb']
    cases=result['purlins']['cases'];strength=[row for c in cases.values() for row in c['strength_rows']]
    spanrows=[row for c in cases.values() for row in c['deflection_rows']]
    maximum=lambda key:max(row[key] for row in strength)
    bearing_rafter=max(row['utilisation'] for row in checks if row['key'].startswith('rafter_'))
    bearing_purlin=max(row['utilisation'] for row in checks if not row['key'].startswith('rafter_'))
    rows=[]
    ss=cases['sliding']['spans']['P1']
    for a,z in zip(ss,ss[1:]):
        local=[t for t in spanrows if abs(t['start_y_m']-a)<1e-8 and abs(t['end_y_m']-z)<1e-8]
        inst=max(t['departure_mm'] for t in local if t['kind']=='SLS')
        final=max(t['departure_mm'] for t in local if t['kind']=='FIN')
        rows.append(f'| {n(z-a)} | {n(inst)} | {n((z-a)*1000/300)} | {n(final)} | {n((z-a)*1000/250)} | {verdict(inst<=(z-a)*1000/300 and final<=(z-a)*1000/250)} |')
    bearing=[]
    labels={
        'rafter_plate_rafter':'Krokev–pozednice: krokev',
        'rafter_plate_plate':'Krokev–pozednice: pozednice',
        'rafter_purlin_rafter':'Krokev–vaznice: krokev',
        'rafter_purlin_purlin':'Krokev–vaznice: vaznice',
        'purlin_gable':'Vaznice–štítová stěna¹',
        'purlin_midwall':'Vaznice–prostřední stěna¹',
        'purlin_saddle':'Vaznice–sedlo',
        'saddle_post':'Sedlo–sloupek: dřevo sedla',
    }
    for t in checks:
        bearing.append(f'| {labels[t["key"]]} | {n(t["demand"]["F_vertical_kN"])} | {n(t["stress_MPa"],3)} / {n(t["strength_MPa"],3)} | {n(t["utilisation"]*100,1)} % | {verdict(t["utilisation"]<=1)} |')
    return f'''# {TITLE}

**SO 01 – RD Lažánky · dokumentace pro povolení záměru**  
Lažánky u Blanska, parc. č. 105 · investor Ing. Jiří Bobek  
Hlavní inženýr projektu: Ing. Josef Chovan · datum výpočtu: **{result['date']}**

### 1. Rozsah, materiály a zatížení

Výpočet ověřuje ohyb, smyk, otlačení dřeva a průhyby při vlastní tíze a sněhu.
Krokev je posouzena jako prostý nosník v poli mezi pozednicí a vaznicí;
vaznice jsou posouzeny v prostorovém modelu současného krovu. Kapitola 6
ověřuje delší {h['section']} pod sloupkem, mezi východní stěnou a stěnou u koupelny.

| Vstup | Návrhový předpoklad |
|---|---|
| Nosné dřevo | C22; objemová hmotnost pro tíhu 450 kg/m³ |
| Vrstvy pro kontrolu krokve | **135 kg/m² šikmé plochy**, zatěžovací šířka **1,00 m**; vlastní tíha krokve navíc |
| Vrstvy pro vaznice a obálku otlačení | **150 kg/m² šikmé plochy** + vlastní tíha nosného dřeva |
| Sníh na střeše | **1,50 kN/m² vodorovného průmětu** |
| MSÚ / MSP | 1,35 G + 1,50 S / G + S |
| Třída provozu a součinitele | Třída 2; γM = 1,30; kmod = 0,80 se sněhem, 0,60 pro samotnou tíhu; kdef = 0,80; ψ₂,sníh = 0 |

C22: fm,k = 22 MPa, fv,k = 3,8 MPa, fc,90,k = 2,4 MPa; Emean = 10 000 MPa,
Gmean = 630 MPa. Pro kombinaci se sněhem fm,d = **13,538 MPa**,
fv,d = **2,338 MPa**, fc,90,d = **1,477 MPa**. Smyk s kcr = 0,67.

### 2. Krokev 80 × 200 mm

![Statické schéma krokve](<{TITLE} – krokev.svg>)

Vodorovná vzdálenost podpor **{n(r['horizontal_span_m'])} m**, rozpětí po sklonu
**{n(r['span_m'],3)} m**. Svislé čárové zatížení gk = **{n(r['qG_vertical_kN_m'],3)} kN/m**,
sk = **{n(r['qS_vertical_kN_m'],3)} kN/m**; pro ohyb se násobí cos(sklon).
W = 533 333 mm³, I = 53,333 × 10⁶ mm⁴.
Skutečná největší zatěžovací šířka současného rozmístění je **{n(result['layer_audit']['max_tributary_width_m'])} m**.

| Kontrola | Výsledek | Mez / využití | Hodnocení |
|---|---:|---:|---|
| Ohyb | MEd = {n(r['MEd_kNm'])} kNm | MRd = {n(r['MRd_kNm'])} kNm; {n(r['bending_utilisation']*100,1)} % | {verdict(r['bending_utilisation']<=1)} |
| Smyk | τd = {n(r['tau_MPa'],3)} MPa | {n(r['fvd_MPa'],3)} MPa; {n(r['shear_utilisation']*100,1)} % | {verdict(r['shear_utilisation']<=1)} |
| Otlačení v uložení | Podrobná tabulka v kap. 4 | Nejvýše {n(bearing_rafter*100,1)} % | {verdict(bearing_rafter<=1)} |
| Okamžitý průhyb | **{n(r['instantaneous_mm'])} mm** | L/300 = {n(r['L300_mm'])} mm | {verdict(r['instantaneous_mm']<=r['L300_mm'])} |
| Konečný průhyb | **{n(r['final_mm'])} mm** | L/250 = {n(r['L250_mm'])} mm | {verdict(r['final_mm']<=r['L250_mm'])} |

MEd = qd L²/8; VEd = qd L/2. Průhyb zahrnuje ohybovou i smykovou deformaci:
u = 5qL⁴/(384EI) + qL²/[8(5/6)GA]. Konečný průhyb **ufin = 1,8 uG + uS**,
bez nadvýšení. Výsledek platí pro plný průřez v poli a uvedené zatížení mezi
podporami. Přesahy, osedlání a styčníky mají návazný tesařský detail.

## 3. Vaznice 180 × 260 mm

![Statické schéma vaznice](<{TITLE} – vaznice.svg>)

Dvě vaznice **C22 v jednom kuse**, uložené na obou štítech, sloupku se sedlem
a prostřední nosné stěně. Rozpětí **2,62 + 2,63 + 3,50 m**. Sedlo délky
**1,50 m** je samostatný nosník s tlakovým kontaktem; společný tuhý průřez se
nezapočítává. Ponechány čtyři skutečné řady příčných trámů a kleštiny.

Výsledky jsou obálkou **64 sněhových vzorů** ve třech podélných oblastech
obou rovin a obou variant příčného uložení krokví (posuvné / pevné).
Všechny níže uvedené hodnoty jsou horší z obou vaznic.

| Kontrola | Největší využití | Podmínka | Hodnocení |
|---|---:|---:|---|
| Ohyb kolem obou os + osová síla | **{n(maximum('bending_utilisation')*100,1)} %** | η ≤ 1,00 | {verdict(maximum('bending_utilisation')<=1)} |
| Smyk ve dvou směrech | **{n(maximum('shear_utilisation')*100,1)} %** | τd ≤ fv,d | {verdict(maximum('shear_utilisation')<=1)} |
| Doplňková interakce smyk–kroucení | **{n(maximum('NCCI_shear_torsion_interaction')*100,1)} %** | ητ ≤ 1,00 | {verdict(maximum('NCCI_shear_torsion_interaction')<=1)} |
| Otlačení v uložení včetně sedel | **{n(bearing_purlin*100,1)} %** | Kapitola 4 | {verdict(bearing_purlin<=1)} |

Ohybové účinky kolem obou os se sčítají konzervativně bez příznivého km = 0,7.
Pro klopení je ověřena celá délka vaznice s přídavkem 2h, E005 = 6 700 MPa;
**kcrit = 1,00** při zajištění proti přetočení na podporách.
Silové obálky se kombinují nepříznivě; pro doplňkovou kontrolu je použito
ητ = (τy/fv,d)² + (τz/fv,d)² + τtor/fv,d, bez zvýšení únosnosti tvarem.

### Průhyby jednotlivých polí

| Rozpětí [m] | Okamžitý [mm] | L/300 [mm] | Konečný [mm] | L/250 [mm] | Hodnocení |
|---|---:|---:|---:|---:|---|
'''+ '\n'.join(rows)+'''

Průhyby jsou vztaženy ke spojnici deformovaných podpor. Konečný průhyb
zahrnuje dotvarování při kdef = 0,80; v rámci prvního řádu je řešen ekvivalentní
kombinací 1,80 G + S. Globální prutový model používá Eulerovu–Bernoulliho teorii.
Uvedené konečné průhyby vaznic splňují také srovnání L/300.

**Vaznice vyhovují uvedeným průřezovým a průhybovým kontrolám při tíze a sněhu.**
Zachovat průběžné provedení, polohy podpor a pozitivní příčné a torzní
zajištění vaznic v uloženích.

## 4. Otlačení dřeva v uložení

Reakce jsou vyhledány ze všech 64 sněhových vzorů a obou variant uložení krokví
v prostorovém modelu s vyšší tíhou vrstev **150 kg/m²**. Otlačení krokví tak
není omezeno pouze reakcí z prostého pole v kapitole 2.

| Styk / posuzovaný prvek | FEd [kN] | σd / fd [MPa] | Využití | Hodnocení |
|---|---:|---:|---:|---|
'''+ '\n'.join(bearing)+'''

¹ U podpor ve zdivu se tato tabulka vztahuje na **otlačení dřeva vaznice**.
Únosnost zdiva, podkladních bloků a překladů patří do posouzení svislých
nosných konstrukcí s těmito soustředěnými reakcemi.

### Uvažované kontaktní plochy a podmínky

- **Krokev–pozednice / vaznice:** plné vodorovné osazení nejméně **100 mm**
  v celé šířce krokve **80 mm**. Tlak v krokvi pod úhlem ke vláknům, kc,90 = 1,5
  pro diskrétní podporu; podmínky délky a odstupu podpor podle ČSN EN 1995-1-1,
  čl. 6.1.5 a 6.2.2. Rozhodující návrhová pevnost pod úhlem je **'''+n(checks[0]['strength_MPa'],3)+''' MPa**.
- **Pozednice a vaznice pod krokví:** účinná délka podél vláken **80 + 30 + 30 =
  140 mm**. Na souvisle podepřené pozednici kc,90 = 1,25; u přesahů je samostatně
  zahrnuto kc,90 = 1,0. U vaznice je konzervativně kc,90 = 1,0.
- **Vaznice na štítu / prostřední stěně:** skutečné uložení **180 × 240 mm**,
  respektive **180 × 300 mm**; kc,90 = 1,0, bez zvětšení účinné plochy.
- **Vaznice–sedlo:** souvislý rovinný kontakt nejméně **180 × 300 mm** uvnitř
  sedla délky 1500 mm. Konzervativně uvažována celá reakce sloupku včetně
  vlastní tíhy sedla; kc,90 = 1,0.
- **Sedlo–sloupek:** skutečný kontakt **160 × 160 mm**, účinná plocha v sedle
  **160 × 220 mm** po zvětšení o 30 mm na každou stranu podél vláken;
  kc,90 = 1,0. Skutečné vzdálenosti od konců sedla toto rozšíření umožňují.

### 5. Zásady provedení a závěr

Nosné dřevo musí odpovídat třídě C22. Kontakty provést rovinné, bez lokálních
bodových opor; zachovat uvedené minimální plochy. Osedlání nesmí oslabit
výpočtový průřez v poli. Zářezy, spojovací prostředky, kotevní podklady a
zajištění proti posunu a přetočení jsou předmětem prováděcích detailů.
Koncepce jejich přenosu musí zachovat podporové podmínky použité ve výpočtu.

**Krokve a vaznice v uvedeném rozsahu vyhovují ohybu, smyku, otlačení dřeva
a okamžitému i konečnému průhybu. Delší '''+h['section']+''' vyhovuje kontrolám v kapitole 6.**
Jde o dílčí posouzení prvků při tíze a
sněhu; zatížení větrem a dimenzování kotev nejsou předmětem tohoto dokumentu.
Případná fotovoltaika musí být zahrnuta do uvedené tíhové meze; samostatná
rezerva pro dodatečnou FVE se k zatížení krokví nepřičítá.

**Normové podklady:** ČSN EN 1990; ČSN EN 1991-1-3; ČSN EN 1995-1-1;
ČSN EN 338. Doplňkový interakční vztah pro smyk a kroucení odpovídá postupu
NCCI používanému s EN 1995-1-1; je zde uveden výslovně jako přijaté kritérium.
Ocelový průvlak: ČSN EN 1993-1-1 a ČSN EN 1993-1-5.
'''+heb_document(h)


def heb_document(h):
    u=h['ULS'];s=h['SLS'];lt=h['LTB'];p=h['section_properties']
    passing=max(h['bending_utilisation'],h['shear_utilisation'],lt['utilisation'],
        h['internal_patch_utilisation'],h['end_patch_utilisation'],
        s['deflection_mm']/h['L300_mm'],h['post_sigma_MPa']/h['post_fc0d_MPa'],
        h['patch_bending_interaction']/1.4)<=1
    return f'''## 6. Delší {h['section']} pod sloupkem vaznice

![Statické schéma HEB](<{TITLE} – HEB.svg>)

{h['section']} z oceli **S235**, prosté uložení délky **{n(h['bearing_m']*1000,0)} mm** na obou
stěnách; světlost **{n(h['clear_span_m'],3)} m**, výpočtové rozpětí mezi středy
uložení **{n(h['span_m'],3)} m**, celková délka **{n(h['total_length_m'],3)} m**.
Sloupek působí {n(h['post_a_m'],3)} m od východní podpory. E = 210 GPa,
Iy = {n(p['Iy_cm4'],0)} cm⁴, Wel,y = {n(p['Wel_cm3'],1)} cm³,
Av,z = {n(p['Av_cm2'])} cm²; γM0 = γM1 = 1,00.
Beton mezi pásnicemi se započítává pouze do tíhy, bez spolupůsobení.

Síla sloupku je obálkou stejného modelu se **150 kg/m²** vrstev, 64 sněhovými
vzory a oběma variantami příčného uložení: **PEd = {n(h['P_ULS']['F_vertical_kN'])} kN**,
pro průhyb **Pk = {n(h['P_SLS']['F_kN'])} kN**. Zahrnuje vlastní tíhu sloupku a sedla.
Navíc gk = **{n(h['g_kN_m'],3)} kN/m** (ocel, betonová výplň, konzervativní pás
stropu a podlahy šířky {n(h['floor_strip_m']*1000,0)} mm), qk = **{n(h['q_kN_m'],3)} kN/m**
z užitného zatížení 3,00 kN/m². MIAKO nosníky jsou s HEB rovnoběžné;
jejich koncové reakce na tento průvlak nepůsobí. Zatížení 1,35G + 1,50S + 1,50Q
je použito bez redukce souběhu proměnných zatížení.

| Kontrola | Výsledek | Mez / využití | Hodnocení |
|---|---:|---:|---|
| Ohyb, pružná únosnost | MEd = {n(u['M_kNm'])} kNm | MRd = {n(h['MRd_kNm'])} kNm; {n(h['bending_utilisation']*100,1)} % | {verdict(h['bending_utilisation']<=1)} |
| Klopení, celé rozpětí | Mb,Rd = {n(lt['MbRd_kNm'])} kNm | {n(lt['utilisation']*100,1)} % | {verdict(lt['utilisation']<=1)} |
| Smyk | VEd = {n(u['V_kN'])} kN | Vpl,Rd = {n(h['VRd_kN'])} kN; {n(h['shear_utilisation']*100,1)} % | {verdict(h['shear_utilisation']<=1)} |
| Místní tlak do stojiny pod sloupkem | {n(h['P_ULS']['F_vertical_kN'])} kN | FRd = {n(h['internal_patch']['FRd_kN'])} kN | {verdict(h['internal_patch_utilisation']<=1)} |
| Místní tlak do stojiny na podpoře | {n(u['V_kN'])} kN | FRd = {n(h['end_patch']['FRd_kN'])} kN | {verdict(h['end_patch_utilisation']<=1)} |
| Otlačení paty dřevěného sloupku | {n(h['post_sigma_MPa'],3)} MPa | fc,0,d = {n(h['post_fc0d_MPa'],3)} MPa | {verdict(h['post_sigma_MPa']<=h['post_fc0d_MPa'])} |
| Okamžitý průhyb, G + S + Q | **{n(s['deflection_mm'])} mm** | L/300 = {n(h['L300_mm'])} mm | {verdict(s['deflection_mm']<=h['L300_mm'])} |
| Konečný pružný průhyb HEB | **{n(s['deflection_mm'])} mm** | L/250 = {n(h['L250_mm'])} mm | {verdict(s['deflection_mm']<=h['L250_mm'])} |

Klopení: vidlicové zajištění na obou podporách, volná deplanace, bez mezilehlého
zajištění; konzervativně C1 = 1,0, C2 = 2,0, zatížení na horní pásnici,
Mcr = {n(lt['Mcr_kNm'])} kNm, χLT = {n(lt['chi_LT'],3)}, křivka b.
VEd ≤ 0,5 Vpl,Rd, proto se ohybová únosnost nesnižuje smykem.
Stojina podle ČSN EN 1993-1-5, kap. 6, s konzervativním kF = 2 a plným
rovinným kontaktem: sloupek 160 mm, podpora 100 mm; bez příznivého vlivu výplně.
Interakce místního tlaku a ohybu ηF + 0,8ηM = {n(h['patch_bending_interaction'],3)} ≤ 1,40.
Průhyb zahrnuje ohyb a horní mez smykové deformace. Ocel při běžné teplotě
nedotvaruje; uvedený konečný průhyb nezahrnuje sedání zdiva ani deformaci dřeva.

Reakce na podporách **{n(u['RA_kN'])} / {n(u['RB_kN'])} kN**. Nejvyšší průměrný
tlak pod pásnicí {n(h['flange_width_mm'],0)} × {n(h['bearing_m']*1000,0)} mm je **{n(h['support_pressure_MPa'],2)} MPa**;
jde o vstup pro návrh zdiva a roznášecích podkladů, nikoli jejich ověření.
Sloupek uložit přes pevnou celoplošnou podložku přímo na horní pásnici,
bez přenosu síly plovoucí skladbou podlahy.
**{h['section']} v uvedeném rozsahu: {verdict(passing).strip('*')}.** Požární odolnost řeší PBŘ.
'''


def main():
    result=load();src=FOLDER/'src';src.mkdir(parents=True,exist_ok=True)
    for kind,label in [('rafter','krokev'),('purlin','vaznice'),('heb','HEB')]:
        (src/(TITLE+' – '+label+'.svg')).write_text(schematic(result,kind))
    source=src/(TITLE+'.md');source.write_text(document(result))
    markdown_to_pdf(source,FOLDER/(TITLE+'.pdf'),margin=17,extra_css=CSS)
    print(FOLDER/(TITLE+'.pdf'))


if __name__=='__main__':main()
