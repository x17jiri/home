"""Compare current roof with one extra garden-midspan purlin connector.

Analysis-only AST override: no house, IFC or drawing changes.
Run with .venv-roof3d/bin/python.
"""
from __future__ import annotations

from pathlib import Path
from unittest.mock import patch
import hashlib
import json

import numpy as np
from numpy.polynomial import Polynomial

from purlin_check import stress_checks
from roof_frame_3d import displacement_breakpoints
from roof_frame_3d_house2 import (
    House2Inputs,Layout,Settings,build_roof_model,solve_roof_model,support_rows,
)

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/purlin_garden_connector_check'


def lateral_max(member,combo,start,end):
    knots=sorted({start,end,*(x for x in displacement_breakpoints(member,combo) if start<x<end)})
    best=(0.,start)
    for a,z in zip(knots,knots[1:]):
        mid,half=(a+z)/2,(z-a)/2
        t=np.linspace(-1.,1.,6)
        poly=Polynomial(np.polynomial.polynomial.polyfit(t,
            [member.deflection('dz',mid+half*v,combo) for v in t],5))
        for v in [-.7,.1,.6]:
            if abs(poly(v)-member.deflection('dz',mid+half*v,combo))>1e-9:
                raise ValueError('Non-polynomial displacement field')
        candidates=[-1.,1.,*(r.real for r in poly.deriv().roots()
            if abs(r.imag)<1e-7 and -1<r.real<1)]
        for v in candidates:
            value=abs(float(poly(v)))
            if value>best[0]:best=value,mid+half*v
    return best


def calculate(extra,plate):
    inputs=House2Inputs(ROOT/'house2.py')
    garden_start=inputs.get('PURLIN_BEARING_WALL_Y')
    garden_end=inputs.get('HOUSE_DEPTH')-inputs.get('BWT')/2
    new_y=(garden_start+garden_end)/2
    positions=inputs.get('PURLIN_CONNECTION_Y_POSITIONS')
    if extra:inputs.cache['PURLIN_CONNECTION_Y_POSITIONS']=(*positions,new_y)
    with patch('roof_frame_3d_house2.House2Inputs',return_value=inputs):
        layout=Layout.from_house(ROOT/'house2.py',rafter_connectors=False)
    settings=Settings(roof_mass_outside_supports_factor=1.,rafter_connectors=False,
        gravity=9.81,horizontal_stiffness_kn_mm=plate)
    roof=build_roof_model(layout,settings)
    roof.model.load_combos.clear()
    for prefix,g,s in [('SLS',1.,1.),('ULS',1.35,1.5)]:
        for name,e,w in [('G',0,0),('all',1,1),('east',1,0),('west',0,1)]:
            roof.model.add_load_combo(prefix+'_'+name,{'G':g,'S_E':s*e,'S_W':s*w})
    # 1 kN on each purlin, same direction, at the trial connector station.
    # This diagnoses common sway, not normative wind.
    for purlin in (b for b in layout.beams if b.category=='purlin'):
        xyz=(purlin.start[0],new_y,purlin.start[2])
        node=next((name for name,n in roof.model.nodes.items()
            if max(abs(a-b) for a,b in zip((n.X,n.Y,n.Z),xyz))<1e-8),None)
        if node is None:
            node='PROBE_'+purlin.name
            roof.model.add_node(node,*xyz)
        roof.model.add_node_load(node,'FX',1000.,case='COMMON')
        roof.nodal_loads.append((node,'COMMON',(1000.,0.,0.)))
        if purlin.name=='P1':
            roof.model.add_node_load(node,'FX',1000.,case='ONE')
            roof.nodal_loads.append((node,'ONE',(1000.,0.,0.)))
    roof.model.add_load_combo('DIAG_common',{'G':1.,'COMMON':1.})
    roof.model.add_load_combo('DIAG_one',{'G':1.,'ONE':1.})
    residuals=solve_roof_model(roof)
    rows=[];connector_rows=[];diagnostic={};one={}
    for beam in (b for b in layout.beams if b.category=='purlin'):
        member=roof.model.members[beam.name]
        for combo in roof.model.load_combos:
            if combo.startswith('SLS'):
                d,at=lateral_max(member,combo,garden_start-beam.start[1],garden_end-beam.start[1])
                rows.append(dict(member=beam.name,combination=combo,
                    garden_max_sideways_mm=d*1000,garden_at_y_m=at+beam.start[1],
                    overall_max_sideways_mm=max(abs(member.min_deflection('dz',combo)),
                                              abs(member.max_deflection('dz',combo)))*1000))
            if combo.startswith('ULS'):
                row=dict(member=beam.name,combination=combo,
                    Mz_kNm=max(abs(member.min_moment('Mz',combo)),abs(member.max_moment('Mz',combo)))/1000,
                    My_kNm=max(abs(member.min_moment('My',combo)),abs(member.max_moment('My',combo)))/1000,
                    Vy_kN=max(abs(member.min_shear('Fy',combo)),abs(member.max_shear('Fy',combo)))/1000,
                    Vz_kN=max(abs(member.min_shear('Fz',combo)),abs(member.max_shear('Fz',combo)))/1000,
                    T_kNm=max(abs(member.min_torque(combo)),abs(member.max_torque(combo)))/1000,
                    N_abs_kN=max(abs(member.min_axial(combo)),abs(member.max_axial(combo)))/1000)
                row.update(stress_checks(beam,row,combo=='ULS_G'));rows.append(row)
        def dx(combo):
            return member.deflection('dz',new_y-beam.start[1],combo)*member.T()[2,0]*1000
        diagnostic[beam.name]=dx('DIAG_common')-dx('SLS_G')
        one[beam.name]=dx('DIAG_one')-dx('SLS_G')
    for beam in (b for b in layout.beams if b.category=='cross_beam'):
        m=roof.model.members[beam.name]
        for combo in roof.model.load_combos:
            if not combo.startswith('ULS'):continue
            connector_rows.append(dict(member=beam.name,y_m=beam.start[1],combination=combo,
                axial_abs_kN=max(abs(m.min_axial(combo)),abs(m.max_axial(combo)))/1000,
                max_vertical_bending_kNm=max(abs(m.min_moment('Mz',combo)),abs(m.max_moment('Mz',combo)))/1000))
    return dict(extra_connector=extra,new_connector_y_m=new_y,
        connector_y_m=[b.start[1] for b in layout.beams if b.category=='cross_beam'],
        settings=vars(settings),rows=rows,connector_rows=connector_rows,
        diagnostic_common_increment_mm=diagnostic,
        diagnostic_one_increment_mm=one,
        supports=support_rows(roof),max_equilibrium_residual=max(residuals.values()))


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    result=dict(source_sha256=hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest(),
        calculation_sources={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
            ['purlin_garden_connector_check.py','purlin_check.py',
             'roof_frame_3d_house2.py','roof_frame_3d.py','materials.py']},cases={})
    for plate_label,plate in [('sliding',0.),('fixed',None)]:
        for label,extra in [('current',False),('extra',True)]:
            name=plate_label+'_'+label
            print('Solving '+name,flush=True)
            c=calculate(extra,plate);result['cases'][name]=c
            print(name,'garden max',max(r['garden_max_sideways_mm'] for r in c['rows'] if r['combination'].startswith('SLS')),
                'common',c['diagnostic_common_increment_mm'],flush=True)
            (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
