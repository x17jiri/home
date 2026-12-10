"""Vertical/perpendicular clearance at basement nosing lines, using IFC meshes.

No exports: execute house2 in memory, then intersect vertical rays with slabs,
beams, coverings and stair flights. Excludes walls/railings from the walking
strip, and does not claim a complete stair compliance or connection check.
"""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import json
import hashlib
from math import atan, cos, sin
import runpy
import sys

import ifcopenshell.geom
import ifcopenshell.util.shape
import numpy as np
from ifc_utils import House

ROOT = Path(__file__).resolve().parent


def within_headroom_region(vertices, footprint):
    """Keep obstructions reached by slanted rays beyond the flight footprint.

    These house flights run along Y. Four metres covers the horizontal reach
    of rays to the checked ceilings, including the HEB beyond the stair exit.
    """
    x0, y0, x1, y1 = footprint
    return not (vertices[:, 0].max() < x0 or vertices[:, 0].min() > x1
                or vertices[:, 1].max() < y0-4. or vertices[:, 1].min() > y1+4.
                or vertices[:, 2].min() > 3.3)


def vertical_hits(points, triangles):
    result = np.full(len(points), np.inf)
    names = np.full(len(points), '', dtype=object)
    for name, mesh in triangles:
        for tri in mesh:
            a, b, c = tri
            ab, ac = b-a, c-a
            det = ab[0]*ac[1]-ab[1]*ac[0]
            if abs(det) < 1e-12:
                continue
            delta = points[:, :2]-a[:2]
            u = (delta[:, 0]*ac[1]-delta[:, 1]*ac[0])/det
            v = (ab[0]*delta[:, 1]-ab[1]*delta[:, 0])/det
            z = a[2]+u*ab[2]+v*ac[2]
            hit = ((u >= -1e-9) & (v >= -1e-9) & (u+v <= 1+1e-9)
                   & (z > points[:, 2]+.01) & (z < result))
            result[hit] = z[hit]
            names[hit] = name
    return result-points[:, 2], names


def calculate(*, landing_girder_streetward_shift=0., ceiling_heb_upward_shift=0.):
    """Optionally translate a landing girder or ceiling HEB virtually only."""
    if landing_girder_streetward_shift < 0:
        raise ValueError('Streetward test shift must not be negative')
    if ceiling_heb_upward_shift < 0:
        raise ValueError('Upward test shift must not be negative')
    source = ROOT/'house2.py'
    with patch.object(sys, 'argv', [str(source)]), patch.object(House, 'write'), redirect_stdout(StringIO()):
        v = runpy.run_path(str(source))
    if (v['landing_girder_ys'][1]-landing_girder_streetward_shift
            -v['landing_section'].width/2-v['landing_board']
            <= v['landing_girder_ys'][0]+v['landing_section'].width/2+v['landing_board']):
        raise ValueError('Test shift would collide with the street landing girder')
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    triangles = []
    for kind in ('IfcStairFlight', 'IfcSlab', 'IfcBeam', 'IfcCovering'):
        for element in v['house'].model.by_type(kind):
            if not element.Representation:
                continue
            # Some semantic ceiling slabs are 2D plan outlines, not bodies.
            if all(rep.RepresentationType in {'Curve2D', 'GeometricCurveSet', 'Annotation2D'}
                   for rep in element.Representation.Representations):
                continue
            shape = ifcopenshell.geom.create_shape(settings, element)
            verts = ifcopenshell.util.shape.get_vertices(shape.geometry).copy()
            if (element.Name or '').startswith('Middle stair landing - Garden HEB'):
                verts[:, 1] -= landing_girder_streetward_shift
            if 'Basement ceiling - S.05 stair-opening HEB180' in (element.Name or ''):
                verts[:, 2] += ceiling_heb_upward_shift
            if not within_headroom_region(verts,
                (v['basement_stair_left_x'], v['basement_landing_start_y'],
                 v['basement_stair_right_x'], v['basement_upper_end_y'])):
                continue
            faces = ifcopenshell.util.shape.get_faces(shape.geometry).copy()
            triangles.append((element.Name, verts[faces]))
    result = {}
    for key in ('basement_lower_stairs', 'basement_upper_stairs'):
        stair = v[key]
        along = np.linspace(.001, stair.length-.001, 601)
        # 20 mm inside the tread edges, including each under-beam strip.
        across = np.unique(np.r_[np.linspace(-stair.width/2+.02, stair.width/2-.02, 33),
                                 0, -stair.width/2+.10, stair.width/2-.10])
        xx, yy = np.meshgrid(along, across)
        zz = stair.riser_height+xx*stair.riser_height/stair.tread_length
        local = np.stack((xx.ravel(), yy.ravel(), zz.ravel(), np.ones(xx.size)))
        points = (stair.placement@local)[:3].T
        clear, names = vertical_hits(points, triangles)
        angle = atan(stair.riser_height/stair.tread_length)
        direction = stair.placement[:3, 0]
        across_direction = stair.placement[:3, 1]
        tangent = cos(angle)*direction + np.array([0., 0., sin(angle)])
        normal = -sin(angle)*direction + np.array([0., 0., cos(angle)])
        basis = np.stack((tangent, across_direction, normal))
        perpendicular, perpendicular_names = vertical_hits(points@basis.T,
            [(name, mesh@basis.T) for name, mesh in triangles])
        rows = {}
        for label, mask in (('whole_tread_width', np.ones(len(points), dtype=bool)),
                            ('centreline', np.isclose(yy.ravel(), 0))):
            indices = np.flatnonzero(mask)
            index = indices[np.argmin(clear[indices])]
            rows[label] = dict(clearance_mm=float(clear[index]*1000),
                point_m=points[index].tolist(), obstruction=names[index])
            perpendicular_index = indices[np.argmin(perpendicular[indices])]
            rows[label].update(perpendicular_clearance_mm=float(perpendicular[perpendicular_index]*1000),
                perpendicular_point_m=points[perpendicular_index].tolist(),
                perpendicular_obstruction=perpendicular_names[perpendicular_index])
        rows['slope_degrees'] = float(np.degrees(angle))
        rows['perpendicular_formula_requirement_mm'] = 750+1500*cos(angle)
        result[key] = rows
    return dict(method='Vertical and perpendicular clearance above continuous basement stair nosing lines; '
                'sampled every <=3.2 mm along run and across walking width; structural bodies only',
                source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                virtual_landing_girder_streetward_shift_mm=landing_girder_streetward_shift*1000,
                virtual_ceiling_heb_upward_shift_mm=ceiling_heb_upward_shift*1000,
                geometry={key: {field: getattr(v[key], field) for field in
                    ('width', 'length', 'riser_height', 'tread_length', 'treads')}
                    for key in ('basement_lower_stairs', 'basement_upper_stairs', 'lower_stairs', 'upper_stairs')},
                flights=result, landing_under_protected_HEB_mm=v['landing_girder_clearance']*1000)


if __name__ == '__main__':
    result = calculate()
    dest = ROOT/'build/house2/stair_headroom.json'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
    print(json.dumps(result, indent=2, ensure_ascii=False))
