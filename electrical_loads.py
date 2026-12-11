"""ELE design allowances and phase-current checks; no IFC generation.

Unselected household appliances are explicit allowances, not product ratings.
Separate circuits supply the hob and oven. The component allowances are
2 x 3.5 kW for the hob on L1/L2 and 3.5 kW for the oven on L1.
HERU is commissioned with its electric after-heater disabled.
Current maxima take precedence over watts for inverter/fan equipment.
"""

from dataclasses import dataclass
import json
from math import sqrt

from garage_ventilation import GARAGE_FAN_ALLOWANCE_VA


# Shared with the distribution-board drawing. Preserve the agreed appliance
# assignments and distribute the remaining room circuits across all three phases.
CIRCUIT_PHASES = {
    "ground-lighting": "L1", "upper-lighting": "L2", "basement-lighting": "L3",
    "0.01-sockets": "L2", "0.02-sockets": "L3", "0.03-sockets": "L1",
    "0.05-sockets": "L2", "living-garden-sockets": "L2", "1.03-sockets": "L2",
    "basement-sockets": "L1", "garden-socket": "L2", "basement-Garage": "L1–L3",
    "basement-Heat pump": "L3",
    "hydrobox-backup": "L2",
    "dhw-booster": "L1",
    "fan-coils": "L1",
    "ventilation": "L2",
    "cooker": "L1+L2",
    "oven": "L1",
    "dishwasher": "L2",
    "washing-machine": "L3",
    "fridge": "L3",
    "living-street-sockets": "L3",
    "cov-blower": "L2",
}


@dataclass(frozen=True)
class Load:
    key: str
    description: str
    kva: float
    phase_a: tuple[float, float, float]
    basis: str


def single_phase(key, description, kw, phase, basis):
    currents = [0., 0., 0.]
    currents[phase-1] = kw*1000/230
    return Load(key, description, kw, tuple(currents), basis)


def design_loads():
    return (
        Load("heat-pump", "LG HU071MR + HN091MR auxiliaries", 230*16.3/1000, (0., 0., 16.3),
             "Outdoor maximum 15.7 A plus indoor pump/electronics allowance 0.6 A; L3"),
        single_phase("backup", "LG HN091MR backup, limited", 3., 2,
             "Single-phase 3 kW on L2; installed 6 kW limited by SW2 #6/#7"),
        single_phase("dhw", "QUANTUM immersion", 2.5, 1, "Selected lower 2.5 kW element"),
        single_phase("fan-coils", "Six FCU", .3, 1, "Design allowance including bathroom electric panel"),
        Load("ventilation", "HERU 100 T EC-y2, after-heater disabled", 230*1.6/1000, (0., 1.6, 0.),
             "Fan-only nameplate current 1.6 A; accessories in other reserve. Full-unit rating remains 6.9 A / 1.410 kW for supply protection"),
        Load("hob", "Induction hob", 7., (3500/230, 3500/230, 0.),
             "Dedicated five-core circuit, L1/L2; L3 spare. Design allowance 2 x 3.5 kW; final connection per appliance"),
        single_phase("oven", "Oven", 3.5, 1,
                     "Dedicated single-phase circuit on L1, separate from hob; 3.5 kW design allowance"),
        single_phase("dishwasher", "Dishwasher", 2.3, 2, "Agreed 10 A design allowance; appliance not selected"),
        single_phase("washer", "Washing machine", 2.3, 3, "Agreed 10 A design allowance; appliance not selected"),
        single_phase("fridge", "Fridge/freezer", .3, 3, "Unselected appliance: design allowance"),
        single_phase("cov-blower", "ČOV blower", .1, 2,
                     "Dedicated unshed supply; 0.10 kVA design allowance, reference blower 40 W"),
        Load("lighting", "Lighting: one circuit per floor", .3, (.1*1000/230,)*3,
             "100 VA allowance per floor; ground/entrance/stairs L1, upper L2, basement L3"),
        single_phase("garage-fan", "Garage extract fan V1", GARAGE_FAN_ALLOWANCE_VA/1000, 3,
                     "Design allowance; branch of basement lighting FA17, permanent and switched live"),
        single_phase("kitchen-sockets", "General kitchen sockets", 2.3, 3,
                     "Agreed 10 A allowance, taken out of the former 4 kVA general reserve"),
        Load("other", "Other sockets, shutters and ventilation accessories", 1.7, (1700/3/230,)*3,
             "Remaining household/garden/garage reserve including storage circulation fan V4; excluding kitchen, V1 and separately listed appliances; no fixed large workshop load"),
    )


def phase_currents(factors):
    """Sum explicit scenario factors without assuming phase balance."""
    loads = {load.key: load for load in design_loads()}
    if set(factors)-loads.keys() or any(not 0 <= f <= 1 for f in factors.values()):
        raise ValueError("Unknown load or simultaneous-use factor outside 0–1")
    return tuple(sum(loads[key].phase_a[p]*factor for key, factor in factors.items())
                 for p in range(3))


def report():
    base = dict(lighting=1, other=.6/1.7,
                **{"fan-coils": 1, "fridge": 1, "ventilation": 1, "cov-blower": 1,
                   "garage-fan": 1})
    scenarios = {
        "all_connected_maxima": {load.key: 1 for load in design_loads()},
        "winter_source_and_backup_no_dhw_or_cooking": {**base, "heat-pump": 1, "backup": 1},
        "dhw_source_without_backup_or_cooking": {**base, "heat-pump": 1, "dhw": 1},
        "hob_and_oven_source_and_dhw_shed": {**base, "hob": 1, "oven": 1},
        "hob_oven_dishwasher_source_and_dhw_shed": {**base, "hob": 1, "oven": 1, "dishwasher": 1},
        "agreed_appliance_peaks_source_and_dhw_shed": {
            **base, "hob": 1, "oven": 1, "dishwasher": 1, "washer": 1, "kitchen-sockets": 1},
    }
    return dict(
        nominal_main_breaker_a=32,
        nominal_main_capacity_kva=sqrt(3)*400*32/1000,
        connected_equivalent_kva=sum(load.kva for load in design_loads()),
        loads=[vars(load) for load in design_loads()],
        circuit_phases=CIRCUIT_PHASES,
        scenarios={name: dict(phase_a=phase_currents(factors),
                              exceeds_32a=any(i > 32 for i in phase_currents(factors)))
                   for name, factors in scenarios.items()},
        note="Example operating states, not a normative diversity calculation or proof of arbitrary simultaneous use",
    )


if __name__ == "__main__":
    print(json.dumps(report(), ensure_ascii=False, indent=2))
