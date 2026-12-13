"""Worst control metres with a fixed roof allowance; no physical model changes.

Run: OPENBLAS_NUM_THREADS=1 .venv-pdf/bin/python foundation_fixed_roof.py
Replaces ALL roof reactions (dead and snow), including wall-plate weight,
by 2000 kg/m on each of seven strips; S.01-S.02 receives no allowance.
Keeps the gross-wall, no-longitudinal-spreading method of foundation_segments.
"""
from __future__ import annotations

import argparse
import csv
from contextlib import redirect_stdout
from datetime import datetime
import hashlib
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
from unittest.mock import patch
from zoneinfo import ZoneInfo

import numpy as np

from foundation_loads import FOOTINGS, GRAVITY
from foundation_segments import (SegmentLoads, WINDOW, RDT, load_cached,
    compact_ledger, formula_text, position_text)
from foundation_report import LABELS, number
from ifc_utils import House
from pdf_utils import markdown_to_pdf

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/foundation_fixed_roof'
EXCLUDED={'s01_s02'}
ALLOWANCE_LABEL='Náhradní zatížení střechou'


def replace_roof(model,kg_per_m):
    """Change the load model only, keeping all non-roof distributed/point loads."""
    model.points=[p for p in model.points if not p['label'].startswith('Střecha – ')]
    rate=kg_per_m*GRAVITY/1000
    for key,p in model.profiles.items():
        p['items']={sig:forces for sig,forces in p['items'].items()
                    if model.items[sig]['label']!='Pozednice'}
        if key in EXCLUDED:continue
        sig=model.item(key,ALLOWANCE_LABEL,'G',kind='volume',h=1.,b=1.,gamma=rate,
                       note=f'{kg_per_m:g} kg/m × {GRAVITY:g} / 1000 = {rate:g} kN/m; zahrnuje náhradu stálého zatížení i sněhu.')
        model.add_array(key,sig,np.diff(p['edges'])*rate)


def calculate(kg_per_m):
    previous=load_cached()
    whole=json.loads((ROOT/'build/house2/foundation_loads.json').read_text())
    roof=json.loads((ROOT/'build/house2/foundation_roof_loads.json').read_text())
    with patch.object(sys,'argv',[str(ROOT/'house2.py')]),patch.object(House,'write'),redirect_stdout(StringIO()):
        v=runpy.run_path(str(ROOT/'house2.py'))
    model=SegmentLoads(v,whole)
    for method in ('walls','floors','foundations','beams_and_stairs'):
        print('Calculating:',method,flush=True);getattr(model,method)()
    model.roof_and_equipment(roof)
    # Check that the unmodified model reproduces the previous results before
    # changing roof treatment; retain arrays for an independent subtraction audit.
    original_points=list(model.points)
    original_profiles={key:{sig:forces.copy() for sig,forces in p['items'].items()}
                       for key,p in model.profiles.items()}
    baseline={r['key']:r for r in previous['results']}
    for key in model.profiles:
        before,_=model.governing(key)
        if abs(before['pressure_kPa']-baseline[key]['pressure_kPa'])>1e-7:
            raise ValueError(('Original calculation not reproduced',key,before['pressure_kPa']))
    replace_roof(model,kg_per_m)
    rows=[];audits=[]
    for key,_,_ in FOOTINGS:
        row,scans=model.governing(key)
        if row['loads_kN']['S']>1e-8:raise ValueError('Snow counted in addition to roof allowance')
        # With actual roof reactions removed, both previous roof-seat variants
        # must yield identical force at every common control position.
        fixed=model.evaluate(key,row['start'],'fixed')
        if abs(fixed['total_kN']-row['total_kN'])>1e-8:raise ValueError('Roof variant still affects result')
        edges=model.profiles[key]['edges'];a,b=row['start'],row['end']
        overlap=np.maximum(0,np.minimum(edges[1:],b)-np.maximum(edges[:-1],a))/np.diff(edges)
        distributed=sum(float(forces@overlap) for forces in original_profiles[key].values())
        wallplates=sum(float(forces@overlap) for sig,forces in original_profiles[key].items()
                       if model.items[sig]['label']=='Pozednice')
        for variant in ('sliding','fixed'):
            points=[p for p in original_points if p['key']==key and p['variant'] in ('both',variant)
                    and a-1e-9<=p['station']<b-1e-9]
            original=distributed+sum(p['force_kN'] for p in points)
            removed=sum(p['force_kN'] for p in points if p['label'].startswith('Střecha – '))+wallplates
            added=0. if key in EXCLUDED else kg_per_m*GRAVITY/1000*WINDOW
            error=original-removed+added-row['total_kN']
            if abs(error)>1e-7:raise ValueError(('Replacement balance failed',key,error))
            audits.append(dict(key=key,variant=variant,original_same_segment_kN=original,
                               removed_roof_kN=removed,added_kN=added,balance_error_kN=error))
        row['variant']='uniform-roof'
        row['roof_allowance_kg_m']=0. if key in EXCLUDED else kg_per_m
        row['previous_pressure_kPa']=baseline[key]['pressure_kPa']
        row['previous_start_m']=baseline[key]['start']
        row['previous_end_m']=baseline[key]['end']
        rows.append(row)
        print(key,f"B={row['width_m']*1000:.0f} mm",f"p={row['pressure_kPa']:.3f} kPa",
              f"util={row['utilization_percent']:.3f}%",f"segment={a:.3f}..{b:.3f}",flush=True)
    s01=next(r for r in rows if r['key']=='s01_s02')
    if abs(s01['pressure_kPa']-baseline['s01_s02']['pressure_kPa'])>1e-8:
        raise ValueError('Excluded S.01-S.02 changed')
    return dict(date=datetime.now(ZoneInfo('Europe/Prague')).strftime('%d. %m. %Y'),
                roof_kg_per_m=kg_per_m,roof_kN_per_m=kg_per_m*GRAVITY/1000,
                excluded_keys=sorted(EXCLUDED),control_length_m=WINDOW,Rdt_kPa=RDT,
                residential_live_kPa=3.,gross_walls=True,results=rows,replacement_audit=audits,
                baseline_source_hashes=previous['source_hashes'],
                baseline_calculation_sha256=previous['calculation_sha256'],
                script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


def publish(data):
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'results.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    summary=OUT/'summary.csv'
    with summary.open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(('Pas','B mm','Od m','Do m','Zatížení kN/m','Tlak kPa','Využití %','Původní tlak kPa','Střecha kg/m'))
        for r in data['results']:
            writer.writerow((LABELS[r['key']],r['width_m']*1000,r['start'],r['end'],r['total_kN']/WINDOW,
                             r['pressure_kPa'],r['utilization_percent'],r['previous_pressure_kPa'],r['roof_allowance_kg_m']))
    with (OUT/'components.csv').open('w',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(('Pas','Položka','G/Q','kN/m','kg/m'))
        for r in data['results']:
            for item in r['ledger']:
                writer.writerow((LABELS[r['key']],item['label'],item['case'],item['force_kN']/WINDOW,item['kg_per_m']))
    lines=['# Základy – nejvíce zatížený metr s pevnou rezervou na střechu','',
        f"Datum: {data['date']}. Samostatná srovnávací varianta; rozměry domu a oficiální dokumentace se nemění.",'',
        f"Skutečné bodové reakce krovu (stálé zatížení i sníh) a vlastní tíha pozednic jsou odstraněny. "
        f"Na každý pas kromě S.01–S.02 je místo nich po celé délce stěny přidáno **{number(data['roof_kg_per_m'],0)} kg/m "
        f"= {number(data['roof_kN_per_m'],3)} kN/m**. Nejde o přídavek ke skutečným reakcím střechy. "
        'S.01–S.02 nedostává žádnou náhradu. HEB, věnce, stěny a ostatní nestřešní konstrukce zůstávají započtené.', '',
        'Ostatní předpoklady původní metody: nejvíce zatížený kontrolní metr délky 1 m se nově vyhledává podél celé stěny; '
        'bez podélného roznesení jednotlivých nestřešních bodových sil, bez odečtení otvorů ze zdiva, '
        'obytné užitné zatížení 3,0 kN/m², skutečné stropní směry a podlahové skladby. '
        'Horní věnec se počítá široký nejméně 300 mm. Všechny pasy zůstávají vysoké 600 mm. '
        'Hodnoty G + Q se porovnávají s předpokladem Rdt = 150 kPa.', '',
        'Pevná rezerva je zadaná nezávisle každé stěně; nejde o globálně vyrovnaný sestup tíhy skutečné střechy. '
        'Ignorování otvorů nezahrnuje koncentrace sil do ostění. Jde o kontrolní zatěžovací model, nikoli výsledek simulace kontaktních tlaků nebo ověření únosnosti všech konstrukcí.', '',
        '## Souhrn', '',
        '| Pas | B [mm] | n [kN/m] | Tlak [kPa] | Využití 150 kPa | Dříve [kPa] |',
        '|---|---:|---:|---:|---:|---:|']
    for r in data['results']:
        lines.append(f"| {LABELS[r['key']]} | {r['width_m']*1000:.0f} | {number(r['total_kN']/WINDOW)} | "
                     f"{number(r['pressure_kPa'])} | {number(r['utilization_percent'])} % | {number(r['previous_pressure_kPa'])} |")
    lines += ['', 'Sloupec „Dříve“ je maximum původního modelu se skutečnými reakcemi střechy. '
        'Rozhodující metr se může nacházet jinde, proto rozdíl maxim není pouze změna střešní složky v jednom pevném místě.', '',
        '## Rozpis jednotlivých kontrolních metrů', '']
    for r in data['results']:
        lines += ['### '+LABELS[r['key']],'',position_text(r)+'.','',
            '| Položka | G/Q | Síla na 1 m [kN/m] | kg/m |','|---|:---:|---:|---:|']
        for item in compact_ledger(r['ledger']):
            lines.append(f"| {item['label']} | {item['case']} | {number(item['force_kN']/WINDOW,3)} | {number(item['kg_per_m'])} |")
        lines += [f"| **Celkem** | | **{number(r['total_kN']/WINDOW,3)}** | **{number(r['total_kN']/WINDOW*1000/GRAVITY)}** |",'']
    error=max(abs(a['balance_error_kN']) for a in data['replacement_audit'])
    lines += ['## Kontroly a reprodukce', '',
        'Před změnou byla pro všech osm pasů reprodukována předchozí maxima. '
        'Pro každý nový rozhodující úsek bylo nezávisle ověřeno: původní síla − skutečná střecha − pozednice + pevná rezerva = nová síla, '
        f'a to pro obě předchozí varianty uložení krovu. Největší numerická odchylka je {error:.3g} kN. '
        'Po náhradě nezůstává žádná samostatná sněhová složka. Výsledek S.01–S.02 je shodný s předchozím výpočtem.', '',
        '`OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/foundation-matplotlib .venv-pdf/bin/python foundation_fixed_roof.py`','',
        'Vstupní hmotnost lze změnit přepínačem `--roof-kg-per-m`. JSON obsahuje úplné položky i kontrolní rozdíly; '
        'CSV obsahuje souhrn a podrobný rozpis.']
    source=ROOT/'foundation_fixed_roof.md';source.write_text('\n'.join(lines)+'\n')
    markdown_to_pdf(source,OUT/'foundation_fixed_roof.pdf')
    print('Saved:',source,flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roof-kg-per-m',type=float,default=2000.)
    args=parser.parse_args()
    if not np.isfinite(args.roof_kg_per_m) or args.roof_kg_per_m<0:parser.error('Roof mass must be nonnegative and finite')
    publish(calculate(args.roof_kg_per_m))


if __name__=='__main__':main()
