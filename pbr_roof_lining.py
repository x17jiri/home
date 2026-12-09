"""Check the lining battens and calculate connection actions, not a roof rating.

Run with .venv-pdf/bin/python pbr_roof_lining.py. Reads house2.py as data;
does not execute/regenerate the house. Fire results require the lining and its
supports to remain protected. The K2 classification's applicability is a
separate evidence requirement, not an outcome of this static calculation.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from math import atan, cos, isfinite, sin
from pathlib import Path

from roof_frame_3d_house2 import House2Inputs

ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Batten:
    width_m: float = .060
    depth_m: float = .040
    centres_m: float = .400
    support_span_m: float = 1.005
    load_n_m2: float = 600.
    slope_radians: float = .627694969
    # C22, service classes 1/2, permanent load; no system-strength enhancement.
    bending_mpa: float = 22.
    shear_mpa: float = 3.8
    e_mean_mpa: float = 10000.
    creep_factor: float = .8  # conservative service class 2
    kmod: float = .6
    gamma_m: float = 1.3
    kfi: float = 1.25
    kcr: float = .67  # conservative cracked effective width for shear
    force_eccentricity_m: float = .270


def calculate_batten(b: Batten) -> dict:
    for name in ('width_m', 'depth_m', 'centres_m', 'support_span_m',
                 'load_n_m2', 'bending_mpa', 'shear_mpa', 'e_mean_mpa'):
        value = getattr(b, name)
        if not isfinite(value) or value <= 0:
            raise ValueError(f'{name} must be finite and positive')
    if b.support_span_m < b.centres_m:
        raise ValueError('This check is for battens spanning across rafters')
    # N/mm, mm, N/mm². Both gravity components bend the batten. Add the two
    # bending utilisation terms with km=1; do not check them in isolation.
    width, depth = b.width_m*1000, b.depth_m*1000
    span = b.support_span_m*1000
    w = b.load_n_m2*b.centres_m/1000
    modulus_normal = width*depth**2/6
    modulus_tangent = depth*width**2/6
    inertia = min(width*depth**3, depth*width**3)/12
    mk = w*span**2/8
    vk = w*span/2
    sigma_normal = 1.35*mk*abs(cos(b.slope_radians))/modulus_normal
    sigma_tangent = 1.35*mk*abs(sin(b.slope_radians))/modulus_tangent
    sigma_d = sigma_normal+sigma_tangent
    tau_d = 1.5*1.35*vk/(b.kcr*width*depth)
    fm_d = b.kmod*b.bending_mpa/b.gamma_m
    fv_d = b.kmod*b.shear_mpa/b.gamma_m
    # Whole gravity acting about the weakest axis bounds the resultant
    # deflection. It does NOT bound a sum of bending utilisation terms.
    delta_inst = 5*w*span**4/(384*b.e_mean_mpa*inertia)
    delta_final = delta_inst*(1+b.creep_factor)
    # A two-span continuous batten can give R=1.25*w*L at the middle support.
    # Use that reaction for every fixture, covering the simply-supported case.
    reaction_k = 1.25*w*span
    reaction_d = 1.35*reaction_k
    normal_d = reaction_d*cos(b.slope_radians)
    tangent_d = reaction_d*sin(b.slope_radians)
    bending_fi = (sigma_d/1.35)/(b.kfi*b.bending_mpa)
    shear_fi = (1.5*vk/(b.kcr*width*depth))/(b.kfi*b.shear_mpa)
    return {
        'batten_mm': [width, depth], 'support_span_mm': span,
        'batten_centres_mm': b.centres_m*1000,
        'lining_load_n_m2': b.load_n_m2,
        'bending_stress_uls_mpa': sigma_d,
        'bending_stress_normal_uls_mpa': sigma_normal,
        'bending_stress_tangent_uls_mpa': sigma_tangent,
        'bending_resistance_uls_mpa': fm_d,
        'bending_utilisation_uls': sigma_d/fm_d,
        'shear_stress_uls_mpa': tau_d,
        'shear_resistance_uls_mpa': fv_d,
        'shear_utilisation_uls': tau_d/fv_d,
        'instant_deflection_mm': delta_inst,
        'final_deflection_mm_sc2': delta_final,
        'deflection_limit_mm_L300': span/300,
        'deflection_utilisation': delta_final/(span/300),
        'fixture_reaction_uls_n': reaction_d,
        'fixture_normal_uls_n': normal_d,
        'fixture_tangent_uls_n': tangent_d,
        'fixture_eccentric_moment_uls_nm': tangent_d*b.force_eccentricity_m,
        'fixture_reaction_fire_n': reaction_k,
        'fixture_eccentric_moment_fire_nm':
            reaction_k*sin(b.slope_radians)*b.force_eccentricity_m,
        'protected_batten_bending_utilisation_fire': bending_fi,
        'protected_batten_shear_utilisation_fire': shear_fi,
        'batten_ambient_checks_pass': max(sigma_d/fm_d, tau_d/fv_d,
                                        delta_final/(span/300)) <= 1,
        'fire_result_condition':
            'Only valid while the timber batten remains protected; '
            'not verification of lining fall-off or roof R15.',
    }


def calculate() -> dict:
    data = House2Inputs(ROOT/'house2.py')
    stations = data.get('RAFTER_Y_POSITIONS')
    span = max(b-a for a, b in zip(stations, stations[1:]))
    width, depth = data.get('ROOF_LINING_BATTEN_SIZE')
    centres = data.get('ROOF_LINING_BATTEN_SPACING')
    b = Batten(width_m=width, depth_m=depth, centres_m=centres,
               support_span_m=span,
               slope_radians=atan(data.get('ROOF_REFERENCE_SLOPE')))
    result = calculate_batten(b)
    # 3x10 ordinary Fermacell: 34.5kg/m²; under-rafter stone wool assumed
    # <=60kg/m³, timber mean density conservatively 500kg/m³.
    mass = (34.5 + .200*60 + width*depth/centres*500 + 10.)
    result['component_mass_budget_kg_m2'] = mass
    result['gravity_for_load_allowance_m_s2'] = 10.
    result['mass_budget_fits_60_kg_m2'] = mass <= 60
    result['scope'] = 'batten section and connection actions; connections unverified'
    result['roof_R15_verified'] = False
    return result


if __name__ == '__main__':
    result = calculate()
    path = ROOT/'build/house2/pbr_roof_lining.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
    print(json.dumps(result, indent=2, ensure_ascii=False))
