"""Generate the editable IS01 installation section: python cov_section.py."""

from html import escape
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import cov_design as design
from drawing_title_block import load_title_block, title_block_svg
from pdf_utils import save_drawing_svg
from project_documents import COV_FOLDER, PROJECT_DIR, WORK_DIR
from roof_frame_3d import HouseInputs

ROOT = Path(__file__).resolve().parent
NAME = "IS01-D.2-01. Příčný řez osazením ČOV"
PDF = ROOT / PROJECT_DIR / COV_FOLDER / f"{NAME}.pdf"
SVG = ROOT / WORK_DIR / "cov_section.svg"


def section_levels():
    house = HouseInputs(str(ROOT / "house2.py"))
    connection = design.connection_geometry(house)
    datum = house.get("GROUND_FINISHED_FLOOR_ELEVATION")
    origin = datum - house.get("GROUND_FLOOR_THICKNESS")
    basement = origin + house.get("BASEMENT_FLOOR_START") + house.get("BASEMENT_FLOOR_THICKNESS")
    footing_bottom = (origin+house.get('FOUNDATION_FOOTING_BOTTOM_Z')
                      -house.get('FOUNDATION_STREET_STEP_DROP'))
    pipe_house = footing_bottom-design.PIPE_CLEARANCE_BELOW_FOOTING-design.PIPE_OUTSIDE_DIAMETER
    inlet = pipe_house - connection['inlet_length'] * design.INLET_SLOPE
    bottom = inlet - design.INLET_HEIGHT
    return dict(datum=datum, basement=basement, origin=origin,
                ceiling=origin + house.get("BASEMENT_WALL_TOP_Z"),
                plate_top=origin + house.get("BASEMENT_FLOOR_START"),
                plate_bottom=origin + house.get("BASEMENT_SLAB_BOTTOM_Z"),
                footing_bottom=footing_bottom,
                footing_height=house.get("FOUNDATION_FOOTING_HEIGHT"),
                house_invert=pipe_house, inlet=inlet, inlet_length=connection['inlet_length'],
                house_pipe_cover=design.PRELIMINARY_GRADE-pipe_house-design.PIPE_OUTSIDE_DIAMETER,
                outlet=bottom + design.OUTLET_HEIGHT, bottom=bottom,
                top=bottom + design.BODY_HEIGHT,
                access_height=design.PRELIMINARY_GRADE-bottom-design.BODY_HEIGHT,
                base_bottom=bottom-design.BASE_THICKNESS,
                grade=design.PRELIMINARY_GRADE)


def render():
    v = section_levels()
    if not (v["house_invert"] > v["inlet"] > v["outlet"]):
        raise ValueError("The preliminary gravity connections must fall toward the outlet")
    if not v["top"] < v["grade"] or v["grade"]-v["bottom"] > 5:
        raise ValueError("The access shaft or manufacturer installation depth is invalid")
    y = lambda z: 134 - (z-v["grade"])*20
    centre, face = 55, 55 + design.CENTRE_FROM_STREET_FACADE*20
    left, right = centre-design.DIAMETER*10, centre+design.DIAMETER*10
    outer_left, outer_right = left-design.WORKING_CLEARANCE*20, right+design.WORKING_CLEARANCE*20
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">',
             '<defs><pattern id="soil" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M0 5L5 0" stroke="#aaa" stroke-width=".15"/></pattern>',
             '<pattern id="concrete" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 4L4 0" stroke="#777" stroke-width=".15"/><circle cx="1" cy="1" r=".18"/></pattern>',
             '<marker id="flow" markerWidth="4" markerHeight="4" refX="3" refY="2" orient="auto"><path d="M0 0L4 2L0 4Z" fill="#8b4513"/></marker></defs>',
             '<rect width="210" height="297" fill="white"/>',
             '<g font-family="DejaVu Sans,sans-serif" fill="black" stroke="black" stroke-width=".25">']

    def line(x1, y1, x2, y2, extra=""):
        parts.append(f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" fill="none" {extra}/>')

    def text(x, yy, value, size=2.5, anchor="start", extra=""):
        parts.append(f'<text x="{x:g}" y="{yy:g}" font-size="{size:g}" text-anchor="{anchor}" stroke="none" {extra}>{escape(value)}</text>')

    def rect(x, yy, w, h, fill="white", extra=""):
        parts.append(f'<rect x="{x:g}" y="{yy:g}" width="{w:g}" height="{h:g}" fill="{fill}" {extra}/>')

    def hdim(x1, x2, yy, witness, label):
        for x in (x1, x2):
            line(x, witness, x, yy+1.5, 'stroke-width=".12"')
            line(x-1, yy+1, x+1, yy-1)
        line(x1, yy, x2, yy, 'stroke-width=".13"')
        text((x1+x2)/2, yy-1.6, label, 2.4, "middle")

    def vdim(x, z1, z2, witness, label):
        a, b = y(z1), y(z2)
        for yy in (a, b):
            line(witness, yy, x+1.3, yy, 'stroke-width=".12"')
            line(x-1, yy+1, x+1, yy-1)
        line(x, a, x, b, 'stroke-width=".13"')
        text(x-1.5, (a+b)/2, label, 2.4, "middle", f'transform="rotate(-90 {x-1.5:g} {(a+b)/2:g})"')

    def level(x, z, label, direction=1):
        yy = y(z)
        line(x, yy, x+direction*15, yy, 'stroke-width=".15"')
        parts.append(f'<path d="M{x:g} {yy:g}l{direction*1.6:g} -2.5h{-direction*3.2:g}Z" fill="white"/>')
        text(x+direction*2, yy-3.5, label, 2.35, "start" if direction>0 else "end")

    text(10, 14, "PŘÍČNÝ ŘEZ OSAZENÍM ČOV", 4.2, extra='font-weight="bold"')
    text(10, 21, "IS01 – domovní čistírna odpadních vod   |   1:50", 2.8)
    text(10, 27, "Výšky v m Bpv, délkové kóty v mm.", 2.4)

    # Cut soil, excavation and level paved forecourt.
    rect(10, y(v["grade"]), 121, y(v["base_bottom"])-y(v["grade"])+4, "url(#soil)", 'stroke="none"')
    rect(outer_left, y(v["grade"]), outer_right-outer_left, y(v["base_bottom"])-y(v["grade"]), "#fafafa", 'stroke-dasharray="2 1"')
    line(10, y(v["grade"]), face, y(v["grade"]), 'stroke-width=".6"')
    text(12, y(v["grade"])-4, f'Zpevněná plocha – ÚT {v["grade"]:.3f}'.replace(".", ","), 2.35)

    # Tank double casing, concrete infill and accessible prefabricated neck.
    rect(left-3, y(v["bottom"]), right-left+6, design.BASE_THICKNESS*20, "url(#concrete)")
    rect(left, y(v["top"]), right-left, design.BODY_HEIGHT*20, "url(#concrete)", 'stroke-width=".45"')
    rect(left+3.1, y(v["top"])+3, right-left-6.2, design.BODY_HEIGHT*20-6.1)
    rect(centre-8, y(v["grade"]), 16, y(v["top"])-y(v["grade"]), "url(#concrete)")
    rect(centre-6, y(v["grade"]), 12, y(v["top"])-y(v["grade"])+3)
    line(centre-9, y(v["grade"]), centre+9, y(v["grade"]), 'stroke-width=".9"')
    # Only a schematic process partition; these are not fabrication details.
    line(centre+2, y(v["top"])+6, centre+2, y(v["bottom"])-3)
    line(left+3.1, y(v["outlet"])+3, right-3.1, y(v["outlet"])+3, 'stroke="#4c8eb5" stroke-width=".15"')
    text(centre, 105, design.VARIANT, 3, "middle", 'font-weight="bold"')
    line(centre, 107, centre, y(v["grade"])-2, 'stroke-width=".15"')
    text(12, 115, "Pochozí poklop bez pojezdu vozidel", 2.25)
    text(12, 120, "Přístupová šachta – systémové provedení", 2.1)

    # House context: actual basement front wall, floor levels and lowered footing.
    wall_centre = face + (.21+.12)*20
    wall_outer, wall_inner = wall_centre-3, wall_centre+3
    rect(wall_outer, y(v["ceiling"]), 6, y(v["plate_top"])-y(v["ceiling"]), "url(#concrete)", 'stroke-width=".45"')
    rect(wall_outer-2.2, y(v["ceiling"]), 2.2, y(v["footing_bottom"]+v["footing_height"])-y(v["ceiling"]), "#eef3e7")
    rect(wall_inner, y(v["plate_top"]), 195-wall_inner, y(v["plate_bottom"])-y(v["plate_top"]), "url(#concrete)")
    rect(wall_inner, y(v["basement"]), 195-wall_inner, y(v["plate_top"])-y(v["basement"]), "#eee")
    foot_top = v["footing_bottom"]+v["footing_height"]
    rect(wall_outer, y(v["plate_bottom"]), 6, y(foot_top)-y(v["plate_bottom"]), "url(#concrete)")
    rect(wall_centre-8, y(foot_top), 16, v["footing_height"]*20, "url(#concrete)", 'stroke-width=".45"')
    # Protected crossing below the footing; the foundation itself stays whole.
    sleeve_top = y(v["house_invert"]+design.PIPE_OUTSIDE_DIAMETER/2+design.FOOTING_SLEEVE_DIAMETER/2)
    sleeve_height = design.FOOTING_SLEEVE_DIAMETER*20
    rect(wall_centre-8.5, sleeve_top-1, 17, sleeve_height+2, "url(#concrete)")
    rect(wall_centre-8.1, sleeve_top, 16.2, sleeve_height, "white", 'stroke="none"')
    for yy in (sleeve_top, sleeve_top+sleeve_height):
        line(wall_centre-8, yy, wall_centre+8, yy, 'stroke-width=".2"')
    text(146, 177, "Chránička Ø250", 2.3)
    text(146, 181, "ŽB ochrana pod pasem", 2.1)
    line(146, 173, wall_centre+3, sleeve_top+sleeve_height, 'stroke-width=".15"')
    rect(wall_outer, y(v["datum"]), 195-wall_outer, y(v["ceiling"])-y(v["datum"]), "url(#concrete)")
    rect(face+4.2, 48, 4.8, y(v["datum"])-48, "#eee")
    rect(face, 48, 4.2, y(v["datum"])-48, "#f6f6ec")
    line(face-1, 49, face+11, 47, 'stroke-width=".4"')
    text(172, 58, "SO01 – RD", 3, "middle", 'font-weight="bold"')
    text(172, 66, "část uliční stěny", 2.4, "middle")
    text(173, 108, "SUTERÉN", 3, "middle")
    level(174, v["datum"], f'±0,000 / {v["datum"]:.3f}'.replace(".", ","))
    level(174, v["basement"], f'{v["basement"]-v["datum"]:+.3f} / {v["basement"]:.3f}'.replace(".", ","))
    # Sewer and vent. Pipe lengths beyond the wall/outlet are contextual only.
    pipe_colour = 'stroke="#8b4513" stroke-width=".55"'
    for dz in (0, .16):
        line(right, y(v["inlet"]+dz), face, y(v["house_invert"]+dz), pipe_colour)
        line(12, y(v["outlet"]+dz), left, y(v["outlet"]+dz), pipe_colour)
    line(112, y(v["house_invert"]+.08), 91, y(v["inlet"]+.08), 'stroke="#8b4513" marker-end="url(#flow)"')
    line(35, y(v["outlet"]+.08), 20, y(v["outlet"]+.08), 'stroke="#8b4513" marker-end="url(#flow)"')
    text(88, y(v["house_invert"]+design.PIPE_OUTSIDE_DIAMETER)-5,
         f"PVC-U DN/OD 160; {design.INLET_SLOPE*100:g} %", 2.35, "middle")
    text(14, y(v["outlet"])+10, "Odtok do přípojky", 2.3)
    # Enlarge above the basement floor; show DN/OD 160 continuously through
    # the slab and around the bend, joining both external pipe outlines.
    transition_top = y(v["basement"]+.25)
    transition_bottom = transition_top+2
    bend_y = y(v["house_invert"]+.08)-4
    parts.append(f'<g id="house-drain" fill="none" {pipe_colour}>')
    for sign in (-1, 1):
        parts.append(f'<path d="M{157+sign*1.1:g} 36V{transition_top:g}'
                     f'L{157+sign*1.6:g} {transition_bottom:g}V{bend_y:g}"/>')
    for dz, x in ((.16, 155.4), (0, 158.6)):
        yy = y(v["house_invert"]+dz)
        parts.append(f'<path d="M{face:g} {yy:g}H153Q{x:g} {yy:g} {x:g} {bend_y:g}"/>')
    parts.append('</g>')
    text(163, 120, "DN/OD 160", 2.5)
    text(163, 124, "rozšíření nad podlahou", 2.1)
    line(162, 125, 158.6, transition_bottom, 'stroke-width=".15"')
    parts.append('<path d="M154 39L157 34L160 39Z" fill="white" stroke="#8b4513"/>')
    text(161, 36, "Odvětrání nad střechu", 2.25)
    for x, z, label in ((right, v["inlet"], f'Přítok {v["inlet"]:.3f}'),
                        (left, v["outlet"], f'Odtok {v["outlet"]:.3f}')):
        text(103 if x==right else 12, 183 if x==right else y(v["outlet"])+6,
             label.replace(".", ","), 2.15)

    hdim(left, right, 207, y(v["bottom"]), "Ø 1510")
    hdim(right, face, 207, y(v["grade"])+2, f'{design.STREET_CLEARANCE*1000:.0f}')
    hdim(outer_left, left, 216, y(v["base_bottom"]), "600")
    hdim(right, outer_right, 216, y(v["base_bottom"]), "600")
    vdim(90, v["top"], v["bottom"], right, "1670")
    vdim(99, v["bottom"], v["base_bottom"], right+3, "150")
    vdim(23, v["grade"], v["top"], centre-8, f'{v["access_height"]*1000:.0f}')
    vdim(116, v["grade"], v["house_invert"]+design.PIPE_OUTSIDE_DIAMETER, face,
         f'{v["house_pipe_cover"]*1000:.0f}')
    text(104, 198, f'Dno nádrže {v["bottom"]:.3f}'.replace(".", ","), 2.3)
    text(104, 203, f'Spára desky {v["base_bottom"]:.3f}'.replace(".", ","), 2.3)
    text(10, 226, "POZNÁMKY", 2.7, extra='font-weight="bold"')
    notes = [
        "• Výškové řešení viz podélný profil IS01-D.2-02.",
        "• Dvouplášťová nádrž K/PB s betonovou výplní.",
        "• Základová deska ŽB 150 mm, rovinnost ±5 mm.",
        "• Pochozí poklop; pojezd přes poklop je vyloučen.",
        "• Provedení K/PB pro osazení bez vztlaku podzemní vody.",
        "• Nástavec a uložení poklopu dle výrobce.",
        f'• Přítok promítnutý; délka v půdorysu {v["inlet_length"]:.3f} m.'.replace('.', ',', 1),
        "• Domovní stoupačka ukazuje princip odvětrání;",
        "   její poloha v řezu není skutečnou trasou ZTI.",
        "• Před výkopem vytyčit a chránit stávající sítě.",
        f'• Potrubí pod pasem; krytí u domu {v["house_pipe_cover"]*1000:.0f} mm.',
        "• Prostup v chráničce s ŽB ochranou; zatížení",
        "   základů se přenese mimo kanalizační potrubí.",
        f'±0,000 = {v["datum"]:.3f} m Bpv.'.replace(".", ",", 1),
    ]
    for i, note in enumerate(notes):
        text(10, 232+i*4, note, 2.25)
    parts.append('</g>')
    settings = load_title_block(SVG)
    settings["responsible_designer"] = ""
    parts.append(title_block_svg(settings, filename=f"{NAME}.pdf", scale="1:50", paper="A4", x=120, y=228))
    parts.append('<metadata>'+escape(json.dumps(dict(variant=design.VARIANT, levels=v,
                         scale=50, stage='permit design'), ensure_ascii=False))+'</metadata></svg>')
    SVG.parent.mkdir(parents=True, exist_ok=True)
    SVG.write_text("\n".join(parts), encoding="utf-8")
    PDF.parent.mkdir(parents=True, exist_ok=True)
    published = save_drawing_svg(SVG, PDF)
    with TemporaryDirectory(prefix=".cov-pdf-", dir=PDF.parent) as temp:
        output = Path(temp)/PDF.name
        subprocess.run(["inkscape", str(published), f"--export-filename={output}",
                        "--export-type=pdf", "--export-area-page", "--batch-process"], check=True)
        output.replace(PDF)
    print(PDF)
    print(json.dumps(v, indent=2))


if __name__ == "__main__":
    render()
