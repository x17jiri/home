"""Width study for the conservative control metres, without changing the house.

Targets 90% of assumed Rdt, and 80% for the street footing. Reuses all cached
control positions and reactions; recalculates width-dependent loads exactly.
"""
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
import json
import math
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

import numpy as np
from scipy.optimize import brentq
from shapely.geometry import box

from foundation_segments import SegmentLoads,load_cached,WINDOW
from foundation_width_study import Study,moments
from foundation_report import LABELS
from ifc_utils import House

ROOT=Path(__file__).resolve().parent


class WidthLoads(SegmentLoads):
    def __init__(self,v,whole):
        super().__init__(v,whole)
        self.direct_fields=[]

    def direct_area(self,label,poly,*,q=None,h=None,gamma=None,case='G'):
        self.direct_fields.append((poly,q if q is not None else h*gamma))
        super().direct_area(label,poly,q=q,h=h,gamma=gamma,case=case)

    def width_profile(self,key,width):
        f=self.e.footings[key];axis=f['axis'];bounds=list(f['polygon'].bounds)
        delta=(width-f['width'])/2
        bounds[1-axis]-=delta;bounds[3-axis]+=delta
        foot=box(*bounds)
        edges=self.profiles[key]['edges'];result=np.diff(edges)*.6*width*25
        step=self.v['FOUNDATION_STREET_STEP_Y'];drop=self.v['FOUNDATION_STREET_STEP_DROP']
        for i,_,_,strip in self.bins(key):
            part=foot.intersection(strip)
            ramp=part.intersection(box(-100,step,100,step+drop))
            if not ramp.is_empty:result[i]+=((step+drop)*ramp.area-ramp.area*ramp.centroid.y)*25
            result[i]+=sum(part.intersection(poly).area*rate for poly,rate in self.direct_fields)
            result[i]+=sum(float(moments(part.intersection(poly))@coef) for poly,coef in self.soil_fields)
        return result


def main():
    cache=load_cached()
    whole=json.loads((ROOT/'build/house2/foundation_loads.json').read_text())
    with patch.object(sys,'argv',[str(ROOT/'house2.py')]),patch.object(House,'write'),redirect_stdout(StringIO()):
        v=runpy.run_path(str(ROOT/'house2.py'))
    model=WidthLoads(v,whole)
    model.foundations();model.beams_and_stairs()
    model.soil_fields=Study(whole,v).soil_fields
    result=[]
    for key,p in model.profiles.items():
        width=model.e.footings[key]['width']
        original=sum(p['items'].values(),np.zeros(len(p['edges'])-1))
        reproduced=model.width_profile(key,width)
        error=float(max(abs(reproduced-original)))
        assert error<1e-8,(key,error)
        scans=[row for row in cache['scans'] if row['key']==key]
        starts=np.array([row['start'] for row in scans]);edges=p['edges']
        integration=np.maximum(0,np.minimum(edges[None,1:],starts[:,None]+WINDOW)-
                                np.maximum(edges[None,:-1],starts[:,None]))/np.diff(edges)[None,:]
        fixed=np.array([row['total_kN'] for row in scans])-integration@original
        def evaluate(candidate):
            forces=fixed+integration@model.width_profile(key,float(candidate))
            i=int(np.argmax(forces));r=scans[i]
            return dict(width_m=float(candidate),force_kN=float(forces[i]),
                        pressure_kPa=float(forces[i]/candidate/WINDOW),
                        utilization_percent=float(forces[i]/candidate/WINDOW/1.5),
                        start_m=r['start'],end_m=r['end'],variant=r['variant'])
        target=80. if key=='front' else 90.
        minimum=float(brentq(lambda b:evaluate(b)['utilization_percent']-target,.35,1.8,xtol=1e-7))
        practical=math.ceil((minimum+1e-7)/.05)*.05
        chosen=evaluate(practical)
        assert chosen['utilization_percent']<target+1e-7,(key,chosen,target)
        retained=evaluate(max(width,practical))
        row=dict(key=key,label=LABELS[key],target_percent=target,current=evaluate(width),
                 minimum_width_m=minimum,rounded=chosen,widen_only=retained,baseline_error_kN=error)
        result.append(row)
        print(key,'minimum',round(minimum*1000,1),'rounded',round(practical*1000),
              'utilization',round(chosen['utilization_percent'],3),'widen-only',round(retained['width_m']*1000),
              round(retained['utilization_percent'],3),flush=True)
    data=dict(target_pressure_kPa=135.,street_target_pressure_kPa=120.,
              control_window_m=WINDOW,results=result,segment_source_hashes=cache['source_hashes'],
              segment_calculation_sha256=cache['calculation_sha256'])
    (ROOT/'build/house2/foundation_segment_widths.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    lines=['# Šířky základů pro využití do 90 %, uliční pas do 80 %','',
        'Variantní výpočet; model a oficiální výkresy nebyly změněny. '
        'Použita konzervativní kontrola jednoho metru z D.2.2-02, obytné zatížení 3,0 kN/m², '
        'zdivo bez odečtení otvorů a horní věnec široký nejméně 300 mm. '
        'Cílový tlak je 135 kPa, pro uliční pas 120 kPa. '
        'Výška pasů zůstává 600 mm. Změny vlastní tíhy, zeminy a přímých zatížení podlahou '
        'jsou přepočteny při každé kandidátní šířce. Znovu se prohledávají všechny kontrolní '
        'polohy a obě varianty krovu; rozhodující metr se může přesunout.','',
        '| Pas | Nyní [mm] | Mezní šířka [mm] | Zaokrouhlení nahoru [mm] | Využití |',
        '|---|---:|---:|---:|---:|']
    for r in result:
        lines.append(f"| {r['label']} | {r['current']['width_m']*1000:.0f} | {r['minimum_width_m']*1000:.1f} | {r['rounded']['width_m']*1000:.0f} | {r['rounded']['utilization_percent']:.2f} % |")
    lines+=['','Sloupec mezní šířky odpovídá přesně zadané hranici; zaokrouhlení je směrem nahoru po 50 mm. '
        'Není-li žádoucí zmenšovat již vyhovující pas S.01–S.02, lze ponechat jeho současných 600 mm. '
        'Patka komína zůstává 900 × 800 mm. Jde o výsledek uvedeného kontrolního modelu, '
        'nikoli úplné posouzení sedání, výztuže, křížení pasů nebo skutečného roznesení bodových reakcí.']
    (ROOT/'foundation_segment_widths.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':main()
