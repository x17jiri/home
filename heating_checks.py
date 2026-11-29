"""Winter checks of the selected LG/IVAR heating system; no drawing regeneration.

Uses the geometry in cache/heating_loss.json, verifies its fingerprints, and
keeps estimates distinct from manufacturer ratings and commissioning tests.
"""

import argparse
import hashlib
import json
from math import log, log10, pi
from pathlib import Path

from heating_loss import Assumptions, calculate, emitter_budgets, LG_SOURCE, IVAR_SOURCE
from project_documents import PROJECT_DIR, VYT
from roof_frame_3d import HouseInputs


CP_WATER = 4186 / 3600  # Wh/(litre K), density approximated as 1 kg/litre.
CP_AIR = .34  # Wh/(m3 K), consistent with heating_loss.py.
EUROVENT_SL600 = "https://www.eurovent-certification.com/en/catalog/program/certificate/participant/model/show/200275034"
LG_ENGINEERING = "https://cms.intermetal.bg/storage/uploads/2022/07/20/62d7c8195b938PDB-R32-heatpump-KR_ThermaV_SplitR32_50Hz_HP_EU_MFL66101114_5BPU0-03DNov.2021_compressed.pdf"
LG_INSTALL = "https://www.lgklimaat.nl/media/reofgoez/installatie-handleiding-hn091mrnk5.pdf"
QUANTUM = "https://quantumas.cz/files/2024/06/quantum_produktove-listy_q7-wwm-2.pdf"
IVAR_CONTROLS = "https://www.ivarcs.cz/storage/Folder_File/78001-80000/fc078428-b5f0-420e-8603-603d0b21f574_file_csnavod-instalace-regulace-fancoily-ivar-749-649-644-647-b3v-08-2024.pdf"

from heating_equipment import (LG_CAPACITY, LG_OUTDOOR, LG_FLOW_L_H,
    LG_AVAILABLE_HEAD_M, LG_COP_A_MINUS15_W40, bathroom_estimate, tank_estimate, CONDENSATE_ROUTES, buffer_assessment,
    electrical_assessment)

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
        return interpolate(LG_CAPACITY[supply_c], temp)-load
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


def equipment_clearance(ifc_path, ceiling_z):
    import ifcopenshell
    import ifcopenshell.geom
    import numpy as np
    model = ifcopenshell.open(str(ifc_path))
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    boxes = {}
    for obj in model.by_type("IfcFurniture"):
        name = "".join((obj.Name or "").lower().split()).replace("-", "")
        if name not in ("hydrobox", "zásobníktuv"):
            continue
        # Retain shape ownership until vertices have been copied.
        shape = ifcopenshell.geom.create_shape(settings, obj)
        vertices = np.array(shape.geometry.verts).reshape((-1, 3))
        boxes[name] = (vertices.min(axis=0), vertices.max(axis=0))
    h0, h1 = boxes["hydrobox"]
    t0, t1 = boxes["zásobníktuv"]
    overlaps_height = min(h1[2], t1[2])-max(h0[2], t0[2]) > 0
    gap = max(h0[1]-t1[1], t0[1]-h1[1], 0)
    return dict(tank_side_gap_m=float(gap), required_side_gap_m=.20,
                height_overlap=bool(overlaps_height), passes=bool(gap >= .20 or not overlaps_height),
                missing_gap_m=float(max(0, .20-gap)),
                top_gap_m=float(ceiling_z-h1[2]), required_top_gap_m=.25)


def run_checks(source=Path("house2.py"), ifc=Path("house2.ifc"), daily_mixed_l=300):
    cached = json.loads(Path("cache/heating_loss.json").read_text())
    for path in (source, ifc):
        expected = cached["input_sha256"].get(path.name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("Heat-loss geometry is stale; run heating_loss.py first")
    inputs = HouseInputs(source)
    geometry = dict(inputs=DesignInputs(inputs), rooms=cached["geometry"])
    use_kwh = water_energy(daily_mixed_l, 10, 40)
    dhw_kwh = use_kwh+.066*24
    cases = []
    for outside, basement in [(-15, -15), (-15, 5), (-15, 0), (-5, 5)]:
        loss = calculate(geometry, Assumptions(outdoor_c=outside, basement_c=basement))
        capacities = {str(t): interpolate(LG_CAPACITY[t], outside) for t in (35, 40, 45, 50, 55)}
        cases.append(dict(outdoor_c=outside, basement_c=basement, heat_loss=loss,
                          floor_kw={prefix: sum(v["total_w"] for r, v in loss["rooms"].items() if r.startswith(prefix))/1000
                                    for prefix in ("0.", "1.")},
                          capacity_kw=capacities,
                          daily={str(t): daily_balance(loss["total_w"]/1000, capacities[str(t)], capacities["55"], dhw_kwh)
                                 for t in (40, 45)}))
    design = cases[1]["heat_loss"]  # Selected: unheated basement +5 C; colder sensitivities retained.
    budgets = emitter_budgets(geometry, design)
    ratio = temperature_derating(40, 35)
    for room, budget in budgets.items():
        data = FCU_DATA.get(budget["model"])
        if data is None:
            budget.update(own_water_l_h=water_flow_l_h(budget["own_w"]),
                          budget_water_l_h=water_flow_l_h(budget["budget_w"]),
                          max_estimate_40_35_w=None,
                          analogue_estimate_40_35_w_range=bathroom_estimate()["rows"]["maximum"]["estimated_w_range"],
                          min_airflow_m3_h=120,
                          absolute_low_airflow_limit_40_w=CP_AIR*120*20,
                          outlet_at_own_load_low_air_c=20+budget["own_w"]/(CP_AIR*120))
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
                                  own_load_w=budgets[room]["own_w"])
                      for room in ("0.01", "0.02", "0.03")}
    hall_ids = ("0.04", "1.03")
    hall_loss = sum(design["rooms"][room]["total_w"] for room in hall_ids)
    halls = dict(rooms={room: design["rooms"][room]["total_w"] for room in hall_ids},
                 ground_has_emitter=True, upper_has_emitter=False,
                 upper_heating_concept="Natural air circulation from ground hallway FCU through open stairs",
                 wc_at20_w=design["rooms"]["1.02"]["total_w"])
    # Preliminary routes are LENGTH ALLOWANCES, not the schematic heating arrows.
    common = pipe_loss(LG_FLOW_L_H, .026, 20)
    pipes = {}
    for room, budget in budgets.items():
        data = FCU_DATA.get(budget["model"])
        diameter = .020 if room == "1.01" else .016
        q = budget["budget_water_l_h"]
        branch = pipe_loss(q, diameter, 30)
        coil = data["rated_drop_kpa"]*(q/data["rated_water_l_h"])**2 if data else 10
        valve = 100*(q/1000/3.6)**2 if data else 10  # Kvs = 3.60 m3/h at 1 bar.
        # 50% pipe fitting allowance + common components 10 kPa + balancing 10 kPa.
        total = 1.5*(common["drop_kpa"]+branch["drop_kpa"])+coil+valve+20
        pipes[room] = dict(flow_l_h=q, diameter_m=diameter, pipe_length_m=30,
                           **branch, coil_estimate_kpa=coil, valve_kpa=valve,
                           bath_coil_valve_allowance_unverified=data is None,
                           route_estimate_kpa=total)
    total_flow = sum(b["budget_water_l_h"] for b in budgets.values())
    hydraulic = dict(common=common, branches=pipes, total_branch_l_h=total_flow,
                     bypass_l_h=max(0, LG_FLOW_L_H-total_flow), available_head_kpa=LG_AVAILABLE_HEAD_M*9.81,
                     maximum_route_kpa=max(v["route_estimate_kpa"] for v in pipes.values()),
                     hp_delta_k=design["total_w"]/(CP_WATER*LG_FLOW_L_H),
                     controlled_return_c=40-design["total_w"]/(CP_WATER*LG_FLOW_L_H))
    pipe_volume = 20*pi*.026**2/4*1000+5*30*pi*.016**2/4*1000+30*pi*.020**2/4*1000
    space_volume = 51+6.32+pipe_volume  # Known IVAR coils only; unknown BT400 added at final sizing.
    dhw_volume_provisional = 25  # Hu.Ray comparable tank; NOT confirmed QUANTUM.
    volumes = dict(pipe_allowance_l=pipe_volume, space_circuit_l=space_volume,
                   total_with_comparable_tank_and_10l_reserve_l=space_volume+dhw_volume_provisional+10,
                   buffer_l=51, minimum_l=20, known_ivar_coils_l=6.32, bathroom_coil_l=None, buffer_energy_at5k_kwh=water_energy(51, 0, 5),
                   available_expansion_l=8, lg_reference_max_l=230)
    # Confirmed incoming/high-use DHW profile, no circulation or pipe-loss allowance.
    dhw = dict(people=4, mixed_l_day=daily_mixed_l, use_c=40, cold_c=10, tank_c=55,
               draw_kwh=use_kwh, tank_loss_kwh=.066*24, daily_kwh=dhw_kwh,
               ideal_usable_mixed_l=mixed_volume(400, 55, 10, 40),
               equivalent_hot_draw_l=daily_mixed_l*(40-10)/(55-10),
               whole_cold_start_kwh=water_energy(400, 10, 55),
               booster_only_h=dhw_kwh/2.5,
               entire_tank_45_to55_kwh=water_energy(400, 45, 55),
               entire_tank_50_to55_kwh=water_energy(400, 50, 55),
               cold_point_dhw_water_max_kw=5.32)
    electric = dict(compressor_kw_at_minus15_w40=5.83/LG_COP_A_MINUS15_W40,
                    backup_kw=6, proposed_backup_limit_kw=3, dhw_booster_kw=2.5,
                    coincident_input_kw=5.83/LG_COP_A_MINUS15_W40+6+2.5,
                    proposed_coincident_input_kw=5.83/LG_COP_A_MINUS15_W40+3+2.5,
                    coordination=electrical_assessment())
    return dict(source_hashes=cached["input_sha256"], assumptions=dict(
        daily_mixed_l=daily_mixed_l, floor_eps_lambda_factor=1.03, wool_lambda_factor=1.07,
        cold_water_c=10, design_setpoint_c=20, standing_loss_w=66,
        flow_l_h=LG_FLOW_L_H, total_common_pipe_m=20, total_branch_pipe_m=30),
        cases=cases, budgets=budgets, low600=low600_results, halls=halls,
        hydraulics=hydraulic, volumes=volumes, dhw=dhw, electric=electric,
        bivalence=[dict(supply_c=t, basement_c=b, outdoor_c=bivalence(geometry, t, b))
                   for t in (40, 45) for b in (-15, 5)],
        clearance=equipment_clearance(ifc, inputs.get("ground_floor_height")),
        accessory_estimates=dict(thermann=bathroom_estimate(), quantum=tank_estimate(dhw_kwh)),
        buffer_assessment=buffer_assessment(),
        equipment=dict(outdoor=LG_OUTDOOR, flow_l_h=LG_FLOW_L_H),
        condensate=dict(method="gravity concept; falls and penetrations to be coordinated",
            routes=CONDENSATE_ROUTES,hydrobox="Local bathroom drainage, protected sewer connection"),
        references=dict(lg_capacity=LG_SOURCE, lg_engineering=LG_ENGINEERING,
                        lg_installation=LG_INSTALL, ivar=IVAR_SOURCE,
                        ivar_controls=IVAR_CONTROLS, reference_sl600=EUROVENT_SL600,
                        tank=QUANTUM))


def accessory_report(estimates):
    bath,tank=estimates['thermann'],estimates['quantum']
    lines=['## 6. Odhad výkonu Thermann a nabíjení Quantum','',
        '### 6.1. Thermann Pro THE-BT400 při 40/35/20 °C','',
        'Thermann udává vodní výkon 1,45 kW při vstupu 50 °C a místnosti 20 °C, průtok '
        'vzduchu 120–225 m³/h a samostatný elektrický panel 150 W. Výrobce nezveřejňuje '
        'návrat vody ani výkon po rychlostech. Thermics Zefiro Bath400 má shodné publikované '
        'body 1,45 kW topení, 1,20 kW chlazení, průtok 120/175/225 m³/h a hluk 19,1/26/34 dB(A), '
        'ale rozdíly v hmotnosti a příslušenství neumožňují prohlásit totožnost dodávky.',
        'Zefiro uvádí při vstupu 50 °C výkony 720/1100/1450 W a vodní průtoky 103/154/206 l/h. '
        'Z nich vychází zpátečka přibližně 44 °C. Odhad pro 40/35/20 používá poměr '
        'LMTD voda–místnost k referenci s exponentem 1 až 1,3 jako citlivost. '
        'Panel 150 W se nepřičítá. Jde o analogový odhad, nikoli potvrzený výběr Thermann.','',
        '| Rychlost reference | Odhad 40/35/20 [W] | Referenční vzduch [m³/h] |','|---|---:|---:|']
    for speed,row in bath['rows'].items():
        lo,hi=row['estimated_w_range']
        label={'low':'Nízká','medium':'Střední','maximum':'Maximální standardní'}[speed]
        lines.append(f"| {label} | {lo:.0f}–{hi:.0f} | {row['air_m3_h']} |")
    lines += ['', 'Odhad nízké rychlosti přibližně 0,4–0,5 kW převyšuje předběžnou ztrátu '
        'koupelny asi 0,15 kW při suterénu +5 °C a 0,19 kW při suterénu −15 °C. '
        'Početně tedy vypadá vhodně; skutečný nízkoteplotní režim, ventil, čidla a nastavení '
        'Thermann je třeba potvrdit. Odhad nízkého výkonu předpokládá odpovídající průtok vody, asi 70–80 l/h při spádu 5 K; bilančních 26 l/h pro místní ztrátu není potvrzeným nastavením plného referenčního výkonu. Zefiro má při 7/12 °C a 27 °C citelný výkon '
        '0,45/0,60/0,89 kW; orientačně po LMTD přepočtu na 25 °C asi 0,40/0,53/0,79 kW. '
        'Tato čísla nejsou potvrzením latence ani výkonu skutečného Thermann při 25 °C.',
        '', '### 6.2. Quantum Q7-400-WWM','',
        'Quantum potvrzuje 400 l a výměník 4,7 m². Produktový list výslovně připouští '
        'šroubovací TJ6/4; hrdlo N je 6/4 palce ve výšce 895 mm, jímky čidel ve výškách '
        '595 a 1135 mm. Pro návrh se předpokládá vyhovující mechanická zástavba 2,5kW patrony '
        'délky 405±10 mm včetně vůle vůči spirále. Návod ani produktový list nedává křivku nabíjení nebo UA.',
        'Srovnávací Hu.Ray Q7 400 WWM má stejné hlavní rozměry a plochu, uvádí 25 l '
        've spirále a 42 kW při průtocích/teplotách 50/30–45/10 °C. Jde o průtočnou '
        'zkoušku, nikoli výkon do celého zásobníku o teplotě 45 °C. Z tohoto bodu se '
        'nesmí přímo slíbit 42 kW při nabíjení. Další list stejného označení uvádí '
        '130 kW při 80/60–45/10 °C. Oba jsou podpůrné analogie, nikoli potvrzení Quantum.',
        'Pro odhad se používá úplně promíchaných 400 l a výměník s předpokládaným '
        'UA = 0,5 / 1,0 / 1,5 kW/K, tedy U asi 106 / 213 / 319 W/(m²·K). '
        'Tyto hodnoty jsou zvolená citlivost, nejsou odvozeným ani garantovaným parametrem. '
        'Při návrhovém průtoku LG 1206 l/h je Cw asi 1,40 kW/K a '
        'G = Cw·[1−exp(−UA/Cw)]. Přenos Q = min(Pzdroje, G·[Tpřívod−Tzásobník]). '
        'Čas se integruje z 400·cp·dT/Q; nepřipočítává se podruhé štítková ztráta zahrnutá v denní energii.',
        '', '| Předpokládané UA [kW/K] | Výměník při 55 °C přívod / 45 °C zásobník [kW] | Při 55 / 50 °C [kW] |',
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
        'a výkon zdroje 7 kW; za −15 °C přívod 55 °C / zdroj nejvýše 5,32 kW, '
        'dosažení 50 °C a následné dokončení elektrickou patronou.','',
        '| UA [kW/K] | Denní obnova na 55 °C, přívod 60 °C [h TČ] | Denní zimní obnova na 50 °C, přívod 55 °C [h TČ] | Studený start 10→55 °C, přívod 60 °C [h TČ] |',
        '|---:|---:|---:|---:|']
    for row in tank['rows']:
        lines.append(f"| {row['assumed_ua_kw_k']:.1f} | {row['mild_daily_hp_h']:.2f} | {row['cold_daily_hp_to50_h']:.2f} | {row['mild_cold_start_h']:.2f} |")
    lines += ['', f"Zimní dokončení z 50 na 55 °C celého idealizovaného objemu představuje "
        f"**{tank['heater50to55_kwh']:.2f} kWh**, tedy asi **{tank['heater50to55_h']:.2f} h** "
        'patronou 2,5 kW. Ta může běžet v době, kdy kompresor opět vytápí dům. '
        'Reálná patrona ve výšce 895 mm ohřívá zejména horní část; nelze tím slíbit '
        'homogenních 55 °C v celých 400 l nebo hygienické prohřátí spodní části. '
        'Volba čidla, využitelný objem, nastavení LG a hygienický režim se ověří samostatně.',
        'Uvedený odhad znamená řádově 1,8–2,3 h kompresoru pro denní obnovu za mírného '
        'počasí, v návrhovém mrazu asi 1,8–2,2 h do 50 °C a následně pomoc patrony. '
        'Nejde o garantované doby: stratifikace, čidla, modulace, přepínání, skutečný '
        'průtok a UA je mohou změnit. Setpointy jsou zkoušený scénář, nikoli nastavení již dodaného zařízení.',
        'Srovnávací tlakové podklady dávají po kvadratickém přepočtu na 1,206 m³/h asi '
        '8,6–13,4 kPa spirály. Potrubí a armatury se přičítají; tato rozpětí nenahrazují '
        'ověření minimálního průtoku a objemu skutečné TV větve.','',
        '[Thermann – údaje BT400]('+bath['references']['thermann']+'), '
        '[Thermics – Zefiro Bath, str. 15–16]('+bath['references']['analogue']+').',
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
        '**RD Lažánky – aktualizace 29. 11. 2026**','',
        '## 1. Zvolená soustava a výsledek','',
        'LG HU071MR.U44 + HN091MR.NK5, šest paralelních FCU: 4× IVAR.SL DC600 '
        '(pokoje 0.01–0.03 a chodba 0.04), 1× IVAR.SL DC1000 (obývací pokoj 1.01) '
        'a 1× Thermann Pro THE-BT400 (koupelna 0.05). Zásobník TV QUANTUM Q7-400-WWM, 400 l pro čtyři osoby.',
        'Návrh vytápění: +20 °C ve všech vytápěných prostorech, venku −15 °C, voda 40/35 °C. '
        'Nevytápěný suterén se zkouší při +5 °C a samostatně při 0 a −15 °C. Hodnota +5 °C '
        'není výsledkem výpočtu teploty suterénu. Nejnižší otáčky nejsou požadavkem pro obývací pokoj '
        'v návrhovém mrazu. Kamna nejsou započtena jako automatický zdroj.',
        f"Při suterénu +5 °C je ztráta **{selected['heat_loss']['total_w']/1000:.2f} kW** "
        f"a LG při A−15/W40 poskytuje **5,83 kW**, rezerva **{5.83-selected['heat_loss']['total_w']/1000:.2f} kW**. "
        'Pro ustálené prostorové vytápění v uvedených podmínkách je investorem zvolen 7kW model. '
        'Vestavěný 6kW dohřev se pro přívod 3×25 A navrhuje omezit na 3 kW; pro společné prostory je přijata níže uvedená koncepce předání tepla '
        'do místností bez těles. Přesný čas nabíjení TV závisí na skutečném provedení. Jde o předběžné technické ověření, nikoli normový výpočet ČSN EN 12831-1.','',
        '## 2. Ztráty a zdroj','',
        'Použita je aktuální geometrie VYT-02 a návrhová citlivost vodivostí: minerální vata '
        '+7 %, EPS +3 %, XPS beze změny. Nadále se vynechává kladný odpor zdiva a dalších pevných '
        'vrstev; nezapočítávají se slunce, osoby ani kamna. Větrání 240 m³/h, účinnost 77 %, '
        'dodatečná infiltrace 0,10 h⁻¹ a přirážka tepelných mostů ΔU 0,05 W/(m²·K). '
        'Vlastní ztráty suterénu se k jeho podlaze nepřičítají podruhé.','',
        '| Venku / suterén [°C] | 1.NP [kW] | 2.NP [kW] | Celkem [kW] | LG W40 [kW] | Rezerva [kW] |',
        '|---|---:|---:|---:|---:|---:|']
    for c in cases:
        loss=c['heat_loss']['total_w']/1000
        lines.append(f"| {c['outdoor_c']:+g} / {c['basement_c']:+g} | {c['floor_kw']['0.']:.2f} | {c['floor_kw']['1.']:.2f} | {loss:.2f} | {c['capacity_kw']['40']:.2f} | {c['capacity_kw']['40']-loss:.2f} |")
    lines += ['', 'Výkony LG jsou maxima včetně odmrazování, nikoli tichý režim. Při hypotetickém '
        'suterénu −15 °C zbývá asi 1,03 kW; nejde o zaručenou horní mez skutečné ztráty. '
        'Změna infiltrace na 0,20 h⁻¹, účinnosti větrání nebo tepelných mostů může rezervu vyčerpat. '
        'Přesný návrhový stav se koordinuje se stavební částí a energetickým hodnocením.','',
        '### Orientační bod bivalence pro prostorové vytápění','',
        '| Přívod [°C] | Suterén [°C] | Venkovní bod [°C] |','|---:|---:|---:|']
    for b in r['bivalence']:
        if b['supply_c']==40:
            lines.append(f"| 40 | {b['basement_c']:+g} | {b['outdoor_c']:.1f} |")
    lines += ['', 'Toto není teplota zákazu elektrodohřevu. Nabíjení TV přerušuje vytápění, '
        'teploty a výkony jsou přibližné a dohřev musí zůstat dostupný i nad tímto bodem.','',
        '## 3. Jednotky při 40/35/20 °C','',
        'Odhad používá poměr LMTD vůči referenci 45/40/20 °C, přibližně 0,776. '
        'Jde o první přiblížení, nikoli garantovaný výrobkový výběr. SL600 má referenční výkon '
        '1,20 kW na nízké rychlosti, SL1000 2,82 kW na střední rychlosti podle certifikovaných '
        'referenčních INNOVA AirLeaf; shodu skutečné dodávky IVAR a pracovní průtok potvrdit. '
        'Z toho vychází přibližně 0,931 kW pro SL600 nízko a 2,187 kW pro SL1000 středně.','',
        '| Místnost / jednotka | Vlastní ztráta [W] | Připsané společné prostory [W] | Bilanční potřeba [W] | Odhad maxima 40/35 [W] | Voda při 5 K [l/h] |',
        '|---|---:|---:|---:|---:|---:|']
    for room,b in budgets.items():
        maximum=(f"{b['analogue_estimate_40_35_w_range'][0]:.0f}–{b['analogue_estimate_40_35_w_range'][1]:.0f} (analogie)"
                 if b['max_estimate_40_35_w'] is None else f"{b['max_estimate_40_35_w']:.0f}")
        lines.append(f"| {room}, {b['model']} | {b['own_w']:.0f} | {b['common_w']:.0f} | {b['budget_w']:.0f} | {maximum} | {b['budget_water_l_h']:.0f} |")
    lines += ['', 'Chodba 0.04 má vlastní SL600 pod schody. Její FCU podle zvoleného návrhového '
        'předpokladu vytápí také horní chodbu přirozeným prouděním otevřeným schodištěm; její '
        'ztráta se proto přičítá přízemní chodbě. Vnitřní WC 1.02 je temperováno z okolních '
        'vytápěných místností a jeho malá ztráta je bilančně připsána obývacímu pokoji. '
        'Nejde o samostatný výpočet přirozeného proudění; jde o přijatou koncepci návrhu.',
        'Thermann publikuje 1,45 kW při vstupní vodě 50 °C / místnosti 20 °C bez údaje zpátečky '
        'a výkonu jednotlivých rychlostí. Samotný neúplný bod neurčuje výkon při 40/35 °C; analogový odhad je v kapitole 6. '
        'Elektrický čelní panel 150 W se do vodního výkonu nezapočítává. Ověřit kompatibilní '
        'ventil, termostat a centrální sezónní přepínání; IVAR regulace se na Thermann nepřenáší.',
        'SL600 má katalogový akustický tlak nízko/středně 26/34 dB(A), SL1000 28/38 dB(A) v 1 m. '
        'Nejde o hluk u postele nebo sedačky. V nejchladnějších dnech jsou u SL1000 přípustné '
        'vyšší otáčky nebo dobrovolná kamna; kompresorová bilance kamna nezapočítává. '
        'V běžném počasí ekvitermní regulace snižuje teplotu přívodu, při zprovoznění se '
        'respektuje blokace ventilátoru při nedostatečně teplé vodě.','',
        '## 4. Hydraulika a objem','',
        'Šest větví: pět IVAR s ventilovou sadou IVAR.139 V20139 a ECA644II; jedna samostatně '
        'koordinovaná Thermann. Vestavěné čerpadlo LG, společná potrubí 32×3 mm, větve SL600 '
        '20×2 mm a SL1000 26×3 mm. Větev Thermann předběžně 20×2 mm, potvrdit výrobcem. '
        'Kontrolní délky jsou 20 m společných a 30 m každé větve, vždy součet přívodu a zpátečky; '
        'nejde o zaměřené trasy ani délku schématických šipek.','',
        '| Větev | Průtok [l/h] | Cesta [kPa] | Poznámka |','|---|---:|---:|---|']
    for room,b in h['branches'].items():
        note='10 kPa výměník + 10 kPa ventil pouze rezervováno, neověřeno' if b['bath_coil_valve_allowance_unverified'] else 'Odhad z tlakové charakteristiky IVAR a Kvs 3,6'
        lines.append(f"| {room} | {b['flow_l_h']:.0f} | {b['route_estimate_kpa']:.1f} | {note} |")
    lines += ['', f"Součet větví **{h['total_branch_l_h']:.0f} l/h**, zdroj **1206 l/h**; "
        f"obtok přibližně **{h['bypass_l_h']:.0f} l/h**. Nejvyšší kontrolní cesta "
        f"**{h['maximum_route_kpa']:.1f} kPa** proti katalogově dostupným **{h['available_head_kpa']:.1f} kPa**. "
        f"Při přívodu 40 °C je smíšená zpátečka asi **{h['controlled_return_c']:.1f} °C**. "
        'Spád 5 K je návrhový na větvích; obtok mění spád zdroje. Ztráty zahrnují Darcyho '
        'výpočet vody přibližně 10 °C, 50 % potrubních odporů na tvarovky a 20 kPa na společné '
        'prvky a vyvážení. Přesné trasy, armatury a charakteristiku Thermann doplnit před realizací.',
        'Regulus PS50ZC, 51 l sériově na zpátečce prostorového okruhu; Caleffi519500 před bufferem '
        'zajistí průtok při zavřených místních ventilech. Minimum LG 20 l a 15 l/min musí být '
        'dostupné i při uzavření jednotek. Nastavení obtoku přibližně 20 kPa je počáteční, '
        'potvrzuje se měřením všech provozních stavů. Větev výměníku TV buffer obchází, a proto '
        'musí samostatně splnit objem i průtok.',
        f"Známý objem pěti IVAR je **6,32 l** plus zatím neznámý Thermann. Kontrolní potrubí má "
        f"**{v['pipe_allowance_l']:.1f} l**, prostorová větev bez objemu Thermann "
        f"**{v['space_circuit_l']:.1f} l**. Se srovnávacím 25l výměníkem TV a 10l rezervou "
        f"je součet **{v['total_with_comparable_tank_and_10l_reserve_l']:.1f} l + Thermann**, "
        'pod referencí LG 230 l pro 8l expanzi za stanovených tlaků a výšek. Objem/odpor Quantum '
        'nejsou potvrzeny: 25 l a kvadraticky přepočtené ztráty asi 8,6–13,4 kPa pocházejí ze '
        'srovnávacího Hu.Ray, nikoli potvrzené dodávky. Konečné součty a nastavení se ověří.',
        f"51l buffer při rozdílu 5 K uchová **{v['buffer_energy_at5k_kwh']:.3f} kWh**, "
        'asi 18 minut proti přebytku 1 kW nebo 6 minut proti 3 kW. Bez minima modulace LG '
        'nelze stanovit počty startů.','',
        '51l nádrž má s izolací průměr 480 mm, výšku 579 mm a hmotnost prázdná asi 38 kg, '
        's vodou nejméně 89 kg. Ponechává se 51 l: samotná stále průtočná nádoba překračuje '
        'minimum LG 20 l; větší objem není nutný pouze kvůli změně zdroje z 5 na 7 kW. '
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
        'Při A−15/W55 je dostupné maximum 5,32 kW, ale voda 55 °C sama nezaručuje '
        'dokončení celého zásobníku na 55 °C. UA výměníku, čidlo, skutečnou nabíjecí křivku '
        'a hygienický režim potvrdí dodavatel a zprovoznění. Studený start 400 l z 10 na 55 °C '
        f"vyžaduje **{d['whole_cold_start_kwh']:.2f} kWh**, nejde o běžný denní odběr.",
        f"Navržená 2,5kW patrona dodá denních 12,05 kWh asi za **{d['booster_only_h']:.2f} h**. "
        'V návrhovém mrazu může ohřívat TV a ponechat kompresoru čas na vytápění. '
        'Vnitřní automatická záloha je pro přívod 3×25 A navržena s omezením na 3 kW z instalovaných 6 kW. Příslušenství LG PHLTA/PHRSTA0 '
        'a OSHA-3V se koordinuje s řízením Dražice TJ6/4, 2,5 kW. Mechanická zástavba '
        'délky 405±10 mm v Quantum se pro návrh předpokládá vyhovující. '
        'Zvětšení na 7kW model je zvoleno investorem; samo neřeší '
        'nabíjecí charakteristiku zásobníku.','',
        '## 7. Koordinace a zbývající ověření','',
        '- Horní chodba: přijatý návrhový předpoklad přirozeného proudění od FCU přízemní chodby '
        'otevřeným schodištěm. Vnitřní WC je temperováno okolními vytápěnými prostory. '
        '- TODO – výrobková koordinace a regulace: Thermann ventil/řízení, rozměry, vodní objem a odpor; '
        'výkon 40/35/20 je zatím přijatým analogovým odhadem. '
        'Stávající koupelnový půdorysný obrys je do ověření rozměrů schematický.',
        '- Gravitační kondenzát: 0.03 a 0.04 přes nejbližší stěnu do koupelny; 0.01 a 0.02 '
        'stropem do suterénu a suterénem do S.04; 0.05 místně u sprchy; 1.01 stropem do '
        'chodby 0.04 a dále do koupelny. Vanička hydroboxu místně v koupelně. Koordinovat '
        'výšky, spády (IVAR min. 3 %), nosné prvky v prostupech a ochranu proti zápachu. '
        'Čerpadla se v této koncepci nepředepisují. Parotěsné izolace studených částí '
        'včetně armatur; letní zátěže a místní citelné výkony jsou ve VYT-04.',
        '- Hydrobox má nahoře 475 mm proti požadovaným 250 mm a vedle zásobníku '
        '220 mm proti požadovaným 200 mm. Buffer 51 l je osazen za stěnou pod horním '
        'ramenem schodiště, 200 mm nad podlahou. Umístění pitné expanze zbývá koordinovat.',
        '- Elektro: potvrzeno 3×25 A. Plný 6kW jednofázový dohřev by při 230 V odebíral '
        '26,1 A; navrhuje se výrobcem podporované omezení na 3 kW (13,0 A). L1 venkovní '
        'jednotka, L2 dohřev, L3 patrona TV 2,5 kW (10,9 A), s kontrolou zatížení jednotlivých '
        'fází a prioritním omezením pomocných ohřevů. Kontrolní souběh A−15/W40 klesá '
        'na 8,7 kW před ostatními spotřebiči. Nenahrazuje celodomovní bilanci; konečné '
        'kabely, jištění, chrániče a reléové svorkové schéma zůstávají k návrhu ELE.',
        '- Všechna uliční okna: Rw + Ctr ≥40 dB za celé okno včetně rámu, doložené pro '
        'objednané rozměry a způsob otevírání; běžné větrání mechanické při zavření. Pro pokoj 0.03 '
        'podmíněný odhad vzduchem přenášeného příspěvku TČ je 17–22 dB(A) v interiéru při '
        'samostatně předpokládaném účinném rozdílu venek–vnitř 25–30 dB; nejde o odpočet '
        'Rw + Ctr ani paušální montážní ztrátu. Viz kap. 4.3.2 hlavní zprávy. '
        'Konečné dimenze a měření průtoku ve všech režimech '
        'zůstávají podle technické zprávy; měření při zprovoznění není dopředu provedenou zkouškou.',
        '', 'TODO: roční potřeba tepla a elektřiny se převezme z PENB po jeho zpracování.', '', '## Podklady','']
    at=lines.index('## 7. Koordinace a zbývající ověření')
    lines[at:at]=accessory_report(r['accessory_estimates'])
    refs={**r['references'], 'reference_sl1000':'https://www.eurovent-certification.com/en/catalog/program/certificate/participant/model/show/200275046',
          'thermann':'https://www.thermannpro.cz/sortiment/fancoily/koupelnove-fancoily/'}
    lines += [f'- [{name}]({url})' for name,url in refs.items()]
    return '\n'.join(lines)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-mixed-litres", type=float, default=300)
    parser.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    results = run_checks(daily_mixed_l=args.daily_mixed_litres)
    Path("cache/heating_checks.json").write_text(json.dumps(results, ensure_ascii=False, indent=2)+"\n")
    path = PROJECT_DIR/VYT/"D.1.2.1-VYT-03. Technické ověření vytápění a přípravy TV.md"
    path.write_text(report(results), encoding="utf-8")
    if args.pdf:
        from pdf_utils import markdown_to_pdf
        markdown_to_pdf(path, path.with_suffix(".pdf"))
    print(path)
    print("Heat loss [kW]", [round(c["heat_loss"]["total_w"]/1000, 3) for c in results["cases"]])
    print("DHW [kWh/day]", round(results["dhw"]["daily_kwh"], 3))
    print("Critical hydraulic route / available [kPa]", round(results["hydraulics"]["maximum_route_kpa"], 1), round(results["hydraulics"]["available_head_kpa"], 1))
    print("Hydrobox clearance pass:", results["clearance"]["passes"])


if __name__ == "__main__":
    main()
