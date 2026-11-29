"""Room3 airborne heat-pump noise screening for a closed acoustic window.

Rw is not directly subtracted from dB(A). The exterior-to-interior reduction
below is an explicit sensitivity assumption; no spectral facade proof is claimed.
"""
import json
from math import log10
from pathlib import Path

import ifcopenshell
import ifcopenshell.geom
import numpy as np

LG_SOUND_SOURCE='https://www.lg.com/bg/business/download/airsolution/THERMA%20V%20%28AWHP%29%20Split%20series%20leaflet%5B20240322_195422398%5D.pdf'
GLAZING_SOURCE='https://www.saint-gobain-glass.com/STADIP-SILENCE'
WINDOW_SOURCE='https://wohnvision.eu/wp-content/uploads/2024/10/KF-410_Kunststoff_home-pure_23-09-2024.pdf'
VENTILATION_SOURCE='https://hluk.nrl.cz/Content/files/Metodicke-navody/mn-k-vetrani-obytnych-mistnosti.pdf'
LIMIT_SOURCE='https://www.zakonyprolidi.cz/cs/2011-272#p11'


def point_box_distance(point, low, high):
    point,low,high=map(lambda p:np.asarray(p,dtype=float),(point,low,high))
    if np.any(high<low):raise ValueError('Invalid bounding box')
    return float(np.linalg.norm(np.maximum(np.maximum(low-point,point-high),0)))


def outdoor_level(distance_m,reference_db=38,reflection_db=3):
    if distance_m<=0:raise ValueError('Distance must be positive')
    return reference_db-20*log10(distance_m/5)+reflection_db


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
               normal_inside_db=indoor_estimate(exterior,d),
               quiet_inside_db=indoor_estimate(exterior-2,d)) for d in (25,30)]
    return dict(pump_center_m=center.tolist(),window_bounds_m=[p.tolist() for p in bounds['window']],
        distance_center_m=r_center,distance_nearest_window_m=r_near,
        exterior_center_db=outdoor_level(r_center),exterior_nearest_db=exterior,
        assumptions=dict(window_closed=True,street_window_rw_plus_ctr_min_db=40,
            window_rating_scope='complete window including frame, for ordered size and opening type',
            mechanical_ventilation=True,reference_db_at5m=38,reflection_allowance_db=3,
            effective_installed_reduction_db=[25,30],
            status='conditional airborne screening; window Rw+Ctr does not alone establish this whole-facade reduction',
            excludes='structure-borne paths, ventilation system noise, actual road background and spectral facade data'),
        cases=rows,indoor_night_limit_db=30,indoor_night_tonal_limit_db=25,
        background_addition_examples_db={str(b):noise_addition(b,max(x['normal_inside_db']for x in rows)) for b in (25,30,35)},
        references=dict(lg=LG_SOUND_SOURCE,glazing=GLAZING_SOURCE,window=WINDOW_SOURCE,ventilation=VENTILATION_SOURCE,limits=LIMIT_SOURCE))


if __name__=='__main__':
    r=run()
    Path('cache/heating_noise.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(r,ensure_ascii=False,indent=2))
