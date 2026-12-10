"""Screen one SL600 serving S.05 and the two open hallways.

Read the current IFC without changing the model or official reports. Run with
`.venv-pdf/bin/python heating_stairwell_check.py`; results go to build/house2.
This is a steady-state capacity check, not an airflow or EN 12831 calculation.
"""

import hashlib
import json
from pathlib import Path

import ifcopenshell
import ifcopenshell.util.element as element
from shapely.geometry import Point, Polygon, box

from heating_checks import temperature_derating
from heating_combinations import REFERENCE_W
from heating_loss import opening_size, partition_plan, roof_areas, wall_area
from roof_frame_3d import HouseInputs
from ventilation_airflow import upper_ceiling_profile, volume_under_ceiling


def load_geometry(source, ifc):
    if ifc.stat().st_mtime_ns < source.stat().st_mtime_ns:
        raise ValueError("IFC predates house2.py; regenerate an affected drawing first")
    inputs = HouseInputs(source)
    g = inputs.get
    model = ifcopenshell.open(ifc)
    rooms = {}
    for slab in model.by_type("IfcSlab"):
        ps = element.get_pset(slab, "BBIM_FloorLayer") or {}
        room = ps.get("RoomIdentifier")
        if not room:
            continue
        if room in rooms:
            raise ValueError(f"Multiple floor records for {room}")
        rooms[room] = dict(
            footprint=Polygon(json.loads(ps["Outline"])),
            floor_z=float(element.get_container(slab).Elevation)+ps["StartHeight"]+ps["Thickness"],
        )
    width, depth = g("HOUSE_WIDTH"), g("HOUSE_DEPTH")
    s05 = rooms["S.05"]["footprint"]
    xmin, ymin, xmax, ymax = s05.bounds
    half_wall = g("BASEMENT_WALL_THICKNESS")/2
    # Use the same gross-envelope convention as heating_loss.py. The warm
    # basement boundary follows the internal wall centres and exterior faces.
    warm_basement = box(xmin-half_wall, 0, width, ymax+half_wall)
    for prefix in ("0.", "1."):
        footprints = {r: v["footprint"] for r, v in rooms.items() if r.startswith(prefix)}
        hall = "0.04" if prefix == "0." else "1.03"
        # A stair void belongs to the heated hallway, even without a floor slab.
        stair_region = box(g("GROUND_STAIR_LEFT_X"), g("FRONT_WALL_THICKNESS"),
                           g("STAIR_RIGHT_X"), g("STAIR_UPPER_END_Y")+.06)
        other_rooms = Polygon()
        for r, footprint in footprints.items():
            if r != hall:
                other_rooms = other_rooms.union(footprint)
        footprints[hall] = footprints[hall].union(stair_region.difference(other_rooms))
        zones = partition_plan(footprints, box(0, 0, width, depth))
        for room, zone in zones.items():
            rooms[room]["zone"] = zone
    openings = []
    for product in [*model.by_type("IfcWindow"), *model.by_type("IfcDoor")]:
        storey = element.get_container(product)
        if storey is None or storey.Elevation < -.001:
            continue
        if product.is_a("IfcDoor") and product.Name != "Entrance door":
            continue
        op = opening_size(product.FillsVoids[0].RelatingOpeningElement)
        prefix = "0." if storey.Elevation < .001 else "1."
        candidates = [r for r in rooms if r.startswith(prefix)]
        room = min(candidates, key=lambda r: rooms[r]["zone"].distance(Point(op["center_xy"])))
        openings.append(dict(room=room, kind="window" if product.is_a("IfcWindow") else "door", **op))
    return inputs, model, rooms, openings, warm_basement


def calculate(inputs, model, rooms, openings, warm_basement, *, indoor=20, outdoor=-15,
              cold_basement=5, ground=0, ach=.10, bridges=.05, count_framed_wool=False,
              internal_door_u=1.2):
    g = inputs.get
    # Declared conductivities plus the existing wool/EPS design sensitivities.
    wool = g("INSULATION_LAMBDA_D_MAX")["roof_wool"]*1.07
    eps = g("INSULATION_LAMBDA_D_MAX")["floor_eps"]*1.03
    xps = g("INSULATION_LAMBDA_D_MAX")["perimeter_xps"]
    u = dict(
        external_wall=1/(.13+.30/2.3+g("EXTERIOR_XPS_INSULATION_THICKNESS")/xps+.04),
        basement_floor=1/(.17+.08/.023+.02/.32+.15/2.3+.04),
        lined_wall=1/(.13+.30/2.3+(g("BASEMENT_LINING_CONTINUOUS_WOOL")
                     +(g("BASEMENT_LINING_FRAMED_WOOL") if count_framed_wool else 0))/wool+.0125/.25+.13),
        upper_wall=1/(.13+g("FACADE_INSULATION_THICKNESS")/wool+.04),
        floor_over_cold=1/(.17+(g("GROUND_FLOOR_INSULATION_THICKNESS")-.03)/eps+.03/wool+.17),
        roof_sloped=1/((g("RAFTER_HEIGHT")+g("THERMAL_INSULATION_UNDER_RAFTERS"))/(.9*wool+.1*.18)+.14),
        roof_flat=1/(g("THERMAL_INSULATION_UNDER_RAFTERS")/(.9*wool+.1*.18)+.14),
        window=1.2, entrance_door=1.2, internal_door=internal_door_u,
    )
    profile = upper_ceiling_profile(inputs)
    hall_rows = {}
    for room in ("0.04", "1.03"):
        zone = rooms[room]["zone"]
        floor_z = rooms[room]["floor_z"]
        is_ground = room.startswith("0.")
        ceiling = [(0, g("UPPER_FINISHED_FLOOR_HEIGHT")), (g("HOUSE_WIDTH"), g("UPPER_FINISHED_FLOOR_HEIGHT"))] if is_ground else profile
        gross_wall = wall_area(zone, g("HOUSE_WIDTH"), g("HOUSE_DEPTH"), floor_z, ceiling)
        roof_slope, roof_flat = (0, 0) if is_ground else roof_areas(zone, profile, g("HOUSE_DEPTH"))
        win = sum(o["area_m2"] for o in openings if o["room"] == room and o["kind"] == "window")
        door = sum(o["area_m2"] for o in openings if o["room"] == room and o["kind"] == "door")
        floor_cold = zone.difference(warm_basement).area if is_ground else 0
        volume = volume_under_ceiling(zone, floor_z, ceiling)
        parts = dict(
            wall=(gross_wall-win-door)*u["upper_wall"]*(indoor-outdoor),
            windows=win*u["window"]*(indoor-outdoor),
            entrance_door=door*u["entrance_door"]*(indoor-outdoor),
            roof=(roof_slope*u["roof_sloped"]+roof_flat*u["roof_flat"])*(indoor-outdoor),
            floor_to_cold_basement=floor_cold*u["floor_over_cold"]*(indoor-cold_basement),
            bridges=(gross_wall+roof_slope+roof_flat+floor_cold)*bridges*(indoor-outdoor),
            infiltration=.34*ach*volume*(indoor-outdoor),
        )
        # No supply terminals in these halls; transfer air is at the same
        # 20 C target. Ignore bathroom/equipment heat gains, conservatively.
        hall_rows[room] = dict(components_w=parts, total_w=sum(parts.values()),
                              zone_m2=zone.area, cold_floor_m2=floor_cold,
                              wall_gross_m2=gross_wall, volume_m3=volume)
    s05 = rooms["S.05"]
    height = g("BASEMENT_FINISHED_CEILING_Z")-s05["floor_z"]
    x0, y0, x1, y1 = warm_basement.bounds
    gross_wall = ((x1-x0)+(y1-y0))*height
    doors = []
    for name in ("Basement door S.04 - S.05", "Basement door S.02 - S.05"):
        door = next(p for p in model.by_type("IfcDoor") if p.Name == name)
        doors.append(opening_size(door.FillsVoids[0].RelatingOpeningElement)["area_m2"])
    door_area = sum(doors)
    volume = warm_basement.area*(g("GROUND_FLOOR_THICKNESS")-s05["floor_z"])
    parts = dict(
        exterior_walls=gross_wall*u["external_wall"]*(indoor-outdoor),
        lined_internal_walls=(gross_wall-door_area)*u["lined_wall"]*(indoor-cold_basement),
        internal_doors=door_area*u["internal_door"]*(indoor-cold_basement),
        floor=warm_basement.area*u["basement_floor"]*(indoor-ground),
        bridges=(2*gross_wall+warm_basement.area)*bridges*(indoor-outdoor),
        infiltration=.34*ach*volume*(indoor-outdoor),
    )
    # Entire basement exterior wall sees outdoor temperature, including buried
    # portions: deliberately pessimistic, without inventing a soil profile.
    # No ceiling loss to a hallway at the same temperature; no double counting.
    hall_rows["S.05"] = dict(components_w=parts, total_w=sum(parts.values()),
                            clear_area_m2=s05["footprint"].area, gross_area_m2=warm_basement.area,
                            wall_gross_m2=gross_wall, internal_door_m2=door_area, volume_m3=volume)
    loss = sum(row["total_w"] for row in hall_rows.values())
    if any(value < -1e-8 for row in hall_rows.values() for value in row["components_w"].values()):
        raise ValueError("Negative loss component in this winter screening")
    outputs = {}
    for supply, ret in ((40, 35), (45, 40)):
        ratio = temperature_derating(supply, ret, indoor)
        reference = {**REFERENCE_W["SL600"], "maximum": 3020}
        outputs[f"{supply}/{ret}"] = {
            speed: dict(output_w=power*ratio, margin_w=power*ratio-loss,
                        output_with_15pct_reduction_w=power*ratio*.85,
                        reduced_margin_w=power*ratio*.85-loss)
            for speed, power in reference.items()
        }
    return dict(assumptions=dict(indoor_c=indoor, outdoor_c=outdoor, cold_basement_c=cold_basement,
                ground_c=ground, infiltration_ach=ach, bridge_delta_u=bridges,
                framed_wool_counted=count_framed_wool, internal_door_u=internal_door_u),
                u_w_m2k=u, rooms=hall_rows, total_w=loss,
                water_flow_l_h_at_5K=loss/(4186/3600*5), fcu_outputs=outputs)


def main():
    source, ifc = Path("house2.py"), Path("house2.ifc")
    geometry = load_geometry(source, ifc)
    scenarios = {
        "design_conservative": {},
        "full_wool_layer": dict(count_framed_wool=True),
        "cold_basement_0": dict(cold_basement=0),
        "cold_basement_minus5": dict(cold_basement=-5),
        "extra_bridges_and_leakage": dict(bridges=.10, ach=.20, internal_door_u=2.0),
        "25C_stairwell": dict(indoor=25),
        "all_cold_boundaries_minus15": dict(cold_basement=-15, ground=-15),
    }
    result = dict(
        input_sha256={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (source, ifc)},
        method="Conservative steady-state screening; no EN 12831/ISO 13370 or air-circulation proof",
        assumptions_notes=[
            "All S.05 exterior wall area is exposed to -15 C, including buried portions.",
            "Ground at 0 C, sensitivity -15 C; no favourable soil resistance counted.",
            "Only 100 mm continuous wool counted in primary case; framed 50 mm omitted conservatively.",
            "Closed insulated S.05 doors assumed U=1.2; sensitivity U=2.0.",
            "Internal floor between S.05 and the hall is not charged as a cold-basement loss.",
            "Heat gains from bathroom, hydrobox, tank, buffer, HERU and occupants ignored.",
            "FCU low/medium 1200/2160 W at 45/40/20 from existing INNOVA reference, not new IVAR certification.",
            "FCU maximum 3020 W at 45/40/20 from IVAR; other temperatures are LMTD estimates.",
            "Read-only calculation; FCU location is taken from the current model separately.",
        ],
        scenarios={name: calculate(*geometry, **changes) for name, changes in scenarios.items()},
    )
    dest = Path("build/house2/stairwell_heating_check.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(result, indent=2)+"\n")
    for name, row in result["scenarios"].items():
        print(name, {r: round(v["total_w"]) for r, v in row["rooms"].items()}, "total", round(row["total_w"]))
        if name == "design_conservative":
            print(json.dumps(row["fcu_outputs"], indent=2))
    print(dest)


if __name__ == "__main__":
    main()
