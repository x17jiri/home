"""Candidate straight beams BELOW treads: member screening, not joint design.

Uses cached, hash-checked stair geometry. No IFC or official output is changed.
Sections are full rectangles measured perpendicular to the beam slope, with no
sawtooth notches or toe clipping. End supports restrain twist and lateral motion.
Two beam centrelines are 100 mm inboard of the tread ends. Treads need hold-down
connections because a load on an overhang can lift the opposite support.
"""
import hashlib
import json
from math import atan, cos, sin, sqrt, pi
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def loss(minutes):
    if minutes < 0:
        raise ValueError('Negative fire duration')
    return (.8 * minutes + 7 * min(minutes / 20, 1)) / 1000


def tread_moments(width, inset, dead, uniform, point):
    """Conservative envelopes, kN/m and kN; separate live UDL/point cases.

    Simple supports at inset and width-inset, with end cantilevers. Absolute
    dead moment bound is added without taking credit for beneficial hogging.
    """
    span = width - 2 * inset
    if inset < 0 or span <= 0:
        raise ValueError('Invalid support positions')
    dead_bound = dead * width ** 2 / 8
    return max(dead_bound + uniform * max(span ** 2 / 8, inset ** 2 / 2),
               dead_bound + point * max(span / 4, inset))


def stability(b, h, length, fm, fc, e):
    # No intermediate lateral restraint credited. Top-edge loading allowance.
    critical = .78 * b ** 2 / (h * (length + 2 * h)) * e
    slender = sqrt(fm / critical)
    kcrit = (1 if slender <= .75 else 1.56 - .75 * slender
             if slender <= 1.4 else 1 / slender ** 2)
    relative = length / (b / sqrt(12)) / pi * sqrt(fc / e)
    k = .5 * (1 + .2 * (relative - .3) + relative ** 2)
    kc = 1 if relative <= .3 else 1 / (k + sqrt(k ** 2 - relative ** 2))
    return kcrit, kc


def check(flight, beam_width, beam_depth, tread_thickness, minutes, inset=.10):
    width, run = flight['width'], flight['length']
    going = flight['tread_length']
    angle = atan(flight['riser_height'] / going)
    cs = cos(angle)
    length = run / cs
    span = width - 2 * inset
    # Original uncharred self-weight retained throughout the fire.
    volume = (2 * beam_width * beam_depth * length
              + flight['treads'] * width * going * tread_thickness
              + flight['treads'] * beam_width * going * flight['riser_height'])
    dead = 5 * volume / run + .20  # whole flight, including railing allowance
    tread_dead = 5 * going * tread_thickness
    checks = {}
    for label, d, g_factor, q_factor, strength, e_factor in (
            ('ambient_uls', 0, 1.35, 1.5, .8 / 1.3, 1),
            ('fire', loss(minutes), 1, .3, 1.25, 1.25)):
        b, h = beam_width - 2 * d, beam_depth - 2 * d
        tb, th = going - 2 * d, tread_thickness - 2 * d
        if min(b, h, tb, th) <= 0:
            checks[label] = {'pass': False, 'reason': 'No effective section'}
            continue
        fm, fc, fv = (22 * strength, 20 * strength, 3.8 * strength)
        # Point at tread tip amplifies the nearer beam reaction; do not simply
        # allocate half the point load to each beam.
        point = q_factor * 4 * (1 + inset / span)
        uniform = (g_factor * dead + q_factor * 4 * width) / 2
        moment = max(uniform * run ** 2 / 8,
                     g_factor * dead / 2 * run ** 2 / 8 + point * run / 4)
        reaction = max(uniform * run / 2, g_factor * dead * run / 4 + point)
        mr = fm * 1000 * b * h ** 2 / 6
        vr = fv * 1000 * .67 * b * h / 1.5
        kcrit, kc = stability(b, h, length, fm, fc, 6700 * e_factor)
        axial = reaction * sin(angle)
        # Linear sum is conservative relative to squared bending interaction.
        combined = moment / (kcrit * mr) + axial / (kc * fc * 1000 * b * h)
        beam_shear = reaction * cs / vr
        tm = tread_moments(width, inset, g_factor * tread_dead,
                           q_factor * 4 * going, q_factor * 4)
        tmr = fm * 1000 * tb * th ** 2 / 6
        tvr = fv * 1000 * .67 * tb * th / 1.5
        tv = (g_factor * tread_dead * width
              + q_factor * max(4 * going * width, 4 * (1 + inset / span)))
        utilisation = dict(beam_combined_stability=combined,
                           beam_shear=beam_shear, tread_bending=tm / tmr,
                           tread_shear=tv / tvr)
        checks[label] = dict(effective_beam_mm=[b * 1000, h * 1000],
            effective_tread_mm=[tb * 1000, th * 1000],
            beam_moment_knm=moment, beam_reaction_bound_kn=reaction,
            tread_moment_knm=tm, utilisation=utilisation,
            **{'pass': max(utilisation.values()) <= 1})
    # Conservative instantaneous deflection bound, plus kdef=0.6 creep under
    # dead + 0.3 live; normal deflection divided by cos to bound vertical motion.
    ei = 10000e3 * beam_width * beam_depth ** 3 / 12
    def deflection(g, q, p):
        return (5 * g * cs ** 2 * length ** 4 / (384 * ei)
                + max(5 * q * cs ** 2 * length ** 4 / (384 * ei),
                      p * cs * length ** 3 / (48 * ei))) / cs
    upper_deflection = (deflection(dead / 2, 4 * width / 2, 4 * (1 + inset / span))
                        + .6 * deflection(dead / 2, .3 * 4 * width / 2,
                                           .3 * 4 * (1 + inset / span)))
    return dict(section_mm=[beam_width * 1000, beam_depth * 1000],
        tread_thickness_mm=tread_thickness * 1000, duration_min=minutes,
        inclined_length_m=length, tread_support_centres_m=span,
        timber_volume_m3=volume, checks=checks,
        vertical_deflection_upper_bound_mm=upper_deflection * 1000,
        reference_L_over_300_mm=length / 300 * 1000,
        complete_stair_fire_resistance_verified=False)


def calculate():
    base = json.loads((ROOT / 'build/house2/pbr_stair_flights.json').read_text())
    digest = hashlib.sha256((ROOT / 'house2.py').read_bytes()).hexdigest()
    geometry = {key: row['geometry'] for key, row in base['flights'].items()}
    if digest != base['source_sha256']:
        path = ROOT / 'build/house2/stair_headroom.json'
        current = json.loads(path.read_text()) if path.exists() else {}
        if current.get('source_sha256') != digest:
            raise ValueError('Run stair_headroom.py to refresh current under-beam geometry')
        geometry = current['geometry']
    variants = {'R15_100x200_tread60': (.10, .20, .06, 15),
                'R15_120x200_tread60': (.12, .20, .06, 15),
                'R30_120x200_tread90': (.12, .20, .09, 30)}
    return dict(source_sha256=digest, geometry_changed=False,
        assumptions='C22 solid softwood; beta_n=0.8; all four beam/tread faces; '
        'G+0.3Q fire, 1.35G+1.5Q ambient; separate qk=4 kN/m2 and Qk=4 kN; '
        'tread grain across flight; 100mm inset support centrelines; '
        'no sawtooth notches; restrained beam ends, no intermediate bracing; '
        'member screening excludes seats, joints, supports, headroom and vibration',
        variants={name: {key: check(row, *args)
                         for key, row in geometry.items()}
                  for name, args in variants.items()})


if __name__ == '__main__':
    result = calculate()
    path = ROOT / 'build/house2/pbr_stair_underbeams.json'
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    for name, flights in result['variants'].items():
        print(name)
        for key, row in flights.items():
            print(key, json.dumps(row['checks']),
                  'deflection_mm', round(row['vertical_deflection_upper_bound_mm'], 2))
