"""Purlin side movement and dependence on the assumed wall/connector restraints.

Concept check for the permit stage. No physical model changes, roof diaphragm
credit, wind design or fastener-capacity claim. Run with .venv-roof3d/bin/python.
"""
from __future__ import annotations

from dataclasses import asdict,replace
from pathlib import Path
import hashlib
import json
import math

from roof_frame_3d_house2 import (
    House2Inputs,Layout,Settings,build_roof_model,solve_roof_model,support_rows,
)

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/purlin_lateral_check'


def without_connectors(layout):
    removed={b.name for b in layout.beams if b.category=='cross_beam'}
    return replace(layout,beams=[b for b in layout.beams if b.name not in removed],
        pins=[p for p in layout.pins if not p.name.startswith('purlin_cross_')],
        chords={k:v for k,v in layout.chords.items() if k not in removed})


def calculate_case(label,plate_restraint,wall_spring=None,connectors=True,fork=True):
    inputs=House2Inputs(ROOT/'house2.py')
    settings=Settings(roof_mass_outside_supports_factor=1.,rafter_connectors=False,
        gravity=9.81,horizontal_stiffness_kn_mm=plate_restraint)
    layout=Layout.from_house(ROOT/'house2.py',rafter_connectors=False)
    if not connectors:layout=without_connectors(layout)
    roof=build_roof_model(layout,settings)
    for name in roof.supports:
        if roof.support_kinds[name] not in {'wall_bearing','gable_bearing'}:continue
        node=roof.model.nodes[name]
        if wall_spring is not None:
            node.support_DX=False
            roof.model.def_support_spring(name,'DX',wall_spring*1e6)
        if not fork:node.support_RY=False
    roof.model.load_combos.clear()
    for prefix,g,s in [('SLS',1.,1.),('ULS',1.35,1.5)]:
        for pattern,e,w in [('G',0,0),('all',1,1),('east',1,0),('west',0,1)]:
            roof.model.add_load_combo(prefix+'_'+pattern,{'G':g,'S_E':s*e,'S_W':s*w})
    post_y=inputs.get('PURLIN_SUPPORT_Y_POSITIONS')[0][0]
    # 1 kN at each purlin at the post: common sway versus opposite spreading.
    # Apply with G to keep gravity-loaded contact states; these are diagnostic
    # force cases, not a normative wind load or a substitute for wind design.
    for i,x in enumerate(inputs.get('PURLIN_X_POSITIONS')):
        beam=next(b for b in layout.beams if b.name==f'P{i+1}')
        point=(x,post_y,beam.start[2])
        node=next(name for name,n in roof.model.nodes.items()
            if max(abs(a-b) for a,b in zip((n.X,n.Y,n.Z),point))<1e-8)
        for case,force in [('COMMON',1000.),('SPREAD',-1000. if i==0 else 1000.)]:
            roof.model.add_node_load(node,'FX',force,case=case)
            roof.nodal_loads.append((node,case,(force,0.,0.)))
    roof.model.add_load_combo('DIAG_common',{'G':1.,'COMMON':1.})
    roof.model.add_load_combo('DIAG_spread',{'G':1.,'SPREAD':1.})
    print('Solving '+label,flush=True)
    equilibrium=solve_roof_model(roof)
    purlin_rows=[];connector_rows=[]
    for beam in (b for b in layout.beams if b.category=='purlin'):
        member=roof.model.members[beam.name]
        transform=member.T()[:3,:3]
        # Vertical section orientation: local z is transverse/global X.
        if abs(abs(transform[2,0])-1)>1e-8:raise ValueError('Unexpected purlin axes')
        for combo in roof.model.load_combos:
            extrema=[member.min_deflection('dz',combo),member.max_deflection('dz',combo)]
            dx=member.deflection('dz',post_y-beam.start[1],combo)*transform[2,0]*1000
            purlin_rows.append(dict(member=beam.name,combination=combo,
                max_abs_sideways_mm=max(abs(v) for v in extrema)*1000,
                post_sideways_mm=dx,
                max_bending_mz_kNm=max(abs(member.min_moment('Mz',combo)),abs(member.max_moment('Mz',combo)))/1000,
                max_bending_my_kNm=max(abs(member.min_moment('My',combo)),abs(member.max_moment('My',combo)))/1000))
    for beam in (b for b in layout.beams if b.category in {'cross_beam','collar'}):
        for combo in roof.model.load_combos:
            if beam.category=='cross_beam':
                m=roof.model.members[beam.name]
                n=max(abs(m.min_axial(combo)),abs(m.max_axial(combo)))/1000
            else:
                from roof_frame_3d import spring_axial_gap
                spring=roof.model.springs[beam.name]
                n=abs(spring.ks*spring_axial_gap(spring,combo))/1000
            connector_rows.append(dict(member=beam.name,category=beam.category,
                combination=combo,axial_abs_kN=n))
    supports=support_rows(roof)
    wall_rows=[r for r in supports if r['kind'] in {'wall_bearing','gable_bearing'}]
    sls=[r for r in purlin_rows if r['combination'].startswith('SLS')]
    uls_wall=[r for r in wall_rows if r['combination'].startswith('ULS')]
    diagnostic={}
    for combo in ['SLS_G','DIAG_common','DIAG_spread']:
        pp={r['member']:r['post_sideways_mm'] for r in purlin_rows if r['combination']==combo}
        diagnostic[combo]=dict(p1_mm=pp['P1'],p2_mm=pp['P2'],
            common_mm=(pp['P1']+pp['P2'])/2,change_of_spacing_mm=pp['P2']-pp['P1'])
    for combo in ['DIAG_common','DIAG_spread']:
        diagnostic[combo]['common_increment_mm']=diagnostic[combo]['common_mm']-diagnostic['SLS_G']['common_mm']
        diagnostic[combo]['spacing_increment_mm']=diagnostic[combo]['change_of_spacing_mm']-diagnostic['SLS_G']['change_of_spacing_mm']
    return dict(label=label,settings=asdict(settings),wall_spring_kN_mm=wall_spring,
        connectors=connectors,wall_fork_restraint=fork,post_y_m=post_y,
        max_equilibrium_residual=max(equilibrium.values()),
        purlin_rows=purlin_rows,connector_rows=connector_rows,supports=supports,
        max_sls_sideways_mm=max(r['max_abs_sideways_mm'] for r in sls),
        max_sls_post_sideways_mm=max(abs(r['post_sideways_mm']) for r in sls),
        worst_wall_fx=max(uls_wall,key=lambda r:abs(r['Fx_kN'])),
        diagnostic=diagnostic)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    result=dict(source_sha256=hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest(),
        calculation_sources={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
            ['purlin_lateral_check.py','roof_frame_3d_house2.py','roof_frame_3d.py','materials.py']},cases={})
    cases=[('sliding_rigid_walls',0.,None,True,True),
           ('fixed_rigid_walls',None,None,True,True),
           ('sliding_no_connectors',0.,None,False,True),
           ('sliding_wall_K5',0.,5.,True,True),
           ('sliding_wall_K05',0.,.5,True,True),
           ('sliding_free_roll',0.,None,True,False)]
    for label,plate,wall,connect,fork in cases:
        result['cases'][label]=calculate_case(label,plate,wall,connect,fork)
        (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
        c=result['cases'][label]
        print(label,'max SLS sideways/post',c['max_sls_sideways_mm'],c['max_sls_post_sideways_mm'],
            'ULS max wall Fx',c['worst_wall_fx']['Fx_kN'],flush=True)
    print(OUT/'results.json',flush=True)


if __name__=='__main__':main()
