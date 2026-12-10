"""Reproducible, simplified winter heat-loss budget from the current house model.

This is a steady-state screening calculation, not an EN 12831 calculation.
Run with .venv-pdf/bin/python heating_loss.py. No drawings are regenerated.
"""

import argparse
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from math import ceil, hypot
from pathlib import Path

import ifcopenshell
import ifcopenshell.geom
import ifcopenshell.util.element as element
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from project_documents import PROJECT_DIR, VYT, report_source_path, report_pdf_path
from roof_frame_3d import HouseInputs
from ventilation_airflow import upper_ceiling_profile, volume_under_ceiling


from heating_equipment import HP_SOURCE, HP_OUTDOOR, HP_INDOOR, HP_CAPACITY
IVAR_SOURCE = "https://www.ivarcs.cz/storage/Folder_File/82001-84000/360054f7-d649-40dc-bfc5-9bfc64f13a35_file_cstl-ivar-sl-fancoil.pdf"
METHOD_SOURCE = "https://handbook.ashrae.org/Handbooks/F21/SI/f21_ch17/F21_Ch17_si.aspx"
SUPPLIES = {"0.01": 40, "0.02": 40, "0.03": 40, "1.01": 120}
FCUS = {"0.01": ("SL 600 DC", 3020), "0.02": ("SL 600 DC", 3020),
        "0.03": ("SL 600 DC", 3020), "0.04": ("SL 600 DC", 3020),
        "0.05": ("Reverso BT400", None),
        "1.01": ("SL 1000 DC", 4320)}


@dataclass(frozen=True)
class Assumptions:
    indoor_c: float = 20
    bathroom_c: float = 25
    bathroom_extract_m3_h: float = 60
    outdoor_c: float = -15
    basement_c: float = -15
    recovery: float = .77
    ventilation_m3_h: float = 240
    infiltration_ach: float = .10  # Operational ACH, NOT a blower-door n50.
    bridge_delta_u: float = .05
    window_u: float = 1.2
    door_u: float = 1.2
    timber_fraction: float = .10
    timber_lambda: float = .18
    insulation_lambda_factor: float = 1.0

    def __post_init__(self):
        if not 0 <= self.recovery <= 1 or not 0 <= self.timber_fraction < 1:
            raise ValueError("Invalid recovery or timber fraction")
        if min(self.ventilation_m3_h, self.infiltration_ach, self.bridge_delta_u) < 0:
            raise ValueError("Negative airflow or thermal-bridge allowance")
        if min(self.window_u, self.door_u, self.timber_lambda, self.insulation_lambda_factor) <= 0:
            raise ValueError("U-values and conductivities must be positive")
        if self.bathroom_extract_m3_h < 0:
            raise ValueError('Negative bathroom extraction')
        if max(self.outdoor_c, self.basement_c) > min(self.indoor_c,self.bathroom_c):
            raise ValueError("This winter calculation requires nonnegative temperature differences")


def partition_plan(footprints, envelope, cell_size=.10):
    """Keep clear room areas; assign remaining walls/voids to the nearest room.

    Only the residual area uses a grid, at most 100 mm. Changing this grid affects
    the room allocation, not the exact house envelope or total heat loss.
    """
    if cell_size <= 0:
        raise ValueError("Cell size must be positive")
    rooms = sorted(footprints)
    parts = {room: [footprints[room].intersection(envelope)] for room in rooms}
    occupied = unary_union([part[0] for part in parts.values()])
    if sum(part[0].area for part in parts.values())-occupied.area > 1e-7:
        raise ValueError("Room footprints overlap")
    residual = envelope.difference(occupied)
    xmin, ymin, xmax, ymax = envelope.bounds
    nx, ny = ceil((xmax-xmin)/cell_size), ceil((ymax-ymin)/cell_size)
    # Put grid edges on both house axes so mirrored rooms are treated equally.
    nx, ny = nx+nx % 2, ny+ny % 2
    dx, dy = (xmax-xmin)/nx, (ymax-ymin)/ny
    for ix in range(nx):
        for iy in range(ny):
            cell = residual.intersection(box(xmin+ix*dx, ymin+iy*dy,
                                            xmin+(ix+1)*dx, ymin+(iy+1)*dy))
            if cell.area <= 1e-12:
                continue
            point = cell.centroid
            nearest = min(rooms, key=lambda room: (footprints[room].distance(point), room))
            parts[nearest].append(cell)
    zones = {room: unary_union(pieces) for room, pieces in parts.items()}
    if abs(sum(zone.area for zone in zones.values())-envelope.area) > 1e-7:
        raise ValueError("Room allocation does not cover the house exactly")
    return zones


def profile_height(profile, x):
    for (x0, z0), (x1, z1) in zip(profile, profile[1:]):
        if x0-1e-9 <= x <= x1+1e-9:
            return z0+(z1-z0)*(x-x0)/(x1-x0)
    raise ValueError("X lies outside the ceiling profile")


def wall_area(zone, width, depth, floor_z, profile):
    """Integrate exterior wall height, including gables, on a room's boundary."""
    area = 0.0
    for x in (0, width):
        edge = zone.intersection(LineString([(x, 0), (x, depth)]))
        area += edge.length*(profile_height(profile, x)-floor_z)
    for y in (0, depth):
        for (x0, z0), (x1, z1) in zip(profile, profile[1:]):
            edge = zone.intersection(LineString([(x0, y), (x1, y)]))
            if edge.length:
                area += edge.length*(z0+(z1-z0)*(edge.centroid.x-x0)/(x1-x0)-floor_z)
    return area


def roof_areas(zone, profile, depth):
    sloped, flat = 0.0, 0.0
    for (x0, z0), (x1, z1) in zip(profile, profile[1:]):
        projected = zone.intersection(box(x0, 0, x1, depth)).area
        if abs(z1-z0) < 1e-9:
            flat += projected
        else:
            sloped += projected*hypot(x1-x0, z1-z0)/(x1-x0)
    return sloped, flat


def opening_size(model_opening):
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    shape = ifcopenshell.geom.create_shape(settings, model_opening)
    vertices = np.array(shape.geometry.verts).reshape((-1, 3))
    low, high = vertices.min(axis=0), vertices.max(axis=0)
    # All facade openings in the current model are axis-aligned.
    size = high-low
    if min(size) <= 0:
        raise ValueError("Invalid exterior opening")
    return dict(area_m2=float(max(size[:2])*size[2]),
                width_m=float(max(size[:2])), height_m=float(size[2]),
                center_xy=((low+high)/2)[:2].tolist())


def read_geometry(source, ifc, cell_size=.10):
    source, ifc = Path(source), Path(ifc)
    if ifc.stat().st_mtime_ns < source.stat().st_mtime_ns:
        raise ValueError("IFC predates house2.py; regenerate one drawing to update the model")
    inputs = HouseInputs(source)
    g = inputs.get
    model = ifcopenshell.open(ifc)
    width, depth = g("HOUSE_WIDTH"), g("HOUSE_DEPTH")
    envelope = box(0, 0, width, depth)
    rooms = {}
    for slab in model.by_type("IfcSlab"):
        ps = element.get_pset(slab, "BBIM_FloorLayer") or {}
        room = ps.get("RoomIdentifier", "")
        if not room.startswith(("0.", "1.")):
            continue
        if room in rooms:
            raise ValueError(f"Multiple room floor records: {room}")
        polygon = Polygon(json.loads(ps["Outline"]))
        storey_z = float(element.get_container(slab).Elevation)
        floor_z = storey_z+ps["StartHeight"]+ps["Thickness"]
        expected = g("GROUND_FLOOR_THICKNESS") if room.startswith("0.") else g("UPPER_FINISHED_FLOOR_HEIGHT")
        if abs(floor_z-expected) > 1e-8:
            raise ValueError(f"Source/IFC finished-floor mismatch in {room}")
        rooms[room] = dict(name=slab.Name, footprint=polygon, floor_z=floor_z,
                           clear_floor_area_m2=ps["Area"])
    if set(rooms) != {"0.01", "0.02", "0.03", "0.04", "0.05", "1.01", "1.02", "1.03"}:
        raise ValueError("Room list changed; update emitter and ventilation assignments")
    # S.05 is now connected to both halls by an open staircase. There is no
    # SK7 closure. Include the stair void in the hallway's heated zone.
    s05_slab = next(s for s in model.by_type('IfcSlab')
                    if (element.get_pset(s, 'BBIM_FloorLayer') or {}).get('RoomIdentifier') == 'S.05')
    s05_ps = element.get_pset(s05_slab, 'BBIM_FloorLayer')
    s05_polygon = Polygon(json.loads(s05_ps['Outline']))
    sx0, sy0, sx1, sy1 = s05_polygon.bounds
    half_wall = g('BASEMENT_WALL_THICKNESS')/2
    warm_basement = box(sx0-half_wall, 0, width, sy1+half_wall)
    for prefix in ("0.", "1."):
        footprints = {r: v["footprint"] for r, v in rooms.items() if r.startswith(prefix)}
        if prefix == "0.":
            stairs = box(g('GROUND_STAIR_LEFT_X'), g('FRONT_WALL_THICKNESS'),
                         g('STAIR_RIGHT_X'), g('STAIR_UPPER_END_Y')+.06)
            others = unary_union([p for r,p in footprints.items() if r != '0.04'])
            footprints['0.04'] = footprints['0.04'].union(stairs.difference(others))
        else:
            # Upper floor void: heated staircase, not an outdoor roof opening.
            stairs = box(g("UPPER_STAIRWAY_WALL_X"), g("FRONT_WALL_THICKNESS"),
                         g("STAIR_RIGHT_X"), g("STAIR_UPPER_END_Y"))
            footprints["1.03"] = footprints["1.03"].union(stairs.difference(
                unary_union(list(footprints.values()))))
        for room, zone in partition_plan(footprints, envelope, cell_size).items():
            rooms[room]["zone"] = zone
    openings = []
    for product in [*model.by_type("IfcWindow"), *model.by_type("IfcDoor")]:
        storey = element.get_container(product)
        if storey is None or float(storey.Elevation) < -.001:
            continue
        if product.is_a("IfcDoor") and product.Name != "Entrance door":
            continue
        op = opening_size(product.FillsVoids[0].RelatingOpeningElement)
        prefix = "0." if float(storey.Elevation) < .001 else "1."
        candidates = [r for r in rooms if r.startswith(prefix)]
        point = Point(op["center_xy"])
        room = min(candidates, key=lambda r: rooms[r]["zone"].distance(point))
        openings.append(dict(name=product.Name, room=room,
                             kind="window" if product.is_a("IfcWindow") else "door", **op))
    profile = upper_ceiling_profile(inputs)
    ground_floor = g("GROUND_FLOOR_THICKNESS")
    upper_floor = g("UPPER_FINISHED_FLOOR_HEIGHT")
    for room, data in rooms.items():
        ground = room.startswith("0.")
        zone = data["zone"]
        storey_profile = [(0, upper_floor), (width, upper_floor)] if ground else profile
        data["wall_gross_m2"] = wall_area(zone, width, depth, data["floor_z"], storey_profile)
        data["roof_sloped_m2"], data["roof_flat_m2"] = (0, 0) if ground else roof_areas(zone, profile, depth)
        data["floor_stair_m2"] = 0
        data["floor_regular_m2"] = zone.difference(warm_basement).area if ground else 0
        data["gross_volume_m3"] = volume_under_ceiling(zone, data["floor_z"], storey_profile)
        data["zone_area_m2"] = zone.area
        for kind in ("window", "door"):
            data[f"{kind}_m2"] = sum(o["area_m2"] for o in openings if o["room"] == room and o["kind"] == kind)
        data["wall_net_m2"] = data["wall_gross_m2"]-data["window_m2"]-data["door_m2"]
        if data["wall_net_m2"] < -1e-8:
            raise ValueError(f"Openings exceed allocated wall area in {room}")
    # Independent full-envelope checks: allocation must not change any house total.
    expected_wall = wall_area(envelope, width, depth, ground_floor, profile)
    expected_volume = volume_under_ceiling(envelope, ground_floor, profile)
    for key, expected in (("wall_gross_m2", expected_wall), ("gross_volume_m3", expected_volume),
                          ("floor_regular_m2", envelope.difference(warm_basement).area)):
        if abs(sum(v[key] for v in rooms.values())-expected) > 1e-6:
            raise ValueError(f"Room allocations do not reconcile: {key}")
    # Conservative internal U allowances, rather than undocumented product data:
    # 300 mm AAC <=1.0, SDK/door <=2.5, upper floor <=1.2 W/(m2 K).
    bath=rooms['0.05']['footprint']
    clear_height=g('ground_floor_height')-ground_floor
    side_area=g('BATHROOM_DEPTH')*clear_height
    return_area=(g('BATHROOM_RIGHT_X')-g('BATHROOM_LEFT_X'))*clear_height
    transfers={'0.03':side_area*1.0,'0.04':side_area*1.0+return_area*2.5}
    upstairs={r:bath.intersection(v['zone']).area for r,v in rooms.items() if r.startswith('1.')}
    for room,overlap in upstairs.items():
        if overlap:
            transfers[room]=1.2*overlap
    s05_floor = float(element.get_container(s05_slab).Elevation)+s05_ps['StartHeight']+s05_ps['Thickness']
    s05_height = g('BASEMENT_FINISHED_CEILING_Z')-s05_floor
    s05_wall = (warm_basement.bounds[2]-warm_basement.bounds[0]+warm_basement.bounds[3])*s05_height
    s05_doors = sum(opening_size(p.FillsVoids[0].RelatingOpeningElement)['area_m2']
        for p in model.by_type('IfcDoor') if p.Name in ('Basement door S.04 - S.05','Basement door S.02 - S.05'))
    basement_data = dict(clear_floor_area_m2=s05_polygon.area, gross_area_m2=warm_basement.area,
        wall_gross_m2=s05_wall, internal_door_m2=s05_doors,
        gross_volume_m3=warm_basement.area*(ground_floor-s05_floor))
    return dict(inputs=inputs, rooms=rooms, openings=openings, width_m=width, depth_m=depth,
                warm_basement=basement_data,
                profile=profile, cell_size_m=cell_size,
                bathroom_internal_conductances_w_k=transfers,
                bathroom_internal_u_allowances_w_m2k=dict(aac=1.0,sdk_and_door=2.5,upper_floor=1.2))


def u_values(inputs, assumptions):
    g, a = inputs.get, assumptions
    conductivities = {key: value*a.insulation_lambda_factor
                      for key, value in g("INSULATION_LAMBDA_D_MAX").items()}
    # Parallel conductivity within each insulation layer: deliberately conservative.
    roof_lambda = (1-a.timber_fraction)*conductivities["roof_wool"]+a.timber_fraction*a.timber_lambda
    floor_wool = .03  # SK3 divides the model's combined 150 mm into 120+30 mm.
    return dict(
        wall=1/(g("FACADE_INSULATION_THICKNESS")/conductivities["facade_wool"]+.13+.04),
        roof_sloped=1/((g("RAFTER_HEIGHT")+g("THERMAL_INSULATION_UNDER_RAFTERS"))/roof_lambda+.10+.04),
        # Treat the space above the horizontal ceiling as cold/ventilated.
        # Do not count its additional, remote between-rafter insulation.
        roof_flat=1/(g("THERMAL_INSULATION_UNDER_RAFTERS")/roof_lambda+.10+.04),
        floor_regular=1/((g("GROUND_FLOOR_INSULATION_THICKNESS")-floor_wool)/conductivities["floor_eps"]
                        +floor_wool/conductivities["floor_wool"]+.17+.17),
        floor_stair=0,  # Reserved output key; SK7 closure has been removed.
        basement_wall=1/(.13+.30/2.3+g('EXTERIOR_XPS_INSULATION_THICKNESS')/conductivities['perimeter_xps']
                        +g('FACADE_THICKNESS')/.7+.04),
        # Ignore the framed 50 mm entirely for the heating capacity screen.
        # The separate 2D element check evaluates its actual steel bridging.
        basement_lined_wall=1/(.13+.30/2.3+g('BASEMENT_LINING_CONTINUOUS_WOOL')/conductivities['roof_wool']+.0125/.25+.13),
        basement_floor=1/(.17+.08/(.023*a.insulation_lambda_factor)+.02/.32+.005/.17+.15/2.3),
        window=a.window_u, door=a.door_u,
    )


def calculate(geometry, assumptions=Assumptions()):
    a = assumptions
    u = u_values(geometry["inputs"], a)
    results = {}
    for room, geom in geometry["rooms"].items():
        indoor=a.bathroom_c if room=='0.05' else a.indoor_c
        outdoor_delta,basement_delta=indoor-a.outdoor_c,indoor-a.basement_c
        components = {}
        for key in ("wall_net", "window", "door", "roof_sloped", "roof_flat"):
            components[key] = geom[f"{key}_m2"]*u["wall" if key == "wall_net" else key]*outdoor_delta
        for key in ("floor_regular", "floor_stair"):
            components[key] = geom[f"{key}_m2"]*u[key]*basement_delta
        exposed_area = sum(geom[f"{key}_m2"] for key in (
            "wall_gross", "roof_sloped", "roof_flat", "floor_regular", "floor_stair"))
        # Use outdoor delta also for the floor bridge allowance: conservative when basement is warmer.
        components["bridges"] = exposed_area*a.bridge_delta_u*outdoor_delta
        components["infiltration"] = .34*a.infiltration_ach*geom["gross_volume_m3"]*outdoor_delta
        supply = SUPPLIES.get(room, 0)*a.ventilation_m3_h/sum(SUPPLIES.values())
        components["ventilation"] = .34*supply*(1-a.recovery)*outdoor_delta
        # Transfer air enters the warmer bathroom from rooms at the base setpoint.
        # Ignore the extra recovery of the warmer extract: conservative house load.
        components['bathroom_air_reheat']=(.34*a.bathroom_extract_m3_h
            *a.ventilation_m3_h/sum(SUPPLIES.values())*(a.bathroom_c-a.indoor_c)
            if room=='0.05' else 0)
        components['internal_transfer']=0
        results[room] = dict(name=geom["name"], components_w=components,
                             total_w=sum(components.values()), supply_m3_h=supply,indoor_c=indoor)
    # Internal gains reduce the adjacent emitters' budgets: never count them as
    # heat leaving the house a second time.
    if '0.05' in results:
        for other,conductance in geometry.get('bathroom_internal_conductances_w_k',{}).items():
            if other not in results:continue
            heat=conductance*(a.bathroom_c-a.indoor_c)
            results['0.05']['components_w']['internal_transfer']+=heat
            results[other]['components_w']['internal_transfer']-=heat
        for row in results.values():row['total_w']=sum(row['components_w'].values())
    if b := geometry.get('warm_basement'):
        components = {key:0. for key in next(iter(results.values()))['components_w']}
        components.update(
            wall_net=b['wall_gross_m2']*u['basement_wall']*(a.indoor_c-a.outdoor_c),
            floor_regular=b['gross_area_m2']*u['basement_floor']*(a.indoor_c-0),
            bridges=(2*b['wall_gross_m2']+b['gross_area_m2'])*a.bridge_delta_u*(a.indoor_c-a.outdoor_c),
            infiltration=.34*a.infiltration_ach*b['gross_volume_m3']*(a.indoor_c-a.outdoor_c))
        components['cold_internal_walls']=(b['wall_gross_m2']-b['internal_door_m2'])*u['basement_lined_wall']*(a.indoor_c-a.basement_c)
        components['cold_internal_doors']=b['internal_door_m2']*a.door_u*(a.indoor_c-a.basement_c)
        for row in results.values():
            row['components_w'].update(cold_internal_walls=0.,cold_internal_doors=0.)
        results['S.05']=dict(name='Schodiště a technické zázemí',components_w=components,
            total_w=sum(components.values()),supply_m3_h=0,indoor_c=a.indoor_c)
    totals = {key: sum(room["components_w"][key] for room in results.values())
              for key in next(iter(results.values()))["components_w"]}
    return dict(assumptions=asdict(a), u_w_m2k=u, rooms=results, components_w=totals,
                total_w=sum(totals.values()))


def emitter_budgets(geometry, result):
    """Apportion common-space loss; this does NOT prove heat transfer to it."""
    budgets = {}
    for room, (model, capacity) in FCUS.items():
        basement_emitter = room == '0.04' and 'S.05' in result['rooms']
        own = result["rooms"]['S.05' if basement_emitter else room]["total_w"]
        if room.startswith("0."):
            common_ids = ('0.04','1.03') if basement_emitter else ('1.03',)
            common = sum(result['rooms'][r]['total_w'] for r in common_ids) if room == '0.04' else 0
            # Stable hydraulic key 0.04 now identifies the emitter in S.05.
        else:
            common = result["rooms"]["1.02"]["total_w"]  # Internal WC tempered by neighbouring spaces.
        budgets[room] = dict(model=model, own_w=own, common_w=common,
                             budget_w=own+common, catalogue_max_w=capacity,
                             water_l_h=(own+common)*.86/5)
    return budgets


def scenarios(geometry):
    base = Assumptions()
    cases = [(f"Suterén {temp:+g} °C", replace(base, basement_c=temp)) for temp in (-15, 0, 5, 10)]
    cases += [
        ("Boost 300 m³/h", replace(base, ventilation_m3_h=300)),
        ("Rekuperace pouze 65 %", replace(base, recovery=.65)),
        ("Infiltrace 0,20 h⁻¹", replace(base, infiltration_ach=.20)),
        ("Tepelné mosty ΔU = 0,10", replace(base, bridge_delta_u=.10)),
        ("Vodivosti izolací +10 %", replace(base, insulation_lambda_factor=1.1)),
        ("Kombinovaný nepříznivý případ", replace(base, recovery=.65, infiltration_ach=.20,
                                                 bridge_delta_u=.10, insulation_lambda_factor=1.1)),
        ("Bez zpětného získávání tepla", replace(base, recovery=0)),
    ]
    return [dict(name=name, **calculate(geometry, assumptions)) for name, assumptions in cases]


def markdown_report(geometry, base, cases, budgets):
    g=geometry['inputs'].get
    lines=["# D.1.2.1-VYT-02. Zjednodušený výpočet tepelné ztráty", "",
        "**RD Lažánky – aktualizace 10. 12. 2026**", "",
        "## 1. Hranice a metoda", "",
        "Vytápěnou část tvoří 1.NP, obytné podkroví a S.05. Otevřené schodiště propojuje S.05 "
        "s chodbami 0.04 a 1.03. Uzavření pod schody skladbou SK7 se neuvažuje. "
        "S.01–S.04 jsou mimo vytápěnou obálku; oddělení S.05 tvoří dveře, zateplené stěny a podlaha. "
        "Garáž S.03 je propojena s S.04 volným otvorem.", "",
        "Jde o ustálenou orientační bilanci pro kontrolu zařízení, nikoli normový výpočet ČSN EN 12831-1 "
        "ani průkaz PENB. Q = A·U·ΔT; infiltrace Q = 0,34·n·V·ΔT; větrání "
        "Q = 0,34·q·(1−η)·ΔT. Tepelné zisky se nezapočítávají.", "",
        "| Předpoklad | Hodnota |", "|---|---|",
        "| Teplota místností / koupelny 0.05 | 20 / 25 °C |",
        "| Venkovní teplota / zemina pod S.05 | −15 / 0 °C |",
        "| Studená část suterénu, hlavní konzervativní případ | −15 °C |",
        "| Větrání / zpětné získávání tepla | 240 m³/h / 77 % |",
        "| Infiltrace / přirážka na mosty | 0,10 h⁻¹ / ΔU = 0,05 W/(m²·K) |",
        "| Okna / dveře v tepelné obálce | Uw / Ud ≤ 1,20 W/(m²·K), včetně rámů |", "",
        "Suterénní teplota je předpoklad, nikoli výsledek teplotní bilance. Tabulka citlivosti zahrnuje "
        "+5, 0 a další teploty studené části. Obvodové stěny S.05 jsou konzervativně celé vystaveny "
        "venkovní teplotě, i jejich zakopané části. U podlahy S.05 se nezapočítává příznivý odpor zeminy. "
        "Podlahy 1.NP nad S.05 ani schodišťový otvor nejsou druhým prostupem do studeného suterénu.", "",
        "## 2. Zjednodušené součinitele prostupu", "",
        "Hodnoty slouží výkonové bilanci. U stěn obytných podlaží se vynechává kladný odpor zdiva; "
        "u střechy se používá účinná vodivost 0,9λ vaty + 0,1λ dřeva (λ dřeva 0,18). "
        "Nad vodorovným podhledem se uvažuje studená dutina. V bilanci vnitřních stěn S.05 se "
        "konzervativně započítává pouze 100 mm souvislé vaty a vynechává 50 mm v ocelovém roštu. "
        "Posouzení skutečné skladby včetně roštu je samostatnou tepelnětechnickou kontrolou.", "",
        "| Konstrukce | U [W/(m²·K)] |", "|---|---:|"]
    for key,label in [('wall','Obvodová stěna obytných podlaží'),('roof_sloped','Šikmá střecha'),
        ('roof_flat','Vodorovný podhled'),('floor_regular','Podlaha 1.NP nad studeným suterénem'),
        ('basement_wall','Obvodová stěna S.05, 120 mm XPS'),
        ('basement_lined_wall','Vnitřní stěna S.05 – konzervativní výkonová bilance'),
        ('basement_floor','Podlaha S.05, 80 mm PIR + 20 mm suchý podlahový prvek')]:
        lines.append(f"| {label} | {base['u_w_m2k'][key]:.3f} |")
    lines += ["", "## 3. Ztráty po místnostech", "",
        "Plochy obytných podlaží jsou rozděleny podle čistých polygonů místností; zdivo a zbytkové "
        "pruhy připadnou nejbližší místnosti. Schodišťové otvory patří chodbám. S.05 je vymezena "
        "středy vnitřních a vnějšími líci obvodových stěn. Hrubý objem pro infiltraci zahrnuje konstrukce. "
        "Koupelně se přičítá dohřev přestupního vzduchu a přestup do sousedních 20°C místností; "
        "stejné vnitřní přestupy se sousedům odečtou, takže nezvyšují ztrátu domu dvakrát.", "",
        "| Místnost | Čistá podlaha [m²] | Ztráta [W] |", "|---|---:|---:|"]
    for room,row in sorted(base['rooms'].items()):
        geom=geometry['warm_basement'] if room=='S.05' else geometry['rooms'][room]
        lines.append(f"| {room} | {geom['clear_floor_area_m2']:.2f} | {row['total_w']:.0f} |")
    lines += [f"| **Celkem** | | **{base['total_w']:.0f}** |", "",
        "Čistá plocha podlahy neobsahuje otvory schodišť; jejich tepelná obálka se však neztrácí z bilance.", "",
        "| Složka | Ztráta [W] |", "|---|---:|"]
    labels={'wall_net':'Obvodové stěny','window':'Okna','door':'Vstupní dveře',
        'roof_sloped':'Šikmá střecha','roof_flat':'Vodorovný podhled',
        'floor_regular':'Podlahy nad studeným suterénem a podlaha S.05',
        'bridges':'Tepelné mosty','infiltration':'Infiltrace','ventilation':'Řízené větrání',
        'bathroom_air_reheat':'Dohřev vzduchu koupelny',
        'cold_internal_walls':'Stěny S.05 ke studeným místnostem',
        'cold_internal_doors':'Dveře S.05 ke studeným místnostem'}
    for key,label in labels.items(): lines.append(f"| {label} | {base['components_w'][key]:.0f} |")
    lines += ["", "## 4. Přiřazení těles", "",
        "Čtyři SL600 obsluhují pokoje 0.01–0.03 a schodiště S.05; Reverso BT400 koupelnu "
        "a SL1000 obývací pokoj. Společná větev označená 0.04 má těleso fyzicky v S.05. "
        "Zahrnuje S.05 a obě chodby; předání tepla výše je navrženo přirozeným prouděním otevřeným "
        "schodištěm. Nejde o výpočet proudového pole. WC 1.02 se temperuje ze sousedních místností "
        "a jeho ztráta se přičítá obývacímu pokoji.", "",
        "| Větev / FCU | Vlastní prostor [W] | Společné prostory [W] | Potřeba [W] | Voda při 5 K [l/h] |",
        "|---|---:|---:|---:|---:|"]
    for room,b in budgets.items():
        label='S.05 (větev 0.04)' if room=='0.04' else room
        lines.append(f"| {label}, {b['model']} | {b['own_w']:.0f} | {b['common_w']:.0f} | {b['budget_w']:.0f} | {b['water_l_h']:.0f} |")
    capacity=dict(HP_CAPACITY[40])[-15]
    lines += ["", f"LG THERMA V {HP_OUTDOOR} + {HP_INDOOR}: tabulkový maximální výkon "
        f"při A−15/W40 je **{capacity:.2f} kW**, proti této konzervativní bilanci zbývá "
        f"**{capacity-base['total_w']/1000:.2f} kW**. Provozní kontrolu s návrhovými λ a "
        "studenými místnostmi při +5 °C obsahuje VYT-03. Příprava TV má prioritu a její vliv "
        "na denní bilanci i elektrický dohřev se posuzují tamtéž.", "",
        "## 5. Citlivost", "", "| Změna proti hlavnímu případu | Ztráta [kW] |", "|---|---:|"]
    lines += [f"| {c['name']} | {c['total_w']/1000:.2f} |" for c in cases]
    lines += ["", "Změny teplot suterénu se týkají jen studené části S.01–S.04. S.05 zůstává vytápěná "
        "a zemina pod její podlahou má ve všech případech 0 °C. Kombinovaná varianta mění rekuperaci "
        "na 65 %, infiltraci na 0,20 h⁻¹, ΔU na 0,10 a λ izolací o +10 %. Výsledek neprokazuje "
        "povrchové teploty a vlhkost v detailech, roční energii ani soulad celé budovy s PENB. "
        "Vnitřní dveře S.05 musejí být těsné, včetně prahu. Tepelné mosty a provedení izolací "
        "jsou samostatnou stavební kontrolou.", ""]
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("house2.py"))
    parser.add_argument("--ifc", type=Path, default=Path("house2.ifc"))
    parser.add_argument("--output-dir", type=Path, default=PROJECT_DIR/VYT)
    parser.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    geometry = read_geometry(args.source, args.ifc)
    base = calculate(geometry)
    cases = scenarios(geometry)
    budgets = emitter_budgets(geometry, base)
    serial_geometry = {room: {k: v for k, v in data.items() if k not in ("footprint", "zone")}
                       for room, data in geometry["rooms"].items()}
    hashes = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in (args.source, args.ifc)}
    payload = dict(input_sha256=hashes, geometry=serial_geometry, openings=geometry["openings"],
                   warm_basement=geometry['warm_basement'],
                   bathroom_internal_conductances_w_k=geometry['bathroom_internal_conductances_w_k'],
                   bathroom_internal_u_allowances_w_m2k=geometry['bathroom_internal_u_allowances_w_m2k'],
                   base=base, scenarios=cases, emitter_budgets=budgets,
                   allocation_grid_m=geometry["cell_size_m"])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    stem = args.output_dir/"D.1.2.1-VYT-02. Zjednodušený výpočet tepelné ztráty"
    # Internal provenance belongs in a separate developer artifact, not the report.
    output_json = Path("cache/heating_loss.json")
    output_json.parent.mkdir(exist_ok=True)
    output_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    md = report_source_path(Path(str(stem)+".pdf"))
    from report_sources import write_report
    write_report(md,markdown_report(geometry, base, cases, budgets))
    if args.pdf:
        from pdf_utils import markdown_to_pdf
        markdown_to_pdf(md, report_pdf_path(md))
    for case in cases:
        print(f"{case['name']}: {case['total_w']/1000:.3f} kW")
    print(f"Report: {md}")
    print(f"Machine-readable results: {output_json}")


if __name__ == "__main__":
    main()
