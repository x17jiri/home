"""Whole-roof fire-open sensitivity, separate from the issued PBŘ drawings.

Run with .venv-pdf/bin/python pbr_roof_sensitivity.py. Four bounding vertical
roof silhouettes at the actual projecting edges, p_v=30, radiate together
with the windows/doors at p_v=55. This is a conservative screening surrogate,
not an approved classification or a complete normative PNP calculation.
"""
from dataclasses import asdict, dataclass
from pathlib import Path
import hashlib
import json

import numpy as np
from shapely.geometry import box

from pbr_distances import (
    CRITICAL_FLUX, centred_distance, contour_polygon, emitted_flux,
    prepare_site, read_openings, rectangle_vertical_bound, transformed_geometry,
)
from roof_frame_3d_house2 import House2Inputs

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT/'build/house2/pbr_roof_sensitivity'
# Historical whole-roof comparison, deliberately independent of the issued
# design's current 40 kg/m². Do not silently relabel/recompute this as a design.
DESIGN_FIRE_LOAD = 55.


@dataclass(frozen=True)
class Radiator:
    name: str
    group: str
    axis: int  # Outward normal is along global X (0) or Y (1).
    sign: int
    plane: float
    u0: float
    u1: float
    z0: float
    z1: float
    emission_kw_m2: float


def opening_radiators(openings):
    normals = {'street': (1, -1), 'garden': (1, 1), 'entry': (0, 1)}
    return [Radiator(o.name, 'windows', *normals[o.facade], o.plane,
                     o.u0, o.u1, o.z0, o.z1, emitted_flux(DESIGN_FIRE_LOAD))
            for o in openings]


def roof_radiators(bounds, z0, z1):
    """Full rectangular silhouettes; gables are intentionally overestimated."""
    x0, y0, x1, y1 = bounds
    flux = emitted_flux(30.)
    return [Radiator(name, 'roof', axis, sign, plane, a, b, z0, z1, flux)
            for name, axis, sign, plane, a, b in (
                ('East roof edge', 0, -1, x0, y0, y1),
                ('West roof edge', 0, 1, x1, y0, y1),
                ('Street roof edge', 1, -1, y0, x0, x1),
                ('Garden roof edge', 1, 1, y1, x0, x1))]


def fields(radiators, x, y, z_step):
    """Joint height maximum; different radiators may have different intensities.

    Each vertical radiator may choose its own optimal vertical receiver
    orientation. The sum bounds the irradiance for any one shared vertical
    orientation in this surrogate. Heights are shared when adding sources.
    """
    xx, yy = np.meshgrid(x, y)
    coordinates = (xx, yy)
    zs = np.unique(np.r_[np.arange(min(r.z0 for r in radiators),
                                  max(r.z1 for r in radiators), z_step),
                         [r.z1 for r in radiators],
                         [(r.z0+r.z1)/2 for r in radiators]])
    maxima = {key: np.zeros_like(xx) for key in ('windows', 'roof', 'combined')}
    entries = []
    for r in radiators:
        u = coordinates[1-r.axis]
        distance = r.sign*(coordinates[r.axis]-r.plane)
        entries.append((r, r.u0-u, r.u1-u, np.maximum(distance, 1e-6), distance > 1e-8))
    for z in zs:
        sums = {key: np.zeros_like(xx) for key in ('windows', 'roof')}
        for r, u0, u1, d, forward in entries:
            factor = rectangle_vertical_bound(u0, u1, r.z0-z, r.z1-z, d)
            sums[r.group] += np.where(forward, factor*r.emission_kw_m2, 0.)
        for key in sums:
            maxima[key] = np.maximum(maxima[key], sums[key])
        maxima['combined'] = np.maximum(maxima['combined'], sums['roof']+sums['windows'])
    return maxima


def calculate(radiators, width, depth, step, z_step):
    x = np.arange(-10., width+10.+step/2, step)
    y = np.arange(-10., depth+10.+step/2, step)
    values = fields(radiators, x, y, z_step)
    for v in values.values():
        if np.max(np.r_[v[0], v[-1], v[:, 0], v[:, -1]]) >= CRITICAL_FLUX:
            raise ValueError('Radiation envelope reaches the grid boundary')
    polygons = {name: contour_polygon(x, y, v, CRITICAL_FLUX) for name, v in values.items()}
    return polygons, (x, y, values)


def roof_geometry(source, ifc_path):
    import ifcopenshell
    import ifcopenshell.geom
    g = House2Inputs(source).get
    w, d = g('HOUSE_WIDTH'), g('HOUSE_DEPTH')
    bounds = (-g('ROOF_EAVE_OVERHANG'), -g('ROOF_GABLE_OVERHANG'),
              w+g('ROOF_EAVE_OVERHANG'), d+g('ROOF_GABLE_OVERHANG'))
    model = ifcopenshell.open(str(ifc_path))
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    limits = []
    for slab in model.by_type('IfcSlab'):
        if slab.Name in ('East Roof tiles', 'West Roof tiles'):
            shape = ifcopenshell.geom.create_shape(settings, slab)
            v = np.asarray(shape.geometry.verts).reshape(-1, 3)
            limits.append((float(v[:, 2].min()), float(v[:, 2].max())))
    if len(limits) != 2:
        raise ValueError('Expected two roof tile surfaces')
    # Include the exposed timber fascia down to the actual horizontal eave cut.
    return dict(bounds=bounds, lowest_edge_z=g('ROOF_EAVE_CUT_Z'),
                lowest_tile_z=min(a for a, _ in limits), ridge_z=max(b for _, b in limits),
                facade_thickness=g('FACADE_INSULATION_THICKNESS')+g('FACADE_THICKNESS'))


def extents(polygon, bounds):
    x0, y0, x1, y1 = bounds
    a, b, c, d = polygon.bounds
    return dict(east=max(0., x0-a), west=max(0., c-x1),
                street=max(0., y0-b), garden=max(0., d-y1))


def evaluate(polygons, house, roof, site, allowance):
    results = {}
    for name, p in polygons.items():
        # A roof projection is itself part of the considered danger footprint.
        region = p.union(roof) if name != 'windows' else p
        envelope = region.buffer(allowance).difference(house)
        mapped = transformed_geometry(envelope, site['placed'])
        overlap = mapped.difference(site['site'])
        neighbours = []
        for number, building in site['parcels'].items():
            neighbours.append(dict(parcel=number,
                intersects=mapped.intersects(building), overlap_m2=mapped.intersection(building).area,
                clearance_m=mapped.distance(building)))
        results[name] = dict(distances_from_facades_m=extents(envelope, house.bounds),
            distances_from_roof_edges_m=extents(envelope, roof.bounds),
            outside_owned_parcels_m2=overlap.area, neighbours=neighbours,
            geometry_model=envelope.__geo_interface__, geometry_map=mapped.__geo_interface__,
            outside_geometry_map=overlap.__geo_interface__)
    return results


def parcel_impacts(outside, site):
    """Distinguish a private neighbour's parcel from the public sidewalk."""
    from cadastral_situation import layer_features
    from shapely.geometry import shape
    from shapely.ops import transform
    labels = {str(rec['ID_2']): rec['TEXT_KM'] for rec, _ in
              layer_features(site['cadastre'], 'PARCELY_KN_DEF')}
    affected = {}
    for rec, feature in layer_features(site['cadastre'], 'PARCELY_KN_P', site['bbox']):
        geometry = transform(site['frame'].to_local, shape(feature.__geo_interface__))
        area = geometry.intersection(outside).area
        if area > .0001:
            label = labels.get(str(rec['ID_2']), str(rec['ID_2']))
            affected[label] = affected.get(label, 0.)+area
    return affected


def plot_results(result, house, roof, site, *, output=OUTPUT, baseline=None, title=None,
                 legend_labels=None):
    import matplotlib
    matplotlib.use('Agg')
    matplotlib.rcParams['pdf.fonttype'] = 42
    matplotlib.rcParams['svg.fonttype'] = 'none'
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch, PathPatch
    from matplotlib.path import Path as MplPath
    from shapely.geometry import shape
    labels = legend_labels or {}

    def paint(ax, geometry, **kwargs):
        if geometry.is_empty:
            return
        if geometry.geom_type != 'Polygon':
            for p in geometry.geoms:
                paint(ax, p, **kwargs)
            return
        vertices, codes = [], []
        from shapely.geometry.polygon import orient
        geometry = orient(geometry, 1.)
        for ring in (geometry.exterior, *geometry.interiors):
            xy = list(ring.coords)
            vertices.extend(xy)
            codes.extend([MplPath.MOVETO]+[MplPath.LINETO]*(len(xy)-2)+[MplPath.CLOSEPOLY])
        ax.add_patch(PathPatch(MplPath(vertices, codes), **kwargs))

    fig, ax = plt.subplots(figsize=(11.7, 8.3))
    mapped_house = transformed_geometry(house, site['placed'])
    mapped_roof = transformed_geometry(roof, site['placed'])
    combined = shape(result['cases']['combined']['geometry_map'])
    window = shape(result['cases']['windows']['geometry_map'])
    outside = shape(result['cases']['combined']['outside_geometry_map'])
    paint(ax, site['site'], facecolor='#e7efdf', edgecolor='#4e6744', linewidth=1.5)
    paint(ax, combined, facecolor='#e9b5b2', edgecolor='#ae2424', alpha=.65, linewidth=1.6)
    paint(ax, window, facecolor='#85b6de', edgecolor='#216696', alpha=.65, linewidth=1.2)
    if baseline is not None:
        paint(ax, baseline, facecolor='none', edgecolor='#777777',
              linestyle='--', linewidth=1.5)
    paint(ax, outside, facecolor='none', edgecolor='#ad1717', hatch='///', linewidth=.5)
    for record, building in site['buildings']:
        paint(ax, building, facecolor='#d9d9d9', edgecolor='#555555', linewidth=.8)
    for parcel, building in site['parcels'].items():
        point = building.representative_point()
        ax.text(point.x, point.y, f'Soused\nparc. {parcel}', ha='center', va='center', fontsize=9)
    # Keep the affected portion visible over the grey neighbouring building.
    paint(ax, outside, facecolor='none', edgecolor='#ad1717', hatch='///', linewidth=.5)
    for building in site['parcels'].values():
        paint(ax, combined.intersection(building), facecolor='#edaaaa', edgecolor='#ad1717',
              hatch='xxx', linewidth=1.)
    paint(ax, mapped_roof, facecolor='none', edgecolor='#996b12', linestyle='--', linewidth=1.5)
    paint(ax, mapped_house, facecolor='white', edgecolor='black', linewidth=1.5)
    point = mapped_house.representative_point()
    ax.text(point.x, point.y, 'Navržený RD', ha='center', va='center')
    extent = combined.union(mapped_house)
    if baseline is not None:
        extent = extent.union(baseline)
    for building in site['parcels'].values():
        extent = extent.union(building)
    bounds = extent.bounds
    ax.set_xlim(bounds[0]-3, bounds[2]+3)
    ax.set_ylim(bounds[1]-3, bounds[3]+3)
    ax.set_aspect('equal')
    ax.grid(alpha=.2)
    ax.set_xlabel('Východ [m, místní souřadnice]')
    ax.set_ylabel('Sever [m, místní souřadnice]')
    ax.set_title(title or ('Celá střecha jako požárně otevřená – porovnávací výpočet\n'
                 'Konzervativní obdélníkové průměty; nejde o konečný PNP'))
    handles = [Patch(facecolor='#e7efdf', edgecolor='#4e6744', label='Pozemky stavebníka'),
        Patch(facecolor='#85b6de', edgecolor='#216696', label=labels.get('windows','Pouze okna a dveře, 55 kg/m²')),
        Patch(facecolor='#e9b5b2', edgecolor='#ae2424', label=labels.get('combined','Střecha 30 + okna/dveře 55 kg/m²')),
        Patch(facecolor='none', edgecolor='#ad1717', hatch='///', label='Přesah mimo pozemky stavebníka'),
        Patch(facecolor='none', edgecolor='#996b12', linestyle='--', label='Obrys střechy')]
    if baseline is not None:
        handles.append(Patch(facecolor='none', edgecolor='#777777', linestyle='--',
                             label=labels.get('baseline','Původní obdélníkové přiblížení')))
    ax.legend(handles=handles, loc='best', fontsize=8)
    fig.text(.5, .015, f'Mez 18,5 kW/m²; numerický přídavek {result["allowance_m"]:.2f} m. '
             'Výšky okolních domů ani stínění neuplatněny.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .04, 1, 1))
    for ext in ('pdf', 'svg', 'png'):
        fig.savefig(output.with_suffix('.'+ext), dpi=180)
    plt.close(fig)


def main():
    source, ifc = ROOT/'house2.py', ROOT/'house2.ifc'
    openings, width, depth = read_openings(ifc, source)
    geometry = roof_geometry(source, ifc)
    roof_sources = roof_radiators(geometry['bounds'], geometry['lowest_edge_z'], geometry['ridge_z'])
    radiators = opening_radiators(openings)+roof_sources
    print('Coarse grid: XY 0.20 m, Z 0.10 m', flush=True)
    coarse, _ = calculate(radiators, width, depth, .20, .10)
    print('Fine grid: XY 0.10 m, Z 0.05 m', flush=True)
    fine, raster = calculate(radiators, width, depth, .10, .05)
    differences = {name: coarse[name].hausdorff_distance(fine[name]) for name in fine}
    if max(differences.values()) > .15:
        raise ValueError(f'Grid refinement exceeds screening tolerance: {differences}')
    allowance = .20
    f = geometry['facade_thickness']
    house = box(-f, -f, width+f, depth+f)
    roof = box(*geometry['bounds'])
    site = prepare_site(width, depth)
    results = evaluate(fine, house, roof, site, allowance)
    rise = geometry['ridge_z']-geometry['lowest_edge_z']
    result = dict(status='whole-roof fire-open screening surrogate; not final PNP',
        roof=geometry, roof_rise_including_fascia_m=rise, roof_fire_load_kg_m2=30.,
        window_fire_load_kg_m2=DESIGN_FIRE_LOAD, critical_flux_kw_m2=CRITICAL_FLUX,
        emitted_roof_flux_kw_m2=emitted_flux(30.), emitted_window_flux_kw_m2=emitted_flux(DESIGN_FIRE_LOAD),
        grid_xy_m=.10, grid_z_m=.05, allowance_m=allowance, mesh_change_m=differences,
        radiators=[asdict(r) for r in radiators], cases=results,
        isolated_roof_rectangle_distances_m={r.name: centred_distance(r.u1-r.u0, rise, 30.) for r in roof_sources},
        source_hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (source, ifc)},
        assumptions=['No roof exemption applied.',
            'Four fully radiating rectangular vertical roof silhouettes, including oversized gables.',
            'Emission at 30 kg/m2 extends from lowest timber fascia edge to ridge.',
            'All windows/doors at 55 kg/m2 radiate simultaneously with the roof.',
            'Shared height maximum; independently optimal vertical receiver orientation for each source.',
            'No shielding, terrain relief, receiver-height or roof-overhang benefit.',
            'No vertical PNP/falling-parts/escape-route or reverse-neighbour fire assessment.'])
    from shapely.geometry import shape
    result['outside_area_by_parcel_m2'] = parcel_impacts(
        shape(results['combined']['outside_geometry_map']), site)
    mapped_house = transformed_geometry(house, site['placed'])
    mapped_roof = transformed_geometry(roof, site['placed'])
    result['neighbour_setbacks_m'] = {
        parcel: dict(from_facade=mapped_house.distance(building),
                     from_roof_outline=mapped_roof.distance(building))
        for parcel, building in site['parcels'].items()}
    raw = evaluate(fine, house, roof, site, 0.)
    result['without_numerical_allowance'] = {
        name: {key: value for key, value in case.items() if not key.startswith('geometry')
               and not key.startswith('outside_geometry')} for name, case in raw.items()}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.with_suffix('.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    x, y, fields_kw_m2 = raster
    np.savez_compressed(OUTPUT.with_suffix('.npz'), x=x, y=y, **fields_kw_m2)
    plot_results(result, house, roof, site)
    for name, case in results.items():
        print(name, json.dumps({k: v for k, v in case.items() if not k.startswith('geometry')
                               and not k.startswith('outside_geometry')}, ensure_ascii=False), flush=True)
    print('Mesh changes:', differences)
    print('Outputs:', OUTPUT)


if __name__ == '__main__':
    main()
