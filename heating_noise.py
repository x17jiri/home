"""Room3 airborne heat-pump noise screening for a closed acoustic window.

Rw is not directly subtracted from dB(A). The exterior-to-interior reduction
below is an explicit sensitivity assumption; no spectral facade proof is claimed.
"""
import json
from math import log10, pi, cos, sin, radians
from pathlib import Path

import ifcopenshell
import ifcopenshell.geom
import numpy as np

from heating_equipment import (HP_SOURCE, HP_SOUND_POWER_DB, HP_MAX_STANDARD_SOUND_POWER_DB,
                              HP_REDUCED_SOUND_POWER_DB, HP_DESIGN_SOUND_POWER_LIMIT_DB, HP_NOISE_SOURCE)
GLAZING_SOURCE='https://www.saint-gobain-glass.com/STADIP-SILENCE'
WINDOW_SOURCE='https://wohnvision.eu/wp-content/uploads/2024/10/KF-410_Kunststoff_home-pure_23-09-2024.pdf'
VENTILATION_SOURCE='https://hluk.nrl.cz/Content/files/Metodicke-navody/mn-k-vetrani-obytnych-mistnosti.pdf'
LIMIT_SOURCE='https://www.zakonyprolidi.cz/cs/2011-272#p11'


def point_box_distance(point, low, high):
    point,low,high=map(lambda p:np.asarray(p,dtype=float),(point,low,high))
    if np.any(high<low):raise ValueError('Invalid bounding box')
    return float(np.linalg.norm(np.maximum(np.maximum(low-point,point-high),0)))


def outdoor_level(distance_m,sound_power_db=HP_SOUND_POWER_DB,reflection_db=3):
    if distance_m<=0:raise ValueError('Distance must be positive')
    return sound_power_db-10*log10(2*pi*distance_m**2)+reflection_db


def neighbour_distances(center, source=Path('house2.py')):
    """Horizontal nearest-building distances in the same S-JTSK placement as C.3."""
    from shapely.geometry import Point, shape
    from cadastral_situation import layer_features
    from survey_points import HOUSE_PLACEMENT, SurveyAxes, named_survey_groups, read_survey_groups
    from roof_frame_3d import HouseInputs
    inputs=HouseInputs(source)
    groups=named_survey_groups(read_survey_groups('points.txt'))
    axes=SurveyAxes.from_polylines(groups['street'],groups['neighbour'])
    cx,cy=axes.to_local(*HOUSE_PLACEMENT.center)
    x,y=center[0]-inputs.get('HOUSE_WIDTH')/2,center[1]-inputs.get('HOUSE_DEPTH')/2
    angle=radians(HOUSE_PLACEMENT.angle_degrees)
    survey_y,survey_x=axes.frame.to_survey(cx+cos(angle)*x-sin(angle)*y,cy+sin(angle)*x+cos(angle)*y)
    point=Point(-survey_y,-survey_x)
    directory=Path('katastr/679453')
    ids={str(r['ID_2']):r['TEXT_KM'] for r,_ in layer_features(directory,'PARCELY_KN_DEF')
         if r['TEXT_KM'] in ('102','107')}
    parcels={ids[str(r['ID_2'])]:shape(s.__geo_interface__)
             for r,s in layer_features(directory,'PARCELY_KN_P') if str(r['ID_2']) in ids}
    buildings=[shape(s.__geo_interface__) for _,s in layer_features(directory,'BUDOVY_P')]
    return {number:min(point.distance(b) for b in buildings if b.intersection(parcel).area>1)
            for number,parcel in parcels.items()}


def indoor_estimate(outdoor_db,effective_reduction_db):
    """Conditional installed-facade reduction, not an Rw-to-dB(A) conversion."""
    if effective_reduction_db<=0:raise ValueError('Reduction must be positive')
    return outdoor_db-effective_reduction_db


def noise_addition(background_db,source_db):
    return 10*log10(1+10**((source_db-background_db)/10))


def run(ifc=Path('house2.ifc')):
    model=ifcopenshell.open(str(ifc))
    settings=ifcopenshell.geom.settings();settings.set(settings.USE_WORLD_COORDS,True)
    bounds={}
    for e in [*model.by_type('IfcFurniture'),*model.by_type('IfcWindow')]:
        name=''.join((e.Name or '').lower().split())
        key='pump' if name=='tepelnéčerpadlo' else 'window' if e.Name=='Pokoj 3 window' else None
        if key:
            shape=ifcopenshell.geom.create_shape(settings,e)
            p=np.array(shape.geometry.verts).reshape(-1,3)
            bounds[key]=(p.min(0),p.max(0))
    if set(bounds)!={'pump','window'}:raise ValueError('Pump or room3 window missing')
    center=sum(bounds['pump'])/2
    window_center=sum(bounds['window'])/2
    r_center=float(np.linalg.norm(window_center-center))
    r_near=point_box_distance(center,*bounds['window'])
    exterior=outdoor_level(r_near)
    # 25..30 dB is a conservative PLANNING CONDITION for the whole installed
    # facade, independent of the street-window specification Rw+Ctr>=40 dB.
    # This is neither an installation penalty nor a frequency-band calculation.
    rows=[dict(effective_installed_reduction_db=d,
               rated_heating_inside_db=indoor_estimate(exterior,d),
               maximum_standard_inside_db=indoor_estimate(
                   outdoor_level(r_near,HP_MAX_STANDARD_SOUND_POWER_DB),d)) for d in (25,30)]
    neighbours=[]
    for number,distance in neighbour_distances(center).items():
        assessment=distance-2
        neighbours.append(dict(parcel=number,horizontal_facade_m=distance,
            assessment_distance_m=assessment,rated_heating_db=outdoor_level(assessment),
            maximum_standard_db=outdoor_level(assessment,HP_MAX_STANDARD_SOUND_POWER_DB),
            reduced_mode_db=outdoor_level(assessment,HP_REDUCED_SOUND_POWER_DB),
            night_design_db=outdoor_level(assessment,HP_DESIGN_SOUND_POWER_LIMIT_DB),
            source_lw_for_35db=35+10*log10(2*pi*assessment**2)-3))
    return dict(pump_center_m=center.tolist(),window_bounds_m=[p.tolist() for p in bounds['window']],
        distance_center_m=r_center,distance_nearest_window_m=r_near,
        exterior_center_db=outdoor_level(r_center),exterior_nearest_db=exterior,
        maximum_standard_exterior_center_db=outdoor_level(r_center,HP_MAX_STANDARD_SOUND_POWER_DB),
        maximum_standard_exterior_nearest_db=outdoor_level(r_near,HP_MAX_STANDARD_SOUND_POWER_DB),
        neighbours=neighbours,
        assumptions=dict(window_closed=True,street_window_rw_plus_ctr_min_db=40,
            window_rating_scope='complete window including frame, for ordered size and opening type',
            mechanical_ventilation=True,rated_heating_sound_power_db=HP_SOUND_POWER_DB,reflection_allowance_db=3,
            manufacturer_maximum_standard_sound_power_db=None,
            design_day_sound_power_db=HP_MAX_STANDARD_SOUND_POWER_DB,
            design_night_sound_power_db=HP_DESIGN_SOUND_POWER_LIMIT_DB,
            manufacturer_reduced_sound_power_db=HP_REDUCED_SOUND_POWER_DB,
            maximum_standard_sound_power_documented=False,
            individual_cold_cooling_defrost_points_documented=False,
            effective_installed_reduction_db=[25,30],
            status='LG rated/low-noise points with separate 3 dB engineering allowances; normal envelope 63, night quiet envelope 61; no certified all-mode maximum; Rw+Ctr is not whole-facade reduction',
            excludes='structure-borne paths, ventilation system noise, actual road background and spectral facade data'),
        cases=rows,indoor_night_limit_db=30,indoor_night_tonal_limit_db=25,
        background_addition_examples_db={str(b):noise_addition(b,max(x['rated_heating_inside_db']for x in rows)) for b in (25,30,35)},
        maximum_standard_background_addition_examples_db={str(b):noise_addition(b,max(x['maximum_standard_inside_db']for x in rows)) for b in (25,30,35)},
        references=dict(heat_pump=HP_SOURCE,maximum_noise=HP_NOISE_SOURCE,glazing=GLAZING_SOURCE,window=WINDOW_SOURCE,ventilation=VENTILATION_SOURCE,limits=LIMIT_SOURCE))


if __name__=='__main__':
    r=run()
    Path('cache/heating_noise.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(r,ensure_ascii=False,indent=2))
