"""Compare a two-tread pre-rotated landing without changing official plans.

Run .venv-pdf/bin/python basement_landing_option.py. The optional layout has
six treads/seven rises, rebalanced for a 150 mm shortest gap between noses.
Checks cover its walking line against current overhead IFC bodies; they are
not a complete stair, guard, connection or fire-resistance assessment.
"""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import hashlib
import json
import runpy
import sys

import ifcopenshell.geom
import ifcopenshell.util.shape
import numpy as np
from shapely.geometry import LineString, Point
from ifc_utils import House
from stair_components import rounded_winder_layout
from stair_headroom import vertical_hits, profile_hits

ROOT=Path(__file__).resolve().parent


def softened_landing_corner(trial, upper_flight_right, upper_centre_x):
    """Plan-only corner study: fill the notch inside the available flight gap.

    A 600 mm swept corridor illustrates one route, rather than a normative
    body model or a requirement to follow that route. No tread is cut away.
    """
    from shapely.geometry import box
    from shapely.ops import unary_union
    _,y0,split,landing_y=trial['original_landing'].bounds
    radius=min(.10,split-upper_flight_right-.02)
    if radius <= 0:
        raise ValueError('No space for the rounded return beside the upper flight')
    centre=np.array((split-radius,landing_y+radius))
    fill=box(split-radius,landing_y,split,landing_y+radius).difference(
        Point(centre).buffer(radius,quad_segs=32))
    landing=trial['retained'].union(fill)
    angle=np.linspace(-np.pi/2,0,33)
    arc=centre+(radius+.03)*np.column_stack((np.cos(angle),np.sin(angle)))
    rail=np.array([(upper_flight_right-.03,landing_y-.03),*arc,
                   (split+.03,trial['boundaries'][-1][0][1])])
    # Continue forward after the last rise, then make the level turn.
    body_radius=.30
    entry_x=split+.06+body_radius+.01
    turn_y=landing_y-body_radius-.02
    vertical_radius=min(.30,turn_y-y0-.06-body_radius-.02)
    if vertical_radius <= 0:
        raise ValueError('No room for the illustrative landing turn')
    theta=np.linspace(0,np.pi,201)
    route=np.column_stack(((entry_x+upper_centre_x)/2
                          +(entry_x-upper_centre_x)/2*np.cos(theta),
                          turn_y-vertical_radius*np.sin(theta)))
    corridor=LineString(route).buffer(body_radius)
    upper_footprint=box(2*upper_centre_x-upper_flight_right,landing_y,upper_flight_right,landing_y+2.)
    walkable=landing.union(unary_union(trial['polygons'])).union(upper_footprint)
    # This intentionally compares with the old sharp return at the same place.
    sharp_rail=LineString(((upper_flight_right-.03,landing_y-.03),
                           (split+.03,landing_y-.03),
                           (split+.03,trial['boundaries'][-1][0][1])))
    early_turn=LineString(((split+.20,landing_y-.07),(upper_centre_x,(y0+landing_y)/2)))
    return dict(landing=landing,fill=fill,radius=radius,rail=rail,route=route,corridor=corridor,
        upper_footprint=upper_footprint,upper_flight_gap=fill.distance(upper_footprint),
        corridor_outside_walkable_m2=corridor.difference(walkable).area,
        corridor_to_guard_mm=corridor.distance(LineString(rail).buffer(.03))*1000,
        early_turn=early_turn,early_turn_to_sharp_guard_mm=early_turn.distance(sharp_rail)*1000,
        sharp_rail=sharp_rail)


def draw_corner_study(v, trial, corner):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as Patch
    fig,axes=plt.subplots(1,2,figsize=(11.69,8.27))
    x0,y0,x1,_=v['basement_stair_room'].bounds
    for ax,soft,title in zip(axes,(False,True),('Sharp inside return','Rounded return + level turning space')):
        region=corner['landing'] if soft else trial['retained']
        ax.add_patch(Patch(np.array(region.exterior.coords),facecolor='#d9ead3',edgecolor='black'))
        for i,p in enumerate(trial['polygons'],1):
            ax.add_patch(Patch(np.array(p.exterior.coords),facecolor='#f6dca5',edgecolor='black'))
            q=p.representative_point();ax.text(q.x,q.y,str(i),ha='center',va='center')
        guard=trial['outer_guard_path'];ax.plot(guard[:,0],guard[:,1],color='.4',lw=1)
        if soft:
            ax.add_patch(Patch(np.array(corner['corridor'].exterior.coords),
                facecolor='#b9daf3',edgecolor='#1768ab',alpha=.5,label='Illustrative 600 mm walking corridor'))
            ax.plot(corner['route'][:,0],corner['route'][:,1],color='#1768ab',lw=2)
            ax.plot(corner['rail'][:,0],corner['rail'][:,1],color='#6b287e',lw=3,
                    label='Rounded inner handrail return')
            _,_,split,landing_y=trial['original_landing'].bounds
            ax.annotate('100 mm floor-edge radius',xy=(split-.03,landing_y+.03),
                        xytext=(x0+.08,landing_y+.55),arrowprops=dict(arrowstyle='->'),fontsize=10)
        else:
            p=corner['early_turn'];ax.plot(*p.xy,'--',color='#b00030',lw=2,
                label='Turning too early crowds the corner')
            ax.plot(*corner['sharp_rail'].xy,color='#6b287e',lw=3)
        ax.plot([x0,x0,x1,x1],[3.3,y0,y0,3.3],color='black',lw=2)
        for k in range(v['basement_upper_stairs'].treads+1):
            y=v['basement_landing_end_y']+k*.27
            ax.plot([x0,x0+v['basement_stair_width']],[y,y],color='.6',lw=.8)
        ax.set_aspect('equal');ax.set_xlim(x0-.10,x1+.10);ax.set_ylim(y0-.12,3.05)
        ax.set_xlabel('x [m]');ax.set_ylabel('y [m] — garden ↑');ax.grid(alpha=.12)
        ax.set_title(title,fontsize=12);ax.legend(loc='upper left',fontsize=8)
    fig.suptitle('Basement landing — inside-corner study',fontsize=15)
    fig.text(.5,.025,'Same six treads, 270 mm goings and outer radius. Round the inside return and turn on the level landing.\n'
             'Plan study only; official model unchanged.',ha='center',fontsize=10)
    fig.tight_layout(rect=(0,.13,1,.95))
    output=ROOT/'build/house2/basement_landing_corner_option'
    for suffix in ('.pdf','.svg','.png'):fig.savefig(output.with_suffix(suffix),dpi=170)
    plt.close(fig)


def walking_headroom(v, trial, triangles):
    points=trial['xyz'];stations=trial['walking_stations'];r=v['BASEMENT_STAIR_RISER_HEIGHT']
    vertical,names=vertical_hits(points,triangles)
    sample_s=np.linspace(stations[-1],stations[0]+4.,3001)
    xy=np.array([trial['point_and_tangent'](s)[0] for s in sample_s])
    z=np.interp(sample_s,stations[::-1],points[0,2]+r*np.arange(len(stations)-1,-1,-1))
    ceiling,ceiling_names=vertical_hits(np.column_stack((xy,z)),triangles)
    section_points=np.column_stack((np.linspace(stations[0],stations[-1],len(points)),points[:,2]))
    normals=trial['normals']
    directions=np.column_stack((np.linalg.norm(normals[:,:2],axis=1),normals[:,2]))
    perpendicular,pn=profile_hits(section_points,directions,
        np.column_stack((sample_s,ceiling+z)),ceiling_names)
    i,j=np.argmin(vertical),np.argmin(perpendicular)
    # Supplement the walking line with flat landing and tread interiors.
    # Keep 60 mm away from their edges (railing/post zone); no full-profile claim.
    surface_points=[];landing_count=0
    surfaces=[(trial['retained'],points[-1,2]),
              *((p,v['BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS']['S.05']+(k+1)*r)
                for k,p in enumerate(trial['polygons']))]
    for k,(polygon,top) in enumerate(surfaces):
        safe=polygon.buffer(-.06);x0,y0,x1,y1=polygon.bounds
        for x in np.arange(x0,x1,.025):
            for y in np.arange(y0,y1,.025):
                if safe.contains(Point(x,y)):surface_points.append((x,y,top))
        if k==0:landing_count=len(surface_points)
    surface_clearance,_=vertical_hits(np.array(surface_points),triangles)
    return dict(vertical_mm=float(vertical[i]*1000),vertical_obstruction=names[i],
        perpendicular_developed_section_mm=float(perpendicular[j]*1000),
        perpendicular_obstruction=pn[j],point_m=points[j].tolist(),
        landing_interior_vertical_mm=float(np.min(surface_clearance[:landing_count])*1000),
        tread_interiors_vertical_mm=float(np.min(surface_clearance[landing_count:])*1000))


def checks(trial):
    return dict(landing_area_m2=trial['retained'].area,
        inner_edge_goings_mm=[float(np.linalg.norm(b[0]-a[0])*1000) for a,b in
                              zip(trial['boundaries'],trial['boundaries'][1:])],
        shortest_nose_gaps_mm=(trial['minimum_nose_distances']*1000).tolist(),
        walking_chords_mm=(np.linalg.norm(np.diff(trial['walk_noses'],axis=0),axis=1)*1000).tolist(),
        entry_point_m=trial['xyz'][0].tolist(),tread_garden_extent_m=max(p.bounds[3] for p in trial['polygons']))


def draw(v, current, option):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as Patch
    fig,axes=plt.subplots(1,2,figsize=(11.69,8.27))
    x0,y0,x1,_=v['basement_stair_room'].bounds
    for ax,trial,title in zip(axes,(current,option),('Current landing','Option: upper two treads become landing')):
        ax.plot([x0,x0,x1,x1],[3.5,y0,y0,3.5],color='black',lw=2)
        ax.add_patch(Patch(np.array(trial['retained'].exterior.coords),facecolor='#d9ead3',edgecolor='black'))
        for i,p in enumerate(trial['polygons'],1):
            ax.add_patch(Patch(np.array(p.exterior.coords),facecolor='#f6dca5',edgecolor='black'))
            q=p.representative_point();ax.text(q.x,q.y,str(i),ha='center',va='center',fontsize=11)
        for a,b,gap in zip(trial['boundaries'],trial['boundaries'][1:],trial['minimum_nose_distances']):
            # Nearest-points segment shows why inner-edge length alone is insufficient.
            from shapely.ops import nearest_points
            aa,bb=nearest_points(LineString(a),LineString(b))
            ax.plot([aa.x,bb.x],[aa.y,bb.y],color='#b00030',lw=2)
        guard=trial['outer_guard_path'];ax.plot(guard[:,0],guard[:,1],color='.3',lw=1)
        ax.plot(trial['xyz'][:,0],trial['xyz'][:,1],color='#1768ab',lw=2,label='Walking line: 6 × 270 mm chords')
        ax.scatter(trial['walk_noses'][:,0],trial['walk_noses'][:,1],s=20,color='#1768ab')
        for k in range(v['basement_upper_stairs'].treads+1):
            y=v['basement_landing_end_y']+k*.27
            ax.plot([x0,x0+v['basement_stair_width']],[y,y],color='.6',lw=.8)
        minimum=min(trial['minimum_nose_distances'])*1000
        ax.set_title(title+'\nShortest nose gap: '+f'{minimum:.0f} mm',fontsize=12)
        ax.set_aspect('equal');ax.set_xlim(x0-.15,x1+.15);ax.set_ylim(y0-.15,3.55)
        ax.set_xlabel('x [m]');ax.set_ylabel('y [m] — garden ↑');ax.grid(alpha=.15)
        ax.legend(loc='upper left',fontsize=9)
    fig.suptitle('Basement stairs — landing study; seven unchanged rises',fontsize=15)
    fig.text(.5,.025,'Green = level landing; red = shortest distance between neighbouring noses.\n'
             'Option only: no official model or report changes.',ha='center',fontsize=10)
    fig.tight_layout(rect=(0,.13,1,.95))
    output=ROOT/'build/house2/basement_landing_option'
    for suffix in ('.pdf','.svg','.png'):fig.savefig(output.with_suffix(suffix),dpi=170)
    plt.close(fig)


def calculate():
    source=ROOT/'house2.py'
    with patch.object(sys,'argv',[str(source)]),patch.object(House,'write'),redirect_stdout(StringIO()):
        v=runpy.run_path(str(source))
    current=v['basement_winder_layout']
    option=rounded_winder_layout(v,landing_steps=2,minimum_nose_distance=.15)
    corner=softened_landing_corner(option,
        v['basement_upper_center_x']+v['basement_stair_width']/2,v['basement_upper_center_x'])
    settings=ifcopenshell.geom.settings();settings.set(settings.USE_WORLD_COORDS,True)
    omit={p.id() for p in v['basement_lower_stairs'].components}
    omit.add(v['basement_middle_stair_landing'].id())
    triangles=[]
    for kind in ('IfcStairFlight','IfcSlab','IfcBeam','IfcCovering','IfcBuildingElementPart'):
        for element in v['house'].model.by_type(kind):
            if element.id() in omit or not element.Representation:continue
            if all(rep.RepresentationType in {'Curve2D','GeometricCurveSet','Annotation2D'}
                   for rep in element.Representation.Representations):continue
            shape=ifcopenshell.geom.create_shape(settings,element)
            vertices=ifcopenshell.util.shape.get_vertices(shape.geometry).copy()
            lo,hi=vertices.min(0),vertices.max(0)
            if hi[0]<6 or lo[0]>8.8 or hi[1]<-1 or lo[1]>9 or lo[2]>3.3:continue
            faces=ifcopenshell.util.shape.get_faces(shape.geometry).copy()
            triangles.append((element.Name,vertices[faces]))
    result=dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        components_sha256=hashlib.sha256((ROOT/'stair_components.py').read_bytes()).hexdigest(),
        official_model_changed=False,measurement_note='150 mm along inner edge does not establish a 150 mm shortest gap',
        scope='Walking line only; perpendicular check in developed vertical section; no full-width/guard/structural/fire classification',
        current={**checks(current),**walking_headroom(v,current,triangles)},
        two_tread_option={**checks(option),**walking_headroom(v,option,triangles)},
        extra_landing_m2=option['retained'].area-current['retained'].area,
        entry_garden_shift_mm=(option['xyz'][0,1]-current['xyz'][0,1])*1000)
    draw(v,current,option)
    draw_corner_study(v,option,corner)
    result['rounded_corner_option']=dict(radius_mm=corner['radius']*1000,
        gap_to_upper_flight_mm=corner['upper_flight_gap']*1000,
        added_landing_m2=corner['fill'].area,
        illustrative_corridor_width_mm=600,
        corridor_outside_walkable_m2=corner['corridor_outside_walkable_m2'],
        corridor_to_guard_mm=corner['corridor_to_guard_mm'],
        early_turn_to_sharp_guard_mm=corner['early_turn_to_sharp_guard_mm'],
        scope='Plan geometry only; illustrated route is not a full human-movement or regulatory assessment')
    (ROOT/'build/house2/basement_landing_corner_option.json').write_text(json.dumps(dict(
        source_sha256=result['source_sha256'],official_model_changed=False,
        **result['rounded_corner_option']),indent=2,ensure_ascii=False)+'\n')
    path=ROOT/'build/house2/basement_landing_option.json';path.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    return result


if __name__=='__main__':
    print(json.dumps(calculate(),indent=2,ensure_ascii=False))
