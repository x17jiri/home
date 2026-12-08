"""Extract the existing grey sewer network from the registered reference PDF.

Run once when replacing the underlying reference: python extract_sewer_network.py.
Ordinary map rendering reads situation_sewer.json without needing the old PDF.
"""

import argparse
import hashlib
import json
from math import dist
from pathlib import Path

import fitz
from shapely.geometry import LineString

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT/'drawings/data/cov-route-reference.json'
OUTPUT = ROOT/'situation_sewer.json'
PDF_SHA256 = '62b13d80042074d42458039b0e8db2c442780790914a4a0ad931e01b1538d6ee'
# Zero-based drawing ranges, end exclusive. These are the five map polylines
# carrying the same double-chevron symbol as the existing-sewer legend.
# Legend strokes, text, water lines and the blue proposed sewer are excluded.
SOURCE_GROUPS = ((1968, 2102), (2102, 2118), (2118, 2166),
                 (2166, 2197), (2224, 2296))


def extract(source=None, output=OUTPUT):
    reference = json.loads(REFERENCE.read_text())
    source = Path(source or reference['reference_situation'])
    if hashlib.sha256(source.read_bytes()).hexdigest() != PDF_SHA256:
        raise ValueError('Reference PDF changed; review vector groups before extracting')
    origin = reference['affine_pdf_origin_survey_yx_m']
    coefficients = reference['affine_pdf_to_survey_delta']

    def survey(point):
        return tuple(origin[i]+point[0]*coefficients[0][i]+point[1]*coefficients[1][i]+
                     coefficients[2][i] for i in (0, 1))

    errors = [dist(survey(p), q) for p, q in zip(reference['pdf_control_points_pt'],
                                               reference['survey_control_points_yx_m'])]
    if max(errors) > .02:
        raise ValueError('Reference registration no longer agrees with control points')
    with fitz.open(source) as document:
        drawings = document[0].get_drawings()
    points, routes, source_routes, point_ids = [], [], [], {}
    for start, end in SOURCE_GROUPS:
        vertices = []
        for drawing in drawings[start:end]:
            colour, items = drawing['color'], drawing['items']
            if not colour or max(colour)-min(colour) > .002 or abs(colour[0]-.601563) > .002:
                raise ValueError('A reviewed sewer vector group contains unexpected graphics')
            # The line stems are single-line paths. Two-/four-line glyphs are
            # arrowheads and are omitted, joining only their short dash gaps.
            if len(items) != 1 or items[0][0] != 'l':
                continue
            a, b = map(tuple, items[0][1:])
            if vertices and dist(vertices[-1], a) > 6:
                raise ValueError('Unexpected gap: refusing to join unrelated utility lines')
            if not vertices or dist(vertices[-1], a) > .0001:
                vertices.append(a)
            vertices.append(b)
        source_line = LineString(vertices)
        # Sub-centimetre deviation in the registered map, retaining true bends.
        simplified = source_line.simplify(.10, preserve_topology=True)
        if source_line.hausdorff_distance(simplified) > .100001:
            raise ValueError('Simplification moved a sewer route excessively')
        source_vertices = list(simplified.coords)
        source_routes.append(source_vertices)
        route = []
        for vertex in source_vertices:
            yy, xx = survey(vertex)
            key = (round(yy, 6), round(xx, 6))
            if key not in point_ids:
                number = len(points)+1
                point_ids[key] = number
                points.append(dict(id=number, Y=yy, X=xx))
            route.append(point_ids[key])
        routes.append(route)
    result = dict(crs='EPSG:5514', points=points, routes=routes,
                  description='Kanalizace jednotná – stávající',
                  source_pdf=source.name, source_pdf_sha256=PDF_SHA256,
                  source_status='Existing sewer as shown in the reference situation; not a new field survey',
                  source_vector_groups=SOURCE_GROUPS, source_routes_pdf_pt=source_routes,
                  registration_max_residual_m=max(errors),
                  simplification_tolerance_pdf_pt=.10)
    Path(output).write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(f'{output}: {len(routes)} routes, {len(points)} vertices')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    extract(**vars(parser.parse_args()))
