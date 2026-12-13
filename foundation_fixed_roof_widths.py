"""Footing widths for the fixed 2000 kg/m roof worst-segment comparison.

Reuses validated control positions; recalculates width-dependent loads and
the governing metre. Does not alter the physical house or official reports.
"""
from contextlib import redirect_stdout
from io import StringIO
import csv
import hashlib
import json
import math
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

import numpy as np
from scipy.optimize import brentq

from foundation_fixed_roof import EXCLUDED
from foundation_loads import FOOTINGS
from foundation_report import LABELS, number
from foundation_segments import load_cached, WINDOW
from foundation_segment_widths import WidthLoads
from foundation_width_study import Study
from ifc_utils import House
from pdf_utils import markdown_to_pdf

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/foundation_fixed_roof'


def main():
    cache=load_cached()
    fixed_roof=json.loads((OUT/'results.json').read_text())
    for name,digest in fixed_roof['baseline_source_hashes'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:raise ValueError('Stale fixed roof inputs: '+name)
    if hashlib.sha256((ROOT/'foundation_fixed_roof.py').read_bytes()).hexdigest()!=fixed_roof['script_sha256']:
        raise ValueError('Fixed roof calculation changed')
    whole=json.loads((ROOT/'build/house2/foundation_loads.json').read_text())
    with patch.object(sys,'argv',[str(ROOT/'house2.py')]),patch.object(House,'write'),redirect_stdout(StringIO()):
        v=runpy.run_path(str(ROOT/'house2.py'))
    model=WidthLoads(v,whole)
    print('Calculating width-dependent foundation loads',flush=True)
    model.foundations();model.beams_and_stairs()
    model.soil_fields=Study(whole,v).soil_fields
    result=[]
    for key,_,_ in FOOTINGS:
        p=model.profiles[key];width=model.e.footings[key]['width']
        original=sum(p['items'].values(),np.zeros(len(p['edges'])-1))
        error=float(max(abs(model.width_profile(key,width)-original)))
        if error>1e-8:raise ValueError(('Width profile not reproduced',key,error))
        scans=[row for row in cache['scans'] if row['key']==key]
        starts=np.array([row['start'] for row in scans]);ends=starts+WINDOW;edges=p['edges']
        integration=np.maximum(0,np.minimum(edges[None,1:],ends[:,None])-
                               np.maximum(edges[None,:-1],starts[:,None]))/np.diff(edges)[None,:]
        totals=np.array([row['total_kN'] for row in scans])
        removed=np.zeros(len(scans))
        for point in cache['point_reactions']:
            if point['key']!=key or not point['label'].startswith('Střecha – '):continue
            mask=(starts-1e-9<=point['station'])&(point['station']<ends-1e-9)
            mask &= np.array([point['variant'] in ('both',s['variant']) for s in scans])
            removed[mask]+=point['force_kN']
        # Match the wall-plate line load in foundation_segments exactly.
        if key in ('east','west'):
            verts,_,_=model.e.mesh(v['wall_plate_'+key]);axis=model.e.footings[key]['axis']
            lo,hi=float(verts[:,axis].min()),float(verts[:,axis].max())
            line_rate=float(np.ptp(verts[:,1-axis])*np.ptp(verts[:,2])*4.5)
            removed+=np.maximum(0,np.minimum(ends,hi)-np.maximum(starts,lo))*line_rate
        added=0. if key in EXCLUDED else fixed_roof['roof_kN_per_m']*WINDOW
        base=totals-removed+added
        fixed=base-integration@original
        def evaluate(candidate):
            forces=fixed+integration@model.width_profile(key,float(candidate))
            i=int(np.argmax(forces));r=scans[i]
            return dict(width_m=float(candidate),force_kN=float(forces[i]),
                pressure_kPa=float(forces[i]/candidate/WINDOW),
                utilization_percent=float(forces[i]/candidate/WINDOW/1.5),
                start_m=r['start'],end_m=r['end'])
        current=evaluate(width)
        reference=next(r for r in fixed_roof['results'] if r['key']==key)
        baseline_error=abs(current['pressure_kPa']-reference['pressure_kPa'])
        if baseline_error>1e-6:raise ValueError(('Fixed roof maximum not reproduced',key,baseline_error))
        target=80. if key=='front' else 90.
        minimum=float(brentq(lambda b:evaluate(b)['utilization_percent']-target,.35,1.8,xtol=1e-9))
        practical=math.ceil((minimum+1e-7)/.05)*.05
        chosen=evaluate(max(width,practical))
        if chosen['utilization_percent']>=target:raise ValueError(('Target not met',key,chosen))
        result.append(dict(key=key,label=LABELS[key],target_percent=target,current=current,
            minimum_width_m=minimum,rounded=evaluate(practical),proposed=chosen,
            baseline_error_kPa=baseline_error,width_profile_error_kN=error))
        print(key,'minimum',round(minimum*1000,1),'proposed',round(chosen['width_m']*1000),
              'pressure',round(chosen['pressure_kPa'],3),'util',round(chosen['utilization_percent'],3),flush=True)
    data=dict(roof_kg_per_m=fixed_roof['roof_kg_per_m'],Rdt_kPa=150.,height_m=.6,
        rounding_m=.05,results=result,source_hashes=cache['source_hashes'],
        fixed_roof_result_sha256=hashlib.sha256((OUT/'results.json').read_bytes()).hexdigest(),
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (OUT/'widths.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    with (OUT/'widths.csv').open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(('Pas','Nyní mm','Mezní šířka mm','Návrh mm','Tlak kPa','Využití %','Cíl %'))
        for r in result:
            c=r['proposed'];writer.writerow((r['label'],r['current']['width_m']*1000,r['minimum_width_m']*1000,
                c['width_m']*1000,c['pressure_kPa'],c['utilization_percent'],r['target_percent']))
    lines=['# Šířky základů při pevné rezervě 2000 kg/m na střechu','',
        f"Datum: {fixed_roof['date']}. Variantní výpočet; rozměry domu a oficiální dokumentace se nemění.",'',
        f"Použita metoda nejvíce zatíženého kontrolního metru bez podélného roznesení. Skutečné střešní reakce včetně sněhu a "
        f"tíhy pozednic jsou nahrazeny rezervou {number(fixed_roof['roof_kg_per_m'],0)} kg/m na každé stěně kromě S.01–S.02. "
        'Zdivo je počítáno bez odečtení otvorů, obytné užitné zatížení je 3,0 kN/m². '
        'Cíl: pod 90 % předpokládaného Rdt = 150 kPa (135 kPa), u uličního pasu pod 80 % (120 kPa). '
        'Výška pasu zůstává 600 mm. Při každé změně šířky jsou přepočteny vlastní tíha pasu, stupňový náběh, '
        'přímé zatížení základovou deskou a podlahou, schodiště a tíha zeminy. Znovu se prohledávají všechny kontrolní polohy.', '',
        '## Potřebné šířky','',
        '| Pas | Nyní [mm] | Mezní šířka [mm] | Navržená šířka [mm] | Tlak [kPa] | Využití |',
        '|---|---:|---:|---:|---:|---:|']
    for r in result:
        c=r['proposed'];lines.append(f"| {r['label']} | {r['current']['width_m']*1000:.0f} | {number(r['minimum_width_m']*1000)} | "
            f"{c['width_m']*1000:.0f} | {number(c['pressure_kPa'])} | {number(c['utilization_percent'],2)} % |")
    lines += ['', 'Mezní šířka odpovídá přesně cílovému využití. Návrh je zaokrouhlen nahoru po 50 mm a žádný současný pas se nezmenšuje. '
        'S.01–S.02 lze ponechat 600 mm; samostatný výpočet by dovolil 550 mm, ale zmenšení není pro splnění cíle potřeba.', '',
        '## Rozhodující polohy po změně šířky','',
        '| Pas | Začátek kontrolního metru [m] | Konec [m] | Síla [kN/m] |',
        '|---|---:|---:|---:|']
    for r in result:
        c=r['proposed'];lines.append(f"| {r['label']} | {number(c['start_m'],3)} | {number(c['end_m'],3)} | {number(c['force_kN'],3)} |")
    lines += ['', 'Pro každý pas je původní šířka numericky ověřena vůči výpočtu pevné střešní rezervy; '
        'největší odchylka maxima je '+f"{max(r['baseline_error_kPa'] for r in result):.3g} kPa. "
        'Jde o kontrolu zatěžovacího modelu a předpokládaného tlaku, nikoli o úplné posouzení sedání, výztuže, '
        'skutečných koncentrací u otvorů nebo únosnosti základové půdy.', '',
        '`OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/foundation-matplotlib .venv-pdf/bin/python foundation_fixed_roof_widths.py`']
    source=ROOT/'foundation_fixed_roof_widths.md';source.write_text('\n'.join(lines)+'\n')
    markdown_to_pdf(source,OUT/'foundation_fixed_roof_widths.pdf')
    print('Saved:',source,flush=True)


if __name__=='__main__':main()
