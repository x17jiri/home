"""Paper-sized, editable single-line distribution-board diagrams."""

from dataclasses import dataclass, replace
from itertools import groupby
from textwrap import wrap
from lightning_protection import SPD_MODEL
from electrical_loads import CIRCUIT_PHASES


@dataclass(frozen=True)
class Circuit:
    key: str
    group: str
    description: str
    kind: str
    room: str = ""
    cable: str = "—"
    protection: str = "— A"
    phase: str = ""
    rcd_type: str = "A"
    rcd_ma: int = 30
    separate_rcd: bool = False


def specify_circuits(circuits):
    """Permit design selections; installed lengths/derating are checked at execution."""
    result = []
    for circuit in circuits:
        if circuit.kind == "light":
            protection, cable = "B10", "CYKY-J 3×1,5"
        elif circuit.kind == "fan_coil":
            protection, cable = "B10", "CYKY-J 3×1,5"
        elif circuit.kind in ("three_phase", "three_phase_appliance", "two_phase_appliance"):
            protection, cable = "B16", "CYKY-J 5×2,5"
        else:
            protection, cable = "B16", "CYKY-J 3×2,5"
        rcd_type = "F" if circuit.key in ("fan-coils", "ventilation", "washing-machine") else "A"
        if circuit.key in ("fridge", "cov-blower"):
            protection = "B10"
        if circuit.key == "ventilation":
            protection = "C10"
        if circuit.key == "hydrobox-backup":
            cable = "CYKY-J 3×4"  # LG specifies 4 mm²; heater configured to half capacity.
        if circuit.key == "basement-sockets":
            cable = "CYKY-J 3×4"  # Long shared perimeter route.
        if circuit.key == "basement-Heat pump":
            protection, cable, rcd_type = "C20", "CYKY-J 3×4", "B"
        result.append(replace(
            circuit, cable=cable, protection=protection,
            phase=CIRCUIT_PHASES[circuit.key], rcd_type=rcd_type,
            separate_rcd=circuit.key == "basement-Heat pump",
        ))
    return tuple(result)


def add_distribution_board(house, circuits):
    """Create native annotations; all layout distances below are paper millimetres.

    Each final circuit has individual residual-current protection. Its neutral
    passes through that device; protective earth bypasses all switching.
    Bundled plan routes are not additional circuits.
    """
    circuits = tuple(circuits)
    if not circuits or len({c.key for c in circuits}) != len(circuits):
        raise ValueError("Distribution-board circuits must have unique keys")
    if any(c.cable == "—" or c.protection == "— A" or not c.phase for c in circuits):
        raise ValueError("Distribution-board circuits must have explicit design specifications")
    first_x = 69
    # Retain readable native paper sizes as dedicated equipment feeds are added.
    # A2 landscape has 574 mm usable width in the project's sheet template.
    pitch = min(18, (570-first_x-10)/max(1, len(circuits)-1))
    width = first_x+(len(circuits)-1)*pitch+10
    drawing = house.add_drawing(
        "rozvadec", x=width/2000, y=.09, z=1,
        radius=width/2000, height=.26, scale=1,
        storeys=[], door_annotations=False, automatic_plan_annotations=False,
    )

    def point(x, y):
        return (x/1000, y/1000)

    def line(x0, y0, x1, y1, name, *, style="solid", thickness=.18):
        return drawing.add_line(point(x0, y0), point(x1, y1),
                                style=style, line_width=thickness, name=f"rozvadec {name}")

    def text(x, y, value, name, *, size=2.1, align="center"):
        return drawing.add_text(point(x, y), value, font_size=size,
                                alignment=align, name=f"rozvadec {name}")

    def circle(x, y, name, radius=.55):
        drawing.add_circle(point(x, y), radius/1000, name=f"rozvadec {name}")

    def rectangle(x0, y0, x1, y1, name):
        drawing.add_rectangle(point(x0, y0), point(x1, y1), name=f"rozvadec {name}")

    def earth(x, y):
        for offset, half_width in ((0, 3), (-1.4, 2), (-2.8, 1)):
            line(x-half_width, y+offset, x+half_width, y+offset, "Earth electrode")

    def switch(x, identifier, *, poles=1, protective=False):
        line(x, 180, x, 166, f"{identifier} Upper connection")
        line(x, 157, x, 94, f"{identifier} Lower connection")
        line(x, 157, x-2, 163, f"{identifier} Open contact")
        for n in range(poles):
            y = 159.5-n*1.1
            line(x-2.2, y-1, x+.6, y+1, f"{identifier} Pole {n+1}")
        if protective:
            # Thermal/magnetic release mark beside the switching contact.
            drawing.add_poly_line(
                tuple(point(a, b) for a, b in ((x-2, 163), (x-3.3, 165.5),
                                              (x-4.3, 165), (x-3.3, 162.5), (x-2, 163))),
                name=f"rozvadec {identifier} Overcurrent release", line_width=.18,
            )
        circle(x, 180, f"{identifier} Supply junction")

    def cable_box(x, number, identifier, specification, half_width=None):
        if half_width is None:
            half_width = min(7.5, pitch*.45)
        rectangle(x-half_width, 80, x+half_width, 94, f"{identifier} Cable label")
        for y in (90, 85):
            line(x-half_width, y, x+half_width, y, f"{identifier} Cable label divider", thickness=.13)
        text(x, 92, number, f"{identifier} Outgoing number", size=1.9)
        text(x, 87.5, identifier, f"{identifier} Cable identifier", size=2)
        family, separator, cores = specification.rpartition(" ")
        if separator:
            text(x, 83.5, family, f"{identifier} Cable family", size=1.65)
            text(x, 81.2, cores, f"{identifier} Cable specification", size=1.65)
        else:
            text(x, 82.5, specification, f"{identifier} Cable specification", size=1.8)

    text(2, 213, "3~ 400/230 V, 50 Hz   |   TN-C-S; rozdělení PEN v rozvaděči RD",
         "Supply description", size=2.5, align="left")
    text(31, 198, "PŘÍVOD A UZEMNĚNÍ", "Incoming section heading", size=2.3)
    line(3, 193, 59, 193, "Incoming heading underline", thickness=.13)
    line(20, 180, width-1, 180, "Three-phase supply bus", thickness=.3)
    text(2, 180, "L1–L3", "Supply bus label", size=1.8, align="left")

    switch(20, "QM01", poles=3)
    text(22, 161, "QM01\n63 A / 3P", "Main switch specification", size=1.8, align="left")
    cable_box(20, "PŘÍVOD", "WLN1", "CYKY-J 4×16", half_width=10)
    line(20, 80, 20, 22, "Incoming cable")
    rectangle(16, 18, 24, 22, "RE Meter-board symbol")
    line(17, 20, 23, 20, "RE Meter-board bar", thickness=.65)
    text(20, 10, "RE · 3×32 A/B", "Incoming source", size=1.8)
    text(20, 4, "Hlavní jistič\npřed elektroměrem", "Upstream main breaker", size=1.8)

    circle(45, 180, "F001 Supply junction")
    line(45, 180, 45, 170, "F001 Supply connection")
    rectangle(42.5, 158, 47.5, 170, "F001 Surge protective device")
    line(42.5, 160, 47.5, 168, "F001 Varistor symbol")
    line(45, 158, 45, 120, "F001 PEN connection")
    line(45, 120, 37, 120, "F001 connection to incoming PEN")
    circle(37, 120, "F001 PEN junction")
    text(49, 162, f"F001\nSALTEK\n{SPD_MODEL.removeprefix('SALTEK ')}\nT1+T2, 3+0\n12,5 kA/pól",
         "Surge protector specification", size=1.8, align="left")
    rectangle(40, 18, 50, 22, "HEP Main earthing terminal")
    line(45, 104, 45, 22, "HEP Protective-earth connection")
    text(45, 26, "HEP", "Main earthing terminal label", size=2.1)
    text(47, 48, "K HEP v 0.04\nCu 16 mm²", "Earthing conductor specification", size=1.8, align="left")
    line(45, 18, 45, 0, "Foundation earthing connection")
    earth(45, 0)
    text(45, -9, "Uzemnění\nFeZn 30×4 mm", "Earth electrode description", size=2)

    # Take PEN from the incoming cable bundle, before any phase switching.
    line(20, 76, 37, 76, "Incoming PEN branch", thickness=.18)
    circle(20, 76, "Incoming cable PEN breakout")
    line(37, 76, 37, 174, "Incoming PEN spine", thickness=.18)
    line(37, 174, width-1, 174, "Neutral supply bar before RCDs", thickness=.13)
    line(37, 104, width-1, 104, "Protective-earth bar", thickness=.13)
    circle(37, 104, "PEN to protective-earth bar junction")
    circle(45, 104, "HEP Protective-earth bar junction")
    circle(37, 174, "PEN split junction")
    text(35, 177, "PEN", "PEN split label", size=1.8, align="right")
    text(53, 177, "N", "Neutral bar label", size=1.8)
    text(53, 107, "PE", "Protective-earth bar label", size=1.8)
    line(4, 70, width-1, 70, "Distribution-board enclosure boundary", style="dash-dot", thickness=.13)

    for group, entries in groupby(enumerate(circuits), key=lambda item: item[1].group):
        entries = tuple(entries)
        left, right = (first_x+entries[i][0]*pitch for i in (0, -1))
        text((left+right)/2, 198, f"{group}  ·  {len(entries)} okruhů",
             f"{group} Circuit group heading", size=2.4)
        line(left-pitch*.45, 193, right+pitch*.45, 193, f"{group} Heading underline", thickness=.13)

    for index, circuit in enumerate(circuits, 1):
        x = first_x+(index-1)*pitch
        identifier, cable_id = f"FA{index:02}", f"WL{index:02}"
        three_phase = circuit.kind in ("three_phase", "three_phase_appliance")
        two_phase = circuit.kind == "two_phase_appliance"
        # A standard 3P+N device supplies L1/L2; the third phase core is spare.
        poles = "3P+N" if three_phase or two_phase else "1P+N"
        line(x, 180, x, 167, f"{identifier} Phase supply")
        circle(x, 180, f"{identifier} Supply junction")
        line(x-1.5, 174, x-1.5, 167, f"{identifier} Neutral supply before RCD", thickness=.13)
        circle(x-1.5, 174, f"{identifier} Neutral supply junction", radius=.5)
        rectangle(x-2.7, 150, x+.8, 167, f"{identifier} Residual-current device")
        # Phase and neutral contacts are mechanically linked inside the device.
        for dx, conductor in ((0, "L"), (-1.5, "N")):
            line(x+dx, 167, x+dx, 164, f"{identifier} {conductor} RCD input")
            line(x+dx, 157, x+dx-.6, 163, f"{identifier} {conductor} RCD contact")
            line(x+dx, 157, x+dx, 150, f"{identifier} {conductor} RCD output")
        line(x-1.8, 160, x-.3, 160, f"{identifier} RCD contact linkage", style="dashed", thickness=.10)
        text(x-.8, 152.5, "Δ", f"{identifier} Differential release", size=1.5)
        if circuit.separate_rcd:
            # Dedicated type-B RCCB, followed by the heat-pump overcurrent breaker.
            text(x+2, 166, f"FI{index:02}\n40 A / {'4P' if three_phase else '2P'}\nB / {circuit.rcd_ma} mA",
                 f"{identifier} Separate RCD specification", size=1.65, align="left")
            line(x, 150, x, 143, f"{identifier} Breaker input")
            line(x, 136, x-.8, 142, f"{identifier} Breaker contact")
            line(x, 136, x, 94, f"{identifier} Breaker output")
            rectangle(x-1.6, 134, x+.8, 144, f"{identifier} Overcurrent breaker")
            text(x+2, 139, f"{identifier}\n{circuit.protection} / {'3P' if three_phase else '1P'}\n{circuit.phase}",
                 f"{identifier} Protection specification", size=1.7, align="left")
        else:
            line(x, 150, x, 94, f"{identifier} RCBO phase output")
            text(x+2, 163, f"{identifier}\n{circuit.protection} {poles}\n{circuit.rcd_type} / {circuit.rcd_ma} mA\n{circuit.phase}",
                 f"{identifier} Protection specification", size=1.7, align="left")
        line(x-1.5, 150, x-1.5, 98, f"{identifier} Neutral after own RCD", thickness=.13)
        line(x-1.5, 98, x, 98, f"{identifier} Neutral into outgoing cable", thickness=.13)
        line(x, 98, x+2.4, 104, f"{identifier} PE cable conductor", thickness=.13)
        circle(x+2.4, 104, f"{identifier} PE terminal", radius=.5)
        cable_box(x, str(index), cable_id, circuit.cable)
        line(x, 80, x, 24, f"{identifier} Outgoing cable")
        if circuit.kind == "light":
            line(x, 24, x, 22, f"{identifier} Light connection")
            drawing.add_light_symbol(point(x, 20), radius=.002, color="black", line_width=.18,
                                    name=f"rozvadec {identifier} Light load")
        elif circuit.kind in ("socket", "three_phase"):
            drawing.add_socket_symbol(point(x, 24), "down", branch_length=.002,
                                     radius=.002, color="black", line_width=.18,
                                     name=f"rozvadec {identifier} Socket load")
            if circuit.kind == "three_phase":
                text(x, 15, "3~", f"{identifier} Three-phase load", size=1.8)
        else:
            rectangle(x-3.5, 18, x+3.5, 24, f"{identifier} Equipment load")
            text(x, 21, "FCU" if circuit.kind == "fan_coil" else "2~" if two_phase else "400 V" if three_phase else "230 V",
                 f"{identifier} Equipment symbol label", size=1.8)
        purpose = {"light": "Světla", "socket": "Zásuvky", "three_phase": "3f přívod",
                   "fan_coil": "Fancoily", "appliance": "Pevný přívod",
                   "three_phase_appliance": "3f pevný přívod",
                   "two_phase_appliance": "2f pevný přívod"}[circuit.kind]
        description_lines = wrap(circuit.description, width=13)
        for row in range(1, len(description_lines)):
            # Bonsai treats leading '+' as a bullet; keep 'pokoj + KK' together.
            if description_lines[row].startswith("+ "):
                previous, separator, word = description_lines[row-1].rpartition(" ")
                if separator:
                    description_lines[row-1] = previous
                    description_lines[row] = f"{word} {description_lines[row]}"
        lines = [purpose, *description_lines]
        if circuit.room:
            lines.append(circuit.room)
        for row, value in enumerate(lines):
            text(x, 9-row*3.1, value, f"{identifier} Circuit description {row+1}", size=2)

    for row, note in enumerate((
        "QM01: hlavní vypínač. Vývody mají vlastní jističochrániče (RCBO), 30 mA; venkovní TČ má oddělený jistič a chránič dle vývodu.",
        "Venkovní TČ: jistič C20/1P + chránič 40 A/2P, typ B, 30 mA. Bez společného předřazeného chrániče typu A/AC.",
        "N každého vývodu prochází vlastním chráničem; za chrániči se N nespojují. PE se nespíná. Deska a trouba mají samostatné obvody.",
        "Jističe a RCBO: Icn ≥ 10 kA. Cu vodiče. Při provádění ověřit délky, uložení, úbytky napětí a vypínací podmínky. Rezerva rozvaděče min. 25 %.",
        "Navrženo 3×32 A dle zprávy ELE 2.3.1. RD: InA ≥ 40 A, hlavní přípojnice/bloky ≥ 63 A. QM01 63 A. Ověřit i RE.",
    )):
        text(2, -20-row*4.5, note, f"Design note {row+1}", size=1.9, align="left")
    return drawing
