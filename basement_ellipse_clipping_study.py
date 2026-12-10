"""Trim the ellipse-study nosings to 1 m and rebalance after trimming.

Run .venv-pdf/bin/python basement_ellipse_clipping_study.py. All cuts remove
material from the inner side; they do not extend any tread. One metre is
measured along each straight nosing, not normal to a finished handrail.
This experiment does not edit the IFC or official plans.
"""
from pathlib import Path
import argparse
import copy
import json
import math

import numpy as np
from scipy.optimize import minimize
from scipy.optimize import brentq
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

from basement_ellipse_study import solve, nose_geometry, shortest_gaps, footprint, ellipse

ROOT=Path(__file__).resolve().parent


def landing_extension(layout):
    """Level area between the rotated final nose and the original landing."""
    if not layout.get('main_lead_deg',0.):return Polygon()
    centre=np.array(layout['centre_m'])
    inner=np.array(layout.get('guide_inner_points_m',layout['inner_points_m'])[-1])
    outer=np.array(layout['outer_points_m'][-1])
    beta=np.radians(layout['outer_angles_deg'][-1])
    # Use the same curve knots as the treads to keep their shared edge exact.
    knots=np.unique(np.r_[beta,math.pi/2,np.linspace(-math.pi/2,math.pi/2,721)])
    knots=knots[(knots>=beta)&(knots<=math.pi/2)]
    arc=ellipse(*layout['outer_axes_m'],knots)+centre
    return Polygon(np.vstack((inner,outer,arc[1:])))


def trimmed_ends(inner,outer,width=1.):
    """Cap finite segments at width, keeping the outer endpoint fixed."""
    inner=np.asarray(inner,dtype=float);outer=np.asarray(outer,dtype=float)
    direction=inner-outer
    lengths=np.linalg.norm(direction,axis=1)
    if np.any(lengths<=0) or width<=0:raise ValueError('Positive nose lengths and width required')
    return outer+direction*(np.minimum(lengths,width)/lengths)[:,None]


def trim_polygons(polygons,inner,outer):
    """Intersect each original tread with the outer half-plane at its new inner edge.

    Taking an intersection preserves original ellipse fragments where a
    simple straight chord would otherwise add material inside the old hole.
    Adjacent treads retain the same shortened shared nose.
    """
    result=[]
    for k,polygon in enumerate(polygons):
        start,end=inner[k],inner[k+1]
        tangent=(end-start)/np.linalg.norm(end-start)
        normal=np.array((-tangent[1],tangent[0]))
        if ((outer[k]+outer[k+1])/2-start)@normal<0:normal=-normal
        a=start-10*tangent;b=end+10*tangent
        half_plane=Polygon((a,b,b+10*normal,a+10*normal))
        cut=polygon.intersection(half_plane)
        if cut.geom_type!='Polygon' or cut.is_empty or not cut.is_valid:
            raise ValueError('Trimming must leave one valid tread')
        result.append(cut)
    return result


def clip_layout(reference,width=1.):
    original_inner=np.array(reference['inner_points_m']);outer=np.array(reference['outer_points_m'])
    inner=trimmed_ends(original_inner,outer,width)
    original=[Polygon(coords) for coords in reference['tread_polygons_m']]
    if any(not p.is_valid for p in original):raise ValueError('Original treads must be valid')
    polygons=trim_polygons(original,inner,outer)
    centre=np.array(reference['centre_m']);local=inner-centre
    actual_angles=np.degrees(np.arctan2(-local[:,1],local[:,0]))
    main_angles=np.array(reference['main_angles_deg'])
    gaps=shortest_gaps(inner,outer);old_gaps=shortest_gaps(original_inner,outer)
    union=unary_union(polygons)
    # Check that trimming has not removed the selected walking curve.
    main_curve=ellipse(*reference['main_axes_m'],np.linspace(*np.radians(main_angles[[0,-1]]),1201))+centre
    if not union.buffer(1e-8).covers(LineString(main_curve)):
        raise ValueError('Trim removes part of the walking line')
    return dict(r2_m=reference['r2_m'],mode='clipped',clip_width_m=width,main_lead_deg=reference.get('main_lead_deg',0.),
        main_axis_reduction_m=float(reference['outer_axes_m'][0]-reference['main_axes_m'][0]),
        centre_m=reference['centre_m'],outer_axes_m=reference['outer_axes_m'],
        main_axes_m=reference['main_axes_m'],inner_axes_m=reference['inner_axes_m'],
        main_angles_deg=reference['main_angles_deg'],outer_angles_deg=reference['outer_angles_deg'],
        guide_inner_angles_deg=reference['inner_angles_deg'],actual_inner_angles_deg=actual_angles.tolist(),
        max_guide_angle_drift_deg=float(np.max(np.abs(np.array(reference['inner_angles_deg'])-main_angles))),
        max_actual_angle_drift_deg=float(np.max(np.abs(actual_angles-main_angles))),
        guide_inner_points_m=original_inner.tolist(),inner_points_m=inner.tolist(),
        outer_points_m=outer.tolist(),main_points_m=reference['main_points_m'],
        original_nose_widths_mm=(np.linalg.norm(original_inner-outer,axis=1)*1000).tolist(),
        clipped_nose_widths_mm=(np.linalg.norm(inner-outer,axis=1)*1000).tolist(),
        original_nose_gaps_mm=(old_gaps*1000).tolist(),shortest_nose_gaps_mm=(gaps*1000).tolist(),
        minimum_nose_gap_mm=float(gaps.min()*1000),
        removed_area_m2=sum(a.area-b.area for a,b in zip(original,polygons)),
        tread_polygons_m=[list(p.exterior.coords) for p in polygons],
        original_tread_polygons_m=reference['tread_polygons_m'])


def rebalance(reference,width=1.,minimum_gap=.13, *, equal_gaps=False,minimum_nose_length=None):
    """Balance final nosings, optionally giving every gap the target size.

    A rotated landing can need shorter noses near its fixed inner anchor.
    This is permitted only with an explicit minimum_nose_length override.
    """
    a,b=reference['outer_axes_m'];centre=np.array(reference['centre_m'])
    main=np.array(reference['main_points_m'])-centre
    phi=np.radians(reference['main_angles_deg']);count=len(phi)-1
    lead=math.radians(reference.get('main_lead_deg',0.))
    target=phi[:-1]+lead
    lower_width=width if minimum_nose_length is None else minimum_nose_length
    if not 0<lower_width<=width:raise ValueError('Minimum nose length must be positive and no greater than the trim width')
    def geometry(x):
        theta=np.r_[x,math.pi/2]
        inner,outer,beta,_=nose_geometry(a,b,main,theta)
        clipped=trimmed_ends(inner,outer,width)
        lengths=np.linalg.norm(outer-inner,axis=1)
        return theta,inner,outer,beta,clipped,lengths
    def constraints(x):
        theta,inner,outer,beta,clipped,lengths=geometry(x)
        normal=inner/np.array((a-1,b-1))**2;direction=main-inner
        outward=np.sum(normal*direction,axis=1)/(np.linalg.norm(normal,axis=1)*np.linalg.norm(direction,axis=1))
        gap_constraints=[] if equal_gaps else shortest_gaps(clipped,outer)-minimum_gap
        return np.r_[np.diff(theta)-1e-7,np.diff(beta)-1e-7,
                     gap_constraints,lengths[:-1]-lower_width,outward-1e-8,beta[0]+math.pi/2]
    def gap_errors(x):
        _,_,outer,_,clipped,_=geometry(x)
        return shortest_gaps(clipped,outer)-minimum_gap
    def feasible(x):
        return np.min(constraints(x))>=-1e-7 and (not equal_gaps or np.max(np.abs(gap_errors(x)))<1e-8)
    def objective(x):return float(np.sum((x-target)**2))
    starts=[np.radians(reference['inner_angles_deg'])[:-1],target,np.linspace(-.9,1.2,count)]
    if equal_gaps:
        # Find the nearest preceding inner bearing meeting the target gap,
        # starting at the fixed landing anchor. This avoids jumping to a
        # distant root on the other side of a non-monotone gap function.
        seed=[math.pi/2]
        for k in range(count-1,-1,-1):
            following=seed[-1]
            def seed_gap(t):
                x=np.r_[np.full(k,-math.pi/2),t,seed[:0:-1]]
                return gap_errors(x)[k]
            samples=np.linspace(following-1e-7,-math.pi/2,501)
            previous=samples[0];error=seed_gap(previous)
            for value in samples[1:]:
                next_error=seed_gap(value)
                if error*next_error<=0:
                    seed.append(brentq(seed_gap,value,previous,xtol=1e-13));break
                previous,error=value,next_error
            else:raise ValueError('No equal-gap seed found from the landing')
        starts.insert(0,np.array(seed[::-1])[:-1])
    solver_constraints=[dict(type='ineq',fun=constraints)]
    if equal_gaps:solver_constraints.append(dict(type='eq',fun=gap_errors))
    best=None
    for start in starts:
        # Preserve a feasible starting layout if a local solve cannot improve it.
        if feasible(start) and(best is None or objective(start)<objective(best)):
            best=start.copy()
        fit=minimize(objective,start,method='SLSQP',bounds=[(-math.pi/2,math.pi/2)]*count,
            constraints=solver_constraints,options=dict(maxiter=800,ftol=1e-11))
        if feasible(fit.x) and(best is None or objective(fit.x)<objective(best)):
            best=fit.x.copy()
    if best is None:raise ValueError('No feasible clipped layout found')
    theta,inner,outer,beta,_,_=geometry(best)
    polygons=footprint(a,b,theta,beta,inner,outer)
    result={key:copy.deepcopy(reference[key]) for key in
        ('r2_m','centre_m','outer_axes_m','main_axes_m','inner_axes_m',
         'main_angles_deg','main_points_m','count','going_m')}
    result['feasible']=True
    result['main_lead_deg']=reference.get('main_lead_deg',0.)
    result['main_axis_reduction_m']=reference['outer_axes_m'][0]-reference['main_axes_m'][0]
    result['equal_gaps']=equal_gaps
    result['minimum_nose_length_m']=lower_width
    result.update(mode='guide_for_rebalanced_clip',inner_angles_deg=np.degrees(theta).tolist(),
        outer_angles_deg=np.degrees(beta).tolist(),inner_points_m=(inner+centre).tolist(),
        outer_points_m=(outer+centre).tolist(),
        tread_polygons_m=[list((np.array(p.exterior.coords)+centre)) for p in polygons])
    gaps=shortest_gaps(inner,outer);chords=np.linalg.norm(np.diff(inner,axis=0),axis=1)
    result.update(shortest_nose_gaps_mm=(gaps*1000).tolist(),minimum_nose_gap_mm=float(gaps.min()*1000),
        inner_chords_mm=(chords*1000).tolist(),minimum_inner_chord_mm=float(chords.min()*1000),
        angle_drift_deg=np.degrees(theta-phi).tolist(),
        max_angle_drift_deg=float(np.max(np.abs(np.degrees(theta-phi)))),
        rms_angle_drift_deg=float(np.sqrt(np.mean(np.degrees(theta-phi)**2))),
        extra_inner_entry_angle_deg=float(min(0,np.degrees(theta[0]))),
        footprint_bounds_m=list(unary_union(polygons).bounds))
    result['footprint_bounds_m']=[float(value+centre[k%2]) for k,value in enumerate(result['footprint_bounds_m'])]
    # Convert NumPy coordinate scalars before JSON export.
    result['tread_polygons_m']=[[[float(x),float(y)] for x,y in coords] for coords in result['tread_polygons_m']]
    result['optimization']='Least squared drift from prescribed lead; final nose gaps constrained; deterministic multistart'
    return result,clip_layout(result,width)


def draw_panel(ax,layout,title, *, reference=None,clipped=False):
    from matplotlib.patches import Polygon as Patch,Rectangle
    ax.add_patch(Rectangle((0,0),1,1,facecolor='#d9ead3',edgecolor='.4'))
    ax.add_patch(Rectangle((0,1),1,2.1,facecolor='#eee',edgecolor='.5'))
    for y in np.arange(1,3.11,.27):ax.plot([0,1],[y,y],color='.7',lw=.6)
    centre=np.array(layout['centre_m'])
    if layout.get('main_lead_deg',0.):
        # The rotated last nose bounds an extension of the level landing.
        # Keep the inner endpoint fixed; do not extend a short final nose.
        ax.add_patch(Patch(np.array(landing_extension(layout).exterior.coords),facecolor='#d9ead3',edgecolor='black',lw=.7))
    for axes,col in ((layout['outer_axes_m'],'black'),(layout['inner_axes_m'],'#b46c13')):
        arc=ellipse(*axes,np.linspace(-math.pi/2,math.pi/2,721))+centre
        ax.plot(arc[:,0],arc[:,1],':',color=col,lw=1,alpha=.5)
    if clipped:
        for coords in layout['original_tread_polygons_m']:
            ax.add_patch(Patch(np.array(coords),facecolor='#e69a9a',edgecolor='none',alpha=.6))
    for k,coords in enumerate(layout['tread_polygons_m'],1):
        poly=Polygon(coords);ax.add_patch(Patch(np.array(coords),facecolor='#f6dca5',edgecolor='black',lw=.7))
        p=poly.representative_point();ax.text(p.x,p.y,str(k),ha='center',va='center',fontsize=9)
    inner=np.array(layout['inner_points_m']);outer=np.array(layout['outer_points_m'])
    ax.plot(inner[:,0],inner[:,1],'o',color='#b46c13',ms=3)
    if clipped:
        guide=np.array(layout['guide_inner_points_m']);ax.plot(guide[:,0],guide[:,1],'x',color='#aa4444',ms=3)
    phi=np.radians(layout['main_angles_deg']);main_arc=ellipse(*layout['main_axes_m'],np.linspace(phi[0],phi[-1],501))+centre
    ax.plot(main_arc[:,0],main_arc[:,1],color='#1768ab',lw=2)
    main=np.array(layout['main_points_m']);ax.plot(main[:,0],main[:,1],'o',color='#1768ab',ms=3)
    ax.plot([0,0,2.2,2.2],[3.1,0,0,3.1],color='black',lw=1.2)
    widths=(np.array(layout['clipped_nose_widths_mm']) if clipped else np.linalg.norm(inner-outer,axis=1)*1000)
    gap=layout['minimum_nose_gap_mm']
    width_label=(f'Nosing length {widths.mean():.0f} mm' if np.ptp(widths)<1e-5
                 else f'Nosing lengths {widths.min():.0f}–{widths.max():.0f} mm')
    gap_label=(f'All {len(inner)-1} nosing gaps {gap:.0f} mm' if layout.get('equal_gaps',False)
               else f'Shortest gap {gap:.0f} mm')
    ax.set_title(title+f'\n{width_label}\n{gap_label}',fontsize=9)
    ax.set_aspect('equal');ax.set_xlim(-.1,2.3);ax.set_ylim(-.1,2.8)
    ax.set_xlabel('x [m]');ax.set_ylabel('y [m] — garden ↑');ax.grid(alpha=.12)


def render_balanced(layout,prefix,minimum_gap):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8.27,11.69))
    draw_panel(ax,layout,'Rebalanced with trimming included',clipped=True)
    lead=layout.get('main_lead_deg',0.)
    fig.suptitle(f"Ellipse stair experiment — r2 = {layout['r2_m']:.2f} m"+
                 (f'\nMiddle-curve lead at landing: {lead:g}°' if lead else ''),fontsize=16)
    reduction=layout['outer_axes_m'][0]-layout['main_axes_m'][0]
    fig.text(.5,.92,f'Middle semi-axes: {layout["main_axes_m"][0]:.2f} × {layout["main_axes_m"][1]:.2f} m '
             f'(outer minus {reduction*100:.0f} cm)',ha='center',fontsize=10)
    # Subtracting the same amount from ellipse axes is not a true parallel
    # offset; show the actual shortest distance so the drawing is explicit.
    outer_curve=LineString(ellipse(*layout['outer_axes_m'],np.linspace(-math.pi,math.pi,14401)))
    phi=np.radians(layout['main_angles_deg'])
    points=ellipse(*layout['main_axes_m'],np.linspace(phi[0],phi[-1],1001))
    offsets=[outer_curve.distance(Point(p))*1000 for p in points]
    fig.text(.5,.895,f'Normal distance to outer ellipse: {min(offsets):.0f}–{max(offsets):.0f} mm '
             '(the ellipses are not parallel curves)',ha='center',fontsize=9)
    main=np.array(layout['main_points_m'])
    going=float(np.mean(np.linalg.norm(np.diff(main,axis=0),axis=1))*1000)
    widths=np.array(layout['clipped_nose_widths_mm'])
    width_label=(f'{widths.mean():,.0f} mm nosings' if np.ptp(widths)<1e-5 else
                 f'{widths.min():.0f}–{widths.max():.0f} mm nosings')
    fig.text(.5,.035,f'{len(main)-1} goings × {going:.0f} mm · {width_label} · minimum gap {minimum_gap*1000:.0f} mm\n'
             'Geometric trial; official house model unchanged.',ha='center',fontsize=11)
    fig.tight_layout(rect=(0,.10,1,.90))
    prefix.parent.mkdir(parents=True,exist_ok=True)
    for suffix in ('.pdf','.svg','.png'):fig.savefig(prefix.with_suffix(suffix),dpi=170)
    plt.close(fig)


def render(original,clipped,rebalanced,prefix,rows,minimum_gap=.13):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,3,figsize=(11.69,8.27))
    for ax,result,title,is_clip in zip(axes,(original,clipped,rebalanced),
            (f'Original: inner chords ≥{minimum_gap*1000:.0f} mm','Same noses, trimmed to 1 m','Rebalanced with trimming included'),(False,True,True)):
        draw_panel(ax,result,title,clipped=is_clip)
    fig.suptitle(f"Inner-side clipping — outer ellipse 1.20 × {original['r2_m']:.2f} m",fontsize=14)
    fig.tight_layout(rect=(0,.21,1,.95))
    table_ax=fig.add_axes((.10,.06,.80,.10));table_ax.axis('off')
    table_ax.table(cellText=rows,colLabels=['r2 [m]','Gap before [mm]','After trim [mm]',
        'After rebalance [mm]',f'{minimum_gap*1000:.0f} mm gap: no trim',f'{minimum_gap*1000:.0f} mm gap: with trim'],cellLoc='center',loc='center')
    main=np.array(original['main_points_m'])
    going=np.mean(np.linalg.norm(np.diff(main,axis=0),axis=1))*1000
    fig.text(.5,.015,f'Red = material removed. Blue = main ellipse, {len(main)-1} × {going:.0f} mm chords.\n'
        'One metre is along each nosing; the new inner edge is not an ellipse or a constant-clear-width boundary. Study only.',
        ha='center',fontsize=8)
    prefix.parent.mkdir(parents=True,exist_ok=True)
    for suffix in ('.pdf','.svg','.png'):fig.savefig(prefix.with_suffix(suffix),dpi=170)
    plt.close(fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--r2',type=float,default=1.5)
    parser.add_argument('--width',type=float,default=1.)
    parser.add_argument('--main-offset',type=float,default=.33,help='Reduction of each middle-ellipse semi-axis in metres')
    parser.add_argument('--going',type=float,default=.29,help='Chord length between successive middle-ellipse nosings in metres')
    parser.add_argument('--min-gap',type=float,default=.13,help='Shortest final nosing gap in metres')
    parser.add_argument('--main-lead',type=float,default=0.,help='Middle-curve lead at landing in degrees; inner endpoint stays fixed')
    parser.add_argument('--equal-gaps',action='store_true',help='Make every final nose gap equal to --min-gap')
    parser.add_argument('--minimum-nose-length',type=float,help='Allow noses shorter than the trim width, down to this length in metres')
    parser.add_argument('--single',action='store_true',help='Draw only the rebalanced variant at the requested r2')
    parser.add_argument('--output',type=Path,default=ROOT/'build/house2/basement_ellipse_clipping_study')
    args=parser.parse_args()
    if args.min_gap<=0:parser.error('--min-gap must be positive')
    if not 0<args.main_offset<1:parser.error('--main-offset must be between zero and 1 m')
    if args.going<=0:parser.error('--going must be positive')
    results=[];rows=[]
    for r2 in dict.fromkeys([args.r2] if args.single else [args.r2,1.65,1.8]):
        options=dict(going=args.going,main_axis_reduction=args.main_offset,
                     minimum_inner=args.min_gap,main_lead_deg=args.main_lead)
        original=solve(r2,mode='inner_chord',**options)
        strict=solve(r2,mode='shortest_nose',**options)
        if not original['feasible'] or not strict['feasible']:
            raise ValueError(f'No feasible seed found at r2={r2:g} m for gap {args.min_gap:g} m')
        clipped=clip_layout(original,args.width)
        guide,balanced=rebalance(strict,args.width,args.min_gap,equal_gaps=args.equal_gaps,
                                 minimum_nose_length=args.minimum_nose_length)
        balanced['equal_gaps']=args.equal_gaps
        balanced['minimum_nose_length_m']=guide['minimum_nose_length_m']
        if args.main_lead:
            balanced['landing_extension_polygon_m']=[list(p) for p in landing_extension(balanced).exterior.coords]
        row=[f'{r2:.2f}',f"{original['minimum_nose_gap_mm']:.1f}",f"{clipped['minimum_nose_gap_mm']:.1f}",
             f"{balanced['minimum_nose_gap_mm']:.1f}",f"{strict['max_angle_drift_deg']:.1f}°",f"{balanced['max_guide_angle_drift_deg']:.1f}°"]
        rows.append(row)
        results.append(dict(r2_m=r2,original=original,clipped=clipped,
                            rebalance_guide=guide,rebalanced_clip=balanced))
    base=results[0]
    if args.single:render_balanced(base['rebalanced_clip'],args.output,args.min_gap)
    else:render(base['original'],base['clipped'],base['rebalanced_clip'],args.output,rows,args.min_gap)
    payload=dict(official_model_changed=False,clip_width_m=args.width,minimum_gap_m=args.min_gap,main_lead_deg=args.main_lead,
        main_axis_reduction_m=args.main_offset,going_m=args.going,
        equal_gaps=args.equal_gaps,minimum_nose_length_m=args.minimum_nose_length,
        scope='Plan geometry; nosing length, not normal clear passage width; no structural/headroom/railing approval',results=results)
    args.output.with_suffix('.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n')
    for row in rows:print(row)
    print(args.output.with_suffix('.pdf'))


if __name__=='__main__':main()
