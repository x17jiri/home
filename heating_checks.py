"""Winter checks of the selected LG/IVAR heating system; no drawing regeneration.

Uses the geometry in cache/heating_loss.json, verifies its fingerprints, and
keeps estimates distinct from manufacturer ratings and commissioning tests.
"""

import argparse
import hashlib
import json
from math import log, log10, pi
from pathlib import Path

from heating_loss import Assumptions, calculate, emitter_budgets, HP_SOURCE, IVAR_SOURCE
from project_documents import PROJECT_DIR, VYT, report_source_path, report_pdf_path
from roof_frame_3d import HouseInputs


CP_WATER = 4186 / 3600  # Wh/(litre K), density approximated as 1 kg/litre.
CP_AIR = .34  # Wh/(m3 K), consistent with heating_loss.py.
EUROVENT_SL600 = "https://www.eurovent-certification.com/en/catalog/program/certificate/participant/model/show/200275034"
QUANTUM = "https://quantumas.cz/files/2024/06/quantum_produktove-listy_q7-wwm-2.pdf"
IVAR_CONTROLS = "https://www.ivarcs.cz/storage/Folder_File/78001-80000/fc078428-b5f0-420e-8603-603d0b21f574_file_csnavod-instalace-regulace-fancoily-ivar-749-649-644-647-b3v-08-2024.pdf"

from heating_equipment import (HP_CAPACITY, HP_OUTDOOR, HP_FLOW_L_H,
    HP_AVAILABLE_HEAD_KPA, HP_COP_A_MINUS15_W40, bathroom_estimate, tank_estimate, CONDENSATE_ROUTES, buffer_assessment,
    electrical_assessment, BATHROOM_COIL_WATER_L, HP_INDOOR, HP_MIN_ACTIVE_WATER_L, HP_EXPANSION_L,
    HP_INTERNAL_WATER_L, HP_DIVERTING_VALVE_KVS, TANK_DESIGN)

FCU_DATA = {
    "SL 400 DC": dict(max_w=2210, air_m3_h=[118, 210, 294], lp_1m_db=[25, 34, 42],
                      rated_water_l_h=390, rated_drop_kpa=9.2, water_l=.8),
    "SL 600 DC": dict(max_w=3020, air_m3_h=[180, 318, 438], lp_1m_db=[26, 34, 44],
                      rated_water_l_h=532, rated_drop_kpa=19.1, water_l=1.13),
    "SL 1000 DC": dict(max_w=4320, air_m3_h=[262, 479, 663], lp_1m_db=[28, 38, 47],
                       rated_water_l_h=762, rated_drop_kpa=23.3, water_l=1.8),
}


class DesignInputs:
    """Design-conductivity sensitivity: wool +7 %, EPS +3 %, XPS unchanged.

    Uses the simplified correction option in 264/2020 Annex 5 C.1 as a
    transparent screening choice, not a product-specific hygrothermal proof.
    """
    def __init__(self, source):
        self.source = source

    def get(self, name):
        value = self.source.get(name)
        if name == "INSULATION_LAMBDA_D_MAX":
            return {key: lam*(1.03 if key == "floor_eps" else 1 if key == "perimeter_xps" else 1.07)
                    for key, lam in value.items()}
        return value


def interpolate(points, x):
    if not points[0][0] <= x <= points[-1][0]:
        raise ValueError("Outside the manufacturer's tabulated range")
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            return y0+(y1-y0)*(x-x0)/(x1-x0)
    raise ValueError("Interpolation requires at least two points")


def water_energy(litres, cold_c, hot_c):
    if litres < 0 or hot_c < cold_c:
        raise ValueError("Invalid water-heating temperatures or volume")
    return litres*CP_WATER*(hot_c-cold_c)/1000


def mixed_volume(hot_litres, hot_c, cold_c, use_c):
    if not cold_c < use_c <= hot_c:
        raise ValueError("Mixed water must lie between cold and hot temperatures")
    return hot_litres*(hot_c-cold_c)/(use_c-cold_c)


def water_flow_l_h(power_w, delta_k=5):
    if power_w < 0 or delta_k <= 0:
        raise ValueError("Invalid load or temperature drop")
    return power_w/(CP_WATER*delta_k)


def temperature_derating(supply_c, return_c, indoor_c=20):
    """First-order water-to-room LMTD ratio, NOT a manufacturer selection."""
    def lm(supply, ret):
        if supply <= ret or ret <= indoor_c:
            raise ValueError("Water temperatures must exceed room temperature")
        return (supply-ret)/log((supply-indoor_c)/(ret-indoor_c))
    return lm(supply_c, return_c)/lm(45, 40)


def daily_balance(space_kw, space_capacity_kw, dhw_capacity_kw, dhw_kwh):
    """Ideal constant charging output: optimistic recovery/backup estimate."""
    if min(space_capacity_kw, dhw_capacity_kw) <= 0 or min(space_kw, dhw_kwh) < 0:
        raise ValueError("Invalid power or energy")
    charging_h = dhw_kwh/dhw_capacity_kw
    if charging_h > 24:
        raise ValueError("Hot-water demand alone exceeds a full day of operation")
    space_kwh = 24*space_kw
    delivered_space_kwh = (24-charging_h)*space_capacity_kw
    return dict(space_kwh=space_kwh, charging_h=charging_h,
                space_backup_kwh=max(0, space_kwh-delivered_space_kwh),
                dhw_available_h=max(0, 24-space_kwh/space_capacity_kw))


def pipe_loss(flow_l_h, inner_diameter_m, length_m, viscosity=1.31e-6, density=999.7):
    """Darcy–Weisbach, laminar or smooth-pipe Haaland; conservative transition."""
    if min(flow_l_h, length_m) < 0 or inner_diameter_m <= 0:
        raise ValueError("Invalid pipe dimensions or flow")
    if not flow_l_h:
        return dict(velocity_m_s=0, reynolds=0, drop_kpa=0)
    velocity = flow_l_h/3.6e6/(pi*inner_diameter_m**2/4)
    re = velocity*inner_diameter_m/viscosity
    turbulent = (-1.8*log10(6.9/max(re, 1000)))**-2
    friction = 64/re if re < 2300 else max(64/re, turbulent) if re < 4000 else turbulent
    return dict(velocity_m_s=velocity, reynolds=re,
                drop_kpa=friction*length_m/inner_diameter_m*density*velocity**2/2/1000)


def bivalence(geometry, supply_c, basement_c):
    """Space heating only at constant water temperature; excludes DHW downtime."""
    def margin(temp):
        load = calculate(geometry, Assumptions(outdoor_c=temp, basement_c=basement_c))["total_w"]/1000
        return interpolate(HP_CAPACITY[supply_c], temp)-load
    low, high = -25., -7.
    if margin(low) > 0 or margin(high) < 0:
        return None
    for _ in range(50):
        mid = (low+high)/2
        if margin(mid) >= 0:
            high = mid
        else:
            low = mid
    return (low+high)/2


def transfer_check(room_losses, room_env_conductance, incoming_flow=160, target_c=18, source_c=20):
    """Necessary heat transfer at a lower hall temperature, excluding wall gains.

    120 m3/h from ground bedrooms + (120 supply - 80 kitchen extract) upstairs.
    This is NOT an equilibrium-temperature prediction: internal wall properties
    and bidirectional flow through open doors are not known.
    """
    drop = source_c-target_c
    if drop < 0:
        raise ValueError("Target exceeds the assumed source-room temperature")
    remaining_loss = max(0, room_losses-room_env_conductance*drop)
    air_gain = CP_AIR*incoming_flow*drop
    deficit = max(0, remaining_loss-air_gain)
    required_conductance = deficit/drop if drop else None
    return dict(target_c=target_c, loss_w=remaining_loss, air_gain_w=air_gain,
                unexplained_w=deficit, required_internal_conductance_w_k=required_conductance)


def equipment_clearance(ifc_path, ceiling_z, floor_z=0):
    """Check actual casing geometry, without claiming full service accessibility.

    The tank and buffer are behind the hydrobox support wall. A basin elsewhere
    in the bathroom must not be treated as an obstruction below the hydrobox.
    """
    import ifcopenshell
    import ifcopenshell.geom
    import numpy as np
    from shapely.geometry import MultiPoint
    model = ifcopenshell.open(str(ifc_path))
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    boxes, footprints = {}, {}
    for obj in model.by_type("IfcFurniture"):
        name = "".join((obj.Name or "").lower().split()).replace("-", "")
        if name not in ("hydrobox", "zásobníktuv", "akumulačnínádoba51l"):
            continue
        # Retain shape ownership until vertices have been copied.
        shape = ifcopenshell.geom.create_shape(settings, obj)
        vertices = np.array(shape.geometry.verts).reshape((-1, 3))
        boxes[name] = (vertices.min(axis=0), vertices.max(axis=0))
        footprints[name] = MultiPoint(vertices[:, :2]).convex_hull
    h0, h1 = boxes["hydrobox"]
    t0, t1 = boxes["zásobníktuv"]
    b0, b1 = boxes["akumulačnínádoba51l"]
    gap = footprints["hydrobox"].distance(footprints["zásobníktuv"])
    basin_top = None
    for obj in model.by_type('IfcSanitaryTerminal'):
        if obj.Name == 'Umyvadlo':
            shape = ifcopenshell.geom.create_shape(settings, obj)
            vertices = np.array(shape.geometry.verts).reshape((-1, 3))
            footprint = MultiPoint(vertices[:, :2]).convex_hull
            if (vertices[:, 2].max() < h0[2]
                    and footprint.intersection(footprints["hydrobox"]).area > 1e-8):
                basin_top = float(vertices[:, 2].max())
                break
    basin_gap = float(h0[2]-basin_top) if basin_top is not None else None
    top_gap = float(ceiling_z-h1[2])
    return dict(equipment_plan_gap_m=float(gap),
                # This checks only the stated dimensions, not the door sweep,
                # side access, support structure or the complete service envelope.
                checked_dimensions_pass=bool(top_gap >= .30
                            and (basin_gap is None or basin_gap >= .50)
                            and b0[2] >= t1[2]),
                service_access_verified=False,
                top_gap_m=top_gap, required_top_gap_m=.30,
                basin_vertical_gap_m=basin_gap, required_basin_vertical_gap_m=.50,
                hydrobox_bottom_above_floor_m=float(h0[2]-floor_z),
                hydrobox_top_above_floor_m=float(h1[2]-floor_z),
                tank_top_above_floor_m=float(t1[2]-floor_z),
                buffer_bottom_above_floor_m=float(b0[2]-floor_z),
                buffer_top_above_floor_m=float(b1[2]-floor_z),
                buffer_above_tank_m=float(b0[2]-t1[2]))


def run_checks(source=Path("house2.py"), ifc=Path("house2.ifc"), daily_mixed_l=300):
    from heating_noise import run as noise_check
    cached = json.loads(Path("cache/heating_loss.json").read_text())
    for path in (source, ifc):
        expected = cached["input_sha256"].get(path.name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("Heat-loss geometry is stale; run heating_loss.py first")
    inputs = HouseInputs(source)
    geometry = dict(inputs=DesignInputs(inputs), rooms=cached["geometry"], warm_basement=cached["warm_basement"],
        bathroom_internal_conductances_w_k=cached.get('bathroom_internal_conductances_w_k',{}))
    use_kwh = water_energy(daily_mixed_l, 10, 40)
    dhw_kwh = use_kwh+.066*24
    cases = []
    for outside, basement in [(-15, -15), (-15, 5), (-15, 0), (-5, 5)]:
        loss = calculate(geometry, Assumptions(outdoor_c=outside, basement_c=basement))
        capacities = {str(t): interpolate(HP_CAPACITY[t], outside) for t in (35, 40, 45, 50, 55)}
        cases.append(dict(outdoor_c=outside, basement_c=basement, heat_loss=loss,
                          floor_kw={prefix: sum(v["total_w"] for r, v in loss["rooms"].items() if r.startswith(prefix))/1000
                                    for prefix in ("S.", "0.", "1.")},
                          capacity_kw=capacities,
                          daily={str(t): daily_balance(loss["total_w"]/1000, capacities[str(t)], capacities["55"], dhw_kwh)
                                 for t in (40, 45)}))
    design = cases[1]["heat_loss"]  # Selected: unheated basement +5 C; colder sensitivities retained.
    budgets = emitter_budgets(geometry, design)
    ratio = temperature_derating(40, 35)
    bath_temperature=design['rooms']['0.05']['indoor_c']
    bath_estimate=bathroom_estimate(room_c=bath_temperature)
    for room, budget in budgets.items():
        data = FCU_DATA.get(budget["model"])
        if data is None:
            budget.update(own_water_l_h=water_flow_l_h(budget["own_w"]),
                          budget_water_l_h=water_flow_l_h(budget["budget_w"]),
                          max_estimate_40_35_w=None,
                          estimate_40_35_w_range=bath_estimate["rows"]["maximum"]["estimated_w_range"],
                          min_airflow_m3_h=120,
                          absolute_low_airflow_limit_40_w=CP_AIR*120*(40-bath_temperature),
                          outlet_at_own_load_low_air_c=bath_temperature+budget["own_w"]/(CP_AIR*120))
            continue
        budget.update(own_water_l_h=water_flow_l_h(budget["own_w"]),
                      budget_water_l_h=water_flow_l_h(budget["budget_w"]),
                      max_estimate_40_35_w=data["max_w"]*ratio,
                      min_airflow_m3_h=data["air_m3_h"][0],
                      absolute_low_airflow_limit_40_w=CP_AIR*data["air_m3_h"][0]*(40-20),
                      outlet_at_own_load_low_air_c=20+budget["own_w"]/(CP_AIR*data["air_m3_h"][0]))
    # This is a reference INNOVA SL600 record, not certified identity of an IVAR delivery.
    low600_40 = 1200*ratio
    low600_results = {room: dict(reference_low_40_35_w=low600_40,
                                  estimate_with_15pct_allowance_w=.85*low600_40,
                                  own_load_w=budgets[room]["own_w"],
                                  cold_basement_load_w=cases[0]['heat_loss']['rooms'][room]['total_w'])
                      for room in ("0.01", "0.02", "0.03")}
    hall_ids = ("S.05", "0.04", "1.03")
    hall_loss = sum(design["rooms"][room]["total_w"] for room in hall_ids)
    halls = dict(rooms={room: design["rooms"][room]["total_w"] for room in hall_ids},
                 basement_has_emitter=True, ground_has_emitter=False, upper_has_emitter=False,
                 upper_heating_concept="Natural air circulation from S.05 FCU through open stairs",
                 wc_at20_w=design["rooms"]["1.02"]["total_w"])
    # Preliminary routes are LENGTH ALLOWANCES, not the schematic heating arrows.
    common = pipe_loss(HP_FLOW_L_H, .026, 20)
    pipes = {}
    for room, budget in budgets.items():
        data = FCU_DATA.get(budget["model"])
        diameter = .026 if room == "1.01" else .016
        q = budget["budget_water_l_h"]
        branch = pipe_loss(q, diameter, 30)
        # Retain the conservative 10 kPa bath-coil allowance at its low design
        # flow; the selected Reverso manual gives 5 kPa at 103 l/h in heating.
        coil = data["rated_drop_kpa"]*(q/data["rated_water_l_h"])**2 if data else 10
        valve = 100*(q/1000/3.6)**2 if data else 10  # Kvs = 3.60 m3/h at 1 bar.
        # 50% pipe fitting allowance + common components 10 kPa + balancing 10 kPa.
        diverting = 100*(HP_FLOW_L_H/1000/HP_DIVERTING_VALVE_KVS)**2
        total = 1.5*(common["drop_kpa"]+branch["drop_kpa"])+coil+valve+20+diverting
        pipes[room] = dict(flow_l_h=q, diameter_m=diameter, pipe_length_m=30,
                           **branch, coil_estimate_kpa=coil, valve_kpa=valve,
                           bath_coil_valve_allowance_unverified=data is None,
                           route_estimate_kpa=total)
    total_flow = sum(b["budget_water_l_h"] for b in budgets.values())
    hydraulic = dict(common=common, branches=pipes, total_branch_l_h=total_flow,
                     bypass_l_h=max(0, HP_FLOW_L_H-total_flow), available_head_kpa=HP_AVAILABLE_HEAD_KPA,
                     maximum_route_kpa=max(v["route_estimate_kpa"] for v in pipes.values()),
                     diverting_valve_kpa=diverting,
                     hp_delta_k=design["total_w"]/(CP_WATER*HP_FLOW_L_H),
                     controlled_return_c=40-design["total_w"]/(CP_WATER*HP_FLOW_L_H))
    pipe_volume = 20*pi*.026**2/4*1000+5*30*pi*.016**2/4*1000+30*pi*.026**2/4*1000
    space_volume = 51+6.32+BATHROOM_COIL_WATER_L+pipe_volume+HP_INTERNAL_WATER_L
    dhw_volume_provisional = 25  # Hu.Ray comparable tank; NOT confirmed QUANTUM.
    volumes = dict(pipe_allowance_l=pipe_volume, space_circuit_l=space_volume,
                   total_with_comparable_tank_and_10l_reserve_l=space_volume+dhw_volume_provisional+10,
                   total_design_max_l=space_volume+TANK_DESIGN['coil_volume_max_l']+10,
                   buffer_l=51, minimum_l=HP_MIN_ACTIVE_WATER_L,
                   known_ivar_coils_l=6.32, bathroom_coil_l=BATHROOM_COIL_WATER_L,
                   buffer_energy_at5k_kwh=water_energy(51, 0, 5),
                   hydrobox_internal_l=HP_INTERNAL_WATER_L, available_expansion_l=HP_EXPANSION_L,
                   expansion_acceptance_l=HP_EXPANSION_L*(1-2/3.5),
                   expansion_required_l=(space_volume+TANK_DESIGN['coil_volume_max_l']+10)*.023+.5)
    if volumes['expansion_required_l'] > volumes['expansion_acceptance_l']:
        raise ValueError('Maximum design water volume exceeds expansion-vessel capacity')
    # Confirmed incoming/high-use DHW profile, no circulation or pipe-loss allowance.
    dhw = dict(people=4, mixed_l_day=daily_mixed_l, use_c=40, cold_c=10, tank_c=55,
               draw_kwh=use_kwh, tank_loss_kwh=.066*24, daily_kwh=dhw_kwh,
               ideal_usable_mixed_l=mixed_volume(400, 55, 10, 40),
               equivalent_hot_draw_l=daily_mixed_l*(40-10)/(55-10),
               whole_cold_start_kwh=water_energy(400, 10, 55),
               booster_only_h=dhw_kwh/2.5,
               entire_tank_45_to55_kwh=water_energy(400, 45, 55),
               entire_tank_50_to55_kwh=water_energy(400, 50, 55),
               cold_point_dhw_water_max_kw=dict(HP_CAPACITY[55])[-15])
    winter_capacity = dict(HP_CAPACITY[40])[-15]
    electric = dict(compressor_kw_at_minus15_w40=winter_capacity/HP_COP_A_MINUS15_W40,
                    backup_kw=6, proposed_backup_limit_kw=3, dhw_booster_kw=2.5,
                    coincident_input_kw=winter_capacity/HP_COP_A_MINUS15_W40+6+2.5,
                    proposed_coincident_input_kw=winter_capacity/HP_COP_A_MINUS15_W40+3+2.5,
                    coordination=electrical_assessment())
    return dict(source_hashes=cached["input_sha256"], assumptions=dict(
        daily_mixed_l=daily_mixed_l, floor_eps_lambda_factor=1.03, wool_lambda_factor=1.07,
        cold_water_c=10, design_setpoint_c=20, bathroom_setpoint_c=bath_temperature, standing_loss_w=66,
        flow_l_h=HP_FLOW_L_H, total_common_pipe_m=20, total_branch_pipe_m=30),
        cases=cases, budgets=budgets, low600=low600_results, halls=halls,
        hydraulics=hydraulic, volumes=volumes, dhw=dhw, electric=electric,
        bivalence=[dict(supply_c=t, basement_c=b, outdoor_c=bivalence(geometry, t, b))
                   for t in (40, 45) for b in (-15, 5)],
        clearance=equipment_clearance(ifc, inputs.get("ground_floor_height"),
                                      inputs.get("GROUND_FLOOR_THICKNESS")),
        accessory_estimates=dict(bathroom=bath_estimate, quantum=tank_estimate(dhw_kwh)),
        buffer_assessment=buffer_assessment(),
        noise=noise_check(ifc),
        equipment=dict(outdoor=HP_OUTDOOR, indoor=HP_INDOOR, flow_l_h=HP_FLOW_L_H),
        condensate=dict(method="gravity concept; falls and penetrations to be coordinated",
            routes=CONDENSATE_ROUTES,hydrobox="From hallway 0.04 to bathroom 0.05 drainage, protected sewer connection"),
        references=dict(heat_pump=HP_SOURCE, ivar=IVAR_SOURCE,
                        ivar_controls=IVAR_CONTROLS, reference_sl600=EUROVENT_SL600,
                        tank=QUANTUM))


def accessory_report(estimates):
    bath,tank=estimates['bathroom'],estimates['quantum']
    lines=['## 6. Odhad výkonu Reverso BT400 a nabíjení Quantum','',
        '### 6.1. Reverso BT400 při 40/35/25 °C','',
        'Zvolen je Reverso BT400 podle návodu MIU.REBATH.015.22: skříň 565 × 1100 × 122 mm, '
        'celková hloubka s držáky ručníků 156 mm, IPX4 pro koupelnové použití. Nástěnná montáž '
        '200 mm nad hotovou podlahou, boční prostor nejméně 80 mm, nad jednotkou nejméně 200 mm. '
        'Přípojky G 3/4 vpravo při pohledu zepředu, kondenzát 16 mm, vodní objem 0,52 l.',
        'Návod uvádí při vstupu 50 °C a vzduchu 20 °C výkony 720/1100/1450 W '
        'a vodní průtoky 103/154/206 l/h. '
        'Z nich vychází zpátečka přibližně 44 °C. Odhad pro 40/35/25 používá poměr '
        'LMTD voda–místnost k referenci s exponentem 1 až 1,3 jako citlivost. '
        'Panel 150 W se nepřičítá. Jde o přepočet dat zvoleného výrobku, nikoli analogii jiného přístroje; '
        'výkon v tomto pracovním bodě je odhadovaný.','',
        '| Rychlost reference | Odhad 40/35/25 [W] | Referenční vzduch [m³/h] |','|---|---:|---:|']
    for speed,row in bath['rows'].items():
        lo,hi=row['estimated_w_range']
        label={'low':'Nízká','medium':'Střední','maximum':'Maximální standardní'}[speed]
        lines.append(f"| {label} | {lo:.0f}–{hi:.0f} | {row['air_m3_h']} |")
    lines += ['', 'Při 25 °C odhad vychází 0,26–0,33 kW nízko, 0,40–0,51 kW středně '
        'a 0,53–0,67 kW na standardním maximu. Nízké otáčky proto nejsou návrhovým '
        'režimem pro nejchladnější dny. Koupelnová bilance zahrnuje 102 W na dohřev '
        'přestupního vzduchu a přestup do okolních 20°C prostor. Odhad výkonu není '
        'výrobní garancí při libovolném průtoku; výchozích 100 l/h z VYT-05 se ověří '
        'při vyvážení. Reverso má při 7/12 °C '
        'a 27 °C citelný výkon '
        '0,45/0,60/0,89 kW; orientačně po LMTD přepočtu na 25 °C asi 0,40/0,53/0,79 kW. '
        'Latentní výkon se tímto přepočtem neurčuje. Hluk podle návodu je 19,1/26/34 dB(A) '
        'v 2 m pro nízkou/střední/standardní maximální rychlost.',
        '', '### 6.2. Quantum Q7-400-WWM','',
        'Quantum potvrzuje 400 l a výměník 4,7 m². Produktový list výslovně připouští '
        'šroubovací TJ6/4 také v účelové přírubě se závitovým otvorem. Navrhuje se jediná '
        'patrona 2,5 kW v dolní kontrolní přírubě M, střed 320 mm nad základnou zásobníku. '
        'Dodávka obsahuje přírubu určenou výrobcem pro Q7-400-WWM, závit G6/4, těsnění '
        'a spojovací materiál, pro zvolenou délku tělesa 405±10 mm. Horní hrdlo N ve výšce '
        '895 mm bude zaslepeno; druhá patrona se neosazuje. Jímky čidel jsou ve výškách '
        '595 a 1135 mm.',
        'Dodávka zásobníku a primární větve splní výkonové a hydraulické '
        'požadavky VYT-05: odpor spirály nejvýše 20 kPa při 1320 l/h, objem '
        'spirály nejvýše 30 l, aktivní objem při ohřevu TV nejméně 34 l a '
        'efektivní UA nejméně 0,5 kW/K v podmínkách níže uvedeného modelu. '
        'Jde o projektové požadavky na dodávku.',
        'Výpočet používá úplně promíchaných 400 l a výměník s návrhovým '
        'UA = 0,5 / 1,0 / 1,5 kW/K, tedy U asi 106 / 213 / 319 W/(m²·K). '
        'Hodnota 0,5 kW/K je dolní návrhová mez; vyšší hodnoty slouží '
        'citlivostnímu porovnání. Model určuje návrhovou časovou bilanci, '
        'nikoli výrobní zkušební charakteristiku. '
        f'Při zvoleném projektovém průtoku {HP_FLOW_L_H:.0f} l/h je Cw asi {HP_FLOW_L_H*CP_WATER/1000:.2f} kW/K a '
        'G = Cw·[1−exp(−UA/Cw)]. Přenos Q = min(Pzdroje, G·[Tpřívod−Tzásobník]). '
        'Čas se integruje z 400·cp·dT/Q; nepřipočítává se podruhé štítková ztráta zahrnutá v denní energii.',
        '', '| Návrhové UA [kW/K] | Výměník při 55 °C přívod / 45 °C zásobník [kW] | Při 55 / 50 °C [kW] |',
        '|---:|---:|---:|']
    for row in tank['rows']:
        lines.append(f"| {row['assumed_ua_kw_k']:.1f} | {row['coil_at55_kw']['45']:.2f} | {row['coil_at55_kw']['50']:.2f} |")
    lines += ['', 'Výkony tabulky jsou schopnost výměníku v předpokládaném modelu; '
        'výkon kompresoru ji může dále omezit. Většinu nabíjení by měl omezovat zdroj, '
        'u konce může omezovat spirála. Při 55 °C přívodu a 55 °C v celém zásobníku '
        'je přenos nulový bez ohledu na plochu spirály.',
        f"Denních 12,05 kWh odpovídá v tomto pouze početním modelu ochlazení celých 400 l "
        f"z 55 °C na **{tank['equivalent_mixed_start_c']:.1f} °C**. Není to předpověď "
        'skutečného rozvrstvení po sprchování. Za mírného počasí se zkouší přívod 60 °C '
        'a tabulkové maximum A7/W60 7,0 kW; za −15 °C přívod 55 °C / zdroj nejvýše 5,32 kW, '
        'dosažení 50 °C a následné dokončení elektrickou patronou.','',
        '| UA [kW/K] | Denní obnova na 55 °C, přívod 60 °C [h TČ] | Denní zimní obnova na 50 °C, přívod 55 °C [h TČ] | Studený start 10→55 °C, přívod 60 °C [h TČ] |',
        '|---:|---:|---:|---:|']
    for row in tank['rows']:
        lines.append(f"| {row['assumed_ua_kw_k']:.1f} | {row['mild_daily_hp_h']:.2f} | {row['cold_daily_hp_to50_h']:.2f} | {row['mild_cold_start_h']:.2f} |")
    lines += ['', f"Zimní dokončení z 50 na 55 °C celého idealizovaného objemu představuje "
        f"**{tank['heater50to55_kwh']:.2f} kWh**, tedy asi **{tank['heater50to55_h']:.2f} h** "
        'patronou 2,5 kW. Ta může běžet v době, kdy kompresor opět vytápí dům. '
        'Dolní osazení v přírubě M ve výšce 320 mm umožňuje ohřev větší části nádrže '
        'přirozeným prouděním; časy nadále vycházejí z idealizovaného promíchaného objemu. '
        'Při zprovoznění se funkční zkouškou nastaví čidla a řízení LG '
        'a zaznamenají teploty ve spodní i horní části nádrže při hygienickém cyklu.',
        'Přesné výsledky zkoušené citlivosti jsou v tabulce; v návrhovém mrazu následuje '
        'po dosažení 50 °C dokončení patronou. '
        'Nejde o garantované doby: stratifikace, čidla, modulace, přepínání, skutečný '
        'průtok a UA je mohou změnit. Provozní setpointy stanovuje VYT-05; '
        'při zprovoznění se odzkouší teploty, čidla a funkce hygienického cyklu.',
        'Hydraulická kontrola VYT-05 používá horní projektovou mez odporu '
        'spirály 20 kPa, nikoli nižší odpor odhadovaný ze srovnávacích podkladů.','',
        '[Reverso BT – instalační návod, MIU.REBATH.015.22]('+bath['references']['manual']+'), '
        '[Český dodavatel CTT]('+bath['references']['supplier']+').',
        '[Quantum – produktový list]('+tank['references']['quantum']+'), '
        '[Quantum – návod]('+tank['references']['manual']+'), '
        '[Hu.Ray – srovnávací Q7 WWM]('+tank['references']['comparable']+').','']
    return lines


def report(r):
    cases, budgets = r['cases'], r['budgets']
    h, v, d = r['hydraulics'], r['volumes'], r['dhw']
    selected=cases[1]
    lines=[
        '# D.1.2.1-VYT-03. Technické ověření vytápění a přípravy TV','',
        '**RD Lažánky – aktualizace 10. 12. 2026**','',
        '## 1. Zvolená soustava a výsledek','',
        f'LG THERMA V {HP_OUTDOOR} + {HP_INDOOR}, šest paralelních FCU: 4× IVAR.SL DC600 '
        '(pokoje 0.01–0.03 a schodiště S.05), 1× IVAR.SL DC1000 (obývací pokoj 1.01) '
        'a 1× Reverso BT400 (koupelna 0.05). Zásobník TV QUANTUM Q7-400-WWM, 400 l pro čtyři osoby.',
        'Návrh vytápění: +20 °C, koupelna +25 °C, venku −15 °C, voda 40/35 °C. '
        'Nevytápěná část S.01–S.04 se zkouší při +5 °C a samostatně při 0 a −15 °C. Hodnota +5 °C '
        'není výsledkem výpočtu teploty suterénu. Nízké otáčky jsou cílem pro pokoje '
        '0.01–0.03; u chodby, koupelny a obývacího pokoje jsou přípustné vyšší '
        'otáčky podle potřebného výkonu. Kamna nejsou započtena jako automatický zdroj.',
        f"Při suterénu +5 °C je ztráta **{selected['heat_loss']['total_w']/1000:.2f} kW** "
        f"a LG při A−15/W40 poskytuje **{selected['capacity_kw']['40']:.2f} kW**, rezerva **{selected['capacity_kw']['40']-selected['heat_loss']['total_w']/1000:.2f} kW**. "
        'Investorem je zvolen jednofázový model THERMA V výkonové třídy 7 kW (A7/W35). '
        'Vestavěný 6kW jednofázový dohřev se pro přívod 3×32 A navrhuje omezit na 3 kW; pro společné prostory je přijata níže uvedená koncepce předání tepla '
        'do místností bez těles. Přesný čas nabíjení TV závisí na skutečném provedení. Jde o předběžné technické ověření, nikoli normový výpočet ČSN EN 12831-1.','',
        '## 2. Ztráty a zdroj','',
        'Použita je aktuální geometrie VYT-02 a návrhová citlivost vodivostí: minerální vata '
        '+7 %, EPS +3 %, XPS beze změny. Nadále se vynechává kladný odpor zdiva a dalších pevných '
        'vrstev; nezapočítávají se slunce, osoby ani kamna. Větrání 240 m³/h, účinnost 77 %, '
        'dodatečná infiltrace 0,10 h⁻¹ a přirážka tepelných mostů ΔU 0,05 W/(m²·K). '
        'S.05 je vytápěná; její obvodové stěny, podlaha a oddělení od S.01–S.04 jsou zahrnuty. Podlaha 1.NP nad S.05 není druhým prostupem do studené části.','',
        '| Venku / studený suterén [°C] | S.05 [kW] | 1.NP [kW] | 2.NP [kW] | Celkem [kW] | LG W40 [kW] | Rezerva [kW] |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for c in cases:
        loss=c['heat_loss']['total_w']/1000
        lines.append(f"| {c['outdoor_c']:+g} / {c['basement_c']:+g} | {c['floor_kw']['S.']:.2f} | {c['floor_kw']['0.']:.2f} | {c['floor_kw']['1.']:.2f} | {loss:.2f} | {c['capacity_kw']['40']:.2f} | {c['capacity_kw']['40']-loss:.2f} |")
    lines += ['', 'Výkony jsou tabulková maxima LG, nikoli tichý režim. Výrobce zahrnuje '
        'odmrazování do maximální výkonové tabulky; provozní podmínky ovlivňují '
        f"dosažený výkon. Při hypotetickém suterénu −15 °C zbývá asi {cases[0]['capacity_kw']['40']-cases[0]['heat_loss']['total_w']/1000:.2f} kW; "
        'nejde o zaručenou horní mez skutečné ztráty. '
        'Změna infiltrace na 0,20 h⁻¹, účinnosti větrání nebo tepelných mostů může rezervu vyčerpat. '
        'Přesný návrhový stav se koordinuje se stavební částí a energetickým hodnocením.','',
        '### Orientační bod bivalence pro prostorové vytápění','',
        '| Přívod [°C] | Suterén [°C] | Venkovní bod [°C] |','|---:|---:|---:|']
    for b in r['bivalence']:
        if b['supply_c']==40:
            value=f"{b['outdoor_c']:.1f}" if b['outdoor_c'] is not None else 'mimo tabulkový rozsah'
            lines.append(f"| 40 | {b['basement_c']:+g} | {value} |")
    lines += ['', 'Toto není teplota zákazu elektrodohřevu. Nabíjení TV přerušuje vytápění, '
        'teploty a výkony jsou přibližné a dohřev musí zůstat dostupný i nad tímto bodem.','',
        '## 3. Jednotky při 40/35 °C, místnosti 20 °C a koupelna 25 °C','',
        'Odhad používá poměr LMTD vůči referenci 45/40/20 °C, přibližně 0,776. '
        'Jde o první přiblížení, nikoli garantovaný výrobkový výběr. SL600 má referenční výkon '
        '1,20 kW na nízké rychlosti, SL1000 2,82 kW na střední rychlosti podle certifikovaných '
        'referenčních INNOVA AirLeaf; shodu skutečné dodávky IVAR a pracovní průtok potvrdit. '
        'Z toho vychází přibližně 0,931 kW pro SL600 nízko a 2,187 kW pro SL1000 středně.','',
        '| Místnost / jednotka | Vlastní ztráta [W] | Připsané společné prostory [W] | Bilanční potřeba [W] | Odhad maxima 40/35 [W] | Voda při 5 K [l/h] |',
        '|---|---:|---:|---:|---:|---:|']
    for room,b in budgets.items():
        maximum=(f"{b['estimate_40_35_w_range'][0]:.0f}–{b['estimate_40_35_w_range'][1]:.0f} (odhad)"
                 if b['max_estimate_40_35_w'] is None else f"{b['max_estimate_40_35_w']:.0f}")
        lines.append(f"| {room}, {b['model']} | {b['own_w']:.0f} | {b['common_w']:.0f} | {b['budget_w']:.0f} | {maximum} | {b['budget_water_l_h']:.0f} |")
    lines += ['',
        f"Koupelna při 25 °C potřebuje asi {selected['heat_loss']['rooms']['0.05']['total_w']:.0f} W "
        f"při suterénu +5 °C nebo {cases[0]['heat_loss']['rooms']['0.05']['total_w']:.0f} W "
        'při −15 °C. Zahrnut je dohřev přestupního vzduchu a přestup do sousedních '
        '20°C prostor; vnitřní přestupy se v celkové bilanci domu vyrovnají. '
        'Na nejchladnější dny se počítá s vyššími otáčkami Reverso.']
    lines += ['', '### Nízké otáčky v pokojích 0.01–0.03 při vytápění', '',
        'Při vodě 40/35 °C a vnitřní teplotě 20 °C vychází odhad SL600 '
        'nízko 931 W, po dodatečné 15% výkonové srážce 791 W. Tato srážka '
        'je výpočtovou rezervou, nikoli certifikovanou tolerancí výrobku. '
        'Venkovní teplota v obou sloupcích je −15 °C.', '',
        '| Pokoj | Potřeba, suterén +5 °C [W] | Potřeba, suterén −15 °C [W] | SL600 nízko po srážce [W] |',
        '|---|---:|---:|---:|']
    for room,low in r['low600'].items():
        lines.append(f"| {room} | {low['own_load_w']:.0f} | {low['cold_basement_load_w']:.0f} | {low['estimate_with_15pct_allowance_w']:.0f} |")
    lines += ['', 'V uvedených zimních variantách vychází nízká rychlost s rezervou '
        've všech třech pokojích. Referenční nízkorychlostní bod pochází z INNOVA '
        'SL600; shoda skutečné dodávky IVAR a vodních průtoků zůstává přejímací '
        'podmínkou. Letní výkon při nízké rychlosti se posuzuje samostatně ve VYT-04.']
    lines += ['', 'FCU společných prostor je v S.05 pod horním ramenem suterénního schodiště. Těleso podle zvoleného návrhového '
        'předpokladu vytápí obě chodby přirozeným prouděním otevřeným schodištěm; její '
        'ztráty se proto přičítají větvi S.05 (hydraulické označení 0.04). Vnitřní WC 1.02 je temperováno z okolních '
        'vytápěných místností a jeho malá ztráta je bilančně připsána obývacímu pokoji. '
        'Nejde o samostatný výpočet přirozeného proudění; jde o přijatou koncepci návrhu.',
        'Reverso BT400 má doloženy výkony po rychlostech a referenční vodní průtoky při '
        'vstupní vodě 50 °C / místnosti 20 °C; přepočet vlastních dat na 40/35 °C je v kapitole 6. '
        'Elektrický čelní panel 150 W se do vodního výkonu nezapočítává. Ověřit kompatibilní '
        'ventil, termostat a centrální sezónní přepínání; IVAR regulace se na Reverso BT400 nepřenáší.',
        'SL600 má katalogový akustický tlak nízko/středně 26/34 dB(A), SL1000 28/38 dB(A) v 1 m. '
        'Nejde o hluk u postele nebo sedačky. V nejchladnějších dnech jsou u SL1000 přípustné '
        'vyšší otáčky nebo dobrovolná kamna; kompresorová bilance kamna nezapočítává. '
        'Ekvitermní přívod 40 °C při −15 °C /36 °C při +15 °C podle VYT-05 '
        'zachovává spouštěcí práh vodní sondy Reverso nad 35 °C.','',
        '## 4. Hydraulika a objem','',
        'Šest větví: pět IVAR s ventilovou sadou IVAR.139 V20139 a ECA644II; jedna samostatně '
        'koordinovaná jednotka Reverso BT400. Vestavěné čerpadlo LG, společná potrubí 32×3 mm, větve SL600 '
        '20×2 mm a SL1000 32×3 mm. Větev Reverso BT400 20×2 mm, přechody na G 3/4 vpravo. '
        'Kontrolní délky jsou 20 m společných a 30 m každé větve, vždy součet přívodu a zpátečky; '
        'nejde o zaměřené trasy ani délku schématických šipek.','',
        '| Větev | Průtok [l/h] | Cesta [kPa] | Poznámka |','|---|---:|---:|---|']
    for room,b in h['branches'].items():
        note='Rezerva 10 kPa výměník + 10 kPa ventil; návod: výměník 5 kPa při 103 l/h topení' if b['bath_coil_valve_allowance_unverified'] else 'Odhad z tlakové charakteristiky IVAR a Kvs 3,6'
        lines.append(f"| {room} | {b['flow_l_h']:.0f} | {b['route_estimate_kpa']:.1f} | {note} |")
    lines += ['', f"Součet větví **{h['total_branch_l_h']:.0f} l/h**, zdroj **{HP_FLOW_L_H:.0f} l/h**; "
        f"obtok přibližně **{h['bypass_l_h']:.0f} l/h**. Nejvyšší kontrolní cesta "
        f"**{h['maximum_route_kpa']:.1f} kPa** proti konzervativně odečteným **{h['available_head_kpa']:.1f} kPa** "
        'z křivky čerpadla HN091MR při 100% nastavení a zvoleném průtoku. '
        f"Při přívodu 40 °C je smíšená zpátečka asi **{h['controlled_return_c']:.1f} °C**. "
        'Spád 5 K je návrhový na větvích; obtok mění spád zdroje. Ztráty zahrnují Darcyho '
        'výpočet vody přibližně 10 °C, 50 % potrubních odporů na tvarovky a 20 kPa na společné '
        f"prvky a vyvážení, navíc {h['diverting_valve_kpa']:.2f} kPa ESBE VZD162. Reverso má v návodu odpor výměníku 5/8/11 kPa při 103/154/206 l/h "
        'v topení a 6,2/9,1/12,2 kPa při stejných průtocích v chlazení. Pro jeho nižší bilanční '
        'průtok se ponechává konzervativní rezerva 10 kPa na výměník a 10 kPa na ventil. '
        'Jde o bilanční průtoky při přesném spádu 5 K; výchozí seřízení otevřených '
        'ventilů a kontrolu letního průtoku obsahuje VYT-05. Konečné vyvážení '
        'respektuje skutečné armatury a délky.',
        'Regulus PS50ZC, 51 l sériově na zpátečce prostorového okruhu; Caleffi519500 před bufferem '
        'zajistí průtok při zavřených místních ventilech. Projektový rozsah je 15–25 l/min; '
        'projektový průtok je 22,0 l/min. Požadavek '
        'LG je 20 l s dostupným elektrickým dohřevem, tedy i v obtokovém režimu. Bez dohřevu výrobce požaduje 80 l. Při proudovém odlehčení se proto odstaví celý zdroj; při povoleném zdroji zůstává 3kW dohřev dostupný. '
        'Nastavení obtoku přibližně 35 kPa je počáteční, '
        'potvrzuje se měřením všech provozních stavů. Větev výměníku TV buffer obchází, a proto '
        'musí samostatně splnit objem i průtok.',
        f"Známý objem pěti IVAR je **6,32 l**, Reverso BT400 má **0,52 l**. Kontrolní potrubí má "
        f"**{v['pipe_allowance_l']:.1f} l**, nezapočítaný vnitřní objem hydroboxu **{v['hydrobox_internal_l']:.1f} l** (zahrnutý do 10l rezervy), prostorová větev včetně všech šesti jednotek "
        f"**{v['space_circuit_l']:.1f} l**. S horní návrhovou mezí 30 l spirály TV a 10l rezervou "
        f"je kontrolní součet **{v['total_design_max_l']:.1f} l**, "
        f"celková topná expanze (8 l vestavěná + 8 l přídavná) má **{v['available_expansion_l']:.0f} l**. Při předtlaku 1 bar "
        f"a nejvyšším pracovním přetlaku 2,5 bar je přijímaný objem asi **{v['expansion_acceptance_l']:.2f} l**. "
        f"Kontrola s objemovou roztažností 2,3 % (10→70 °C) a 0,5l rezervou potřebuje "
        f"**{v['expansion_required_l']:.2f} l**, tedy méně než dostupný přijímaný objem. "
        'Soustava se provede v této objemové a teplotní obálce; '
        'předtlak a plnicí tlak se nastaví při zprovoznění podle statické výšky.',
        f"51l buffer při rozdílu 5 K uchová **{v['buffer_energy_at5k_kwh']:.3f} kWh**, "
        'asi 18 minut proti přebytku 1 kW nebo 6 minut proti 3 kW. Při malém odběru může zdroj cyklovat; '
        'při menší okamžité potřebě se očekává cyklování. Četnost závisí na hysterezi, '
        'aktivním objemu a aktuální teplotě vody, nikoli jen na katalogovém minimu.','',
        '51l nádrž má s izolací průměr 480 mm, výšku 579 mm a hmotnost prázdná asi 38 kg, '
        's vodou nejméně 89 kg. Ponechává se 51 l: samotná stále průtočná nádoba překračuje '
        'požadavek 20 l pro zvolený model s dostupným dohřevem. '
        'Při 5K využitelném rozdílu teplot je energie 0,297 kWh, při ilustračním přebytku '
        '2 kW asi 8,9 min. Větší 97l provedení by uchovalo asi 0,564 kWh, tedy 16,9 min; '
        'jde o ilustraci, nikoli počet startů. Větší nádrž má smysl při doložené potřebě '
        'omezit cyklování. Místo pro trubky, odvzdušnění a servis se přidává k rozměru tělesa.',
        '', '## 5. Teplá voda a časová bilance','',
        f"Čtyři osoby, 300 l/den vody smíchané na 40 °C, studená voda 10 °C. Energie odběru "
        f"**{d['draw_kwh']:.2f} kWh/den**, štítková ztráta zásobníku **{d['tank_loss_kwh']:.2f} kWh/den**, "
        f"celkem **{d['daily_kwh']:.2f} kWh/den** bez rozvodů; cirkulace se neuvažuje. "
        f"Při 55 °C by 400 l ideálně poskytlo **{d['ideal_usable_mixed_l']:.0f} l** smíchaných na 40 °C; "
        'skutečná využitelná dodávka závisí na stratifikaci a řízení.','',
        '| Venku / suterén [°C] | Ideální čas TV [h/den] | Zbývající čas vytápění [h/den] | Chybějící teplo prostoru [kWh/den] |',
        '|---|---:|---:|---:|']
    for c in cases:
        b=c['daily']['40']
        lines.append(f"| {c['outdoor_c']:+g} / {c['basement_c']:+g} | {b['charging_h']:.2f} | {24-b['charging_h']:.2f} | {b['space_backup_kwh']:.2f} |")
    lines += ['', 'Jde o ideální denní dostupnost: stálý výkon LG podle tabulky, bez přepínacích '
        'ztrát a omezení přenosu výměníku; nulový deficit nepotvrzuje skutečné nabití. '
        'Při A−15/W55 je dostupné maximum 5,32 kW; bod A−15/W60 tabulka neuvádí. Voda 55 °C sama nezaručuje '
        'dokončení celého zásobníku na 55 °C. Návrh proto zahrnuje dolní '
        'elektrickou patronu a řídí nabíjení i hygienický cyklus podle VYT-05. '
        'Studený start 400 l z 10 na 55 °C '
        f"vyžaduje **{d['whole_cold_start_kwh']:.2f} kWh**, nejde o běžný denní odběr.",
        f"Navržená 2,5kW patrona dodá denních 12,05 kWh asi za **{d['booster_only_h']:.2f} h**. "
        'V návrhovém mrazu může ohřívat TV a ponechat kompresoru čas na vytápění. '
        'Vnitřní automatická záloha je pro přívod 3×32 A navržena s omezením na 3 kW z instalovaných 6 kW. '
        'Sada LG PHLTA s čidlem PHRSTA0, externí přepínací ventil přes relé a stykač patrony '
        'ovládaný výstupem tankového ohřívače sady PHLTA se koordinují s řízením jediné Dražice TJ6/4, 2,5 kW, v dolní '
        'přírubě Quantum ve výšce 320 mm; horní hrdlo 895 mm bude zaslepeno. '
        'Volba výkonové třídy zdroje sama neřeší '
        'nabíjecí charakteristiku zásobníku.','',
        '## 7. Koordinace profesí a požadavky na provedení','',
        '- Horní chodba: přijatý návrhový předpoklad přirozeného proudění od FCU v S.05 '
        'otevřeným schodištěm. Vnitřní WC je temperováno okolními vytápěnými prostory.','',
        '- Reverso BT400: rozměry, IPX4, vodní objem, odpor a výkony po rychlostech jsou doloženy '
        'návodem MIU.REBATH.015.22; model používá skutečný obal včetně držáků ručníků. '
        'IRC + V2AM, místní ruční sezónní volba a reléový požadavek dle VYT-05. '
        'Výkon koupelny při 40/35/25 °C je přepočten z vlastních referenčních dat.',
        '- Gravitační kondenzát: 0.03 přes nejbližší stěnu do koupelny; FCU v S.05 přes stěnu do S.04; 0.01 a 0.02 '
        'stropem do suterénu a suterénem do S.04; 0.05 místně u sprchy; 1.01 stropem do '
        'chodby 0.04 a dále do koupelny. Vanička hydroboxu v chodbě 0.04 se připojí '
        'do kanalizace v koupelně 0.05. Koordinovat '
        'výšky, spády (IVAR min. 3 %), nosné prvky v prostupech a ochranu proti zápachu. '
        'Čerpadla se v této koncepci nepředepisují. Parotěsné izolace studených částí '
        'včetně armatur; letní zátěže a místní citelné výkony jsou ve VYT-04.',
        '- Hydrobox, zásobník TV i buffer jsou v chodbě 0.04. Hydrobox je na '
        'zahradní straně krátké zesílené SDK stěny délky 900 mm, čelem k zahradě; '
        f"spodní / horní hrana je {r['clearance']['hydrobox_bottom_above_floor_m']*1000:.0f} / "
        f"{r['clearance']['hydrobox_top_above_floor_m']*1000:.0f} mm nad podlahou. "
        f"Nad skříní zbývá {r['clearance']['top_gap_m']*1000:.0f} mm. "
        'Zásobník TV je v metrové nice mezi touto stěnou a příčkou koupelny, '
        'u schodišťové stěny. Buffer Ø480 × 579 mm je zavěšen na opačné straně '
        'podpůrné stěny nad zásobníkem, vlevo zarovnaný s koncem stěny; '
        f"spodní / horní hrana {r['clearance']['buffer_bottom_above_floor_m']*1000:.0f} / "
        f"{r['clearance']['buffer_top_above_floor_m']*1000:.0f} mm, svislá mezera nad zásobníkem "
        f"{r['clearance']['buffer_above_tank_m']*1000:.0f} mm. "
        'Nosný rám SDK stěny přenese zatížení obou zavěšených zařízení. '
        'Před hydroboxem se vyhradí servisní prostor nejméně 500 mm; '
        'kontrola výšek skříní nepotvrzuje celý servisní prostor. '
        'Zásobník používá spodní anodu v revizní přírubě; horní druhá anoda je '
        'volitelná a neosazuje se. Přístup ke spodní přírubě se zachová i s '
        'dolní topnou patronou. Pitná expanze se osadí na přístupný studený přívod.',
        '- Elektro: navrženo 3×32 A. Venkovní LG 230 V na L3: 15,7 A plus '
        '0,6 A rezerva vnitřní elektroniky; samostatný přívod 3×4 mm², C20. '
        'Dohřev 230 V na L2: instalováno 6 kW, povoleno 3 kW (SW2 #6 ON / #7 OFF), '
        'přívod 3×4 mm², B16. Patrona TV 2,5 kW na L1 přes stykač. '
        'Proudové odlehčení nejprve odloží patronu TV, potom přes CN_EXT celý zdroj. '
        'Nevypíná se síťové napájení. Podrobnosti jsou v ELE a VYT-05.',
        '- Všechna uliční okna: Rw + Ctr ≥40 dB za celé okno včetně rámu, doložené pro '
        'objednané rozměry a způsob otevírání; běžné větrání mechanické při zavření. Pro pokoj 0.03 '
        'odhad vzduchem přenášeného příspěvku TČ a jeho výpočtové předpoklady '
        'stanovuje kapitola 4.3.2 hlavní technické zprávy. '
        'Konečné dimenze a měření průtoku ve všech režimech '
        'zůstávají podle technické zprávy; měření při zprovoznění není dopředu provedenou zkouškou.',
        '', 'Funkční hydrauliku, výchozí seřízení, řízení TV, proudové priority a výkonové '
        'zadání oken/stínění stanovuje VYT-05. Roční potřeba tepla a elektřiny '
        'naváže na PENB po jeho zpracování.', '', '## Podklady','']
    at=lines.index('## 7. Koordinace profesí a požadavky na provedení')
    lines[at:at]=accessory_report(r['accessory_estimates'])
    refs={**r['references'], 'reference_sl1000':'https://www.eurovent-certification.com/en/catalog/program/certificate/participant/model/show/200275046',
          'bathroom':'https://www.zymbo.eu/_files/ugd/660ecb_d6d39cb757d8438e97b718d7c6dbeb46.pdf'}
    lines += [f'- [{name}]({url})' for name,url in refs.items()]
    return '\n'.join(lines)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-mixed-litres", type=float, default=300)
    parser.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    results = run_checks(daily_mixed_l=args.daily_mixed_litres)
    Path("cache/heating_checks.json").write_text(json.dumps(results, ensure_ascii=False, indent=2)+"\n")
    path = report_source_path(PROJECT_DIR/VYT/"D.1.2.1-VYT-03. Technické ověření vytápění a přípravy TV.pdf")
    from report_sources import write_report
    write_report(path,report(results))
    if args.pdf:
        from pdf_utils import markdown_to_pdf
        markdown_to_pdf(path, report_pdf_path(path))
    print(path)
    print("Heat loss [kW]", [round(c["heat_loss"]["total_w"]/1000, 3) for c in results["cases"]])
    print("DHW [kWh/day]", round(results["dhw"]["daily_kwh"], 3))
    print("Critical hydraulic route / available [kPa]", round(results["hydraulics"]["maximum_route_kpa"], 1), round(results["hydraulics"]["available_head_kpa"], 1))
    print("Checked equipment dimensions pass (not full service access):",
          results["clearance"]["checked_dimensions_pass"])


if __name__ == "__main__":
    main()
