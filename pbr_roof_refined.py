"""Refine the vertical roof-silhouette screening, without changing issued PBŘ.

Gables follow the roof outline, instead of full rectangles. Irradiance-vector
components are integrated analytically over planar polygons and combined before
optimising receiver azimuth. This remains a projected-radiator fire scenario,
not a validated model of flames or a calculation proving the actual roof's PNP.
"""
from dataclasses import asdict, dataclass
import hashlib
import json

import numpy as np
from shapely.geometry import box, shape

from pbr_distances import (CRITICAL_FLUX, contour_polygon, emitted_flux, prepare_site,
                           read_openings, rectangle_factors, rectangle_vertical_bound)
from pbr_roof_sensitivity import (ROOT, evaluate, opening_radiators, parcel_impacts,
                                  plot_results, roof_geometry, roof_radiators)

OUTPUT = ROOT/'build/house2/pbr_roof_refined'
BASELINE = ROOT/'build/house2/pbr_roof_sensitivity.json'


@dataclass(frozen=True)
class Emitter:
    name: str
    group: str
    axis: int
    sign: int
    vertices: tuple
    emission_kw_m2: float
    rectangular: bool = False

    @property
    def plane(self):
        return self.vertices[0][self.axis]


def emitter(name, group, axis, sign, plane, outline, flux, rectangular=False):
    """Outline coordinates are tangent-to-wall and height, in metres."""
    vertices = []
    for u, z in outline:
        p = [0., 0., float(z)]
        p[axis], p[1-axis] = float(plane), float(u)
        vertices.append(tuple(p))
    v = np.array(vertices)
    signed_area = sum(np.cross(a, b)[axis] for a, b in zip(v, np.roll(v, -1, axis=0)))
    if signed_area*sign < 0:
        vertices.reverse()
    return Emitter(name, group, axis, sign, tuple(vertices), flux, rectangular)


def from_rectangle(r):
    return emitter(r.name, r.group, r.axis, r.sign, r.plane,
                   ((r.u0, r.z0), (r.u1, r.z0), (r.u1, r.z1), (r.u0, r.z1)),
                   r.emission_kw_m2, True)


def refined_sources(geometry, openings):
    sources = [from_rectangle(r) for r in opening_radiators(openings)]
    x0, y0, x1, y1 = geometry['bounds']
    z0, ze, zr = (geometry[k] for k in ('lowest_edge_z', 'lowest_tile_z', 'ridge_z'))
    # Keep both side/eave projections at their original bounding dimensions.
    # Only the roof outline replaces the invented upper gable corners.
    sides = roof_radiators(geometry['bounds'], z0, zr)[:2]
    sources.extend(from_rectangle(r) for r in sides)
    outline = ((x0, z0), (x1, z0), (x1, ze), ((x0+x1)/2, zr), (x0, ze))
    sources.extend(emitter(name, 'roof', 1, sign, plane, outline, emitted_flux(30.))
                   for name, sign, plane in (('Street gable silhouette', -1, y0),
                                              ('Garden gable silhouette', 1, y1)))
    return sources


def polygon_horizontal_vector(vertices, x, y, z):
    """Integral of horizontal ray components dΩ/π, via spherical boundary edges.

    Vertices must wind towards the outward emitter normal; receivers must be on
    its front side. Negative receiver cosines are NOT clipped in this vector;
    callers verify the common optimum before using its norm as physical flux.
    """
    mx, my = np.zeros_like(x, dtype=float), np.zeros_like(y, dtype=float)
    for a, b in zip(vertices, (*vertices[1:], vertices[0])):
        ax, ay, az = a[0]-x, a[1]-y, a[2]-z
        bx, by, bz = b[0]-x, b[1]-y, b[2]-z
        cx, cy, cz = ay*bz-az*by, az*bx-ax*bz, ax*by-ay*bx
        cross = np.sqrt(cx*cx+cy*cy+cz*cz)
        angle = np.arctan2(cross, ax*bx+ay*by+az*bz)
        weight = np.divide(angle, cross, out=np.zeros_like(cross), where=cross > 1e-14)
        mx -= cx*weight/(2*np.pi)
        my -= cy*weight/(2*np.pi)
    return mx, my


def faces_receiver(vertices, vx, vy, x, y):
    """Whether every source ray has a nonnegative cosine at this azimuth."""
    valid = np.ones_like(x, dtype=bool)
    for sx, sy, _ in vertices:
        valid &= (sx-x)*vx+(sy-y)*vy >= -1e-10
    return valid


def source_vector_and_bound(source, x, y, z):
    d = source.sign*((x if source.axis == 0 else y)-source.plane)
    forward = d > 1e-8
    if source.rectangular:
        v = np.asarray(source.vertices)
        u = y if source.axis == 0 else x
        a, b = v[:, 1-source.axis].min()-u, v[:, 1-source.axis].max()-u
        lo, hi = v[:, 2].min()-z, v[:, 2].max()-z
        distance = np.maximum(d, 1e-6)
        normal, tangent = rectangle_factors(a, b, lo, hi, distance)
        vx, vy = ((-source.sign*normal, tangent) if source.axis == 0 else
                  (tangent, -source.sign*normal))
        bound = rectangle_vertical_bound(a, b, lo, hi, distance)
    else:
        vx, vy = polygon_horizontal_vector(source.vertices, x, y, z)
        valid = faces_receiver(source.vertices, vx, vy, x, y)
        # A single planar Lambertian emitter cannot give a view factor > 1.
        # The fallback avoids underestimating cones with clipped receiver rays.
        bound = np.where(valid, np.minimum(1., np.hypot(vx, vy)), 1.)
    flux = source.emission_kw_m2
    return (np.where(forward, vx*flux, 0.), np.where(forward, vy*flux, 0.),
            np.where(forward, bound*flux, 0.), forward)


def height_samples(sources, step):
    zs = [z for s in sources for _, _, z in s.vertices]
    return np.unique(np.r_[np.arange(min(zs), max(zs), step), zs,
                           [(min(p[2] for p in s.vertices)+max(p[2] for p in s.vertices))/2
                            for s in sources]])


def fields_at_points(sources, x, y, z_step, *, progress=False):
    """One shared height and receiving direction, with rigorous azimuth fallback.

    When all rays face the resultant horizontal vector its norm is the exact
    maximum over vertical receivers. Else retain the sum of individually safe
    source bounds. Thus no reduction is taken from negative receiving cosines.
    No receiver-height, terrain or building-screening benefit is applied.
    """
    maxima = {k: np.zeros_like(x, dtype=float) for k in ('windows', 'roof', 'combined')}
    heights = {k: np.zeros_like(x, dtype=float) for k in maxima}
    fallback = np.zeros_like(x, dtype=bool)
    zs = height_samples(sources, z_step)
    for zi, z in enumerate(zs):
        vectors = [source_vector_and_bound(s, x, y, z) for s in sources]
        for key in maxima:
            selected = [i for i, s in enumerate(sources) if key == 'combined' or s.group == key]
            vx = sum((vectors[i][0] for i in selected), np.zeros_like(x))
            vy = sum((vectors[i][1] for i in selected), np.zeros_like(x))
            valid = np.ones_like(x, dtype=bool)
            for i in selected:
                valid &= ~vectors[i][3] | faces_receiver(sources[i].vertices, vx, vy, x, y)
            independent = sum((vectors[i][2] for i in selected), np.zeros_like(x))
            value = np.where(valid, np.hypot(vx, vy), independent)
            larger = value > maxima[key]
            heights[key] = np.where(larger, z, heights[key])
            if key == 'combined':
                fallback = np.where(larger, ~valid, fallback)
            maxima[key] = np.maximum(maxima[key], value)
        if progress and zi % 40 == 0:
            print(f'  height {zi+1}/{len(zs)}, Z={z:.2f} m', flush=True)
    return maxima, heights, fallback


def calculate(sources, width, depth, step, z_step):
    x = np.arange(-10., width+10.+step/2, step)
    y = np.arange(-10., depth+10.+step/2, step)
    xx, yy = np.meshgrid(x, y)
    values, heights, fallback = fields_at_points(sources, xx, yy, z_step, progress=True)
    for v in values.values():
        if np.max(np.r_[v[0], v[-1], v[:, 0], v[:, -1]]) >= CRITICAL_FLUX:
            raise ValueError('Refined radiation envelope reaches the grid boundary')
    polygons = {name: contour_polygon(x, y, v, CRITICAL_FLUX) for name, v in values.items()}
    return polygons, (x, y, values, heights, fallback)


def model_geometry(geometry, width, depth):
    f = geometry['facade_thickness']
    return box(-f, -f, width+f, depth+f), box(*geometry['bounds'])


def neighbour_boundary_peaks(sources, site, spacing=.05):
    """Check cadastral house boundaries; maximise over all receiving heights.

    This deliberately does not restrict reception to surveyed window heights.
    Heights are model Z, not sea-level elevations or actual neighbour openings.
    """
    origin = np.array(site['placed'](0., 0.))
    basis = np.column_stack((np.array(site['placed'](1., 0.))-origin,
                             np.array(site['placed'](0., 1.))-origin))
    inverse = np.linalg.inv(basis)
    result = {}
    for parcel, building in site['parcels'].items():
        boundary = building.boundary
        points = np.array([boundary.interpolate(t).coords[0]
                           for t in np.arange(0., boundary.length, spacing)])
        # Include all corners, not just equally spaced interpolation points.
        points = np.vstack((points, np.asarray(building.exterior.coords)))
        model = (inverse @ (points-origin).T).T
        values, heights, fallback = fields_at_points(sources, model[:,0], model[:,1], .05)
        maximum = int(np.argmax(values['combined']))
        result[parcel] = dict(peak_kw_m2=float(values['combined'][maximum]),
            receiver_model_xyz=[*model[maximum].tolist(), float(heights['combined'][maximum])],
            receiver_map_xy=points[maximum].tolist(), azimuth_fallback=bool(fallback[maximum]),
            boundary_sample_spacing_m=spacing,
            meaning='Maximum along cadastral facade outline, unrestricted receiving height; not an actual window')
    return result


def main():
    source, ifc = ROOT/'house2.py', ROOT/'house2.ifc'
    openings, width, depth = read_openings(ifc, source)
    geometry = roof_geometry(source, ifc)
    sources = refined_sources(geometry, openings)
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (source, ifc)}
    previous = json.loads(BASELINE.read_text())
    if previous['source_hashes'] != hashes:
        raise ValueError('Baseline uses different building inputs; refresh the original comparison first')
    print('Refined coarse grid: XY 0.20 m, Z 0.10 m', flush=True)
    coarse, _ = calculate(sources, width, depth, .20, .10)
    print('Refined fine grid: XY 0.10 m, Z 0.05 m', flush=True)
    fine, raster = calculate(sources, width, depth, .10, .05)
    changes = {name: coarse[name].hausdorff_distance(fine[name]) for name in fine}
    if max(changes.values()) > .15:
        raise ValueError(f'Grid refinement exceeds screening tolerance: {changes}')
    house, roof = model_geometry(geometry, width, depth)
    site = prepare_site(width, depth)
    cases = evaluate(fine, house, roof, site, .20)
    result = dict(status='refined projected-roof radiation screening; not final PNP',
        roof=geometry, allowance_m=.20, grid_xy_m=.10, grid_z_m=.05,
        critical_flux_kw_m2=CRITICAL_FLUX, mesh_change_m=changes,
        source_hashes=hashes, sources=[asdict(s) for s in sources], cases=cases,
        assumptions=['Same fire loads as baseline: roof 30, windows/doors 55 kg/m2.',
            'Roof gable silhouettes follow triangular roof plus lower fascia band.',
            'Side/eave sources remain full bounding rectangles at the projecting edges.',
            'One shared receiver height and azimuth; safe independent bounds where needed.',
            'No shielding, terrain relief or receiver-height benefit.',
            'Not sloping-tile integration, flame modelling, roof classification or a roof exemption.',
            'No vertical PNP, falling-parts, escape-route or reverse-neighbour assessment.'])
    result['outside_area_by_parcel_m2'] = parcel_impacts(
        shape(cases['combined']['outside_geometry_map']), site)
    result['neighbour_boundary_peaks'] = neighbour_boundary_peaks(sources, site)
    raw = evaluate(fine, house, roof, site, 0.)
    result['without_numerical_allowance'] = {
        name: {key: value for key, value in case.items() if not key.startswith('geometry')
               and not key.startswith('outside_geometry')} for name, case in raw.items()}
    x, y, values, heights, fallback = raster
    band = np.abs(values['combined']-CRITICAL_FLUX) < .5
    result['azimuth_fallback_near_contour'] = dict(points=int(band.sum()),
        fallback_points=int((band & fallback).sum()))
    np.savez_compressed(OUTPUT.with_suffix('.npz'), x=x, y=y, **values,
                        maximizing_height=heights['combined'], azimuth_fallback=fallback)
    OUTPUT.with_suffix('.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    plot_results(result, house, roof, site, output=OUTPUT,
        baseline=shape(previous['cases']['combined']['geometry_map']),
        title='Zpřesnění požárně otevřené střechy – porovnávací výpočet\n'
              'Trojúhelníkové štíty a společný směr příjmu; nejde o konečný PNP')
    for key, case in cases.items():
        print(key, json.dumps({k: v for k, v in case.items() if not k.startswith('geometry')
                              and not k.startswith('outside_geometry')}, ensure_ascii=False), flush=True)
    print('Mesh changes:', changes, flush=True)
    print('Fallback near contour:', result['azimuth_fallback_near_contour'], flush=True)
    print('Outside area by parcel:', result['outside_area_by_parcel_m2'], flush=True)
    print('Outputs:', OUTPUT, flush=True)


if __name__ == '__main__':
    main()
