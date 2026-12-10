"""Experimental stair layout on three concentric ellipses; no IFC edits.

Examples:
  .venv-pdf/bin/python basement_ellipse_study.py
  .venv-pdf/bin/python basement_ellipse_study.py --r2 1.65 --going .29

Six goings / seven rises are retained as a geometric assumption. Anchor the
last nose at 90 degrees, find equal main-ellipse chords backwards, and choose
inner bearings by constrained least-squares angle drift. All angles are true
bearings from the common centre, not the ellipse's eccentric parameter.
Noses are straight:
from the inner point, through the main point, to the outer ellipse intersection.

The first parameters may be negative: the entry then extends gardenward of
its ellipse centre. The selected ellipse portions, rather than a compulsory
quarter-ellipse, determine the actual stair footprint. This is a plan study,
not a regulatory, headroom, railing or structural assessment.
"""
from pathlib import Path
import argparse
import csv
import json
import math

import numpy as np
from scipy.optimize import brentq, minimize
from scipy.special import ellipe
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parent
OUTER_X_RADIUS=1.20
MAIN_AXIS_REDUCTION=.33
INNER_AXIS_REDUCTION=1.00
ROOM_WIDTH=2.20


def ellipse(a,b,theta):
    """Point on an ellipse at a true clockwise polar bearing from +x."""
    theta=np.asarray(theta)
    cosine,sine=np.cos(theta),np.sin(theta)
    radius=1/np.sqrt((cosine/a)**2+(sine/b)**2)
    return np.stack((radius*cosine,-radius*sine),axis=-1)


def main_angles(a,b,count,going, *, end_angle=math.pi/2):
    angles=[end_angle]
    for _ in range(count):
        previous=ellipse(a,b,angles[-1])
        angles.append(brentq(lambda t:np.linalg.norm(ellipse(a,b,t)-previous)-going,
            angles[-1]-math.pi/2,angles[-1]-1e-10,xtol=1e-13))
    return np.array(angles[::-1])


def nose_geometry(a,b,main_points,inner_angles):
    inner=ellipse(a-INNER_AXIS_REDUCTION,b-INNER_AXIS_REDUCTION,inner_angles)
    direction=main_points-inner
    scale=np.array((a,b))
    aa=np.sum((direction/scale)**2,axis=1)
    bb=2*np.sum(inner*direction/scale**2,axis=1)
    cc=np.sum((inner/scale)**2,axis=1)-1
    extent=(-bb+np.sqrt(np.maximum(0,bb*bb-4*aa*cc)))/(2*aa)
    outer=inner+extent[:,None]*direction
    outer_angles=np.unwrap(np.arctan2(-outer[:,1],outer[:,0]))
    return inner,outer,outer_angles,extent


def shortest_gaps(inner,outer):
    return np.array([LineString((i,o)).distance(LineString((j,p)))
        for i,o,j,p in zip(inner,outer,inner[1:],outer[1:])])


def footprint(a,b,inner_angles,outer_angles,inner,outer):
    # Shared curve knots avoid gaps between neighbouring faceted treads.
    inner_knots=np.unique(np.r_[inner_angles,np.linspace(-math.pi/2,math.pi/2,721)])
    outer_knots=np.unique(np.r_[outer_angles,np.linspace(-math.pi/2,math.pi/2,721)])
    polygons=[]
    for k in range(len(inner_angles)-1):
        outer_ts=outer_knots[(outer_knots>=outer_angles[k]-1e-10)&(outer_knots<=outer_angles[k+1]+1e-10)]
        inner_ts=inner_knots[(inner_knots>=inner_angles[k]-1e-10)&(inner_knots<=inner_angles[k+1]+1e-10)]
        outer_arc=ellipse(a,b,outer_ts);inner_arc=ellipse(a-1,b-1,inner_ts[::-1])
        # The arc endpoints are the corresponding straight-nose endpoints.
        points=np.vstack((outer_arc,inner_arc))
        polygons.append(Polygon(points))
    return polygons


def solve(r2=1.50, *, count=6, going=.29, minimum_inner=.13, mode='inner_chord', main_lead_deg=0.,
          main_axis_reduction=MAIN_AXIS_REDUCTION):
    a,b=OUTER_X_RADIUS,float(r2)
    if b<=INNER_AXIS_REDUCTION or count<1 or going<=0 or minimum_inner<=0:
        raise ValueError('Positive dimensions are required; r2 must exceed 1 m')
    if mode not in {'inner_chord','shortest_nose'}:
        raise ValueError('Unknown inner-width criterion')
    if not 0<main_axis_reduction<INNER_AXIS_REDUCTION:
        raise ValueError('Main-axis reduction must be between zero and the inner-axis reduction')
    ia,ib=a-1,b-1
    ma,mb=a-main_axis_reduction,b-main_axis_reduction
    if not 0<=main_lead_deg<90:raise ValueError('Main lead must be between 0 and 90 degrees')
    phi=main_angles(ma,mb,count,going,end_angle=math.pi/2-math.radians(main_lead_deg))
    if phi[0]<-math.pi/2:
        raise ValueError('Requested goings extend beyond the right half of the main ellipse')
    main=ellipse(ma,mb,phi)

    def measured(theta):
        ins,outs,_,_=nose_geometry(a,b,main,theta)
        return (np.linalg.norm(np.diff(ins,axis=0),axis=1) if mode=='inner_chord'
                else shortest_gaps(ins,outs))

    def constraints(x):
        theta=np.r_[x,math.pi/2]
        ins,outs,beta,extent=nose_geometry(a,b,main,theta)
        direction=main-ins
        normal=ins/np.array((ia,ib))**2
        outward=np.sum(normal*direction,axis=1)/(np.linalg.norm(normal,axis=1)*np.linalg.norm(direction,axis=1))
        return np.r_[np.diff(theta)-1e-7,np.diff(beta)-1e-7,
                     measured(theta)-minimum_inner,beta[0]+math.pi/2,
                     extent-1,outward-1e-8]

    def objective(x):return float(np.sum((x-phi[:-1])**2))

    # Greedy backwards seed: find the nearest previous inner angle meeting
    # the chosen gap, then refine all angles jointly. Other starts reduce
    # sensitivity to the nonsmooth segment-distance constraints.
    seed=[math.pi/2]
    for k in range(count-1,-1,-1):
        following=seed[-1]
        def seed_gap(t):
            theta=np.r_[np.full(k,-math.pi/2),t,seed[::-1]]
            ins,outs,_,_=nose_geometry(a,b,main,theta)
            if mode=='inner_chord':gap=np.linalg.norm(ins[k+1]-ins[k])
            else:gap=LineString((ins[k],outs[k])).distance(LineString((ins[k+1],outs[k+1])))
            return gap-minimum_inner-1e-5
        samples=np.linspace(following-1e-6,-math.pi/2,201)
        previous=samples[0];previous_error=seed_gap(previous)
        for t in samples[1:]:
            error=seed_gap(t)
            if previous_error*error<=0:
                seed.append(brentq(seed_gap,t,previous,xtol=1e-13));break
            previous,previous_error=t,error
        else:seed.append(max(-math.pi/2,following-.3))
    seed=np.array(seed[::-1])
    best=None; attempts=[]
    starts=(np.clip(phi[:-1],-math.pi/2,math.pi/2),seed[:-1],np.linspace(-.9,1.2,count))
    for start in starts:
        result=minimize(objective,start,method='SLSQP',bounds=[(-math.pi/2,math.pi/2)]*count,
            constraints=[dict(type='ineq',fun=constraints)],options=dict(maxiter=800,ftol=1e-11))
        residual=float(np.min(constraints(result.x)))
        attempts.append(dict(success=bool(result.success),message=str(result.message),constraint_residual=residual))
        if residual>=-1e-7 and (best is None or objective(result.x)<objective(best.x)):
            best=result
    base=dict(r2_m=b,mode=mode,feasible=best is not None,count=count,going_m=going,main_lead_deg=main_lead_deg,
        main_axis_reduction_m=main_axis_reduction,
        minimum_requested_m=minimum_inner,outer_axes_m=[a,b],main_axes_m=[ma,mb],inner_axes_m=[ia,ib],
        main_angles_deg=np.degrees(phi).tolist(),solver_attempts=attempts,
        optimization='Least squared angle drift, SLSQP with three deterministic starts; no global-optimum proof')
    if best is None:return base
    theta=np.r_[best.x,math.pi/2]
    ins,outs,beta,extent=nose_geometry(a,b,main,theta)
    polygons=footprint(a,b,theta,beta,ins,outs)
    if any(not p.is_valid or p.area<=0 for p in polygons):
        base.update(feasible=False,failure='Invalid tread polygon');return base
    united=unary_union(polygons)
    overlap=sum(p.area for p in polygons)-united.area
    if overlap>1e-8:
        base.update(feasible=False,failure='Tread polygons overlap');return base
    # Local plan coordinates: front wall y=0, left arm x=0..1 m.
    centre=np.array((ROOM_WIDTH-a,b))
    transformed=[Polygon(np.array(p.exterior.coords)+centre) for p in polygons]
    full_angles=np.linspace(-math.pi,math.pi,2881)
    outer_curve=LineString(ellipse(a,b,full_angles))
    inner_curve=LineString(ellipse(ia,ib,full_angles))
    main_samples=ellipse(ma,mb,np.linspace(phi[0],phi[-1],501))
    offsets=np.array([outer_curve.distance(Point(p)) for p in main_samples])
    inner_chords=np.linalg.norm(np.diff(ins,axis=0),axis=1)
    gaps=shortest_gaps(ins,outs)
    used_outer=LineString(ellipse(a,b,np.linspace(beta[0],beta[-1],1801)))
    used_inner=LineString(ellipse(ia,ib,np.linspace(theta[0],theta[-1],1801)))
    return dict(**base,centre_m=centre.tolist(),inner_angles_deg=np.degrees(theta).tolist(),
        outer_angles_deg=np.degrees(beta).tolist(),angle_drift_deg=np.degrees(theta-phi).tolist(),
        max_angle_drift_deg=float(np.max(np.abs(np.degrees(theta-phi)))),
        rms_angle_drift_deg=float(np.sqrt(np.mean(np.degrees(theta-phi)**2))),
        walking_chords_mm=(np.linalg.norm(np.diff(main,axis=0),axis=1)*1000).tolist(),
        inner_chords_mm=(inner_chords*1000).tolist(),shortest_nose_gaps_mm=(gaps*1000).tolist(),
        minimum_inner_chord_mm=float(np.min(inner_chords)*1000),
        minimum_nose_gap_mm=float(np.min(gaps)*1000),
        main_to_outer_normal_distance_mm=[float(offsets.min()*1000),float(offsets.max()*1000)],
        minimum_full_ellipse_spacing_mm=float(outer_curve.distance(inner_curve)*1000),
        minimum_used_curve_spacing_mm=float(used_outer.distance(used_inner)*1000),
        inner_tip_curvature_radius_mm=float(ia**2/ib*1000),
        inner_quarter_arc_m=float(max(ia,ib)*ellipe(1-(min(ia,ib)/max(ia,ib))**2)),
        extra_inner_entry_angle_deg=float(min(0,np.degrees(theta[0]))),
        inner_points_m=(ins+centre).tolist(),main_points_m=(main+centre).tolist(),outer_points_m=(outs+centre).tolist(),
        tread_polygons_m=[list(p.exterior.coords) for p in transformed],
        footprint_bounds_m=list(unary_union(transformed).bounds),overlap_area_m2=float(overlap))


def draw_layout(ax,result, *, title, show_drift=False):
    from matplotlib.patches import Polygon as Patch, Rectangle
    a,b=result['outer_axes_m'];cx=ROOM_WIDTH-a;cy=b
    ax.add_patch(Rectangle((0,0),cx,1,facecolor='#d9ead3',edgecolor='.4',label='Level landing (schematic)'))
    ax.add_patch(Rectangle((0,1),cx,2.2,facecolor='#eeeeee',edgecolor='.5',alpha=.6))
    for y in np.arange(1,3.21,.27):ax.plot([0,cx],[y,y],color='.7',lw=.6)
    ax.text(cx/2,2.75,'Upper arm\n1.00 m',ha='center',fontsize=8,color='.4')
    centre=np.array((cx,cy))
    for axes,colour,label in ((result['outer_axes_m'],'#222222','Outer ellipse'),
                              (result['main_axes_m'],'#1768ab','Main ellipse'),
                              (result['inner_axes_m'],'#b46c13','Inner ellipse')):
        arc=ellipse(*axes,np.linspace(-math.pi/2,math.pi/2,721))+centre
        ax.plot(arc[:,0],arc[:,1],color=colour,lw=1,ls=':',alpha=.6,label=label)
    if result['feasible']:
        for k,coords in enumerate(result['tread_polygons_m'],1):
            p=Polygon(coords);ax.add_patch(Patch(np.array(p.exterior.coords),facecolor='#f6dca5',edgecolor='none',alpha=.8))
            point=p.representative_point();ax.text(point.x,point.y,str(k),ha='center',va='center',fontsize=9)
        ins=np.array(result['inner_points_m']);outs=np.array(result['outer_points_m']);main=np.array(result['main_points_m'])
        phi=np.radians(result['main_angles_deg']);theta=np.radians(result['inner_angles_deg'])
        beta=np.radians(result['outer_angles_deg'])
        used_outer=ellipse(*result['outer_axes_m'],np.linspace(beta[0],beta[-1],501))+centre
        used_inner=ellipse(*result['inner_axes_m'],np.linspace(theta[0],theta[-1],501))+centre
        ax.plot(used_outer[:,0],used_outer[:,1],color='black',lw=1.3)
        ax.plot(used_inner[:,0],used_inner[:,1],color='#b46c13',lw=1.5)
        for k,(i,o) in enumerate(zip(ins,outs)):
            ax.plot([i[0],o[0]],[i[1],o[1]],color='black',lw=1)
            if show_drift and k<len(ins)-1:
                same=ellipse(*result['inner_axes_m'],phi[k])+centre
                ax.plot(same[0],same[1],'o',ms=4,mfc='white',mec='.6')
                correction=ellipse(*result['inner_axes_m'],np.linspace(theta[k],phi[k],40))+centre
                ax.plot(correction[:,0],correction[:,1],color='#b46c13',ls=':',lw=1.5)
        ax.plot(ins[:,0],ins[:,1],'o',color='#b46c13',ms=4)
        main_arc=ellipse(*result['main_axes_m'],np.linspace(phi[0],math.pi/2,501))+centre
        ax.plot(main_arc[:,0],main_arc[:,1],color='#1768ab',lw=2)
        ax.plot(main[:,0],main[:,1],'o',color='#1768ab',ms=4)
        subtitle=(f"inner chord min {result['minimum_inner_chord_mm']:.0f} mm; nose gap min {result['minimum_nose_gap_mm']:.0f} mm\n"
                  f"maximum angle change {result['max_angle_drift_deg']:.1f}°")
    else:subtitle='No feasible solution found within the selected angle limits'
    ax.plot([0,0,ROOM_WIDTH,ROOM_WIDTH],[3.25,0,0,3.25],color='black',lw=1.4)
    ax.plot(cx,cy,'+',color='red',ms=7);ax.text(cx-.03,cy+.05,'C',ha='right',color='red',fontsize=9)
    ax.set_title(title+'\n'+subtitle,fontsize=9)
    ax.set_aspect('equal');ax.set_xlim(-.12,2.35);ax.set_ylim(-.12,3.27)
    ax.set_xlabel('x [m]');ax.set_ylabel('y [m] — garden ↑');ax.grid(alpha=.14)


def render(results,base_r2,prefix):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    prefix.parent.mkdir(parents=True,exist_ok=True)
    baseline=[r for r in results if abs(r['r2_m']-base_r2)<1e-8]
    strict=[r for r in results if r['mode']=='shortest_nose']
    with PdfPages(prefix.with_suffix('.pdf')) as pdf:
        fig,axes=plt.subplots(1,2,figsize=(11.69,8.27))
        for ax,result,title in zip(axes,baseline,('130 mm chords on the inner ellipse','130 mm shortest gaps between straight noses')):
            draw_layout(ax,result,title=title,show_drift=True)
        fig.suptitle(f'Three-ellipse stair experiment — outer radii 1.20 × {base_r2:.2f} m',fontsize=14)
        fig.text(.5,.035,'Six 290 mm goings on the main ellipse; inner angles adjusted by least squares.\n'
                 'Hollow grey marks = inner points before adjustment. Dashed orange arcs = angle corrections.\n'
                 'Geometric study only. Railings, headroom and the official house model are not changed.',ha='center',fontsize=9)
        fig.tight_layout(rect=(0,.13,1,.95));pdf.savefig(fig)
        fig.savefig(prefix.with_suffix('.svg'));fig.savefig(prefix.with_suffix('.png'),dpi=170);plt.close(fig)
        fig,axes=plt.subplots(1,len(strict),figsize=(11.69,8.27),squeeze=False)
        for ax,result in zip(axes[0],strict):
            draw_layout(ax,result,title=f"r2 = {result['r2_m']:.2f} m — shortest nose gaps ≥130 mm")
        rows=[]
        for r in strict:
            rows.append([f"{r['r2_m']:.2f}",
                f"{r['inner_angles_deg'][0]:+.1f}°" if r['feasible'] else '—',
                f"{r['max_angle_drift_deg']:.1f}°" if r['feasible'] else '—',
                f"{r['minimum_nose_gap_mm']:.0f}" if r['feasible'] else 'not found',
                f"{r['minimum_used_curve_spacing_mm']:.0f}" if r['feasible'] else '—',
                f"{r['inner_tip_curvature_radius_mm']:.0f}" if r['feasible'] else '—'])
        fig.suptitle('Tuning the long radius — fixed 1.20 m outside x radius',fontsize=14)
        fig.text(.5,.018,'Negative starting angle extends the entry gardenward of the ellipse centre. Last nose fixed at 90°.',ha='center',fontsize=9)
        fig.tight_layout(rect=(0,.21,1,.94))
        table=fig.add_axes((.10,.045,.80,.115));table.axis('off')
        table.table(cellText=rows,colLabels=['r2 [m]','Inner start','Max bearing drift','Min nose gap [mm]',
                    'Min curve spacing [mm]','Inner tip R [mm]'],loc='center',cellLoc='center')
        pdf.savefig(fig)
        fig.savefig(prefix.with_name(prefix.name+'_radius_sweep').with_suffix('.svg'))
        fig.savefig(prefix.with_name(prefix.name+'_radius_sweep').with_suffix('.png'),dpi=170);plt.close(fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--r2',type=float,default=1.5)
    parser.add_argument('--compare-r2',type=float,nargs='*',default=[1.65,1.8])
    parser.add_argument('--steps',type=int,default=6,help='Number of goings/treads, excluding the landing')
    parser.add_argument('--going',type=float,default=.29)
    parser.add_argument('--min-inner',type=float,default=.13)
    parser.add_argument('--output',type=Path,default=ROOT/'build/house2/basement_ellipse_study')
    args=parser.parse_args()
    results=[solve(args.r2,count=args.steps,going=args.going,minimum_inner=args.min_inner,mode='inner_chord')]
    for r2 in dict.fromkeys([args.r2,*args.compare_r2]):
        results.append(solve(r2,count=args.steps,going=args.going,minimum_inner=args.min_inner,mode='shortest_nose'))
    payload=dict(official_model_changed=False,units='m unless otherwise stated',
        assumptions=['Six goings / seven rises retained by default','Local front wall y=0; 2.20 m clear room width',
                     'Angles are true polar bearings from the common centre, not eccentric parameters',
                     'Upper arm schematic width 1.00 m; outer x radius 1.20 m',
                     'Last main and inner parameters fixed at 90 degrees; starting angles may be negative',
                     'Subtracting semi-axes is not a true constant-normal-offset ellipse',
                     'No railing deductions, headroom, structure or fire assessment'],results=results)
    render(results,args.r2,args.output)
    args.output.with_suffix('.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n')
    with args.output.with_suffix('.csv').open('w',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['r2_m','mode','nose','main_angle_deg','inner_angle_deg','outer_angle_deg','inner_chord_to_next_mm','shortest_nose_gap_to_next_mm'])
        for result in results:
            if not result['feasible']:continue
            for k,(a,b,c) in enumerate(zip(result['main_angles_deg'],result['inner_angles_deg'],result['outer_angles_deg'])):
                writer.writerow([result['r2_m'],result['mode'],k,a,b,c,
                    result['inner_chords_mm'][k] if k<args.steps else '',result['shortest_nose_gaps_mm'][k] if k<args.steps else ''])
    for r in results:
        if r['feasible']:
            print(f"r2 {r['r2_m']:.2f} / {r['mode']}: inner chord {r['minimum_inner_chord_mm']:.1f} mm, "
                  f"shortest nose {r['minimum_nose_gap_mm']:.1f} mm, max drift {r['max_angle_drift_deg']:.1f}°")
        else:print(f"r2 {r['r2_m']:.2f} / {r['mode']}: no feasible solution found")
    print(args.output.with_suffix('.pdf'))


if __name__=='__main__':main()
