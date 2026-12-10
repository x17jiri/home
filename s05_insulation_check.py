"""Conservative S.05 element and junction screens; no geometry changes.

Run with .venv-pdf/bin/python s05_insulation_check.py. The finite-volume
screens check energy balance and analytical walls; they are not ISO 10211
certification or a transient hygrothermal calculation.
"""

from pathlib import Path
import json
import math
import hashlib
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from roof_frame_3d import HouseInputs


def axis_edges(points, step):
    out = []
    points = sorted(set(points))
    for a, b in zip(points, points[1:]):
        out.extend(np.linspace(a, b, max(1, math.ceil((b-a)/step))+1)[:-1])
    return np.r_[out, points[-1]]


def solve(k, xe, ze, boundary, warm_temperature=20.):
    """Rectangular finite volumes, Robin air and optional domain temperatures.

    boundary(x,z,dx,dz,edge) returns temperature and surface resistance;
    None denotes an adiabatic cut. k=0 cells are room air, not solved solids.
    """
    active = k>0
    ids = np.full(k.shape, -1, dtype=int)
    ids[active] = np.arange(active.sum())
    dx, dz = np.diff(xe), np.diff(ze)
    xc, zc = (xe[:-1]+xe[1:])/2, (ze[:-1]+ze[1:])/2
    X, Z = np.meshgrid(xc, zc)
    diagonal, rhs = np.zeros(active.sum()), np.zeros(active.sum())
    rows, cols, values = [], [], []
    for axis in (0, 1):
        aa, bb = [slice(None), slice(None)], [slice(None), slice(None)]
        aa[axis], bb[axis] = slice(None, -1), slice(1, None)
        aa, bb = tuple(aa), tuple(bb)
        mask = active[aa]&active[bb]
        face = np.broadcast_to(dx[None, :] if axis == 0 else dz[:, None], mask.shape)
        length = dz if axis == 0 else dx
        first = np.broadcast_to(length[:-1, None]/2 if axis == 0 else length[None, :-1]/2, mask.shape)
        second = np.broadcast_to(length[1:, None]/2 if axis == 0 else length[None, 1:]/2, mask.shape)
        g = face[mask]/(first[mask]/k[aa][mask]+second[mask]/k[bb][mask])
        i, j = ids[aa][mask], ids[bb][mask]
        np.add.at(diagonal, i, g); np.add.at(diagonal, j, g)
        rows.extend((i, j)); cols.extend((j, i)); values.extend((-g, -g))
    surfaces = []
    for sx, sz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        yy, xx = np.where(active)
        ny, nx = yy+sz, xx+sx
        edge = (ny<0)|(ny>=active.shape[0])|(nx<0)|(nx>=active.shape[1])
        mask = edge.copy()
        mask[~edge] |= ~active[ny[~edge], nx[~edge]]
        yy, xx, edge = yy[mask], xx[mask], edge[mask]
        for y, x, cut in zip(yy, xx, edge):
            half = (dx[x] if sx else dz[y])/2
            face = dz[y] if sx else dx[x]
            xf, zf = X[y,x]+sx*dx[x]/2, Z[y,x]+sz*dz[y]/2
            bc = boundary(xf, zf, sx, sz, bool(cut))
            if bc is None: continue
            temperature, resistance = bc
            conductance = face/(resistance+half/k[y,x])
            i = ids[y,x]
            diagonal[i] += conductance; rhs[i] += conductance*temperature
            surfaces.append((i, conductance, temperature, resistance, face, xf, zf, cut))
    idx = np.arange(active.sum())
    rows.append(idx); cols.append(idx); values.append(diagonal)
    matrix = coo_matrix((np.concatenate(values), (np.concatenate(rows), np.concatenate(cols))),
                        shape=(len(idx),len(idx))).tocsr()
    solution = spsolve(matrix, rhs)
    error, flux, hot_surfaces = 0., 0., []
    for i, g, t, rs, face, x, z, cut in surfaces:
        q = g*(t-solution[i]); error += q
        if t == warm_temperature:
            flux += q
            if not cut: hot_surfaces.append((float(t-q*rs/face), float(x), float(z)))
    if abs(error)>1e-6*max(1,abs(flux)): raise AssertionError(f"Heat balance: {error}")
    field = np.full(k.shape,np.nan); field[active] = solution
    return dict(heat_w_per_m=float(flux), energy_error_w_per_m=float(error),
                min_hot_surface=min(hot_surfaces) if hot_surfaces else None,
                field=field, x=xc, z=zc)


def stud_wall(mesh=.005, steel=True, inner_multipor=0.):
    # 300 concrete + 100 continuous wool + CW50 wool + 12.5 plasterboard.
    # One 0.6mm C-shaped steel stud / 600mm; 50mm flanges, no through-brackets.
    mp=inner_multipor; end=.4625
    xe=axis_edges([-mp,0,.3,.4,.4006,.4494,.45,end],mesh)
    ze=axis_edges([0,.275,.2997,.3003,.325,.6],mesh)
    X,Z=np.meshgrid((xe[:-1]+xe[1:])/2,(ze[:-1]+ze[1:])/2)
    k=np.full(X.shape,.0428); k[X<0]=.047; k[(X>=0)&(X<.3)]=2.3; k[X>=.45]=.25
    metal=(((X>=.4)&(X<.45)&(abs(Z-.3)<.0003+1e-12))
           |(((X>=.4)&(X<.4006)|(X>=.4494)&(X<.45))&(abs(Z-.3)<.025)))
    if steel:k[metal]=50.
    def boundary(x,z,sx,sz,cut):
        if abs(x+mp)<1e-9:return 20.,.13
        if abs(x-end)<1e-9:return 5.,.13
        return None
    out=solve(k,xe,ze,boundary)
    return dict(U=out['heat_w_per_m']/15/.6,energy_error=out['energy_error_w_per_m'])


def floor_junction(mesh=.01, inner_multipor=0., cold_room=5., soil=0., extent=2., footing_width=.9,
                   warm_room=20.):
    # Origin is warm wall face at S.05 finished floor; normal (not stepped) footing.
    mp=inner_multipor
    footing_left,footing_right=-.15-footing_width/2,-.15+footing_width/2
    xe=axis_edges([-extent,footing_left,-.4625,-.45,-.30,0,mp,footing_right,extent],mesh)
    ze=axis_edges([-1.8,-.855,-.255,-.105,-.100,-.080,-.020,0,1.5],mesh)
    X,Z=np.meshgrid((xe[:-1]+xe[1:])/2,(ze[:-1]+ze[1:])/2)
    k=np.zeros(X.shape)
    k[Z<-.255]=2.0  # soil, not counted as mineral insulation
    k[(Z>=-.255)&(Z<-.105)]=2.3
    k[(Z>=-.855)&(Z<-.255)&(X>=footing_left)&(X<footing_right)]=2.3
    k[(Z>=-.105)&(X>=-.30)&(X<0)]=2.3
    k[(Z>=-.100)&(X>=-.45)&(X<-.30)]=.0428
    k[(Z>=-.100)&(X>=-.4625)&(X<-.45)]=.25
    # Waterproofing also continues beneath the cold-side lining: no invented
    # 5 mm air slit between that lining and the structural slab.
    k[(Z>=-.105)&(Z<-.100)&((X>=0)|(X<-.30))]=.17
    k[(X>=0)&(Z>=-.100)&(Z<-.020)]=.023*1.10
    k[(X>=0)&(Z>=-.020)&(Z<0)]=.32
    k[(X<-.4625)&(Z>=-.100)&(Z<-.080)]=.040*1.03
    k[(X<-.4625)&(Z>=-.080)&(Z<-.020)]=1.4
    if mp:k[(X>=0)&(X<mp)&(Z>=0)]=.047
    def boundary(x,z,sx,sz,cut):
        if cut:
            return (soil,0.) if z<-1.8+1e-8 else None
        if z<-.255:return soil,0.  # no enclosed soil/air cavities are intended
        return (warm_room,.25) if x>=mp-1e-8 else (cold_room,.13)
    out=solve(k,xe,ze,boundary,warm_temperature=warm_room)
    return out


def saturation(t):return 610.94*math.exp(17.625*t/(243.04+t))


def main():
    inputs=HouseInputs(Path('house2.py'));g=inputs.get
    # This junction mesh describes this particular revision. Fail rather than
    # silently re-use it after changes to the main dimensions/layers.
    for name,value in [('BASEMENT_WALL_THICKNESS',.30),('BASEMENT_SLAB_THICKNESS',.15),
        ('FOUNDATION_FOOTING_HEIGHT',.60),('BASEMENT_LINING_CONTINUOUS_WOOL',.10),
        ('BASEMENT_LINING_FRAMED_WOOL',.05),('BASEMENT_LINING_BOARD',.0125)]:
        if not math.isclose(g(name),value,abs_tol=1e-9):
            raise ValueError(f'Update junction mesh for changed {name}')
    wall_r=.13+.30/2.3+.04+g('FACADE_THICKNESS')/.7
    xps=g('INSULATION_LAMBDA_D_MAX')['perimeter_xps']
    walls={str(mm):1/(wall_r+mm/1000/xps) for mm in (120,140,160)}
    piso=.17+.02/.32+.005/.17+.15/2.3
    floors={str(factor):1/(piso+.08/(.023*factor)) for factor in (1.,1.1)}
    plain=stud_wall(steel=False)
    expected=1/(.13+.3/2.3+.15/.0428+.0125/.25+.13)
    assert abs(plain['U']-expected)<1e-9,(plain,expected)
    studs={str(mesh):stud_wall(mesh) for mesh in (.01,.005,.0025)}
    # Preliminary ISO 6946-style screw correction for an optional through-fixing.
    r_total=1/expected
    fasteners=.8*50*(math.pi*.005**2/4)*2.5/.1*((.1/.0428)/r_total)**2
    junctions={}
    fields=[]
    for mesh in (.01,.005):
        for mp in (0.,.06):
            row=floor_junction(mesh,mp)
            key=f'mesh{mesh:g}_multipor{mp:g}'
            t,x,z=row['min_hot_surface']
            junctions[key]=dict(min_warm_surface_c=t,position=[x,z],heat_w_per_m=row['heat_w_per_m'],
                surface_rh_at_room_50pct=50*saturation(20)/saturation(t),
                surface_rh_at_room_60pct=60*saturation(20)/saturation(t),
                room_rh_limit_for_surface80pct=80*saturation(t)/saturation(20),
                heat_balance_error=row['energy_error_w_per_m'])
            if mesh==.005:fields.append((mp,row))
    sensitivities={}
    for width in (.7,.9):
        for ground in (0,5):
            for mp in (0,.06):
                row=floor_junction(.01,mp,soil=ground,footing_width=width)
                sensitivities[f'footer{width:g}_soil{ground:g}_multipor{mp:g}']=row['min_hot_surface'][0]
    results=dict(method='Preliminary element/junction screening; not certified ISO 10211 or hygrothermal proof',
        source_sha256=hashlib.sha256(Path('house2.py').read_bytes()).hexdigest(),
        exterior_wall_U=walls,exterior_wall_plus60mm_multipor_U=1/(1/walls['120']+.06/.047),
        floor_layers_U=floors, stud_wall=studs, optional_fastener_U_increment=fasteners,
        lined_wall_plus60mm_multipor_U=stud_wall(inner_multipor=.06),
        junction_assumptions=dict(room_c=20,cold_room_c=5,soil_boundary_c=0,Rsi_warm=.25,
            room_width_each_side_m=2,soil_depth_m=1.8,soil_lambda=2.,concrete_lambda=2.3,
            PIR_design_lambda=.023*1.10,steel_3d_brackets_not_in_junction=True),
        floor_junctions=junctions,
        junction_sensitivities_min_surface_c=sensitivities,
        limits_comparison=dict(exterior_wall=.30,buried_floor_and_wall=.45,
            strict_wall_to_cold_basement=.30,door_to_cold_basement=1.70),
        sources=dict(requirements='https://defektybudov.vstecb.cz/wp-content/uploads/2025/11/01-DefektyBudov_2025-Subrt-WEB.pdf',
            multipor='Xella Multipor internal insulation 03/2025; conservative design lambda 0.047'))
    dest=Path('build/house2/s05_insulation_check.json');dest.write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps(results,indent=2),flush=True)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(11,4.6),layout='constrained')
    for ax,(mp,row) in zip(axes,fields):
        im=ax.pcolormesh(row['x'],row['z'],row['field'],shading='nearest',vmin=0,vmax=20,cmap='coolwarm')
        ax.set(xlim=(-.65,.5),ylim=(-.45,.65),aspect='equal',xlabel='x [m]',ylabel='z [m]',
               title='Current detail' if not mp else 'Plan B: 60 mm inner Multipor')
    fig.colorbar(im,ax=axes,label='Temperature [°C]')
    fig.savefig(dest.with_suffix('.png'),dpi=160);plt.close(fig)


if __name__=='__main__':main()
