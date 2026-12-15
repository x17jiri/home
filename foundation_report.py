"""Publish governing-metre weights, footing pressure and verdict in D.2.2-01.

Run with .venv-pdf/bin/python foundation_report.py. Reuses validated fixed-roof
loads and publishes the main report plus its detailed D.2.2-02 appendix.
"""
from __future__ import annotations

from collections import OrderedDict
import csv
import hashlib
import json
from pathlib import Path

from pdf_utils import markdown_to_pdf
from foundation_reinforcement import REPORT_TEXT as FOOTING_REINFORCEMENT_TEXT

ROOT = Path(__file__).resolve().parent
FOLDER = ROOT / 'official/SO01/D.2. Základní stavebně konstrukční řešení'
TITLE = 'D.2.2-01. Základy – zatížení a předběžné posouzení'
LABELS = {
    'east': 'Východní obvodová stěna',
    'west': 'Západní obvodová stěna',
    'front': 'Uliční obvodová stěna',
    'back': 'Zahradní obvodová stěna',
    's03_s04': 'Stěna S.03–S.04',
    's04_s05': 'Stěna S.04–S.05',
    'garden_rooms': 'Příčná stěna zahradních pokojů',
    's01_s02': 'Stěna S.01–S.02',
    'chimney': 'Patka komína',
}
RDT = 150.
WEIGHT_TABLE_CSS = """
h3 { break-before: page; }
h3:first-of-type, h3:nth-of-type(2) { break-before: auto; }
h2:nth-of-type(4) { break-before: page; }
table:has(th:nth-child(4)):not(:has(th:nth-child(5))) {
    table-layout: fixed; font-size: 9pt; line-height: 1.25;
}
table:has(th:nth-child(4)):not(:has(th:nth-child(5))) th,
table:has(th:nth-child(4)):not(:has(th:nth-child(5))) td { padding: 1mm 1.2mm; }
table:has(th:nth-child(4)):not(:has(th:nth-child(5))) th:nth-child(1) { width: 52%; }
table:has(th:nth-child(4)):not(:has(th:nth-child(5))) th:nth-child(2) { width: 6%; white-space: nowrap; }
table:has(th:nth-child(4)):not(:has(th:nth-child(5))) th:nth-child(3) { width: 24%; }
table:has(th:nth-child(4)):not(:has(th:nth-child(5))) th:nth-child(4) { width: 18%; }
table:has(th:nth-child(4)):not(:has(th:nth-child(5))) td:nth-child(n+2) { white-space: nowrap; }
"""


def number(value, digits=1):
    return f'{value:.{digits}f}'.replace('.', ',')


def load_report_data():
    # Local import: calculation modules use the constants above.
    from foundation_segments import load_cached
    actual = load_cached()
    source = ROOT / 'build/house2/foundation_fixed_roof/results.json'
    fixed = json.loads(source.read_text())
    for name, digest in fixed['baseline_source_hashes'].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Fixed-roof input changed; run foundation_fixed_roof.py: ' + name)
    if hashlib.sha256((ROOT / 'foundation_fixed_roof.py').read_bytes()).hexdigest() != fixed['script_sha256']:
        raise ValueError('Fixed-roof calculation changed; run foundation_fixed_roof.py')
    if fixed['baseline_calculation_sha256'] != actual['calculation_sha256']:
        raise ValueError('Segment calculation changed; recalculate the fixed roof allowance')
    if fixed['Rdt_kPa'] != RDT or fixed['control_length_m'] != 1.:
        raise ValueError('Review changed pressure/control-length assumptions')
    current = {r['key']: r for r in actual['results']}
    for row in fixed['results']:
        if row['width_m'] != current[row['key']]['width_m']:
            raise ValueError('Footing width differs between calculations: ' + row['key'])
        if abs(sum(r['force_kN'] for r in row['ledger']) - row['total_kN']) > 1e-8:
            raise ValueError('Weights do not match total: ' + row['key'])
        if abs(row['total_kN'] / row['width_m'] - row['pressure_kPa']) > 1e-8:
            raise ValueError('Pressure inconsistent with component total: ' + row['key'])
        roof = sum(i['force_kN'] for i in row['ledger'] if i['label'] == 'Náhradní zatížení střechou')
        expected = 0. if row['key'] in fixed['excluded_keys'] else fixed['roof_kN_per_m']
        if abs(roof - expected) > 1e-8 or abs(row['loads_kN']['S']) > 1e-8:
            raise ValueError('Incorrect or double-counted roof allowance: ' + row['key'])
    return {
        **actual, 'results': fixed['results'], 'date': fixed['date'], 'basis': 'fixed_roof',
        'roof_allowance_kg_m': fixed['roof_kg_per_m'],
        'roof_allowance_kN_m': fixed['roof_kN_per_m'],
        'point_reactions': [p for p in actual['point_reactions'] if not p['label'].startswith('Střecha – ')],
        'fixed_roof_source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
    }


def weight_groups(ledger):
    """Readable groups from ONE selected segment, retaining G/Q separately."""
    groups = OrderedDict()
    for item in ledger:
        label = item['label']
        if label.startswith(('Nosná stěna 1.NP', 'Zakládací řada')):
            label = 'Zdivo 1.NP včetně zakládací řady'
        elif label.startswith(('Vnitřní omítka', 'Druhá vnitřní omítka', 'Perimetrický ',
                               'Svislá hydroizolace', 'Finální fasádní', 'Fasádní ', 'Izolační předstěna')):
            label = 'Omítky, fasáda a svislé izolace'
        elif label.startswith('ŽB věnec'):
            label = 'Železobetonové věnce'
        elif label.startswith(('Omítka stropu', 'Finální podlahová vrstva', 'Cementový potěr',
                               'Kročejová minerální vlna', 'Podlahový EPS')):
            label = 'Podlahové vrstvy a omítka stropu ' + ('nad 1.PP' if 'nad 1.PP' in label else 'nad 1.NP')
        elif label.startswith(('ŽB základový pas', 'Náběh výškového odskoku')):
            label = 'Základový pas včetně výškového náběhu'
        elif label.startswith(('Základová deska', 'Hydroizolace podlahy', 'Podlaha 1.PP')):
            label = 'Základová deska a podlahové souvrství 1.PP'
        elif label.startswith(('Schodišťová ramena', 'Mezipodesta schodiště', 'Dolní suterénní schody',
                               'Užitné zatížení dolních schodů', 'Reakce ramene do', 'Podesta – ')):
            label = 'Schodiště a podesty'
        elif label.startswith('SDK příčky'):
            label = 'SDK příčky'
        elif label.startswith(('Plný zásobník', 'Hydrobox', 'FCU', 'Kamna', 'Technologie 1.PP')):
            label = 'Technologické vybavení'
        key = (label, item['case'])
        if key not in groups:
            groups[key] = dict(label=label, case=item['case'], force_kN=0.)
        groups[key]['force_kN'] += item['force_kN']
    return list(groups.values())


def conclusion(row, data):
    n = row['total_kN'] / data['window_m']
    B, p = row['width_m'], row['pressure_kPa']
    comparison, verdict = ('≤', 'vyhovuje') if p <= RDT else ('>', 'nevyhovuje')
    return (
        f"Celkové svislé zatížení nejvíce zatíženého kontrolního metru je **n = {number(n,3)} kN/m**. "
        f"Pro základový pas šířky **{number(B*100,0)} cm** vychází tlak "
        f"**σ = {number(n,3)} / {number(B,2)} = {number(p)} kPa {comparison} {number(RDT,0)} kPa**. "
        f"Využití předpokládané únosnosti základové půdy je **{number(row['utilization_percent'])} %**. "
        f"**Navržený pas šířky {number(B*100,0)} cm {verdict} porovnání tlaku v základové spáře.**"
    )


def report_text(data):
    from foundation_segments import GRAVITY, position_text
    rows, pad = data['results'], data['chimney']
    lines = [
        f'# {TITLE}', '', '**SO 01 – RD Lažánky**', '',
        '| Identifikační údaj | Hodnota |', '|---|---|',
        '| Stavba | Novostavba rodinného domu s jednou bytovou jednotkou a jednotlivou garáží |',
        '| Místo stavby | Lažánky u Blanska, parc. č. 105, k. ú. Lažánky u Blanska |',
        '| Investor a autor stavebního návrhu | Ing. Jiří Bobek |',
        '| Hlavní inženýr projektu | Ing. Josef Chovan |',
        '| Stupeň dokumentace | Dokumentace pro povolení záměru |',
        f"| Datum výpočtu | {data['date']} |", '',
        '## 1. Předmět a podklady', '',
        'Posouzení stanovuje zatížení nejvíce zatíženého úseku délky **1,00 m** pro každý z osmi základových pasů. '
        'Pro tento úsek jsou uvedeny hmotnosti jednotlivých skupin konstrukcí a užitného zatížení, jejich celková síla '
        'a porovnání tlaku pod navrženou šířkou pasu s předpokládanou únosností základové půdy. '
        'Patka komína je posouzena samostatně na celé ploše.', '',
        'Podkladem jsou půdorysy a řezy části D.1.1, výkres **D.2.3-01 – Základy, půdorys a řez Z–Z**, '
        'výkresy stropů a krovu části D.2.3 a navržené skladby konstrukcí. '
        'Podrobný položkový rozpis a editovatelný výpočet obsahuje příloha **D.2.2-02 – Základy – zatížení rozhodujících úseků**.', '',
        '## 2. Základová půda', '',
        'V místě plánované výstavby nebyl zpracovateli předložen inženýrskogeologický průzkum zaměřený na zjištění vlastností '
        'základové půdy. Pro předběžný návrh šířky základů je proto uvažována **tabulková výpočtová únosnost Rdt = 150 kPa**.', '',
        'Před zahájením stavby bude nutno provést průzkum zaměřený na zjištění geologických poměrů včetně stanovení minimální '
        'nezámrzné hloubky. Pokud nebude tento průzkum proveden, bude nutno při provádění výkopových prací pro základy přizvat '
        'odpovědného geologa, který zhodnotí skutečný stav a porovná jej s uvedeným předpokladem. '
        'Při odlišných základových poměrech se návrh základů odpovídajícím způsobem upraví.', '',
        '## 3. Konstrukční a zatěžovací předpoklady', '',
        'Základové pasy jsou vysoké **600 mm**. Jejich uliční části jsou sníženy o **400 mm**. '
        'Suterénní nosné stěny jsou ze ztraceného bednění tloušťky **300 mm** s betonovou výplní; základová deska má tloušťku **150 mm**. '
        'Navržené šířky pasů jsou uvedeny u jednotlivých posouzení a v souhrnné tabulce.', '',
        '- Zdivo se započítává bez odečtení okenních a dveřních otvorů. Železobetonové věnce jsou samostatnou položkou a jejich pás není současně počítán jako zdivo. Horní věnec se pro zatížení uvažuje široký nejméně 300 mm.',
        '- Stropy MIAKO tloušťky 210 mm mají uvažovanou tíhu 3,28 kN/m². Podlahové vrstvy a omítka stropu se přičítají zvlášť. Přenos do podpor respektuje směry nosníků a navržená stropní pole.',
        '- Obytné podlahy, vnitřní schodiště a suterénní sklady: užitné zatížení 3,0 kN/m². Garáž: 2,5 kN/m². Užitná zatížení se nesnižují podle počtu podlaží.',
        f"- Zatížení střechou včetně sněhu je v této kontrole nahrazeno rovnoměrným příspěvkem **{number(data['roof_allowance_kg_m'],0)} kg/m "
        f"= {number(data['roof_allowance_kN_m'],3)} kN/m** na každém pasu kromě S.01–S.02. Skutečné bodové reakce krovu, vlastní tíha pozednic ani samostatný sníh se k této náhradě znovu nepřičítají.",
        '- Soustředěné nestřešní síly od HEB, schodiště a vybavení se zahrnují do kontrolního metru podle jejich polohy. Započtena je tíha pasu, zemina nad jeho rozšířením a připadající části základové desky a podlahy suterénu.', '',
        'Pro každý pas se znovu vyhledá nejvíce zatížený kontrolní metr. Všechny položky jeho tabulky pocházejí ze stejného úseku; '
        'nesčítají se maxima jednotlivých položek z různých míst. Pro délku 1 m platí **σ = n / B**, kde n je celkové svislé zatížení '
        'v kN/m a B šířka pasu v metrech. Porovnává se **σ ≤ Rdt = 150 kPa**.', '',
        'Používá se provozní součet tíhy konstrukcí a plného uvažovaného užitného zatížení bez zvětšení dílčími součiniteli, '
        've vazbě na tradiční předpoklad Rdt. V tabulkách je hmotnostní ekvivalent **m = n × 1000 / 9,81**; u užitného zatížení '
        'nejde o skutečnou hmotnost stavební konstrukce. Hodnoty jsou zaokrouhleny, součty se počítají z nezaokrouhlených údajů.', '',
        FOOTING_REINFORCEMENT_TEXT, '',
        '## 4. Posouzení jednotlivých základových pasů', '',
    ]
    for i, row in enumerate(rows, 1):
        lines += [
            f"### 4.{i} K{i} – {LABELS[row['key']]}", '',
            '**Nejvíce zatížený kontrolní úsek:** ' + position_text(row) + '. '
            'Pro tento úsek jsou uvažovány následující hmotnosti a zatížení; délka úseku je **1,00 m**.', '',
            '| Konstrukce nebo zatížení | G/Q | Hmotnost / ekvivalent [kg/m] | Síla [kN/m] |',
            '|---|:---:|---:|---:|',
        ]
        for item in weight_groups(row['ledger']):
            n = item['force_kN'] / data['window_m']
            lines.append(f"| {item['label']} | {item['case']} | {number(n*1000/GRAVITY)} | {number(n,3)} |")
        n = row['total_kN'] / data['window_m']
        lines += [f"| **Celkem** | | **{number(n*1000/GRAVITY)}** | **{number(n,3)}** |", '', conclusion(row, data), '']
    lines += [
        '## 5. Patka komína', '',
        'Komín má samostatnou patku rozměrů **90 × 80 cm**, posuzovanou na celé ploše **0,720 m²**. '
        'Sestavená hmotnost komína je uvažována 200 kg na běžný metr podle jeho navržené výšky.', '',
        '| Konstrukce nebo zatížení | Hmotnost / ekvivalent [kg] | Síla [kN] |', '|---|---:|---:|',
    ]
    for item in pad['ledger']:
        lines.append(f"| {item['label']} | {number(item['force_kN']*1000/GRAVITY)} | {number(item['force_kN'],3)} |")
    verdict = 'vyhovuje' if pad['pressure_kPa'] <= RDT else 'nevyhovuje'
    lines += [
        f"| **Celkem** | **{number(pad['total_kN']*1000/GRAVITY)}** | **{number(pad['total_kN'],3)}** |", '',
        f"Celkové svislé zatížení je **N = {number(pad['total_kN'],3)} kN**. "
        f"Tlak pod patkou je **σ = {number(pad['total_kN'],3)} / {number(pad['area_m2'],3)} = {number(pad['pressure_kPa'])} kPa**; "
        f"využití **{number(pad['utilization_percent'])} %**. **Patka rozměrů 90 × 80 cm {verdict} porovnání tlaku v základové spáře.**", '',
        '## 6. Souhrn posouzení', '',
        '| Pas nebo patka | Šířka / rozměry [cm] | Tlak [kPa] | Využití Rdt | Výsledek |',
        '|---|---:|---:|---:|---|',
    ]
    for row in rows:
        verdict = '**Vyhovuje**' if row['pressure_kPa'] <= RDT else '**Nevyhovuje**'
        lines.append(f"| {LABELS[row['key']]} | {number(row['width_m']*100,0)} | {number(row['pressure_kPa'])} | {number(row['utilization_percent'])} % | {verdict} |")
    lines += [f"| Patka komína | 90 × 80 | {number(pad['pressure_kPa'])} | {number(pad['utilization_percent'])} % | **{'Vyhovuje' if pad['pressure_kPa']<=RDT else 'Nevyhovuje'}** |", '']
    if all(r['pressure_kPa'] <= RDT for r in [*rows, pad]):
        lines.append('Při uvedených zatěžovacích předpokladech a únosnosti základové půdy **Rdt = 150 kPa vyhovují všechny navržené pasy i patka komína** porovnání svislého tlaku v základové spáře.')
    else:
        lines.append('Prvky označené „Nevyhovuje“ překračují předpokládanou únosnost základové půdy; jejich šířku nebo přenos zatížení je nutné upravit.')
    lines += [
        '', '## 7. Rozsah závěru', '',
        'Závěr platí pro svislé tlaky od popsaného zatěžovacího modelu a pro ověření předpokládaných základových poměrů podle kapitoly 2. '
        'Délka 1 m je kontrolní délka, nikoli vypočtená délka roznosu. Náhradní rovnoměrný příspěvek střechy neposuzuje místní uložení '
        'soustředěných reakcí; započtení zdiva bez odečtení otvorů neposuzuje koncentrace sil do ostění. '
        'Výpočet neřeší sedání, excentricity, vodorovné účinky ani pevnost a vyztužení základů a není samostatným průkazem všech mezních stavů podle Eurokódu 7.',
    ]
    return '\n'.join(lines) + '\n'


def publish_details(data):
    from foundation_segments import (TITLE as DETAIL_TITLE, make_figure, make_workbook,
        factors, compact_ledger, formula_text, position_text, GRAVITY)
    folder = FOLDER / 'src'
    folder.mkdir(parents=True, exist_ok=True)
    figure = make_figure(data, folder)
    workbook = folder / (DETAIL_TITLE + '.xlsx')
    expected = make_workbook(data, workbook)
    (ROOT / 'build/house2/foundation_segments_workbook_checks.json').write_text(json.dumps(expected, indent=2) + '\n')
    with (folder / (DETAIL_TITLE + ' – položky.csv')).open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('Pas','Od m','Do m','Položka','G/Q','kN/m','kg/m','a','b','c','d','Význam'))
        for row in data['results']:
            for item in row['ledger']:
                values, rule = factors(item)
                writer.writerow((row['key'],row['start'],row['end'],item['label'],item['case'],item['force_kN'],item['kg_per_m'],*values,rule))
    lines = [
        f'# {DETAIL_TITLE}', '', '**SO 01 – RD Lažánky**', '',
        f"Výpočetní příloha k D.2.2-01; {data['date']}.", '',
        '## 1. Výpočtový základ', '',
        'Příloha rozepisuje stejné nejvíce zatížené kontrolní metry a stejné síly jako hlavní zpráva **D.2.2-01**. '
        f"Zatížení střechou včetně sněhu je nahrazeno příspěvkem **{number(data['roof_allowance_kg_m'],0)} kg/m = "
        f"{number(data['roof_allowance_kN_m'],3)} kN/m** na všech pasech kromě S.01–S.02. "
        'Skutečné bodové reakce střechy, pozednice ani samostatný sníh se nepřičítají. '
        'Zdivo je započteno bez odečtení otvorů; obytné užitné zatížení činí 3,0 kN/m². '
        'Rozměry, předpoklad Rdt = 150 kPa a rozsah závěru jsou uvedeny v hlavní zprávě.', '',
        'Pro objemovou vrstvu platí **n = h × b × γ**, pro plošné zatížení **n = bp × q** a pro jednotlivou reakci '
        '**n = F / L**, kde L = 1 m. Připadající šířka bp odpovídá ploše, která podle směru nosníků a poměru reakcí zatěžuje tento metr podpory. '
        '**m = n × 1000 / 9,81**. U užitného zatížení je uveden hmotnostní ekvivalent.', '',
        'Objemové tíhy v kN/m³: beton 25; vyplněné ztracené bednění 24; VPC v 1.NP 20 a v 2.NP 18; Porfix 6; '
        'zakládací řada 18; potěr a finální podlahová vrstva 22; EPS, PIR a XPS 0,30; minerální vlna 0,60; '
        'omítka a fasádní vrstva 18; fasádní stěrka 20; hydroizolace a sádrovláknité podlahové prvky 12; '
        'dřevo 4,5; ocel 78,5; ochranné obklady schodiště 9; zemina 20.', '',
        f'![Označení kontrolních úseků](<{figure.name}>)', '',
    ]
    for i, row in enumerate(data['results'], 1):
        lines += [
            f"## {i+1}. K{i} – {LABELS[row['key']]}", '', position_text(row) + '.', '',
            '| Položka | G/Q | Výpočet na 1 m [kN/m] | Hmotnost / ekvivalent [kg/m] |',
            '|---|:---:|---|---:|',
        ]
        for item in compact_ledger(row['ledger']):
            lines.append(f"| {item['label']} | {item['case']} | {formula_text(item)} = {number(item['force_kN'],3)} | {number(item['kg_per_m'])} |")
        for case in ('G', 'Q'):
            n = row['loads_kN'][case]
            lines.append(f"| **Součet {case}** | **{case}** | **{number(n,3)}** | **{number(n*1000/GRAVITY)}** |")
        lines += [f"| **Celkem** | | **{number(row['total_kN'],3)}** | **{number(row['total_kN']*1000/GRAVITY)}** |", '', conclusion(row, data), '']
    lines += [
        '## 10. Práce s výpočtem', '',
        'Editovatelný sešit obsahuje přehled, listy K1–K8 s jednotlivými součiny a kontrolou tlaku, bodové nestřešní reakce a patku komína P1. '
        'Změna šířky v sešitu upraví vlastní tíhu pasu a tlak ve vybraném metru; připadající šířky podlah a objem zeminy je nutno '
        'při změně geometrie upravit samostatně. Nové rozhodující místo je nutné vyhledat novým výpočtem. '
        'Samostatná sněhová složka S je nulová, protože ji zahrnuje pevná střešní rezerva.',
    ]
    source = folder / (DETAIL_TITLE + '.md')
    source.write_text('\n'.join(lines) + '\n')
    markdown_to_pdf(source, FOLDER / (DETAIL_TITLE + '.pdf'))
    return workbook


def publish_reports():
    data = load_report_data()
    source = FOLDER / 'src' / (TITLE + '.md')
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text(report_text(data))
    markdown_to_pdf(source, FOLDER / (TITLE + '.pdf'), extra_css=WEIGHT_TABLE_CSS)
    workbook = publish_details(data)
    print('Main report:', FOLDER / (TITLE + '.pdf'))
    print('Detail appendix:', FOLDER / (workbook.stem + '.pdf'))
    print('Editable workbook:', workbook)


def main():
    publish_reports()


if __name__ == '__main__':
    main()
