"""HEB section geometry, in metres (nominal sizes supplied in millimetres).

Source: ArcelorMittal Orange Book, HE B section dimensions.
https://orangebook.arcelormittal.com/node/16
"""

from dataclasses import dataclass
from math import isfinite
import re


@dataclass(frozen=True)
class HEBSection:
    nominal: int
    height: float
    width: float
    web: float
    flange: float
    radius: float

    @property
    def name(self):
        return f"HEB{self.nominal}"


# Nominal: (overall depth, flange width, web, flange, root radius), all in mm.
_HEB_MM = {
    100: (100, 100, 6, 10, 12),
    120: (120, 120, 6.5, 11, 12),
    140: (140, 140, 7, 12, 12),
    160: (160, 160, 8, 13, 15),
    180: (180, 180, 8.5, 14, 15),
    200: (200, 200, 9, 15, 18),
    220: (220, 220, 9.5, 16, 18),
    240: (240, 240, 10, 17, 21),
    260: (260, 260, 10, 17.5, 24),
    280: (280, 280, 10.5, 18, 24),
    300: (300, 300, 11, 19, 27),
    320: (320, 300, 11.5, 20.5, 27),
    340: (340, 300, 12, 21.5, 27),
    360: (360, 300, 12.5, 22.5, 27),
    400: (400, 300, 13.5, 24, 27),
    450: (450, 300, 14, 26, 27),
    500: (500, 300, 14.5, 28, 27),
    550: (550, 300, 15, 29, 27),
    600: (600, 300, 15.5, 30, 27),
    650: (650, 300, 16, 31, 27),
    700: (700, 300, 17, 32, 27),
    800: (800, 300, 17.5, 33, 30),
    900: (900, 300, 18.5, 35, 30),
    1000: (1000, 300, 19, 36, 30),
}
HEB_SECTIONS = {size: HEBSection(size, *(value/1000 for value in dimensions))
                for size, dimensions in _HEB_MM.items()}

# Manufacturer's HE B tables (Stahlwerk Thüringen, SWT-HE-Details.pdf).
# Mass kg/m, area cm², moments cm⁴/cm³; warping constant in 10⁹ mm⁶.
HEB_DESIGN_PROPERTIES = {
    100: dict(mass=20.4, A_cm2=26.0, Iy_cm4=449.5, Wel_cm3=89.91, Av_cm2=9.04,
              Iz_cm4=167.3, It_cm4=9.25, Iw_1e9mm6=3.38),
    120: dict(mass=26.7, A_cm2=34.0, Iy_cm4=864.4, Wel_cm3=144.1, Av_cm2=10.96,
              Iz_cm4=317.5, It_cm4=13.84, Iw_1e9mm6=9.41),
    140: dict(mass=33.7, A_cm2=43.0, Iy_cm4=1509., Wel_cm3=215.6, Av_cm2=13.08,
              Iz_cm4=549.7, It_cm4=20.06, Iw_1e9mm6=22.48),
    160: dict(mass=42.6, A_cm2=54.3, Iy_cm4=2492., Wel_cm3=311.5, Av_cm2=17.59,
              Iz_cm4=889.2, It_cm4=31.24, Iw_1e9mm6=47.94),
    180: dict(mass=51.2, A_cm2=65.25, Iy_cm4=3831., Wel_cm3=425.6, Av_cm2=20.24,
              Iz_cm4=1362., It_cm4=42.16, Iw_1e9mm6=93.75),
}


def heb_section(value: int | float | str) -> HEBSection:
    """Resolve a nominal size, e.g. 180, 'HEB180' or 'HE 180 B'."""
    if isinstance(value, str):
        match = re.fullmatch(r"(?:HEB\s*(\d+)|HE\s*(\d+)\s*B|(\d+))", value.strip(), re.IGNORECASE)
        if match is None:
            raise ValueError("heb must be a nominal size such as 180 or 'HEB180'")
        size = int(next(group for group in match.groups() if group is not None))
    elif isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("heb must be a nominal size in millimetres or an HEB name")
    elif not isfinite(value) or not float(value).is_integer():
        raise ValueError("heb must be a finite, whole nominal size in millimetres")
    else:
        size = int(value)
    if size not in HEB_SECTIONS:
        raise ValueError(f"unsupported HEB size {size}; choose {', '.join(map(str, HEB_SECTIONS))}")
    return HEB_SECTIONS[size]


def heb_profile(model, section: HEBSection):
    """Create a centred native IFC I-section, including root fillets."""
    return model.create_entity(
        "IfcIShapeProfileDef", ProfileType="AREA", ProfileName=section.name,
        OverallWidth=section.width, OverallDepth=section.height,
        WebThickness=section.web, FlangeThickness=section.flange,
        FilletRadius=section.radius,
    )


def add_heb_concrete_infill(storey, beam, section: HEBSection):
    """Fill only the two channels between a straight HEB's flanges.

    Subtract the actual steel solid, including its root fillets, from its
    rectangular envelope. The bottom/top flanges stay exposed. Concrete is
    insulation rather than a credited composite load-bearing component.
    """
    import ifcopenshell.api.pset
    import ifcopenshell.api.style
    import ifcopenshell.util.element
    import ifcopenshell.util.representation

    model = storey.house.model
    steel_body = ifcopenshell.util.representation.get_representation(
        beam, "Model", "Body", "MODEL_VIEW",
    )
    if len(steel_body.Items) != 1 or not steel_body.Items[0].is_a("IfcExtrudedAreaSolid"):
        raise ValueError("HEB infill requires a straight, unclipped extruded steel beam")
    infill = storey.beam(
        f"Concrete infill - {beam.Name}",
        start=beam.start, end=beam.end, size=(section.width, section.height),
        material="Concrete", color="#c5c7c8", rotation=beam.rotation,
        height_axis=beam.height_axis,
    )
    infill.ObjectType = "HEB_FIRE_INFILL"
    infill.Description = "Betonová výplň mezi pásnicemi HEB pro R30; bez krytí spodní pásnice."
    concrete_body = ifcopenshell.util.representation.get_representation(
        infill, "Model", "Body", "MODEL_VIEW",
    )
    difference = model.create_entity(
        "IfcBooleanResult", Operator="DIFFERENCE",
        FirstOperand=concrete_body.Items[0],
        SecondOperand=ifcopenshell.util.element.copy_deep(model, steel_body.Items[0]),
    )
    concrete_body.Items = (difference,)
    concrete_body.RepresentationType = "CSG"
    ifcopenshell.api.style.assign_representation_styles(
        model, shape_representation=concrete_body,
        styles=[storey.house._surface_style("beam", color="#c5c7c8", transparency=0)],
    )
    common = ifcopenshell.util.element.get_pset(infill, "Pset_BeamCommon")
    ifcopenshell.api.pset.edit_pset(
        model, pset=model.by_id(common["id"]), properties={"LoadBearing": False},
    )
    design = ifcopenshell.api.pset.add_pset(model, product=infill, name="BBIM_HEBInfill")
    ifcopenshell.api.pset.edit_pset(model, pset=design, properties={
        "SteelBeamGlobalId": beam.GlobalId,
        "ProtectionMethod": "Concrete between flanges; EN 1994-1-2:2005, 4.2.2(10), Table 4.3",
        "FireRating": "R30", "ExternalCover": 0.,
    })
    common = ifcopenshell.util.element.get_pset(beam, "Pset_BeamCommon")
    ifcopenshell.api.pset.edit_pset(
        model, pset=model.by_id(common["id"]), properties={"FireRating": "R30"},
    )
    return infill
