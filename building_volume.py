"""Gross enclosed volume for report B, including the unheated basement.

Run with .venv-pdf/bin/python building_volume.py. No plans are regenerated.
The CSN 73 4055 split is foundations + basement + upper building/roof.
The 10 mm facade allowance matches B's nominal 9.16 x 9.41 m envelope.
This quantity is not a heated-zone volume for PENB.
"""

import argparse
import json
from pathlib import Path

import ifcopenshell
import ifcopenshell.geom
import ifcopenshell.util.element as element
import ifcopenshell.util.placement as placement
import ifcopenshell.util.shape as shape
from shapely.geometry import MultiPoint, Polygon, box
from shapely.ops import unary_union

from foundations import FoundationHeightMap
from roof_frame_3d import HouseInputs
from ventilation_airflow import volume_under_ceiling


def strip_union_volume(footprint, height_map, thickness):
    """Integrate the joined strip footprint, including its 1:1 underside ramps."""
    xmin, ymin, xmax, ymax = footprint.bounds
    profile = height_map.bottom_profile(ymin, ymax)
    breaks = sorted({ymin, ymax, *(y for y, _ in profile),
                     *(y for y, _ in height_map.steps if ymin < y < ymax)})
    volume = 0.0
    for lo, hi in zip(breaks, breaks[1:]):
        region = footprint.intersection(box(xmin-1, lo, xmax+1, hi))
        if region.is_empty:
            continue
        y = region.centroid.y
        bottom = next(z0+(z1-z0)*(y-y0)/(y1-y0)
                      for (y0, z0), (y1, z1) in zip(profile, profile[1:])
                      if y0-1e-9 <= y <= y1+1e-9)
        top = next(height_map.bands(lo, hi))[2]+thickness
        volume += region.area*(top-bottom)
    return volume


def calculate(source=Path("house2.py"), ifc=Path("house2.ifc"), facade_allowance=.01):
    source, ifc = Path(source), Path(ifc)
    if ifc.stat().st_mtime < source.stat().st_mtime:
        raise ValueError("IFC predates house2.py; regenerate one plan first")
    if facade_allowance < 0:
        raise ValueError("Facade allowance must be non-negative")
    g = HouseInputs(source).get
    model = ifcopenshell.open(ifc)
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)

    def prism(product):
        # Retain the wrapper while reading its SWIG geometry buffers.
        holder = ifcopenshell.geom.create_shape(settings, product)
        vertices = shape.get_vertices(holder.geometry)
        footprint = MultiPoint(vertices[:, :2]).convex_hull
        bottom, top = float(vertices[:, 2].min()), float(vertices[:, 2].max())
        volume = shape.get_volume(holder.geometry)
        if abs(footprint.area*(top-bottom)-volume) > 1e-7:
            raise ValueError(f"Expected a convex vertical prism: {product.Name}")
        return footprint, bottom, top

    strips = [(product, element.get_pset(product, "BBIM_StripFooting"))
              for product in model.by_type("IfcFooting")
              if element.get_pset(product, "BBIM_StripFooting")]
    if not strips:
        raise ValueError("No strip footings found")
    heights = {properties["Height"] for _, properties in strips}
    maps = {properties["HeightMap"] for _, properties in strips}
    if len(heights) != 1 or len(maps) != 1:
        raise ValueError("Review union integration for unequal footing heights/maps")
    thickness = heights.pop()
    height_map = FoundationHeightMap(json.loads(maps.pop()))
    footprints = [Polygon(json.loads(properties["Footprint"])) for _, properties in strips]
    for product in model.by_type("IfcFooting"):
        if element.get_pset(product, "BBIM_StripFooting"):
            continue
        footprint, bottom, top = prism(product)
        bands = list(height_map.bands(footprint.bounds[1], footprint.bounds[3]))
        if len(bands) != 1 or abs(bands[0][2]-bottom) > 1e-8 or abs(top-bottom-thickness) > 1e-8:
            raise ValueError("Pad footing must match the adjacent strip level and thickness")
        # Reject pads crossing an underside ramp; their extra volume differs.
        if any(abs(z-bottom) > 1e-8 for _, z in
               height_map.bottom_profile(footprint.bounds[1], footprint.bounds[3])):
            raise ValueError("Pad footing crosses a foundation ramp")
        footprints.append(footprint)
    joined_footings = unary_union(footprints)
    footing_volume = strip_union_volume(joined_footings, height_map, thickness)

    infill_groups = {}
    slab_bottom = g("BASEMENT_SLAB_BOTTOM_Z")
    for product in model.by_type("IfcWall"):
        if not element.get_pset(product, "BBIM_FoundationWall"):
            continue
        footprint, bottom, top = prism(product)
        if abs(top-slab_bottom) > 1e-8:
            raise ValueError("Foundation infill must end at the base plate underside")
        for _, _, level in height_map.bands(footprint.bounds[1], footprint.bounds[3]):
            if level+thickness > bottom+1e-8:
                raise ValueError("Foundation infill overlaps strip footings")
        infill_groups.setdefault((round(bottom, 8), round(top, 8)), []).append(footprint)
    if len(infill_groups) > 1:
        raise ValueError("Review infill union across different vertical intervals")
    infill_volume = sum(unary_union(parts).area*(top-bottom)
                        for (bottom, top), parts in infill_groups.items())

    plate = next(product for product in model.by_type("IfcSlab")
                 if product.Name == "Foundation base plate")
    plate_properties = element.get_pset(plate, "BBIM_FloorLayer")
    plate_footprint = Polygon(json.loads(plate_properties["Outline"]))
    plate_volume = plate_footprint.area*plate_properties["Thickness"]
    basement_bottom = (element.get_container(plate).Elevation
                       +plate_properties["StartHeight"]+plate_properties["Thickness"])
    if abs(basement_bottom-g("BASEMENT_FLOOR_START")) > 1e-8:
        raise ValueError("Source/IFC basement datum mismatch")
    if abs(max(z for _, z in height_map.steps)+thickness-slab_bottom) > 1e-8:
        raise ValueError("Highest footings must meet the base plate underside")
    basement_footprint = plate_footprint.buffer(
        g("EXTERIOR_XPS_INSULATION_THICKNESS")+facade_allowance, join_style="mitre")
    basement_volume = basement_footprint.area*(0-basement_bottom)

    margin = g("FACADE_INSULATION_THICKNESS")+facade_allowance
    upper_footprint = box(-margin, -margin, g("HOUSE_WIDTH")+margin, g("HOUSE_DEPTH")+margin)
    planes = []
    for product in model.by_type("IfcSlab"):
        properties = element.get_pset(product, "BBIM_RoofLayer")
        if properties and "Roof tiles" in product.Name:
            plane = model.by_guid(properties["RoofPlane"])
            matrix = placement.get_local_placement(plane.ObjectPlacement)
            normal = matrix[:3, 2]
            point = matrix[:3, 3]+normal*(properties["ZOffset"]+properties["Thickness"])
            if abs(normal[1]) > 1e-8 or normal[2] <= 0:
                raise ValueError("Expected two roof slopes along X")
            planes.append((normal, point))
    if len(planes) != 2:
        raise ValueError("Expected two roof tile planes")

    def roof_height(x):
        return min(point[2]-normal[0]*(x-point[0])/normal[2] for normal, point in planes)

    left, right = upper_footprint.bounds[0], upper_footprint.bounds[2]
    ridge = g("HOUSE_WIDTH")/2
    ridge_heights = [point[2]-normal[0]*(ridge-point[0])/normal[2] for normal, point in planes]
    if abs(ridge_heights[0]-ridge_heights[1]) > 1e-8:
        raise ValueError("The roof slopes no longer meet at the house centre")
    profile = [(x, roof_height(x)) for x in (left, ridge, right)]
    upper_volume = volume_under_ceiling(upper_footprint, 0, profile)
    foundation_volume = footing_volume+infill_volume+plate_volume
    return {
        "method": "CSN 73 4055; main building, foundations included; not a heated-zone volume",
        "facade_finish_allowance_m": facade_allowance,
        "joined_footings_m3": footing_volume,
        "foundation_infill_m3": infill_volume,
        "foundation_base_plate_m3": plate_volume,
        "foundations_m3": foundation_volume,
        "basement_envelope_area_m2": basement_footprint.area,
        "basement_bottom_z_m": basement_bottom,
        "basement_top_z_m": 0,
        "basement_m3": basement_volume,
        "upper_envelope_area_m2": upper_footprint.area,
        "roof_profile_x_z_m": profile,
        "upper_building_including_roof_m3": upper_volume,
        "building_excluding_foundations_m3": basement_volume+upper_volume,
        "total_m3": foundation_volume+basement_volume+upper_volume,
        "excluded": ["Roof cornice overhangs", "Chimney above the roof", "Separate exterior stairs and retaining walls"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("house2.py"))
    parser.add_argument("--ifc", type=Path, default=Path("house2.ifc"))
    parser.add_argument("--output", type=Path, default=Path("cache/building_volume.json"))
    args = parser.parse_args()
    result = calculate(args.source, args.ifc)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
