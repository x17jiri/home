"""Direct single-purlin lateral load test; no physical house model changes."""
from __future__ import annotations

from pathlib import Path
import hashlib
import json
import math

from purlin_lateral_check import without_connectors
from roof_frame_3d_house2 import (
    House2Inputs,Layout,Settings,build_roof_model,solve_roof_model,support_rows,
)

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/purlin_load_sharing_check'


def calculate(connectors):
    inputs=House2Inputs(ROOT/'house2.py')
    post_y=inputs.get('PURLIN_SUPPORT_Y_POSITIONS')[0][0]
    layout=Layout.from_house(ROOT/'house2.py',rafter_connectors=False)
    if not connectors:layout=without_connectors(layout)
    settings=Settings(roof_mass_outside_supports_factor=1.,rafter_connectors=False,
        gravity=9.81,horizontal_stiffness_kn_mm=0.)
    roof=build_roof_model(layout,settings)
    p1=next(b for b in layout.beams if b.name=='P1')
    point=(p1.start[0],post_y,p1.start[2])
    node=next(name for name,n in roof.model.nodes.items()
        if max(abs(a-b) for a,b in zip((n.X,n.Y,n.Z),point))<1e-8)
    roof.model.load_combos.clear()
    roof.model.add_node_load(node,'FX',1000.,case='ONE')
    roof.nodal_loads.append((node,'ONE',(1000.,0.,0.)))
    for label,factors in [('G',{'G':1.}),('ONE',{'G':1.,'ONE':1.}),
                         ('SNOW',{'G':1.,'S_E':1.,'S_W':1.})]:
        roof.model.add_load_combo(label,factors)
    equilibrium=solve_roof_model(roof)
    result=dict(post_y_m=post_y,lateral_wall_span_midpoint_y_m=(
        inputs.get('BWT')/2+inputs.get('PURLIN_BEARING_WALL_Y'))/2,purlins={})
    for beam in (b for b in layout.beams if b.category=='purlin'):
        member=roof.model.members[beam.name];sign=member.T()[2,0]
        dx={combo:member.deflection('dz',post_y-beam.start[1],combo)*sign*1000
            for combo in roof.model.load_combos}
        profile=member.deflection_array('dz',401,'SNOW')
        at=max(range(len(profile[0])),key=lambda i:abs(profile[1][i]))
        result['purlins'][beam.name]=dict(baseline_mm=dx['G'],loaded_mm=dx['ONE'],
            increment_mm=dx['ONE']-dx['G'],snow_at_post_mm=dx['SNOW'],
            snow_max_sample_mm=abs(profile[1][at])*1000,
            snow_max_y_m=profile[0][at]+beam.start[1],
            snow_profile_y_m=list(profile[0]+beam.start[1]),
            snow_profile_dx_mm=list(profile[1]*sign*1000))
    result['max_post_horizontal_reaction_kN']=max(math.hypot(r['Fx_kN'],r['Fy_kN'])
        for r in support_rows(roof) if r['kind']=='post_base')
    result['max_equilibrium_residual']=max(equilibrium.values())
    return result


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    result=dict(source_sha256=hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest(),
        calculation_sources={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
            ['purlin_load_sharing_check.py','purlin_lateral_check.py',
             'roof_frame_3d_house2.py','roof_frame_3d.py','materials.py']},cases={})
    for name,value in [('with_connectors',True),('without_connectors',False)]:
        result['cases'][name]=calculate(value)
        c=result['cases'][name]
        print(name,{p:row['increment_mm'] for p,row in c['purlins'].items()},flush=True)
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
