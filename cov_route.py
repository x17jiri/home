"""Sewer design route tied to current house geometry and approved reference outfall."""

import json
from math import cos, sin, radians, dist
from pathlib import Path

import cov_design as design
from cov_section import section_levels
from roof_frame_3d import HouseInputs
from survey_points import (HOUSE_PLACEMENT, SurveyAxes, named_survey_groups,
                           read_survey_groups)

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT / 'drawings/data/cov-route-reference.json'


def profile_data():
    house = HouseInputs(ROOT/'house2.py')
    connection = design.connection_geometry(house)
    levels = section_levels()
    groups = named_survey_groups(read_survey_groups(ROOT/'points.txt'))
    axes = SurveyAxes.from_polylines(groups['street'], groups['neighbour'])
    cx, cy = axes.to_local(*HOUSE_PLACEMENT.center)
    angle = radians(HOUSE_PLACEMENT.angle_degrees)

    def model_to_survey(point):
        dx = point[0]-house.get('HOUSE_WIDTH')/2
        dy = point[1]-house.get('HOUSE_DEPTH')/2
        return axes.frame.to_survey(cx+cos(angle)*dx-sin(angle)*dy,
                                    cy+sin(angle)*dx+cos(angle)*dy)

    positions = {key: model_to_survey(connection[key])
                 for key in ('house', 'centre', 'inlet', 'outlet')}
    reference = json.loads(REFERENCE.read_text())
    downstream = reference['downstream_nodes']
    coordinates = [positions['outlet'], *((p['Y'], p['X']) for p in downstream)]
    lengths = [dist(a, b) for a, b in zip(coordinates, coordinates[1:])]
    receiving = reference['receiving_invert_bpv_m']
    available_fall = levels['outlet']-receiving
    if available_fall <= 0:
        raise ValueError('The reference receiving level does not allow gravity drainage')
    downstream_slope = available_fall/sum(lengths)
    nodes = []

    def add(key, name, station, point, terrain, invert, *, tank=False):
        nodes.append(dict(id=key, name=name, station_m=station, Y=point[0], X=point[1],
                          ground_bpv_m=terrain, invert_bpv_m=invert,
                          cover_m=terrain-invert-design.PIPE_OUTSIDE_DIAMETER,
                          excavation_depth_m=terrain-(levels['base_bottom'] if tank else invert-.15)))

    add('HOUSE', 'Vývod SO01', 0, positions['house'], levels['grade'], levels['house_invert'])
    station = levels['inlet_length']
    add('IN', 'ČOV – přítok', station, positions['inlet'], levels['grade'], levels['inlet'], tank=True)
    station += design.DIAMETER
    add('OUT', 'ČOV – odtok', station, positions['outlet'], levels['grade'], levels['outlet'], tank=True)
    cumulative = 0
    for i, (node, length) in enumerate(zip(downstream, lengths)):
        cumulative += length
        station += length
        invert = levels['outlet']-cumulative*downstream_slope
        if i == len(downstream)-1:
            invert = receiving
        add(('RS1', 'RS2', 'END')[i], ('RŠ1 / odběr vzorků', 'RŠ2', 'Napojení do odvodnění')[i],
            station, coordinates[i+1], node['reference_ground_bpv_m'], invert)

    segments = []
    for i, (a, b) in enumerate(zip(nodes, nodes[1:])):
        length = b['station_m']-a['station_m']
        segments.append(dict(start=a['id'], end=b['id'], length_m=length,
                             slope=(a['invert_bpv_m']-b['invert_bpv_m'])/length,
                             kind='tank' if i == 1 else 'pipe'))
    return dict(levels=levels, nodes=nodes, segments=segments,
                centre_survey_yx_m=positions['centre'],
                house_connection_model_m=connection['house'],
                total_length_m=station, downstream_length_m=sum(lengths),
                downstream_slope=downstream_slope, available_fall_m=available_fall,
                receiving_level_status=reference['receiving_level_status'],
                route_status='design layout in the approved reference connection corridor')


if __name__ == '__main__':
    print(json.dumps(profile_data(), ensure_ascii=False, indent=2))
