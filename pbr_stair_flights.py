"""R15 member screen of the current open-riser softwood stair geometry.

Run with .venv-pdf/bin/python pbr_stair_flights.py. Executes house2 in memory
with House.write disabled; no IFC, drawings or official reports are changed.
Results are not a staircase classification: seats, joints, supports, bracing,
grain orientation, grading and the specified fire exposure require detailing.
"""
from contextlib import redirect_stdout
from dataclasses import dataclass, replace, asdict
from io import StringIO
from math import atan, cos, sin, sqrt
from pathlib import Path
from unittest.mock import patch
import hashlib
import json
import runpy
import sys

import ifcopenshell.geom
import ifcopenshell.util.shape
import numpy as np
from ifc_utils import House

ROOT=Path(__file__).resolve().parent


@dataclass(frozen=True)
class Timber:
    grade: str='C22 assumed minimum; model material is ungraded Wood'
    fm_mpa: float=22.
    fv_mpa: float=3.8
    e005_mpa: float=6700.
    kfi: float=1.25
    unit_weight_kn_m3: float=5.
    beta_mm_min: float=.8


def effective_loss(minutes=15., beta=.8, full_zero_strength=False):
    if minutes<0 or beta<=0:raise ValueError('Invalid fire parameters')
    return (beta*minutes+7*(1. if full_zero_strength else min(minutes/20,1)))/1000


def tread_check(width, going=.27, thickness=.04, stringer=.05, *, timber=Timber(),
                top_exposed=True, qk=4., Qk=4., psi=.3, full_zero_strength=False):
    d=effective_loss(beta=timber.beta_mm_min,full_zero_strength=full_zero_strength)
    b=going-2*d  # front and back edges are exposed in this open-riser model
    h=thickness-d*(2 if top_exposed else 1)
    if min(b,h)<=0:raise ValueError('No effective tread section')
    resistance=timber.kfi*timber.fm_mpa*1000*b*h*h/6 # kNm
    shear_resistance=timber.kfi*timber.fv_mpa*1000*(.67*b*h)/1.5 # kN
    rows=[]
    for label,span in [('clear',width-2*stringer),('overall_conservative',width)]:
        # Original self weight remains throughout; no beneficial load loss.
        dead=timber.unit_weight_kn_m3*going*thickness
        uniform=(dead+psi*qk*going)*span**2/8
        point=dead*span**2/8+psi*Qk*span/4
        shear=max((dead+psi*qk*going)*span/2,dead*span/2+psi*Qk/2)
        rows.append(dict(span_case=label,span_m=span,uniform_moment_knm=uniform,
            point_moment_knm=point,bending_utilisation=max(uniform,point)/resistance,
            shear_utilisation=shear/shear_resistance))
    return dict(original_thickness_mm=thickness*1000,effective_width_mm=b*1000,
        effective_thickness_mm=h*1000,effective_loss_per_face_mm=d*1000,
        moment_resistance_knm=resistance,top_exposed=top_exposed,
        qk_kn_m2=qk,Qk_kn=Qk,psi_fire=psi,spans=rows,
        member_section_pass=all(max(r['bending_utilisation'],r['shear_utilisation'])<=1 for r in rows))


def stringer_check(flight,volume,*,timber=Timber(),qk=4.,Qk=4.,psi=.3):
    run=flight['length'];b0=flight['stringer_thickness'];hv=flight['stringer_height']
    angle=atan(flight['riser_height']/flight['tread_length']);cs=cos(angle)
    d=effective_loss(beta=timber.beta_mm_min)
    b=b0-2*d
    x=np.linspace(0,run,1001)
    # Actual modeled 300 mm is VERTICAL, not normal to the inclined stringer.
    # The base is clipped to the finished floor, reducing depth near the toe.
    nominal_depth=np.minimum(hv,flight['riser_height']+x*np.tan(angle))*cs
    h=nominal_depth-2*d
    if min(b,float(h.min()))<=0:raise ValueError('No effective stringer section')
    section=b*h*h/6
    mr=timber.kfi*timber.fm_mpa*1000*section
    g=volume*timber.unit_weight_kn_m3/run+.20 # railings/fixings: 0.20 kN/m per flight
    w=(g+psi*qk*flight['width'])/2
    moment_uniform=w*x*(run-x)/2
    # Point load can sit beside one stringer; assign all of it to that stringer.
    # Envelope at every section for any position of the point along the run.
    moment_point=(g/2)*x*(run-x)/2+psi*Qk*x*(run-x)/run
    moment=np.maximum(moment_uniform,moment_point)
    # Upper bound on reactions for the independently placed point load.
    reaction=max(w*run/2,g*run/4+psi*Qk)
    shear=reaction*cs
    shear_resistance=timber.kfi*timber.fv_mpa*1000*.67*b*h/1.5
    # Illustrate dependence on lateral restraint, rather than silently taking
    # credit for unverified tread connections. Ends fork-supported is assumed.
    length=run/cs
    efi=timber.kfi*timber.e005_mpa
    stability={}
    for label,unbraced in [('no_intermediate_bracing',length),
                           ('bracing_at_every_tread',flight['tread_length']/cs)]:
        effective_length=unbraced+2*h # conservative top-edge loading allowance
        sigma_critical=.78*b*b/(h*effective_length)*efi
        slender=np.sqrt(timber.kfi*timber.fm_mpa/sigma_critical)
        kcrit=np.where(slender<=.75,1.,np.where(slender<=1.4,1.56-.75*slender,1/slender**2))
        stability[label]=dict(max_bending_utilisation=float(np.max(moment/(mr*kcrit))),
            min_kcrit=float(kcrit.min()),unbraced_length_m=unbraced,
            note='Bending-only stability screen; axial interaction, fork restraints and brace connections unverified')
    return dict(original_section_mm=[b0*1000,hv*1000],original_depth_is_vertical=True,
        slope_degrees=float(np.degrees(angle)),inclined_length_m=length,
        effective_thickness_mm=b*1000,effective_depth_mm=[float(h.min()*1000),float(h.max()*1000)],
        dead_load_flight_kn_m=g,max_moment_knm=float(moment.max()),
        max_braced_section_bending_utilisation=float(np.max(moment/mr)),
        max_section_shear_utilisation=float(np.max(shear/shear_resistance)),
        lateral_stability=stability,
        member_section_pass=bool(max(float(np.max(moment/mr)),float(np.max(shear/shear_resistance)))<=1),
        full_member_R15_verified=False)


def calculate():
    source=ROOT/'house2.py'
    with patch.object(sys,'argv',[str(source)]),patch.object(House,'write'),redirect_stdout(StringIO()):
        v=runpy.run_path(str(source))
    settings=ifcopenshell.geom.settings()
    result={}
    for key in ('basement_lower_stairs','basement_upper_stairs','lower_stairs','upper_stairs'):
        stair=v[key]
        if stair.construction!='timber':raise ValueError('Stair construction changed')
        if stair.stringer_position != 'side':
            raise ValueError('This historical side-stringer screen does not apply to under-beam stairs')
        fields=('width','length','riser_height','tread_length','risers','treads',
                'tread_thickness','stringer_thickness','stringer_height')
        geometry={name:getattr(stair,name) for name in fields}
        shape=ifcopenshell.geom.create_shape(settings,stair.flight)
        volume=ifcopenshell.util.shape.get_volume(shape.geometry)
        kwargs=dict(width=stair.width,going=stair.tread_length,
                    thickness=stair.tread_thickness,stringer=stair.stringer_thickness)
        result[key]=dict(name=stair.Name,geometry=geometry,timber_volume_m3=volume,
            tread_all_exposed=tread_check(**kwargs),
            tread_top_unexposed=tread_check(**kwargs,top_exposed=False),
            tread_less_severe_load=tread_check(**kwargs,qk=3,Qk=2),
            tread_full_characteristic_point_load=tread_check(**kwargs,psi=1),
            tread_full_7mm_zero_strength=tread_check(**kwargs,full_zero_strength=True),
            trial_60mm_tread=tread_check(**{**kwargs,'thickness':.06}),
            stringers=stringer_check(geometry,volume))
    return dict(method='EN 1995-1-2 reduced-section member screening; no tested stair classification',
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),timber=asdict(Timber()),
        exposure='Unprotected softwood; all accessible tread faces and all stringer faces; no credit for wall contact',
        loads='G + 0.3 Q, separate 4 kN/m2 and 4 kN point cases; 3/2 and unreduced point-load sensitivities',
        grain='Tread grain must run across stair width, parallel to its span',
        all_flights_R15_verified=False,geometry_changed=False,flights=result)


if __name__=='__main__':
    r=calculate()
    dest=ROOT/'build/house2/pbr_stair_flights.json';dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
    for row in r['flights'].values():
        print(row['name'],json.dumps(dict(
            tread_bending=[round(s['bending_utilisation'],2) for s in row['tread_all_exposed']['spans']],
            tread_from_below=[round(s['bending_utilisation'],2) for s in row['tread_top_unexposed']['spans']],
            trial60=[round(s['bending_utilisation'],2) for s in row['trial_60mm_tread']['spans']],
            stringer_bending=round(row['stringers']['max_braced_section_bending_utilisation'],2),
            stringer_ltb=row['stringers']['lateral_stability'])),flush=True)
    print(dest)
