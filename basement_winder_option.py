"""Explore floor-supported balanced basement winders; no model/report edits.

Seven existing rises: six treads followed by the retained half-landing. The
walking curve and balanced riser lines are a geometric trial, not a classified
stair assembly or a completed guardrail/structural design.
"""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
import json
import math
import runpy
import sys

import ifcopenshell.geom
import ifcopenshell.util.shape
import numpy as np
from shapely.geometry import Polygon, LineString
from ifc_utils import House

ROOT = Path(__file__).resolve().parent


def rays(points, directions, meshes):
    best = np.full(len(points), np.inf)
    names = np.full(len(points), '', dtype=object)
    for name, triangles in meshes:
        for a, b, c in triangles:
            e1, e2 = b-a, c-a
            hh = np.cross(directions, e2)
            det = hh@e1
            valid = np.abs(det) > 1e-10
            inv = np.divide(1., det, out=np.zeros_like(det), where=valid)
            ss = points-a
            u = np.einsum('ij,ij->i', ss, hh)*inv
            qq = np.cross(ss, e1)
            vv = np.einsum('ij,ij->i', directions, qq)*inv
            distance = (qq@e2)*inv
            take = (valid & (u >= -1e-8) & (vv >= -1e-8) & (u+vv <= 1+1e-8)
                    & (distance > .01) & (distance < best))
            best[take] = distance[take]
            names[take] = name
    return best, names


def layout(v, degrees=30):
    x0, y0, x1, y1 = v['basement_stair_room'].bounds
    split = (x0+x1)/2
    width = x1-split
    landing_end = v['basement_landing_end_y']
    exit_y = y0+.40
    count = v['BASEMENT_STAIR_LOWER_RISERS']-1
    angle = math.radians(degrees)
    # Equal chord going on the curved walking line, approximately 270 mm.
    radius = v['STAIR_TREAD_LENGTH']/(2*math.sin(angle/count/2))
    exit_x = split
    start_x = exit_x+radius*(1-math.cos(angle))
    start_y = exit_y+radius*math.sin(angle)
    centre_x = start_x-radius
    boundaries = []
    walk_noses = []
    for i, t in enumerate(np.linspace(0, angle, count+1)):
        walk = np.array((centre_x+radius*math.cos(t), start_y-radius*math.sin(t)))
        inner = np.array((split, landing_end+(count-i)*.15))
        if i == count:
            outer = np.array((split, y0))
        else:
            direction = walk-inner
            candidates = []
            for axis, value in ((0, x1), (1, y0)):
                if abs(direction[axis]) > 1e-10:
                    factor = (value-inner[axis])/direction[axis]
                    p = inner+factor*direction
                    if factor > 0 and split-1e-8 <= p[0] <= x1+1e-8 and p[1] >= y0-1e-8:
                        candidates.append((factor, p))
            outer = min(candidates, key=lambda row: row[0])[1]
        boundaries.append((inner, outer))
        walk_noses.append(walk)
    polygons = []
    for first, last in zip(boundaries, boundaries[1:]):
        points = [first[0], first[1]]
        # A step turning around the outer rectangular corner has five sides.
        if first[1][0] > x1-1e-8 and last[1][1] < y0+1e-8:
            points.append(np.array((x1, y0)))
        points.extend((last[1], last[0]))
        polygon = Polygon(points)
        if not polygon.is_valid or polygon.area <= 0:
            raise ValueError('Invalid balanced tread')
        polygons.append(polygon)
    r = v['BASEMENT_STAIR_RISER_HEIGHT']
    z0 = v['BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS']['S.05']
    t = np.linspace(0, angle, 601)
    xyz = np.column_stack((centre_x+radius*np.cos(t), start_y-radius*np.sin(t),
                           z0+r+count*r*t/angle))
    pitch = math.atan(count*r/(radius*angle))
    normals = np.column_stack((math.sin(pitch)*np.sin(t), math.sin(pitch)*np.cos(t),
                               np.full(len(t), math.cos(pitch))))
    return dict(polygons=polygons, boundaries=boundaries, walk_noses=np.array(walk_noses),
                xyz=xyz, normals=normals, retained=Polygon(((x0,y0),(split,y0),
                    (split,landing_end),(x0,landing_end))),
                pitch=pitch, radius=radius, angle=angle)


def calculate():
    source = ROOT/'house2.py'
    with patch.object(sys, 'argv', [str(source)]), patch.object(House, 'write'), redirect_stdout(StringIO()):
        v = runpy.run_path(str(source))
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    meshes = []
    for kind in ('IfcStairFlight', 'IfcSlab', 'IfcBeam', 'IfcCovering', 'IfcWall'):
        for e in v['house'].model.by_type(kind):
            if e == v['basement_lower_stairs'].flight or e == v['basement_middle_stair_landing']:
                continue
            if not e.Representation or all(rep.RepresentationType in {'Curve2D', 'GeometricCurveSet', 'Annotation2D'}
                    for rep in e.Representation.Representations):
                continue
            shape = ifcopenshell.geom.create_shape(settings, e)
            vertices = ifcopenshell.util.shape.get_vertices(shape.geometry).copy()
            lo, hi = vertices.min(axis=0), vertices.max(axis=0)
            if (hi[0] < v['basement_stair_left_x'] or lo[0] > v['basement_stair_right_x']+1
                    or lo[2] > 3.3 or hi[2] < -1.3 or lo[1] > 6):
                continue
            faces = ifcopenshell.util.shape.get_faces(shape.geometry).copy()
            meshes.append((e.Name, vertices[faces]))
    result = {}
    for degrees in (30, 45):
        trial = layout(v, degrees)
        vertical, vn = rays(trial['xyz'], np.tile([0,0,1.], (len(trial['xyz']),1)), meshes)
        perpendicular, pn = rays(trial['xyz'], trial['normals'], meshes)
        i, j = np.argmin(vertical), np.argmin(perpendicular)
        result[str(degrees)] = dict(
            risers=v['BASEMENT_STAIR_LOWER_RISERS'], riser_mm=v['BASEMENT_STAIR_RISER_HEIGHT']*1000,
            tread_count=len(trial['polygons']), chord_goings_mm=(np.linalg.norm(np.diff(trial['walk_noses'],axis=0),axis=1)*1000).tolist(),
            narrow_ends_mm=[float(np.linalg.norm(b[0]-a[0])*1000) for a,b in zip(trial['boundaries'],trial['boundaries'][1:])],
            retained_landing_bounds=trial['retained'].bounds,
            new_tread_bounds=[p.bounds for p in trial['polygons']],
            min_vertical_mm=float(vertical[i]*1000), vertical_obstruction=vn[i],
            min_perpendicular_mm=float(perpendicular[j]*1000), perpendicular_obstruction=pn[j],
            perpendicular_point=trial['xyz'][j].tolist(),
            formula_h2_mm=750+1500*math.cos(trial['pitch']),
            model_changed=False, scope='Walking line only; walls included; supports/fire enclosure/guards not designed')
        draw(v, trial, degrees)
    return result


def draw(v, trial, degrees):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as Patch
    fig, ax = plt.subplots(figsize=(6,8))
    x0,y0,x1,y1=v['basement_stair_room'].bounds
    ax.plot([x0,x0,x1,x1], [3.7,y0,y0,3.7], color='black', linewidth=2)
    old=v['basement_lower_stairs']
    ax.plot([old.start[0],old.end[0]],[old.start[1],old.end[1]],'--',color='0.7',label='Original lower flight centreline')
    ax.add_patch(Patch(np.array(trial['retained'].exterior.coords),facecolor='#e0eddf',edgecolor='black'))
    for i,p in enumerate(trial['polygons'],1):
        ax.add_patch(Patch(np.array(p.exterior.coords),facecolor='#f4ddaa',edgecolor='black'))
        q=p.representative_point();ax.text(q.x,q.y,str(i),ha='center',va='center')
    ax.plot(trial['xyz'][:,0],trial['xyz'][:,1],color='#2266bb',label='Trial walking line')
    ax.scatter(trial['walk_noses'][:,0],trial['walk_noses'][:,1],color='#2266bb',s=12)
    for n in range(v['basement_upper_stairs'].treads+1):
        y=v['basement_landing_end_y']+n*v['basement_upper_stairs'].tread_length
        ax.plot([x0,x0+v['basement_stair_width']],[y,y],color='0.5')
    ax.axhline(v['basement_s05_heb_front_y'],color='#b32689',label='Ceiling HEB, unchanged')
    ax.text((x0+trial['retained'].bounds[2])/2,.8,'Retained\nlanding',ha='center')
    ax.set_aspect('equal');ax.set_ylim(y0-.12,3.65);ax.set_xlim(x0-.1,x1+.1)
    ax.set_title(f'Basement winding-stair trial: {degrees}° walking curve\n7 rises / 6 treads + retained landing')
    ax.set_xlabel('Model X [m]');ax.set_ylabel('Model Y [m]')
    fig.legend(*ax.get_legend_handles_labels(), loc='lower center', fontsize=8)
    fig.tight_layout(rect=(0,.1,1,1))
    out=ROOT/'build/house2';out.mkdir(parents=True,exist_ok=True)
    for ext in ('svg','png','pdf'):
        fig.savefig(out/f'basement_winder_option_{degrees}.{ext}',dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    result = calculate()
    path = ROOT/'build/house2/basement_winder_option.json'
    path.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result,indent=2))
