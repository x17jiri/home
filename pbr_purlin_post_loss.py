"""Protected, continuous House 2 purlins after loss of every timber post.

Run with .venv-roof3d/bin/python pbr_purlin_post_loss.py. Does not execute
house2.py, alter the IFC, or change the ordinary roof simulator defaults.
This verifies the purlin members, conditional on protection and masonry
bearings; it is not a classification of the complete roof or its connections.
"""
from dataclasses import asdict, replace
from itertools import product
from pathlib import Path
import hashlib
import json
import math

from materials import resolve_timber_grade
from roof_frame_3d import maximum_chord_departure
from roof_frame_3d_house2 import (
    House2Inputs, Layout, Settings, build_roof_model, solve_roof_model, support_rows,
)

ROOT = Path(__file__).resolve().parent
KFI = 1.25
E005_MPA = 6700.  # C22, EN 338:2016; Swedish Wood vol. 2 (2022), table 3.3.


def without_posts(layout):
    """Remove the complete post/saddle/brace load path, including fake restraints."""
    beams = [b for b in layout.beams if b.category not in {"post", "saddle", "brace"}]
    pins = [p for p in layout.pins if not p.name.startswith(
        ("saddle_post_", "purlin_saddle_", "purlin_post_", "BRACE"))]
    chords = {b.name: layout.chords[b.name] for b in beams if b.name in layout.chords}
    for beam in beams:
        if beam.category == "purlin":
            chords[beam.name] = tuple(sorted(point[1] for label, point in
                (*layout.gables, *layout.walls) if label == beam.name))
    return replace(layout, beams=beams, pins=pins, bases=[], saddle_contacts=[],
                   chords=chords, purlin_joints=[])


def member_check(beam, row):
    """Conservative envelopes: no favourable biaxial/shape/system factors."""
    grade = resolve_timber_grade(beam.timber.material)
    if grade.name != "C22":
        raise ValueError("Update the characteristic stiffness before changing C22")
    b, h = beam.timber.width, beam.timber.height
    area = b*h
    # PyNite local y is section height: Mz is strong-axis bending.
    strong = row["Mz_abs_kNm"]*1000/(b*h*h/6)/1e6
    weak = row["My_abs_kNm"]*1000/(h*b*b/6)/1e6
    fm, fc, fv = (KFI*grade.bending_strength_mpa,
                  KFI*grade.compression_parallel_mpa, KFI*grade.shear_strength_mpa)
    efi = KFI*E005_MPA
    # No credit for intermediate lateral restraints. Full member length,
    # including overhangs, plus the destabilising top-edge load allowance.
    leff = beam.length+2*h
    critical = .78*b*b*efi/(h*leff)
    slender = math.sqrt(fm/critical)
    kcrit = (1. if slender <= .75 else 1.56-.75*slender if slender <= 1.4
             else 1/slender**2)
    # Conservatively treat the largest absolute axial force as compression.
    axial = max(abs(row["axial_min_kN"]), abs(row["axial_max_kN"]))*1000/area/1e6
    radii = (b/math.sqrt(12), h/math.sqrt(12))
    kc = []
    for radius in radii:
        lam = beam.length/radius/math.pi*math.sqrt(fc/efi)
        k = .5*(1+.2*(lam-.3)+lam*lam)
        kc.append(1. if lam <= .3 else 1/(k+math.sqrt(k*k-lam*lam)))
    bending = axial/(min(kc)*fc)+strong/(kcrit*fm)+weak/fm
    # kcr=.67; sum the two shear envelopes and torsional stress linearly.
    # 0.20*b²*h is below the Saint-Venant torsional section modulus for
    # rectangles b<=h; no kshape enhancement is taken.
    tau_v = 1.5*(row["shear_y_abs_kN"]+row["shear_z_abs_kN"])*1000/(.67*area)/1e6
    tau_t = row["torsion_abs_kNm"]*1000/(.20*b*b*h)/1e6
    if b > h:
        raise ValueError("Torsion bound assumes section width <= height")
    return dict(strong_bending_mpa=strong, weak_bending_mpa=weak,
                fire_bending_strength_mpa=fm, strong_bending_resistance_knm=fm*1e6*b*h*h/6/1000,
                lateral_unrestrained_length_m=beam.length, kcrit=kcrit,
                compression_buckling_factor=min(kc), bending_axial_utilisation=bending,
                shear_mpa=tau_v, torsion_mpa=tau_t,
                shear_torsion_utilisation=(tau_v+tau_t)/fv,
                member_strength_pass=bool(max(bending, (tau_v+tau_t)/fv) <= 1))


def calculate_case(horizontal_stiffness):
    source = ROOT/"house2.py"
    inputs = House2Inputs(source)
    original = Layout.from_house(source, saddles=True, rafter_connectors=False)
    layout = without_posts(original)
    settings = Settings(roof_mass_outside_supports_factor=1., rafter_connectors=False,
                        saddles=False, horizontal_stiffness_kn_mm=horizontal_stiffness)
    roof = build_roof_model(layout, settings)
    # Add four independent snow patches, permitting longitudinal as well as
    # east/west asymmetry. The original cases remain only as unused load data.
    by_name = {b.name: b for b in layout.beams}
    wall_y = inputs.get("PURLIN_BEARING_WALL_Y")
    patches = ("STREET_E", "STREET_W", "GARDEN_E", "GARDEN_W")
    for name, case, q, a, end in tuple(roof.loads):
        if case not in {"S_E", "S_W"}:
            continue
        zone = "STREET" if by_name[name].start[1] < wall_y else "GARDEN"
        patch = "S_"+zone+"_"+case[-1]
        roof.model.add_member_dist_load(name, "FZ", q, q, a, end, case=patch)
        roof.loads.append((name, patch, q, a, end))
    roof.model.load_combos.clear()
    for mask in product((0, 1), repeat=4):
        name = "FI_"+"".join(map(str, mask))
        roof.model.add_load_combo(name, {"G": 1., **{
            "S_"+patch: .2*bit for patch, bit in zip(patches, mask)}})
    # Additional robustness checks, not the fire design snow factors.
    for name, mask in (("FULL_all", (1,1,1,1)), ("FULL_street", (1,1,0,0)),
                       ("FULL_garden", (0,0,1,1)), ("FULL_east", (1,0,1,0)),
                       ("FULL_west", (0,1,0,1))):
        roof.model.add_load_combo(name, {"G": 1., **{
            "S_"+patch: bit for patch, bit in zip(patches, mask)}})
    # No saddle stiffness, but retain their complete original dead weight as
    # hanging loads at the former posts. These nodes already exist at the
    # actual transverse connector rows; no artificial support is introduced.
    for saddle in (b for b in original.beams if b.category == "saddle"):
        purlin = by_name["P"+saddle.name[5:].split(".")[0]]
        xyz = (purlin.start[0], (saddle.start[1]+saddle.end[1])/2, purlin.start[2])
        node = next(name for name, n in roof.model.nodes.items()
                    if max(abs(x-y) for x, y in zip((n.X, n.Y, n.Z), xyz)) < 1e-8)
        weight = saddle.length*saddle.timber.width*saddle.timber.height*settings.timber_density*settings.gravity
        roof.model.add_node_load(node, "FZ", -weight, case="G")
        roof.nodal_loads.append((node, "G", (0, 0, -weight)))
    # Protected, uncharred C22. Lower-percentile stiffness for the fire case;
    # G05=2/3 Gmean (EN 338), multiplied by kfi. No creep during the fire.
    for name, material in roof.model.materials.items():
        if name != "JOINT":
            material.E = KFI*E005_MPA*1e6
            material.G *= KFI*2/3
    residuals = solve_roof_model(roof)
    rows = []
    for beam in (b for b in layout.beams if b.category == "purlin"):
        member = roof.model.members[beam.name]
        for combo in roof.model.load_combos:
            row = dict(member=beam.name, combination=combo,
                axial_min_kN=member.min_axial(combo)/1000, axial_max_kN=member.max_axial(combo)/1000,
                My_abs_kNm=max(abs(member.min_moment("My", combo)), abs(member.max_moment("My", combo)))/1000,
                Mz_abs_kNm=max(abs(member.min_moment("Mz", combo)), abs(member.max_moment("Mz", combo)))/1000,
                shear_y_abs_kN=max(abs(member.min_shear("Fy", combo)), abs(member.max_shear("Fy", combo)))/1000,
                shear_z_abs_kN=max(abs(member.min_shear("Fz", combo)), abs(member.max_shear("Fz", combo)))/1000,
                torsion_abs_kNm=max(abs(member.min_torque(combo)), abs(member.max_torque(combo)))/1000)
            row.update(member_check(beam, row))
            spans = []
            references = layout.chords[beam.name]
            for a, end in zip(references, references[1:]):
                delta, at = maximum_chord_departure(member, combo, a-beam.start[1], end-beam.start[1])
                spans.append(dict(span_m=end-a, departure_mm=delta*1000,
                                  at_y_m=at+beam.start[1], L300_mm=(end-a)/300*1000))
            row["spans"] = spans
            rows.append(row)
    supports = [r for r in support_rows(roof) if r["kind"] != "wall_plate_seat"]
    fire = [r for r in rows if r["combination"].startswith("FI_")]
    full = [r for r in rows if r["combination"].startswith("FULL_")]
    return dict(settings=asdict(settings), rows=rows, supports=supports,
                max_equilibrium_residual=max(residuals.values()),
                max_fire_bending_utilisation=max(r["bending_axial_utilisation"] for r in fire),
                max_fire_shear_torsion_utilisation=max(r["shear_torsion_utilisation"] for r in fire),
                max_fire_deflection_mm=max(s["departure_mm"] for r in fire for s in r["spans"]),
                max_full_snow_utilisation=max(max(r["bending_axial_utilisation"],r["shear_torsion_utilisation"]) for r in full),
                protected_purlin_members_pass=all(r["member_strength_pass"] for r in fire))


def calculate():
    source = ROOT/"house2.py"
    result = dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        protected_purlins=True, charring_deduction_mm=0., kfi=KFI, gamma_m_fi=1.,
        kmod_fi=1., E005_mpa=E005_MPA, fire_snow_factor=.2,
        snow_patch_order=["street east", "street west", "garden east", "garden west"],
        scope="Protected purlin members after complete post/saddle stiffness loss; continuous over masonry bearings.",
        limitations=["Protection and post-penetration/suspension details are assumed effective for 15 minutes.",
                     "Gable and internal masonry/lintel bearings and their roll restraint are assumed retained.",
                     "No verification of lintel/masonry, fasteners, notches, dynamic post loss or the whole roof classification."],
        cases={name: calculate_case(value) for name, value in (("sliding_plates", 0.), ("fixed_plates", None))})
    result["protected_purlin_members_pass"] = all(c["protected_purlin_members_pass"] for c in result["cases"].values())
    return result


if __name__ == "__main__":
    result = calculate()
    path = ROOT/"build/house2/pbr_purlin_post_loss.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n")
    print(path)
    for name, case in result["cases"].items():
        print(name, {k: case[k] for k in ("max_fire_bending_utilisation",
            "max_fire_shear_torsion_utilisation", "max_fire_deflection_mm", "max_full_snow_utilisation",
            "protected_purlin_members_pass", "max_equilibrium_residual")})
