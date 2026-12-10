"""Preliminary 2D heat-flow study at the basement wall junction behind the chimney.

Run with .venv-pdf/bin/python basement_chimney_bridge.py.
For a different temperature case, reuse the archived normalized field with
.venv-pdf/bin/python basement_chimney_bridge.py --warm 15 --cold 5.
No house model or official document is changed. This finite-volume solver has
analytical checks and mesh/domain checks, but is not ISO 10211 certified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass, replace
from math import exp, log
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve


@dataclass(frozen=True)
class Detail:
    name: str
    partition: bool = True
    return_length: float = 0
    return_thickness: float = 0
    garage_return_length: float = 0


def finite_volume(k, hot_surface, spacing, resistance):
    """Solid-only square cells; void faces have Robin air boundaries.

    Air temperatures normalized to hot=1, cold=0. Outer computational cuts
    are adiabatic. Conductances use exact half-cell resistances in series.
    """
    active=k>0
    ids=np.full(k.shape,-1,dtype=int)
    ids[active]=np.arange(active.sum())
    n=int(active.sum())
    diagonal=np.zeros(n); rhs=np.zeros(n)
    row=[]; col=[]; data=[]; surfaces=[]
    for axis in (0,1):
        lo=[slice(None),slice(None)];hi=lo.copy()
        lo[axis]=slice(None,-1);hi[axis]=slice(1,None)
        lo,hi=tuple(lo),tuple(hi)
        both=active[lo]&active[hi]
        a,b=ids[lo][both],ids[hi][both]
        conductance=2*k[lo][both]*k[hi][both]/(k[lo][both]+k[hi][both])
        np.add.at(diagonal,a,conductance);np.add.at(diagonal,b,conductance)
        row.extend((a,b));col.extend((b,a));data.extend((-conductance,-conductance))
    for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
        neighbour=np.roll(active,(-dy,-dx),(0,1))
        boundary=active&~neighbour
        if dy==-1:boundary[0,:]=False
        if dy==1:boundary[-1,:]=False
        if dx==-1:boundary[:,0]=False
        if dx==1:boundary[:,-1]=False
        yy,xx=np.where(boundary)
        if not len(yy):continue
        hot=hot_surface(yy,xx,dy,dx)
        rs=resistance(yy,xx,dy,dx,hot)
        conductance=spacing/(rs+spacing/(2*k[boundary]))
        indices=ids[boundary]
        np.add.at(diagonal,indices,conductance)
        np.add.at(rhs,indices,conductance*hot)
        surfaces.append((indices,conductance,hot,rs,yy,xx,dy,dx))
    indices=np.arange(n)
    row.append(indices);col.append(indices);data.append(diagonal)
    matrix=coo_matrix((np.concatenate(data),(np.concatenate(row),np.concatenate(col))),shape=(n,n)).tocsr()
    solution=spsolve(matrix,rhs)
    if solution.min() < -1e-8 or solution.max() > 1+1e-8:
        raise AssertionError('Maximum principle failed')
    qhot=qcold=0.;surface_rows=[]
    for indices,g,hot,rs,yy,xx,dy,dx in surfaces:
        q=g*(hot-solution[indices])
        qhot+=float(q[hot].sum());qcold+=float(q[~hot].sum())
        ts=hot.astype(float)-q*rs/spacing
        surface_rows.append(dict(hot=hot,temperature=ts,yy=yy,xx=xx,dy=dy,dx=dx))
    field=np.full(k.shape,np.nan);field[active]=solution
    if abs(qhot+qcold)>1e-7*max(1,qhot):raise AssertionError('Heat balance failed')
    return dict(conductance=qhot,heat_balance_error=qhot+qcold,field=field,surfaces=surface_rows)


def detail(case, mesh=.01, extent=2., warm_r=.13, shadow_r=None):
    # Origin: chimney x-centre and S.04 face of the garden divider.
    # Main concrete wall y=0..0.30; S.01/S.02 divider x=-.15..+.15.
    # Nearby garage divider x=-.65..-.35 is included, not a symmetric T alone.
    nx=round(2*extent/mesh);ny=round((2*extent+.3)/mesh)
    x=-extent+(np.arange(nx)+.5)*mesh
    y=-extent+(np.arange(ny)+.5)*mesh
    X,Y=np.meshgrid(x,y)
    concrete=((Y>=0)&(Y<.3))|((X>=-.65)&(X<-.35)&(Y<0))
    if case.partition:concrete|=(abs(X)<.15)&(Y>=.3)
    insulation=(Y>=.3)&(Y<.46)&(X>=-.65)
    if case.partition:insulation&=abs(X)>=.15
    insulation|=(X>=-.81)&(X<-.65)&(Y<0)
    if case.return_length:
        insulation|=((abs(X)>=.15)&(abs(X)<.15+case.return_thickness)
                     &(Y>=.3)&(Y<.3+case.return_length))
    if case.garage_return_length:
        extension=(X>=-.65-case.garage_return_length)&(X<-.65)
        insulation|=extension&(((Y>=.3)&(Y<.3+case.return_thickness))
                              |((Y<0)&(Y>=-case.return_thickness)))
    k=np.zeros(X.shape);k[insulation]=.047;k[concrete]=2.3
    def hot(yy,xx,dy,dx):
        xf=X[yy,xx]+dx*mesh/2;yf=Y[yy,xx]+dy*mesh/2
        return (yf<1e-8)&(xf>=-.35-1e-8)
    def rs(yy,xx,dy,dx,is_hot):
        value=np.where(is_hot,warm_r,.13)
        if shadow_r is not None:
            behind=is_hot&(dy==-1)&(abs(X[yy,xx])<.25)&(abs(Y[yy,xx])<mesh)
            value=np.where(behind,shadow_r,value)
        return value
    out=finite_volume(k,hot,mesh,rs)
    warm_length=sum(int(s['hot'].sum())*mesh for s in out['surfaces'])
    if abs(warm_length-(2*extent+.35))>1e-7:
        raise AssertionError('Wrong warm/cold air assignment at the garage wall')
    warm=[];shadow=[]
    for s in out['surfaces']:
        warm.extend(s['temperature'][s['hot']])
        mask=s['hot']&(s['dy']==-1)&(abs(X[s['yy'],s['xx']])<.25)&(abs(Y[s['yy'],s['xx']])<mesh)
        shadow.extend(s['temperature'][mask])
    out.update(x=x,y=y,k=k,min_hot_factor=float(min(warm)),min_behind_chimney_factor=float(min(shadow)))
    return out


def saturation(t):return 610.94*exp(17.625*t/(243.04+t))


def dewpoint(vapour_pressure):
    a=log(vapour_pressure/610.94)
    return 243.04*a/(17.625-a)


def check_solver():
    # A homogeneous 300 mm wall, including both surface resistances.
    mesh=.01;k=np.full((30,100),2.3)
    hot=lambda yy,xx,dy,dx:np.full(len(yy),dy==-1)
    rs=lambda yy,xx,dy,dx,is_hot:np.full(len(yy),.13)
    # Explicit air rows create actual Robin faces away from the outer cuts.
    k=np.pad(k,((1,1),(0,0)))
    r=finite_volume(k,hot,mesh,rs)
    expected=1/(.13+.3/2.3+.13)
    if abs(r['conductance']/expected-1)>1e-9:raise AssertionError('Plane-wall analytical check')
    # The same wall with the 160 mm mineral insulation layer.
    k=np.pad(np.vstack((np.full((30,100),2.3),np.full((16,100),.047))),((1,1),(0,0)))
    r=finite_volume(k,hot,mesh,rs)
    expected=1/(.13+.3/2.3+.16/.047+.13)
    if abs(r['conductance']/expected-1)>1e-9:raise AssertionError('Layered-wall analytical check')
    return dict(homogeneous_and_layered_analytical_checks='passed',energy_balance='checked for every solve')


def run():
    checks=check_solver()
    cases=[Detail('No insulation returns'),Detail('50 mm returns, 600 mm long',True,.6,.05),
           Detail('100 mm returns, 600 mm long',True,.6,.10),
           Detail('50 mm returns, 1000 mm long',True,1.,.05),
           Detail('50 mm returns at both junctions, 600 mm long',True,.6,.05,.6),
           Detail('100 mm returns at both junctions, 1000 mm long',True,1.,.1,1.)]
    reference=Detail('Reference without intersecting S.01/S.02 wall',False)
    meshes=[.01,.005]
    rows=[];plot_field=None
    for mesh in meshes:
        energy_ref=detail(reference,mesh)
        for case in cases:
            energy=detail(case,mesh)
            surface=detail(case,mesh,warm_r=.25)
            matched_ref=(detail(replace(case,partition=False,return_length=0),mesh)
                         if case.garage_return_length else energy_ref)
            coefficient=energy['conductance']-matched_ref['conductance']
            f=surface['min_behind_chimney_factor']
            row=dict(name=case.name,mesh_mm=mesh*1000,return_length_m=case.return_length,
                return_thickness_mm=case.return_thickness*1000,
                garage_return_length_m=case.garage_return_length,
                whole_detail_L2D_W_mK=energy['conductance'],
                additional_conductance_from_partition_W_mK=coefficient,
                added_watts_at20_5_and_height2p3=coefficient*15*2.3,
                min_warm_surface_factor=surface['min_hot_factor'],min_behind_chimney_factor=f,
                behind_chimney_C_normal_Rsi_at20_5=5+15*energy['min_behind_chimney_factor'],
                behind_chimney_C_at_cold={str(c):c+(20-c)*f for c in (5,0,-5)},
                surface_RH_at20_60_cold5=100*.6*saturation(20)/saturation(5+15*f),
                return_net_area_m2=2*2.3*(case.return_length+case.garage_return_length))
            rows.append(row)
            print(json.dumps(row),flush=True)
            if mesh==.005 and not case.return_length:plot_field=surface
    fine=[r for r in rows if r['mesh_mm']==5]
    checks['mesh_10_to_5mm']=[dict(name=r['name'],
        added_conductance_relative_change=abs(r['additional_conductance_from_partition_W_mK'] /
            next(a['additional_conductance_from_partition_W_mK'] for a in rows if a['mesh_mm']==10 and a['name']==r['name'])-1),
        surface_temperature_change_K_at20_5=15*abs(r['min_behind_chimney_factor']-
            next(a['min_behind_chimney_factor'] for a in rows if a['mesh_mm']==10 and a['name']==r['name']))) for r in fine]
    # Check computational cuts do not materially change the isolated-junction result.
    long_ref=detail(reference,.01,extent=3)
    long=detail(cases[0],.01,extent=3,warm_r=.25)
    long_energy=detail(cases[0],.01,extent=3)
    checks['extent_3m_vs_2m']=dict(additional_conductance_change_W_mK=
        long_energy['conductance']-long_ref['conductance']-rows[0]['additional_conductance_from_partition_W_mK'],
        warm_factor_change=long['min_behind_chimney_factor']-rows[0]['min_behind_chimney_factor'])
    shadow=detail(cases[0],.005,warm_r=.25,shadow_r=.5)
    floor_r=.17+.065/1.4+.005/.17+.15/2.3
    floor_lambda=.039*1.03
    floors=[dict(eps_mm=mm,U_W_m2K=1/(floor_r+mm/1000/floor_lambda)) for mm in (0,60,80,100,120,130,140)]
    results=dict(status='Preliminary steady 2D screening; not a certified code or hygrothermal assessment',
        geometry='300 mm concrete-filled T junction, adjacent garage divider 500 mm west of T axis; 160 mm Multipor on cold faces',
        assumptions=dict(concrete_lambda=2.3,multipor_lambda=.047,warm_air_C=20,cold_room_C=[5,0,-5],
            normal_surface_R_m2K_W=.13,warm_surface_R_for_mould_check=.25,
            chimney='Not a heat source or a material contacting the wall; .25 warm-side R throughout surface calculation, .5 sensitivity behind its 500 mm width. Actual 50 mm gap remains.',
            floor_and_ceiling_junctions='excluded: horizontal plan extruded over 2.3 m height',
            room_temperatures='imposed scenarios, not a prediction or evidence these naturally occur',
            material_geometry='permanent formwork treated as uniform concrete; no moisture transport, no mortar, no rebar detail'),
        verification=checks,rows=rows,fine_rows=fine,
        blocked_gap_sensitivity=dict(R=.5,min_factor=shadow['min_behind_chimney_factor'],
            temperature_at20_5=5+15*shadow['min_behind_chimney_factor']),
        critical_surface_temperature_C_at20={str(rh):dewpoint(saturation(20)*rh/.8) for rh in (.5,.6,.7)},
        floor=dict(base_R_m2K_W=floor_r,design_EPS_lambda_W_mK=floor_lambda,
            layers='65 mm cement screed lambda1.4; 5 mm bitumen lambda.17; 150 mm concrete lambda2.3; Rsi.17 and ground-side Rse0; no soil resistance',
            rows=floors,required_eps_mm_for_U045=(1/.45-floor_r)*floor_lambda*1000,
            required_eps_mm_for_U030=(1/.30-floor_r)*floor_lambda*1000),
        model_changed=False)
    dest=Path('build/house2');dest.mkdir(parents=True,exist_ok=True)
    (dest/'basement_chimney_bridge.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8,6))
    t=np.ma.masked_invalid(5+15*plot_field['field'])
    im=ax.pcolormesh(plot_field['x'],plot_field['y'],t,shading='nearest',vmin=5,vmax=20,cmap='coolwarm')
    ax.add_patch(plt.Rectangle((-.25,-.45),.5,.4,fill=False,edgecolor='black',linestyle='--',linewidth=1.5))
    ax.text(.05,-.65,'Chimney (unheated; 50 mm wall gap)',ha='center',fontsize=8)
    ax.text(.9,-1.2,'S.04: 20 °C',ha='center')
    ax.text(-1.3,-1.2,'Garage: 5 °C',ha='center')
    ax.text(-.8,1.3,'S.01: 5 °C',ha='center');ax.text(.8,1.3,'S.02: 5 °C',ha='center')
    ax.set(xlabel='x relative to chimney centre [m]',ylabel='y relative to S.04 wall face [m]',
        title='No insulation returns — preliminary 2D surface-temperature study')
    ax.set_aspect('equal');fig.colorbar(im,ax=ax,label='Material temperature [°C]')
    fig.tight_layout();fig.savefig(dest/'basement_chimney_bridge.png',dpi=180)
    plt.close(fig)
    print('Checks',checks,flush=True)
    print('Floor',results['floor'],flush=True)


def temperature_scenario(warm_c, cold_c):
    """Rescale the verified linear solution; retain the original 20/5 results.

    Constant conductivities and fixed surface resistances make this an exact
    temperature-boundary transformation of the existing numerical model.
    """
    if warm_c <= cold_c:
        raise ValueError('This winter scenario requires warm > cold')
    source=Path('build/house2/basement_chimney_bridge.json')
    original=json.loads(source.read_text())
    delta=warm_c-cold_c
    rows=[]
    for r in original['fine_rows']:
        ts=cold_c+delta*r['min_warm_surface_factor']
        tc=cold_c+delta*r['min_behind_chimney_factor']
        rows.append(dict(name=r['name'],return_length_m=r['return_length_m'],
            return_thickness_mm=r['return_thickness_mm'],
            garage_return_length_m=r['garage_return_length_m'],
            coldest_warm_surface_c=ts,behind_chimney_c=tc,
            additional_partition_heat_w=r['additional_conductance_from_partition_W_mK']*delta*2.3,
            surface_rh_at_room_rh={str(rh):dict(coldest_pct=100*rh*saturation(warm_c)/saturation(ts),
                behind_chimney_pct=100*rh*saturation(warm_c)/saturation(tc)) for rh in (.5,.6,.7)},
            maximum_room_rh_for_surface80_pct=80*saturation(ts)/saturation(warm_c),
            return_net_area_m2=r['return_net_area_m2']))
    shadow_c=cold_c+delta*original['blocked_gap_sensitivity']['min_factor']
    same_air=[]
    for upper_c, upper_rh in ((20,.4),(20,.5),(20,.6)):
        pv=saturation(upper_c)*upper_rh
        same_air.append(dict(source_room_c=upper_c,source_room_rh_pct=upper_rh*100,
            warm_basement_rh_pct=100*pv/saturation(warm_c),
            coldest_surface_rh_pct=100*pv/saturation(rows[0]['coldest_warm_surface_c']),
            behind_chimney_surface_rh_pct=100*pv/saturation(rows[0]['behind_chimney_c']),
            poorer_air_circulation_surface_rh_pct=100*pv/saturation(shadow_c)))
    planar_U=1/(.25+.3/2.3+.16/.047+.13)
    result=dict(status='Linear rescaling of the original 2D screening model, not a normative approval or moisture-transport simulation',
        warm_room_c=warm_c,cold_rooms_c=cold_c,
        geometry=original['geometry'],assumptions={**original['assumptions'],
            'warm_air_C':warm_c,'cold_room_C':[cold_c]},
        humidity_note='Relative humidity is a separate scenario, not predicted; lowering temperature at unchanged vapour pressure increases room RH',
        source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        method='Tnew = Tcold + (Twarm-Tcold)*normalized_T; heat flow proportional to temperature difference',
        original_solver_verification=original['verification'],
        flat_wall_warm_surface_c=warm_c-delta*planar_U*.25,
        critical_surface_temperature_c_for80pct={str(rh):dewpoint(saturation(warm_c)*rh/.8) for rh in (.5,.6,.7)},
        room_dewpoint_c={str(rh):dewpoint(saturation(warm_c)*rh) for rh in (.5,.6,.7)},
        rows=rows,
        poor_air_circulation_behind_chimney=dict(R_m2K_W=.5,surface_c=shadow_c,
            surface_rh_pct_at_room_rh60=60*saturation(warm_c)/saturation(shadow_c),
            maximum_room_rh_for_surface80_pct=80*saturation(shadow_c)/saturation(warm_c)),
        same_absolute_humidity_as_upstairs=same_air,
        model_changed=False)
    # Verify the transformation against the archived reference temperatures.
    for r in original['fine_rows']:
        if abs(5+15*r['min_behind_chimney_factor']-r['behind_chimney_C_at_cold']['5'])>1e-10:
            raise AssertionError('Reference temperature reconstruction failed')
    result['temperature_transform_reference_check']='passed'
    token=lambda t:f'{t:g}'.replace('-','m').replace('.','p')
    dest=source.parent/f'basement_chimney_bridge_{token(warm_c)}_{token(cold_c)}.json'
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    for r in rows:
        print(r['name'],f"min {r['coldest_warm_surface_c']:.3f} C; behind {r['behind_chimney_c']:.3f} C; "
              f"surfaceRH at room60 {r['surface_rh_at_room_rh']['0.6']['coldest_pct']:.2f}%; "
              f"extra heat {r['additional_partition_heat_w']:.2f} W")
    print('Critical',result['critical_surface_temperature_c_for80pct'])
    print('Poor circulation',result['poor_air_circulation_behind_chimney'])
    print('Same air as upstairs',same_air)
    print('Saved',dest)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--warm',type=float,help='Rescale the archived solution to this warm-room temperature')
    parser.add_argument('--cold',type=float,default=5,help='Cold-room temperature for rescaling (default 5)')
    args=parser.parse_args()
    if args.warm is None:run()
    else:temperature_scenario(args.warm,args.cold)
