"""Minimal helpers for describing a house as an IFC model.

The public API uses metres and a conventional right-handed coordinate system:
X and Y lie in the floor plane and Z points upwards.  A wall's axis follows the
line between its two supplied points, and its construction is positioned
relative to that axis.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from difflib import get_close_matches
from fractions import Fraction
from html import escape
import json
from math import atan2, ceil, cos, degrees, hypot, isclose, isfinite, pi, radians, sin
from math import floor as math_floor
from os import PathLike, environ
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import NamedTemporaryFile, TemporaryDirectory
from textwrap import wrap
from time import monotonic
from typing import Literal, Sequence, TypeAlias

import ifcopenshell
import ifcopenshell.api.aggregate
import ifcopenshell.api.context
import ifcopenshell.api.document
import ifcopenshell.api.drawing
import ifcopenshell.api.feature
import ifcopenshell.api.geometry
import ifcopenshell.api.group
import ifcopenshell.api.material
import ifcopenshell.api.pset
import ifcopenshell.api.project
import ifcopenshell.api.root
import ifcopenshell.api.spatial
import ifcopenshell.api.style
import ifcopenshell.api.type
import ifcopenshell.api.unit
from ifcopenshell.api.geometry.add_window_representation import create_ifc_window_frame_simple
import ifcopenshell.geom
import ifcopenshell.util.element
import ifcopenshell.util.placement
import ifcopenshell.util.representation
import ifcopenshell.util.selector
import ifcopenshell.util.type
from ifcopenshell.util.shape_builder import ShapeBuilder
import numpy as np
from shapely.geometry import Point as ShapelyPoint, Polygon
from shapely.ops import unary_union
from pdf_utils import markdown_to_pdf
from drawing_sheet import DrawingSheet
from drawing_title_block import (
    TITLE_BLOCK_EDGE, TITLE_BLOCK_GAP, TITLE_BLOCK_HEIGHT, TITLE_BLOCK_WIDTH,
    drawing_scale, load_title_block, title_block_svg,
)
from section_outlines import add_section_outlines
from ring_beam_seams import remove_projected_ring_beam_seams
from roof_tile_patterns import add_roof_tile_patterns
from drawing_terrain import add_terrain_overlay
from railings import Railing, RailingPath, create_railing
from steel_profiles import HEBSection, heb_section, heb_profile
from dimension_index import capture_dimension_source, write_dimension_index


__all__ = [
    "AssetCatalog",
    "AssetInfo",
    "Beam",
    "CeilingLayer",
    "Chimney",
    "CutDefinition",
    "Drawing",
    "DrawingSheet",
    "ElektroLineDrawer",
    "FacadeLayer",
    "FloorLayer",
    "Girder",
    "HorizontalFrame",
    "House",
    "markdown_to_pdf",
    "HEXAGON_MARKER_LEADER_REACH",
    "MiakoSlab",
    "MiakoStiffeningRib",
    "Railing",
    "RailingPath",
    "Roof",
    "RoofLayer",
    "RoofOpening",
    "RoofPlane",
    "RoofUValueResult",
    "Stair",
    "Storey",
    "VerticalFrame",
    "Wall",
    "calculate_roof_u_value",
    "elliptic_stairs",
    "generate_plan",
    "offset_plane",
    "plane_height_at",
    "window_area",
]

Number: TypeAlias = int | float
Point: TypeAlias = tuple[Number, Number]
Point3D: TypeAlias = tuple[Number, Number, Number]
DrawingView: TypeAlias = Literal["plan", "elevation"]
WallSide: TypeAlias = Literal["left", "right"]
PlaneCut: TypeAlias = tuple[Point3D, Point3D, Point3D]
WallCut: TypeAlias = PlaneCut
Layer: TypeAlias = tuple[str, Number]
LayerItem: TypeAlias = Layer | Literal["axis"]
DoorOperation: TypeAlias = Literal[
    "SINGLE_SWING_LEFT",
    "SINGLE_SWING_RIGHT",
    "DOUBLE_SWING_RIGHT",
    "DOUBLE_SWING_LEFT",
    "DOUBLE_DOOR_SINGLE_SWING",
    "DOUBLE_DOOR_DOUBLE_SWING",
    "SLIDING_TO_LEFT",
    "SLIDING_TO_RIGHT",
    "DOUBLE_DOOR_SLIDING",
]
WindowPartition: TypeAlias = Literal[
    "SINGLE_PANEL",
    "DOUBLE_PANEL_HORIZONTAL",
    "DOUBLE_PANEL_VERTICAL",
    "TRIPLE_PANEL_BOTTOM",
    "TRIPLE_PANEL_TOP",
    "TRIPLE_PANEL_LEFT",
    "TRIPLE_PANEL_RIGHT",
    "TRIPLE_PANEL_HORIZONTAL",
    "TRIPLE_PANEL_VERTICAL",
]
WindowAlignment: TypeAlias = Literal["axis", "inside"]
FurnitureKind: TypeAlias = Literal[
    "CHAIR",
    "TABLE",
    "DESK",
    "BED",
    "FILECABINET",
    "SHELF",
    "SOFA",
    "USERDEFINED",
    "NOTDEFINED",
]

_DOOR_DIMENSION_WIDTH_OFFSET = 0.12
_DOOR_DIMENSION_HEIGHT_OFFSET = 0.15
_LINTEL_TAG_ALONG_OFFSET = 0.45
_LINTEL_TAG_NORMAL_OFFSET = 0.65
_HEXAGON_MARKER_LEADER_START = 0.1732
HEXAGON_MARKER_LEADER_REACH = 0.6165


@dataclass(frozen=True)
class CutDefinition:
    """One vertical section shared by plan markers and its elevation camera.

    ``start``/``end`` are world XY coordinates in metres. Looking from start
    to end, direction=1 looks left and -1 looks right. The midpoint locates
    the section camera; its vertical centre and sheet size remain drawing
    options. X mirroring is applied normally by House at export time.
    """

    start: Point
    end: Point
    identifier: str
    direction: Number = -1

    def __post_init__(self) -> None:
        start = _point(self.start, "start")
        end = _point(self.end, "end")
        identifier = _name(self.identifier, "identifier")
        if isinstance(self.direction, bool):
            raise TypeError("direction must be -1 or 1")
        direction = _number(self.direction, "direction")
        if direction not in (-1, 1):
            raise ValueError("direction must be -1 or 1")
        if hypot(end[0] - start[0], end[1] - start[1]) <= 1e-9:
            raise ValueError("start and end must be different points")
        object.__setattr__(self, "start", start)
        object.__setattr__(self, "end", end)
        object.__setattr__(self, "identifier", identifier)
        object.__setattr__(self, "direction", int(direction))

    @property
    def center(self) -> tuple[float, float]:
        return ((self.start[0] + self.end[0]) / 2,
                (self.start[1] + self.end[1]) / 2)

    @property
    def view_direction(self) -> tuple[float, float, float]:
        """Unit vector pointing from the camera into the section."""
        dx, dy = self.end[0] - self.start[0], self.end[1] - self.start[1]
        length = hypot(dx, dy)
        return (-self.direction * dy / length, self.direction * dx / length, 0.0)

    def add_symbol(self, drawing: Drawing) -> ifcopenshell.entity_instance:
        """Add this cut's line, arrows and endpoint labels to a plan."""
        return drawing.add_cut_symbol(self.start, self.end, self.identifier,
                                      direction=self.direction)

    def add_drawing(self, house: House, name: str, *, z: Number,
                    radius: Number, **options: object) -> Drawing:
        """Create the section view; other options are those of add_drawing.

        Name, vertical centre, radius, storeys, legends and door display can
        differ from the plan drawings. XY position/view direction cannot:
        both are derived from this cut, keeping its markers and camera aligned.
        """
        x, y = self.center
        return house.add_drawing(name, x=x, y=y, z=z, radius=radius,
                                 view="elevation", direction=self.view_direction,
                                 **options)


@dataclass(frozen=True)
class AssetInfo:
    """A discoverable object type in the configured IFC asset library."""

    alias: str
    type_name: str
    category: str
    ifc_class: str
    ifc_type_class: str


@dataclass(frozen=True)
class RoofUValueResult:
    """Thermal result for a roof with wool interrupted by timber rafters."""

    rafter_fraction: float
    wood_fiberboard_resistance: float
    rafter_wood_resistance: float
    between_rafter_wool_resistance: float
    under_rafter_wool_resistance: float
    installation_space_resistance: float
    rafter_path_resistance: float
    insulated_path_resistance: float
    effective_resistance: float
    u_value: float


@dataclass(frozen=True)
class _FurnitureLabelSpec:
    """World-space data used to create view-specific furniture labels."""

    product: ifcopenshell.entity_instance
    storey: Storey
    name: str
    text: str
    center: tuple[float, float, float]
    local_x: tuple[float, float]
    local_y: tuple[float, float]
    width: float
    depth: float
    height: float


_ASSET_PRIMARY_ALIASES = {
    "Neufert Toilet with Cistern": "toilet_with_cistern",
    "Generic Toilet without Cistern": "toilet_without_cistern",
    "Neufert Extra Small Basin": "basin_extra_small",
    "Neufert Small Basin": "basin_small",
    "Neufert Medium Basin": "basin_medium",
    "Neufert Large Basin": "basin_large",
    "Neufert Small Bathtub": "bathtub_small",
    "Neufert Medium Bathtub": "bathtub_medium",
    "Neufert Large Bathtub": "bathtub_large",
    "Neufert Dishwasher": "dishwasher",
    "Neufert Washing Machine": "washing_machine",
    "Neufert Drier": "dryer",
    "Generic Small Fridge Zone": "fridge_small",
    "Generic Medium Fridge Zone": "fridge_medium",
    "Generic Large Fridge Zone": "fridge_large",
    "Neufert Small Kitchen Bench": "kitchen_bench_small",
    "Neufert Medium Kitchen Bench": "kitchen_bench_medium",
    "Neufert Large Kitchen Bench": "kitchen_bench_large",
}

_ASSET_SYNONYMS = {
    "basin": "basin_medium",
    "cooker": "cooktop_58x51",
    "drier": "dryer",
    "fridge": "fridge_medium",
    "sink": "sink_86x44",
    "toilet": "toilet_with_cistern",
    "washbasin": "basin_medium",
    "wc": "toilet_with_cistern",
}


def _asset_alias(type_name: str) -> str:
    alias = type_name
    for prefix in ("Generic ", "Neufert "):
        if alias.startswith(prefix):
            alias = alias[len(prefix) :]
            break
    alias = re.sub(r"[^a-z0-9]+", "_", alias.casefold()).strip("_")
    return _ASSET_PRIMARY_ALIASES.get(type_name, alias)


def _asset_category(type_name: str, ifc_type_class: str) -> str:
    if ifc_type_class == "IfcSanitaryTerminalType":
        return "sanitary"
    if ifc_type_class == "IfcElectricApplianceType":
        return "appliances"

    name = type_name.casefold()
    if any(word in name for word in ("bed", "wardrobe")):
        return "bedroom"
    if any(word in name for word in ("kitchen", "cupboard", "island", "laundry")):
        return "kitchen"
    if "desk" in name:
        return "office"
    if any(word in name for word in ("chair", "stool", "sofa")):
        return "seating"
    if "table" in name:
        return "tables"
    return "furniture"


def _find_bonsai_furniture_library() -> Path:
    configured = environ.get("BONSAI_FURNITURE_LIBRARY")
    if configured:
        path = Path(configured).expanduser()
        if path.is_file():
            return path
        raise FileNotFoundError(
            f"BONSAI_FURNITURE_LIBRARY does not name a file: {path}"
        )

    filename = "IFC4 Furniture Library.ifc"
    candidates = [Path(__file__).resolve().parent / filename]
    candidates.extend(
        Path.home().glob(
            ".config/blender/*/extensions/.local/lib/python*/site-packages/"
            f"bonsai/bim/data/libraries/{filename}"
        )
    )
    existing = [path for path in candidates if path.is_file()]
    if existing:
        return max(existing, key=lambda path: path.stat().st_mtime)
    raise FileNotFoundError(
        "Bonsai's IFC4 Furniture Library.ifc was not found. Install Bonsai, "
        "pass asset_library=... to House(), or set BONSAI_FURNITURE_LIBRARY."
    )


class AssetCatalog:
    """Search and import plan-ready object types from a Bonsai IFC library."""

    def __init__(
        self,
        house: House,
        library_path: str | PathLike[str] | None = None,
    ) -> None:
        self._house = house
        self._configured_path = (
            None if library_path is None else Path(library_path).expanduser()
        )
        self._path: Path | None = None
        self._library: ifcopenshell.file | None = None
        self._entries: tuple[AssetInfo, ...] | None = None
        self._source_types: dict[str, ifcopenshell.entity_instance] = {}
        self._imported_types: dict[str, ifcopenshell.entity_instance] = {}
        self._reuse_identities: dict[int, ifcopenshell.entity_instance] = {}
        self._bounds: dict[str, tuple[float, float, float, float, float, float]] = {}

    @property
    def path(self) -> Path:
        """Return the automatically discovered or explicitly configured library path."""
        self._load()
        assert self._path is not None
        return self._path

    def list(self, *, category: str | None = None) -> tuple[AssetInfo, ...]:
        """List available assets, optionally limited to a category."""
        self._load()
        assert self._entries is not None
        if category is None:
            return self._entries
        category_name = _name(category, "category").casefold()
        return tuple(
            entry for entry in self._entries if entry.category == category_name
        )

    def search(
        self,
        query: str,
        *,
        category: str | None = None,
    ) -> tuple[AssetInfo, ...]:
        """Find assets by friendly alias, synonym, or original library name."""
        query_text = _name(query, "query").casefold()
        query_alias = query_text.replace("-", "_").replace(" ", "_")
        normalised_query = query_text.replace("_", " ").replace("-", " ")
        entries = self.list(category=category)
        terms = normalised_query.split()

        def aliases_for(entry: AssetInfo) -> tuple[str, ...]:
            synonyms = tuple(
                synonym
                for synonym, target in _ASSET_SYNONYMS.items()
                if target == entry.alias
            )
            return (entry.alias, *synonyms)

        matches = []
        for entry in entries:
            aliases = aliases_for(entry)
            haystack = " ".join((*aliases, entry.type_name.casefold())).replace(
                "_", " "
            )
            if not all(term in haystack for term in terms):
                continue
            exact_alias = query_alias in aliases
            prefix_alias = any(alias.startswith(query_alias) for alias in aliases)
            name_position = haystack.find(normalised_query)
            matches.append(
                (
                    0 if exact_alias else 1 if prefix_alias else 2,
                    name_position if name_position >= 0 else len(haystack),
                    entry.alias,
                    entry,
                )
            )
        return tuple(item[-1] for item in sorted(matches))

    def _load(self) -> None:
        if self._library is not None:
            return
        path = self._configured_path or _find_bonsai_furniture_library()
        if not path.is_file():
            raise FileNotFoundError(f"asset library does not exist: {path}")
        library = ifcopenshell.open(path)
        if library.schema != self._house.model.schema:
            raise ValueError(
                f"asset library uses {library.schema}; house uses {self._house.model.schema}"
            )

        entries = []
        used_aliases: set[str] = set()
        for source_type in library.by_type("IfcTypeProduct"):
            type_name = source_type.Name
            if not type_name:
                continue
            occurrence_classes = ifcopenshell.util.type.get_applicable_entities(
                source_type.is_a(), self._house.model.schema
            )
            occurrence_class = next(
                (
                    ifc_class
                    for ifc_class in occurrence_classes
                    if ifc_class != "IfcSpace"
                ),
                None,
            )
            if occurrence_class is None:
                continue
            has_plan_body = any(
                representation_map.MappedRepresentation.ContextOfItems.ContextType
                == "Plan"
                and representation_map.MappedRepresentation.ContextOfItems.ContextIdentifier
                == "Body"
                for representation_map in source_type.RepresentationMaps or ()
            )
            if not has_plan_body:
                continue

            base_alias = _asset_alias(type_name)
            alias = base_alias
            suffix = 2
            while alias in used_aliases:
                alias = f"{base_alias}_{suffix}"
                suffix += 1
            used_aliases.add(alias)
            entry = AssetInfo(
                alias=alias,
                type_name=type_name,
                category=_asset_category(type_name, source_type.is_a()),
                ifc_class=occurrence_class,
                ifc_type_class=source_type.is_a(),
            )
            entries.append(entry)
            self._source_types[type_name] = source_type

        self._path = path.resolve()
        self._library = library
        self._entries = tuple(sorted(entries, key=lambda entry: entry.alias))

    def _resolve(
        self,
        *,
        asset: str | AssetInfo | None,
        type_name: str | None,
    ) -> AssetInfo:
        if (asset is None) == (type_name is None):
            raise TypeError("supply exactly one of asset or type_name")
        self._load()
        assert self._entries is not None

        if isinstance(asset, AssetInfo):
            type_name = asset.type_name
            asset = None
        if type_name is not None:
            requested_type = _name(type_name, "type_name")
            entry = next(
                (
                    candidate
                    for candidate in self._entries
                    if candidate.type_name.casefold() == requested_type.casefold()
                ),
                None,
            )
            if entry is None:
                choices = [candidate.type_name for candidate in self._entries]
                suggestions = get_close_matches(requested_type, choices, n=3)
                hint = f" Did you mean: {', '.join(suggestions)}?" if suggestions else ""
                raise ValueError(f'unknown asset type_name "{requested_type}".{hint}')
            return entry

        if not isinstance(asset, str):
            raise TypeError("asset must be a string or AssetInfo")
        requested_alias = _name(asset, "asset").casefold().replace("-", "_")
        requested_alias = _ASSET_SYNONYMS.get(requested_alias, requested_alias)
        entry = next(
            (
                candidate
                for candidate in self._entries
                if candidate.alias == requested_alias
            ),
            None,
        )
        if entry is not None:
            return entry

        choices = [candidate.alias for candidate in self._entries]
        suggestions = get_close_matches(requested_alias, choices, n=3)
        hint = f" Did you mean: {', '.join(suggestions)}?" if suggestions else ""
        raise ValueError(
            f'unknown asset "{asset}".{hint} Use house.assets.search(...) to browse.'
        )

    def _import_type(self, entry: AssetInfo) -> ifcopenshell.entity_instance:
        imported = self._imported_types.get(entry.type_name)
        if imported is not None:
            return imported
        self._load()
        assert self._library is not None
        imported = ifcopenshell.api.project.append_asset(
            self._house.model,
            library=self._library,
            element=self._source_types[entry.type_name],
            reuse_identities=self._reuse_identities,
        )
        # Some library basins repeat the closing segment at both ends of an
        # area profile. That creates non-manifold faces and missing HLR edges.
        # Repair the imported copy, leaving the library and plan curves intact.
        for profile in self._house.model.traverse(imported):
            if not profile.is_a("IfcArbitraryClosedProfileDef"):
                continue
            for curve in (profile.OuterCurve, *getattr(profile, "InnerCurves", ())):
                if not curve.is_a("IfcIndexedPolyCurve") or not curve.Segments:
                    continue
                segments = curve.Segments
                if (len(segments) > 2 and segments[0].is_a() == segments[-1].is_a()
                        and segments[0].wrappedValue == segments[-1].wrappedValue):
                    curve.Segments = segments[:-1]
        self._imported_types[entry.type_name] = imported
        return imported

    def _local_bounds(
        self,
        entry: AssetInfo,
        occurrence: ifcopenshell.entity_instance,
    ) -> tuple[float, float, float, float, float, float]:
        bounds = self._bounds.get(entry.type_name)
        if bounds is not None:
            return bounds
        try:
            shape = ifcopenshell.geom.create_shape(
                ifcopenshell.geom.settings(), occurrence
            )
            vertices = shape.geometry.verts
            coordinates = tuple(zip(vertices[::3], vertices[1::3], vertices[2::3]))
            if not coordinates:
                raise ValueError("empty body")
            bounds = (
                min(point[0] for point in coordinates),
                min(point[1] for point in coordinates),
                min(point[2] for point in coordinates),
                max(point[0] for point in coordinates),
                max(point[1] for point in coordinates),
                max(point[2] for point in coordinates),
            )
        except (RuntimeError, ValueError) as error:
            raise RuntimeError(
                f'asset "{entry.alias}" has no usable 3D body'
            ) from error
        self._bounds[entry.type_name] = bounds
        return bounds


_OPENING_MASK_LINE = re.compile(
    r'(?P<indent>^[ \t]*)<line\b(?P<attrs>[^>\n]*\b(?:door-overhead|opening-mask-source)\b[^>\n]*)/>[ \t]*$',
    re.MULTILINE,
)

_SVG_NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_DIMENSION_LABEL = re.compile(
    r'(?P<line><line\b(?P<line_attrs>[^>\n]*\bPredefinedType-DIMENSION\b[^>\n]*)/>)'
    r'(?P<labels>(?:\s*<text\b[^>]*?(?<!/)>[\s\S]*?</text>){1,2})'
)


def _overhead_mask_global_ids(
    model: ifcopenshell.file,
    cut_z: float,
) -> set[str]:
    """Return overhead annotations whose openings intersect the plan cut."""
    result = set()
    tolerance = 1e-9
    for annotation in model.by_type("IfcAnnotation"):
        properties = ifcopenshell.util.element.get_pset(
            annotation, "EPset_Annotation"
        )
        classes = properties.get("Classes", "") if properties else ""
        if not {"door-overhead", "opening-mask-source"} & set(classes.split()):
            continue
        bottom = properties.get("OpeningBottom")
        top = properties.get("OpeningTop")
        if bottom is None or top is None:
            # Preserve the masking behaviour of IFC files created before the
            # opening elevations were recorded on their annotations.
            result.add(annotation.GlobalId)
            continue
        placement = ifcopenshell.util.placement.get_local_placement(
            annotation.ObjectPlacement
        )
        opening_bottom = float(placement[2, 3]) + float(bottom)
        opening_top = float(placement[2, 3]) + float(top)
        if (
            opening_bottom - tolerance
            <= cut_z
            <= opening_top + tolerance
        ):
            result.add(annotation.GlobalId)
    return result


def _postprocess_miako_reinforcement_overlays(svg_path: Path) -> None:
    """Draw cut MIAKO reinforcement above its filled concrete cover."""
    svg = svg_path.read_text(encoding="utf-8")
    if '<g class="miako-reinforcement-overlays' in svg:
        return

    reinforcement_sources: dict[
        str,
        tuple[re.Match[str], dict[str, str]],
    ] = {}
    for match in re.finditer(r'<g\b(?P<attrs>[^>\n]*)>', svg):
        attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"])
        )
        classes = set(attributes.get("class", "").split())
        if "material-MIAKOreinforcement" not in classes:
            continue
        # Projected reinforcement must retain the SVG renderer's normal
        # depth order so sectioned concrete in front of it can mask it.  Only
        # section-cut reinforcement needs to be redrawn above its own filled
        # concrete cover.
        if "cut" not in classes:
            continue
        source_key = (
            attributes.get("ifc:guid")
            or attributes.get("ifc:name")
            or attributes.get("id")
            or str(match.start())
        )
        if source_key not in reinforcement_sources:
            reinforcement_sources[source_key] = (match, attributes)

    reinforcement_ids = []
    id_insertions = []
    for index, (match, attributes) in enumerate(
        reinforcement_sources.values(),
        start=1,
    ):
        element_id = attributes.get("id")
        if element_id is None:
            element_id = f"miako-reinforcement-overlay-source-{index}"
            id_insertions.append((match.end() - 1, f' id="{element_id}"'))
        reinforcement_ids.append(element_id)

    # Sort by the actual SVG offsets so every insertion remains valid as the
    # string grows.
    for offset, identifier in sorted(id_insertions, reverse=True):
        svg = f"{svg[:offset]}{identifier}{svg[offset:]}"

    closing_svg = svg.rfind("</svg>")
    if not reinforcement_ids or closing_svg < 0:
        return
    uses = "\n".join(
        f'    <use href="#{element_id}" xlink:href="#{element_id}"/>'
        for element_id in reinforcement_ids
    )
    overlays = (
        '<g class="miako-reinforcement-overlays '
        'target-view-ELEVATIONVIEW">\n'
        f"{uses}\n"
        "  </g>\n"
    )
    svg = f"{svg[:closing_svg]}{overlays}{svg[closing_svg:]}"
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_miako_slab_end_faces(svg_path: Path) -> None:
    """Remove false stacked outlines at the ends of projected MIAKO slabs.

    Bonsai emits coincident end edges for the aggregate slab and for each of
    its beams, shells, blocks, and reinforcement parts.  In plan views those
    edges stack into a heavy bar.  The long reinforcement paths provide the
    projected beam direction and exact span endpoints, allowing us to remove
    only perpendicular paths on those two endpoints.  Component joints inside
    the slab and all edges parallel to the beams are preserved.
    """
    svg = svg_path.read_text(encoding="utf-8")
    marker = 'class="miako-open-ends-postprocess"'
    if marker in svg:
        return

    group_pattern = re.compile(
        r'<g\b(?P<attrs>(?=[^>]*\bclass="[^"]*\bprojection\b)[^>]*)>'
        r'(?P<body>.*?)</g>',
        re.DOTALL,
    )
    path_pattern = re.compile(r'<path\b[^>]*\bd="(?P<d>[^"]+)"[^>]*/>')
    simple_line_pattern = re.compile(
        rf'^\s*M\s*(?P<x1>{_SVG_NUMBER})[,\s]+'
        rf'(?P<y1>{_SVG_NUMBER})\s*L\s*'
        rf'(?P<x2>{_SVG_NUMBER})[,\s]+'
        rf'(?P<y2>{_SVG_NUMBER})\s*$'
    )

    def line_from_path(path: re.Match[str]) -> tuple[float, ...] | None:
        line = simple_line_pattern.match(path["d"])
        if line is None:
            return None
        return tuple(
            float(line[name]) for name in ("x1", "y1", "x2", "y2")
        )

    # Map each semantic slab name to the direction and endpoints of its beams.
    # Reinforcement is the most reliable source because its longitudinal paths
    # remain full-length even where walls hide parts of the beam outlines.
    reinforcement_geometry: dict[
        str,
        tuple[tuple[float, float], list[tuple[float, float]]],
    ] = {}
    for group in group_pattern.finditer(svg):
        attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', group["attrs"])
        )
        classes = set(attributes.get("class", "").split())
        if "material-MIAKOreinforcement" not in classes:
            continue
        name = attributes.get("ifc:name", "")
        name_match = re.fullmatch(r"(.+) Beam \d+ Reinforcement", name)
        if name_match is None:
            continue
        slab_name = name_match.group(1)
        segments = [
            line
            for path in path_pattern.finditer(group["body"])
            if (line := line_from_path(path)) is not None
        ]
        if not segments:
            continue
        longest = max(
            segments,
            key=lambda line: hypot(line[2] - line[0], line[3] - line[1]),
        )
        length = hypot(longest[2] - longest[0], longest[3] - longest[1])
        if length <= 1e-9:
            continue
        direction = (
            (longest[2] - longest[0]) / length,
            (longest[3] - longest[1]) / length,
        )
        if direction[0] < -1e-9 or (
            abs(direction[0]) <= 1e-9 and direction[1] < 0
        ):
            direction = (-direction[0], -direction[1])
        points = [
            point
            for x1, y1, x2, y2 in segments
            for point in ((x1, y1), (x2, y2))
        ]
        existing = reinforcement_geometry.get(slab_name)
        if existing is None:
            reinforcement_geometry[slab_name] = (direction, points)
        else:
            existing[1].extend(points)

    slab_geometry: dict[str, tuple[float, float, float, float]] = {}
    for slab_name, (direction, points) in reinforcement_geometry.items():
        along = [
            x * direction[0] + y * direction[1] for x, y in points
        ]
        slab_geometry[slab_name] = (
            direction[0],
            direction[1],
            min(along),
            max(along),
        )
    if not slab_geometry:
        return

    def slab_for_name(name: str) -> str | None:
        for slab_name in sorted(slab_geometry, key=len, reverse=True):
            if name == slab_name or name.startswith(f"{slab_name} "):
                return slab_name
        return None

    def process_group(group: re.Match[str]) -> str:
        attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', group["attrs"])
        )
        slab_name = slab_for_name(attributes.get("ifc:name", ""))
        if slab_name is None:
            return group.group(0)
        direction_x, direction_y, start, end = slab_geometry[slab_name]

        def remove_end_face(path: re.Match[str]) -> str:
            line = line_from_path(path)
            if line is None:
                return path.group(0)
            x1, y1, x2, y2 = line
            segment_x = x2 - x1
            segment_y = y2 - y1
            segment_length = hypot(segment_x, segment_y)
            if segment_length <= 1e-9:
                return path.group(0)
            along_segment = (
                segment_x * direction_x + segment_y * direction_y
            ) / segment_length
            if abs(along_segment) > 1e-5:
                return path.group(0)
            along_position = (
                (x1 + x2) * direction_x
                + (y1 + y2) * direction_y
            ) / 2
            if min(abs(along_position - start), abs(along_position - end)) > 0.02:
                return path.group(0)
            return ""

        body = path_pattern.sub(remove_end_face, group["body"])
        return f'<g{group["attrs"]}>{body}</g>'

    svg = group_pattern.sub(process_group, svg)

    closing_svg = svg.rfind("</svg>")
    if closing_svg < 0:
        return
    marker_element = (
        '  <style class="miako-open-ends-postprocess"></style>\n'
    )
    svg = f"{svg[:closing_svg]}{marker_element}{svg[closing_svg:]}"
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_miako_beam_shell_shared_edges(svg_path: Path) -> None:
    """Clean up the narrow ceramic U-shell around a MIAKO beam core."""
    svg = svg_path.read_text(encoding="utf-8")
    marker = 'class="miako-beam-shell-shared-edges-postprocess"'
    if marker in svg:
        return

    group_pattern = re.compile(
        r'<g\b(?P<attrs>(?=[^>]*\bclass="[^"]*\bprojection\b)[^>]*)>'
        r'(?P<body>.*?)</g>',
        re.DOTALL,
    )
    path_pattern = re.compile(r'<path\b[^>]*\bd="(?P<d>[^"]+)"[^>]*/>')
    simple_line_pattern = re.compile(
        rf'^\s*M\s*(?P<x1>{_SVG_NUMBER})[,\s]+'
        rf'(?P<y1>{_SVG_NUMBER})\s*L\s*'
        rf'(?P<x2>{_SVG_NUMBER})[,\s]+'
        rf'(?P<y2>{_SVG_NUMBER})\s*$'
    )

    def line_points(
        path: re.Match[str],
    ) -> tuple[tuple[float, float], tuple[float, float]] | None:
        line = simple_line_pattern.match(path["d"])
        if line is None:
            return None
        start = (float(line["x1"]), float(line["y1"]))
        end = (float(line["x2"]), float(line["y2"]))
        if end < start:
            start, end = end, start
        return start, end

    def line_key(path: re.Match[str]) -> tuple[float, ...] | None:
        points = line_points(path)
        if points is None:
            return None
        start, end = points
        return tuple(round(value, 5) for point in (start, end) for value in point)

    concrete_edges: dict[str, set[tuple[float, ...]]] = {}
    concrete_lines: dict[
        str,
        list[tuple[tuple[float, float], tuple[float, float]]],
    ] = {}
    for group in group_pattern.finditer(svg):
        attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', group["attrs"])
        )
        classes = set(attributes.get("class", "").split())
        if "material-MIAKOconcrete" not in classes:
            continue
        name = attributes.get("ifc:name", "")
        if re.fullmatch(r".+ Beam \d+", name) is None:
            continue
        edges = concrete_edges.setdefault(name, set())
        lines = concrete_lines.setdefault(name, [])
        for path in path_pattern.finditer(group["body"]):
            key = line_key(path)
            points = line_points(path)
            if key is not None and points is not None:
                edges.add(key)
                lines.append(points)
    if not concrete_edges:
        return

    def process_shell(group: re.Match[str]) -> str:
        attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', group["attrs"])
        )
        classes = set(attributes.get("class", "").split())
        if "material-MIAKObeamceramic" not in classes:
            return group.group(0)
        name_match = re.fullmatch(
            r"(.+ Beam \d+) Ceramic U-shell",
            attributes.get("ifc:name", ""),
        )
        if name_match is None:
            return group.group(0)
        shared_edges = concrete_edges.get(name_match.group(1))
        if not shared_edges:
            return group.group(0)
        inner_lines = concrete_lines[name_match.group(1)]

        def clean_shell_edge(path: re.Match[str]) -> str:
            key = line_key(path)
            if key is not None and key in shared_edges:
                return ""

            outer = line_points(path)
            if outer is None:
                return path.group(0)
            outer_start, outer_end = outer
            outer_dx = outer_end[0] - outer_start[0]
            outer_dy = outer_end[1] - outer_start[1]
            closest: tuple[
                float,
                tuple[float, float],
                tuple[float, float],
            ] | None = None
            for inner_start, inner_end in inner_lines:
                if (
                    abs((inner_end[0] - inner_start[0]) - outer_dx) > 1e-5
                    or abs((inner_end[1] - inner_start[1]) - outer_dy) > 1e-5
                ):
                    continue
                offset_start = (
                    inner_start[0] - outer_start[0],
                    inner_start[1] - outer_start[1],
                )
                offset_end = (
                    inner_end[0] - outer_end[0],
                    inner_end[1] - outer_end[1],
                )
                if (
                    abs(offset_start[0] - offset_end[0]) > 1e-5
                    or abs(offset_start[1] - offset_end[1]) > 1e-5
                ):
                    continue
                distance = hypot(*offset_start)
                if distance <= 1e-5 or distance > 0.5:
                    continue
                line_length = hypot(outer_dx, outer_dy)
                if (
                    line_length <= 1e-9
                    or abs(
                        offset_start[0] * outer_dx
                        + offset_start[1] * outer_dy
                    )
                    / line_length
                    > 1e-5
                ):
                    continue
                if closest is None or distance < closest[0]:
                    closest = distance, inner_start, inner_end

            if closest is None:
                return path.group(0)

            distance, inner_start, inner_end = closest
            centre_start = (
                (outer_start[0] + inner_start[0]) / 2,
                (outer_start[1] + inner_start[1]) / 2,
            )
            centre_end = (
                (outer_end[0] + inner_end[0]) / 2,
                (outer_end[1] + inner_end[1]) / 2,
            )
            fill_width = max(distance - 0.04, 0.01)
            fill = (
                '<path class="miako-shell-plan-fill" '
                f'd="M{centre_start[0]:.9g},{centre_start[1]:.9g} '
                f'L{centre_end[0]:.9g},{centre_end[1]:.9g}" '
                'style="fill:none;stroke:#d98245;'
                f'stroke-width:{fill_width:.9g};stroke-linecap:butt"/>'
            )
            return f"{fill}\n            {path.group(0)}"

        body = path_pattern.sub(clean_shell_edge, group["body"])
        return f'<g{group["attrs"]}>{body}</g>'

    svg = group_pattern.sub(process_shell, svg)
    closing_svg = svg.rfind("</svg>")
    if closing_svg < 0:
        return
    # The real ceramic side is only 20 mm thick, or 0.2 mm in a 1:100
    # drawing.  The default 0.25 mm projection strokes on its outer face and
    # on the concrete core overlap completely and hide the ceramic fill.
    # Keep both real boundaries, but render only this beam assembly with the
    # same fine stroke that its cut styles were originally intended to use.
    marker_element = """  <style class="miako-beam-shell-shared-edges-postprocess" type="text/css">
.section.target-view-PLANVIEW g.material-MIAKOconcrete.cut,
.section.target-view-PLANVIEW g.material-MIAKOconcrete.projection,
.section.target-view-PLANVIEW g.material-MIAKObeamceramic.cut,
.section.target-view-PLANVIEW g.material-MIAKObeamceramic.projection {
    stroke-width: 0.04 !important;
}
  </style>
"""
    svg = f"{svg[:closing_svg]}{marker_element}{svg[closing_svg:]}"
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_ring_beam_stirrups(
    svg_path: Path,
    model: ifcopenshell.file,
    drawing: ifcopenshell.entity_instance,
) -> None:
    """Redraw sectioned ring-beam bars last and connect their four dots."""
    svg = svg_path.read_text(encoding="utf-8")
    if '<g class="ring-beam-stirrups' in svg:
        return

    root = re.search(r"<svg\b(?P<attrs>[^>]*)>", svg)
    if root is None:
        return
    attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', root["attrs"]))
    try:
        view_box = tuple(
            float(value)
            for value in re.split(r"[,\s]+", attributes["viewBox"].strip())
        )
    except (KeyError, ValueError):
        return
    if len(view_box) != 4:
        return
    scale_match = re.fullmatch(
        r"\s*1\s*[:/]\s*(?P<denominator>[0-9]+(?:\.[0-9]+)?)\s*",
        attributes.get("data-scale", ""),
    )
    if scale_match is None:
        return
    scale_denominator = float(scale_match["denominator"])
    if scale_denominator <= 0:
        return

    svg_units_per_metre = 1000.0 / scale_denominator
    view_x, view_y, view_width, view_height = view_box
    view_center_x = view_x + view_width / 2
    view_center_y = view_y + view_height / 2
    camera_to_world = ifcopenshell.util.placement.get_local_placement(
        drawing.ObjectPlacement
    )
    world_to_camera = np.linalg.inv(camera_to_world)
    plane_origin = camera_to_world[:3, 3]
    plane_normal = camera_to_world[:3, 2]
    geometry_settings = ifcopenshell.geom.settings()
    geometry_settings.set(geometry_settings.USE_WORLD_COORDS, True)
    stirrups: list[tuple[str, float, list[tuple[float, float]]]] = []
    reinforcement_global_ids: set[str] = set()
    drawing_properties = ifcopenshell.util.element.get_pset(drawing, "EPset_Drawing") or {}
    include_query = drawing_properties.get("Include")
    included = ifcopenshell.util.selector.filter_elements(model, include_query) if include_query else None
    exclude_query = drawing_properties.get("Exclude")
    excluded = ifcopenshell.util.selector.filter_elements(model, exclude_query) if exclude_query else set()

    for ring_beam in model.by_type("IfcBeam"):
        if ring_beam in excluded or (included is not None and ring_beam not in included):
            continue
        properties = ifcopenshell.util.element.get_pset(
            ring_beam, "BBIM_RingBeam"
        )
        if not properties:
            continue
        stirrup_diameter = properties.get("StirrupDiameter")
        if stirrup_diameter is None:
            # Keep drawings from older IFC files useful.  The limit prevents
            # an unusually large display bar from producing a heavy stirrup.
            bar_diameter = float(properties.get("BarDiameter", 0.024))
            stirrup_diameter = min(bar_diameter / 3, 0.008)
        stirrup_diameter = float(stirrup_diameter)
        if stirrup_diameter <= 0:
            continue

        bars = []
        for relationship in ring_beam.IsDecomposedBy or ():
            bars.extend(
                product
                for product in relationship.RelatedObjects
                if product.is_a("IfcReinforcingBar")
                and product.PredefinedType == "MAIN"
            )
        section_points: set[tuple[float, float]] = set()
        section_bar_global_ids: set[str] = set()
        for bar in bars:
            try:
                shape = ifcopenshell.geom.create_shape(
                    geometry_settings, bar
                )
            except (RuntimeError, ValueError):
                continue
            cut_points = _section_shape_points(
                shape,
                plane_origin=plane_origin,
                plane_normal=plane_normal,
                world_to_camera=world_to_camera,
            )
            cut_hull = _convex_hull_2d(cut_points)
            if not cut_hull:
                continue
            section_bar_global_ids.add(bar.GlobalId)
            cut_x_coordinates = [x for x, _ in cut_hull]
            cut_y_coordinates = [y for _, y in cut_hull]
            section_points.add(
                (
                    round(
                        (min(cut_x_coordinates) + max(cut_x_coordinates)) / 2,
                        9,
                    ),
                    round(
                        (min(cut_y_coordinates) + max(cut_y_coordinates)) / 2,
                        9,
                    ),
                )
            )

        hull = _convex_hull_2d(section_points)
        if len(hull) != 4:
            continue
        reinforcement_global_ids.update(section_bar_global_ids)
        svg_hull = [
            (
                view_center_x + x * svg_units_per_metre,
                view_center_y - y * svg_units_per_metre,
            )
            for x, y in hull
        ]
        if (
            max(x for x, _ in svg_hull) < view_x
            or min(x for x, _ in svg_hull) > view_x + view_width
            or max(y for _, y in svg_hull) < view_y
            or min(y for _, y in svg_hull) > view_y + view_height
        ):
            continue
        stirrups.append(
            (
                ring_beam.Name or "Ring beam stirrup",
                stirrup_diameter * svg_units_per_metre,
                svg_hull,
            )
        )

    reinforcement_sources: dict[str, tuple[re.Match[str], dict[str, str]]] = {}
    for match in re.finditer(r'<g\b(?P<attrs>[^>\n]*)>', svg):
        source_attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"])
        )
        global_id = source_attributes.get("ifc:guid")
        if global_id not in reinforcement_global_ids:
            continue
        classes = set(source_attributes.get("class", "").split())
        if not {
            "IfcReinforcingBar",
            "material-Ringbeamreinforcement",
            "cut",
        }.issubset(classes):
            continue
        reinforcement_sources.setdefault(
            global_id,
            (match, source_attributes),
        )

    reinforcement_ids = []
    id_insertions = []
    for index, (match, source_attributes) in enumerate(
        reinforcement_sources.values(),
        start=1,
    ):
        element_id = source_attributes.get("id")
        if element_id is None:
            element_id = f"ring-beam-reinforcement-overlay-source-{index}"
            id_insertions.append((match.end() - 1, f' id="{element_id}"'))
        reinforcement_ids.append(element_id)

    for offset, identifier in sorted(id_insertions, reverse=True):
        svg = f"{svg[:offset]}{identifier}{svg[offset:]}"

    closing_svg = svg.rfind("</svg>")
    if (not stirrups and not reinforcement_ids) or closing_svg < 0:
        return
    polygons = "\n".join(
        (
            f'    <polygon class="ring-beam-stirrup" '
            f'ifc:name="{escape(name, quote=True)}" '
            f'points="'
            + " ".join(f"{x:.6g},{y:.6g}" for x, y in points)
            + f'" style="fill:none !important;stroke:#333 !important;'
            f'stroke-width:{stroke_width:.6g} !important;'
            'stroke-linejoin:miter"/>'
        )
        for name, stroke_width, points in stirrups
    )
    reinforcement_uses = "\n".join(
        f'    <use class="ring-beam-reinforcement-overlay" '
        f'href="#{element_id}" xlink:href="#{element_id}"/>'
        for element_id in reinforcement_ids
    )
    overlay_children = "\n".join(
        child for child in (polygons, reinforcement_uses) if child
    )
    overlay = (
        '<g class="ring-beam-stirrups target-view-ELEVATIONVIEW">\n'
        f"{overlay_children}\n"
        "  </g>\n"
    )
    svg = f"{svg[:closing_svg]}{overlay}{svg[closing_svg:]}"
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_vapour_barrier_overlays(svg_path: Path) -> None:
    """Draw sectioned vapour barriers above coincident insulation edges."""
    svg = svg_path.read_text(encoding="utf-8")
    if '<g class="vapour-barrier-overlays' in svg:
        return

    candidates = []
    for match in re.finditer(r'<g\b(?P<attrs>[^>\n]*)>', svg):
        attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"])
        )
        classes = set(attributes.get("class", "").split())
        if "material-Vapourbarrier" not in classes:
            continue
        if "cut" in classes:
            priority = 2
        elif "projection" in classes:
            priority = 1
        else:
            continue
        candidates.append((priority, match, attributes))

    if not candidates:
        return
    highest_priority = max(priority for priority, _, _ in candidates)
    sources = [
        (match, attributes)
        for priority, match, attributes in candidates
        if priority == highest_priority
    ]
    source_ids = []
    id_insertions = []
    for index, (match, attributes) in enumerate(sources, start=1):
        element_id = attributes.get("id")
        if element_id is None:
            element_id = f"vapour-barrier-overlay-source-{index}"
            id_insertions.append((match.end() - 1, f' id="{element_id}"'))
        source_ids.append(element_id)

    for offset, identifier in reversed(id_insertions):
        svg = f"{svg[:offset]}{identifier}{svg[offset:]}"

    closing_svg = svg.rfind("</svg>")
    if closing_svg < 0:
        return
    uses = "\n".join(
        f'    <use href="#{element_id}" xlink:href="#{element_id}"/>'
        for element_id in source_ids
    )
    overlays = (
        '<g class="vapour-barrier-overlays '
        'target-view-ELEVATIONVIEW">\n'
        f"{uses}\n"
        "  </g>\n"
    )
    svg = f"{svg[:closing_svg]}{overlays}{svg[closing_svg:]}"
    svg_path.write_text(svg, encoding="utf-8")


def _convex_hull_2d(
    points: set[tuple[float, float]],
) -> list[tuple[float, float]]:
    """Return the counter-clockwise convex hull of at least three 2D points."""
    ordered = sorted(points)
    if len(ordered) < 3:
        return []

    def cross(
        origin: tuple[float, float],
        first: tuple[float, float],
        second: tuple[float, float],
    ) -> float:
        return (
            (first[0] - origin[0]) * (second[1] - origin[1])
            - (first[1] - origin[1]) * (second[0] - origin[0])
        )

    lower: list[tuple[float, float]] = []
    for point in ordered:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper: list[tuple[float, float]] = []
    for point in reversed(ordered):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def _section_shape_points(
    shape: object,
    *,
    plane_origin: np.ndarray,
    plane_normal: np.ndarray,
    world_to_camera: np.ndarray,
) -> set[tuple[float, float]]:
    """Intersect a triangulated IFC shape with a camera section plane."""
    geometry = shape.geometry
    vertices = [
        np.array(geometry.verts[index : index + 3], dtype=float)
        for index in range(0, len(geometry.verts), 3)
    ]
    faces = [
        geometry.faces[index : index + 3]
        for index in range(0, len(geometry.faces), 3)
    ]
    tolerance = 1e-7
    points: set[tuple[float, float]] = set()
    for face in faces:
        triangle = [vertices[index] for index in face]
        distances = [
            float(np.dot(point - plane_origin, plane_normal))
            for point in triangle
        ]
        for first_index, second_index in ((0, 1), (1, 2), (2, 0)):
            first = triangle[first_index]
            second = triangle[second_index]
            first_distance = distances[first_index]
            second_distance = distances[second_index]
            intersections: list[np.ndarray] = []
            if abs(first_distance) <= tolerance:
                intersections.append(first)
            if abs(second_distance) <= tolerance:
                intersections.append(second)
            if first_distance * second_distance < -(tolerance * tolerance):
                fraction = first_distance / (first_distance - second_distance)
                intersections.append(first + fraction * (second - first))
            for intersection in intersections:
                camera_point = world_to_camera @ np.array(
                    (*intersection, 1.0), dtype=float
                )
                points.add(
                    (
                        round(float(camera_point[0]), 9),
                        round(float(camera_point[1]), 9),
                    )
                )
    return points


def _postprocess_elevation_opening_overlays(
    svg_path: Path,
    model: ifcopenshell.file,
    drawing: ifcopenshell.entity_instance,
) -> None:
    """Restore voids hidden by Bonsai's late elevation wall-layer fills."""
    svg = svg_path.read_text(encoding="utf-8")
    if '<g class="section-opening-overlays' in svg:
        return

    root = re.search(r"<svg\b(?P<attrs>[^>]*)>", svg)
    if root is None:
        return
    attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', root["attrs"]))
    try:
        view_box = tuple(
            float(value)
            for value in re.split(r"[,\s]+", attributes["viewBox"].strip())
        )
    except (KeyError, ValueError):
        return
    if len(view_box) != 4:
        return
    scale_match = re.fullmatch(
        r"\s*1\s*[:/]\s*(?P<denominator>[0-9]+(?:\.[0-9]+)?)\s*",
        attributes.get("data-scale", ""),
    )
    if scale_match is None:
        return
    scale_denominator = float(scale_match["denominator"])
    if scale_denominator <= 0:
        return
    svg_units_per_metre = 1000.0 / scale_denominator
    view_x, view_y, view_width, view_height = view_box
    view_center_x = view_x + view_width / 2
    view_center_y = view_y + view_height / 2

    camera_to_world = ifcopenshell.util.placement.get_local_placement(
        drawing.ObjectPlacement
    )
    world_to_camera = np.linalg.inv(camera_to_world)
    plane_origin = camera_to_world[:3, 3]
    plane_normal = camera_to_world[:3, 2]
    geometry_settings = ifcopenshell.geom.settings()
    geometry_settings.set(geometry_settings.USE_WORLD_COORDS, True)
    wall_ranges: dict[int, tuple[float, float] | None] = {}
    face_on_walls: dict[int, bool] = {}
    polygons: list[tuple[str, str, list[tuple[float, float]]]] = []
    tolerance = 1e-7
    face_on_dot_tolerance = sin(radians(5))
    drawing_properties = ifcopenshell.util.element.get_pset(drawing, "EPset_Drawing") or {}
    include_query = drawing_properties.get("Include")
    included = ifcopenshell.util.selector.filter_elements(model, include_query) if include_query else None
    exclude_query = drawing_properties.get("Exclude")
    excluded = ifcopenshell.util.selector.filter_elements(model, exclude_query) if exclude_query else set()

    for opening in model.by_type("IfcOpeningElement"):
        void_relationships = list(opening.VoidsElements or ())
        if not void_relationships:
            continue
        wall = void_relationships[0].RelatingBuildingElement
        if not wall.is_a("IfcWall"):
            continue
        if wall in excluded or (included is not None and wall not in included):
            continue
        wall_is_face_on = face_on_walls.get(wall.id())
        if wall_is_face_on is None:
            try:
                wall_placement = ifcopenshell.util.placement.get_local_placement(
                    wall.ObjectPlacement
                )
                wall_axis = wall_placement[:3, 0]
                wall_axis /= np.linalg.norm(wall_axis)
                wall_is_face_on = bool(
                    abs(float(np.dot(wall_axis, plane_normal)))
                    <= face_on_dot_tolerance
                )
            except (AttributeError, TypeError, ValueError):
                # This overlay is only a drawing repair.  If the wall axis is
                # unavailable, avoid risking a mask on an edge-on wall.
                wall_is_face_on = False
            face_on_walls[wall.id()] = wall_is_face_on
        if not wall_is_face_on:
            continue
        wall_range = wall_ranges.get(wall.id())
        if wall.id() not in wall_ranges:
            try:
                wall_shape = ifcopenshell.geom.create_shape(
                    geometry_settings, wall
                )
                wall_vertices = np.array(
                    wall_shape.geometry.verts, dtype=float
                ).reshape((-1, 3))
                wall_distances = (
                    (wall_vertices - plane_origin) @ plane_normal
                )
                wall_range = (
                    float(np.min(wall_distances)),
                    float(np.max(wall_distances)),
                )
            except (RuntimeError, ValueError):
                wall_range = None
            wall_ranges[wall.id()] = wall_range
        if (
            wall_range is None
            or wall_range[0] >= -tolerance
            or wall_range[1] <= tolerance
        ):
            # The wall is only projected, or the plane merely touches its face.
            continue
        try:
            opening_shape = ifcopenshell.geom.create_shape(
                geometry_settings, opening
            )
        except (RuntimeError, ValueError):
            continue
        section_points = _section_shape_points(
            opening_shape,
            plane_origin=plane_origin,
            plane_normal=plane_normal,
            world_to_camera=world_to_camera,
        )
        hull = _convex_hull_2d(section_points)
        if not hull:
            continue
        svg_hull = [
            (
                view_center_x + x * svg_units_per_metre,
                view_center_y - y * svg_units_per_metre,
            )
            for x, y in hull
        ]
        if (
            max(x for x, _ in svg_hull) < view_x
            or min(x for x, _ in svg_hull) > view_x + view_width
            or max(y for _, y in svg_hull) < view_y
            or min(y for _, y in svg_hull) > view_y + view_height
        ):
            continue
        polygons.append((opening.GlobalId, opening.Name or "Opening", svg_hull))

    closing_svg = svg.rfind("</svg>")
    if not polygons or closing_svg < 0:
        return
    polygon_svg = "\n".join(
        (
            f'    <polygon class="section-opening-mask" '
            f'ifc:guid="{global_id}" ifc:name="{escape(name, quote=True)}" points="'
            + " ".join(f"{x:.6g},{y:.6g}" for x, y in points)
            + '"/>'
        )
        for global_id, name, points in polygons
    )
    overlays = (
        '<g class="section-opening-overlays target-view-ELEVATIONVIEW">\n'
        f"{polygon_svg}\n"
        "  </g>\n"
    )
    svg = f"{svg[:closing_svg]}{overlays}{svg[closing_svg:]}"
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_projection_hull_fills(
    svg_path: Path,
    *,
    required_classes: set[str],
    fill_class: str,
    fill_style: str | None = None,
    fill_styles_by_guid: Mapping[str, str] | None = None,
    drawing_orders_by_guid: Mapping[str, int] | None = None,
    fill_layer_class: str | None = None,
    repair_axis_aligned_boxes: bool = False,
) -> None:
    """Add a filled hull behind matching groups of open projection paths.

    When requested, an axis-aligned outline with only two X or two Y bands is
    completed to its bounding box.  Projection linework can omit one obscured
    corner of a rectangular member, which would otherwise leave a triangular
    or trapezoidal convex-hull fill.
    """
    svg = svg_path.read_text(encoding="utf-8")
    if f'class="{fill_class}"' in svg:
        return

    simple_group = re.compile(
        r'(?P<open><g\b(?P<attrs>[^>]*)>)'
        r'(?P<body>(?:(?!<g\b).)*?)'
        r'(?P<close></g>)',
        re.DOTALL,
    )
    coordinate = re.compile(rf'({_SVG_NUMBER})[,\s]+({_SVG_NUMBER})')
    layered_polygons: list[str] = []
    ordered_overlays: dict[
        int,
        list[tuple[str, str, str | None]],
    ] = {}
    first_filled_group_offset: int | None = None

    def coordinate_bands(values: list[float]) -> list[float]:
        bands: list[float] = []
        for value in sorted(values):
            if not bands or abs(value - bands[-1]) > 1e-6:
                bands.append(value)
        return bands

    def add_fill(match: re.Match[str]) -> str:
        nonlocal first_filled_group_offset
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"]))
        classes = set(attributes.get("class", "").split())
        if not required_classes <= classes:
            return match.group(0)
        points: set[tuple[float, float]] = set()
        for path_data in re.findall(
            r'<path\b[^>]*\bd="([^"]+)"', match["body"]
        ):
            points.update(
                (float(x), float(y))
                for x, y in coordinate.findall(path_data)
            )
        x_bands = coordinate_bands([x for x, _ in points])
        y_bands = coordinate_bands([y for _, y in points])
        if repair_axis_aligned_boxes and (
            (len(x_bands) == 2 and len(y_bands) >= 2)
            or (len(y_bands) == 2 and len(x_bands) >= 2)
        ):
            min_x = min(x for x, _ in points)
            max_x = max(x for x, _ in points)
            min_y = min(y for _, y in points)
            max_y = max(y for _, y in points)
            hull = [
                (min_x, min_y),
                (max_x, min_y),
                (max_x, max_y),
                (min_x, max_y),
            ]
        else:
            hull = _convex_hull_2d(points)
        if not hull:
            return match.group(0)
        point_text = " ".join(f"{x:g},{y:g}" for x, y in hull)
        indentation = "  "
        indentation_match = re.match(r'\n([ \t]+)', match["body"])
        if indentation_match is not None:
            indentation = indentation_match.group(1)
        group_fill_style = (
            fill_styles_by_guid.get(attributes.get("ifc:guid", ""))
            if fill_styles_by_guid is not None
            else None
        )
        if group_fill_style is None:
            group_fill_style = fill_style
        style_attribute = (
            f' style="{escape(group_fill_style, quote=True)}"'
            if group_fill_style is not None
            else ""
        )
        polygon_element = (
            f'<polygon class="{fill_class}"'
            f'{style_attribute} points="{point_text}"/>'
        )
        if fill_layer_class is not None:
            global_id = attributes.get("ifc:guid", "")
            drawing_order = (
                drawing_orders_by_guid.get(global_id)
                if drawing_orders_by_guid is not None
                else None
            )
            if drawing_order is not None:
                ordered_overlays.setdefault(drawing_order, []).append(
                    (polygon_element, point_text, attributes.get("id")),
                )
                return match.group(0)
            layered_polygons.append(polygon_element)
            if first_filled_group_offset is None:
                first_filled_group_offset = match.start()
            return match.group(0)
        polygon = f"\n{indentation}{polygon_element}"
        return (
            f'{match["open"]}{polygon}{match["body"]}{match["close"]}'
        )

    processed_svg = simple_group.sub(add_fill, svg)
    if fill_layer_class is not None and layered_polygons:
        assert first_filled_group_offset is not None
        line_start = svg.rfind("\n", 0, first_filled_group_offset) + 1
        child_indentation = svg[line_start:first_filled_group_offset]
        if child_indentation.strip():
            child_indentation = "  "
        polygon_indentation = child_indentation + "  "
        layer_body = "\n".join(
            f"{polygon_indentation}{polygon}"
            for polygon in layered_polygons
        )
        layer = (
            f'<g class="{fill_layer_class}">\n'
            f"{layer_body}\n"
            f"{child_indentation}</g>"
        )

        section_open: re.Match[str] | None = None
        for group_open in re.finditer(
            r'<g\b[^>]*\bclass="([^"]*)"[^>]*>', processed_svg
        ):
            if "section" in group_open.group(1).split():
                section_open = group_open
                break
        if section_open is not None:
            insertion_offset = section_open.end()
            processed_svg = (
                f"{processed_svg[:insertion_offset]}\n"
                f"{child_indentation}{layer}"
                f"{processed_svg[insertion_offset:]}"
            )
        else:
            insertion_offset = first_filled_group_offset
            processed_svg = (
                f"{processed_svg[:insertion_offset]}{layer}\n"
                f"{child_indentation}{processed_svg[insertion_offset:]}"
            )
    if ordered_overlays:
        section_open = next(
            (
                group_open
                for group_open in re.finditer(
                    r'<g\b[^>]*\bclass="([^"]*)"[^>]*>',
                    processed_svg,
                )
                if "section" in group_open.group(1).split()
            ),
            None,
        )
        if section_open is not None:
            section_close_offset = None
            depth = 1
            for group_token in re.finditer(
                r"<g\b[^>]*>|</g>",
                processed_svg[section_open.end() :],
            ):
                if group_token.group(0).startswith("<g"):
                    depth += 1
                else:
                    depth -= 1
                    if depth == 0:
                        section_close_offset = (
                            section_open.end() + group_token.start()
                        )
                        break
            if section_close_offset is not None:
                order_layers = []
                for drawing_order in sorted(ordered_overlays):
                    overlays = ordered_overlays[drawing_order]
                    # Fill every member in the category before restoring its
                    # linework.  Otherwise the next touching member's fill
                    # can erase their shared separation edge.
                    layer_body = [
                        f"      {polygon}"
                        for polygon, _, _ in overlays
                    ]
                    for _, point_text, product_id in overlays:
                        if product_id is not None:
                            layer_body.append(
                                f'      <use href="#{escape(product_id, quote=True)}"/>'
                            )
                        # Bonsai merges the coplanar edge between touching
                        # beams, so it is absent from the source linework.
                        # The hull outline restores both outer perimeters and
                        # same-category separation lines explicitly.
                        layer_body.append(
                            '<polygon class="projected-wood-order-outline" '
                            f'points="{point_text}"/>'
                        )
                    order_layers.append(
                        '    <g class="projected-wood-order-layer" '
                        f'data-drawing-order="{drawing_order}">\n'
                        + "\n".join(layer_body)
                        + "\n    </g>\n"
                    )
                processed_svg = (
                    f"{processed_svg[:section_close_offset]}"
                    f"{''.join(order_layers)}"
                    f"{processed_svg[section_close_offset:]}"
                )
    if processed_svg != svg:
        svg_path.write_text(processed_svg, encoding="utf-8")


def _tinted_pattern_id(pattern: str, color: str) -> str:
    """Return the stable SVG identifier for one tinted drawing pattern."""
    color_token = re.sub(r"[^0-9A-Za-z]+", "", color).lower()
    pattern_token = re.sub(r"[^0-9A-Za-z_-]+", "-", pattern)
    return f"{pattern_token}-tint-{color_token}"


def _inject_tinted_drawing_patterns(
    svg_path: Path,
    appearances: set[tuple[str, str]],
) -> None:
    """Clone existing SVG patterns with a different background color."""
    if not appearances:
        return
    svg = svg_path.read_text(encoding="utf-8")
    definitions_end = svg.find("</defs>")
    if definitions_end < 0:
        return

    clones = []
    for pattern, color in sorted(appearances):
        tinted_id = _tinted_pattern_id(pattern, color)
        if re.search(rf'<pattern\b[^>]*\bid="{re.escape(tinted_id)}"', svg):
            continue
        source = re.search(
            rf'<pattern\b(?=[^>]*\bid="{re.escape(pattern)}")[^>]*>'
            r".*?</pattern>",
            svg,
            re.DOTALL,
        )
        if source is None:
            continue
        clone = re.sub(
            rf'(\bid="){re.escape(pattern)}(")',
            rf"\g<1>{tinted_id}\g<2>",
            source.group(0),
            count=1,
        )
        clone = re.sub(
            r'(<rect\b[^>]*\bfill=")[^"]*(")',
            lambda match: f'{match.group(1)}{color}{match.group(2)}',
            clone,
            count=1,
        )
        clones.append(clone)
    if not clones:
        return
    svg = (
        f"{svg[:definitions_end]}\n"
        + "\n".join(clones)
        + f"\n{svg[definitions_end:]}"
    )
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_projected_wood_fills(
    svg_path: Path,
    *,
    color: str | None = None,
    styles: Mapping[str, Mapping[str, object]] | None = None,
) -> None:
    """Add a filled hull behind open projected-wood edge paths in plans."""
    fill_styles_by_guid = {}
    drawing_orders_by_guid = {}
    if styles:
        _inject_tinted_drawing_patterns(
            svg_path,
            {
                (style["pattern"], style["color"])
                for style in styles.values()
                if isinstance(style.get("pattern"), str)
                and isinstance(style.get("color"), str)
            },
        )
        for global_id, style in styles.items():
            color_value = style.get("color")
            if isinstance(color_value, str):
                pattern_value = style.get("pattern")
                fill = (
                    f"url(#{_tinted_pattern_id(pattern_value, color_value)})"
                    if isinstance(pattern_value, str)
                    else color_value
                )
                fill_styles_by_guid[global_id] = f"fill: {fill} !important;"
            drawing_order = style.get("drawing_order")
            if isinstance(drawing_order, int) and not isinstance(
                drawing_order, bool
            ):
                drawing_orders_by_guid[global_id] = drawing_order
    _postprocess_projection_hull_fills(
        svg_path,
        required_classes={"IfcBeam", "material-Wood", "projection"},
        fill_class="projected-wood-fill",
        fill_style=(f"fill: {color} !important;" if color is not None else None),
        fill_styles_by_guid=fill_styles_by_guid,
        drawing_orders_by_guid=drawing_orders_by_guid,
        fill_layer_class="projected-wood-fill-layer",
        repair_axis_aligned_boxes=True,
    )


def _postprocess_projected_wood_surface_styles(
    svg_path: Path,
    *,
    color: str | None = None,
    styles: Mapping[str, Mapping[str, object]] | None = None,
    view: DrawingView = "plan",
    include_cuts: bool = False,
) -> None:
    """Style Bonsai's visible wood surfaces without constructing any fills.

    GlobalId drawing metadata identifies the member hit by Bonsai's surface
    raycast. Geometry, holes and occlusion remain entirely Bonsai-generated;
    drawing_order is deliberately ignored in this mode.
    """
    styles = styles or {}
    _inject_tinted_drawing_patterns(
        svg_path,
        {(style["pattern"], style["color"]) for style in styles.values()
         if isinstance(style.get("pattern"), str) and isinstance(style.get("color"), str)},
    )
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="projected-wood-surface-styles"' in svg:
        return
    rules = []
    view_class = "PLANVIEW" if view == "plan" else "ELEVATIONVIEW"
    selectors = [f".target-view-{view_class} .IfcBeam.material-{material}.surface"
                 for material in ("Wood", "Exteriorwood")]
    if include_cuts:
        selectors.extend(f".target-view-{view_class} .IfcBeam.material-{material}.cut"
                         for material in ("Wood", "Exteriorwood"))
    if color is not None:
        rules.extend(f"{selector} {{ fill: {color} !important; }}" for selector in selectors)
    for global_id, style in styles.items():
        member_color = style.get("color")
        if not isinstance(member_color, str):
            continue
        pattern = style.get("pattern")
        fill = f"url(#{_tinted_pattern_id(pattern, member_color)})" if isinstance(pattern, str) else member_color
        # Use the same class canonicalisation as Bonsai.get_svg_classes.
        member_class = "GlobalId-" + re.sub("[^0-9a-zA-Z]+", "", global_id)
        rules.extend(f"{selector}.{member_class} {{ fill: {fill} !important; }}"
                     for selector in selectors)
    closing_svg = svg.rfind("</svg>")
    if closing_svg < 0 or not rules:
        return
    css = '<style class="projected-wood-surface-styles" type="text/css">\n' + "\n".join(rules) + "\n</style>\n"
    svg_path.write_text(svg[:closing_svg] + css + svg[closing_svg:], encoding="utf-8")


def _postprocess_roof_opening_masks(svg_path: Path) -> None:
    """Mask projected framing behind dashed rectangular roof openings."""
    svg = svg_path.read_text(encoding="utf-8")
    if '<polygon class="roof-opening-mask"' in svg:
        return

    line_pattern = re.compile(
        r'(?P<indent>^[ \t]*)<line\b(?P<attrs>[^>\n]*)/>[ \t]*$',
        re.MULTILINE,
    )
    mask_line_groups: dict[str, list[re.Match[str]]] = {}
    outline_line_groups: dict[str, list[re.Match[str]]] = {}
    for match in line_pattern.finditer(svg):
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"]))
        classes = set(attributes.get("class", "").split())
        if "roof-opening-unmasked" in classes:
            continue
        if not {
            "roof-opening-mask-source",
            "roof-opening",
        } & classes:
            continue
        global_id = next(
            (
                token
                for token in classes
                if token.startswith("GlobalId-")
            ),
            None,
        )
        if global_id is not None:
            target = (
                mask_line_groups
                if "roof-opening-mask-source" in classes
                else outline_line_groups
            )
            target.setdefault(global_id, []).append(match)

    # Older drawings have no separate full-opening mask source. Their dashed
    # rectangle still provides a usable fallback.
    source_groups = mask_line_groups or outline_line_groups

    polygons = []
    for lines in source_groups.values():
        if len(lines) != 4:
            continue
        coordinates = []
        for line in lines:
            attributes = dict(
                re.findall(r'([\w:-]+)="([^"]*)"', line["attrs"])
            )
            try:
                coordinates.extend(
                    (
                        (float(attributes["x1"]), float(attributes["y1"])),
                        (float(attributes["x2"]), float(attributes["y2"])),
                    )
                )
            except (KeyError, ValueError):
                coordinates = []
                break
        if not coordinates:
            continue
        x_min = min(point[0] for point in coordinates)
        x_max = max(point[0] for point in coordinates)
        y_min = min(point[1] for point in coordinates)
        y_max = max(point[1] for point in coordinates)
        if x_min == x_max or y_min == y_max:
            continue
        polygon = (
            f'{lines[0]["indent"]}<polygon class="roof-opening-mask" '
            f'points="{x_min:g},{y_min:g} {x_max:g},{y_min:g} '
            f'{x_max:g},{y_max:g} {x_min:g},{y_max:g}"/>\n'
        )
        polygons.append(polygon)

    if not polygons:
        return

    if mask_line_groups:
        def remove_mask_source(match: re.Match[str]) -> str:
            attributes = dict(
                re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"])
            )
            if "roof-opening-mask-source" in set(
                attributes.get("class", "").split()
            ):
                return ""
            return match.group(0)

        svg = line_pattern.sub(remove_mask_source, svg)

    insertion_offset = svg.rfind("</svg>")
    for match in line_pattern.finditer(svg):
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"]))
        if "roof-opening" in set(attributes.get("class", "").split()):
            insertion_offset = match.start()
            break
    if insertion_offset < 0:
        return
    svg = (
        f"{svg[:insertion_offset]}{''.join(polygons)}"
        f"{svg[insertion_offset:]}"
    )
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_angle_labels(svg_path: Path, drawing_properties: Mapping) -> None:
    """Remove Bonsai's float suffix from angles rounded to whole degrees."""
    if drawing_properties.get("AngleDecimalPlaces") != 0:
        return
    svg = svg_path.read_text(encoding="utf-8")
    label_pattern = re.compile(
        r'<(?P<tag>text|tspan)\b(?P<attrs>[^>]*)>'
        r'(?P<value>\s*\d+)\.0+(?P<suffix>°\s*)</(?P=tag)>'
    )

    def format_label(match: re.Match[str]) -> str:
        class_attribute = re.search(r'\bclass=([\"\'])(.*?)\1', match["attrs"])
        if class_attribute is None or "ANGLE" not in class_attribute[2].split():
            return match[0]
        return (
            f'<{match["tag"]}{match["attrs"]}>'
            f'{match["value"]}{match["suffix"]}</{match["tag"]}>'
        )

    updated = label_pattern.sub(format_label, svg)
    if updated != svg:
        svg_path.write_text(updated, encoding="utf-8")


def _postprocess_wood_siding_pattern(svg_path: Path, properties: Mapping[str, object]) -> None:
    """Keep siding board pitch in real millimetres and line weight on paper."""
    svg = svg_path.read_text(encoding="utf-8")
    pattern = re.search(
        r'<pattern\b(?P<attrs>[^>]*\bid="wood-siding"[^>]*)>.*?</pattern>', svg, re.DOTALL)
    if pattern is None:
        return
    attrs = dict(re.findall(r'([\w:-]+)="([^"]*)"', pattern["attrs"]))
    background_rect = re.search(r'<rect\b([^>]*)>', pattern[0])
    background_attrs = dict(re.findall(r'([\w:-]+)="([^"]*)"', background_rect[1])) if background_rect else {}
    background = background_attrs.get("fill", "white")
    board_height = float(attrs.get("data-board-height-mm", "150"))
    scale = float(Fraction(str(properties.get("Scale", "1/100"))))
    if not isfinite(board_height) or board_height <= 0 or not isfinite(scale) or scale <= 0:
        raise ValueError("wood siding board height and drawing scale must be positive and finite")
    _, width_mm, _, (_, _, view_width, _) = _drawing_svg_frame(svg)
    units_per_mm = view_width / width_mm
    width = 10 * units_per_mm
    pitch = board_height * scale * units_per_mm
    stroke = .06 * units_per_mm
    replacement = (
        f'<pattern id="wood-siding" width="{width:g}" height="{pitch:g}" '
        f'patternUnits="userSpaceOnUse" data-board-height-mm="{board_height:g}">\n'
        f'    <rect width="{width:g}" height="{pitch:g}" fill="{escape(background, quote=True)}" />\n'
        f'    <path d="M 0 {pitch/2:g} H {width:g}" style="fill:none;stroke:black;stroke-width:{stroke:g}" />\n'
        '</pattern>'
    )
    updated = svg[:pattern.start()] + replacement + svg[pattern.end():]
    if updated != svg:
        svg_path.write_text(updated, encoding="utf-8")


def _postprocess_model_line_width(
    svg_path: Path,
    *,
    width: float,
) -> None:
    """Apply one drawing-specific stroke width to model cut/projection groups."""
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="model-line-width-override"' in svg:
        return
    closing_svg = svg.rfind("</svg>")
    if closing_svg < 0:
        return
    style = (
        '  <style class="model-line-width-override" type="text/css">'
        f'.section g.cut, .section g.projection '
        f'{{ stroke-width: {width:g} !important; }}'
        '</style>\n'
    )
    svg = f"{svg[:closing_svg]}{style}{svg[closing_svg:]}"
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_drawing_circles(svg_path: Path, model: ifcopenshell.file, drawing: ifcopenshell.entity_instance) -> None:
    """Replace coarse native circle tessellation with exact SVG circles from IFC parameters."""
    members = []
    for relation in drawing.HasAssignments or ():
        if relation.is_a("IfcRelAssignsToGroup") and relation.RelatingGroup.ObjectType == "DRAWING":
            for group_relation in relation.RelatingGroup.IsGroupedBy or ():
                members.extend(group_relation.RelatedObjects)
    circles = [item for item in members if ifcopenshell.util.element.get_pset(item, "BBIM_DrawingCircle")]
    if not circles:
        return
    svg = svg_path.read_text(encoding="utf-8")
    _, width, _, (view_x, view_y, view_width, view_height) = _drawing_svg_frame(svg)
    scale = float(Fraction(str(ifcopenshell.util.element.get_pset(drawing, "EPset_Drawing", "Scale"))))
    units_per_metre = 1000 * scale * view_width / width
    world_to_camera = np.linalg.inv(ifcopenshell.util.placement.get_local_placement(drawing.ObjectPlacement))
    replacements = {}
    for item in circles:
        properties = ifcopenshell.util.element.get_pset(item, "BBIM_DrawingCircle")
        classes = ifcopenshell.util.element.get_pset(item, "EPset_Annotation", "Classes").split()
        key = next(token for token in classes if re.fullmatch(r"drawing-circle-\d+", token))
        placement = ifcopenshell.util.placement.get_local_placement(item.ObjectPlacement)
        center = world_to_camera @ placement[:, 3]
        replacements[key] = (view_x + view_width / 2 + center[0] * units_per_metre,
                             view_y + view_height / 2 - center[1] * units_per_metre,
                             float(properties["Radius"]) * units_per_metre)
    emitted = set()

    def replace_edge(match):
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', match[0]))
        key = next((token for token in attributes.get("class", "").split() if token in replacements), None)
        if key is None:
            return match[0]
        if key in emitted:
            return ""
        emitted.add(key)
        x, y, radius = replacements[key]
        return (f'<circle class="{escape(attributes["class"], quote=True)} drawing-circle-exact" '
                f'cx="{x:g}" cy="{y:g}" r="{radius:g}"/>')

    updated = re.sub(r'<(?:line|polyline|path)\b[^>]*(?:/>|>\s*</(?:line|polyline|path)>)', replace_edge, svg)
    if updated != svg:
        svg_path.write_text(updated, encoding="utf-8")


def _join_dashed_drawing_lines(svg: str) -> str:
    """Keep one dash phase when Bonsai splits a drawing polyline into SVG lines."""
    paths = {}
    classes_by_id = {}
    last_points = {}

    def line_attributes(tag):
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', tag))
        classes = attributes.get("class", "").split()
        if "drawing-line" not in classes or not {"dashed", "dash-dot"}.intersection(classes):
            return attributes, None
        return attributes, next((token for token in classes if token.startswith("GlobalId-")), None)

    for match in re.finditer(r'<line\b[^>]*/>', svg):
        attributes, key = line_attributes(match[0])
        if key is None:
            continue
        start = (float(attributes["x1"]), float(attributes["y1"]))
        end = (float(attributes["x2"]), float(attributes["y2"]))
        commands = paths.setdefault(key, [])
        classes_by_id[key] = attributes["class"]
        previous = last_points.get(key)
        if previous is not None and hypot(previous[0]-end[0], previous[1]-end[1]) < 1e-5:
            start, end = end, start
        if previous is None or hypot(previous[0]-start[0], previous[1]-start[1]) >= 1e-5:
            commands.append(f"M {start[0]:.9g},{start[1]:.9g}")
        commands.append(f"L {end[0]:.9g},{end[1]:.9g}")
        last_points[key] = end
    emitted = set()

    def replace_line(match):
        _, key = line_attributes(match[0])
        if key not in paths:
            return match[0]
        if key in emitted:
            return ""
        emitted.add(key)
        return (f'<path class="{escape(classes_by_id[key], quote=True)}" '
                f'd="{" ".join(paths[key])}"/>')

    return re.sub(r'<line\b[^>]*/>', replace_line, svg)


def _postprocess_background_annotations(svg_path: Path) -> None:
    """Paint native background primitives before the model, retaining their SVG transforms."""
    svg = svg_path.read_text(encoding="utf-8")
    if "drawing-background" not in svg or 'class="drawing-background-layer"' in svg:
        return
    elements = []

    def collect(match):
        element = match.group(0)
        classes = re.search(r'\bclass="([^"]*)"', element)
        if classes and "drawing-background" in classes[1].split():
            elements.append(element)
            return ""
        return element

    updated = re.sub(r'<(?:path|polygon|polyline|line|rect|circle|ellipse)\b[^>]*/>', collect, svg)
    if not elements:
        return
    resources = re.search(r'</defs\s*>', updated)
    offset = resources.end() if resources else re.search(r'<svg\b[^>]*>', updated).end()
    layer = '<g class="drawing-background-layer">'+"\n".join(elements)+'</g>'
    svg_path.write_text(updated[:offset]+layer+updated[offset:], encoding="utf-8")


def _postprocess_drawing_line_colors(svg_path: Path) -> None:
    """Style native lines, text and legend samples using persisted appearance classes."""
    original = svg_path.read_text(encoding="utf-8")
    svg = re.sub(r'<style\b[^>]*class="drawing-line-colors"[^>]*>.*?</style>',
                 "", original, flags=re.DOTALL)
    svg = _join_dashed_drawing_lines(svg)
    colors = sorted(set(re.findall(r"\bdrawing-line-color-([0-9a-f]{6})\b", svg)))
    text_colors = sorted(set(re.findall(r"\bdrawing-text-color-([0-9a-f]{6})\b", svg)))
    sizes = sorted(set(re.findall(r"\bdrawing-text-size-(\d+(?:p\d+)?(?:e-?\d+)?)\b", svg)))
    widths = sorted(set(re.findall(r"\bdrawing-line-width-(\d+(?:p\d+)?(?:e-?\d+)?)\b", svg)))
    patterns = sorted(set(re.findall(r"\bdrawing-fill-pattern-([a-zA-Z0-9_-]+)\b", svg)))
    if not colors and not text_colors and not sizes and not widths and not patterns:
        return
    rules = "\n".join(f".drawing-line-color-{color}, "
                      f".PredefinedType-LINEWORK.load-bearing-wall-outline.drawing-line-color-{color} "
                      f"{{ stroke: #{color} !important; }}"
                      for color in colors)
    rules += "\n" + "\n".join(
        f".PredefinedType-FILLAREA.ventilation-symbol-fill.drawing-line-color-{color} "
        f"{{ fill: #{color} !important; stroke: none !important; }}" for color in colors
    )
    rules += "\n" + "\n".join(
        f".drawing-text-color-{color}, .drawing-text-color-{color} tspan "
        f"{{ fill: #{color} !important; stroke: none !important; }}" for color in text_colors
    )
    rules += "\n" + "\n".join(
        f".PredefinedType-FILLAREA.drawing-fill-pattern-{pattern} "
        f"{{ fill: url(#{pattern}) !important; }}" for pattern in patterns
    )
    if sizes or widths:
        _, width, _, (_, _, view_width, _) = _drawing_svg_frame(svg)
        units_per_mm = view_width / width
        rules += "\n" + "\n".join(
            f".drawing-text-size-{size}, .drawing-text-size-{size} tspan "
            f"{{ font-size: {float(size.replace('p', '.')) * units_per_mm:g}px !important; }}"
            for size in sizes
        )
        # Be more specific than the stylesheet's fixed 0.1 mm line rule;
        # preserve physical paper thickness even in a non-mm SVG viewBox.
        rules += "\n" + "\n".join(
            f".PredefinedType-LINEWORK.drawing-line.drawing-line-width-{width} "
            f"{{ stroke-width: {float(width.replace('p', '.')) * units_per_mm:g}px !important; }}"
            for width in widths
        )
    style = '<style class="drawing-line-colors" type="text/css">' + rules + '</style>'
    # Inkscape needs these rules before the styled objects when importing SVG.
    # Appending a stylesheet after the linework can leave it black in the PDF.
    defs = re.search(r"<defs\b[^>]*>", svg)
    if defs is not None:
        offset, insertion = defs.end(), style
    else:
        root = re.search(r"<svg\b[^>]*>", svg)
        if root is None:
            return
        offset, insertion = root.end(), f"<defs>{style}</defs>"
    updated = svg[:offset] + insertion + svg[offset:]
    if updated != original:
        svg_path.write_text(updated, encoding="utf-8")


def _postprocess_batting_marker_strokes(
    svg_path: Path,
    *,
    annotation_class: str,
    stroke_width: float,
    important: bool = False,
) -> None:
    """Set marker strokes used by one class of batting annotations."""
    svg = svg_path.read_text(encoding="utf-8")
    marker_ids: set[str] = set()
    for polyline in re.findall(r"<polyline\b[^>]*>", svg):
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', polyline))
        if annotation_class not in attributes.get("class", "").split():
            continue
        marker_ids.update(re.findall(r"url\(#([^)]+)\)", polyline))

    for marker_id in marker_ids:
        marker = re.compile(
            rf'(<marker\b[^>]*\bid="{re.escape(marker_id)}"[^>]*>)(.*?)(</marker>)',
            re.DOTALL,
        )

        def set_stroke_width(match: re.Match[str]) -> str:
            body = re.sub(
                r"stroke-width\s*:\s*(?:\d+(?:\.\d*)?|\.\d+)"
                r"(?:\s*!important)?",
                (
                    f"stroke-width:{stroke_width:g}!important"
                    if important
                    else f"stroke-width:{stroke_width:g}"
                ),
                match[2],
            )
            return f"{match[1]}{body}{match[3]}"

        svg = marker.sub(set_stroke_width, svg)
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_wall_insulation_batting(
    svg_path: Path,
    *,
    stroke_width: float = 0.06,
) -> None:
    """Use the same light marker stroke for facade and roof batting."""
    _postprocess_batting_marker_strokes(
        svg_path,
        annotation_class="wall-insulation-rockwool",
        stroke_width=stroke_width,
        important=True,
    )


def _hide_annotation_source_geometry(
    svg_path: Path,
    *,
    annotation_class: str,
) -> None:
    """Hide raw IFC geometry duplicated by a styled annotation polyline."""
    svg = svg_path.read_text(encoding="utf-8")
    global_ids: set[str] = set()
    for polyline in re.findall(r"<polyline\b[^>]*>", svg):
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', polyline))
        classes = attributes.get("class", "").split()
        if annotation_class not in classes:
            continue
        global_ids.update(
            class_name.removeprefix("GlobalId-")
            for class_name in classes
            if class_name.startswith("GlobalId-")
        )
    if not global_ids:
        return

    source_group = re.compile(
        r'<g\b(?=[^>]*\bifc:guid="(?:'
        + "|".join(re.escape(global_id) for global_id in global_ids)
        + r')")[^>]*>'
    )

    def hide_group(match: re.Match[str]) -> str:
        tag = match[0]
        if re.search(r'\bstyle="[^"]*"', tag):
            return re.sub(
                r'\bstyle="([^"]*)"',
                lambda style: (
                    f'style="{style[1].rstrip("; ")};display:none!important"'
                ),
                tag,
                count=1,
            )
        return f'{tag[:-1]} style="display:none!important">'

    processed_svg = source_group.sub(hide_group, svg)
    if processed_svg != svg:
        svg_path.write_text(processed_svg, encoding="utf-8")


def _postprocess_roof_batting(
    svg_path: Path,
    *,
    stroke_width: float = 0.06,
) -> None:
    """Use a lighter marker stroke for drawing-only roof batting."""
    _postprocess_batting_marker_strokes(
        svg_path,
        annotation_class="roof-batting",
        stroke_width=stroke_width,
        important=True,
    )
    _hide_annotation_source_geometry(
        svg_path,
        annotation_class="roof-batting",
    )


def _postprocess_roof_batting_overlays(svg_path: Path) -> None:
    """Keep explicitly foreground roof batting above model fills and masks."""
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="roof-batting-overlays"' in svg:
        return
    elements = []

    def collect(match: re.Match[str]) -> str:
        element = match[0]
        attributes = dict(re.findall(r'([\w:-]+)="([^\"]*)"', element))
        if "roof-batting-overlay" not in attributes.get("class", "").split():
            return element
        elements.append(element)
        return ""

    updated = re.sub(r"<polyline\b[^>]*/>", collect, svg)
    closing = updated.rfind("</svg>")
    if elements and closing >= 0:
        overlay = '<g class="roof-batting-overlays">\n'+"\n".join(elements)+'\n</g>\n'
        svg_path.write_text(updated[:closing]+overlay+updated[closing:], encoding="utf-8")


_UNDER_RAFTER_BATTING_OWNER_PREFIX = "under-rafter-owner-"


def _postprocess_under_rafter_batting_depth(svg_path: Path) -> None:
    """Give under-rafter batting the SVG depth of its insulation slab.

    Bonsai emits annotations after model geometry, which otherwise makes this
    batting cover purlins regardless of their actual elevation-view depth.
    The annotations carry their insulation slab's IFC GUID and are moved into
    the last matching product group after elevation depth processing. That
    keeps the symbol with its physical layer instead of forcing it to the
    foreground.
    """
    svg = svg_path.read_text(encoding="utf-8")
    simple_group = re.compile(
        r"<g\b(?P<attrs>[^>]*)>"
        r"(?P<body>(?:(?!</?g\b).)*?)"
        r"</g>",
        re.DOTALL,
    )
    batting = re.compile(
        r"<polyline\b[^>]*\bclass=\"[^\"]*\bunder-rafter-batting\b"
        r"[^\"]*\"[^>]*/>",
        re.DOTALL,
    )
    pending: list[tuple[str, str, str]] = []

    def collect_batting(match: re.Match[str]) -> str:
        element = match.group(0)
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', element))
        classes = attributes.get("class", "").split()
        owner_class = next(
            (
                class_name
                for class_name in classes
                if class_name.startswith(_UNDER_RAFTER_BATTING_OWNER_PREFIX)
            ),
            None,
        )
        target_class = next(
            (
                class_name.removeprefix("under-rafter-target-")
                for class_name in classes
                if class_name.startswith("under-rafter-target-")
            ),
            None,
        )
        if owner_class is None or target_class not in {"cut", "projection"}:
            return element
        pending.append(
            (
                owner_class.removeprefix(
                    _UNDER_RAFTER_BATTING_OWNER_PREFIX
                ),
                target_class,
                element,
            )
        )
        return ""

    svg = batting.sub(collect_batting, svg)
    if not pending:
        return

    unresolved: list[str] = []
    for owner_guid, target_class, element in pending:
        matching_groups: list[re.Match[str]] = []
        for group in simple_group.finditer(svg):
            attributes = dict(
                re.findall(r'([\w:-]+)="([^"]*)"', group["attrs"])
            )
            classes = attributes.get("class", "").split()
            group_guids = {
                token for token in classes if _IFC_GLOBAL_ID.fullmatch(token)
            }
            if ifc_guid := attributes.get("ifc:guid"):
                group_guids.add(ifc_guid)
            if owner_guid in group_guids and target_class in classes:
                matching_groups.append(group)
        if not matching_groups:
            unresolved.append(element)
            continue

        # Elevation depth handling may copy the owner into its ordered layer.
        # The last matching group is that copy; otherwise it is the original.
        owner_group = matching_groups[-1]
        insertion_point = owner_group.end() - len("</g>")
        svg = (
            f"{svg[:insertion_point]}\n  {element}"
            f"{svg[insertion_point:]}"
        )

    if unresolved:
        closing_svg = svg.rfind("</svg>")
        if closing_svg >= 0:
            svg = (
                f"{svg[:closing_svg]}"
                + "\n".join(unresolved)
                + f"\n{svg[closing_svg:]}"
            )
    svg_path.write_text(svg, encoding="utf-8")


_PAVATEX_BATTING_OWNER_PREFIX = "pavatex-owner-"
_PAVATEX_BATTING_CLIP_ID = "pavatex-batting-visible-material"


def _postprocess_pavatex_batting(
    svg_path: Path,
    *,
    stroke_width: float = 0.06,
) -> None:
    """Place PAVATEX batting in its owning roof product's SVG layer.

    Bonsai writes batting annotations as a final overlay, independently of
    their real elevation-view depth. PAVATEX batting carries its owning roof
    slab's IFC GUID and desired ``cut`` or ``projection`` representation as
    annotation classes. Moving the polyline into that product group restores
    the same front-to-back ordering as the roof geometry.
    """
    _postprocess_batting_marker_strokes(
        svg_path,
        annotation_class="pavatex-batting",
        stroke_width=stroke_width,
        important=True,
    )
    _hide_annotation_source_geometry(
        svg_path,
        annotation_class="pavatex-batting",
    )

    svg = svg_path.read_text(encoding="utf-8")
    simple_group = re.compile(
        r"<g\b(?P<attrs>[^>]*)>"
        r"(?P<body>(?:(?!</?g\b).)*?)"
        r"</g>",
        re.DOTALL,
    )
    path_element = re.compile(r"<path\b(?P<attrs>[^>]*)/>", re.DOTALL)

    # The projected roof consists mostly of open edge paths, so SVG ordering
    # alone cannot hide a long batting annotation behind intervening objects.
    # Use Bonsai's final visible PAVATEX surface and cut fills as one clip.
    clip_paths: list[str] = []
    for path in path_element.finditer(svg):
        attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', path["attrs"])
        )
        classes = set(attributes.get("class", "").split())
        path_data = attributes.get("d")
        if (
            path_data is not None
            and bool({"material-MDF", "material-Woodfiberboard", "material-mdfsolid"} & classes)
            and "surface" in classes
        ):
            clip_paths.append(path_data)
    for group in simple_group.finditer(svg):
        attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', group["attrs"])
        )
        classes = set(attributes.get("class", "").split())
        if "cut" not in classes or not {"material-MDF", "material-Woodfiberboard", "material-mdfsolid"} & classes:
            continue
        for path in path_element.finditer(group["body"]):
            path_attributes = dict(
                re.findall(r'([\w:-]+)="([^"]*)"', path["attrs"])
            )
            if path_data := path_attributes.get("d"):
                clip_paths.append(path_data)

    has_material_clip = bool(clip_paths)
    if has_material_clip and f'id="{_PAVATEX_BATTING_CLIP_ID}"' not in svg:
        clip = (
            f'<clipPath id="{_PAVATEX_BATTING_CLIP_ID}" '
            'clipPathUnits="userSpaceOnUse">'
            + "".join(f'<path d="{path_data}"/>' for path_data in clip_paths)
            + "</clipPath>"
        )
        definitions_end = svg.find("</defs>")
        if definitions_end >= 0:
            svg = f"{svg[:definitions_end]}{clip}{svg[definitions_end:]}"
        else:
            root = re.search(r"<svg\b[^>]*>", svg)
            if root is not None:
                svg = f"{svg[:root.end()]}<defs>{clip}</defs>{svg[root.end():]}"

    batting = re.compile(
        r"<polyline\b[^>]*\bclass=\"[^\"]*\bpavatex-batting\b[^\"]*\"[^>]*/>",
        re.DOTALL,
    )
    pending: list[tuple[str, str, str]] = []

    def collect_batting(match: re.Match[str]) -> str:
        element = match.group(0)
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', element))
        classes = attributes.get("class", "").split()
        owner_class = next(
            (
                class_name
                for class_name in classes
                if class_name.startswith(_PAVATEX_BATTING_OWNER_PREFIX)
            ),
            None,
        )
        target_class = next(
            (
                class_name.removeprefix("pavatex-target-")
                for class_name in classes
                if class_name.startswith("pavatex-target-")
            ),
            None,
        )
        if owner_class is None or target_class not in {"cut", "projection"}:
            return element
        if has_material_clip:
            element = re.sub(
                r"\s*/>$",
                f' clip-path="url(#{_PAVATEX_BATTING_CLIP_ID})"/>',
                element,
            )
        pending.append(
            (
                owner_class.removeprefix(_PAVATEX_BATTING_OWNER_PREFIX),
                target_class,
                element,
            )
        )
        return ""

    svg = batting.sub(collect_batting, svg)
    if not pending:
        return

    unresolved: list[str] = []
    for owner_guid, target_class, element in pending:
        matching_groups: list[re.Match[str]] = []
        for group in simple_group.finditer(svg):
            attributes = dict(
                re.findall(r'([\w:-]+)="([^"]*)"', group["attrs"])
            )
            classes = attributes.get("class", "").split()
            group_guids = {
                token for token in classes if _IFC_GLOBAL_ID.fullmatch(token)
            }
            ifc_guid = attributes.get("ifc:guid")
            if ifc_guid is not None:
                group_guids.add(ifc_guid)
            if owner_guid in group_guids and target_class in classes:
                matching_groups.append(group)
        if not matching_groups:
            unresolved.append(element)
            continue

        # Elevation insulation depth handling may have copied a near product
        # into a foreground layer. The last matching group is that copy;
        # otherwise it is simply the original group.
        owner_group = matching_groups[-1]
        insertion_point = owner_group.end() - len("</g>")
        svg = (
            f"{svg[:insertion_point]}\n  {element}"
            f"{svg[insertion_point:]}"
        )

    if unresolved:
        closing_svg = svg.rfind("</svg>")
        if closing_svg >= 0:
            svg = (
                f"{svg[:closing_svg]}"
                + "\n".join(unresolved)
                + f"\n{svg[closing_svg:]}"
            )
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_wall_insulation_backdrop(svg_path: Path) -> None:
    """Move facade-insulation graphics behind all other drawing content."""
    svg = svg_path.read_text(encoding="utf-8")
    if '<g class="wall-insulation-backdrop">' in svg:
        return

    insulation_elements: list[str] = []
    drawable = re.compile(
        r"(?P<leading>^[ \t]*)?"
        r"(?P<element><(?:line|path|polyline)\b[^>]*/>)"
        r"(?P<trailing>[ \t]*\r?\n)?",
        re.DOTALL | re.MULTILINE,
    )

    def collect_insulation(match: re.Match[str]) -> str:
        element = match["element"]
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', element))
        if "wall-insulation" not in attributes.get("class", "").split():
            return match.group(0)
        insulation_elements.append(element.strip())
        return ""

    svg = drawable.sub(collect_insulation, svg)
    if not insulation_elements:
        return

    backdrop = (
        '\n  <g class="wall-insulation-backdrop">\n'
        + "\n".join(f"    {element}" for element in insulation_elements)
        + "\n  </g>\n"
    )
    definitions_end = svg.find("</defs>")
    if definitions_end >= 0:
        insertion_point = definitions_end + len("</defs>")
    else:
        root = re.search(r"<svg\b[^>]*>", svg)
        if root is None:
            return
        insertion_point = root.end()
    svg = f"{svg[:insertion_point]}{backdrop}{svg[insertion_point:]}"
    svg_path.write_text(svg, encoding="utf-8")


_WALL_INSULATION_FOREGROUND_DEPTH = 1.0
_IFC_GLOBAL_ID = re.compile(r"[0-3][0-9A-Za-z_$]{21}")


def _postprocess_elevation_wall_insulation_depth(
    svg_path: Path,
    model: ifcopenshell.file,
    drawing: ifcopenshell.entity_instance,
    *,
    foreground_depth: float = _WALL_INSULATION_FOREGROUND_DEPTH,
) -> None:
    """Place elevation insulation behind products near the camera.

    ``foreground_depth`` is measured from the drawing plane along its
    orthographic view direction, rather than radially from a camera point.
    Each product is classified by its closest mesh vertex so that a wall or
    another long product crossing the threshold remains in the foreground.
    """
    svg = svg_path.read_text(encoding="utf-8")
    if '<g class="wall-insulation-depth-layer ' in svg:
        return

    insulation_elements: list[str] = []
    insertion_marker = "<!-- wall-insulation-depth-insertion -->"
    drawable = re.compile(
        r"(?P<leading>^[ \t]*)?"
        r"(?P<element><(?:line|path|polyline)\b[^>]*/>)"
        r"(?P<trailing>[ \t]*\r?\n)?",
        re.DOTALL | re.MULTILINE,
    )

    def collect_insulation(match: re.Match[str]) -> str:
        element = match["element"]
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', element))
        if "wall-insulation" not in attributes.get("class", "").split():
            return match.group(0)
        insulation_elements.append(element.strip())
        if len(insulation_elements) > 1:
            return ""
        return (
            (match["leading"] or "")
            + insertion_marker
            + (match["trailing"] or "")
        )

    svg = drawable.sub(collect_insulation, svg)
    if not insulation_elements:
        return

    camera_to_world = ifcopenshell.util.placement.get_local_placement(
        drawing.ObjectPlacement
    )
    drawing_origin = camera_to_world[:3, 3]
    view_direction = -camera_to_world[:3, 2]
    view_direction /= np.linalg.norm(view_direction)
    geometry_settings = ifcopenshell.geom.settings()
    geometry_settings.set(geometry_settings.USE_WORLD_COORDS, True)
    closest_depths: dict[str, float | None] = {}

    def closest_depth(global_id: str) -> float | None:
        if global_id in closest_depths:
            return closest_depths[global_id]
        try:
            product = model.by_guid(global_id)
            shape = ifcopenshell.geom.create_shape(geometry_settings, product)
            vertices = np.asarray(
                shape.geometry.verts,
                dtype=float,
            ).reshape((-1, 3))
            depth = float(np.min((vertices - drawing_origin) @ view_direction))
        except (RuntimeError, TypeError, ValueError):
            depth = None
        closest_depths[global_id] = depth
        return depth

    # Product projection and cut groups contain no nested groups.  Some cut
    # fills combine several products and expose their GUIDs as class tokens;
    # such a group is foreground when the closest of those products is.
    product_group = re.compile(
        r"<g\b(?P<attrs>[^>]*)>"
        r"(?P<body>(?:(?!</?g\b).)*?)"
        r"</g>",
        re.DOTALL,
    )
    path_element = re.compile(r"<path\b(?P<attrs>[^>]*)/>", re.DOTALL)
    svg_number = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
    line_segment = re.compile(
        rf"\s*M\s*(?P<x1>{svg_number})[,\s]+(?P<y1>{svg_number})"
        rf"\s*L\s*(?P<x2>{svg_number})[,\s]+(?P<y2>{svg_number})\s*"
    )

    def closed_projection_paths(body: str) -> list[str]:
        """Return closed paths formed by simple projected edge segments."""
        coordinates: dict[tuple[float, float], tuple[float, float]] = {}
        edges: list[
            tuple[tuple[float, float], tuple[float, float]]
        ] = []
        adjacency: dict[tuple[float, float], list[int]] = {}
        for path_match in path_element.finditer(body):
            path_attributes = dict(
                re.findall(
                    r'([\w:-]+)="([^"]*)"',
                    path_match["attrs"],
                )
            )
            segment = line_segment.fullmatch(path_attributes.get("d", ""))
            if segment is None:
                continue
            first_coordinates = (
                float(segment["x1"]),
                float(segment["y1"]),
            )
            second_coordinates = (
                float(segment["x2"]),
                float(segment["y2"]),
            )
            first = tuple(round(value, 6) for value in first_coordinates)
            second = tuple(round(value, 6) for value in second_coordinates)
            if first == second:
                continue
            coordinates.setdefault(first, first_coordinates)
            coordinates.setdefault(second, second_coordinates)
            edge_index = len(edges)
            edges.append((first, second))
            adjacency.setdefault(first, []).append(edge_index)
            adjacency.setdefault(second, []).append(edge_index)

        # Only synthesize fills from unambiguous loops.  Open or branching
        # projection linework must remain linework rather than becoming a
        # potentially oversized mask.
        if not edges or any(len(indices) != 2 for indices in adjacency.values()):
            return []

        paths: list[str] = []
        unused_edges = set(range(len(edges)))
        while unused_edges:
            edge_index = min(unused_edges)
            start, current = edges[edge_index]
            unused_edges.remove(edge_index)
            points = [start, current]
            while current != start:
                candidates = [
                    candidate
                    for candidate in adjacency[current]
                    if candidate in unused_edges
                ]
                if len(candidates) != 1:
                    return []
                edge_index = candidates[0]
                unused_edges.remove(edge_index)
                first, second = edges[edge_index]
                current = second if first == current else first
                points.append(current)
            if len(points) < 4:
                return []
            path_points = [coordinates[point] for point in points[:-1]]
            paths.append(
                "M"
                + " L".join(f"{x:.12g},{y:.12g}" for x, y in path_points)
                + " Z"
            )
        return paths

    foreground_groups: list[str] = []
    for match in product_group.finditer(svg):
        attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"])
        )
        classes = attributes.get("class", "").split()
        if "IfcAnnotation" in classes:
            continue
        global_ids = {
            value
            for key, value in attributes.items()
            if key.endswith(":guid") and _IFC_GLOBAL_ID.fullmatch(value)
        }
        global_ids.update(
            token for token in classes if _IFC_GLOBAL_ID.fullmatch(token)
        )
        depths = [
            depth
            for global_id in global_ids
            if (depth := closest_depth(global_id)) is not None
        ]
        if not depths or min(depths) >= foreground_depth:
            continue
        # The original group remains in the model layer.  Its foreground copy
        # must not duplicate SVG ids, which are not required for rendering.
        foreground_group = re.sub(
            r'\s+id="[^"]*"',
            "",
            match.group(0),
        )
        if "projection" in classes and "IfcSlab" in classes:
            projection_paths = closed_projection_paths(match["body"])
            if projection_paths:
                fills = "".join(
                    '<path class="wall-insulation-foreground-mask" '
                    'style="fill:white;stroke:none" '
                    f'd="{path}"/>'
                    '<path class="wall-insulation-foreground-fill" '
                    'style="stroke:none" '
                    f'd="{path}"/>'
                    for path in projection_paths
                )
                foreground_group = foreground_group.replace(
                    ">",
                    f">{fills}",
                    1,
                )
        foreground_groups.append(foreground_group)

    depth_layers = (
        '<g class="wall-insulation-depth-layer '
        'target-view-ELEVATIONVIEW">\n'
        + "\n".join(f"  {element}" for element in insulation_elements)
        + "\n</g>\n"
    )
    if foreground_groups:
        depth_layers += (
            '<g class="wall-insulation-foreground section '
            'target-view-ELEVATIONVIEW">\n'
            + "\n".join(f"  {group}" for group in foreground_groups)
            + "\n</g>\n"
        )
    svg = svg.replace(insertion_marker, depth_layers, 1)
    svg_path.write_text(svg, encoding="utf-8")


_DRAWING_PATTERN_IDS: frozenset[str] | None = None

_BATTING_MARKER_PATH = (
    "M 0 0.365 A 0.365 0.365 0 0 1 0.73 0.365 L 0.365 1.46 "
    "M 0 0.365 L 0.365 1.46 A 0.365 0.365 0 0 0 0.73 1.825 "
    "M 0.365 1.46 A 0.365 0.365 0 0 1 0 1.825"
)


def _drawing_pattern_ids() -> frozenset[str]:
    """Return pattern identifiers available to drawing material legends."""
    global _DRAWING_PATTERN_IDS
    if _DRAWING_PATTERN_IDS is None:
        patterns_path = (
            Path(__file__).resolve().parent
            / "drawings"
            / "assets"
            / "patterns.svg"
        )
        patterns = patterns_path.read_text(encoding="utf-8")
        _DRAWING_PATTERN_IDS = frozenset(
            re.findall(r'<pattern\s+id="([^"]+)"', patterns)
        )
    return _DRAWING_PATTERN_IDS


def _dashed_arrow_segments(
    start: Point,
    end: Point,
    *,
    units_per_mm: float,
) -> list[list[tuple[float, float]]]:
    """Shared vector pattern: 1.26 mm dashes / 1.44 mm gaps, every second dash an arrow.

    units_per_mm converts paper dimensions to SVG units or model metres. The
    pattern is directional from start to end, including a clipped last dash.
    """
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = hypot(dx, dy)
    if length == 0:
        return []
    tangent_x, tangent_y = dx / length, dy / length
    normal_x, normal_y = -tangent_y, tangent_x
    pattern_unit = 1.8 * units_per_mm
    dash, pitch = 0.7 * pattern_unit, 1.5 * pattern_unit

    def point(along, across=0):
        return (start[0] + tangent_x * along + normal_x * across,
                start[1] + tangent_y * along + normal_y * across)

    segments = []
    for index in range(ceil(length / pitch)):
        a, b = index * pitch, min(index * pitch + dash, length)
        segments.append([point(a), point(b)])
        if index % 2:
            head_length = min(0.3 * pattern_unit, (b - a) * 0.6)
            half_width = head_length * 2 / 3
            segments.append([point(b - head_length, half_width), point(b),
                             point(b - head_length, -half_width)])
    return segments


def _socket_symbol_paths(branch_length: float, radius: float, double: bool) -> list[list[Point]]:
    """Shared upward socket geometry for native annotations and legend samples."""
    paths = [[(0, 0), (0, branch_length)],
             [(radius * cos(index * pi / 32),
               branch_length + radius * (1 - sin(index * pi / 32)))
              for index in range(33)]]
    if double:
        inner_radius = radius * 2 / 3
        paths.append([(inner_radius * cos(index * pi / 32),
                       branch_length + radius - inner_radius * sin(index * pi / 32))
                      for index in range(33)])
    return paths


def _light_symbol_paths(radius: float) -> list[list[Point]]:
    """Shared crossed-circle geometry, with an X inscribed in the circle."""
    circle = [(radius * cos(index * 2 * pi / 64), radius * sin(index * 2 * pi / 64))
              for index in range(64)]
    circle.append(circle[0])
    diagonal = radius / 2**0.5
    return [circle, [(-diagonal, -diagonal), (diagonal, diagonal)],
            [(-diagonal, diagonal), (diagonal, -diagonal)]]


def _switch_symbol_paths(branch_length: float, radius: float) -> list[list[Point]]:
    """Upward switch: branch, small circle and a tilted lever with a short tip."""
    center_y = branch_length + radius
    circle = [(radius * cos(index * 2 * pi / 64), center_y + radius * sin(index * 2 * pi / 64))
              for index in range(64)]
    circle.append(circle[0])
    lever_start = (radius * .5, center_y + radius * 3**0.5 / 2)
    lever_end = (radius * 1.5, center_y + radius * 3 * 3**0.5 / 2)
    tip = (lever_end[0] + radius * .75 * 3**0.5 / 2, lever_end[1] - radius * .75 / 2)
    return [[(0, 0), (0, branch_length)], circle, [lever_start, lever_end, tip]]


def _ventilation_symbol_paths(inward: bool) -> list[list[Point]]:
    """Filled centre dot and four cardinal arrows, for supply or extraction."""
    circle = [(.035*cos(i*2*pi/32), .035*sin(i*2*pi/32)) for i in range(32)]
    circle.append(circle[0])
    paths = [circle]
    for direction in ((1., 0.), (0., 1.), (-1., 0.), (0., -1.)):
        axis = np.array(direction)
        normal = np.array((-axis[1], axis[0]))
        tip = axis*(.065 if inward else .21)
        base = axis*(.14 if inward else .135)
        paths.append([tuple(tip), tuple(base+.05*normal), tuple(base-.05*normal), tuple(tip)])
        paths.append([tuple(base), tuple(axis*(.21 if inward else .065))])
    return paths


def _material_legend_svg(
    table: Mapping[str, object],
    *,
    x: float,
    y: float,
    width: float,
    units_per_mm: float,
    layout_scale: float | None = None,
) -> tuple[str, float]:
    """Return an appearance legend (materials, lines or symbols) and height."""
    is_line_legend = table.get("kind") == "line_legend"
    is_symbol_legend = table.get("kind") == "symbol_legend"
    legend_class = "symbol-legend" if is_symbol_legend else "line-legend" if is_line_legend else "material-legend"
    title = str(table.get("title", legend_class.replace("-", " ").upper()))
    supplied_items = table.get("items", [])
    items = supplied_items if isinstance(supplied_items, list) else []
    width_mm = width / units_per_mm
    # A 90 mm-wide table is the reference size.  Narrower panels scale the
    # whole legend uniformly instead of squeezing full-size text into them.
    if layout_scale is None:
        layout_scale = min(1.0, width_mm / 90.0)
    description_font_size_mm = 4.4 * layout_scale
    swatch_width_mm = 18.0 * layout_scale
    padding_mm = 2.0 * layout_scale
    header_height_mm = 12.0 * layout_scale
    line_height_mm = 5.4 * layout_scale
    minimum_row_height_mm = 12.0 * layout_scale
    normalised_items: list[tuple[str, list[str], float, str]] = []
    for supplied_item in items:
        if not isinstance(supplied_item, dict):
            continue
        pattern = str(supplied_item.get("symbol" if is_symbol_legend else "classes" if is_line_legend else "pattern", ""))
        description = str(supplied_item.get("description", ""))
        lines = description.splitlines() or [""]
        row_height_mm = max(
            minimum_row_height_mm,
            2 * padding_mm + len(lines) * line_height_mm,
        )
        classes = str(supplied_item.get("classes", table.get("classes", "")))
        normalised_items.append((pattern, lines, row_height_mm, classes))

    u = units_per_mm
    header_height = header_height_mm * u
    swatch_width = swatch_width_mm * u
    padding = padding_mm * u
    line_height = line_height_mm * u
    row_heights = [row_height_mm * u for _, _, row_height_mm, _ in normalised_items]
    height = header_height + sum(row_heights)
    right = x + width
    header_bottom = y + header_height
    parts = [
        f'<g class="right-panel-table {legend_class}">',
        (
            f'<rect class="right-panel-table-outline" x="{x:.6g}" '
            f'y="{y:.6g}" width="{width:.6g}" height="{height:.6g}"/>'
        ),
        (
            f'<text class="right-panel-table-title" x="{x + width / 2:.6g}" '
            f'y="{y + header_height / 2:.6g}" text-anchor="middle" '
            f'dominant-baseline="middle" '
            f'style="font-size:{5.5 * layout_scale:.6g}px">'
            f'{escape(title)}</text>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{x:.6g}" '
            f'y1="{header_bottom:.6g}" x2="{right:.6g}" '
            f'y2="{header_bottom:.6g}"/>'
        ),
    ]
    if normalised_items:
        swatch_right = x + swatch_width
        parts.append(
            f'<line class="right-panel-table-grid" x1="{swatch_right:.6g}" '
            f'y1="{header_bottom:.6g}" x2="{swatch_right:.6g}" '
            f'y2="{y + height:.6g}"/>'
        )

    row_y = header_bottom
    available_patterns = _drawing_pattern_ids()
    for (pattern, lines, _, classes), row_height in zip(normalised_items, row_heights):
        is_batting = not is_line_legend and not is_symbol_legend and pattern in {"rockwool-wave", "pavatex-wave"}
        is_pavatex = pattern == "pavatex-wave"
        fill = (
            f"url(#{pattern})"
            if pattern in available_patterns and not is_batting
            else "#c9b56d" if is_pavatex else "white"
        )
        if is_symbol_legend:
            # Fit the shared symbol shape to the sample cell; explicit SVG
            # coordinates keep the printed stroke width independent of scale.
            if pattern == "light":
                paths = _light_symbol_paths(.15)
            elif pattern == "switch":
                paths = _switch_symbol_paths(.225, .075)
            elif pattern == "heb":
                section = heb_section(180)
                w, h, web, flange = section.width/2, section.height/2, section.web/2, section.flange
                paths = [[(-w, -h), (w, -h), (w, -h+flange), (web, -h+flange),
                          (web, h-flange), (w, h-flange), (w, h), (-w, h),
                          (-w, h-flange), (-web, h-flange), (-web, -h+flange),
                          (-w, -h+flange), (-w, -h)]]
            elif pattern in {"ring_beam", "timber_post_section"}:
                paths = [[(-.1, -.1), (.1, -.1), (.1, .1), (-.1, .1), (-.1, -.1)]]
            elif pattern == "purlin_post":
                paths = [[(-.1, -.1), (.1, -.1), (.1, .1), (-.1, .1), (-.1, -.1)],
                         [(-.1, -.1), (.1, .1)], [(-.1, .1), (.1, -.1)]]
            elif pattern in {"ventilation_extract", "ventilation_supply"}:
                paths = _ventilation_symbol_paths(pattern == "ventilation_extract")
            else:
                paths = _socket_symbol_paths(.225, .1125, pattern == "d_socket")
            sample_points = [point for path in paths for point in path]
            min_x, min_y = np.min(sample_points, axis=0)
            max_x, max_y = np.max(sample_points, axis=0)
            symbol_width, symbol_height = max_x - min_x, max_y - min_y
            sample_scale = min((swatch_width - 2 * padding) / symbol_width,
                               (row_height - 2 * padding) / symbol_height)
            origin_x = x + swatch_width / 2 - (min_x + max_x) * sample_scale / 2
            origin_y = row_y + row_height / 2 + (min_y + max_y) * sample_scale / 2
            sample_classes = escape(classes, quote=True)
            parts.append(f'<g class="symbol-legend-sample {sample_classes}" data-symbol="{escape(pattern, quote=True)}">')
            for path in paths:
                d = "M" + " L".join(f"{origin_x + px * sample_scale:.6g},{origin_y - py * sample_scale:.6g}"
                                     for px, py in path)
                fill_style = ""
                if pattern in {"heb", "ring_beam", "timber_post_section"} or (pattern == "purlin_post" and path is paths[0]):
                    d += " Z"
                if pattern in {"heb", "timber_post_section"}:
                    color_match = re.search(r"drawing-line-color-([0-9a-fA-F]{6})\b", classes)
                    if color_match:
                        fill_style = f' style="fill:#{color_match[1]} !important"'
                if pattern in {"ventilation_extract", "ventilation_supply"} and path[0] == path[-1]:
                    d += " Z"
                    color_match = re.search(r"drawing-line-color-([0-9a-fA-F]{6})\b", classes)
                    fill_color = f"#{color_match[1]}" if color_match else "black"
                    fill_style = f' style="fill:{fill_color} !important;stroke:none !important"'
                parts.append(f'<path d="{d}"{fill_style}/>')
            if pattern == "ring_beam":
                color_match = re.search(r"drawing-line-color-([0-9a-fA-F]{6})\b", classes)
                dot_color = f"#{color_match[1]}" if color_match else "black"
                for px, py in paths[0][:-1]:
                    parts.append(
                        f'<circle cx="{origin_x + px * sample_scale:.6g}" '
                        f'cy="{origin_y - py * sample_scale:.6g}" '
                        f'r="{.4*layout_scale*u:.6g}" style="fill:{dot_color};stroke:none"/>'
                    )
            parts.append('</g>')
        elif is_line_legend:
            # Reuse the source annotation's exact CSS classes, so sample
            # thickness/dashes follow the drawing stylesheet automatically.
            sample_classes = f"line-legend-sample {escape(pattern, quote=True)}"
            start = (x + padding, row_y + row_height / 2)
            end = (x + swatch_width - padding, row_y + row_height / 2)
            if "dashed-arrows" in pattern.split():
                paths = []
                for points in _dashed_arrow_segments(start, end, units_per_mm=u):
                    d = "M" + " L".join(f"{px:.6g},{py:.6g}" for px, py in points)
                    paths.append(f'<path d="{d}"/>')
                parts.append(f'<g class="{sample_classes}">{"".join(paths)}</g>')
            else:
                parts.append(
                    f'<line class="{sample_classes}" '
                    f'x1="{start[0]:.6g}" x2="{end[0]:.6g}" '
                    f'y1="{start[1]:.6g}" y2="{end[1]:.6g}"/>'
                )
        else:
            parts.append(
                f'<rect class="material-legend-swatch" x="{x:.6g}" '
                f'y="{row_y:.6g}" width="{swatch_width:.6g}" '
                f'height="{row_height:.6g}" fill="{fill}"/>'
            )
            if pattern == "reinforced-concrete":
                # One reinforcement section per swatch, independent of the
                # repeating fill's origin and the legend's location/scale.
                left, right_bar = x+swatch_width*.25, x+swatch_width*.75
                top, bottom = row_y+row_height*.25, row_y+row_height*.75
                parts.append(
                    '<g class="material-legend-reinforcement">'
                    f'<rect x="{left:.6g}" y="{top:.6g}" '
                    f'width="{right_bar-left:.6g}" height="{bottom-top:.6g}" '
                    f'style="fill:none;stroke:black;stroke-width:{.15*layout_scale*u:.6g}"/>'
                )
                for bar_x, bar_y in ((left, top), (right_bar, top),
                                     (right_bar, bottom), (left, bottom)):
                    parts.append(
                        f'<circle cx="{bar_x:.6g}" cy="{bar_y:.6g}" '
                        f'r="{.4*layout_scale*u:.6g}" style="fill:black;stroke:none"/>'
                    )
                parts.append('</g>')
        if is_batting:
            batting_height = row_height * (0.70 if is_pavatex else 0.82)
            batting_scale = batting_height / 1.825
            batting_stroke_width = (0.06 if is_pavatex else 0.10) / batting_scale
            repeat_width = 0.73 * batting_scale
            repeat_count = max(1, int(swatch_width / repeat_width))
            batting_width = repeat_count * repeat_width
            batting_x = x + (swatch_width - batting_width) / 2
            batting_y = row_y + (row_height - batting_height) / 2
            batting_paths = "".join(
                (
                    f'<path d="{_BATTING_MARKER_PATH}" '
                    f'transform="translate({index * 0.73:.6g} 0)"/>'
                )
                for index in range(repeat_count)
            )
            batting_class = "material-legend-batting"
            if is_pavatex:
                batting_class += " material-legend-pavatex"
            parts.append(
                f'<g class="{batting_class}" '
                f'transform="translate({batting_x:.6g} {batting_y:.6g}) '
                f'scale({batting_scale:.6g})" '
                f'style="fill:none;stroke:black;'
                f'stroke-width:{batting_stroke_width:.6g}">'
                f"{batting_paths}</g>"
            )
        text_x = x + swatch_width + padding
        text_block_height = (len(lines) - 1) * line_height
        first_baseline = (
            row_y
            + (row_height - text_block_height) / 2
            + 1.35 * layout_scale * u
        )
        description_font_size = description_font_size_mm
        tspans = "".join(
            (
                f'<tspan x="{text_x:.6g}" '
                f'y="{first_baseline + index * line_height:.6g}" '
                f'style="font-size:{description_font_size:.6g}px">'
                f'{escape(line)}</tspan>'
            )
            for index, line in enumerate(lines)
        )
        parts.append(
            f'<text class="material-legend-description" '
            f'style="font-size:{description_font_size:.6g}px">'
            f'{tspans}</text>'
        )
        row_y += row_height
        if row_y < y + height - 1e-9:
            parts.append(
                f'<line class="right-panel-table-grid" x1="{x:.6g}" '
                f'y1="{row_y:.6g}" x2="{right:.6g}" y2="{row_y:.6g}"/>'
            )
    parts.append("</g>")
    return "\n    ".join(parts), height


def _room_legend_svg(
    table: Mapping[str, object],
    *,
    x: float,
    y: float,
    width: float,
    units_per_mm: float,
    layout_scale: float | None = None,
) -> tuple[str, float]:
    """Return one room-legend SVG table and its height in SVG units."""
    title = str(table.get("title", "ROOM LEGEND"))
    supplied_items = table.get("items", [])
    items = supplied_items if isinstance(supplied_items, list) else []
    width_mm = width / units_per_mm
    if layout_scale is None:
        layout_scale = min(1.0, width_mm / 90.0)
    title_height_mm = 12.0 * layout_scale
    heading_height_mm = 8.0 * layout_scale
    row_height_mm = 10.0 * layout_scale
    padding_mm = 2.0 * layout_scale
    has_window_area = any(
        isinstance(item, dict) and "window_area" in item
        for item in items
    )
    normalised_items: list[tuple[str, str, float, float]] = []
    for supplied_item in items:
        if not isinstance(supplied_item, dict):
            continue
        identifier = str(supplied_item.get("identifier", ""))
        description = str(supplied_item.get("description", ""))
        try:
            area = float(supplied_item.get("area", 0))
            item_window_area = float(supplied_item.get("window_area", 0))
        except (TypeError, ValueError):
            continue
        normalised_items.append(
            (identifier, description, area, item_window_area)
        )

    u = units_per_mm
    title_height = title_height_mm * u
    heading_height = heading_height_mm * u
    row_height = row_height_mm * u
    padding = padding_mm * u
    height = title_height + heading_height + len(normalised_items) * row_height
    right = x + width
    title_bottom = y + title_height
    heading_bottom = title_bottom + heading_height
    identifier_right = x + width * (0.17 if has_window_area else 0.21)
    description_right = x + width * (0.52 if has_window_area else 0.75)
    floor_area_right = x + width * 0.72 if has_window_area else right
    parts = [
        '<g class="right-panel-table room-legend">',
        (
            f'<rect class="right-panel-table-outline" x="{x:.6g}" '
            f'y="{y:.6g}" width="{width:.6g}" height="{height:.6g}"/>'
        ),
        (
            f'<text class="right-panel-table-title" x="{x + width / 2:.6g}" '
            f'y="{y + title_height / 2:.6g}" text-anchor="middle" '
            f'dominant-baseline="middle" '
            f'style="font-size:{5.5 * layout_scale:.6g}px">'
            f'{escape(title)}</text>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{x:.6g}" '
            f'y1="{title_bottom:.6g}" x2="{right:.6g}" '
            f'y2="{title_bottom:.6g}"/>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{x:.6g}" '
            f'y1="{heading_bottom:.6g}" x2="{right:.6g}" '
            f'y2="{heading_bottom:.6g}"/>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{identifier_right:.6g}" '
            f'y1="{title_bottom:.6g}" x2="{identifier_right:.6g}" '
            f'y2="{y + height:.6g}"/>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{description_right:.6g}" '
            f'y1="{title_bottom:.6g}" x2="{description_right:.6g}" '
            f'y2="{y + height:.6g}"/>'
        ),
    ]
    if has_window_area:
        parts.append(
            f'<line class="right-panel-table-grid" x1="{floor_area_right:.6g}" '
            f'y1="{title_bottom:.6g}" x2="{floor_area_right:.6g}" '
            f'y2="{y + height:.6g}"/>'
        )

    heading_y = title_bottom + heading_height / 2
    heading_font_size = 3.2 * layout_scale
    headings = [
        ("ČÍSLO", (x + identifier_right) / 2),
        ("POPIS", (identifier_right + description_right) / 2),
        ("PLOCHA", (description_right + floor_area_right) / 2),
    ]
    if has_window_area:
        headings.append(("PLOCHA OKEN", (floor_area_right + right) / 2))
    for text_value, text_x in headings:
        parts.append(
            f'<text class="room-legend-heading" x="{text_x:.6g}" '
            f'y="{heading_y:.6g}" text-anchor="middle" '
            f'dominant-baseline="middle" '
            f'style="font-size:{heading_font_size:.6g}px">'
            f'{text_value}</text>'
        )

    body_font_size = 4.0 * layout_scale
    row_y = heading_bottom
    for identifier, description, area, item_window_area in normalised_items:
        text_y = row_y + row_height / 2
        area_text = f"{area:.2f}".replace(".", ",") + " m²"
        row_parts = [
                f'<text class="room-legend-text" '
                f'x="{(x + identifier_right) / 2:.6g}" y="{text_y:.6g}" '
                f'text-anchor="middle" dominant-baseline="middle" '
                f'style="font-size:{body_font_size:.6g}px">'
                f'{escape(identifier)}</text>',
                f'<text class="room-legend-text" '
                f'x="{identifier_right + padding:.6g}" y="{text_y:.6g}" '
                f'dominant-baseline="middle" '
                f'style="font-size:{body_font_size:.6g}px">'
                f'{escape(description)}</text>',
                f'<text class="room-legend-text" '
                f'x="{(description_right + floor_area_right) / 2:.6g}" '
                f'y="{text_y:.6g}" '
                f'text-anchor="middle" dominant-baseline="middle" '
                f'style="font-size:{body_font_size:.6g}px">'
                f'{area_text}</text>',
        ]
        if has_window_area:
            percentage = 100 * item_window_area / area if area > 0 else 0
            window_area_text = (
                f"{item_window_area:.2f}".replace(".", ",")
                + " m² ("
                + f"{percentage:.1f}".replace(".", ",")
                + " %)"
            )
            row_parts.append(
                f'<text class="room-legend-text room-window-area" '
                f'x="{(floor_area_right + right) / 2:.6g}" '
                f'y="{text_y:.6g}" text-anchor="middle" '
                f'dominant-baseline="middle" '
                f'style="font-size:{3.4 * layout_scale:.6g}px">'
                f'{window_area_text}</text>'
            )
        parts.extend(row_parts)
        row_y += row_height
        if row_y < y + height - 1e-9:
            parts.append(
                f'<line class="right-panel-table-grid" x1="{x:.6g}" '
                f'y1="{row_y:.6g}" x2="{right:.6g}" y2="{row_y:.6g}"/>'
            )
    parts.append("</g>")
    return "\n    ".join(parts), height


def _lintel_legend_svg(
    table: Mapping[str, object],
    *,
    x: float,
    y: float,
    width: float,
    units_per_mm: float,
    layout_scale: float | None = None,
) -> tuple[str, float]:
    """Return one numbered lintel schedule and its SVG height."""
    title = str(table.get("title", "LEGENDA PŘEKLADŮ"))
    supplied_items = table.get("items", [])
    items = supplied_items if isinstance(supplied_items, list) else []
    width_mm = width / units_per_mm
    if layout_scale is None:
        layout_scale = min(1.0, width_mm / 90.0)

    normalised_items: list[tuple[str, float, float, int]] = []
    for supplied_item in items:
        if not isinstance(supplied_item, dict):
            continue
        try:
            number = str(supplied_item["number"])
            opening_width = float(supplied_item["width"])
            bearing = float(supplied_item["bearing"])
            count = int(supplied_item["count"])
        except (KeyError, TypeError, ValueError):
            continue
        normalised_items.append((number, opening_width, bearing, count))

    u = units_per_mm
    title_height = 12.0 * layout_scale * u
    heading_height = 8.0 * layout_scale * u
    row_height = 10.0 * layout_scale * u
    height = title_height + heading_height + len(normalised_items) * row_height
    right = x + width
    title_bottom = y + title_height
    heading_bottom = title_bottom + heading_height
    column_rights = (
        x + width * 0.22,
        x + width * 0.52,
        x + width * 0.82,
        right,
    )
    column_lefts = (x, *column_rights[:-1])
    column_centres = tuple(
        (left + right_edge) / 2
        for left, right_edge in zip(column_lefts, column_rights)
    )
    parts = [
        '<g class="right-panel-table lintel-legend">',
        (
            f'<rect class="right-panel-table-outline" x="{x:.6g}" '
            f'y="{y:.6g}" width="{width:.6g}" height="{height:.6g}"/>'
        ),
        (
            f'<text class="right-panel-table-title" '
            f'x="{x + width / 2:.6g}" '
            f'y="{y + title_height / 2:.6g}" text-anchor="middle" '
            f'dominant-baseline="middle" '
            f'style="font-size:{5.5 * layout_scale:.6g}px">'
            f'{escape(title)}</text>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{x:.6g}" '
            f'y1="{title_bottom:.6g}" x2="{right:.6g}" '
            f'y2="{title_bottom:.6g}"/>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{x:.6g}" '
            f'y1="{heading_bottom:.6g}" x2="{right:.6g}" '
            f'y2="{heading_bottom:.6g}"/>'
        ),
    ]
    for column_right in column_rights[:-1]:
        parts.append(
            f'<line class="right-panel-table-grid" '
            f'x1="{column_right:.6g}" y1="{title_bottom:.6g}" '
            f'x2="{column_right:.6g}" y2="{y + height:.6g}"/>'
        )

    heading_y = title_bottom + heading_height / 2
    heading_font_size = 2.8 * layout_scale
    for heading, centre in zip(
        ("OZNAČENÍ", "ŠÍŘKA", "ULOŽENÍ", "POČET"),
        column_centres,
    ):
        parts.append(
            f'<text class="lintel-legend-heading" x="{centre:.6g}" '
            f'y="{heading_y:.6g}" text-anchor="middle" '
            f'dominant-baseline="middle" '
            f'style="font-size:{heading_font_size:.6g}px">'
            f'{heading}</text>'
        )

    def millimetres(value: float) -> str:
        text = f"{value * 1000:.1f}".rstrip("0").rstrip(".")
        return text.replace(".", ",") + " mm"

    row_y = heading_bottom
    body_font_size = 3.4 * layout_scale
    symbol_radius = 3.6 * layout_scale * u
    symbol_stroke = 0.225 * layout_scale * u
    symbol_font_size = 2.7 * layout_scale
    for number, opening_width, bearing, count in normalised_items:
        centre_y = row_y + row_height / 2
        symbol_x = column_centres[0]
        parts.extend(
            (
                f'<circle class="lintel-legend-symbol" cx="{symbol_x:.6g}" '
                f'cy="{centre_y:.6g}" r="{symbol_radius:.6g}" '
                f'style="fill:white;stroke:black;'
                f'stroke-width:{symbol_stroke:.6g}"/>',
                f'<line class="lintel-legend-symbol-divider" '
                f'x1="{symbol_x - symbol_radius:.6g}" '
                f'y1="{centre_y:.6g}" '
                f'x2="{symbol_x + symbol_radius:.6g}" '
                f'y2="{centre_y:.6g}" '
                f'style="stroke:black;stroke-width:{symbol_stroke:.6g}"/>',
                f'<text class="lintel-legend-symbol-text" '
                f'x="{symbol_x:.6g}" '
                f'y="{centre_y - 1.275 * layout_scale * u:.6g}" '
                f'text-anchor="middle" dominant-baseline="middle" '
                f'style="font-size:{symbol_font_size:.6g}px">Př</text>',
                f'<text class="lintel-legend-symbol-text" '
                f'x="{symbol_x:.6g}" '
                f'y="{centre_y + 1.8 * layout_scale * u:.6g}" '
                f'text-anchor="middle" dominant-baseline="middle" '
                f'style="font-size:{symbol_font_size:.6g}px">'
                f'{escape(number)}</text>',
            )
        )
        for value, centre in zip(
            (millimetres(opening_width), millimetres(bearing), str(count)),
            column_centres[1:],
        ):
            parts.append(
                f'<text class="lintel-legend-text" x="{centre:.6g}" '
                f'y="{centre_y:.6g}" text-anchor="middle" '
                f'dominant-baseline="middle" '
                f'style="font-size:{body_font_size:.6g}px">'
                f'{escape(value)}</text>'
            )
        row_y += row_height
        if row_y < y + height - 1e-9:
            parts.append(
                f'<line class="right-panel-table-grid" x1="{x:.6g}" '
                f'y1="{row_y:.6g}" x2="{right:.6g}" '
                f'y2="{row_y:.6g}"/>'
            )
    parts.append("</g>")
    return "\n    ".join(parts), height


def _notes_svg(
    table: Mapping[str, object],
    *,
    x: float,
    y: float,
    width: float,
    units_per_mm: float,
    layout_scale: float | None = None,
) -> tuple[str, float]:
    """Return one automatically wrapped notes section and its SVG height."""
    title = str(table.get("title", "POZNÁMKY"))
    supplied_items = table.get("items", [])
    items = supplied_items if isinstance(supplied_items, list) else []
    width_mm = width / units_per_mm
    if layout_scale is None:
        layout_scale = min(1.0, width_mm / 90.0)
    requested_layout_scale = table.get("layout_scale")
    if (
        isinstance(requested_layout_scale, (int, float))
        and not isinstance(requested_layout_scale, bool)
        and requested_layout_scale > 0
    ):
        layout_scale = min(layout_scale, float(requested_layout_scale))

    body_font_size = 3.2 * layout_scale
    padding_mm = 2.0 * layout_scale
    bullet_indent_mm = 3.5 * layout_scale
    line_height_mm = 4.4 * layout_scale
    item_gap_mm = 1.5 * layout_scale
    available_text_width_mm = max(
        1.0,
        width_mm - 2 * padding_mm - bullet_indent_mm,
    )
    approximate_character_width_mm = max(0.1, body_font_size * 0.55)
    wrap_width = max(
        12,
        int(available_text_width_mm / approximate_character_width_mm),
    )

    normalised_items: list[tuple[list[str], bool, bool]] = []
    for supplied_item in items:
        if not isinstance(supplied_item, dict):
            continue
        is_heading = "heading" in supplied_item
        text = str(supplied_item.get("heading" if is_heading else "text", ""))
        is_bold = text.startswith("**") and text.endswith("**") and len(text) > 4
        if is_bold:
            text = text[2:-2]
        lines: list[str] = []
        for paragraph in text.splitlines() or [""]:
            lines.extend(
                wrap(
                    paragraph,
                    width=wrap_width,
                    break_long_words=False,
                    break_on_hyphens=False,
                )
                or [""]
            )
        normalised_items.append((lines, is_heading, is_bold))

    u = units_per_mm
    title_height = 11.0 * layout_scale * u
    padding = padding_mm * u
    bullet_indent = bullet_indent_mm * u
    line_height = line_height_mm * u
    item_gap = item_gap_mm * u
    body_height = (
        2 * padding
        + sum(len(lines) * line_height for lines, _, _ in normalised_items)
        + max(0, len(normalised_items) - 1) * item_gap
    )
    height = title_height + body_height
    right = x + width
    title_bottom = y + title_height
    parts = [
        '<g class="right-panel-table notes-section">',
        (
            f'<rect class="right-panel-table-outline" x="{x:.6g}" '
            f'y="{y:.6g}" width="{width:.6g}" height="{height:.6g}"/>'
        ),
        (
            f'<text class="right-panel-table-title" '
            f'x="{x + width / 2:.6g}" '
            f'y="{y + title_height / 2:.6g}" text-anchor="middle" '
            f'dominant-baseline="middle" '
            f'style="font-size:{5.0 * layout_scale:.6g}px">'
            f'{escape(title)}</text>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{x:.6g}" '
            f'y1="{title_bottom:.6g}" x2="{right:.6g}" '
            f'y2="{title_bottom:.6g}"/>'
        ),
    ]

    item_y = title_bottom + padding
    for lines, is_heading, is_bold in normalised_items:
        first_baseline = item_y + 0.8 * line_height
        text_x = x + padding + (0 if is_heading else bullet_indent)
        if not is_heading:
            parts.append(
                f'<text class="notes-bullet" x="{x + padding:.6g}" '
                f'y="{first_baseline:.6g}" dominant-baseline="auto" '
                f'style="font-size:{body_font_size:.6g}px">•</text>'
            )
        tspans = "".join(
            (
                f'<tspan x="{text_x:.6g}" '
                f'y="{first_baseline + index * line_height:.6g}" '
                f'style="font-size:{body_font_size:.6g}px">'
                f'{escape(line)}</tspan>'
            )
            for index, line in enumerate(lines)
        )
        text_class = "notes-heading" if is_heading else "notes-text"
        weight = "font-weight:bold;" if is_heading or is_bold else ""
        parts.append(f'<text class="{text_class}" style="{weight}font-size:{body_font_size:.6g}px">{tspans}</text>')
        item_y += len(lines) * line_height + item_gap

    parts.append("</g>")
    return "\n    ".join(parts), height


def _miako_beam_schedule_svg(
    table: Mapping[str, object],
    *,
    x: float,
    y: float,
    width: float,
    units_per_mm: float,
    layout_scale: float | None = None,
) -> tuple[str, float]:
    """Return one MIAKO beam schedule and its SVG height."""
    title = str(table.get("title", "SPECIFIKACE MIAKO NOSNÍKŮ"))
    supplied_items = table.get("items", [])
    items = supplied_items if isinstance(supplied_items, list) else []
    width_mm = width / units_per_mm
    if layout_scale is None:
        layout_scale = min(1.0, width_mm / 50.0)

    normalised_items: list[tuple[str, int, int]] = []
    for supplied_item in items:
        if not isinstance(supplied_item, dict):
            continue
        try:
            location = str(supplied_item["location"])
            length = int(supplied_item["length"])
            count = int(supplied_item["count"])
        except (KeyError, TypeError, ValueError):
            continue
        normalised_items.append((location, length, count))

    u = units_per_mm
    title_height = 11.0 * layout_scale * u
    heading_height = 8.0 * layout_scale * u
    row_height = 8.0 * layout_scale * u
    height = title_height + heading_height + len(normalised_items) * row_height
    right = x + width
    title_bottom = y + title_height
    heading_bottom = title_bottom + heading_height
    column_rights = (
        x + width * 0.55,
        x + width * 0.80,
        right,
    )
    column_lefts = (x, *column_rights[:-1])
    column_centres = tuple(
        (left + right_edge) / 2
        for left, right_edge in zip(column_lefts, column_rights)
    )
    parts = [
        '<g class="right-panel-table miako-beam-schedule">',
        (
            f'<rect class="right-panel-table-outline" x="{x:.6g}" '
            f'y="{y:.6g}" width="{width:.6g}" height="{height:.6g}"/>'
        ),
        (
            f'<text class="right-panel-table-title" '
            f'x="{x + width / 2:.6g}" '
            f'y="{y + title_height / 2:.6g}" text-anchor="middle" '
            f'dominant-baseline="middle" '
            f'style="font-size:{5.0 * layout_scale:.6g}px">'
            f'{escape(title)}</text>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{x:.6g}" '
            f'y1="{title_bottom:.6g}" x2="{right:.6g}" '
            f'y2="{title_bottom:.6g}"/>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{x:.6g}" '
            f'y1="{heading_bottom:.6g}" x2="{right:.6g}" '
            f'y2="{heading_bottom:.6g}"/>'
        ),
    ]
    for column_right in column_rights[:-1]:
        parts.append(
            f'<line class="right-panel-table-grid" '
            f'x1="{column_right:.6g}" y1="{title_bottom:.6g}" '
            f'x2="{column_right:.6g}" y2="{y + height:.6g}"/>'
        )

    heading_y = title_bottom + heading_height / 2
    heading_font_size = 2.8 * layout_scale
    for heading, centre in zip(
        ("UMÍSTĚNÍ", "DÉLKA", "POČET"),
        column_centres,
    ):
        parts.append(
            f'<text class="miako-beam-schedule-heading" '
            f'x="{centre:.6g}" y="{heading_y:.6g}" '
            f'text-anchor="middle" dominant-baseline="middle" '
            f'style="font-size:{heading_font_size:.6g}px">'
            f'{heading}</text>'
        )

    row_y = heading_bottom
    body_font_size = 3.4 * layout_scale
    for location, length, count in normalised_items:
        centre_y = row_y + row_height / 2
        for column_index, (value, centre) in enumerate(
            zip((location, str(length), str(count)), column_centres)
        ):
            text_anchor = "start" if column_index == 0 else "middle"
            text_x = (
                column_lefts[0] + 1.5 * layout_scale * u
                if column_index == 0
                else centre
            )
            parts.append(
                f'<text class="miako-beam-schedule-text" '
                f'x="{text_x:.6g}" y="{centre_y:.6g}" '
                f'text-anchor="{text_anchor}" dominant-baseline="middle" '
                f'style="font-size:{body_font_size:.6g}px">'
                f'{escape(value)}</text>'
            )
        row_y += row_height
        if row_y < y + height - 1e-9:
            parts.append(
                f'<line class="right-panel-table-grid" x1="{x:.6g}" '
                f'y1="{row_y:.6g}" x2="{right:.6g}" '
                f'y2="{row_y:.6g}"/>'
            )
    parts.append("</g>")
    return "\n    ".join(parts), height


def _timber_schedule_svg(
    table: Mapping[str, object],
    *,
    x: float,
    y: float,
    width: float,
    units_per_mm: float,
    layout_scale: float | None = None,
) -> tuple[str, float]:
    """Return one structural-timber schedule and its SVG height."""
    title = str(table.get("title", "SPECIFIKACE PRVKŮ KROVU"))
    supplied_items = table.get("items", [])
    items = supplied_items if isinstance(supplied_items, list) else []
    width_mm = width / units_per_mm
    if layout_scale is None:
        layout_scale = min(1.0, width_mm / 100.0)
    requested_layout_scale = table.get("layout_scale")
    if (
        isinstance(requested_layout_scale, (int, float))
        and not isinstance(requested_layout_scale, bool)
        and requested_layout_scale > 0
    ):
        layout_scale = min(layout_scale, float(requested_layout_scale))

    normalised_items: list[
        tuple[str, str, str, int, int, int, int, str | None, str | None]
    ] = []
    for supplied_item in items:
        if not isinstance(supplied_item, dict):
            continue
        try:
            mark = str(supplied_item["mark"])
            name = str(supplied_item["name"])
            member_width = int(supplied_item["width"])
            member_height = int(supplied_item["height"])
            length = int(supplied_item["length"])
            count = int(supplied_item["count"])
        except (KeyError, TypeError, ValueError):
            continue
        pattern_value = supplied_item.get("pattern")
        color_value = supplied_item.get("color")
        material_value = supplied_item.get("material", "")
        material = material_value if isinstance(material_value, str) else ""
        pattern = pattern_value if isinstance(pattern_value, str) else None
        color = color_value if isinstance(color_value, str) else None
        normalised_items.append(
            (
                mark,
                name,
                material,
                member_width,
                member_height,
                length,
                count,
                pattern,
                color,
            )
        )

    u = units_per_mm
    title_height = 11.0 * layout_scale * u
    heading_height = 8.0 * layout_scale * u
    row_height = 7.5 * layout_scale * u
    height = (
        title_height
        + heading_height
        + (len(normalised_items) + 1) * row_height
    )
    right = x + width
    title_bottom = y + title_height
    heading_bottom = title_bottom + heading_height
    column_rights = (
        x + width * 0.11,
        x + width * 0.42,
        x + width * 0.52,
        x + width * 0.595,
        x + width * 0.67,
        x + width * 0.77,
        x + width * 0.83,
        x + width * 0.915,
        right,
    )
    column_lefts = (x, *column_rights[:-1])
    column_centres = tuple(
        (left + right_edge) / 2
        for left, right_edge in zip(column_lefts, column_rights)
    )
    parts = [
        '<g class="right-panel-table timber-schedule">',
        (
            f'<rect class="right-panel-table-outline" x="{x:.6g}" '
            f'y="{y:.6g}" width="{width:.6g}" height="{height:.6g}"/>'
        ),
        (
            f'<text class="right-panel-table-title" '
            f'x="{x + width / 2:.6g}" '
            f'y="{y + title_height / 2:.6g}" text-anchor="middle" '
            f'dominant-baseline="middle" '
            f'style="font-size:{5.0 * layout_scale:.6g}px">'
            f'{escape(title)}</text>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{x:.6g}" '
            f'y1="{title_bottom:.6g}" x2="{right:.6g}" '
            f'y2="{title_bottom:.6g}"/>'
        ),
        (
            f'<line class="right-panel-table-grid" x1="{x:.6g}" '
            f'y1="{heading_bottom:.6g}" x2="{right:.6g}" '
            f'y2="{heading_bottom:.6g}"/>'
        ),
    ]
    for column_right in column_rights[:-1]:
        parts.append(
            f'<line class="right-panel-table-grid" '
            f'x1="{column_right:.6g}" y1="{title_bottom:.6g}" '
            f'x2="{column_right:.6g}" y2="{y + height:.6g}"/>'
        )

    heading_y = title_bottom + heading_height / 2
    heading_font_size = 2.6 * layout_scale
    for heading, centre in zip(
        (
            "OZNAČENÍ",
            "NÁZEV",
            "Material",
            "ŠÍŘKA",
            "VÝŠKA",
            "DÉLKA",
            "POČET",
            "m³/kus",
            "m³",
        ),
        column_centres,
    ):
        parts.append(
            f'<text class="timber-schedule-heading" x="{centre:.6g}" '
            f'y="{heading_y:.6g}" text-anchor="middle" '
            f'dominant-baseline="middle" '
            f'style="font-size:{heading_font_size:.6g}px">'
            f'{heading}</text>'
        )

    row_y = heading_bottom
    body_font_size = 2.9 * layout_scale
    total_volume = 0.0

    def format_volume(value: float) -> str:
        return f"{value:.3f}".replace(".", ",")

    for (
        mark,
        name,
        material,
        member_width,
        member_height,
        length,
        count,
        pattern,
        color,
    ) in normalised_items:
        volume_per_piece = member_width * member_height * length / 1_000_000_000
        row_volume = volume_per_piece * count
        total_volume += row_volume
        centre_y = row_y + row_height / 2
        if color is not None:
            swatch_inset = 0.55 * layout_scale * u
            swatch_fill = (
                f"url(#{_tinted_pattern_id(pattern, color)})"
                if pattern is not None
                else color
            )
            parts.append(
                f'<rect class="timber-schedule-swatch" '
                f'x="{x + swatch_inset:.6g}" '
                f'y="{row_y + swatch_inset:.6g}" '
                f'width="{column_rights[0] - x - 2 * swatch_inset:.6g}" '
                f'height="{row_height - 2 * swatch_inset:.6g}" '
                f'fill="{swatch_fill}"/>'
            )
        else:
            parts.append(
                f'<text class="timber-schedule-text" '
                f'x="{column_centres[0]:.6g}" y="{centre_y:.6g}" '
                f'text-anchor="middle" dominant-baseline="middle" '
                f'style="font-size:{body_font_size:.6g}px">'
                f'{escape(mark)}</text>'
            )
        values = (
            name,
            material,
            str(member_width),
            str(member_height),
            str(length),
            str(count),
            format_volume(volume_per_piece),
            format_volume(row_volume),
        )
        for column_index, (value, centre) in enumerate(
            zip(values, column_centres[1:]),
            start=1,
        ):
            text_anchor = "start" if column_index == 1 else "middle"
            text_x = (
                column_lefts[column_index] + 1.5 * layout_scale * u
                if column_index == 1
                else centre
            )
            parts.append(
                f'<text class="timber-schedule-text" x="{text_x:.6g}" '
                f'y="{centre_y:.6g}" text-anchor="{text_anchor}" '
                f'dominant-baseline="middle" '
                f'style="font-size:{body_font_size:.6g}px">'
                f'{escape(value)}</text>'
            )
        row_y += row_height
        if row_y < y + height - 1e-9:
            parts.append(
                f'<line class="right-panel-table-grid" x1="{x:.6g}" '
                f'y1="{row_y:.6g}" x2="{right:.6g}" '
                f'y2="{row_y:.6g}"/>'
            )

    total_centre_y = row_y + row_height / 2
    parts.extend(
        (
            f'<text class="timber-schedule-total" '
            f'x="{column_lefts[1] + 1.5 * layout_scale * u:.6g}" '
            f'y="{total_centre_y:.6g}" text-anchor="start" '
            f'dominant-baseline="middle" '
            f'style="font-size:{body_font_size:.6g}px;font-weight:bold">'
            "CELKEM</text>",
            f'<text class="timber-schedule-total" '
            f'x="{column_centres[-1]:.6g}" y="{total_centre_y:.6g}" '
            f'text-anchor="middle" dominant-baseline="middle" '
            f'style="font-size:{body_font_size:.6g}px;font-weight:bold">'
            f'{format_volume(total_volume)}</text>',
        )
    )
    parts.append("</g>")
    return "\n    ".join(parts), height


def _timber_schedule_member_styles(
    drawing_properties: Mapping[str, object],
) -> dict[str, dict[str, object]]:
    """Return drawing-only timber appearances persisted by schedules."""
    try:
        tables = json.loads(
            str(drawing_properties.get("RightPanelTables", "[]"))
        )
    except (TypeError, ValueError, json.JSONDecodeError):
        return {}
    if not isinstance(tables, list):
        return {}
    styles = {}
    for table in tables:
        if not isinstance(table, dict) or table.get("kind") != "timber_schedule":
            continue
        items = table.get("items", [])
        if not isinstance(items, list):
            continue
        selected = table.get("styled_member_guids")
        if selected is not None:
            if not isinstance(selected, list):
                continue
            selected = {global_id for global_id in selected if isinstance(global_id, str)}
        for item in items:
            if not isinstance(item, dict):
                continue
            pattern = item.get("pattern")
            color = item.get("color")
            drawing_order = item.get("drawing_order")
            member_guids = item.get("member_guids", [])
            if not isinstance(member_guids, list):
                continue
            for global_id in member_guids:
                if isinstance(global_id, str):
                    if selected is not None and global_id not in selected:
                        continue
                    style: dict[str, object] = {}
                    if isinstance(color, str):
                        style["color"] = color
                    if isinstance(pattern, str) and isinstance(color, str):
                        style["pattern"] = pattern
                    if isinstance(drawing_order, int) and not isinstance(
                        drawing_order, bool
                    ):
                        style["drawing_order"] = drawing_order
                    if style:
                        styles[global_id] = style
    return styles


def _postprocess_right_panel(
    svg_path: Path,
    drawing_properties: Mapping[str, object],
) -> None:
    """Expand a drawing sheet and append its persisted right-side tables."""
    try:
        panel_width_mm = float(drawing_properties.get("RightPanelWidth", 0))
    except (TypeError, ValueError):
        return
    if panel_width_mm <= 0:
        return

    try:
        tables = json.loads(str(drawing_properties.get("RightPanelTables", "[]")))
    except (TypeError, ValueError, json.JSONDecodeError):
        tables = []
    if not isinstance(tables, list):
        tables = []
    # Legend samples always use ALL row appearances, even when the diagram
    # styles only a selected subset of those members.
    table_patterns = set()
    for table in tables:
        if not isinstance(table, dict) or table.get("kind") != "timber_schedule":
            continue
        items = table.get("items", [])
        if not isinstance(items, list):
            continue
        for item in items:
            if (isinstance(item, dict) and isinstance(item.get("pattern"), str)
                    and isinstance(item.get("color"), str)):
                table_patterns.add((item["pattern"], item["color"]))
    _inject_tinted_drawing_patterns(svg_path, table_patterns)

    svg = svg_path.read_text(encoding="utf-8")
    if 'class="right-side-panel"' in svg:
        return
    root = re.search(r"<svg\b(?P<attrs>[^>]*)>", svg)
    if root is None:
        return
    attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', root["attrs"]))
    try:
        view_x, view_y, view_width, view_height = (
            float(value)
            for value in re.split(r"[,\s]+", attributes["viewBox"].strip())
        )
    except (KeyError, TypeError, ValueError):
        return
    width_match = re.fullmatch(
        rf"\s*(?P<value>{_SVG_NUMBER})mm\s*",
        attributes.get("width", ""),
    )
    if width_match is None:
        return
    physical_width_mm = float(width_match["value"])
    if physical_width_mm <= 0 or view_width <= 0:
        return
    units_per_mm = view_width / physical_width_mm
    panel_width = panel_width_mm * units_per_mm
    horizontal_margin_mm = 2.0
    vertical_margin_mm = 5.0
    horizontal_margin = horizontal_margin_mm * units_per_mm
    vertical_margin = vertical_margin_mm * units_per_mm
    table_gap = 5.0 * units_per_mm
    panel_x = view_x + view_width
    table_x = panel_x + horizontal_margin
    table_width = panel_width - 2 * horizontal_margin
    legend_scale = min(
        1.0,
        max(0.0, (panel_width_mm - 10.0) / 90.0),
    )
    if drawing_properties.get("RightPanelTextScale") is not None:
        legend_scale = _number(drawing_properties["RightPanelTextScale"], "right_panel_text_scale")
        if not 0 < legend_scale <= 1:
            raise ValueError("right_panel_text_scale must be greater than zero and at most one")

    table_y = view_y + vertical_margin
    table_parts = []
    for table in tables:
        if not isinstance(table, dict):
            continue
        table_renderer = {
            "material_legend": _material_legend_svg,
            "line_legend": _material_legend_svg,
            "symbol_legend": _material_legend_svg,
            "room_legend": _room_legend_svg,
            "lintel_legend": _lintel_legend_svg,
            "notes": _notes_svg,
            "miako_beam_schedule": _miako_beam_schedule_svg,
            "timber_schedule": _timber_schedule_svg,
        }.get(table.get("kind"))
        if table_renderer is None:
            continue
        table_svg, table_height = table_renderer(
            table,
            x=table_x,
            y=table_y,
            width=table_width,
            units_per_mm=units_per_mm,
            layout_scale=legend_scale,
        )
        table_parts.append(table_svg)
        table_y += table_height + table_gap

    required_height = (
        table_y - table_gap + vertical_margin
        if table_parts
        else view_y + view_height
    )
    new_view_height = max(view_height, required_height - view_y)
    new_physical_height_mm = new_view_height / units_per_mm
    new_physical_width_mm = physical_width_mm + panel_width_mm
    new_view_width = view_width + panel_width

    updated_root = root.group(0)
    updated_root = re.sub(
        r'\bwidth="[^"]*"',
        f'width="{new_physical_width_mm:g}mm"',
        updated_root,
        count=1,
    )
    updated_root = re.sub(
        r'\bheight="[^"]*"',
        f'height="{new_physical_height_mm:g}mm"',
        updated_root,
        count=1,
    )
    updated_root = re.sub(
        r'\bviewBox="[^"]*"',
        f'viewBox="{view_x:g} {view_y:g} {new_view_width:g} {new_view_height:g}"',
        updated_root,
        count=1,
    )
    svg = f"{svg[:root.start()]}{updated_root}{svg[root.end():]}"

    closing_svg = svg.rfind("</svg>")
    if closing_svg < 0:
        return
    tables_svg = "\n    ".join(table_parts)
    panel = (
        '  <g class="right-side-panel">\n'
        f'    <rect class="right-side-panel-background" x="{panel_x:.6g}" '
        f'y="{view_y:.6g}" width="{panel_width:.6g}" '
        f'height="{new_view_height:.6g}"/>\n'
        f'    <line class="right-side-panel-separator" x1="{panel_x:.6g}" '
        f'y1="{view_y:.6g}" x2="{panel_x:.6g}" '
        f'y2="{view_y + new_view_height:.6g}"/>\n'
        f'    {tables_svg}\n'
        "  </g>\n"
    )
    svg = f"{svg[:closing_svg]}{panel}{svg[closing_svg:]}"
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_elevation_furniture_labels(svg_path: Path) -> None:
    """Keep visible furniture labels above elevation linework and surfaces."""
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="furniture-elevation-label-overlays"' in svg:
        return

    visible_products: set[str] = set()
    for match in re.finditer(
        r"<g\b(?P<attrs>[^>]*)>(?P<body>.*?)</g>",
        svg,
        re.DOTALL,
    ):
        attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"])
        )
        product_guid = attributes.get("ifc:guid")
        if product_guid is None:
            continue
        if re.search(
            r"<(?:path\b[^>]*\bd=|line\b|polyline\b|polygon\b|"
            r"circle\b|ellipse\b|rect\b)",
            match["body"],
        ):
            visible_products.add(product_guid)

    # SHAPELY may emit a visible surface path followed by an empty product
    # group. Resolve its CSS-safe GlobalId against the selected label owners.
    aliases: dict[str, set[str]] = {}
    for classes in re.findall(r'\bclass="([^"]*)"', svg):
        for token in classes.split():
            if token.startswith("furniture-owner-"):
                owner = token.removeprefix("furniture-owner-")
                for alias in (owner, owner.replace("$", "").replace("_", "")):
                    aliases.setdefault(alias, set()).add(owner)
    content = re.sub(r"<defs\b[^>]*>.*?</defs>", "", svg, flags=re.DOTALL)
    for match in re.finditer(r"<(?:path|polygon)\b[^>]*>", content):
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', match[0]))
        classes = attributes.get("class", "").split()
        if "surface" not in classes or not (attributes.get("d") or attributes.get("points")) \
                or re.search(r"(?:^|;)\s*display\s*:\s*none\b", attributes.get("style", "")):
            continue
        for token in classes:
            if token.startswith("GlobalId-"):
                owners = aliases.get(token.removeprefix("GlobalId-"), set())
                if len(owners) == 1:
                    visible_products.update(owners)

    visible_labels: list[str] = []

    def remove_or_collect_label(match: re.Match[str]) -> str:
        text_svg = match.group(0)
        classes = {
            class_name
            for class_value in re.findall(r'\bclass="([^"]*)"', text_svg)
            for class_name in class_value.split()
        }
        if "furniture-elevation-label" not in classes:
            return text_svg
        owner_class = next(
            (
                class_name
                for class_name in classes
                if class_name.startswith("furniture-owner-")
            ),
            None,
        )
        if (
            owner_class is not None
            and owner_class.removeprefix("furniture-owner-")
            in visible_products
        ):
            visible_labels.append(text_svg.strip())
        return ""

    svg = re.sub(
        r"<text\b(?P<attrs>[^>]*?)(?<!/)>.*?</text>",
        remove_or_collect_label,
        svg,
        flags=re.DOTALL,
    )
    if not visible_labels:
        svg_path.write_text(svg, encoding="utf-8")
        return

    closing_svg = svg.rfind("</svg>")
    if closing_svg < 0:
        return
    labels = "\n".join(
        "    " + label.replace("\n", "\n    ")
        for label in visible_labels
    )
    overlays = (
        '  <g class="furniture-elevation-label-overlays">\n'
        f"{labels}\n"
        "  </g>\n"
    )
    svg = f"{svg[:closing_svg]}{overlays}{svg[closing_svg:]}"
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_hexagon_marker_overlays(svg_path: Path) -> None:
    """Move complete elevation hexagon markers above all model geometry."""
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="hexagon-marker-overlays' in svg:
        return

    leaders: list[str] = []

    def remove_or_collect_leader(match: re.Match[str]) -> str:
        element = match.group(0)
        classes = {
            class_name
            for class_value in re.findall(r'\bclass="([^"]*)"', element)
            for class_name in class_value.split()
        }
        if "hexagon-marker-leader" not in classes:
            return element
        leaders.append(element.strip())
        return ""

    svg = re.sub(
        r"<line\b[^>]*(?:/>|>\s*</line>)",
        remove_or_collect_leader,
        svg,
        flags=re.DOTALL,
    )

    markers: list[str] = []

    def remove_or_collect_marker(match: re.Match[str]) -> str:
        element = match.group(0)
        classes = {
            class_name
            for class_value in re.findall(r'\bclass="([^"]*)"', element)
            for class_name in class_value.split()
        }
        if "hexagon-marker" not in classes:
            return element
        markers.append(element.strip())
        return ""

    # Rendered fixed symbols are simple, non-nested groups.  Restricting the
    # match accordingly avoids disturbing drawing layers and SVG definitions.
    svg = re.sub(
        r"<g\b[^>]*>(?:(?!<g\b|</g>).)*</g>",
        remove_or_collect_marker,
        svg,
        flags=re.DOTALL,
    )
    if not leaders and not markers:
        return

    closing_svg = svg.rfind("</svg>")
    if closing_svg < 0:
        return
    contents = "\n".join(
        "    " + element.replace("\n", "\n    ")
        for element in (*leaders, *markers)
    )
    overlays = (
        '  <g class="hexagon-marker-overlays '
        'target-view-ELEVATIONVIEW">\n'
        f"{contents}\n"
        "  </g>\n"
    )
    svg = f"{svg[:closing_svg]}{overlays}{svg[closing_svg:]}"
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_note_overlays(svg_path: Path) -> None:
    """Move note leaders and text above all model geometry."""
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="note-overlays' in svg:
        return

    leaders: list[str] = []

    def remove_or_collect_leader(match: re.Match[str]) -> str:
        element = match.group(0)
        classes = {
            class_name
            for class_value in re.findall(r'\bclass="([^"]*)"', element)
            for class_name in class_value.split()
        }
        if "note-leader" not in classes:
            return element
        leaders.append(element.strip())
        return ""

    svg = re.sub(
        r"<line\b[^>]*(?:/>|>\s*</line>)",
        remove_or_collect_leader,
        svg,
        flags=re.DOTALL,
    )

    texts: list[str] = []

    def remove_or_collect_text(match: re.Match[str]) -> str:
        element = match.group(0)
        classes = {
            class_name
            for class_value in re.findall(r'\bclass="([^"]*)"', element)
            for class_name in class_value.split()
        }
        if "note-text" not in classes:
            return element
        texts.append(element.strip())
        return ""

    svg = re.sub(
        r"<text\b(?P<attrs>[^>]*?)(?<!/)>.*?</text>",
        remove_or_collect_text,
        svg,
        flags=re.DOTALL,
    )
    if not leaders and not texts:
        return

    closing_svg = svg.rfind("</svg>")
    if closing_svg < 0:
        return
    contents = "\n".join(
        "    " + element.replace("\n", "\n    ")
        for element in (*leaders, *texts)
    )
    overlays = (
        '  <g class="note-overlays">\n'
        f"{contents}\n"
        "  </g>\n"
    )
    svg = f"{svg[:closing_svg]}{overlays}{svg[closing_svg:]}"
    svg_path.write_text(svg, encoding="utf-8")


def _postprocess_cut_symbol_overlays(svg_path: Path) -> None:
    """Keep section lines, endpoint arrows and letters above plan geometry."""
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="cut-symbol-overlays"' in svg:
        return
    elements: list[str] = []

    def collect(match: re.Match[str]) -> str:
        element = match.group(0)
        classes = {
            word
            for value in re.findall(r'\bclass="([^"]*)"', element)
            for word in value.split()
        }
        if not classes.intersection({"cut-symbol-line", "cut-symbol-arrow", "cut-symbol-text"}):
            return element
        elements.append(element.strip())
        return ""

    updated = re.sub(
        r"<(?:line|polyline|path)\b[^>]*(?:/>|>\s*</(?:line|polyline|path)>)"
        r"|<text\b[^>]*?(?<!/)>.*?</text>",
        collect, svg, flags=re.DOTALL,
    )
    closing = updated.rfind("</svg>")
    if not elements or closing < 0:
        return
    overlay = '  <g class="cut-symbol-overlays">\n' + "\n".join(elements) + "\n  </g>\n"
    svg_path.write_text(updated[:closing] + overlay + updated[closing:], encoding="utf-8")


def _postprocess_foreground_annotations(svg_path: Path) -> None:
    """Keep explicitly marked native route primitives above model fills and opening masks."""
    svg = svg_path.read_text(encoding="utf-8")
    if "drawing-foreground" not in svg or 'class="drawing-foreground-layer"' in svg:
        return
    elements: list[str] = []

    def collect(match: re.Match[str]) -> str:
        element = match.group(0)
        classes = re.search(r'\bclass="([^"]*)"', element)
        if not classes or "drawing-foreground" not in classes[1].split():
            return element
        elements.append(element.strip())
        return ""

    updated = re.sub(
        r"<(?:line|polyline|path|circle|ellipse|polygon)\b[^>]*"
        r"(?:/>|>\s*</(?:line|polyline|path|circle|ellipse|polygon)>)",
        collect, svg, flags=re.DOTALL,
    )
    closing = updated.rfind("</svg>")
    if not elements or closing < 0:
        return
    overlay = ('  <g class="drawing-foreground-layer">\n'
               + "\n".join(elements) + "\n  </g>\n")
    svg_path.write_text(updated[:closing]+overlay+updated[closing:], encoding="utf-8")


def _postprocess_electrical_symbol_overlays(svg_path: Path) -> None:
    """Paint complete light, switch and socket symbols above model masks and cable routes."""
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="electrical-symbol-overlays"' in svg:
        return
    symbol_classes = {"light-symbol", "switch-symbol", "socket-symbol"}
    elements: list[str] = []

    def collect(match: re.Match[str]) -> str:
        element = match.group(0)
        classes = re.search(r'\bclass="([^"]*)"', element)
        if not classes or not symbol_classes.intersection(classes[1].split()):
            return element
        elements.append(element.strip())
        return ""

    updated = re.sub(
        r"<(?:line|polyline|path|circle|ellipse|polygon)\b[^>]*"
        r"(?:/>|>\s*</(?:line|polyline|path|circle|ellipse|polygon)>)",
        collect, svg, flags=re.DOTALL,
    )
    closing = updated.rfind("</svg>")
    if not elements or closing < 0:
        return
    overlay = ('  <g class="electrical-symbol-overlays">\n'
               + "\n".join(elements) + "\n  </g>\n")
    svg_path.write_text(updated[:closing]+overlay+updated[closing:], encoding="utf-8")


def _postprocess_change_floor_symbol_overlays(svg_path: Path) -> None:
    """Move complete floor-change symbols above model geometry and masks."""
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="change-floor-symbol-overlays"' in svg:
        return
    elements: list[str] = []

    def collect(match: re.Match[str]) -> str:
        element = match.group(0)
        attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', element))
        if "change-floor-symbol" not in attributes.get("class", "").split():
            return element
        elements.append(element.strip())
        return ""

    updated = re.sub(
        r"<(?:line|polyline|path|circle|ellipse|polygon)\b[^>]*"
        r"(?:/>|>\s*</(?:line|polyline|path|circle|ellipse|polygon)>)",
        collect, svg, flags=re.DOTALL,
    )
    closing = updated.rfind("</svg>")
    if not elements or closing < 0:
        return
    overlay = ('  <g class="change-floor-symbol-overlays">\n'
               + "\n".join(elements) + "\n  </g>\n")
    svg_path.write_text(updated[:closing] + overlay + updated[closing:], encoding="utf-8")


def _postprocess_dimension_overlays(svg_path: Path) -> None:
    """Move native dimension lines, labels and extensions above model fills."""
    # This shared pass runs for plans AND elevations. Do not leave label
    # centring dependent on the plan-only door/wall postprocessing.
    _postprocess_dimension_labels(svg_path)
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="dimension-overlays"' in svg:
        return
    elements: list[str] = []
    dimension_classes = {
        "PredefinedType-DIMENSION", "DIMENSION", "dimension-extension",
        "PredefinedType-ANGLE", "ANGLE", "angle-reference",
        "elevation-dimension",
    }

    def collect(match: re.Match[str]) -> str:
        element = match.group(0)
        classes = {
            token
            for value in re.findall(r'\bclass="([^"]*)"', element)
            for token in value.split()
        }
        if not classes.intersection(dimension_classes):
            return element
        elements.append(element.strip())
        return ""

    # Bonsai emits these annotations as flat SVG primitives. Keep complete
    # text elements (including tspans/transforms), not just their label spans.
    # Skip self-closing text templates in defs rather than consuming the SVG
    # up to the next actual text element.
    updated = re.sub(
        r"<(?:line|polyline|path|circle|ellipse|polygon)\b[^>]*"
        r"(?:/>|>\s*</(?:line|polyline|path|circle|ellipse|polygon)>)"
        r"|<text\b[^>]*?(?<!/)>.*?</text>",
        collect, svg, flags=re.DOTALL,
    )
    closing = updated.rfind("</svg>")
    if not elements or closing < 0:
        return
    overlay = ('  <g class="dimension-overlays">\n'
               + "\n".join(elements) + "\n  </g>\n")
    svg_path.write_text(updated[:closing] + overlay + updated[closing:], encoding="utf-8")


def _postprocess_floor_corner_overlays(svg_path: Path) -> None:
    """Keep temporary floor-corner guides above furniture, fills and masks."""
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="floor-corner-overlays"' in svg:
        return
    elements = []

    def collect(match: re.Match[str]) -> str:
        element = match.group(0)
        classes = {token for value in re.findall(r'\bclass="([^"]*)"', element)
                   for token in value.split()}
        if "floor-corner-guide" not in classes:
            return element
        elements.append(element.strip())
        return ""

    updated = re.sub(
        r"<(?:line|polyline|path|circle|ellipse|polygon)\b[^>]*"
        r"(?:/>|>\s*</(?:line|polyline|path|circle|ellipse|polygon)>)"
        r"|<text\b[^>]*?(?<!/)>.*?</text>",
        collect, svg, flags=re.DOTALL,
    )
    closing = updated.rfind("</svg>")
    if not elements or closing < 0:
        return
    overlay = '  <g class="floor-corner-overlays">\n' + "\n".join(elements) + "\n  </g>\n"
    svg_path.write_text(updated[:closing] + overlay + updated[closing:], encoding="utf-8")


def _postprocess_dimension_labels(svg_path: Path) -> None:
    """Centre linear labels and keep text/label sides readable in either export mode."""
    svg = svg_path.read_text(encoding="utf-8")
    changed = False

    def center_dimension_label(match: re.Match[str]) -> str:
        nonlocal changed
        attributes = dict(
            re.findall(r'([\w:-]+)="([^"]*)"', match["line_attrs"])
        )
        try:
            start_x, start_y, end_x, end_y = (
                float(attributes[name]) for name in ("x1", "y1", "x2", "y2")
            )
        except (KeyError, ValueError):
            return match.group(0)
        delta_x = end_x - start_x
        delta_y = end_y - start_y
        squared_length = delta_x * delta_x + delta_y * delta_y
        if squared_length == 0:
            return match.group(0)
        midpoint_x = (start_x + end_x) / 2
        midpoint_y = (start_y + end_y) / 2
        center_label = "dimension-label-outside" not in attributes.get("class", "").split()
        def center_text(text: re.Match[str]) -> str:
            if not re.search(r'\bclass="[^"]*\bDIMENSION\b', text[0]):
                return text[0]

            def center_position(position: re.Match[str]) -> str:
                nonlocal changed
                x, y = float(position["x"]), float(position["y"])
                along = ((x - midpoint_x) * delta_x + (y - midpoint_y) * delta_y) / squared_length
                anchor_x, anchor_y = midpoint_x, midpoint_y
                if not center_label:
                    anchor_x += along * delta_x
                    anchor_y += along * delta_y
                centered_x, centered_y = (x-along*delta_x, y-along*delta_y) if center_label else (x, y)
                rotation = position["rotation"] or ""
                angle = float(position["angle"]) if position["angle"] else None
                if angle is not None:
                    readable_angle = (angle + 180) % 360 - 180
                    # Bonsai's float projection can produce ±90.0000025°.
                    # Snap axis-aligned text before deciding which way is up.
                    if isclose(abs(readable_angle), 90, abs_tol=1e-4):
                        readable_angle = 90. if readable_angle > 0 else -90.
                    elif isclose(abs(readable_angle), 180, abs_tol=1e-4):
                        readable_angle = 180.
                    elif isclose(readable_angle, 0, abs_tol=1e-4):
                        readable_angle = 0.
                    flip = readable_angle >= 90 or readable_angle < -90
                    if flip:
                        readable_angle += -180 if readable_angle >= 90 else 180
                        # Rotating the glyphs alone leaves width below the line
                        # and Description above it. Reverse their normal offsets
                        # too: width above (left for vertical), height below/right.
                        centered_x = 2 * anchor_x - centered_x
                        centered_y = 2 * anchor_y - centered_y
                    if angle != readable_angle:
                        rotation = f" rotate({readable_angle:.12g})"
                if (not center_label or abs(along) <= 1e-12) and rotation == (position["rotation"] or ""):
                    return position[0]
                changed = True
                return (f'{position["prefix"]}{centered_x:.12g}, '
                        f'{centered_y:.12g}){rotation}')

            return re.sub(
                rf'(?P<prefix>\btransform="translate\()(?P<x>{_SVG_NUMBER}),\s*(?P<y>{_SVG_NUMBER})\)'
                rf'(?P<rotation>\s+rotate\((?P<angle>{_SVG_NUMBER})\))?',
                center_position, text[0])

        # Centre values and descriptions by default. A caller can retain
        # Bonsai's outside placement for a short dimension in a tight chain.
        return match["line"] + re.sub(r'<text\b[^>]*>[\s\S]*?</text>', center_text, match["labels"])

    svg = _DIMENSION_LABEL.sub(center_dimension_label, svg)
    if changed:
        svg_path.write_text(svg, encoding="utf-8")


def _postprocess_door_overheads(
    svg_path: Path,
    *,
    mask_global_ids: set[str] | None = None,
) -> None:
    """Apply the final wall, reinforcement, symbol, and label drawing order."""
    _postprocess_miako_reinforcement_overlays(svg_path)
    # Retain centring for callers using this legacy standalone plan pass.
    _postprocess_dimension_labels(svg_path)
    svg = svg_path.read_text(encoding="utf-8")
    changed = False

    if '<polygon class="door-overhead-mask"' not in svg:
        line_groups: dict[str, list[re.Match[str]]] = {}
        for match in _OPENING_MASK_LINE.finditer(svg):
            attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"]))
            # Older IFC files tagged insulation continuations as overheads.
            # Two windows on one wall are separate collinear opening spans,
            # not opposite sides of a door opening needing a white mask.
            if "wall-insulation-opening" in attributes.get("class", "").split():
                continue
            global_id = next(
                (
                    token
                    for token in attributes.get("class", "").split()
                    if token.startswith("GlobalId-")
                ),
                None,
            )
            if global_id is not None:
                if (
                    mask_global_ids is not None
                    and global_id.removeprefix("GlobalId-") not in mask_global_ids
                ):
                    continue
                line_groups.setdefault(global_id, []).append(match)

        insertions = []
        for lines in line_groups.values():
            if len(lines) != 2:
                continue
            first = dict(re.findall(r'([\w:-]+)="([^"]*)"', lines[0]["attrs"]))
            second = dict(re.findall(r'([\w:-]+)="([^"]*)"', lines[1]["attrs"]))
            coordinate_names = ("x1", "y1", "x2", "y2")
            if any(
                name not in first or name not in second
                for name in coordinate_names
            ):
                continue
            points = " ".join(
                (
                    f'{first["x1"]},{first["y1"]}',
                    f'{first["x2"]},{first["y2"]}',
                    f'{second["x2"]},{second["y2"]}',
                    f'{second["x1"]},{second["y1"]}',
                )
            )
            polygon = (
                f'{lines[0]["indent"]}<polygon class="door-overhead-mask" '
                f'points="{points}"/>\n'
            )
            insertions.append((lines[0].start(), polygon))

        for offset, polygon in reversed(insertions):
            svg = f"{svg[:offset]}{polygon}{svg[offset:]}"
        changed = changed or bool(insertions)

    if '<g class="door-dimension-overlays">' not in svg:
        separators = [
            match.group(0).strip()
            for match in re.finditer(
                r"^[ \t]*<line\b[^>\n]*\bdoor-dimension-separator\b[^>\n]*/>[ \t]*$",
                svg,
                re.MULTILINE,
            )
        ]
        closing_svg = svg.rfind("</svg>")
        if separators and closing_svg >= 0:
            lines = "\n".join(f"    {separator}" for separator in separators)
            overlays = (
                '  <g class="door-dimension-overlays">\n'
                f"{lines}\n"
                "  </g>\n"
            )
            svg = f"{svg[:closing_svg]}{overlays}{svg[closing_svg:]}"
            changed = True

    if '<g class="door-symbol-overlays">' not in svg:
        door_ids = []
        for match in re.finditer(r'<g\b(?P<attrs>[^>\n]*)>', svg):
            attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"]))
            classes = set(attributes.get("class", "").split())
            element_id = attributes.get("id")
            if element_id and {"IfcDoor", "projection"} <= classes:
                door_ids.append(element_id)
        closing_svg = svg.rfind("</svg>")
        if door_ids and closing_svg >= 0:
            uses = "\n".join(
                f'    <use href="#{element_id}" xlink:href="#{element_id}"/>'
                for element_id in door_ids
            )
            overlays = (
                '  <g class="door-symbol-overlays">\n'
                f"{uses}\n"
                "  </g>\n"
            )
            svg = f"{svg[:closing_svg]}{overlays}{svg[closing_svg:]}"
            changed = True

    if '<g class="furniture-symbol-overlays">' not in svg:
        furniture_ids = []
        furniture_classes = {
            "IfcFurniture",
            "IfcSanitaryTerminal",
            "IfcElectricAppliance",
        }
        for match in re.finditer(r'<g\b(?P<attrs>[^>\n]*)>', svg):
            attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', match["attrs"]))
            classes = set(attributes.get("class", "").split())
            element_id = attributes.get("id")
            if (
                element_id
                and furniture_classes & classes
                and {"projection", "cut"} & classes
            ):
                furniture_ids.append(element_id)
        closing_svg = svg.rfind("</svg>")
        if furniture_ids and closing_svg >= 0:
            uses = "\n".join(
                f'    <use href="#{element_id}" xlink:href="#{element_id}"/>'
                for element_id in furniture_ids
            )
            overlays = (
                '  <g class="furniture-symbol-overlays">\n'
                f"{uses}\n"
                "  </g>\n"
            )
            svg = f"{svg[:closing_svg]}{overlays}{svg[closing_svg:]}"
            changed = True

    if '<g class="furniture-label-overlays">' not in svg:
        furniture_labels = [
            match.group(0).strip()
            for match in re.finditer(r"<text\b[^>]*(?<!/)>.*?</text>", svg, re.DOTALL)
            if "furniture-label" in match.group(0)
        ]
        closing_svg = svg.rfind("</svg>")
        if furniture_labels and closing_svg >= 0:
            labels = "\n".join(
                "    " + label.replace("\n", "\n    ")
                for label in furniture_labels
            )
            overlays = (
                '  <g class="furniture-label-overlays">\n'
                f"{labels}\n"
                "  </g>\n"
            )
            svg = f"{svg[:closing_svg]}{overlays}{svg[closing_svg:]}"
            changed = True

    if changed:
        svg_path.write_text(svg, encoding="utf-8")


BeamKind: TypeAlias = Literal[
    "BEAM",
    "JOIST",
    "HOLLOWCORE",
    "LINTEL",
    "SPANDREL",
    "T_BEAM",
    "RAFTER",
    "PURLIN",
    "WALL_PLATE",
    "USERDEFINED",
    "NOTDEFINED",
]
SlabKind: TypeAlias = Literal[
    "FLOOR",
    "BASESLAB",
    "ROOF",
    "LANDING",
    "USERDEFINED",
    "NOTDEFINED",
]
MiakoStructureItem: TypeAlias = Literal["beam", "wide", "narrow", "space", "heb180+", "heb180-", "axis"]

_COLOR_NAMES = {
    "black": "#000000",
    "blue": "#0000FF",
    "brown": "#A52A2A",
    "gray": "#808080",
    "grey": "#808080",
    "green": "#008000",
    "orange": "#FFA500",
    "red": "#FF0000",
    "white": "#FFFFFF",
    "yellow": "#FFFF00",
}

_DOOR_OPERATIONS = {
    "SINGLE_SWING_LEFT",
    "SINGLE_SWING_RIGHT",
    "DOUBLE_SWING_RIGHT",
    "DOUBLE_SWING_LEFT",
    "DOUBLE_DOOR_SINGLE_SWING",
    "DOUBLE_DOOR_DOUBLE_SWING",
    "SLIDING_TO_LEFT",
    "SLIDING_TO_RIGHT",
    "DOUBLE_DOOR_SLIDING",
}
_WINDOW_PARTITIONS = {
    "SINGLE_PANEL",
    "DOUBLE_PANEL_HORIZONTAL",
    "DOUBLE_PANEL_VERTICAL",
    "TRIPLE_PANEL_BOTTOM",
    "TRIPLE_PANEL_TOP",
    "TRIPLE_PANEL_LEFT",
    "TRIPLE_PANEL_RIGHT",
    "TRIPLE_PANEL_HORIZONTAL",
    "TRIPLE_PANEL_VERTICAL",
}
_WINDOW_ALIGNMENTS = {"AXIS", "INSIDE"}
_FURNITURE_KINDS = {
    "CHAIR",
    "TABLE",
    "DESK",
    "BED",
    "FILECABINET",
    "SHELF",
    "SOFA",
    "USERDEFINED",
    "NOTDEFINED",
}
_BEAM_KINDS = {
    "BEAM",
    "JOIST",
    "HOLLOWCORE",
    "LINTEL",
    "SPANDREL",
    "T_BEAM",
    "RAFTER",
    "PURLIN",
    "WALL_PLATE",
    "USERDEFINED",
    "NOTDEFINED",
}
_SLAB_KINDS = {
    "FLOOR",
    "BASESLAB",
    "ROOF",
    "LANDING",
    "USERDEFINED",
    "NOTDEFINED",
}
_MIAKO_WIDTHS = {
    "beam": 0.16,
    "wide": 0.455,
    "narrow": 0.33,
    "space": 0.005,
    "axis": 0.0,
    "heb180+": 0.18 - 2 * 0.03,
    "heb180-": 0.18,
}
_MIAKO_HEB_ITEMS = {"heb180+", "heb180-"}
_HEB180_HEIGHT = heb_section(180).height


def _name(value: str, argument: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{argument} must be a string")
    value = value.strip()
    if not value:
        raise ValueError(f"{argument} must not be empty")
    return value


def _number(value: Number, argument: str) -> float:
    if isinstance(value, bool):
        raise TypeError(f"{argument} must be a number")
    try:
        result = float(value)
    except (TypeError, ValueError) as error:
        raise TypeError(f"{argument} must be a number") from error
    if not isfinite(result):
        raise ValueError(f"{argument} must be finite")
    return result


def calculate_roof_u_value(
    *,
    wood_fiberboard_thickness: Number,
    wood_fiberboard_lambda: Number,
    rafter_height: Number,
    rafter_width: Number,
    rafter_spacing: Number,
    rafter_wood_lambda: Number,
    between_rafter_wool_lambda: Number,
    under_rafter_wool_thickness: Number,
    under_rafter_wool_lambda: Number,
    installation_space_resistance: Number = 0,
) -> RoofUValueResult:
    """Return a simple area-weighted U-value for the main roof layers.

    Thicknesses and rafter spacing are in metres, lambdas are in W/(m K),
    resistances are in m²K/W, and the resulting U-value is in W/(m²K).
    The rafter layer is evaluated as parallel timber and insulated heat-flow
    paths.  Wood fibreboard, under-rafter wool, and an optional enclosed-air
    resistance are continuous across both paths.

    Surface resistances, finishes, membranes, battens, and roof covering are
    deliberately excluded.  An installation void should be supplied as a
    tested or standard air-space resistance; using still-air lambda with
    ``thickness / lambda`` would ignore convection and radiation.
    """
    dimensions = {
        "wood_fiberboard_thickness": wood_fiberboard_thickness,
        "rafter_height": rafter_height,
        "rafter_width": rafter_width,
        "rafter_spacing": rafter_spacing,
        "under_rafter_wool_thickness": under_rafter_wool_thickness,
    }
    normalised_dimensions = {
        name: _number(value, name) for name, value in dimensions.items()
    }
    for name, value in normalised_dimensions.items():
        if value < 0:
            raise ValueError(f"{name} must not be negative")
    for name in ("rafter_height", "rafter_width", "rafter_spacing"):
        if normalised_dimensions[name] <= 0:
            raise ValueError(f"{name} must be greater than zero")

    lambdas = {
        "wood_fiberboard_lambda": wood_fiberboard_lambda,
        "rafter_wood_lambda": rafter_wood_lambda,
        "between_rafter_wool_lambda": between_rafter_wool_lambda,
        "under_rafter_wool_lambda": under_rafter_wool_lambda,
    }
    normalised_lambdas = {
        name: _number(value, name) for name, value in lambdas.items()
    }
    for name, value in normalised_lambdas.items():
        if value <= 0:
            raise ValueError(f"{name} must be greater than zero")

    installation_space_resistance = _number(
        installation_space_resistance,
        "installation_space_resistance",
    )
    if installation_space_resistance < 0:
        raise ValueError("installation_space_resistance must not be negative")

    rafter_width = normalised_dimensions["rafter_width"]
    rafter_spacing = normalised_dimensions["rafter_spacing"]
    if rafter_width > rafter_spacing:
        raise ValueError("rafter_width must not exceed rafter_spacing")
    rafter_fraction = rafter_width / rafter_spacing

    wood_fiberboard_resistance = (
        normalised_dimensions["wood_fiberboard_thickness"]
        / normalised_lambdas["wood_fiberboard_lambda"]
    )
    rafter_wood_resistance = (
        normalised_dimensions["rafter_height"]
        / normalised_lambdas["rafter_wood_lambda"]
    )
    between_rafter_wool_resistance = (
        normalised_dimensions["rafter_height"]
        / normalised_lambdas["between_rafter_wool_lambda"]
    )
    under_rafter_wool_resistance = (
        normalised_dimensions["under_rafter_wool_thickness"]
        / normalised_lambdas["under_rafter_wool_lambda"]
    )
    common_resistance = (
        wood_fiberboard_resistance
        + under_rafter_wool_resistance
        + installation_space_resistance
    )
    rafter_path_resistance = common_resistance + rafter_wood_resistance
    insulated_path_resistance = (
        common_resistance + between_rafter_wool_resistance
    )
    u_value = (
        rafter_fraction / rafter_path_resistance
        + (1 - rafter_fraction) / insulated_path_resistance
    )
    effective_resistance = 1 / u_value

    return RoofUValueResult(
        rafter_fraction=rafter_fraction,
        wood_fiberboard_resistance=wood_fiberboard_resistance,
        rafter_wood_resistance=rafter_wood_resistance,
        between_rafter_wool_resistance=between_rafter_wool_resistance,
        under_rafter_wool_resistance=under_rafter_wool_resistance,
        installation_space_resistance=installation_space_resistance,
        rafter_path_resistance=rafter_path_resistance,
        insulated_path_resistance=insulated_path_resistance,
        effective_resistance=effective_resistance,
        u_value=u_value,
    )


def _point(value: Point, argument: str) -> tuple[float, float]:
    try:
        x, y = value
    except (TypeError, ValueError) as error:
        raise TypeError(f"{argument} must contain exactly two coordinates") from error
    return _number(x, f"{argument} x"), _number(y, f"{argument} y")


def _point_3d(value: Point3D, argument: str) -> tuple[float, float, float]:
    try:
        x, y, z = value
    except (TypeError, ValueError) as error:
        raise TypeError(
            f"{argument} must contain exactly three coordinates"
        ) from error
    return (
        _number(x, f"{argument} x"),
        _number(y, f"{argument} y"),
        _number(z, f"{argument} z"),
    )


def window_area(*windows: ifcopenshell.entity_instance) -> float:
    """Return the combined nominal area of windows or glazed door objects."""
    area = 0.0
    for index, window in enumerate(windows, start=1):
        if not isinstance(window, ifcopenshell.entity_instance) or not (
            window.is_a("IfcWindow") or window.is_a("IfcDoor")
        ):
            raise TypeError(f"window {index} must be an IfcWindow or IfcDoor")
        width = window.OverallWidth
        height = window.OverallHeight
        if width is None or height is None:
            raise ValueError(f"window {index} must define its overall dimensions")
        area += float(width) * float(height)
    return area


def elliptic_stairs(
    center: Point,
    radiuses: Point,
    width: Number,
    initial_angle: Number,
    step_size: Number,
) -> list[tuple[tuple[float, float], ...]]:
    """Return tread polygons arranged around an elliptical stair.

    ``radiuses`` gives the outer X and Y radiuses and ``width`` offsets the
    inner ellipse inwards along both axes.  Tread spacing is measured in metres
    along a third ellipse whose radiuses are 0.4 m smaller than the outer
    ellipse.  Starting at ``initial_angle`` in degrees, the polygons proceed
    counter-clockwise for one complete revolution.  Every polygon spans
    ``step_size`` along the spacing ellipse, except for a possibly shorter final
    polygon which closes the revolution.

    The returned four-point polygons are ordered from the inner starting point
    to the inner ending point, then to the corresponding outer ending and
    starting points.  They can be passed directly, or sliced first, into
    :meth:`Storey.custom_stair`.
    """
    center_x, center_y = _point(center, "center")
    outer_x, outer_y = _point(radiuses, "radiuses")
    width = _number(width, "width")
    initial_angle = _number(initial_angle, "initial_angle")
    step_size = _number(step_size, "step_size")

    if outer_x <= 0 or outer_y <= 0:
        raise ValueError("radiuses must both be greater than zero")
    if width <= 0:
        raise ValueError("width must be greater than zero")
    inner_x = outer_x - width
    inner_y = outer_y - width
    if inner_x <= 0 or inner_y <= 0:
        raise ValueError("width must be smaller than both radiuses")
    middle_x = outer_x - 0.4
    middle_y = outer_y - 0.4
    if middle_x <= 0 or middle_y <= 0:
        raise ValueError("radiuses must both be greater than 0.4 metres")
    if step_size <= 0:
        raise ValueError("step_size must be greater than zero")

    revolution = 2 * np.pi
    start_angle = radians(initial_angle % 360.0)

    # Ramanujan's second approximation determines a suitable lookup-table
    # density.  The table itself uses chord lengths, with at least 4096 samples
    # per revolution, to invert ellipse arc length without requiring SciPy.
    h = ((middle_x - middle_y) / (middle_x + middle_y)) ** 2
    circumference_estimate = (
        np.pi
        * (middle_x + middle_y)
        * (1 + 3 * h / (10 + np.sqrt(4 - 3 * h)))
    )
    estimated_step_count = max(
        1,
        int(np.ceil(circumference_estimate / step_size)),
    )
    sample_count = max(4096, estimated_step_count * 32)
    sample_angles = np.linspace(
        start_angle,
        start_angle + revolution,
        sample_count + 1,
    )
    sample_x = middle_x * np.cos(sample_angles)
    sample_y = middle_y * np.sin(sample_angles)
    segment_lengths = np.hypot(np.diff(sample_x), np.diff(sample_y))
    cumulative_lengths = np.concatenate(([0.0], np.cumsum(segment_lengths)))
    circumference = float(cumulative_lengths[-1])
    if step_size >= circumference:
        raise ValueError(
            "step_size must be smaller than the middle ellipse circumference"
        )

    complete_steps = int(circumference // step_size)
    boundary_lengths = [
        step_index * step_size
        for step_index in range(complete_steps + 1)
    ]
    closing_length = circumference - boundary_lengths[-1]
    length_tolerance = max(1e-9, circumference * 1e-12)
    if closing_length <= length_tolerance:
        boundary_lengths[-1] = circumference
    else:
        boundary_lengths.append(circumference)
    boundary_angles = np.interp(
        boundary_lengths,
        cumulative_lengths,
        sample_angles,
    )

    def ellipse_point(
        angle: float,
        radius_x: float,
        radius_y: float,
    ) -> tuple[float, float]:
        return (
            center_x + radius_x * cos(angle),
            center_y + radius_y * sin(angle),
        )

    stairs_polygons = []
    for start, end in zip(boundary_angles, boundary_angles[1:]):
        stairs_polygons.append(
            (
                ellipse_point(start, inner_x, inner_y),
                ellipse_point(end, inner_x, inner_y),
                ellipse_point(end, outer_x, outer_y),
                ellipse_point(start, outer_x, outer_y),
            )
        )
    return stairs_polygons


def offset_plane(
    point_1: Point3D,
    point_2: Point3D,
    point_3: Point3D,
    offset: Number,
) -> PlaneCut:
    """Shift a three-point plane along its upward-facing unit normal.

    Positive offsets move towards positive global Z and negative offsets move
    in the opposite direction.  Vertical planes are rejected because neither
    perpendicular direction points upwards.
    """
    points = np.array(
        (
            _point_3d(point_1, "point_1"),
            _point_3d(point_2, "point_2"),
            _point_3d(point_3, "point_3"),
        ),
        dtype=float,
    )
    offset = _number(offset, "offset")
    normal = np.cross(points[1] - points[0], points[2] - points[0])
    normal_length = float(np.linalg.norm(normal))
    if normal_length <= 1e-9:
        raise ValueError("plane points must not be collinear")
    normal /= normal_length
    if abs(float(normal[2])) <= 1e-9:
        raise ValueError("plane must not be vertical")
    if normal[2] < 0:
        normal *= -1
    shifted_points = points + normal * offset
    return tuple(
        tuple(float(coordinate) for coordinate in point)
        for point in shifted_points
    )


def plane_height_at(
    point_1: Point3D,
    point_2: Point3D,
    point_3: Point3D,
    *,
    x: Number,
    y: Number,
) -> float:
    """Return the global Z coordinate of a non-vertical plane at ``x, y``."""
    points = np.array(
        (
            _point_3d(point_1, "point_1"),
            _point_3d(point_2, "point_2"),
            _point_3d(point_3, "point_3"),
        ),
        dtype=float,
    )
    x = _number(x, "x")
    y = _number(y, "y")
    normal = np.cross(points[1] - points[0], points[2] - points[0])
    normal_length = float(np.linalg.norm(normal))
    if normal_length <= 1e-9:
        raise ValueError("plane points must not be collinear")
    if abs(float(normal[2])) <= 1e-9:
        raise ValueError("plane must not be vertical")
    return float(
        points[0, 2]
        - (
            normal[0] * (x - points[0, 0])
            + normal[1] * (y - points[0, 1])
        )
        / normal[2]
    )


def _plane_cuts(
    value: Sequence[PlaneCut] | None,
    argument: str = "cuts",
) -> tuple[
    tuple[
        tuple[float, float, float],
        tuple[float, float, float],
        tuple[float, float, float],
    ],
    ...,
]:
    """Validate global three-point clipping planes without choosing a side."""
    if value is None:
        return ()
    if isinstance(value, (str, bytes)):
        raise TypeError(f"{argument} must be a sequence of three-point planes")
    try:
        supplied_cuts = list(value)
    except TypeError as error:
        raise TypeError(
            f"{argument} must be a sequence of three-point planes"
        ) from error

    result = []
    for cut_index, supplied_cut in enumerate(supplied_cuts, start=1):
        if isinstance(supplied_cut, (str, bytes)):
            raise TypeError(f"cut {cut_index} must contain exactly three points")
        try:
            supplied_points = list(supplied_cut)
        except TypeError as error:
            raise TypeError(
                f"cut {cut_index} must contain exactly three points"
            ) from error
        if len(supplied_points) != 3:
            raise TypeError(f"cut {cut_index} must contain exactly three points")
        points = tuple(
            _point_3d(point, f"cut {cut_index} point {point_index}")
            for point_index, point in enumerate(supplied_points, start=1)
        )
        normal = np.cross(
            np.array(points[1], dtype=float) - np.array(points[0], dtype=float),
            np.array(points[2], dtype=float) - np.array(points[0], dtype=float),
        )
        if float(np.linalg.norm(normal)) <= 1e-9:
            raise ValueError(f"cut {cut_index} points must not be collinear")
        result.append(points)
    return tuple(result)


def _local_clippings(
    cuts: Sequence[PlaneCut],
    placement: np.ndarray,
    retained_point: Sequence[Number],
) -> list[dict[str, tuple[float, float, float]]]:
    """Convert global planes to a product frame, retaining its centre side."""
    world_to_local = np.linalg.inv(placement)
    retained_point_vector = np.array(retained_point, dtype=float)
    result = []
    for cut_index, cut in enumerate(cuts, start=1):
        local_points = [
            (world_to_local @ np.array((*point, 1.0), dtype=float))[:3]
            for point in cut
        ]
        normal = np.cross(
            local_points[1] - local_points[0],
            local_points[2] - local_points[0],
        )
        normal /= np.linalg.norm(normal)
        centre_side = float(
            np.dot(normal, retained_point_vector - local_points[0])
        )
        if abs(centre_side) <= 1e-9:
            raise ValueError(
                f"cut {cut_index} passes through the element centre; "
                "the retained side is ambiguous"
            )
        if centre_side > 0:
            normal *= -1
        result.append(
            {
                "location": tuple(float(value) for value in local_points[0]),
                "normal": tuple(float(value) for value in normal),
            }
        )
    return result


def _clip_body_representation(
    model: ifcopenshell.file,
    element: ifcopenshell.entity_instance,
    body: ifcopenshell.entity_instance,
    clippings: Sequence[dict[str, tuple[float, float, float]]],
) -> None:
    """Apply ordered half-space cuts and persist their boolean identifiers."""
    if not clippings:
        return
    item = body.Items[0]
    clipping_ids = []
    for clipping in clippings:
        item = ifcopenshell.api.geometry.clip_solid(
            model,
            item=item,
            location=clipping["location"],
            normal=clipping["normal"],
        )
        clipping_ids.append(item.id())
    body.Items = [item]
    body.RepresentationType = "Clipping"
    boolean_pset = ifcopenshell.api.pset.add_pset(
        model,
        product=element,
        name="BBIM_Boolean",
    )
    ifcopenshell.api.pset.edit_pset(
        model,
        pset=boolean_pset,
        properties={"Data": json.dumps(clipping_ids)},
    )


def _enum(value: str, argument: str, allowed: set[str]) -> str:
    value = _name(value, argument).upper()
    if value not in allowed:
        choices = ", ".join(sorted(allowed))
        raise ValueError(f"{argument} must be one of: {choices}")
    return value


def _color(value: str, argument: str) -> tuple[float, float, float]:
    value = _name(value, argument)
    value = _COLOR_NAMES.get(value.lower(), value)
    if value.startswith("#"):
        value = value[1:]
    if len(value) == 3:
        value = "".join(character * 2 for character in value)
    if len(value) != 6:
        raise ValueError(f"{argument} must be a named color or #RGB/#RRGGBB")
    try:
        channels = tuple(int(value[index : index + 2], 16) / 255 for index in (0, 2, 4))
    except ValueError as error:
        raise ValueError(
            f"{argument} must be a named color or #RGB/#RRGGBB"
        ) from error
    return channels


def _drawing_line_appearance(style: str, color: str) -> tuple[str, str, str]:
    """Return validated style, normalized color and shared native/legend CSS classes."""
    style = _enum(style, "style", {"SOLID", "DASHED", "DASH-DOT", "DASHED-ARROWS"}).lower()
    rgb = _color(color, "color")
    color = "#" + "".join(f"{round(channel * 255):02x}" for channel in rgb)
    classes = f"drawing-line {style} drawing-line-color-{color[1:]}"
    return style, color, classes


def _drawing_line_width(line_width: Number) -> tuple[float, str]:
    """Validate a printed-mm stroke width and encode it in a shared CSS class."""
    line_width = _number(line_width, "line_width")
    if line_width <= 0:
        raise ValueError("line_width must be greater than zero")
    token = f"{line_width:.12g}".replace(".", "p").replace("+", "")
    return line_width, f"drawing-line-width-{token}"


def _rotate_items_about_z(
    model: ifcopenshell.file,
    items: Sequence[ifcopenshell.entity_instance],
    *,
    angle: float,
    pivot: tuple[float, float],
) -> None:
    """Rigidly rotate positioned representation items in their local XY plane."""
    angle = radians(angle)
    rotation = np.eye(4)
    rotation[0, 0] = cos(angle)
    rotation[0, 1] = -sin(angle)
    rotation[1, 0] = sin(angle)
    rotation[1, 1] = cos(angle)
    to_pivot = np.eye(4)
    to_pivot[0, 3], to_pivot[1, 3] = pivot
    from_pivot = np.eye(4)
    from_pivot[0, 3], from_pivot[1, 3] = -pivot[0], -pivot[1]
    transform = to_pivot @ rotation @ from_pivot

    for item in items:
        position = getattr(item, "Position", None)
        if position is None or not position.is_a("IfcAxis2Placement3D"):
            raise TypeError(f"cannot rotate unpositioned {item.is_a()} door geometry")
        placement = transform @ ifcopenshell.util.placement.get_axis2placement(position)
        position.Location.Coordinates = tuple(float(value) for value in placement[:3, 3])
        position.Axis = model.createIfcDirection(
            tuple(float(value) for value in placement[:3, 2])
        )
        position.RefDirection = model.createIfcDirection(
            tuple(float(value) for value in placement[:3, 0])
        )


def _rotate_door_framing(
    model: ifcopenshell.file,
    door: ifcopenshell.entity_instance,
    *,
    operation: str,
    angle: float,
    reverse_swing: bool,
    width: float,
    panel_offset_x: float,
    pivot_y: float,
) -> None:
    """Rotate the movable 3D framing items of ``door`` around their hinges."""
    if angle == 0 or "SLIDING" in operation:
        return

    framing = next(
        (
            aspect
            for aspect in door.Representation.HasShapeAspects
            if aspect.Name == "Framing"
        ),
        None,
    )
    if framing is None:
        raise RuntimeError(f'door "{door.Name or door.GlobalId}" has no framing')
    items = [
        item
        for representation in framing.ShapeRepresentations
        if representation.ContextOfItems.ContextType == "Model"
        and representation.ContextOfItems.ContextIdentifier == "Body"
        and representation.ContextOfItems.TargetView == "MODEL_VIEW"
        for item in representation.Items
    ]
    if not items:
        raise RuntimeError(
            f'door "{door.Name or door.GlobalId}" has no 3D framing geometry'
        )

    glass_items = [
        item
        for aspect in door.Representation.HasShapeAspects
        if aspect.Name == "Glazing"
        for representation in aspect.ShapeRepresentations
        if representation.ContextOfItems.ContextType == "Model"
        and representation.ContextOfItems.ContextIdentifier == "Body"
        and representation.ContextOfItems.TargetView == "MODEL_VIEW"
        for item in representation.Items
    ]

    swing_sign = -1 if reverse_swing else 1
    if operation.startswith("DOUBLE_DOOR"):
        half = len(items) // 2
        glass_half = len(glass_items) // 2
        _rotate_items_about_z(
            model,
            [*items[:half], *glass_items[:glass_half]],
            angle=swing_sign * angle,
            pivot=(panel_offset_x, pivot_y),
        )
        _rotate_items_about_z(
            model,
            [*items[half:], *glass_items[glass_half:]],
            angle=-swing_sign * angle,
            pivot=(width - panel_offset_x, pivot_y),
        )
    else:
        is_left_hinged = operation.endswith("LEFT")
        _rotate_items_about_z(
            model,
            [*items, *glass_items],
            angle=(
                swing_sign * angle
                if is_left_hinged
                else -swing_sign * angle
            ),
            pivot=(
                panel_offset_x if is_left_hinged else width - panel_offset_x,
                pivot_y,
            ),
        )


def _close_door_bodies(model: ifcopenshell.file) -> int:
    """Undo stored door opening rotations and return the number closed."""
    closed = 0
    for door in model.by_type("IfcDoor"):
        properties = ifcopenshell.util.element.get_pset(door, "EPset_Door")
        if not properties:
            continue
        try:
            open_angle = float(properties["OpenAngle"])
            reverse_swing = bool(properties["ReverseSwing"])
            panel_offset_x = float(properties["PanelOffsetX"])
            pivot_y = float(properties["BodyPivotY"])
        except (KeyError, TypeError, ValueError):
            continue
        operation = door.OperationType or "NOTDEFINED"
        if open_angle == 0 or "SLIDING" in operation:
            continue
        _rotate_door_framing(
            model,
            door,
            operation=operation,
            angle=-open_angle,
            reverse_swing=reverse_swing,
            width=float(door.OverallWidth),
            panel_offset_x=panel_offset_x,
            pivot_y=pivot_y,
        )
        closed += 1
    return closed


def _remove_3d_only_elements(model: ifcopenshell.file) -> int:
    """Remove hidden drawing geometry from a disposable render model only."""
    hidden = [
        element for element in model.by_type("IfcElement")
        if ifcopenshell.util.element.get_pset(
            element, "BBIM_DrawingVisibility", "ShowInDrawings"
        ) is False
    ]
    for element in hidden:
        ifcopenshell.api.root.remove_product(model, product=element)
    return len(hidden)


def generate_plan(
    ifc: str | PathLike[str],
    output: str | PathLike[str],
    *,
    x: Number,
    y: Number,
    z: Number,
    radius: Number,
    png: bool = False,
    blender: str | PathLike[str] = "blender",
    inkscape: str | PathLike[str] = "inkscape",
    stylesheet: str | PathLike[str] | None = None,
) -> Path:
    """Generate a square Bonsai plan from an IFC file.

    ``z`` is the horizontal cut-plane elevation.  The orthographic camera is
    centred on ``(x, y, z)`` and covers ``2 * radius`` metres in both X and Y.
    Set ``png=True`` to rasterise the resulting SVG with Inkscape as a second
    output.

    Bonsai's drawing operators currently require a live 3D viewport.  Blender
    therefore runs with its normal interface, performs the drawing unattended,
    and closes itself when finished.
    """
    ifc_path = Path(ifc).resolve()
    if not ifc_path.exists():
        raise FileNotFoundError(f"IFC file not found: {ifc_path}")
    if not ifc_path.is_file():
        raise IsADirectoryError(f"IFC input is not a file: {ifc_path}")

    output_path = Path(output)
    if output_path.suffix.lower() != ".svg":
        raise ValueError("plan output must use the .svg extension")
    x = _number(x, "x")
    y = _number(y, "y")
    z = _number(z, "z")
    radius = _number(radius, "radius")
    if radius <= 0:
        raise ValueError("radius must be greater than zero")
    if not isinstance(png, bool):
        raise TypeError("png must be a boolean")

    blender_command = shutil.which(str(blender))
    if blender_command is None:
        raise FileNotFoundError(f"Blender executable not found: {blender}")

    script_path = Path(__file__).resolve().parent / "bonsai_scripts" / "generate_plan.py"
    if not script_path.is_file():
        raise FileNotFoundError(f"Bonsai plan script not found: {script_path}")
    stylesheet_path = (
        Path(stylesheet)
        if stylesheet is not None
        else script_path.parent / "assets" / "plan.css"
    ).resolve()
    if not stylesheet_path.is_file():
        raise FileNotFoundError(f"plan stylesheet not found: {stylesheet_path}")

    absolute_output = output_path.resolve()
    absolute_output.parent.mkdir(parents=True, exist_ok=True)
    if absolute_output.exists():
        if not absolute_output.is_file():
            raise IsADirectoryError(f"plan output is not a file: {absolute_output}")
        absolute_output.unlink()

    model = ifcopenshell.open(str(ifc_path))
    render_ifc = ifc_path
    temporary_directory: TemporaryDirectory[str] | None = None
    if _remove_3d_only_elements(model):
        temporary_directory = TemporaryDirectory(prefix="ifc-drawing-")
        render_ifc = Path(temporary_directory.name) / ifc_path.name
        model.write(str(render_ifc))

    command = [
        blender_command,
        "--python-exit-code",
        "1",
        "--python",
        str(script_path),
        "--",
        "--ifc",
        str(render_ifc),
        "--output",
        str(absolute_output),
        "--stylesheet",
        str(stylesheet_path),
        "--x",
        str(x),
        "--y",
        str(y),
        "--z",
        str(z),
        "--radius",
        str(radius),
    ]
    try:
        subprocess.run(command, check=True)
    finally:
        if temporary_directory is not None:
            temporary_directory.cleanup()

    if not absolute_output.is_file() or absolute_output.stat().st_size == 0:
        raise RuntimeError(f"Bonsai did not create the SVG plan: {absolute_output}")
    _postprocess_wall_insulation_batting(absolute_output)
    _postprocess_door_overheads(
        absolute_output,
        mask_global_ids=_overhead_mask_global_ids(model, z),
    )
    _postprocess_wall_insulation_backdrop(absolute_output)

    if png:
        inkscape_command = shutil.which(str(inkscape))
        if inkscape_command is None:
            raise FileNotFoundError(f"Inkscape executable not found: {inkscape}")
        png_output = absolute_output.with_suffix(".png")
        if png_output.exists():
            if not png_output.is_file():
                raise IsADirectoryError(f"PNG output is not a file: {png_output}")
            png_output.unlink()
        subprocess.run(
            [
                inkscape_command,
                str(absolute_output),
                f"--export-filename={png_output}",
                "--export-dpi=200",
                "--export-background=white",
                "--export-background-opacity=255",
            ],
            check=True,
        )
        if not png_output.is_file() or png_output.stat().st_size == 0:
            raise RuntimeError(f"Inkscape did not create the PNG plan: {png_output}")

    return output_path


def _drawing_pdf_options(
    pdf: str | PathLike[str] | None,
    paper: str,
    orientation: str,
    margin: Number,
) -> tuple[Path | None, float, float, float]:
    """Validate optional PDF output and return its sheet dimensions in mm."""
    if pdf is not None and not isinstance(pdf, (str, PathLike)):
        raise TypeError("pdf must be an output path or None, not a boolean")
    pdf_path = Path(pdf).resolve() if pdf is not None else None
    if pdf_path is not None:
        if pdf_path.suffix.lower() != ".pdf":
            raise ValueError("pdf output must use the .pdf extension")
        if pdf_path.exists() and not pdf_path.is_file():
            raise IsADirectoryError(f"PDF output is not a file: {pdf_path}")
    sizes = {"A4": (210, 297), "A3": (297, 420), "A2": (420, 594),
             "A1": (594, 841), "A0": (841, 1189)}
    if not isinstance(paper, str) or paper not in sizes:
        raise ValueError("paper must be A4, A3, A2, A1, or A0")
    if orientation not in ("landscape", "portrait"):
        raise ValueError("orientation must be landscape or portrait")
    width, height = sizes[paper]
    if orientation == "landscape":
        width, height = height, width
    margin = _number(margin, "margin")
    if margin < 0 or 2 * margin >= min(width, height):
        raise ValueError("margin must be non-negative and leave usable paper area")
    return pdf_path, float(width), float(height), margin


def _drawing_svg_frame(svg: str) -> tuple[re.Match[str], float, float, tuple[float, ...]]:
    """Read the physical SVG frame used for titles and scale-preserving PDFs."""
    root = re.search(r"<svg\b(?P<attrs>[^>]*)>", svg)
    if root is None:
        raise ValueError("Drawing layout requires an SVG root")
    attributes = dict(re.findall(r'([\w:-]+)="([^"]*)"', root["attrs"]))
    dimensions = []
    for name in ("width", "height"):
        match = re.fullmatch(rf"\s*({_SVG_NUMBER})mm\s*", attributes.get(name, ""))
        if match is None:
            raise ValueError("Drawing layout requires SVG width and height in millimetres")
        value = float(match[1])
        if not isfinite(value) or value <= 0:
            raise ValueError("Drawing layout requires positive finite SVG dimensions")
        dimensions.append(value)
    try:
        view_box = tuple(float(v) for v in re.split(r"[,\s]+", attributes["viewBox"].strip()))
    except (KeyError, ValueError):
        raise ValueError("Drawing layout requires a valid SVG viewBox") from None
    if len(view_box) != 4 or not all(isfinite(v) for v in view_box) or min(view_box[2:]) <= 0:
        raise ValueError("Drawing layout requires a valid SVG viewBox")
    return root, *dimensions, view_box


def _postprocess_drawing_title(svg_path: Path, title: str) -> None:
    """Add a compact 10 mm header without rescaling any drawing geometry."""
    svg = svg_path.read_text(encoding="utf-8")
    if 'class="drawing-title"' in svg:
        return
    root, width, height, (view_x, view_y, view_width, view_height) = _drawing_svg_frame(svg)
    closing = svg.rfind("</svg>")
    if closing < root.end():
        raise ValueError("Drawing title requires a closing SVG tag")
    units_per_mm = view_height / height
    header = 10 * units_per_mm
    updated_root = re.sub(r'\bheight="[^"]*"', f'height="{height + 10:.12g}mm"', root[0], count=1)
    updated_root = re.sub(
        r'\bviewBox="[^"]*"',
        f'viewBox="{view_x:.12g} {view_y:.12g} {view_width:.12g} {view_height + header:.12g}"',
        updated_root, count=1,
    )
    title_svg = (
        f'<text class="drawing-title" x="{view_x + view_width / 2:.12g}" '
        f'y="{view_y + 6.5 * units_per_mm:.12g}" text-anchor="middle" '
        f'style="font-family: DejaVu Sans, sans-serif; font-size: {4 * units_per_mm:.12g}px; '
        f'font-weight: bold; fill: black; stroke: none;">{escape(title)}</text>'
    )
    content = svg[root.end():closing]
    svg_path.write_text(
        f'{svg[:root.start()]}{updated_root}{title_svg}'
        f'<g class="drawing-title-content" transform="translate(0, {header:.12g})">'
        f'{content}</g>{svg[closing:]}', encoding="utf-8",
    )


def _drawing_pdf_sheet(svg: str, *, width: float, height: float, margin: float,
                       title_block: Mapping[str, str] | None = None,
                       filename: str = "", paper: str = "A4") -> str:
    """Place a finished SVG and optional title block without changing drawing scale."""
    root, drawing_width, drawing_height, _ = _drawing_svg_frame(svg)
    available_width, available_height = width - 2 * margin, height - 2 * margin
    if drawing_width > available_width + 1e-6 or drawing_height > available_height + 1e-6:
        raise ValueError(
            f"Drawing ({drawing_width:g} × {drawing_height:g} mm) does not fit "
            f"the paper's usable area ({available_width:g} × {available_height:g} mm). "
            "Choose larger paper or smaller margins; the drawing will not be scaled."
        )
    # The outer viewBox uses one unit per mm. Give the nested SVG numeric
    # viewport dimensions (not mm lengths), retaining its original viewBox.
    replacements = {"width": drawing_width, "height": drawing_height,
                    "x": (width - drawing_width) / 2, "y": (height - drawing_height) / 2}
    footer = ""
    if title_block is not None:
        block_x = width-TITLE_BLOCK_EDGE-TITLE_BLOCK_WIDTH
        block_y = height-TITLE_BLOCK_EDGE-TITLE_BLOCK_HEIGHT
        if block_x < TITLE_BLOCK_EDGE or block_y < TITLE_BLOCK_EDGE:
            raise ValueError("The drawing title block does not fit on this paper")
        # Leave a right-hand column on compact plans. Full-page composed sheets
        # retain their coordinates; their lower-right corner is left clear.
        if drawing_width+TITLE_BLOCK_EDGE+TITLE_BLOCK_GAP <= block_x:
            replacements["x"] = TITLE_BLOCK_EDGE
        footer = title_block_svg(title_block, filename=filename, scale=drawing_scale(svg),
                                 paper=paper, x=block_x, y=block_y)
    inner_root = root[0]
    for name, value in replacements.items():
        pattern = rf'\b{name}="[^"]*"'
        attribute = f'{name}="{value:g}"'
        if re.search(pattern, inner_root):
            inner_root = re.sub(pattern, attribute, inner_root, count=1)
        else:
            inner_root = inner_root[:-1] + f" {attribute}>"
    inner_svg = inner_root + svg[root.end():]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}mm" '
        f'height="{height:g}mm" viewBox="0 0 {width:g} {height:g}">'
        f'<rect width="{width:g}" height="{height:g}" fill="white"/>'
        f'{inner_svg}{footer}</svg>'
    )


def _export_drawing_pdf(
    svg_path: Path,
    pdf: str | PathLike[str],
    *,
    paper: str = "A4",
    orientation: str = "landscape",
    margin: Number = 10,
    inkscape: str | PathLike[str] = "inkscape",
) -> None:
    from pdf_utils import save_drawing_svg

    pdf_path, width, height, margin = _drawing_pdf_options(pdf, paper, orientation, margin)
    assert pdf_path is not None
    sheet = _drawing_pdf_sheet(
        svg_path.read_text(encoding="utf-8"), width=width, height=height, margin=margin,
        title_block=load_title_block(svg_path), filename=pdf_path.name, paper=paper,
    )
    inkscape_command = shutil.which(str(inkscape))
    if inkscape_command is None:
        raise FileNotFoundError(f"Inkscape executable not found: {inkscape}")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    sheet_path = save_drawing_svg(svg_path, pdf_path, svg=sheet)
    # Replace an existing PDF only after a successful, nonempty export.
    with TemporaryDirectory(prefix=f".{pdf_path.stem}-pdf-", dir=pdf_path.parent) as directory:
        temporary_pdf = Path(directory) / pdf_path.name
        subprocess.run([
            inkscape_command, str(sheet_path),
            f"--export-filename={temporary_pdf}", "--export-type=pdf",
            "--export-area-page", "--batch-process",
        ], check=True)
        if not temporary_pdf.is_file() or temporary_pdf.stat().st_size == 0:
            raise RuntimeError(f"Inkscape did not create the PDF drawing: {pdf_path}")
        temporary_pdf.replace(pdf_path)
    print(f"[drawing render] Inkscape PDF created: {pdf_path} "
          f"({paper} {orientation}, scale preserved)", flush=True)


def _render_existing_drawing(
    ifc: Path,
    drawing_guid: str,
    output: str | PathLike[str],
    *,
    png: bool,
    png_dpi: Number,
    blender: str | PathLike[str],
    inkscape: str | PathLike[str],
    pdf: str | PathLike[str] | None = None,
    paper: str = "A4",
    orientation: str = "landscape",
    margin: Number = 10,
    title: str | None = None,
    tables: bool = True,
) -> Path:
    """Render a persisted Bonsai drawing from an IFC file."""
    output_path = Path(output)
    if output_path.suffix.lower() != ".svg":
        raise ValueError("drawing output must use the .svg extension")
    if not isinstance(png, bool):
        raise TypeError("png must be a boolean")
    if not isinstance(tables, bool):
        raise TypeError("tables must be a boolean")
    png_dpi = _number(png_dpi, "png_dpi")
    if png_dpi <= 0:
        raise ValueError("png_dpi must be greater than zero")

    blender_command = shutil.which(str(blender))
    if blender_command is None:
        raise FileNotFoundError(f"Blender executable not found: {blender}")
    script_path = Path(__file__).resolve().parent / "bonsai_scripts" / "render_drawing.py"
    if not script_path.is_file():
        raise FileNotFoundError(f"Bonsai drawing script not found: {script_path}")

    absolute_output = output_path.resolve()
    absolute_output.parent.mkdir(parents=True, exist_ok=True)
    if absolute_output.exists():
        if not absolute_output.is_file():
            raise IsADirectoryError(f"drawing output is not a file: {absolute_output}")
        absolute_output.unlink()

    model = ifcopenshell.open(str(ifc))
    drawing = model.by_guid(drawing_guid)
    drawing_properties = ifcopenshell.util.element.get_pset(
        drawing,
        "EPset_Drawing",
    )
    target_view = drawing_properties.get("TargetView") if drawing_properties else None
    render_ifc = Path(ifc).resolve()
    temporary_directory: TemporaryDirectory[str] | None = None
    hidden_elements = _remove_3d_only_elements(model)
    close_doors = target_view == "ELEVATION_VIEW" and bool(
        drawing_properties.get("DoorsClosed", False)
    )
    if close_doors:
        closed_doors = _close_door_bodies(model)
        print(
            f"[drawing render] Closed {closed_doors} door bodies in temporary "
            f"elevation model",
            flush=True,
        )
    if hidden_elements or close_doors:
        temporary_directory = TemporaryDirectory(prefix="ifc-drawing-")
        render_ifc = Path(temporary_directory.name) / Path(ifc).name
        model.write(str(render_ifc))
    if hidden_elements:
        print(
            f"[drawing render] Excluded {hidden_elements} 3D-only elements "
            "from the temporary drawing model",
            flush=True,
        )

    command = [
        blender_command,
        "--python-exit-code",
        "1",
        "--python",
        str(script_path),
        "--",
        "--ifc",
        str(render_ifc),
        "--drawing-guid",
        drawing_guid,
        "--output",
        str(absolute_output),
    ]
    print(
        f"[drawing render] Launching Blender/Bonsai for {drawing_guid}; "
        f"output={absolute_output}",
        flush=True,
    )
    render_started_at = monotonic()
    try:
        result = subprocess.run(command, check=True)
    except BaseException:
        print(
            f"[drawing render] Blender/Bonsai aborted after "
            f"{monotonic() - render_started_at:.2f}s",
            flush=True,
        )
        raise
    finally:
        if temporary_directory is not None:
            temporary_directory.cleanup()
    print(
        f"[drawing render] Blender/Bonsai exited with code "
        f"{result.returncode} after {monotonic() - render_started_at:.2f}s",
        flush=True,
    )
    if not absolute_output.is_file() or absolute_output.stat().st_size == 0:
        raise RuntimeError(f"Bonsai did not create the SVG drawing: {absolute_output}")
    _postprocess_drawing_circles(absolute_output, model, drawing)
    _postprocess_wood_siding_pattern(absolute_output, drawing_properties or {})
    add_roof_tile_patterns(absolute_output, model)
    model_line_width = (
        drawing_properties.get("ModelLineWidth")
        if drawing_properties
        else None
    )
    if model_line_width is not None:
        _postprocess_model_line_width(
            absolute_output,
            width=float(model_line_width),
        )
    if target_view == "PLAN_VIEW":
        cut_z = float(
            ifcopenshell.util.placement.get_local_placement(
                drawing.ObjectPlacement
            )[2, 3]
        )
        projected_wood_color = (
            drawing_properties.get("UnstyledTimberColor",
                                   drawing_properties.get("ProjectedWoodColor"))
            if drawing_properties
            else None
        )
        wood_styler = (
            _postprocess_projected_wood_surface_styles
            if drawing_properties and drawing_properties.get("FillMode") == "SHAPELY"
            else _postprocess_projected_wood_fills
        )
        wood_styler(
            absolute_output,
            color=(
                str(projected_wood_color)
                if projected_wood_color
                else None
            ),
            styles=_timber_schedule_member_styles(
                drawing_properties or {}
            ),
        )
        _postprocess_miako_slab_end_faces(absolute_output)
        _postprocess_miako_beam_shell_shared_edges(absolute_output)
        _postprocess_roof_opening_masks(absolute_output)
        _postprocess_wall_insulation_batting(absolute_output)
        _postprocess_door_overheads(
            absolute_output,
            mask_global_ids=_overhead_mask_global_ids(model, cut_z),
        )
        _postprocess_wall_insulation_backdrop(absolute_output)
    else:
        timber_styles = _timber_schedule_member_styles(drawing_properties or {})
        unstyled_color = (drawing_properties or {}).get("UnstyledTimberColor")
        if timber_styles or unstyled_color:
            _postprocess_projected_wood_surface_styles(
                absolute_output,
                view="elevation",
                include_cuts=True,
                color=str(unstyled_color) if unstyled_color else None,
                styles=timber_styles,
            )
        _postprocess_wall_insulation_batting(absolute_output)
        _postprocess_roof_batting(absolute_output)
        _postprocess_elevation_wall_insulation_depth(
            absolute_output,
            model,
            drawing,
        )
        _postprocess_under_rafter_batting_depth(absolute_output)
        _postprocess_pavatex_batting(absolute_output)
        _postprocess_elevation_opening_overlays(
            absolute_output,
            model,
            drawing,
        )
        _postprocess_miako_reinforcement_overlays(absolute_output)
        _postprocess_vapour_barrier_overlays(absolute_output)
        _postprocess_ring_beam_stirrups(
            absolute_output,
            model,
            drawing,
        )
    section_outline_width = (drawing_properties or {}).get("SectionOutlineWidth")
    if section_outline_width is not None:
        count = add_section_outlines(
            absolute_output, model, drawing, width_mm=float(section_outline_width),
            color=(drawing_properties or {}).get("SectionOutlineColor", "black"),
            projected_walls=(drawing_properties or {}).get("SectionOutlineProjectedWalls", True),
            offset_ratio=(drawing_properties or {}).get("SectionOutlineOffsetRatio", 0.25),
        )
        print(f"[drawing render] Added {count} exposed section outlines ({section_outline_width:g} mm)", flush=True)
    if target_view == "ELEVATION_VIEW" and (drawing_properties or {}).get("HideProjectedRingBeamSeams"):
        count = remove_projected_ring_beam_seams(absolute_output, model)
        print(f"[drawing render] Cleaned projected ring-beam seams in {count} strokes", flush=True)
    _postprocess_background_annotations(absolute_output)
    if target_view != "PLAN_VIEW":
        _, width_mm, _, view_box = _drawing_svg_frame(absolute_output.read_text(encoding="utf-8"))
        add_terrain_overlay(absolute_output, drawing, width_mm=width_mm, view_box=view_box)
        _postprocess_elevation_furniture_labels(absolute_output)
        _postprocess_hexagon_marker_overlays(absolute_output)
    _postprocess_angle_labels(absolute_output, drawing_properties or {})
    _postprocess_note_overlays(absolute_output)
    _postprocess_cut_symbol_overlays(absolute_output)
    if tables:
        _postprocess_right_panel(
            absolute_output,
            drawing_properties or {},
        )
    _postprocess_foreground_annotations(absolute_output)
    _postprocess_change_floor_symbol_overlays(absolute_output)
    _postprocess_roof_batting_overlays(absolute_output)
    _postprocess_dimension_overlays(absolute_output)
    _postprocess_floor_corner_overlays(absolute_output)
    _postprocess_electrical_symbol_overlays(absolute_output)
    _postprocess_drawing_line_colors(absolute_output)
    resolved_title = title if title is not None else Path(pdf if pdf is not None else output_path).stem
    scale = (drawing_properties or {}).get("Scale")
    if scale is not None:
        ratio = Fraction(str(scale))
        scale_label = f"{ratio.numerator}:{ratio.denominator}"
    else:
        scale_label = (drawing_properties or {}).get("HumanScale")
    if scale_label and not resolved_title.endswith(f" {scale_label}"):
        resolved_title = f"{resolved_title} {scale_label}"
    _postprocess_drawing_title(absolute_output, resolved_title)
    dimension_index = write_dimension_index(absolute_output, model, drawing)
    print(f"[drawing render] Dimension source index: {dimension_index}", flush=True)

    if png:
        inkscape_command = shutil.which(str(inkscape))
        if inkscape_command is None:
            raise FileNotFoundError(f"Inkscape executable not found: {inkscape}")
        png_output = absolute_output.with_suffix(".png")
        if png_output.exists():
            if not png_output.is_file():
                raise IsADirectoryError(f"PNG output is not a file: {png_output}")
        with TemporaryDirectory(
            prefix=f".{png_output.stem}-raster-",
            dir=png_output.parent,
        ) as raster_directory:
            temporary_png = Path(raster_directory) / png_output.name
            subprocess.run(
                [
                    inkscape_command,
                    str(absolute_output),
                    f"--export-filename={temporary_png}",
                    f"--export-dpi={png_dpi:g}",
                    "--export-area-page",
                    "--batch-process",
                    "--export-background=white",
                    "--export-background-opacity=255",
                ],
                check=True,
            )
            if not temporary_png.is_file() or temporary_png.stat().st_size == 0:
                raise RuntimeError(
                    f"Inkscape did not create the PNG drawing: {png_output}"
                )
            png_size = temporary_png.stat().st_size
            temporary_png.replace(png_output)
        print(
            f"[drawing render] Inkscape PNG created: {png_output} "
            f"({png_size} bytes)",
            flush=True,
        )

    if pdf is not None:
        _export_drawing_pdf(absolute_output, pdf, paper=paper, orientation=orientation,
                            margin=margin, inkscape=inkscape)

    return output_path


class House:
    """An IFC project containing one site and one building.

    All public coordinates and dimensions are expressed in metres.  The
    underlying IFC file also uses metres, which keeps generated values easy to
    inspect while remaining compatible with IFC viewers such as Bonsai.
    ``colors`` may define default 3D colors for ``"beam"``, ``"block"``,
    ``"chimney"``, ``"wall"``, ``"door"``, ``"furniture"`, ``"slab"``,
    ``"stair"``, and ``"window"`` elements using named colors or
    ``#RGB``/``#RRGGBB`` values.  ``asset_library`` may override the
    automatically discovered Bonsai furniture-library IFC path.
    The ``"cylinder"`` color category controls generic cylinders.
    The ``"box"`` color category controls generic rectangular boxes.
    Set ``mirror_x=True`` to reflect exported IFC geometry and drawings across
    the global ``x=0`` plane.  The live Python objects retain their original
    coordinates, so geometry can continue to refer to values returned by
    walls, roof planes, stairs, and other helpers without double reflection.
    """

    def __init__(
        self,
        name: str,
        *,
        colors: Mapping[str, str] | None = None,
        asset_library: str | PathLike[str] | None = None,
        mirror_x: bool = False,
    ) -> None:
        self.name = _name(name, "name")
        if not isinstance(mirror_x, bool):
            raise TypeError("mirror_x must be a boolean")
        self.mirror_x = mirror_x
        if colors is None:
            colors = {}
        elif not isinstance(colors, Mapping):
            raise TypeError("colors must be a mapping")
        allowed_colors = {
            "beam",
            "block",
            "box",
            "chimney",
            "cylinder",
            "wall",
            "door",
            "furniture",
            "slab",
            "stair",
            "window",
        }
        self._default_colors: dict[str, tuple[float, float, float]] = {}
        for category, color in colors.items():
            if not isinstance(category, str):
                raise TypeError("color category names must be strings")
            category = category.strip().lower()
            if category not in allowed_colors:
                choices = ", ".join(sorted(allowed_colors))
                raise ValueError(f"color category must be one of: {choices}")
            self._default_colors[category] = _color(color, f"{category} color")
        self.model = ifcopenshell.api.project.create_file(version="IFC4")

        self.project = ifcopenshell.api.root.create_entity(
            self.model, ifc_class="IfcProject", name=self.name
        )
        units = [
            ifcopenshell.api.unit.add_si_unit(
                self.model, unit_type="LENGTHUNIT"
            ),
            ifcopenshell.api.unit.add_si_unit(self.model, unit_type="AREAUNIT"),
            ifcopenshell.api.unit.add_si_unit(self.model, unit_type="VOLUMEUNIT"),
        ]
        ifcopenshell.api.unit.assign_unit(self.model, units=units)

        model_context = ifcopenshell.api.context.add_context(
            self.model, context_type="Model"
        )
        self._body_context = ifcopenshell.api.context.add_context(
            self.model,
            context_type="Model",
            context_identifier="Body",
            target_view="MODEL_VIEW",
            parent=model_context,
        )
        plan_context = ifcopenshell.api.context.add_context(
            self.model, context_type="Plan"
        )
        self._axis_context = ifcopenshell.api.context.add_context(
            self.model,
            context_type="Plan",
            context_identifier="Axis",
            target_view="GRAPH_VIEW",
            parent=plan_context,
        )
        self._plan_body_context = ifcopenshell.api.context.add_context(
            self.model,
            context_type="Plan",
            context_identifier="Body",
            target_view="PLAN_VIEW",
            parent=plan_context,
        )
        self._annotation_context = ifcopenshell.api.context.add_context(
            self.model,
            context_type="Plan",
            context_identifier="Annotation",
            target_view="PLAN_VIEW",
            parent=plan_context,
        )

        self.site = ifcopenshell.api.root.create_entity(
            self.model, ifc_class="IfcSite", name="Site"
        )
        self.building = ifcopenshell.api.root.create_entity(
            self.model, ifc_class="IfcBuilding", name=self.name
        )
        ifcopenshell.api.aggregate.assign_object(
            self.model, products=[self.site], relating_object=self.project
        )
        ifcopenshell.api.aggregate.assign_object(
            self.model, products=[self.building], relating_object=self.site
        )
        ifcopenshell.api.geometry.edit_object_placement(
            self.model, product=self.site
        )
        ifcopenshell.api.geometry.edit_object_placement(
            self.model, product=self.building
        )

        self._storeys: list[Storey] = []
        self._drawings: list[Drawing] = []
        self._plan_annotations: list[ifcopenshell.entity_instance] = []
        self._furniture_label_specs: list[_FurnitureLabelSpec] = []
        self._materials: dict[str, ifcopenshell.entity_instance] = {}
        self._wall_type_layouts: dict[int, tuple[float, float]] = {}
        self._wall_type_styles: dict[int, ifcopenshell.entity_instance | None] = {}
        self._vertical_wall_types: dict[
            tuple[str, float, tuple[tuple[str, float], ...]],
            ifcopenshell.entity_instance,
        ] = {}
        self._horizontal_frame_count = 0
        self._vertical_frame_count = 0
        self._facade_layer_count = 0
        self._surface_styles: dict[
            tuple[tuple[float, float, float], float],
            ifcopenshell.entity_instance,
        ] = {}
        self._miako_component_types: dict[
            tuple[object, ...], ifcopenshell.entity_instance
        ] = {}
        self._floor_layer_types: dict[
            tuple[object, ...], ifcopenshell.entity_instance
        ] = {}
        self._ifc_path: Path | None = None
        self.assets = AssetCatalog(self, asset_library)

    @staticmethod
    def _placement_depth(product: ifcopenshell.entity_instance) -> int:
        """Return the number of parent placements above ``product``."""
        placement = product.ObjectPlacement
        depth = 0
        while placement is not None and placement.is_a("IfcLocalPlacement"):
            placement = placement.PlacementRelTo
            if placement is not None:
                depth += 1
        return depth

    @staticmethod
    def _representation_contains_text(
        representation: ifcopenshell.entity_instance,
    ) -> bool:
        """Return whether a representation directly contains readable text."""
        return any(
            item.is_a("IfcTextLiteral")
            for item in representation.Items or ()
        )

    @staticmethod
    def _orient_mirrored_text_placement(placement: np.ndarray) -> bool:
        """Keep mirrored text horizontal or readable from bottom to top."""
        text_direction = placement[:2, 0]
        if text_direction[0] < -1e-9 or (
            abs(float(text_direction[0])) <= 1e-9
            and text_direction[1] < 0
        ):
            placement[:3, 0] *= -1
            placement[:3, 1] *= -1
            return True
        return False

    @staticmethod
    def _swap_left_right(value: str | None) -> str | None:
        """Swap LEFT and RIGHT tokens without disturbing other enum text."""
        if value is None:
            return None
        return value.replace("LEFT", "__MIRROR_LEFT__").replace(
            "RIGHT", "LEFT"
        ).replace("__MIRROR_LEFT__", "RIGHT")

    @staticmethod
    def _orient_mirrored_dimension(
        representation: ifcopenshell.entity_instance,
        original_placement: np.ndarray,
        world_reflection: np.ndarray,
    ) -> None:
        """Keep Bonsai's generated dimension text in a readable direction."""
        for item in representation.Items or ():
            if (
                not item.is_a("IfcIndexedPolyCurve")
                or item.Segments
                or len(item.Points.CoordList) != 2
            ):
                continue
            coordinates = item.Points.CoordList
            world_points = []
            for point in coordinates:
                point_3d = (*point, 0.0) if len(point) == 2 else point
                world_points.append(
                    world_reflection
                    @ original_placement
                    @ np.array((*point_3d, 1.0), dtype=float)
                )
            delta = world_points[1] - world_points[0]
            if delta[0] < -1e-9 or (
                abs(float(delta[0])) <= 1e-9 and delta[1] < 0
            ):
                item.Points.CoordList = tuple(reversed(coordinates))

    def _mirror_export_model_x(self, model: ifcopenshell.file) -> None:
        """Reflect one disposable IFC model copy across global ``x=0``.

        IFC local placements are necessarily right-handed.  Each exported
        product therefore receives a right-handed reflected placement while
        its representation receives the complementary local-X reflection.
        Their product is the desired world-space reflection.  Text and the
        symmetric drawing camera box deliberately omit the representation
        reflection so lettering stays readable and camera loading stays
        conventional.
        """
        world_reflection = np.diag((-1.0, 1.0, 1.0, 1.0))
        local_reflection = np.diag((-1.0, 1.0, 1.0, 1.0))
        placed_products = [
            product
            for product in model.by_type("IfcProduct")
            if getattr(product, "ObjectPlacement", None) is not None
        ]
        original_placements = {
            product.id(): ifcopenshell.util.placement.get_local_placement(
                product.ObjectPlacement
            )
            for product in placed_products
        }
        for product in sorted(placed_products, key=self._placement_depth):
            mirrored_placement = (
                world_reflection
                @ original_placements[product.id()]
                @ local_reflection
            )
            product_shape = getattr(product, "Representation", None)
            if product_shape is not None and any(
                self._representation_contains_text(representation)
                for representation in product_shape.Representations or ()
            ):
                text_was_reoriented = self._orient_mirrored_text_placement(
                    mirrored_placement
                )
                if text_was_reoriented and product.is_a("IfcAnnotation"):
                    classes = (
                        ifcopenshell.util.element.get_pset(
                            product,
                            "EPset_Annotation",
                            "Classes",
                        )
                        or ""
                    ).split()
                    if "door-dimension-width" in classes:
                        mirrored_placement[:3, 3] += (
                            mirrored_placement[:3, 1]
                            * 2
                            * _DOOR_DIMENSION_WIDTH_OFFSET
                        )
                    elif "door-dimension-height" in classes:
                        mirrored_placement[:3, 3] -= (
                            mirrored_placement[:3, 1]
                            * 2
                            * _DOOR_DIMENSION_HEIGHT_OFFSET
                        )
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=product,
                matrix=mirrored_placement,
                is_si=True,
                should_transform_children=True,
            )

        mirrored_product_shapes: set[int] = set()
        for product in model.by_type("IfcProduct"):
            product_shape = getattr(product, "Representation", None)
            if (
                product_shape is None
                or product_shape.id() in mirrored_product_shapes
            ):
                continue
            mirrored_product_shapes.add(product_shape.id())
            is_drawing_camera = (
                product.is_a("IfcAnnotation")
                and getattr(product, "ObjectType", None) == "DRAWING"
            )
            is_dimension = (
                product.is_a("IfcAnnotation")
                and getattr(product, "ObjectType", None) == "DIMENSION"
            )
            mirrored_representations = []
            for representation in product_shape.Representations or ():
                if (
                    is_drawing_camera
                    or self._representation_contains_text(representation)
                ):
                    mirrored_representations.append(representation)
                    continue
                if is_dimension:
                    self._orient_mirrored_dimension(
                        representation,
                        original_placements[product.id()],
                        world_reflection,
                    )
                mapping_origin = model.createIfcAxis2Placement3D(
                    model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                    model.createIfcDirection((0.0, 0.0, 1.0)),
                    model.createIfcDirection((1.0, 0.0, 0.0)),
                )
                representation_map = model.createIfcRepresentationMap(
                    mapping_origin,
                    representation,
                )
                mapping_target = model.createIfcCartesianTransformationOperator3D(
                    model.createIfcDirection((-1.0, 0.0, 0.0)),
                    model.createIfcDirection((0.0, 1.0, 0.0)),
                    model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                    1.0,
                    model.createIfcDirection((0.0, 0.0, 1.0)),
                )
                mapped_item = model.createIfcMappedItem(
                    representation_map,
                    mapping_target,
                )
                mirrored_representations.append(
                    model.createIfcShapeRepresentation(
                        representation.ContextOfItems,
                        representation.RepresentationIdentifier,
                        "MappedRepresentation",
                        [mapped_item],
                    )
                )
            product_shape.Representations = mirrored_representations

        for door in (*model.by_type("IfcDoor"), *model.by_type("IfcDoorType")):
            operation = getattr(door, "OperationType", None)
            if operation is not None:
                door.OperationType = self._swap_left_right(operation)
        for window in (
            *model.by_type("IfcWindow"),
            *model.by_type("IfcWindowType"),
        ):
            partition = getattr(window, "PartitioningType", None)
            if partition is not None:
                window.PartitioningType = self._swap_left_right(partition)

    def _export_model(self) -> ifcopenshell.file:
        """Return the live model or a disposable, transformed export copy."""
        if not self.mirror_x:
            return self.model
        export_model = ifcopenshell.file.from_string(self.model.to_string())
        self._mirror_export_model_x(export_model)
        return export_model

    def _write_model(self, path: str | PathLike[str]) -> None:
        """Write current state, applying export-only transforms when enabled."""
        self._export_model().write(str(path))

    def _surface_style(
        self,
        category: Literal[
            "beam",
            "block",
            "box",
            "chimney",
            "cylinder",
            "wall",
            "door",
            "furniture",
            "slab",
            "stair",
            "window",
        ],
        *,
        color: str | None,
        transparency: Number,
    ) -> ifcopenshell.entity_instance | None:
        transparency = _number(transparency, "transparency")
        if not 0 <= transparency <= 1:
            raise ValueError("transparency must be between 0 and 1")
        rgb = self._default_colors.get(category) if color is None else _color(
            color, "color"
        )
        if rgb is None:
            return None
        key = (rgb, transparency)
        style = self._surface_styles.get(key)
        if style is not None:
            return style
        style = ifcopenshell.api.style.add_style(
            self.model,
            name=(
                f"3D {rgb[0]:.3f} {rgb[1]:.3f} {rgb[2]:.3f} "
                f"alpha {1 - transparency:.3f}"
            ),
        )
        ifcopenshell.api.style.add_surface_style(
            self.model,
            style=style,
            ifc_class="IfcSurfaceStyleShading",
            attributes={
                "SurfaceColour": {
                    "Name": None,
                    "Red": rgb[0],
                    "Green": rgb[1],
                    "Blue": rgb[2],
                },
                "Transparency": transparency,
            },
        )
        self._surface_styles[key] = style
        return style

    def _add_frame_insulation_blocks(
        self,
        *,
        wall: Wall,
        frame_name: str,
        side: WallSide,
        offset: float,
        depth: float,
        bays: Sequence[tuple[float, float, float, float]],
        material_name: str,
        color: str | None,
        transparency: float,
        trim_openings: bool,
        space_before_openings: float = 0,
        space_after_openings: float = 0,
        space_below_openings: float = 0,
        space_above_openings: float = 0,
    ) -> tuple[ifcopenshell.entity_instance, ...]:
        """Create one opening-aware insulation element for every frame bay."""
        model = self.model
        surface_style = self._surface_style(
            "block",
            color=color,
            transparency=transparency,
        )
        ifc_material = self._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model,
                name=material_name,
                category="insulation",
            )
            self._materials[material_name] = ifc_material

        if side == "left":
            body_offset = wall.body_offset + wall.thickness + offset
        else:
            body_offset = wall.body_offset - offset - depth
        opening_overlap = 0.01
        blocks: list[ifcopenshell.entity_instance] = []
        for bay_index, (bay_start, bay_end, bay_bottom, bay_top) in enumerate(
            bays, start=1
        ):
            bay_width = bay_end - bay_start
            bay_height = bay_top - bay_bottom
            if bay_width <= 1e-9 or bay_height <= 1e-9:
                continue
            block_name = f"{frame_name} Insulation {bay_index}"
            block = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcBuildingElementPart",
                name=block_name,
                predefined_type="USERDEFINED",
            )
            block.ObjectType = "FACADE_INSULATION"
            ifcopenshell.api.spatial.assign_container(
                model,
                products=[block],
                relating_structure=wall.storey.element,
            )
            placement = wall._placement(bay_start, bay_bottom)
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=block,
                matrix=placement,
                is_si=True,
            )
            body = ifcopenshell.api.geometry.add_wall_representation(
                model,
                context=self._body_context,
                length=bay_width,
                height=bay_height,
                thickness=depth,
                offset=body_offset,
            )
            clippings = _local_clippings(
                wall.cuts,
                placement,
                (bay_width / 2, body_offset + depth / 2, bay_height / 2),
            )
            _clip_body_representation(model, block, body, clippings)
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=block,
                representation=body,
            )
            if surface_style is not None:
                ifcopenshell.api.style.assign_representation_styles(
                    model,
                    shape_representation=body,
                    styles=[surface_style],
                )
            ifcopenshell.api.material.assign_material(
                model,
                products=[block],
                type="IfcMaterial",
                material=ifc_material,
            )

            if trim_openings:
                for opening_index, (
                    opening_start,
                    opening_end,
                    opening_bottom,
                    opening_top,
                ) in enumerate(wall._openings, start=1):
                    cut_start = opening_start - space_before_openings
                    cut_end = opening_end + space_after_openings
                    cut_bottom = opening_bottom - space_below_openings
                    cut_top = opening_top + space_above_openings
                    if (
                        bay_start >= cut_end - 1e-9
                        or cut_start >= bay_end - 1e-9
                        or bay_bottom >= cut_top - 1e-9
                        or cut_bottom >= bay_top - 1e-9
                    ):
                        continue
                    opening = ifcopenshell.api.root.create_entity(
                        model,
                        ifc_class="IfcOpeningElement",
                        name=f"{block_name} Opening {opening_index}",
                        predefined_type="OPENING",
                    )
                    opening_body = ifcopenshell.api.geometry.add_wall_representation(
                        model,
                        context=self._body_context,
                        length=cut_end - cut_start,
                        height=cut_top - cut_bottom,
                        thickness=depth + 2 * opening_overlap,
                        offset=body_offset - opening_overlap,
                    )
                    ifcopenshell.api.geometry.assign_representation(
                        model,
                        product=opening,
                        representation=opening_body,
                    )
                    ifcopenshell.api.feature.add_feature(
                        model,
                        feature=opening,
                        element=block,
                    )
                    opening_placement = wall._placement(cut_start, cut_bottom)
                    ifcopenshell.api.geometry.edit_object_placement(
                        model,
                        product=opening,
                        matrix=opening_placement,
                        is_si=True,
                    )

            block_pset = ifcopenshell.api.pset.add_pset(
                model,
                product=block,
                name="BBIM_FrameInsulation",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=block_pset,
                properties={
                    "BayIndex": bay_index,
                    "BayStart": bay_start,
                    "BayEnd": bay_end,
                    "Bottom": bay_bottom,
                    "Top": bay_top,
                    "Depth": depth,
                },
            )
            blocks.append(block)
        return tuple(blocks)

    def wall_type(
        self,
        name: str,
        *,
        layers: Sequence[LayerItem],
        color: str | None = None,
        transparency: Number = 0,
    ) -> ifcopenshell.entity_instance:
        """Create a reusable wall type from ordered material layers.

        Each layer is a ``(material_name, thickness)`` pair.  Thicknesses are
        expressed in metres and their sum defines the thickness of every wall
        occurrence using this type.  Looking from ``start`` towards ``end``,
        layers are ordered from left to right (local positive Y to negative Y).
        An optional ``"axis"`` item places the wall's reference line at that
        boundary.  Without it, the construction is centred on the reference
        line.  ``color`` and ``transparency`` set the default 3D appearance of
        wall occurrences using this type.
        """
        type_name = _name(name, "name")
        if isinstance(layers, (str, bytes)):
            raise TypeError("layers must be a sequence of layer pairs")
        try:
            supplied_layers = list(layers)
        except TypeError as error:
            raise TypeError("layers must be a sequence of layer pairs") from error
        if not supplied_layers:
            raise ValueError("layers must contain at least one layer")

        normalised_layers: list[tuple[str, float]] = []
        axis_distance: float | None = None
        for index, supplied_layer in enumerate(supplied_layers, start=1):
            if isinstance(supplied_layer, str):
                if supplied_layer.strip().lower() != "axis":
                    raise ValueError(f'layer {index} string item must be "axis"')
                if axis_distance is not None:
                    raise ValueError("layers must contain at most one axis")
                axis_distance = sum(thickness for _, thickness in normalised_layers)
                continue
            try:
                material_name, thickness = supplied_layer
            except (TypeError, ValueError) as error:
                raise TypeError(
                    f"layer {index} must contain a material name and thickness"
                ) from error
            material_name = _name(material_name, f"layer {index} material name")
            thickness = _number(thickness, f"layer {index} thickness")
            if thickness <= 0:
                raise ValueError(f"layer {index} thickness must be greater than zero")
            normalised_layers.append((material_name, thickness))
        if not normalised_layers:
            raise ValueError("layers must contain at least one material layer")

        wall_type = ifcopenshell.api.root.create_entity(
            self.model,
            ifc_class="IfcWallType",
            name=type_name,
        )
        layer_set = ifcopenshell.api.material.add_material_set(
            self.model,
            name=type_name,
            set_type="IfcMaterialLayerSet",
        )
        for material_name, thickness in normalised_layers:
            material = self._materials.get(material_name)
            if material is None:
                material = ifcopenshell.api.material.add_material(
                    self.model,
                    name=material_name,
                )
                self._materials[material_name] = material
            layer = ifcopenshell.api.material.add_layer(
                self.model,
                layer_set=layer_set,
                material=material,
                name=material_name,
            )
            ifcopenshell.api.material.edit_layer(
                self.model,
                layer=layer,
                attributes={"LayerThickness": thickness},
            )
        ifcopenshell.api.material.assign_material(
            self.model,
            products=[wall_type],
            type="IfcMaterialLayerSet",
            material=layer_set,
        )
        total_thickness = sum(thickness for _, thickness in normalised_layers)
        left_thickness = (
            axis_distance if axis_distance is not None else total_thickness / 2
        )
        right_thickness = total_thickness - left_thickness
        self._wall_type_layouts[wall_type.id()] = (
            -right_thickness,
            left_thickness,
        )
        self._wall_type_styles[wall_type.id()] = self._surface_style(
            "wall",
            color=color,
            transparency=transparency,
        )
        return wall_type

    def add_vertical_frame(
        self,
        wall: Wall,
        *,
        offset: Number,
        width: Number,
        height: Number,
        depth: Number,
        gap: Number,
        lath_offsets: Sequence[Number],
        start_height: Number | None = None,
        side: WallSide = "right",
        material: str = "Wood",
        name: str | None = None,
        color: str | None = None,
        transparency: Number = 0,
        trim_openings: bool = True,
        space_before_openings: Number = 0,
        space_after_openings: Number = 0,
        space_above_openings: Number = 0,
        space_below_openings: Number = 0,
        insulation_material: str | None = None,
        insulation_color: str | None = None,
        insulation_transparency: Number = 0,
    ) -> VerticalFrame:
        """Add a regularly spaced frame of vertical laths beside ``wall``.

        ``side`` is viewed while looking from the wall's ``start`` towards
        its ``end``.  ``offset`` is measured outwards from that finished wall
        face to the inner face of every lath, and ``depth`` continues in the
        same outward direction.  ``start_height`` is measured above the host
        wall's storey elevation; when omitted it uses the wall's own bottom.

        ``lath_offsets`` contains mandatory lath start positions measured from
        the wall start.  Between each consecutive pair, additional laths are
        inserted with ``gap`` clear space between their edges; the final space
        before each mandatory position may be smaller.  Wall clipping planes
        are inherited, and laths are split around existing openings unless
        ``trim_openings`` is false.  ``space_before_openings``,
        ``space_after_openings``, ``space_above_openings``, and
        ``space_below_openings`` expand the clearance around each opening in
        wall-relative directions.  When
        ``insulation_material`` is supplied, one insulation block fills each
        bay between consecutive laths and inherits the opening cuts.  Add the
        returned assembly to an artificial visibility storey with
        :meth:`Storey.add` when desired.
        """
        if not isinstance(wall, Wall):
            raise TypeError("wall must be a Wall created by Storey.wall")
        if wall.file is not self.model or wall.storey.house is not self:
            raise ValueError("wall must belong to this house")
        side = _enum(side, "side", {"LEFT", "RIGHT"}).lower()
        offset = _number(offset, "offset")
        width = _number(width, "width")
        height = _number(height, "height")
        depth = _number(depth, "depth")
        gap = _number(gap, "gap")
        if offset < 0:
            raise ValueError("offset must not be negative")
        if width <= 0:
            raise ValueError("width must be greater than zero")
        if height <= 0:
            raise ValueError("height must be greater than zero")
        if depth <= 0:
            raise ValueError("depth must be greater than zero")
        if gap <= 0:
            raise ValueError("gap must be greater than zero")
        if isinstance(lath_offsets, (str, bytes)):
            raise TypeError("lath_offsets must be a sequence of numbers")
        try:
            supplied_lath_offsets = list(lath_offsets)
        except TypeError as error:
            raise TypeError(
                "lath_offsets must be a sequence of numbers"
            ) from error
        if len(supplied_lath_offsets) < 2:
            raise ValueError("lath_offsets must contain at least two positions")
        normalised_lath_offsets = tuple(
            _number(value, f"lath_offsets position {index}")
            for index, value in enumerate(supplied_lath_offsets, start=1)
        )
        for index, lath_offset in enumerate(normalised_lath_offsets):
            if (
                lath_offset < -1e-9
                or lath_offset + width > wall.length + 1e-9
            ):
                raise ValueError(
                    f"lath_offsets position {index + 1} must be within the wall length"
                )
            if index and lath_offset <= normalised_lath_offsets[index - 1] + 1e-9:
                raise ValueError("lath_offsets must be strictly increasing")
        if start_height is None:
            resolved_start_height = wall.start_height
        else:
            resolved_start_height = _number(start_height, "start_height")
            if resolved_start_height < 0:
                raise ValueError("start_height must not be negative")
        space_before_openings = _number(
            space_before_openings, "space_before_openings"
        )
        space_after_openings = _number(
            space_after_openings, "space_after_openings"
        )
        space_above_openings = _number(
            space_above_openings, "space_above_openings"
        )
        space_below_openings = _number(
            space_below_openings, "space_below_openings"
        )
        if space_before_openings < 0:
            raise ValueError("space_before_openings must not be negative")
        if space_after_openings < 0:
            raise ValueError("space_after_openings must not be negative")
        if space_above_openings < 0:
            raise ValueError("space_above_openings must not be negative")
        if space_below_openings < 0:
            raise ValueError("space_below_openings must not be negative")
        if not isinstance(trim_openings, bool):
            raise TypeError("trim_openings must be a boolean")
        material_name = _name(material, "material")
        resolved_insulation_material = (
            _name(insulation_material, "insulation_material")
            if insulation_material is not None
            else None
        )
        insulation_transparency = _number(
            insulation_transparency, "insulation_transparency"
        )
        if not 0 <= insulation_transparency <= 1:
            raise ValueError("insulation_transparency must be between 0 and 1")
        transparency = _number(transparency, "transparency")
        if not 0 <= transparency <= 1:
            raise ValueError("transparency must be between 0 and 1")

        lath_positions: list[float] = [normalised_lath_offsets[0]]
        lath_pitch = width + gap
        for segment_start, segment_end in zip(
            normalised_lath_offsets, normalised_lath_offsets[1:]
        ):
            position = segment_start + lath_pitch
            while position < segment_end - 1e-9:
                lath_positions.append(round(position, 12))
                position += lath_pitch
            lath_positions.append(segment_end)
        tangent = np.array(
            (
                (wall.end[0] - wall.start[0]) / wall.length,
                (wall.end[1] - wall.start[1]) / wall.length,
                0.0,
            ),
            dtype=float,
        )
        left_normal = np.array((-tangent[1], tangent[0], 0.0), dtype=float)
        if side == "left":
            outward = left_normal
            wall_face = wall.body_offset + wall.thickness
        else:
            outward = -left_normal
            wall_face = wall.body_offset
        wall_face_origin = np.array(
            (wall.start[0], wall.start[1], 0.0), dtype=float
        ) + wall_face * left_normal

        self._vertical_frame_count += 1
        frame_name = (
            _name(name, "name")
            if name is not None
            else f"Vertical Frame {self._vertical_frame_count}"
        )
        model = self.model
        assembly_element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcElementAssembly",
            name=frame_name,
            predefined_type="USERDEFINED",
        )
        assembly_element.ObjectType = "FACADE_VERTICAL_FRAME"
        assembly_element.AssemblyPlace = "SITE"
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[assembly_element],
            relating_structure=wall.storey.element,
        )
        assembly_placement = np.eye(4)
        assembly_placement[2, 3] = wall.storey.elevation
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=assembly_element,
            matrix=assembly_placement,
            is_si=True,
        )

        resolved_color = color
        if (
            resolved_color is None
            and "beam" not in self._default_colors
            and material_name.casefold() == "wood"
        ):
            resolved_color = "#8B5A2B"
        surface_style = self._surface_style(
            "beam",
            color=resolved_color,
            transparency=transparency,
        )
        ifc_material = self._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model,
                name=material_name,
                category=material_name.casefold(),
            )
            self._materials[material_name] = ifc_material

        frame_bottom = resolved_start_height
        frame_top = resolved_start_height + height
        members: list[ifcopenshell.entity_instance] = []
        for lath_index, lath_start in enumerate(lath_positions):
            segments: list[tuple[float, float]] = [(frame_bottom, frame_top)]
            if trim_openings:
                lath_end = lath_start + width
                removed_intervals = sorted(
                    (
                        max(
                            frame_bottom,
                            opening_bottom - space_below_openings,
                        ),
                        min(
                            frame_top,
                            opening_top + space_above_openings,
                        ),
                    )
                    for (
                        opening_start,
                        opening_end,
                        opening_bottom,
                        opening_top,
                    ) in wall._openings
                    if lath_start
                    < opening_end + space_after_openings - 1e-9
                    and opening_start - space_before_openings
                    < lath_end - 1e-9
                    and frame_bottom
                    < opening_top + space_above_openings - 1e-9
                    and opening_bottom - space_below_openings
                    < frame_top - 1e-9
                )
                if removed_intervals:
                    merged_intervals: list[list[float]] = []
                    for interval_start, interval_end in removed_intervals:
                        if (
                            not merged_intervals
                            or interval_start > merged_intervals[-1][1] + 1e-9
                        ):
                            merged_intervals.append([interval_start, interval_end])
                        else:
                            merged_intervals[-1][1] = max(
                                merged_intervals[-1][1], interval_end
                            )
                    segments = []
                    cursor = frame_bottom
                    for interval_start, interval_end in merged_intervals:
                        if interval_start > cursor + 1e-9:
                            segments.append((cursor, interval_start))
                        cursor = max(cursor, interval_end)
                    if cursor < frame_top - 1e-9:
                        segments.append((cursor, frame_top))

            for segment_index, (segment_bottom, segment_top) in enumerate(
                segments, start=1
            ):
                segment_height = segment_top - segment_bottom
                member_name = f"{frame_name} Lath {lath_index + 1}"
                if len(segments) > 1:
                    member_name += f".{segment_index}"
                member = ifcopenshell.api.root.create_entity(
                    model,
                    ifc_class="IfcMember",
                    name=member_name,
                    predefined_type="STUD",
                )
                member.ObjectType = "FACADE_LATH"

                centre = (
                    wall_face_origin
                    + (lath_start + width / 2) * tangent
                    + (offset + depth / 2) * outward
                )
                placement = np.eye(4)
                placement[:3, 0] = (0.0, 0.0, 1.0)
                placement[:3, 2] = outward
                placement[:3, 1] = np.cross(
                    placement[:3, 2], placement[:3, 0]
                )
                placement[:2, 3] = centre[:2]
                placement[2, 3] = wall.storey.elevation + segment_bottom
                ifcopenshell.api.spatial.assign_container(
                    model,
                    products=[member],
                    relating_structure=wall.storey.element,
                )
                ifcopenshell.api.geometry.edit_object_placement(
                    model,
                    product=member,
                    matrix=placement,
                    is_si=True,
                )

                profile = model.createIfcRectangleProfileDef(
                    "AREA",
                    f"{member_name} Profile",
                    None,
                    width,
                    depth,
                )
                body = ifcopenshell.api.geometry.add_profile_representation(
                    model,
                    context=self._body_context,
                    profile=profile,
                    depth=segment_height,
                    cardinal_point="mid-depth centre",
                    placement_zx_axes=((1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
                )
                clippings = _local_clippings(
                    wall.cuts,
                    placement,
                    (segment_height / 2, 0.0, 0.0),
                )
                _clip_body_representation(model, member, body, clippings)
                ifcopenshell.api.geometry.assign_representation(
                    model,
                    product=member,
                    representation=body,
                )
                if surface_style is not None:
                    ifcopenshell.api.style.assign_representation_styles(
                        model,
                        shape_representation=body,
                        styles=[surface_style],
                    )
                ifcopenshell.api.material.assign_material(
                    model,
                    products=[member],
                    type="IfcMaterial",
                    material=ifc_material,
                )
                common_pset = ifcopenshell.api.pset.add_pset(
                    model,
                    product=member,
                    name="Pset_MemberCommon",
                )
                ifcopenshell.api.pset.edit_pset(
                    model,
                    pset=common_pset,
                    properties={"LoadBearing": False},
                )
                members.append(member)

        insulation_blocks: tuple[ifcopenshell.entity_instance, ...] = ()
        if resolved_insulation_material is not None:
            insulation_bays = tuple(
                (
                    first_lath + width,
                    second_lath,
                    frame_bottom,
                    frame_top,
                )
                for first_lath, second_lath in zip(
                    lath_positions, lath_positions[1:]
                )
            )
            insulation_blocks = self._add_frame_insulation_blocks(
                wall=wall,
                frame_name=frame_name,
                side=side,
                offset=offset,
                depth=depth,
                bays=insulation_bays,
                material_name=resolved_insulation_material,
                color=insulation_color,
                transparency=insulation_transparency,
                trim_openings=trim_openings,
                space_before_openings=space_before_openings,
                space_after_openings=space_after_openings,
                space_below_openings=space_below_openings,
                space_above_openings=space_above_openings,
            )
        frame_elements = (*members, *insulation_blocks)
        if frame_elements:
            ifcopenshell.api.aggregate.assign_object(
                model,
                products=frame_elements,
                relating_object=assembly_element,
            )
        frame_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=assembly_element,
            name="BBIM_VerticalFrame",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=frame_pset,
            properties={
                "HostWall": wall.GlobalId,
                "Side": side,
                "Offset": offset,
                "Width": width,
                "Depth": depth,
                "StartHeight": resolved_start_height,
                "Height": height,
                "Gap": gap,
                "LathOffsets": json.dumps(normalised_lath_offsets),
                "LathPositions": json.dumps(lath_positions),
                "TrimOpenings": trim_openings,
                "SpaceBeforeOpenings": space_before_openings,
                "SpaceAfterOpenings": space_after_openings,
                "SpaceAboveOpenings": space_above_openings,
                "SpaceBelowOpenings": space_below_openings,
                "InsulationMaterial": resolved_insulation_material,
                "InsulationBlocks": json.dumps(
                    [block.GlobalId for block in insulation_blocks]
                ),
            },
        )
        return VerticalFrame(
            assembly_element,
            wall,
            side=side,
            offset=offset,
            width=width,
            depth=depth,
            start_height=resolved_start_height,
            height=height,
            gap=gap,
            lath_offsets=normalised_lath_offsets,
            lath_positions=tuple(lath_positions),
            space_before_openings=space_before_openings,
            space_after_openings=space_after_openings,
            space_above_openings=space_above_openings,
            space_below_openings=space_below_openings,
            insulation_material=resolved_insulation_material,
            insulation_blocks=insulation_blocks,
            members=tuple(members),
        )

    def add_horizontal_frame(
        self,
        wall: Wall,
        *,
        offset: Number,
        width: Number,
        depth: Number,
        gap: Number,
        lath_offsets: Sequence[Number],
        start_extension: Number = 0,
        end_extension: Number = 0,
        side: WallSide = "right",
        material: str = "Wood",
        name: str | None = None,
        color: str | None = None,
        transparency: Number = 0,
        trim_openings: bool = True,
        space_before_openings: Number = 0,
        space_after_openings: Number = 0,
        space_above_openings: Number = 0,
        space_below_openings: Number = 0,
        insulation_material: str | None = None,
        insulation_color: str | None = None,
        insulation_transparency: Number = 0,
    ) -> HorizontalFrame:
        """Add explicitly positioned horizontal laths beside ``wall``.

        ``side`` is viewed while looking from the wall's ``start`` towards
        its ``end``.  ``offset`` is measured outwards from that finished wall
        face to the inner face of every lath, and ``depth`` continues in the
        same outward direction.

        Each value in ``lath_offsets`` is the mandatory bottom of a lath,
        measured above the host wall's storey elevation.  Between each
        consecutive pair, additional laths are inserted with ``gap`` clear
        space between their edges; the final space before each mandatory
        position may be smaller.  ``width`` is the lath's vertical dimension.
        Every lath spans the wall from start to end, extended by
        ``start_extension`` before the start and ``end_extension`` beyond the
        end.  Laths are split around existing wall openings unless
        ``trim_openings`` is false.  ``space_before_openings``,
        ``space_after_openings``, ``space_above_openings``, and
        ``space_below_openings`` expand the clearance around each opening in
        wall-relative directions.  When ``insulation_material`` is supplied, one
        insulation block fills each bay between consecutive laths and inherits
        the opening cuts.  Add the returned assembly to an artificial
        visibility storey with :meth:`Storey.add` when desired.
        """
        if not isinstance(wall, Wall):
            raise TypeError("wall must be a Wall created by Storey.wall")
        if wall.file is not self.model or wall.storey.house is not self:
            raise ValueError("wall must belong to this house")
        side = _enum(side, "side", {"LEFT", "RIGHT"}).lower()
        offset = _number(offset, "offset")
        width = _number(width, "width")
        depth = _number(depth, "depth")
        gap = _number(gap, "gap")
        start_extension = _number(start_extension, "start_extension")
        end_extension = _number(end_extension, "end_extension")
        space_before_openings = _number(
            space_before_openings, "space_before_openings"
        )
        space_after_openings = _number(
            space_after_openings, "space_after_openings"
        )
        space_above_openings = _number(
            space_above_openings, "space_above_openings"
        )
        space_below_openings = _number(
            space_below_openings, "space_below_openings"
        )
        if offset < 0:
            raise ValueError("offset must not be negative")
        if width <= 0:
            raise ValueError("width must be greater than zero")
        if depth <= 0:
            raise ValueError("depth must be greater than zero")
        if gap <= 0:
            raise ValueError("gap must be greater than zero")
        #if start_extension < 0:
        #    raise ValueError("start_extension must not be negative")
        #if end_extension < 0:
        #    raise ValueError("end_extension must not be negative")
        if space_before_openings < 0:
            raise ValueError("space_before_openings must not be negative")
        if space_after_openings < 0:
            raise ValueError("space_after_openings must not be negative")
        if space_above_openings < 0:
            raise ValueError("space_above_openings must not be negative")
        if space_below_openings < 0:
            raise ValueError("space_below_openings must not be negative")
        if isinstance(lath_offsets, (str, bytes)):
            raise TypeError("lath_offsets must be a sequence of numbers")
        try:
            supplied_lath_offsets = list(lath_offsets)
        except TypeError as error:
            raise TypeError(
                "lath_offsets must be a sequence of numbers"
            ) from error
        if len(supplied_lath_offsets) < 2:
            raise ValueError("lath_offsets must contain at least two positions")
        normalised_lath_offsets = tuple(
            _number(value, f"lath_offsets position {index}")
            for index, value in enumerate(supplied_lath_offsets, start=1)
        )
        for index, lath_offset in enumerate(normalised_lath_offsets):
            if lath_offset < 0:
                raise ValueError("lath_offsets must not contain negative positions")
            if index and lath_offset <= normalised_lath_offsets[index - 1] + 1e-9:
                raise ValueError("lath_offsets must be strictly increasing")
        if not isinstance(trim_openings, bool):
            raise TypeError("trim_openings must be a boolean")
        material_name = _name(material, "material")
        resolved_insulation_material = (
            _name(insulation_material, "insulation_material")
            if insulation_material is not None
            else None
        )
        insulation_transparency = _number(
            insulation_transparency, "insulation_transparency"
        )
        if not 0 <= insulation_transparency <= 1:
            raise ValueError("insulation_transparency must be between 0 and 1")
        transparency = _number(transparency, "transparency")
        if not 0 <= transparency <= 1:
            raise ValueError("transparency must be between 0 and 1")

        lath_positions: list[float] = [normalised_lath_offsets[0]]
        lath_pitch = width + gap
        for segment_start, segment_end in zip(
            normalised_lath_offsets, normalised_lath_offsets[1:]
        ):
            position = segment_start + lath_pitch
            while position < segment_end - 1e-9:
                lath_positions.append(round(position, 12))
                position += lath_pitch
            lath_positions.append(segment_end)

        tangent = np.array(
            (
                (wall.end[0] - wall.start[0]) / wall.length,
                (wall.end[1] - wall.start[1]) / wall.length,
                0.0,
            ),
            dtype=float,
        )
        left_normal = np.array((-tangent[1], tangent[0], 0.0), dtype=float)
        if side == "left":
            outward = left_normal
            wall_face = wall.body_offset + wall.thickness
        else:
            outward = -left_normal
            wall_face = wall.body_offset
        wall_face_origin = np.array(
            (wall.start[0], wall.start[1], 0.0), dtype=float
        ) + wall_face * left_normal
        lath_length = wall.length + start_extension + end_extension

        self._horizontal_frame_count += 1
        frame_name = (
            _name(name, "name")
            if name is not None
            else f"Horizontal Frame {self._horizontal_frame_count}"
        )
        model = self.model
        assembly_element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcElementAssembly",
            name=frame_name,
            predefined_type="USERDEFINED",
        )
        assembly_element.ObjectType = "FACADE_HORIZONTAL_FRAME"
        assembly_element.AssemblyPlace = "SITE"
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[assembly_element],
            relating_structure=wall.storey.element,
        )
        assembly_placement = np.eye(4)
        assembly_placement[2, 3] = wall.storey.elevation
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=assembly_element,
            matrix=assembly_placement,
            is_si=True,
        )

        resolved_color = color
        if (
            resolved_color is None
            and "beam" not in self._default_colors
            and material_name.casefold() == "wood"
        ):
            resolved_color = "#8B5A2B"
        surface_style = self._surface_style(
            "beam",
            color=resolved_color,
            transparency=transparency,
        )
        ifc_material = self._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model,
                name=material_name,
                category=material_name.casefold(),
            )
            self._materials[material_name] = ifc_material

        frame_start = -start_extension
        frame_end = wall.length + end_extension
        members: list[ifcopenshell.entity_instance] = []
        for lath_index, lath_offset in enumerate(lath_positions, start=1):
            lath_top = lath_offset + width
            segments: list[tuple[float, float]] = [(frame_start, frame_end)]
            if trim_openings:
                removed_intervals = sorted(
                    (
                        max(
                            frame_start,
                            opening_start - space_before_openings,
                        ),
                        min(
                            frame_end,
                            opening_end + space_after_openings,
                        ),
                    )
                    for (
                        opening_start,
                        opening_end,
                        opening_bottom,
                        opening_top,
                    ) in wall._openings
                    if frame_start
                    < opening_end + space_after_openings - 1e-9
                    and opening_start - space_before_openings
                    < frame_end - 1e-9
                    and lath_offset
                    < opening_top + space_above_openings - 1e-9
                    and opening_bottom - space_below_openings
                    < lath_top - 1e-9
                )
                if removed_intervals:
                    merged_intervals: list[list[float]] = []
                    for interval_start, interval_end in removed_intervals:
                        if (
                            not merged_intervals
                            or interval_start > merged_intervals[-1][1] + 1e-9
                        ):
                            merged_intervals.append([interval_start, interval_end])
                        else:
                            merged_intervals[-1][1] = max(
                                merged_intervals[-1][1], interval_end
                            )
                    segments = []
                    cursor = frame_start
                    for interval_start, interval_end in merged_intervals:
                        if interval_start > cursor + 1e-9:
                            segments.append((cursor, interval_start))
                        cursor = max(cursor, interval_end)
                    if cursor < frame_end - 1e-9:
                        segments.append((cursor, frame_end))

            for segment_index, (segment_start, segment_end) in enumerate(
                segments, start=1
            ):
                segment_length = segment_end - segment_start
                member_name = f"{frame_name} Lath {lath_index}"
                if len(segments) > 1:
                    member_name += f".{segment_index}"
                member = ifcopenshell.api.root.create_entity(
                    model,
                    ifc_class="IfcMember",
                    name=member_name,
                    predefined_type="MEMBER",
                )
                member.ObjectType = "FACADE_LATH"

                member_start = (
                    wall_face_origin
                    + segment_start * tangent
                    + (offset + depth / 2) * outward
                )
                placement = np.eye(4)
                placement[:3, 0] = tangent
                placement[:3, 1] = left_normal
                placement[:3, 2] = (0.0, 0.0, 1.0)
                placement[:2, 3] = member_start[:2]
                placement[2, 3] = (
                    wall.storey.elevation + lath_offset + width / 2
                )
                ifcopenshell.api.spatial.assign_container(
                    model,
                    products=[member],
                    relating_structure=wall.storey.element,
                )
                ifcopenshell.api.geometry.edit_object_placement(
                    model,
                    product=member,
                    matrix=placement,
                    is_si=True,
                )

                profile = model.createIfcRectangleProfileDef(
                    "AREA",
                    f"{member_name} Profile",
                    None,
                    depth,
                    width,
                )
                body = ifcopenshell.api.geometry.add_profile_representation(
                    model,
                    context=self._body_context,
                    profile=profile,
                    depth=segment_length,
                    cardinal_point="mid-depth centre",
                    placement_zx_axes=((1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
                )
                ifcopenshell.api.geometry.assign_representation(
                    model,
                    product=member,
                    representation=body,
                )
                if surface_style is not None:
                    ifcopenshell.api.style.assign_representation_styles(
                        model,
                        shape_representation=body,
                        styles=[surface_style],
                    )
                ifcopenshell.api.material.assign_material(
                    model,
                    products=[member],
                    type="IfcMaterial",
                    material=ifc_material,
                )
                common_pset = ifcopenshell.api.pset.add_pset(
                    model,
                    product=member,
                    name="Pset_MemberCommon",
                )
                ifcopenshell.api.pset.edit_pset(
                    model,
                    pset=common_pset,
                    properties={"LoadBearing": False},
                )
                members.append(member)

        insulation_blocks: tuple[ifcopenshell.entity_instance, ...] = ()
        if resolved_insulation_material is not None:
            insulation_bays = tuple(
                (
                    frame_start,
                    frame_end,
                    first_lath + width,
                    second_lath,
                )
                for first_lath, second_lath in zip(
                    lath_positions, lath_positions[1:]
                )
            )
            insulation_blocks = self._add_frame_insulation_blocks(
                wall=wall,
                frame_name=frame_name,
                side=side,
                offset=offset,
                depth=depth,
                bays=insulation_bays,
                material_name=resolved_insulation_material,
                color=insulation_color,
                transparency=insulation_transparency,
                trim_openings=trim_openings,
                space_before_openings=space_before_openings,
                space_after_openings=space_after_openings,
                space_above_openings=space_above_openings,
                space_below_openings=space_below_openings,
            )
        frame_elements = (*members, *insulation_blocks)
        if frame_elements:
            ifcopenshell.api.aggregate.assign_object(
                model,
                products=frame_elements,
                relating_object=assembly_element,
            )
        frame_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=assembly_element,
            name="BBIM_HorizontalFrame",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=frame_pset,
            properties={
                "HostWall": wall.GlobalId,
                "Side": side,
                "Offset": offset,
                "Width": width,
                "Depth": depth,
                "Gap": gap,
                "Length": lath_length,
                "LathOffsets": json.dumps(normalised_lath_offsets),
                "LathPositions": json.dumps(lath_positions),
                "StartExtension": start_extension,
                "EndExtension": end_extension,
                "TrimOpenings": trim_openings,
                "SpaceBeforeOpenings": space_before_openings,
                "SpaceAfterOpenings": space_after_openings,
                "SpaceAboveOpenings": space_above_openings,
                "SpaceBelowOpenings": space_below_openings,
                "InsulationMaterial": resolved_insulation_material,
                "InsulationBlocks": json.dumps(
                    [block.GlobalId for block in insulation_blocks]
                ),
            },
        )
        return HorizontalFrame(
            assembly_element,
            wall,
            side=side,
            offset=offset,
            width=width,
            depth=depth,
            gap=gap,
            length=lath_length,
            lath_offsets=normalised_lath_offsets,
            lath_positions=tuple(lath_positions),
            start_extension=start_extension,
            end_extension=end_extension,
            trim_openings=trim_openings,
            space_before_openings=space_before_openings,
            space_after_openings=space_after_openings,
            space_above_openings=space_above_openings,
            space_below_openings=space_below_openings,
            insulation_material=resolved_insulation_material,
            insulation_blocks=insulation_blocks,
            members=tuple(members),
        )

    def add_facade_layer(
        self,
        wall: Wall,
        *,
        offset: Number,
        thickness: Number,
        side: WallSide = "right",
        start_height: Number | None = None,
        height: Number | None = None,
        outline: Sequence[Point] | None = None,
        cuts: Sequence[PlaneCut] | None = None,
        start_extension: Number = 0,
        end_extension: Number = 0,
        material: str = "Cementovlaknita deska",
        name: str | None = None,
        color: str | None = "#ffffff",
        transparency: Number = 0,
        trim_openings: bool = True,
        opening_walls: Sequence[Wall] | None = None,
        space_before_openings: Number = 0,
        space_after_openings: Number = 0,
        space_above_openings: Number = 0,
        space_below_openings: Number = 0,
    ) -> FacadeLayer:
        """Add one solid façade covering beside ``wall``.

        The covering spans the wall plus the optional end extensions and is a
        single ``IfcCovering`` with type ``CLADDING``.  Existing wall openings
        are represented as real IFC voids instead of splitting the covering
        into panels.  ``opening_walls`` may contain aligned walls from other
        storeys; their openings are projected onto the host wall, which makes
        one tall covering capable of cutting upper-storey windows too.

        ``offset`` is measured from the selected finished wall face to the
        covering's inner face.  The four opening-space parameters expand each
        void in wall-relative and vertical directions.
        ``start_height`` is relative to the host storey and may be negative,
        allowing a perimeter covering to continue over the slab below its wall.

        ``outline`` optionally defines one continuous, possibly stepped face
        as (along, height) points relative to the covering's start and bottom.
        Points must lie inside its length/height bounds. Omitting it retains
        the rectangular covering. Openings and cuts work in either case.
        ``cuts=None`` inherits the host-wall cuts; an explicit sequence replaces
        them, and an empty sequence disables them for this covering.
        """
        if not isinstance(wall, Wall):
            raise TypeError("wall must be a Wall created by Storey.wall")
        if wall.file is not self.model or wall.storey.house is not self:
            raise ValueError("wall must belong to this house")
        side = _enum(side, "side", {"LEFT", "RIGHT"}).lower()
        offset = _number(offset, "offset")
        thickness = _number(thickness, "thickness")
        start_extension = _number(start_extension, "start_extension")
        end_extension = _number(end_extension, "end_extension")
        if offset < 0:
            raise ValueError("offset must not be negative")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")
        resolved_cuts = wall.cuts if cuts is None else _plane_cuts(cuts)
        #if start_extension < 0:
        #    raise ValueError("start_extension must not be negative")
        #if end_extension < 0:
        #    raise ValueError("end_extension must not be negative")

        resolved_start_height = (
            wall.start_height
            if start_height is None
            else _number(start_height, "start_height")
        )
        resolved_height = (
            wall.end_height - resolved_start_height
            if height is None
            else _number(height, "height")
        )
        if resolved_height <= 0:
            raise ValueError("height must be greater than zero")
        layer_length = wall.length + start_extension + end_extension
        if layer_length <= 0:
            raise ValueError("facade length must be greater than zero")
        resolved_outline = None
        outline_polygon = None
        if outline is not None:
            if isinstance(outline, (str, bytes)):
                raise TypeError("outline must be a sequence of (along, height) points")
            resolved_outline = tuple(_point(point, "outline point") for point in outline)
            if len(resolved_outline) > 1 and resolved_outline[-1] == resolved_outline[0]:
                resolved_outline = resolved_outline[:-1]
            if len(resolved_outline) < 3:
                raise ValueError("outline must contain at least three points")
            outline_polygon = Polygon(resolved_outline)
            if not outline_polygon.is_valid or outline_polygon.area <= 1e-12:
                raise ValueError("outline must be a valid, non-zero-area polygon")
            if any(not (-1e-9 <= along <= layer_length + 1e-9
                        and -1e-9 <= z <= resolved_height + 1e-9)
                   for along, z in resolved_outline):
                raise ValueError("outline must fit within the facade length and height")

        space_before_openings = _number(
            space_before_openings, "space_before_openings"
        )
        space_after_openings = _number(
            space_after_openings, "space_after_openings"
        )
        space_above_openings = _number(
            space_above_openings, "space_above_openings"
        )
        space_below_openings = _number(
            space_below_openings, "space_below_openings"
        )
        for parameter_name, value in (
            ("space_before_openings", space_before_openings),
            ("space_after_openings", space_after_openings),
            ("space_above_openings", space_above_openings),
            ("space_below_openings", space_below_openings),
        ):
            if value < 0:
                raise ValueError(f"{parameter_name} must not be negative")
        if not isinstance(trim_openings, bool):
            raise TypeError("trim_openings must be a boolean")
        transparency = _number(transparency, "transparency")
        if not 0 <= transparency <= 1:
            raise ValueError("transparency must be between 0 and 1")
        material_name = _name(material, "material")

        if opening_walls is None:
            supplied_opening_walls: list[Wall] = []
        else:
            if isinstance(opening_walls, (str, bytes)):
                raise TypeError("opening_walls must be a sequence of Wall objects")
            try:
                supplied_opening_walls = list(opening_walls)
            except TypeError as error:
                raise TypeError(
                    "opening_walls must be a sequence of Wall objects"
                ) from error
        resolved_opening_walls = [wall]
        seen_walls = {wall.id()}
        host_tangent = np.array(
            (
                (wall.end[0] - wall.start[0]) / wall.length,
                (wall.end[1] - wall.start[1]) / wall.length,
            ),
            dtype=float,
        )
        host_normal = np.array((-host_tangent[1], host_tangent[0]), dtype=float)
        host_start = np.array(wall.start, dtype=float)
        for index, opening_wall in enumerate(supplied_opening_walls, start=1):
            if not isinstance(opening_wall, Wall):
                raise TypeError(f"opening_walls item {index} must be a Wall")
            if (
                opening_wall.file is not self.model
                or opening_wall.storey.house is not self
            ):
                raise ValueError(
                    f"opening_walls item {index} must belong to this house"
                )
            source_tangent = np.array(
                (
                    (opening_wall.end[0] - opening_wall.start[0])
                    / opening_wall.length,
                    (opening_wall.end[1] - opening_wall.start[1])
                    / opening_wall.length,
                ),
                dtype=float,
            )
            if abs(abs(float(np.dot(source_tangent, host_tangent))) - 1) > 1e-9:
                raise ValueError(
                    f"opening_walls item {index} must be parallel to the host wall"
                )
            line_distance = abs(
                float(
                    np.dot(
                        np.array(opening_wall.start, dtype=float) - host_start,
                        host_normal,
                    )
                )
            )
            if line_distance > 1e-9:
                raise ValueError(
                    f"opening_walls item {index} must be aligned with the host wall"
                )
            if opening_wall.id() not in seen_walls:
                resolved_opening_walls.append(opening_wall)
                seen_walls.add(opening_wall.id())

        projected_openings: list[tuple[float, float, float, float]] = []
        if trim_openings:
            for opening_wall in resolved_opening_walls:
                source_tangent = np.array(
                    (
                        (opening_wall.end[0] - opening_wall.start[0])
                        / opening_wall.length,
                        (opening_wall.end[1] - opening_wall.start[1])
                        / opening_wall.length,
                    ),
                    dtype=float,
                )
                source_start = np.array(opening_wall.start, dtype=float)
                elevation_delta = (
                    opening_wall.storey.elevation - wall.storey.elevation
                )
                for opening_start, opening_end, opening_bottom, opening_top in (
                    opening_wall._openings
                ):
                    world_start = source_start + opening_start * source_tangent
                    world_end = source_start + opening_end * source_tangent
                    projected_start = float(
                        np.dot(world_start - host_start, host_tangent)
                    )
                    projected_end = float(
                        np.dot(world_end - host_start, host_tangent)
                    )
                    projected_openings.append(
                        (
                            min(projected_start, projected_end)
                            - space_before_openings,
                            max(projected_start, projected_end)
                            + space_after_openings,
                            elevation_delta
                            + opening_bottom
                            - space_below_openings,
                            elevation_delta
                            + opening_top
                            + space_above_openings,
                        )
                    )

        self._facade_layer_count += 1
        layer_name = (
            _name(name, "name")
            if name is not None
            else f"Facade Layer {self._facade_layer_count}"
        )
        model = self.model
        element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcCovering",
            name=layer_name,
            predefined_type="CLADDING",
        )
        element.ObjectType = "FACADE_CLADDING"
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[element],
            relating_structure=wall.storey.element,
        )

        layer_start = -start_extension
        placement = wall._placement(layer_start, resolved_start_height)
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=element,
            matrix=placement,
            is_si=True,
        )
        if side == "left":
            body_offset = wall.body_offset + wall.thickness + offset
        else:
            body_offset = wall.body_offset - offset - thickness
        retained = (layer_length / 2, body_offset + thickness / 2, resolved_height / 2)
        if resolved_outline is None:
            body = ifcopenshell.api.geometry.add_wall_representation(
                model,
                context=self._body_context,
                length=layer_length,
                height=resolved_height,
                thickness=thickness,
                offset=body_offset,
            )
        else:
            builder = ShapeBuilder(model)
            solid = builder.extrude(
                builder.polyline(resolved_outline, closed=True),
                magnitude=thickness,
                **builder.extrude_kwargs("Y"),
            )
            builder.translate(solid, (0, body_offset, 0))
            body = builder.get_representation(self._body_context, solid)
            inside = outline_polygon.representative_point()
            retained = (inside.x, body_offset + thickness / 2, inside.y)
        clippings = _local_clippings(
            resolved_cuts,
            placement,
            retained,
        )
        _clip_body_representation(model, element, body, clippings)
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=element,
            representation=body,
        )
        surface_style = self._surface_style(
            "wall", color=color, transparency=transparency
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body,
                styles=[surface_style],
            )
        ifc_material = self._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model,
                name=material_name,
                category="cladding",
            )
            self._materials[material_name] = ifc_material
        ifcopenshell.api.material.assign_material(
            model,
            products=[element],
            type="IfcMaterial",
            material=ifc_material,
        )

        opening_overlap = 0.01
        openings: list[ifcopenshell.entity_instance] = []
        layer_end = wall.length + end_extension
        layer_bottom = resolved_start_height
        layer_top = resolved_start_height + resolved_height
        for opening_index, (
            opening_start,
            opening_end,
            opening_bottom,
            opening_top,
        ) in enumerate(projected_openings, start=1):
            if (
                opening_start >= layer_end - 1e-9
                or layer_start >= opening_end - 1e-9
                or opening_bottom >= layer_top - 1e-9
                or layer_bottom >= opening_top - 1e-9
            ):
                continue
            opening = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcOpeningElement",
                name=f"{layer_name} Opening {opening_index}",
                predefined_type="OPENING",
            )
            opening_body = ifcopenshell.api.geometry.add_wall_representation(
                model,
                context=self._body_context,
                length=opening_end - opening_start,
                height=opening_top - opening_bottom,
                thickness=thickness + 2 * opening_overlap,
                offset=body_offset - opening_overlap,
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=opening,
                representation=opening_body,
            )
            ifcopenshell.api.feature.add_feature(
                model,
                feature=opening,
                element=element,
            )
            opening_placement = wall._placement(opening_start, opening_bottom)
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=opening,
                matrix=opening_placement,
                is_si=True,
            )
            openings.append(opening)

        layer_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=element,
            name="BBIM_FacadeLayer",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=layer_pset,
            properties={
                "HostWall": wall.GlobalId,
                "Side": side,
                "Offset": offset,
                "Thickness": thickness,
                "StartHeight": resolved_start_height,
                "Height": resolved_height,
                "Outline": json.dumps(resolved_outline) if resolved_outline is not None else None,
                "Length": layer_length,
                "StartExtension": start_extension,
                "EndExtension": end_extension,
                "Material": material_name,
                "TrimOpenings": trim_openings,
                "OpeningWalls": json.dumps(
                    [opening_wall.GlobalId for opening_wall in resolved_opening_walls]
                ),
                "SpaceBeforeOpenings": space_before_openings,
                "SpaceAfterOpenings": space_after_openings,
                "SpaceAboveOpenings": space_above_openings,
                "SpaceBelowOpenings": space_below_openings,
            },
        )
        return FacadeLayer(
            element,
            wall,
            side=side,
            offset=offset,
            thickness=thickness,
            start_height=resolved_start_height,
            height=resolved_height,
            outline=resolved_outline,
            length=layer_length,
            start_extension=start_extension,
            end_extension=end_extension,
            material_name=material_name,
            trim_openings=trim_openings,
            opening_walls=tuple(resolved_opening_walls),
            space_before_openings=space_before_openings,
            space_after_openings=space_after_openings,
            space_above_openings=space_above_openings,
            space_below_openings=space_below_openings,
            openings=tuple(openings),
        )

    def add_box(
        self,
        name: str,
        *,
        origin: Point3D,
        size: Sequence[Number],
        material: str = "Generic",
        color: str | None = None,
        transparency: Number = 0,
        show_in_drawings: bool = True,
        cuts: Sequence[PlaneCut] | None = None,
        retained_point: Point3D | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add an axis-aligned box, using absolute, unmirrored coordinates.

        ``origin`` is the minimum X/Y/Z corner and ``size`` is (X, Y, Z), in
        metres. With ``show_in_drawings=False`` the box remains in the exported
        IFC for 3D viewing, but is omitted from plans and sections, including
        their occlusion calculations. It is a generic, non-structural element
        contained directly in the building, not a piece of furniture.
        ``cuts`` are global three-point clipping planes. Each retains the side
        containing ``retained_point`` (absolute XYZ), or the uncut box centre
        when omitted. An explicit point must be inside the uncut box and lets
        a large source box keep a thin region between several cutting planes.
        """
        box_name = _name(name, "name")
        x, y, z = _point_3d(origin, "origin")
        if isinstance(size, (str, bytes)):
            raise TypeError("size must contain exactly three dimensions")
        try:
            width, depth, height = size
        except (TypeError, ValueError) as error:
            raise TypeError("size must contain exactly three dimensions") from error
        dimensions = tuple(_number(value, f"size {axis}") for axis, value in
                           zip(("width", "depth", "height"), (width, depth, height)))
        if any(value <= 0 for value in dimensions):
            raise ValueError("size dimensions must be greater than zero")
        width, depth, height = dimensions
        material_name = _name(material, "material")
        if not isinstance(show_in_drawings, bool):
            raise TypeError("show_in_drawings must be a boolean")
        surface_style = self._surface_style("box", color=color, transparency=transparency)
        normalised_cuts = _plane_cuts(cuts)
        placement = np.eye(4)
        placement[:3, 3] = (x + width / 2, y + depth / 2, z)
        retained = (0.0, 0.0, height / 2)
        if retained_point is not None:
            keep_x, keep_y, keep_z = _point_3d(retained_point, "retained_point")
            if not (x <= keep_x <= x + width and y <= keep_y <= y + depth
                    and z <= keep_z <= z + height):
                raise ValueError("retained_point must be inside the uncut box")
            retained = (keep_x - x - width / 2, keep_y - y - depth / 2, keep_z - z)
        clippings = _local_clippings(normalised_cuts, placement, retained)

        model = self.model
        box = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcBuildingElementProxy", name=box_name,
            predefined_type="USERDEFINED",
        )
        box.ObjectType = "BOX"
        ifcopenshell.api.spatial.assign_container(
            model, products=[box], relating_structure=self.building,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model, product=box, matrix=placement, is_si=True,
        )
        profile = model.createIfcRectangleProfileDef(
            "AREA", f"{box_name} Profile", None, width, depth,
        )
        body = ifcopenshell.api.geometry.add_profile_representation(
            model, context=self._body_context, profile=profile,
            depth=height, cardinal_point=None,
        )
        _clip_body_representation(model, box, body, clippings)
        ifcopenshell.api.geometry.assign_representation(
            model, product=box, representation=body,
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model, shape_representation=body, styles=[surface_style],
            )
        ifc_material = self._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model, name=material_name, category=material_name.casefold(),
            )
            self._materials[material_name] = ifc_material
        ifcopenshell.api.material.assign_material(
            model, products=[box], type="IfcMaterial", material=ifc_material,
        )
        visibility = ifcopenshell.api.pset.add_pset(
            model, product=box, name="BBIM_DrawingVisibility",
        )
        ifcopenshell.api.pset.edit_pset(
            model, pset=visibility, properties={"ShowInDrawings": show_in_drawings},
        )
        return box

    def add_panel(
        self,
        name: str,
        *,
        outline: Sequence[Point3D],
        thickness: Number,
        material: str = "Generic",
        color: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Extrude one planar world-space polygon along its winding normal.

        Coordinates are absolute and unmirrored, as for ``add_box``. The
        polygon may be concave; its winding determines which side receives
        the thickness. This creates one non-structural, drawing-visible panel.
        """
        panel_name = _name(name, "name")
        material_name = _name(material, "material")
        thickness = _number(thickness, "thickness")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")
        if isinstance(outline, (str, bytes)):
            raise TypeError("outline must contain planar 3D points")
        points = tuple(_point_3d(point, "outline point") for point in outline)
        if len(points) > 1 and points[0] == points[-1]:
            points = points[:-1]
        if len(points) < 3:
            raise ValueError("outline must contain at least three points")
        vertices = np.asarray(points)
        origin = vertices[0]
        edges = vertices[1:] - origin
        if np.linalg.norm(edges[0]) <= 1e-9:
            raise ValueError("outline must start with two distinct points")
        axis_x = edges[0] / np.linalg.norm(edges[0])
        normals = np.cross(axis_x, edges)
        normal = normals[np.argmax(np.linalg.norm(normals, axis=1))]
        if np.linalg.norm(normal) <= 1e-9:
            raise ValueError("outline must not be collinear")
        # Preserve winding even when the farthest vertex is in a concavity.
        area_normal = np.sum(np.cross(vertices - origin, np.roll(vertices - origin, -1, axis=0)), axis=0)
        if np.dot(normal, area_normal) < 0:
            normal = -normal
        normal /= np.linalg.norm(normal)
        if np.max(np.abs((vertices - origin) @ normal)) > 1e-8:
            raise ValueError("outline must be planar")
        axis_y = np.cross(normal, axis_x)
        local = tuple(map(tuple, np.column_stack(((vertices - origin) @ axis_x, (vertices - origin) @ axis_y))))
        polygon = Polygon(local)
        if not polygon.is_valid or polygon.area <= 1e-12:
            raise ValueError("outline must be a valid, non-zero-area polygon")
        surface_style = self._surface_style("box", color=color, transparency=0)
        placement = np.eye(4)
        placement[:3, :3] = np.column_stack((axis_x, axis_y, normal))
        placement[:3, 3] = origin
        model = self.model
        panel = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcBuildingElementProxy", name=panel_name, predefined_type="USERDEFINED")
        panel.ObjectType = "PANEL"
        ifcopenshell.api.spatial.assign_container(model, products=[panel], relating_structure=self.building)
        ifcopenshell.api.geometry.edit_object_placement(model, product=panel, matrix=placement, is_si=True)
        builder = ShapeBuilder(model)
        solid = builder.extrude(builder.polyline(local, closed=True), magnitude=thickness)
        body = builder.get_representation(self._body_context, solid)
        ifcopenshell.api.geometry.assign_representation(model, product=panel, representation=body)
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(model, shape_representation=body, styles=[surface_style])
        if material_name not in self._materials:
            self._materials[material_name] = ifcopenshell.api.material.add_material(model, name=material_name)
        ifcopenshell.api.material.assign_material(model, products=[panel], type="IfcMaterial", material=self._materials[material_name])
        pset = ifcopenshell.api.pset.add_pset(model, product=panel, name="BBIM_Panel")
        ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={"Outline": json.dumps(points), "Thickness": thickness})
        return panel

    def storey(self, name: str, *, elevation: Number) -> Storey:
        """Create and return a building storey at ``elevation`` metres."""
        storey = Storey(self, _name(name, "name"), _number(elevation, "elevation"))
        self._storeys.append(storey)
        return storey

    def add_drawing(
        self,
        name: str,
        x: Number,
        y: Number,
        z: Number,
        radius: Number,
        *,
        height: Number | None = None,
        view: DrawingView = "plan",
        direction: Point3D | None = None,
        storeys: Sequence[Storey] | None = None,
        door_annotations: bool = True,
        automatic_plan_annotations: bool = True,
        door_annotation_offset: Number = 0,
        doors_closed: bool = False,
        right_panel_width: Number = 0,
        right_panel_text_scale: Number | None = None,
        projected_wood_color: str | None = None,
        model_line_width: Number | None = None,
        section_outline_width: Number | None = None,
        section_outline_color: str = "black",
        section_outline_projected_walls: bool = False,
        section_outline_offset_ratio: Number = 0.25,
        hide_projected_ring_beam_seams: bool = False,
        surface_fills: bool = False,
        scale: Number = 100,
    ) -> Drawing:
        """Add a persisted plan or elevation drawing to this IFC model.

        ``radius`` is half the horizontal view width in model metres.
        ``height`` optionally sets the full vertical view height; by default
        the view is square, with height equal to twice ``radius``.

        ``view="plan"`` preserves the existing downward-looking plan.  For a
        basic side view, use ``view="elevation"`` and supply a horizontal
        ``direction`` pointing from the camera toward the building, such as
        ``(0, 1, 0)``.  Elevations use projected model geometry; plan-only
        annotations and automatic door labels are omitted.
        ``scale`` is the scale denominator: 200 renders at 1:200, with text
        and line widths retaining their physical printed sizes.
        Furniture text labels remain automatic in plans.  Elevations omit
        them unless explicitly added with
        :meth:`Drawing.add_furniture_label`; selected labels face the
        elevation camera and are emitted only when their owning product is
        visible in the SVG.  Use :meth:`Drawing.add_hexagon_marker` for a
        camera-facing, fixed-size construction identifier with a leader, and
        :meth:`Drawing.add_note` for a text note with an arrow leader.
        ``storeys`` limits both model geometry and automatic plan annotations
        to the supplied building storeys.  When omitted, all storeys are
        included.  Drawing-specific annotations are always included.
        ``door_annotations`` automatically adds a width-over-height label to
        every included door; disable it to place selected labels manually with
        :meth:`Drawing.add_door_annotation`.  ``door_annotation_offset`` moves
        every automatic label farther into the door swing in metres.
        ``automatic_plan_annotations`` controls storey-scoped annotations
        created by model elements, including door/opening continuations and
        furniture labels.  Drawing-specific annotations added explicitly are
        unaffected.
        ``doors_closed`` renders the 3D door leaves closed in an elevation
        without changing their model geometry or plan swing symbols.
        ``right_panel_width`` adds paper space to the right of the camera view,
        measured in printed millimetres.  It does not resize or move the model
        view.  Use :meth:`Drawing.add_material_legend` and
        :meth:`Drawing.add_room_legend`, or
        :meth:`Drawing.add_lintel_legend` to add optional legends, or
        :meth:`Drawing.add_timber_schedule` for a measured roof-member table.
        ``right_panel_text_scale`` optionally fixes the table text/sample scale
        between zero and one, allowing wider tables without enlarging their text.
        ``projected_wood_color`` optionally overrides the fill of projected
        wooden beams in this plan only; cut wood and other drawings are not
        affected.
        ``model_line_width`` optionally sets the printed SVG stroke width for
        model cut and projection geometry in this drawing only.  Annotation
        line conventions remain unchanged.
        ``section_outline_width`` optionally adds a separate exposed-boundary
        pass for wall, floor and ceiling assemblies (printed mm).
        ``section_outline_color`` sets that added stroke's color (named color
        or #RGB/#RRGGBB, black by default), leaving native model lines unchanged.
        ``section_outline_projected_walls=True`` includes closed visible wall
        projections and their insulation in those regions. Set it to False for
        cut-only outlines. Other projections, roofs, material seams and
        annotations keep their original styles. Neither option adds outlines
        unless ``section_outline_width`` is set.
        ``section_outline_offset_ratio`` moves the outline centreline toward
        air by this fraction of its width: 0.25 by default, 0 for centred, 0.5
        for a stroke entirely outside the assembly. Original model lines stay
        unchanged. The ratio must be non-negative and finite.
        ``hide_projected_ring_beam_seams=True`` removes shared projected
        wall/ring-beam interfaces in elevations, retaining cuts and outer edges.
        Leave it disabled for exterior views and plans.
        ``surface_fills=True`` enables Bonsai's SHAPELY projected surfaces in
        plans. Wood colours/hatches style those surfaces without hull fills
        or drawing_order overrides; visibility follows actual 3D geometry.
        """
        drawing_name = _name(name, "name")
        if any(drawing.name == drawing_name for drawing in self._drawings):
            raise ValueError(f'drawing name already exists: "{drawing_name}"')
        drawing = Drawing(
            self,
            drawing_name,
            x=x,
            y=y,
            z=z,
            radius=radius,
            height=height,
            view=view,
            direction=direction,
            storeys=storeys,
            door_annotations=door_annotations,
            automatic_plan_annotations=automatic_plan_annotations,
            door_annotation_offset=door_annotation_offset,
            doors_closed=doors_closed,
            right_panel_width=right_panel_width,
            right_panel_text_scale=right_panel_text_scale,
            projected_wood_color=projected_wood_color,
            model_line_width=model_line_width,
            section_outline_width=section_outline_width,
            section_outline_color=section_outline_color,
            section_outline_projected_walls=section_outline_projected_walls,
            section_outline_offset_ratio=section_outline_offset_ratio,
            hide_projected_ring_beam_seams=hide_projected_ring_beam_seams,
            surface_fills=surface_fills,
            scale=scale,
        )
        self._drawings.append(drawing)
        return drawing

    def write(self, path: str | PathLike[str]) -> Path:
        """Write the IFC model and return the output path."""
        output = Path(path)
        self._write_model(output)
        self._ifc_path = output.resolve()
        return output

    def generate_plan(
        self,
        output: str | PathLike[str],
        *,
        x: Number,
        y: Number,
        z: Number,
        radius: Number,
        png: bool = False,
        blender: str | PathLike[str] = "blender",
        inkscape: str | PathLike[str] = "inkscape",
        stylesheet: str | PathLike[str] | None = None,
    ) -> Path:
        """Generate a plan from this house's most recently written IFC path.

        This compatibility wrapper synchronises the live model to disk before
        delegating to the module-level :func:`generate_plan`.  New code may
        instead call ``generate_plan("house.ifc", "house.svg", ...)`` directly.
        """
        if self._ifc_path is None:
            raise RuntimeError("write the IFC model before generating a plan")
        self._write_model(self._ifc_path)
        return generate_plan(
            self._ifc_path,
            output,
            x=-_number(x, "x") if self.mirror_x else x,
            y=y,
            z=z,
            radius=radius,
            png=png,
            blender=blender,
            inkscape=inkscape,
            stylesheet=stylesheet,
        )


class ElektroLineDrawer:
    """Callable polyline helper with cumulative offsets for floor-corner IDs.

    Each reference starts with two signs, for model X and Y respectively:
    ``-+0.03.2`` moves corner ``0.03.2`` by (-step, +step) before using it.
    A space in either sign position keeps that axis's accumulated value.
    Offsets accumulate independently per corner, including repeated references
    within one route. Export mirroring is handled by Drawing, not by the signs.
    An optional ``;x,y`` suffix adds a one-time model-coordinate shift in metres
    to that point only; it never changes the accumulated corner offsets.
    Between corner references, ``socket,0.4,up`` branches a socket 40% along
    that segment; ``d_socket`` adds a double socket. Socket directions refer
    to the page, not model axes.
    ``socket3f`` uses the single-socket shape in red for three-phase outlets.
    ``light,0.4`` places a crossed-circle light directly on the segment.
    ``switch,0.4,up`` branches a circle-and-lever switch like a socket.
    Failed calls do not advance offsets. Create a new helper to start over.
    """

    def __init__(
        self, drawing: Drawing, corners: Mapping[str, Point], *, step: Number = 0.1,
    ) -> None:
        if not isinstance(drawing, Drawing):
            raise TypeError("drawing must be a Drawing")
        if drawing.view != "plan":
            raise ValueError("ElektroLineDrawer requires a plan drawing")
        if not isinstance(corners, Mapping):
            raise TypeError("corners must map corner IDs to 2D points")
        step = _number(step, "step")
        if step <= 0:
            raise ValueError("step must be greater than zero")
        self._drawing = drawing
        self._step = step
        self._corners = {_name(key, "corner ID"): _point(point, f"corner {key}")
                         for key, point in corners.items()}
        self._offsets: dict[str, tuple[int, int]] = {}

    def __call__(
        self,
        corners: Sequence[str],
        *,
        style: Literal["solid", "dashed", "dashed-arrows"] = "solid",
        color: str = "black",
        line_width: Number = 0.1,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw a route with socket/d_socket/socket3f/switch,fraction,direction or light,fraction."""
        if isinstance(corners, (str, bytes)):
            raise TypeError("corners must be a sequence of signed corner IDs")
        try:
            references = list(corners)
        except TypeError as error:
            raise TypeError("corners must be a sequence of signed corner IDs") from error
        if len(references) < 2:
            raise ValueError("corners must contain at least two references")
        offsets = self._offsets.copy()
        points = []
        symbols = []
        increments = {"+": 1, "-": -1, " ": 0}
        for reference in references:
            if not isinstance(reference, str):
                raise TypeError("each corner reference must be a string")
            reference, separator, shift_text = reference.partition(";")
            if "," in reference or reference in {"socket", "d_socket", "socket3f", "light", "switch"}:
                parts = [part.strip() for part in reference.split(",")]
                if (separator or parts[0] not in {"socket", "d_socket", "socket3f", "light", "switch"}
                        or len(parts) != (2 if parts[0] == "light" else 3)):
                    raise ValueError("symbol entry must be 'socket/d_socket/socket3f/switch,fraction,direction' or 'light,fraction'")
                fraction = _number(parts[1], "symbol fraction")
                if not 0 <= fraction <= 1:
                    raise ValueError("symbol fraction must be between 0 and 1")
                direction = None if parts[0] == "light" else _enum(parts[2], "symbol direction", {"UP", "DOWN", "LEFT", "RIGHT"}).lower()
                if not points:
                    raise ValueError("symbol entries must be between two corner references")
                symbols.append((len(points) - 1, fraction, direction, parts[0]))
                continue
            if len(reference) < 3 or reference[0] not in increments or reference[1] not in increments:
                raise ValueError(f"corner reference {reference!r} must start with two '+', '-' or space characters and a corner ID")
            key = reference[2:]
            if key not in self._corners:
                raise ValueError(f"unknown corner ID {key!r}")
            shift_x, shift_y = 0.0, 0.0
            if separator:
                shift_parts = shift_text.split(",")
                if ";" in shift_text or len(shift_parts) != 2:
                    raise ValueError("corner shift must use ';x,y'")
                shift_x, shift_y = _point(shift_parts, "corner shift")
            dx, dy = offsets.get(key, (0, 0))
            dx += increments[reference[0]]
            dy += increments[reference[1]]
            offsets[key] = (dx, dy)
            x, y = self._corners[key]
            points.append((x + dx * self._step + shift_x, y + dy * self._step + shift_y))
        if any(index >= len(points) - 1 for index, _, _, _ in symbols):
            raise ValueError("symbol entries must be between two corner references")
        annotation = self._drawing.add_poly_line(
            points, style=style, color=color, line_width=line_width, name=name,
        )
        for index, fraction, direction, kind in symbols:
            a, b = points[index], points[index + 1]
            point = tuple(a[axis] + fraction * (b[axis] - a[axis]) for axis in (0, 1))
            if kind == "light":
                self._drawing.add_light_symbol(point, line_width=line_width)
            elif kind == "switch":
                self._drawing.add_switch_symbol(point, direction, line_width=line_width)
            else:
                self._drawing.add_socket_symbol(point, direction, double=kind == "d_socket",
                                               color="red" if kind == "socket3f" else "#008000",
                                               line_width=line_width)
        self._offsets = offsets
        return annotation


class Drawing:
    """A persisted Bonsai plan or elevation drawing belonging to a House."""

    def __init__(
        self,
        house: House,
        name: str,
        *,
        x: Number,
        y: Number,
        z: Number,
        radius: Number,
        height: Number | None = None,
        view: DrawingView,
        direction: Point3D | None,
        storeys: Sequence[Storey] | None,
        door_annotations: bool,
        automatic_plan_annotations: bool,
        door_annotation_offset: Number,
        doors_closed: bool,
        right_panel_width: Number,
        right_panel_text_scale: Number | None = None,
        projected_wood_color: str | None,
        model_line_width: Number | None,
        section_outline_width: Number | None = None,
        section_outline_color: str = "black",
        section_outline_projected_walls: bool = True,
        section_outline_offset_ratio: Number = 0.25,
        hide_projected_ring_beam_seams: bool = False,
        surface_fills: bool = False,
        scale: Number = 100,
    ) -> None:
        self.house = house
        self.name = name
        self.x = _number(x, "x")
        self.y = _number(y, "y")
        self.z = _number(z, "z")
        self.radius = _number(radius, "radius")
        if self.radius <= 0:
            raise ValueError("radius must be greater than zero")
        self.height = 2*self.radius if height is None else _number(height, "height")
        if self.height <= 0:
            raise ValueError("height must be greater than zero")
        self.scale = _number(scale, "scale")
        if self.scale <= 0:
            raise ValueError("scale must be greater than zero")
        scale_ratio = Fraction(1)/Fraction(str(self.scale))
        self.view = _enum(view, "view", {"PLAN", "ELEVATION"}).lower()
        if not isinstance(surface_fills, bool):
            raise TypeError("surface_fills must be a boolean")
        self.surface_fills = surface_fills
        if not isinstance(hide_projected_ring_beam_seams, bool):
            raise TypeError("hide_projected_ring_beam_seams must be a boolean")
        self.hide_projected_ring_beam_seams = hide_projected_ring_beam_seams
        if not isinstance(section_outline_projected_walls, bool):
            raise TypeError("section_outline_projected_walls must be a boolean")
        self.section_outline_projected_walls = section_outline_projected_walls
        self.section_outline_offset_ratio = _number(section_outline_offset_ratio, "section_outline_offset_ratio")
        if self.section_outline_offset_ratio < 0:
            raise ValueError("section_outline_offset_ratio must not be negative")
        self.section_outline_width = None
        self.section_outline_color = "#" + "".join(
            f"{round(channel * 255):02x}" for channel in _color(section_outline_color, "section_outline_color")
        )
        if section_outline_width is not None:
            self.section_outline_width = _number(section_outline_width, "section_outline_width")
            if self.section_outline_width <= 0:
                raise ValueError("section_outline_width must be greater than zero")
        if projected_wood_color is None:
            self.projected_wood_color: str | None = None
        else:
            if self.view != "plan":
                raise ValueError(
                    "projected_wood_color is only supported for plan drawings"
                )
            color_channels = _color(
                projected_wood_color,
                "projected_wood_color",
            )
            self.projected_wood_color = "#" + "".join(
                f"{round(channel * 255):02x}" for channel in color_channels
            )
        if model_line_width is None:
            self.model_line_width: float | None = None
        else:
            self.model_line_width = _number(
                model_line_width,
                "model_line_width",
            )
            if self.model_line_width <= 0:
                raise ValueError("model_line_width must be greater than zero")
        if self.view == "plan":
            if direction is not None:
                raise ValueError("direction is only supported for elevation drawings")
            self.direction = (0.0, 0.0, -1.0)
        else:
            if direction is None:
                raise ValueError("direction is required for elevation drawings")
            direction_x, direction_y, direction_z = _point_3d(
                direction, "direction"
            )
            if abs(direction_z) > 1e-9:
                raise ValueError("elevation direction must be horizontal")
            direction_length = hypot(direction_x, direction_y)
            if direction_length == 0:
                raise ValueError("elevation direction must not be zero")
            self.direction = (
                direction_x / direction_length,
                direction_y / direction_length,
                0.0,
            )
        self._batting_count = 0
        self._ridge_tile_count = 0
        self._wall_insulation_count = 0
        self._dimension_count = 0
        self._elevation_dimension_count = 0
        self._angle_count = 0
        self._line_count = 0
        self._poly_line_count = 0
        self._circle_count = 0
        self._terrain_count = 0
        self._drainage_stack_count = 0
        self._sanitary_symbol_count = 0
        self._rectangle_count = 0
        self._polygon_count = 0
        self._text_count = 0
        self._entrance_arrow_count = 0
        self._change_floor_symbol_count = 0
        self._socket_symbol_count = 0
        self._light_symbol_count = 0
        self._ventilation_symbol_count = 0
        self._switch_symbol_count = 0
        self._hexagon_marker_count = 0
        self._note_count = 0
        self._cut_symbol_count = 0
        self._annotated_stairs: set[int] = set()
        self._annotated_stair_landings: set[int] = set()
        self._annotated_chimneys: set[int] = set()
        self._annotated_doors: set[int] = set()
        self._annotated_lintels: set[int] = set()
        self._annotated_roof_openings: set[int] = set()
        self._elevation_furniture_labels: dict[
            int, ifcopenshell.entity_instance
        ] = {}
        if not isinstance(door_annotations, bool):
            raise TypeError("door_annotations must be a boolean")
        self._automatic_door_annotations = (
            door_annotations and self.view == "plan"
        )
        if not isinstance(automatic_plan_annotations, bool):
            raise TypeError("automatic_plan_annotations must be a boolean")
        self._automatic_plan_annotations = (
            automatic_plan_annotations and self.view == "plan"
        )
        self._door_annotation_offset = _number(
            door_annotation_offset, "door_annotation_offset"
        )
        if not isinstance(doors_closed, bool):
            raise TypeError("doors_closed must be a boolean")
        if doors_closed and self.view != "elevation":
            raise ValueError("doors_closed is only supported for elevation drawings")
        self.doors_closed = doors_closed
        self.right_panel_width = _number(
            right_panel_width,
            "right_panel_width",
        )
        if self.right_panel_width < 0:
            raise ValueError("right_panel_width must not be negative")
        self.right_panel_text_scale = (
            None if right_panel_text_scale is None else _number(right_panel_text_scale, "right_panel_text_scale")
        )
        if self.right_panel_text_scale is not None and not 0 < self.right_panel_text_scale <= 1:
            raise ValueError("right_panel_text_scale must be greater than zero and at most one")
        self._right_panel_tables: list[dict[str, object]] = []
        self._room_annotations: list[dict[str, object]] = []
        self._includes_all_storeys = storeys is None
        if storeys is None:
            self._storeys: tuple[Storey, ...] = ()
        else:
            if isinstance(storeys, (str, bytes)):
                raise TypeError("storeys must be a sequence of Storey objects")
            try:
                supplied_storeys = list(storeys)
            except TypeError as error:
                raise TypeError(
                    "storeys must be a sequence of Storey objects"
                ) from error
            normalised_storeys = []
            seen_storeys: set[int] = set()
            for index, storey in enumerate(supplied_storeys, start=1):
                if not isinstance(storey, Storey):
                    raise TypeError(f"storey {index} must be a Storey")
                if storey.house is not house:
                    raise ValueError(f"storey {index} must belong to this house")
                if storey.element.id() in seen_storeys:
                    raise ValueError(f"storey {index} is duplicated")
                seen_storeys.add(storey.element.id())
                normalised_storeys.append(storey)
            self._storeys = tuple(normalised_storeys)

        model = house.model
        self.element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=name,
            predefined_type="DRAWING",
        )

        placement = np.eye(4)
        if self.view == "elevation":
            direction_vector = np.array(self.direction)
            camera_z = -direction_vector
            camera_y = np.array((0.0, 0.0, 1.0))
            camera_x = np.cross(camera_y, camera_z)
            placement[:3, 0] = camera_x
            placement[:3, 1] = camera_y
            placement[:3, 2] = camera_z
        placement[0, 3] = self.x
        placement[1, 3] = self.y
        placement[2, 3] = self.z
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=self.element,
            matrix=placement,
            is_si=True,
        )

        # Bonsai persists an orthographic camera as a rectangular viewing box:
        # the local X/Y extents are its frame and local negative Z is its view
        # depth.  Loader.create_camera reconstructs the Blender camera from it.
        r = self.radius
        half_height = self.height/2
        depth = (
            max(10.0, hypot(self.x, self.y) + 2 * self.radius)
            if self.view == "elevation"
            else max(10.0, abs(self.z) + 10.0)
        )
        vertices = [
            (-r, -half_height, -depth),
            (-r, -half_height, 0.0),
            (-r, half_height, -depth),
            (-r, half_height, 0.0),
            (r, -half_height, -depth),
            (r, -half_height, 0.0),
            (r, half_height, -depth),
            (r, half_height, 0.0),
        ]
        faces = [
            (0, 1, 3, 2),
            (2, 3, 7, 6),
            (6, 7, 5, 4),
            (4, 5, 1, 0),
            (2, 6, 4, 0),
            (7, 3, 1, 5),
        ]
        representation = ifcopenshell.api.geometry.add_mesh_representation(
            model,
            context=house._body_context,
            vertices=[vertices],
            faces=[faces],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=self.element,
            representation=representation,
        )

        self.group = ifcopenshell.api.group.add_group(model, name=name)
        ifcopenshell.api.group.edit_group(
            model,
            group=self.group,
            attributes={"Name": name, "ObjectType": "DRAWING"},
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[self.element],
        )
        plan_annotations = (
            [
                annotation
                for annotation in house._plan_annotations
                if self._includes_storey_element(
                    ifcopenshell.util.element.get_container(annotation)
                )
            ]
            if self._automatic_plan_annotations
            else []
        )
        if plan_annotations:
            ifcopenshell.api.group.assign_group(
                model,
                group=self.group,
                products=plan_annotations,
            )

        project_dir = Path(__file__).resolve().parent
        drawing_assets = project_dir / "drawings" / "assets"
        self._drawing_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=self.element,
            name="EPset_Drawing",
        )
        drawing_properties = {
            "TargetView": (
                "PLAN_VIEW" if self.view == "plan" else "ELEVATION_VIEW"
            ),
            "Scale": f"{scale_ratio.numerator}/{scale_ratio.denominator}",
            "HumanScale": f"{scale_ratio.numerator}:{scale_ratio.denominator}",
            "HasUnderlay": False,
            "HasLinework": True,
            "HasAnnotation": self.view == "plan",
            # Section markers are added explicitly with CutDefinition /
            # add_cut_symbol. Do not let Bonsai add camera-position circles
            # to other plans when several drawings share the same IFC.
            "GlobalReferencing": False,
            "DPI": 96,
            "LineworkMode": "OPENCASCADE",
            # Elevations need closed projected surfaces so material styling
            # can fill elements behind the section plane. Plans opt in to
            # the same geometry-based visible surfaces with surface_fills.
            "FillMode": "SHAPELY" if self.view == "elevation" or self.surface_fills else "NONE",
            "CutMode": "BISECT",
            "Stylesheet": str(project_dir / "bonsai_scripts" / "assets" / "plan.css"),
            "Markers": str(drawing_assets / "markers.svg"),
            "Symbols": str(drawing_assets / "symbols.svg"),
            "Patterns": str(drawing_assets / "patterns.svg"),
            # These drawings use OpenCascade linework without a raster
            # underlay.  Avoid applying Bonsai's stock viewport style: its
            # many Blender render-property assignments are unnecessary here
            # and can occasionally deadlock while activating the camera.
            "ShadingStyles": str(
                project_dir
                / "bonsai_scripts"
                / "assets"
                / "linework_shading_styles.json"
            ),
            "CurrentShadingStyle": "Technical",
            "DoorsClosed": self.doors_closed,
            "RightPanelWidth": self.right_panel_width,
            "RightPanelTables": "[]",
            # Persist the rule for drawings rendered directly in Bonsai, too.
            "Exclude": "IfcElement, BBIM_DrawingVisibility.ShowInDrawings=FALSE",
        }
        if self.right_panel_text_scale is not None:
            drawing_properties["RightPanelTextScale"] = self.right_panel_text_scale
        if self.surface_fills or self.view == "elevation":
            drawing_properties["Metadata"] = "GlobalId"
        if self.projected_wood_color is not None:
            drawing_properties["ProjectedWoodColor"] = (
                self.projected_wood_color
            )
        if self.model_line_width is not None:
            drawing_properties["ModelLineWidth"] = self.model_line_width
        if self.hide_projected_ring_beam_seams:
            drawing_properties["HideProjectedRingBeamSeams"] = True
        if self.section_outline_width is not None:
            drawing_properties["SectionOutlineWidth"] = self.section_outline_width
            drawing_properties["SectionOutlineColor"] = self.section_outline_color
            drawing_properties["SectionOutlineProjectedWalls"] = self.section_outline_projected_walls
            drawing_properties["SectionOutlineOffsetRatio"] = self.section_outline_offset_ratio
        if not self._includes_all_storeys:
            drawing_properties["Include"] = (
                " + ".join(
                    f'location="{storey.element.GlobalId}"'
                    for storey in self._storeys
                )
                # A deliberately nonexistent IFC GUID makes an explicitly
                # empty storey list select no model elements in Bonsai.
                or "0000000000000000000000"
            )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=self._drawing_pset,
            properties=drawing_properties,
        )

        # Facade visibility storeys organise the 3D model. In drawings the
        # finishes still follow the physical storey of their host wall.
        if not self._includes_all_storeys:
            for layer in model.by_type("IfcCovering"):
                if layer.ObjectType != "FACADE_CLADDING":
                    continue
                container = ifcopenshell.util.element.get_container(layer)
                if container is None or container.ObjectType != "FACADE_LAYER":
                    continue
                host_guid = ifcopenshell.util.element.get_pset(layer, "BBIM_FacadeLayer", "HostWall")
                if host_guid and self._includes_storey_element(
                    ifcopenshell.util.element.get_container(model.by_guid(host_guid))
                ):
                    self._include_model_element(layer)

        self.information = ifcopenshell.api.document.add_information(model)
        ifcopenshell.api.document.edit_information(
            model,
            information=self.information,
            attributes={
                "Identification": "X",
                "Name": name,
                "Scope": "DRAWING",
            },
        )
        self.document = ifcopenshell.api.document.add_reference(
            model,
            information=self.information,
        )
        safe_name = "".join(character for character in name if character.isalnum() or character in "._- ")
        ifcopenshell.api.document.edit_reference(
            model,
            reference=self.document,
            attributes={"Location": f"drawings/{safe_name}.svg"},
        )
        ifcopenshell.api.document.assign_document(
            model,
            products=[self.element],
            document=self.document,
        )

        for door in model.by_type("IfcDoor"):
            if self._includes_door(door):
                if not self._includes_model_element(door):
                    self._include_model_element(door)
                if self._automatic_door_annotations:
                    self.add_door_annotation(
                        door,
                        offset=self._door_annotation_offset,
                    )

    @property
    def storeys(self) -> tuple[Storey, ...]:
        """Return the explicitly selected storeys, or all current storeys."""
        if self._includes_all_storeys:
            return tuple(self.house._storeys)
        return self._storeys

    @property
    def includes_all_storeys(self) -> bool:
        """Return whether this drawing uses the default all-storeys scope."""
        return self._includes_all_storeys

    def _includes_storey(self, storey: Storey) -> bool:
        return self._includes_all_storeys or storey in self._storeys

    def _includes_storey_element(
        self,
        storey: ifcopenshell.entity_instance | None,
    ) -> bool:
        return self._includes_all_storeys or any(
            selected.element == storey for selected in self._storeys
        )

    def _includes_model_element(self, element: ifcopenshell.entity_instance) -> bool:
        """Recognise selected-storey elements and explicit cross-storey inclusions."""
        if self._includes_storey_element(ifcopenshell.util.element.get_container(element)):
            return True
        include = ifcopenshell.util.element.get_pset(self.element, "EPset_Drawing", "Include") or ""
        return element.GlobalId in {selector.strip() for selector in include.split("+")}

    def _includes_door(self, door: ifcopenshell.entity_instance) -> bool:
        """Include a continuous door with any of the walls it cuts."""
        if self._includes_model_element(door):
            return True
        walls = ifcopenshell.util.element.get_pset(door, "EPset_Door", "OpeningWalls")
        return bool(walls) and any(
            self._includes_model_element(self.house.model.by_guid(guid)) for guid in json.loads(walls)
        )

    def _require_plan_view(self, operation: str) -> None:
        if self.view != "plan":
            raise ValueError(f"{operation} is only supported for plan drawings")

    def _include_model_element(
        self,
        element: ifcopenshell.entity_instance,
    ) -> None:
        """Add one model element to an explicitly filtered drawing."""
        if self._includes_all_storeys:
            return
        include = ifcopenshell.util.element.get_pset(
            self.element,
            "EPset_Drawing",
            "Include",
        )
        if include is None:
            include = element.GlobalId
        elif element.GlobalId in {
            selector.strip() for selector in include.split("+")
        }:
            return
        else:
            include = f"{include} + {element.GlobalId}"
        ifcopenshell.api.pset.edit_pset(
            self.house.model,
            pset=self._drawing_pset,
            properties={"Include": include},
        )

    def include_element(
        self,
        element: ifcopenshell.entity_instance,
    ) -> Drawing:
        """Include one model element outside this drawing's storey scope.

        The element retains its original spatial container and geometry, so
        this only affects the current drawing.  Linked plan labels are
        included in plan views.  Elevation labels remain opt-in through
        :meth:`add_furniture_label`. A composite girder includes its steel part.
        """
        if not isinstance(element, ifcopenshell.entity_instance) or not element.is_a(
            "IfcElement"
        ):
            raise TypeError("element must be an IfcElement")
        if element.file is not self.house.model:
            raise ValueError("element must belong to this house")

        self._include_model_element(element)
        girder_steel = ifcopenshell.util.element.get_pset(element, "BBIM_Girder", "Steel")
        if girder_steel:
            self._include_model_element(self.house.model.by_guid(girder_steel))
        if self._automatic_plan_annotations:
            annotations = [
                related_object
                for relation in element.ReferencedBy
                if relation.is_a("IfcRelAssignsToProduct")
                for related_object in relation.RelatedObjects
                if related_object.is_a("IfcAnnotation")
            ]
            if annotations:
                ifcopenshell.api.group.assign_group(
                    self.house.model,
                    group=self.group,
                    products=annotations,
                )
        return self

    def exclude_element(
        self,
        element: ifcopenshell.entity_instance,
    ) -> Drawing:
        """Omit one model element from this drawing, without changing the IFC.

        Exclusion takes precedence over storey scope and explicit inclusions.
        Other drawings, geometry and spatial/decomposition relationships are
        unchanged. Parts and annotations are not implicitly excluded, except
        a composite girder's embedded steel, which follows its concrete body.
        """
        if not isinstance(element, ifcopenshell.entity_instance) or not element.is_a("IfcElement"):
            raise TypeError("element must be an IfcElement")
        if element.file is not self.house.model:
            raise ValueError("element must belong to this house")
        exclude = ifcopenshell.util.element.get_pset(self.element, "EPset_Drawing", "Exclude") or ""
        if element.GlobalId not in {selector.strip() for selector in exclude.split("+")}:
            ifcopenshell.api.pset.edit_pset(
                self.house.model,
                pset=self._drawing_pset,
                properties={"Exclude": f"{exclude} + {element.GlobalId}" if exclude else element.GlobalId},
            )
        girder_steel = ifcopenshell.util.element.get_pset(element, "BBIM_Girder", "Steel")
        if girder_steel:
            self.exclude_element(self.house.model.by_guid(girder_steel))
        return self

    def add_furniture_label(
        self,
        furniture: ifcopenshell.entity_instance,
    ) -> ifcopenshell.entity_instance:
        """Explicitly add one furniture label to an elevation drawing.

        Plan labels remain automatic.  ``furniture`` may be a box created by
        :meth:`Storey.furniture` or a labelled library asset created by
        :meth:`Storey.asset`.
        """
        if self.view != "elevation":
            raise ValueError(
                "add_furniture_label is only supported for elevation drawings"
            )
        if (
            not isinstance(furniture, ifcopenshell.entity_instance)
            or not furniture.is_a("IfcElement")
        ):
            raise TypeError("furniture must be an IfcElement")
        if furniture.file is not self.house.model:
            raise ValueError("furniture must belong to this house")

        label_spec = next(
            (
                candidate
                for candidate in self.house._furniture_label_specs
                if candidate.product == furniture
            ),
            None,
        )
        if label_spec is None:
            raise ValueError("furniture must have a label")
        if not self._includes_storey(label_spec.storey):
            raise ValueError("furniture is outside this drawing's storey scope")
        return self._add_elevation_furniture_label(label_spec)

    def _add_elevation_furniture_label(
        self,
        label_spec: _FurnitureLabelSpec,
    ) -> ifcopenshell.entity_instance:
        """Create a centred, camera-facing label for one furniture product."""
        if self.view != "elevation":
            raise ValueError(
                "elevation furniture labels require an elevation drawing"
            )
        product_id = label_spec.product.id()
        existing_label = self._elevation_furniture_labels.get(product_id)
        if existing_label is not None:
            return existing_label

        direction = np.array(self.direction)
        camera_z = -direction
        camera_y = np.array((0.0, 0.0, 1.0))
        camera_x = np.cross(camera_y, camera_z)
        placement = np.eye(4)
        placement[:3, 0] = camera_x
        placement[:3, 1] = camera_y
        placement[:3, 2] = camera_z
        placement[:3, 3] = label_spec.center

        local_x = np.array(label_spec.local_x)
        local_y = np.array(label_spec.local_y)
        projected_width = (
            abs(float(np.dot(local_x, camera_x[:2]))) * label_spec.width
            + abs(float(np.dot(local_y, camera_x[:2]))) * label_spec.depth
        )

        model = self.house.model
        annotation = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{label_spec.name} Elevation Label - {self.name}",
            predefined_type="TEXT",
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=annotation,
            matrix=placement,
            is_si=True,
        )
        literal_origin = model.createIfcAxis2Placement3D(
            model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
            model.createIfcDirection((0.0, 0.0, 1.0)),
            model.createIfcDirection((1.0, 0.0, 0.0)),
        )
        literal = model.createIfcTextLiteralWithExtent(
            label_spec.text,
            literal_origin,
            "RIGHT",
            model.createIfcPlanarExtent(projected_width, label_spec.height),
            "center",
        )
        representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "Annotation2D",
            [literal],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=annotation,
            representation=representation,
        )
        annotation_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=annotation_pset,
            properties={
                "Classes": (
                    "furniture-label furniture-elevation-label small "
                    f"furniture-owner-{label_spec.product.GlobalId}"
                )
            },
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[annotation],
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=self._drawing_pset,
            properties={"HasAnnotation": True},
        )
        self._elevation_furniture_labels[product_id] = annotation
        return annotation

    def add_hexagon_marker(
        self,
        center: Point3D,
        identifier: str,
        *,
        rotation: Number = 0,
        line_length: Number = HEXAGON_MARKER_LEADER_REACH,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add a fixed-size hexagonal identifier to an elevation drawing.

        ``center`` is the hexagon centre in world XYZ coordinates.  At zero
        rotation its leader extends vertically downward on the drawing.
        Positive ``rotation`` is counter-clockwise in drawing-plane degrees
        and rotates the leader around the centre.  The hexagon and its text
        remain upright. ``line_length`` is the distance in metres from the
        hexagon centre to the leader endpoint; it must extend beyond the
        hexagon boundary.
        """
        if self.view != "elevation":
            raise ValueError(
                "add_hexagon_marker is only supported for elevation drawings"
            )
        center_point = np.array(_point_3d(center, "center"), dtype=float)
        identifier = _name(identifier, "identifier")
        rotation = _number(rotation, "rotation")
        line_length = _number(line_length, "line_length")
        if line_length <= _HEXAGON_MARKER_LEADER_START:
            raise ValueError(
                "line_length must extend beyond the hexagon boundary"
            )
        marker_name = _name(name, "name") if name is not None else None

        direction = np.array(self.direction)
        camera_z = -direction
        camera_y = np.array((0.0, 0.0, 1.0))
        camera_x = np.cross(camera_y, camera_z)
        placement = np.eye(4)
        placement[:3, 0] = camera_x
        placement[:3, 1] = camera_y
        placement[:3, 2] = camera_z
        placement[:3, 3] = center_point

        self._hexagon_marker_count += 1
        model = self.house.model
        annotation = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=(
                marker_name
                or (
                    f"{self.name} Hexagon Marker "
                    f"{self._hexagon_marker_count} ({identifier})"
                )
            ),
            predefined_type="TEXT",
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=annotation,
            matrix=placement,
            is_si=True,
        )
        literal_origin = model.createIfcAxis2Placement3D(
            model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
            model.createIfcDirection((0.0, 0.0, 1.0)),
            model.createIfcDirection((1.0, 0.0, 0.0)),
        )
        literal = model.createIfcTextLiteralWithExtent(
            identifier,
            literal_origin,
            "RIGHT",
            model.createIfcPlanarExtent(1.0, 1.0),
            "center",
        )
        representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "Annotation2D",
            [literal],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=annotation,
            representation=representation,
        )
        annotation_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=annotation_pset,
            properties={
                "Classes": "hexagon-marker",
                "Symbol": "hexagon-marker",
            },
        )
        marker_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="BBIM_HexagonMarker",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=marker_pset,
            properties={
                "Identifier": identifier,
                "Rotation": rotation,
                "LineLength": line_length,
            },
        )

        angle = radians(rotation)
        leader_x = sin(angle) * camera_x - cos(angle) * camera_y
        leader_y = np.cross(camera_z, leader_x)
        leader_placement = np.eye(4)
        leader_placement[:3, 0] = leader_x
        leader_placement[:3, 1] = leader_y
        leader_placement[:3, 2] = camera_z
        leader_placement[:3, 3] = center_point
        leader = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{annotation.Name} Leader",
            predefined_type="LINEWORK",
        )
        leader_representation = ifcopenshell.api.geometry.add_axis_representation(
            model,
            context=self.house._annotation_context,
            axis=[
                (_HEXAGON_MARKER_LEADER_START, 0.0),
                (line_length, 0.0),
            ],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=leader,
            representation=leader_representation,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=leader,
            matrix=leader_placement,
            is_si=True,
        )
        leader_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=leader,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=leader_pset,
            properties={"Classes": "hexagon-marker-leader"},
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[leader, annotation],
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=self._drawing_pset,
            properties={"HasAnnotation": True},
        )
        return annotation

    def add_cut_symbol(
        self,
        start: Point,
        end: Point,
        identifier: str,
        *,
        direction: Number = -1,
    ) -> ifcopenshell.entity_instance:
        """Add a plan cut line with an arrow and upright letter at both ends.

        Coordinates and symbol sizes are in model metres. Looking from
        ``start`` towards ``end``, ``direction=1`` points to the left of the
        line and ``-1`` to the right. Arrows point towards the cut line from
        the viewing side; they indicate the direction of the section view.
        The returned annotation is the dash-dot line; all five annotations
        belong only to this drawing. This does not create a section camera.
        """
        self._require_plan_view("add_cut_symbol")
        cut = CutDefinition(start, end, identifier, direction)
        start_xy = np.array(cut.start, dtype=float)
        end_xy = np.array(cut.end, dtype=float)
        identifier = cut.identifier
        direction = cut.direction
        delta = end_xy - start_xy
        length = float(np.linalg.norm(delta))
        tangent = delta / length
        normal = np.array(cut.view_direction[:2])
        selected = [storey for storey in self.storeys if storey.elevation <= self.z]
        annotation_z = max((storey.elevation for storey in selected), default=0.0)
        self._cut_symbol_count += 1
        name = f"{self.name} Cut {identifier} {self._cut_symbol_count}"
        model = self.house.model
        annotations: list[ifcopenshell.entity_instance] = []

        def create_annotation(suffix: str, predefined_type: str, classes: str,
                              items: list[ifcopenshell.entity_instance],
                              origin: np.ndarray) -> ifcopenshell.entity_instance:
            annotation = ifcopenshell.api.root.create_entity(
                model, ifc_class="IfcAnnotation", name=f"{name} {suffix}",
                predefined_type=predefined_type,
            )
            placement = np.eye(4)
            placement[:2, 3] = origin
            placement[2, 3] = annotation_z
            ifcopenshell.api.geometry.edit_object_placement(
                model, product=annotation, matrix=placement, is_si=True,
            )
            representation = model.createIfcShapeRepresentation(
                self.house._annotation_context, "Annotation", "Annotation2D"
                if predefined_type == "TEXT" else "GeometricCurveSet", items,
            )
            ifcopenshell.api.geometry.assign_representation(
                model, product=annotation, representation=representation,
            )
            pset = ifcopenshell.api.pset.add_pset(model, product=annotation, name="EPset_Annotation")
            ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={"Classes": classes})
            annotations.append(annotation)
            return annotation

        def curve(points: Sequence[np.ndarray]) -> ifcopenshell.entity_instance:
            return model.createIfcIndexedPolyCurve(
                model.createIfcCartesianPointList2D([tuple(float(v) for v in p) for p in points]),
                None, False,
            )

        cut_line = create_annotation(
            "Line", "LINEWORK", "cut-symbol-line",
            [model.createIfcGeometricCurveSet([curve([start_xy, end_xy])])], np.zeros(2),
        )
        for label, point in (("Start", start_xy), ("End", end_xy)):
            tail = -normal * 0.55
            wing = -normal * 0.15
            create_annotation(
                label + " Arrow", "LINEWORK", "cut-symbol-arrow",
                [model.createIfcGeometricCurveSet([
                    curve([tail, np.zeros(2)]),
                    curve([wing - tangent * 0.08, np.zeros(2), wing + tangent * 0.08]),
                ])], point,
            )
            literal = model.createIfcTextLiteralWithExtent(
                identifier,
                model.createIfcAxis2Placement3D(
                    model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                    model.createIfcDirection((0.0, 0.0, 1.0)),
                    model.createIfcDirection((1.0, 0.0, 0.0)),
                ),
                "RIGHT", model.createIfcPlanarExtent(0.5, 0.5), "center",
            )
            create_annotation(label + " Letter", "TEXT", "cut-symbol-text", [literal],
                              point - normal * 0.35 + tangent * 0.20)
        pset = ifcopenshell.api.pset.add_pset(model, product=cut_line, name="BBIM_CutSymbol")
        ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={
            "Start": json.dumps(start_xy.tolist()), "End": json.dumps(end_xy.tolist()),
            "Identifier": identifier, "Direction": int(direction),
        })
        ifcopenshell.api.group.assign_group(model, group=self.group, products=annotations)
        ifcopenshell.api.pset.edit_pset(
            model, pset=self._drawing_pset, properties={"HasAnnotation": True},
        )
        return cut_line

    def add_note(
        self,
        point: Point,
        angle: Number,
        distance: Number,
        text: str,
        *,
        name: str | None = None,
        text_alignment: Literal["bottom-left", "bottom-right"] = "bottom-left",
    ) -> ifcopenshell.entity_instance:
        """Add a text note whose arrow points to ``point``.

        In a plan, ``point`` is world ``(x, y)``.  In an elevation looking
        along X it is world ``(y, z)``; looking along Y it is ``(x, z)``.
        Elevation notes therefore remain easy to place using the two visible
        model coordinates. ``angle`` is counter-clockwise in degrees in that
        coordinate pair, with zero along its positive horizontal axis.
        ``distance`` is the model-space distance from the arrow point to the
        text origin. ``text_alignment`` controls whether the note extends to
        the right or left from that origin.
        """
        point_horizontal, point_vertical = _point(point, "point")
        angle = _number(angle, "angle")
        distance = _number(distance, "distance")
        if distance <= 0:
            raise ValueError("distance must be greater than zero")
        note_text = _name(text, "text")
        note_name = _name(name, "name") if name is not None else None
        text_alignment = _enum(
            text_alignment,
            "text_alignment",
            {"BOTTOM-LEFT", "BOTTOM-RIGHT"},
        ).lower()

        angle_radians = radians(angle)
        horizontal_offset = distance * cos(angle_radians)
        vertical_offset = distance * sin(angle_radians)
        camera_y = np.array((0.0, 0.0, 1.0))
        if self.view == "plan":
            storeys_below = [
                storey for storey in self.storeys if storey.elevation <= self.z
            ]
            annotation_z = (
                max(
                    storeys_below,
                    key=lambda storey: storey.elevation,
                ).elevation
                if storeys_below
                else 0.0
            )
            target_point = np.array(
                (point_horizontal, point_vertical, annotation_z),
                dtype=float,
            )
            text_origin = np.array(
                (
                    point_horizontal + horizontal_offset,
                    point_vertical + vertical_offset,
                    annotation_z,
                ),
                dtype=float,
            )
            camera_x = np.array((1.0, 0.0, 0.0))
            camera_y = np.array((0.0, 1.0, 0.0))
            camera_z = np.array((0.0, 0.0, 1.0))
        else:
            direction_x, direction_y, _ = self.direction
            if isclose(abs(direction_x), 1.0, abs_tol=1e-9):
                target_point = np.array(
                    (self.x, point_horizontal, point_vertical),
                    dtype=float,
                )
                text_origin = np.array(
                    (
                        self.x,
                        point_horizontal + horizontal_offset,
                        point_vertical + vertical_offset,
                    ),
                    dtype=float,
                )
            elif isclose(abs(direction_y), 1.0, abs_tol=1e-9):
                target_point = np.array(
                    (point_horizontal, self.y, point_vertical),
                    dtype=float,
                )
                text_origin = np.array(
                    (
                        point_horizontal + horizontal_offset,
                        self.y,
                        point_vertical + vertical_offset,
                    ),
                    dtype=float,
                )
            else:
                raise ValueError(
                    "add_note requires an axis-aligned elevation direction"
                )
            camera_z = -np.array(self.direction)
            camera_x = np.cross(camera_y, camera_z)

        leader_delta = target_point - text_origin
        leader_length = float(np.linalg.norm(leader_delta))
        leader_x = leader_delta / leader_length
        leader_y = np.cross(camera_z, leader_x)
        leader_y /= np.linalg.norm(leader_y)

        self._note_count += 1
        resolved_name = note_name or f"{self.name} Note {self._note_count}"
        model = self.house.model
        leader = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{resolved_name} Leader",
            predefined_type="LINEWORK",
        )
        leader_placement = np.eye(4)
        leader_placement[:3, 0] = leader_x
        leader_placement[:3, 1] = leader_y
        leader_placement[:3, 2] = camera_z
        leader_placement[:3, 3] = text_origin
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=leader,
            matrix=leader_placement,
            is_si=True,
        )
        leader_representation = ifcopenshell.api.geometry.add_axis_representation(
            model,
            context=self.house._annotation_context,
            axis=[(0.0, 0.0), (leader_length, 0.0)],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=leader,
            representation=leader_representation,
        )
        leader_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=leader,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=leader_pset,
            properties={"Classes": "note-leader"},
        )

        annotation = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=resolved_name,
            predefined_type="TEXT",
        )
        text_placement = np.eye(4)
        text_placement[:3, 0] = camera_x
        text_placement[:3, 1] = camera_y
        text_placement[:3, 2] = camera_z
        text_placement[:3, 3] = text_origin
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=annotation,
            matrix=text_placement,
            is_si=True,
        )
        literal_origin = model.createIfcAxis2Placement3D(
            model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
            model.createIfcDirection((0.0, 0.0, 1.0)),
            model.createIfcDirection((1.0, 0.0, 0.0)),
        )
        literal = model.createIfcTextLiteralWithExtent(
            note_text,
            literal_origin,
            "RIGHT",
            model.createIfcPlanarExtent(max(1.0, distance), 0.5),
            text_alignment,
        )
        representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "Annotation2D",
            [literal],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=annotation,
            representation=representation,
        )
        annotation_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=annotation_pset,
            properties={"Classes": "note-text"},
        )
        note_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="BBIM_Note",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=note_pset,
            properties={
                "Point": json.dumps([point_horizontal, point_vertical]),
                "Angle": angle,
                "Distance": distance,
                "Text": note_text,
                "TextAlignment": text_alignment,
            },
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[leader, annotation],
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=self._drawing_pset,
            properties={"HasAnnotation": True},
        )
        return annotation

    def add_material_legend(
        self,
        items: Sequence[tuple[str, str]],
        *,
        title: str = "LEGENDA MATERIÁLŮ",
    ) -> Drawing:
        """Add a pattern-and-description table to the right-side panel.

        ``items`` contains ``(pattern, description)`` pairs.  Pattern names
        come from ``drawings/assets/patterns.svg``, for example
        ``"diagonal1"``, ``"crosshatch1"``, ``"brick"``, ``"concrete"``,
        or ``"wood"``.  Use explicit newlines in descriptions to control line
        wrapping.  Tables are stacked from the top of the panel in call order
        and are persisted in ``EPset_Drawing``.
        """
        if self.right_panel_width <= 0:
            raise ValueError(
                "add_material_legend requires right_panel_width on the drawing"
            )
        if self.right_panel_width < 40:
            raise ValueError(
                "right_panel_width must be at least 40 mm for a material legend"
            )
        title = _name(title, "title")
        if isinstance(items, (str, bytes)):
            raise TypeError(
                "items must be a sequence of pattern-description pairs"
            )
        try:
            supplied_items = list(items)
        except TypeError as error:
            raise TypeError(
                "items must be a sequence of pattern-description pairs"
            ) from error
        if not supplied_items:
            raise ValueError("items must contain at least one material")

        available_patterns = _drawing_pattern_ids()
        normalised_items = []
        for index, supplied_item in enumerate(supplied_items, start=1):
            if isinstance(supplied_item, (str, bytes)):
                raise TypeError(
                    f"item {index} must contain a pattern and description"
                )
            try:
                pattern, description = supplied_item
            except (TypeError, ValueError) as error:
                raise TypeError(
                    f"item {index} must contain a pattern and description"
                ) from error
            pattern = _name(pattern, f"item {index} pattern")
            description = _name(description, f"item {index} description")
            if pattern not in available_patterns:
                raise ValueError(
                    f'item {index} pattern "{pattern}" is not available; '
                    f"choose one of: {', '.join(sorted(available_patterns))}"
                )
            normalised_items.append(
                {"pattern": pattern, "description": description}
            )

        self._right_panel_tables.append(
            {
                "kind": "material_legend",
                "title": title,
                "items": normalised_items,
            }
        )
        ifcopenshell.api.pset.edit_pset(
            self.house.model,
            pset=self._drawing_pset,
            properties={
                "RightPanelTables": json.dumps(
                    self._right_panel_tables,
                    ensure_ascii=False,
                )
            },
        )
        return self

    def add_line_legend(
        self,
        items: Sequence[tuple[ifcopenshell.entity_instance, str] | Mapping[str, object]],
        *,
        title: str = "LEGENDA ČAR",
    ) -> Drawing:
        """Add line samples and descriptions to the right-side panel.

        Each item is (linework_annotation, description), e.g. the annotation
        returned by add_wall_outlines(). Samples reuse the annotation's CSS
        classes, including its dash style and thickness. All annotations must
        belong to this drawing. For legend-only samples, supply a dict with
        description, style (solid/dashed/dash-dot/dashed-arrows), color (default black)
        and optional line_width in printed millimetres, instead of an
        annotation pair. Tables stack in call order and persist in IFC.
        """
        if self.right_panel_width < 40:
            raise ValueError("add_line_legend requires right_panel_width of at least 40 mm")
        title = _name(title, "title")
        if isinstance(items, (str, bytes)):
            raise TypeError("items must be a sequence of annotation-description pairs")
        try:
            supplied_items = list(items)
        except TypeError as error:
            raise TypeError("items must be a sequence of annotation-description pairs") from error
        if not supplied_items:
            raise ValueError("items must contain at least one line")
        drawing_members = set(self.group.IsGroupedBy[0].RelatedObjects)
        normalised_items = []
        for index, item in enumerate(supplied_items, start=1):
            if isinstance(item, Mapping):
                description = _name(item.get("description"), f"item {index} description")
                _, _, classes = _drawing_line_appearance(item.get("style", "solid"), item.get("color", "black"))
                if "line_width" in item:
                    _, width_class = _drawing_line_width(item["line_width"])
                    classes += f" {width_class}"
                normalised_items.append({
                    "classes": f"IfcAnnotation PredefinedType-LINEWORK {classes}",
                    "description": description,
                })
                continue
            if isinstance(item, (str, bytes)):
                raise TypeError(f"item {index} must contain an annotation and description")
            try:
                annotation, description = item
            except (TypeError, ValueError) as error:
                raise TypeError(f"item {index} must contain an annotation and description") from error
            if not isinstance(annotation, ifcopenshell.entity_instance) or not annotation.is_a("IfcAnnotation"):
                raise TypeError(f"item {index} annotation must be an IfcAnnotation")
            if annotation.file is not self.house.model or annotation not in drawing_members:
                raise ValueError(f"item {index} annotation must belong to this drawing")
            if annotation.ObjectType != "LINEWORK":
                raise ValueError(f"item {index} annotation must be LINEWORK")
            description = _name(description, f"item {index} description")
            classes = ifcopenshell.util.element.get_pset(annotation, "EPset_Annotation", "Classes") or ""
            normalised_items.append({
                "classes": f"IfcAnnotation PredefinedType-LINEWORK {classes}".strip(),
                "description": description,
            })
        self._right_panel_tables.append({"kind": "line_legend", "title": title, "items": normalised_items})
        ifcopenshell.api.pset.edit_pset(
            self.house.model, pset=self._drawing_pset,
            properties={"RightPanelTables": json.dumps(self._right_panel_tables, ensure_ascii=False)},
        )
        return self

    def add_symbol_legend(
        self,
        items: Sequence[tuple[Literal["socket", "d_socket", "socket3f", "light", "switch", "heb", "ring_beam", "purlin_post", "timber_post_section", "ventilation_extract", "ventilation_supply"], str]],
        *,
        title: str = "LEGENDA SYMBOLŮ",
        color: str | None = None,
        line_width: Number = 0.3,
    ) -> Drawing:
        """Add symbol samples to the panel, without model geometry.

        Items are (symbol, description) pairs; supported symbols are socket
        and d_socket (green), socket3f (red), switch (green), light (blue),
        a filled HEB section (matching the steel cut style), or ring_beam
        (four black reinforcement dots joined by an unfilled rectangle).
        The purlin_post symbol is a green square with crossed diagonals.
        timber_post_section is a plain square using the wood cut's fill and outline.
        ventilation_extract is red with four arrows pointing into a dot;
        ventilation_supply is blue with four arrows pointing away from it.
        Samples use shared electrical geometry or HEB section dimensions;
        color overrides all default colors when supplied. The line
        width is in printed millimetres. Tables persist in IFC and
        stack in call order with line and material legends.
        """
        if self.right_panel_width < 40:
            raise ValueError("add_symbol_legend requires right_panel_width of at least 40 mm")
        title = _name(title, "title")
        _, _, classes = _drawing_line_appearance("solid", "#008000" if color is None else color)
        _, width_class = _drawing_line_width(line_width)
        if isinstance(items, (str, bytes)):
            raise TypeError("items must be a sequence of symbol-description pairs")
        try:
            supplied_items = list(items)
        except TypeError as error:
            raise TypeError("items must be a sequence of symbol-description pairs") from error
        if not supplied_items:
            raise ValueError("items must contain at least one symbol")
        normalised_items = []
        for index, item in enumerate(supplied_items, start=1):
            if isinstance(item, (str, bytes)):
                raise TypeError(f"item {index} must contain a symbol and description")
            try:
                symbol, description = item
            except (TypeError, ValueError) as error:
                raise TypeError(f"item {index} must contain a symbol and description") from error
            symbol = _name(symbol, f"item {index} symbol")
            if symbol not in {"socket", "d_socket", "socket3f", "light", "switch", "heb", "ring_beam", "purlin_post", "timber_post_section", "ventilation_extract", "ventilation_supply"}:
                raise ValueError(f"item {index} has an unsupported symbol: {symbol}")
            description = _name(description, f"item {index} description")
            item = {"symbol": symbol, "description": description}
            if symbol in {"heb", "timber_post_section"} and color is None:
                material = "Wood" if symbol == "timber_post_section" else "Structuralsteel"
                item["classes"] = f"IfcBeam material-{material} cut {width_class}"
            elif symbol in {"light", "socket3f", "ring_beam", "purlin_post", "ventilation_extract", "ventilation_supply"} and color is None:
                symbol_color = {"light": "blue", "socket3f": "red", "ring_beam": "black", "purlin_post": "#2e7d32",
                                "ventilation_extract": "red", "ventilation_supply": "blue"}[symbol]
                _, _, symbol_classes = _drawing_line_appearance("solid", symbol_color)
                item["classes"] = f"IfcAnnotation PredefinedType-LINEWORK {symbol_classes} {width_class}"
            normalised_items.append(item)
        self._right_panel_tables.append({
            "kind": "symbol_legend", "title": title, "items": normalised_items,
            "classes": f"IfcAnnotation PredefinedType-LINEWORK {classes} {width_class}",
        })
        ifcopenshell.api.pset.edit_pset(
            self.house.model, pset=self._drawing_pset,
            properties={"RightPanelTables": json.dumps(self._right_panel_tables, ensure_ascii=False)},
        )
        return self

    def add_room_legend(
        self,
        *,
        title: str = "LEGENDA MÍSTNOSTÍ",
    ) -> Drawing:
        """Add a table generated from this drawing's room annotations.

        Call this after :meth:`add_room_annotation`.  Rows retain annotation
        insertion order and use each annotation's description and area,
        avoiding a separate room list.
        """
        self._require_plan_view("add_room_legend")
        if self.right_panel_width <= 0:
            raise ValueError(
                "add_room_legend requires right_panel_width on the drawing"
            )
        if self.right_panel_width < 40:
            raise ValueError(
                "right_panel_width must be at least 40 mm for a room legend"
            )
        title = _name(title, "title")
        if not self._room_annotations:
            raise ValueError(
                "add_room_legend requires at least one room annotation"
            )
        missing_descriptions = [
            str(room["identifier"])
            for room in self._room_annotations
            if not room.get("description")
        ]
        if missing_descriptions:
            raise ValueError(
                "room annotations must include descriptions: "
                + ", ".join(missing_descriptions)
            )
        items = [dict(room) for room in self._room_annotations]
        self._right_panel_tables.append(
            {
                "kind": "room_legend",
                "title": title,
                "items": items,
            }
        )
        ifcopenshell.api.pset.edit_pset(
            self.house.model,
            pset=self._drawing_pset,
            properties={
                "RightPanelTables": json.dumps(
                    self._right_panel_tables,
                    ensure_ascii=False,
                )
            },
        )
        return self

    def add_lintel_legend(
        self,
        *,
        title: str = "LEGENDA PŘEKLADŮ",
    ) -> Drawing:
        """Add a schedule derived from this drawing's lintel annotations.

        One row is emitted for each distinct lintel number in numeric order.
        Opening width is the rough wall-opening width recorded by
        :meth:`add_lintel`; equal numbers are counted together. The bearing on
        each end is calculated as ``(ceil(width / 0.25) * 0.25 + 0.25 -
        width) / 2``. Reusing a number for different opening widths is rejected
        as an ambiguous schedule.
        """
        self._require_plan_view("add_lintel_legend")
        if self.right_panel_width <= 0:
            raise ValueError(
                "add_lintel_legend requires right_panel_width on the drawing"
            )
        if self.right_panel_width < 40:
            raise ValueError(
                "right_panel_width must be at least 40 mm for a lintel legend"
            )
        title = _name(title, "title")

        grouped: dict[str, dict[str, object]] = {}
        drawing_members = self.group.IsGroupedBy[0].RelatedObjects
        for annotation in drawing_members:
            lintel = ifcopenshell.util.element.get_pset(
                annotation,
                "BBIM_Lintel",
            )
            if not lintel:
                continue
            number_value = lintel.get("Number")
            width_value = lintel.get("OpeningWidth")
            if number_value is None or width_value is None:
                continue
            number = str(number_value)
            try:
                opening_width = float(width_value)
            except (TypeError, ValueError):
                continue
            existing = grouped.get(number)
            if existing is None:
                grouped[number] = {
                    "number": number,
                    "width": opening_width,
                    "count": 1,
                }
            else:
                existing_width = float(existing["width"])
                if not isclose(
                    existing_width,
                    opening_width,
                    abs_tol=1e-9,
                ):
                    raise ValueError(
                        f'lintel number "{number}" is used for different '
                        "opening widths"
                    )
                existing["count"] = int(existing["count"]) + 1

        if not grouped:
            raise ValueError(
                "add_lintel_legend requires at least one lintel annotation"
            )
        items = []
        ordered_numbers = sorted(
            grouped,
            key=lambda number: (
                (0, int(number))
                if number.isdecimal()
                else (1, number.casefold())
            ),
        )
        for number in ordered_numbers:
            item = grouped[number]
            opening_width = float(item["width"])
            rounded_width = ceil(opening_width / 0.25 - 1e-9) * 0.25
            bearing = (rounded_width + 0.25 - opening_width) / 2
            items.append({**item, "bearing": bearing})

        self._right_panel_tables.append(
            {
                "kind": "lintel_legend",
                "title": title,
                "items": items,
            }
        )
        ifcopenshell.api.pset.edit_pset(
            self.house.model,
            pset=self._drawing_pset,
            properties={
                "RightPanelTables": json.dumps(
                    self._right_panel_tables,
                    ensure_ascii=False,
                )
            },
        )
        return self

    def add_notes(
        self,
        notes: Sequence[str | tuple[str, Sequence[str]]],
        *,
        title: str = "POZNÁMKY",
        layout_scale: Number | None = None,
    ) -> Drawing:
        """Add wrapped bullets, optionally grouped as ``(heading, notes)`` pairs.

        Wrap a complete note in ``**`` to render its text in bold.
        """
        if self.right_panel_width <= 0:
            raise ValueError(
                "add_notes requires right_panel_width on the drawing"
            )
        if self.right_panel_width < 40:
            raise ValueError(
                "right_panel_width must be at least 40 mm for notes"
            )
        title = _name(title, "title")
        if layout_scale is not None:
            layout_scale = _number(layout_scale, "layout_scale")
            if not 0 < layout_scale <= 1:
                raise ValueError(
                    "layout_scale must be greater than 0 and at most 1"
                )
        if isinstance(notes, (str, bytes)):
            raise TypeError("notes must be a sequence of strings")
        try:
            supplied_notes = list(notes)
        except TypeError as error:
            raise TypeError("notes must be a sequence of strings") from error
        if not supplied_notes:
            raise ValueError("notes must contain at least one note")

        items = []
        for index, note in enumerate(supplied_notes, start=1):
            if isinstance(note, tuple):
                if len(note) != 2:
                    raise ValueError("a note group must contain a heading and notes")
                heading, group_notes = note
                if isinstance(group_notes, (str, bytes)):
                    raise TypeError("group notes must be a sequence of strings")
                group_notes = list(group_notes)
                if not group_notes:
                    raise ValueError("a note group must contain at least one note")
                items.append({"heading": _name(heading, f"note group {index} heading")})
                items.extend(
                    {"text": _name(text, f"note group {index} note {item_index}")}
                    for item_index, text in enumerate(group_notes, start=1)
                )
            else:
                items.append({"text": _name(note, f"note {index}")})
        table: dict[str, object] = {
            "kind": "notes",
            "title": title,
            "items": items,
        }
        if layout_scale is not None:
            table["layout_scale"] = layout_scale
        self._right_panel_tables.append(table)
        ifcopenshell.api.pset.edit_pset(
            self.house.model,
            pset=self._drawing_pset,
            properties={
                "RightPanelTables": json.dumps(
                    self._right_panel_tables,
                    ensure_ascii=False,
                )
            },
        )
        return self


    def add_miako_beam_schedule(
        self,
        rows: Sequence[Mapping[str, object]],
        *,
        title: str = "SPECIFIKACE MIAKO NOSNÍKŮ",
    ) -> Drawing:
        """Add a MIAKO beam schedule to this drawing's right-side panel.

        Each row contains ``location`` and ``slab``; ``slab`` may be one
        :class:`MiakoSlab` or a nonempty sequence, e.g. ``[ceiling3a, ceiling3b]``.
        Counts are combined for equal displayed lengths within each input
        row; different lengths produce separate rows in first-seen order.
        An optional ``length`` in metres overrides all supplied slab lengths.
        Displayed lengths are rounded to millimetres.
        """
        self._require_plan_view("add_miako_beam_schedule")
        if self.right_panel_width <= 0:
            raise ValueError(
                "add_miako_beam_schedule requires right_panel_width on the "
                "drawing"
            )
        if self.right_panel_width < 40:
            raise ValueError(
                "right_panel_width must be at least 40 mm for a MIAKO beam "
                "schedule"
            )
        title = _name(title, "title")
        if isinstance(rows, (str, bytes)):
            raise TypeError("rows must be a sequence of MIAKO schedule rows")
        try:
            supplied_rows = list(rows)
        except TypeError as error:
            raise TypeError(
                "rows must be a sequence of MIAKO schedule rows"
            ) from error
        if not supplied_rows:
            raise ValueError("rows must contain at least one MIAKO slab")

        items = []
        for row_index, supplied_row in enumerate(supplied_rows, start=1):
            if not isinstance(supplied_row, Mapping):
                raise TypeError(f"row {row_index} must be a mapping")
            missing_keys = {
                "location",
                "slab",
            }.difference(supplied_row)
            if missing_keys:
                raise ValueError(
                    f"row {row_index} must contain location and slab"
                )
            location = _name(
                supplied_row["location"],
                f"row {row_index} location",
            )
            supplied_slabs = supplied_row["slab"]
            if isinstance(supplied_slabs, MiakoSlab):
                slabs = (supplied_slabs,)
            elif isinstance(supplied_slabs, Sequence) and not isinstance(supplied_slabs, (str, bytes)):
                slabs = tuple(supplied_slabs)
                if not slabs:
                    raise ValueError(f"row {row_index} slab sequence must not be empty")
            else:
                raise TypeError(f"row {row_index} slab must be a MiakoSlab or a sequence of MiakoSlab")
            by_length: dict[int, list[MiakoSlab]] = {}
            for slab in slabs:
                if not isinstance(slab, MiakoSlab):
                    raise TypeError(f"row {row_index} slab must be a MiakoSlab or a sequence of MiakoSlab")
                if slab.file is not self.house.model:
                    raise ValueError(f"row {row_index} slab must belong to this house")
                length = _number(supplied_row.get("length", slab.length), f"row {row_index} length")
                if length <= 0:
                    raise ValueError(f"row {row_index} length must be greater than zero")
                by_length.setdefault(round(length * 1000), []).append(slab)
            for length_mm, group in by_length.items():
                item = {
                    "location": location,
                    "length": length_mm,
                    "count": sum(len(slab.beams) for slab in group),
                }
                if len(group) == 1:
                    item["slab_guid"] = group[0].GlobalId
                else:
                    item["slab_guids"] = [slab.GlobalId for slab in group]
                items.append(item)

        self._right_panel_tables.append(
            {
                "kind": "miako_beam_schedule",
                "title": title,
                "items": items,
            }
        )
        ifcopenshell.api.pset.edit_pset(
            self.house.model,
            pset=self._drawing_pset,
            properties={
                "RightPanelTables": json.dumps(
                    self._right_panel_tables,
                    ensure_ascii=False,
                )
            },
        )
        return self

    def add_timber_schedule(
        self,
        rows: Sequence[
            tuple[str, Sequence[Beam], Number]
            | tuple[str, Sequence[Beam], Number, Mapping[str, object]]
        ],
        *,
        title: str = "SPECIFIKACE PRVKŮ KROVU",
        layout_scale: Number | None = None,
        styled_members: Sequence[Beam] | None = None,
    ) -> Drawing:
        """Add an automatically measured structural-timber schedule.

        Each row is ``(name, members, extra_length)`` and may include a fourth
        optional settings such as ``{"color": ..., "pattern": ...,
        "drawing_order": ..., "material": "c22"}``; omit ``pattern`` for
        a solid fill. ``material`` labels the schedule only, without changing
        the IFC material or calculation inputs; omitted labels stay blank. Members
        with a higher integer ``drawing_order`` are drawn over members with a
        lower one in linework-only plans. With ``surface_fills=True``, Bonsai
        determines visibility from the geometry and ignores drawing_order.
        The ordering may be supplied without a colour.  ``members``
        must be a non-empty group of equal-section beams with equal finished
        lengths;
        clipping planes are included when measuring them.  ``extra_length``
        is added only to the displayed procurement length, which is useful for
        a rafter end-cut allowance.  Marks are assigned as A, B, C, ...; rows
        with an appearance show its hatch instead and apply it to those
        projected members in this drawing (also cut members in elevations).
        ``styled_members`` optionally limits the diagram appearances to those
        beams; other wood remains white with outlines. It does not filter the
        schedule rows, procurement quantities or table pattern examples.
        Omit it to style all scheduled members. All dimensions are rounded to
        millimetres.  ``layout_scale`` may be used to cap the table's text and
        row scale independently of the right-panel width.
        """
        if self.right_panel_width <= 0:
            raise ValueError(
                "add_timber_schedule requires right_panel_width on the drawing"
            )
        if self.right_panel_width < 50:
            raise ValueError(
                "right_panel_width must be at least 50 mm for a timber schedule"
            )
        title = _name(title, "title")
        if layout_scale is not None:
            layout_scale = _number(layout_scale, "layout_scale")
            if not 0 < layout_scale <= 1:
                raise ValueError("layout_scale must be greater than 0 and at most 1")
        if isinstance(rows, (str, bytes)):
            raise TypeError("rows must be a sequence of timber schedule rows")
        try:
            supplied_rows = list(rows)
        except TypeError as error:
            raise TypeError(
                "rows must be a sequence of timber schedule rows"
            ) from error
        if not supplied_rows:
            raise ValueError("rows must contain at least one timber group")
        styled_guids = None
        if styled_members is not None:
            if isinstance(styled_members, (str, bytes)):
                raise TypeError("styled_members must be a sequence of Beam objects")
            try:
                supplied_styles = list(styled_members)
            except TypeError as error:
                raise TypeError("styled_members must be a sequence of Beam objects") from error
            styled_guids = []
            for member in supplied_styles:
                if not isinstance(member, Beam):
                    raise TypeError("styled_members must contain only Beam objects")
                if member.file is not self.house.model:
                    raise ValueError("styled_members must belong to this house")
                if member.GlobalId not in styled_guids:
                    styled_guids.append(member.GlobalId)

        def alphabetical_mark(index: int) -> str:
            mark = ""
            value = index + 1
            while value:
                value, remainder = divmod(value - 1, 26)
                mark = chr(ord("A") + remainder) + mark
            return mark

        items = []
        available_patterns = _drawing_pattern_ids()
        for row_index, supplied_row in enumerate(supplied_rows, start=1):
            if isinstance(supplied_row, (str, bytes)):
                raise TypeError(
                    f"row {row_index} must contain name, members, extra length, "
                    "and an optional appearance"
                )
            try:
                row_values = tuple(supplied_row)
            except TypeError as error:
                raise TypeError(
                    f"row {row_index} must contain name, members, extra length, "
                    "and an optional appearance"
                ) from error
            if len(row_values) not in {3, 4}:
                raise TypeError(
                    f"row {row_index} must contain name, members, extra length, "
                    "and an optional appearance"
                )
            name, supplied_members, extra_length = row_values[:3]
            supplied_appearance = row_values[3] if len(row_values) == 4 else None
            name = _name(name, f"row {row_index} name")
            extra_length = _number(
                extra_length,
                f"row {row_index} extra_length",
            )
            if extra_length < 0:
                raise ValueError(
                    f"row {row_index} extra_length must not be negative"
                )
            appearance: dict[str, object] | None = None
            if supplied_appearance is not None:
                if not isinstance(supplied_appearance, Mapping):
                    raise TypeError(
                        f"row {row_index} appearance must be a mapping"
                    )
                appearance = {}
                if "material" in supplied_appearance:
                    appearance["material"] = _name(
                        supplied_appearance["material"],
                        f"row {row_index} material",
                    )
                if "color" in supplied_appearance:
                    color_channels = _color(
                        supplied_appearance["color"],
                        f"row {row_index} appearance color",
                    )
                    appearance["color"] = "#" + "".join(
                        f"{round(channel * 255):02x}"
                        for channel in color_channels
                    )
                if "pattern" in supplied_appearance:
                    if "color" not in appearance:
                        raise ValueError(
                            f"row {row_index} appearance pattern requires color"
                        )
                    pattern = _name(
                        supplied_appearance["pattern"],
                        f"row {row_index} appearance pattern",
                    )
                    if pattern not in available_patterns:
                        raise ValueError(
                            f'row {row_index} pattern "{pattern}" is not available'
                        )
                    appearance["pattern"] = pattern
                if "drawing_order" in supplied_appearance:
                    drawing_order = supplied_appearance["drawing_order"]
                    if isinstance(drawing_order, bool) or not isinstance(
                        drawing_order, int
                    ):
                        raise TypeError(
                            f"row {row_index} appearance drawing_order must be "
                            "an integer"
                        )
                    if drawing_order < 0:
                        raise ValueError(
                            f"row {row_index} appearance drawing_order must not "
                            "be negative"
                        )
                    appearance["drawing_order"] = drawing_order
                if not appearance:
                    raise ValueError(
                        f"row {row_index} appearance must contain material, color or "
                        "drawing_order"
                    )
            if isinstance(supplied_members, (str, bytes)):
                raise TypeError(f"row {row_index} members must be a sequence")
            try:
                members = list(supplied_members)
            except TypeError as error:
                raise TypeError(
                    f"row {row_index} members must be a sequence"
                ) from error
            if not members:
                raise ValueError(
                    f"row {row_index} members must contain at least one beam"
                )
            for member_index, member in enumerate(members, start=1):
                if not isinstance(member, Beam):
                    raise TypeError(
                        f"row {row_index} member {member_index} must be a Beam"
                    )
                if member.file is not self.house.model:
                    raise ValueError(
                        f"row {row_index} member {member_index} must belong "
                        "to this house"
                    )

            first = members[0]
            width_mm = round(first.width * 1000)
            height_mm = round(first.height * 1000)
            for member in members[1:]:
                if (
                    round(member.width * 1000) != width_mm
                    or round(member.height * 1000) != height_mm
                ):
                    raise ValueError(
                        f"row {row_index} members must have equal sections"
                    )

            finished_lengths = [member.finished_length() for member in members]
            finished_length_mm = [round(length * 1000) for length in finished_lengths]
            if len(set(finished_length_mm)) != 1:
                raise ValueError(
                    f"row {row_index} members must have equal finished lengths"
                )
            scheduled_length_mm = round(
                (max(finished_lengths) + extra_length) * 1000
            )
            item = {
                "mark": alphabetical_mark(row_index - 1),
                "name": name,
                "width": width_mm,
                "height": height_mm,
                "length": scheduled_length_mm,
                "count": len(members),
                "member_guids": [member.GlobalId for member in members],
            }
            if appearance is not None:
                item.update(appearance)
            items.append(item)

        table = {
            "kind": "timber_schedule",
            "title": title,
            "items": items,
        }
        if layout_scale is not None:
            table["layout_scale"] = layout_scale
        if styled_guids is not None:
            table["styled_member_guids"] = styled_guids
        self._right_panel_tables.append(table)
        properties = {
            "RightPanelTables": json.dumps(self._right_panel_tables, ensure_ascii=False),
        }
        if self.view == "elevation":
            properties["Metadata"] = "GlobalId"
        if styled_guids is not None:
            properties["UnstyledTimberColor"] = "#ffffff"
        ifcopenshell.api.pset.edit_pset(
            self.house.model,
            pset=self._drawing_pset,
            properties=properties,
        )
        return self

    def _annotation_frame(self, point: Point, method: str) -> np.ndarray:
        """Camera-oriented frame at a point given in the drawing's model coordinates."""
        if self.view == "plan":
            z = max((s.elevation for s in self.storeys if s.elevation <= self.z), default=0.0)
            origin = (*point, z)
        elif isclose(abs(self.direction[0]), 1.0, abs_tol=1e-9):
            origin = (self.x, *point)
        elif isclose(abs(self.direction[1]), 1.0, abs_tol=1e-9):
            origin = (point[0], self.y, point[1])
        else:
            raise ValueError(f"{method} requires an axis-aligned elevation direction")
        placement = ifcopenshell.util.placement.get_local_placement(self.element.ObjectPlacement).copy()
        placement[:3, 3] = origin
        return placement

    def _add_primitive_annotation(self, name, kind, placement, items, classes, pset_name, properties):
        """Persist a drawing-scoped native primitive and its editable source parameters."""
        model = self.house.model
        annotation = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcAnnotation", name=name, predefined_type=kind,
        )
        representation = model.createIfcShapeRepresentation(
            self.house._annotation_context, "Annotation",
            "Annotation2D" if kind in {"TEXT", "FILLAREA"} else "GeometricCurveSet", items,
        )
        ifcopenshell.api.geometry.assign_representation(model, product=annotation, representation=representation)
        ifcopenshell.api.geometry.edit_object_placement(model, product=annotation, matrix=placement, is_si=True)
        for property_name, values in (("EPset_Annotation", {"Classes": classes}), (pset_name, properties)):
            pset = ifcopenshell.api.pset.add_pset(model, product=annotation, name=property_name)
            ifcopenshell.api.pset.edit_pset(model, pset=pset, properties=values)
        ifcopenshell.api.group.assign_group(model, group=self.group, products=[annotation])
        ifcopenshell.api.pset.edit_pset(model, pset=self._drawing_pset, properties={"HasAnnotation": True})
        return annotation

    def add_terrain(
        self, profile: Sequence[Point], *,
        earth_to_z: Callable[[float], Number] | None = None,
        hatch: str = "earth", hatch_depth: Number = 0.4,
        line_width: Number = 0.35,
        background: bool = False, opacity: Number = 1.0,
    ) -> ifcopenshell.entity_instance:
        """Draw terrain in an axis-aligned exterior elevation, without a 3D solid.

        Profile points are (horizontal position, height), in model metres.
        Horizontal positions are global Y when looking along X, otherwise X.
        With earth_to_z, heights may instead be metres above sea level; the
        callable converts them to model Z once, when adding the annotation.
        Points must be ordered horizontally. Repeated horizontal positions
        with different heights describe vertical steps in the terrain.
        The SVG/PDF masks the model below the profile and adds a hatch band
        hatch_depth metres deep. Annotations stay above it. line_width is in
        printed millimetres. Section drawings are unaffected unless opted in.
        Background profiles draw behind the model without masking it.
        ``opacity`` (0 to 1) controls the profile line and hatch.
        """
        if self.view != "elevation":
            raise ValueError("add_terrain requires an elevation drawing")
        if not isinstance(background, bool):
            raise TypeError("background must be a boolean")
        opacity = _number(opacity, "opacity")
        if not 0 <= opacity <= 1:
            raise ValueError("opacity must be between zero and one")
        if earth_to_z is not None and not callable(earth_to_z):
            raise TypeError("earth_to_z must be callable or None")
        if isinstance(profile, (str, bytes)):
            raise TypeError("profile must be a sequence of 2D points")
        supplied = tuple(_point(p, "profile point") for p in profile)
        if len(supplied) < 2:
            raise ValueError("profile must contain at least two points")
        differences = [b[0] - a[0] for a, b in zip(supplied, supplied[1:])]
        if not any(d != 0 for d in differences) or not (
            all(d >= 0 for d in differences) or all(d <= 0 for d in differences)
        ):
            raise ValueError("profile positions must be monotonic with a non-zero horizontal extent")
        if any(a == b for a, b in zip(supplied, supplied[1:])):
            raise ValueError("profile must not contain repeated identical points")
        points = tuple((x, _number(earth_to_z(z), "converted height") if earth_to_z else z)
                       for x, z in supplied)
        if hatch not in _drawing_pattern_ids():
            raise ValueError(f"unknown terrain hatch: {hatch!r}")
        hatch_depth = _number(hatch_depth, "hatch_depth")
        if hatch_depth < 0:
            raise ValueError("hatch_depth must be non-negative")
        line_width, _ = _drawing_line_width(line_width)
        placement = self._annotation_frame(points[0], "add_terrain")
        local_points = []
        for point in points:
            delta = self._annotation_frame(point, "add_terrain")[:3, 3] - placement[:3, 3]
            local_points.append((float(np.dot(delta, placement[:3, 0])),
                                 float(np.dot(delta, placement[:3, 1]))))
        model = self.house.model
        curve = model.createIfcIndexedPolyCurve(model.createIfcCartesianPointList2D(local_points), None, False)
        self._terrain_count += 1
        return self._add_primitive_annotation(
            f"{self.name} Terrain {self._terrain_count}", "LINEWORK", placement,
            [model.createIfcGeometricCurveSet([curve])], "drawing-terrain-source", "BBIM_DrawingTerrain",
            {"Profile": json.dumps(supplied), "ModelProfile": json.dumps(points),
             "Hatch": hatch, "HatchDepth": hatch_depth, "LineWidth": line_width,
             "Background": background, "Opacity": opacity},
        )

    def add_circle(
        self, center: Point, radius: Number, *,
        style: Literal["solid", "dashed"] = "solid", color: str = "black", name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw an unfilled native circle, using model metres and add_line() coordinates."""
        center = _point(center, "center")
        radius = _number(radius, "radius")
        if radius <= 0:
            raise ValueError("radius must be greater than zero")
        style = _enum(style, "style", {"SOLID", "DASHED"}).lower()
        style, color, classes = _drawing_line_appearance(style, color)
        circle_name = _name(name, "name") if name is not None else None
        placement = self._annotation_frame(center, "add_circle")
        model = self.house.model
        circle = ShapeBuilder(model).circle(radius=radius)
        self._circle_count += 1
        classes += f" drawing-circle-{self._circle_count}"
        return self._add_primitive_annotation(
            circle_name or f"{self.name} Circle {self._circle_count}", "LINEWORK", placement,
            [model.createIfcGeometricCurveSet([circle])], classes, "BBIM_DrawingCircle",
            {"Center": json.dumps(center), "Radius": radius, "Style": style, "Color": color},
        )

    def add_socket_symbol(
        self,
        point: Point,
        direction: Literal["up", "down", "left", "right"] = "up",
        *,
        branch_length: Number = 0.225,
        radius: Number = 0.1125,
        double: bool = False,
        color: str = "#008000",
        line_width: Number = 0.1,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Branch from a plan point to an open semicircular socket symbol.

        Directions refer to the rendered page, including mirrored exports.
        The semicircle opens in the branch direction, matching an upward U
        with a stem below it. Branch length and radius use model metres;
        line_width uses printed millimetres. With double=True a second,
        concentric semicircle (2/3 radius) marks a double socket. The symbol
        is drawing-only.
        """
        self._require_plan_view("add_socket_symbol")
        point = _point(point, "point")
        direction = _enum(direction, "direction", {"UP", "DOWN", "LEFT", "RIGHT"}).lower()
        branch_length = _number(branch_length, "branch_length")
        radius = _number(radius, "radius")
        if branch_length <= 0 or radius <= 0:
            raise ValueError("branch_length and radius must be greater than zero")
        if not isinstance(double, bool):
            raise TypeError("double must be a boolean")
        _, color, classes = _drawing_line_appearance("solid", color)
        line_width, width_class = _drawing_line_width(line_width)
        symbol_name = _name(name, "name") if name is not None else None
        placement = self._annotation_frame(point, "add_socket_symbol")
        along = np.array({"up": (0, 1), "down": (0, -1),
                          "left": (-1, 0), "right": (1, 0)}[direction])
        across = np.array((along[1], -along[0]))
        # As with floor-change arrows, compensate local X for export mirroring.
        screen_x_sign = -1 if self.house.mirror_x else 1
        paths = _socket_symbol_paths(branch_length, radius, double)
        model = self.house.model
        curves = []
        for path in paths:
            local_points = []
            for x, y in path:
                local = across * x + along * y
                local_points.append((float(local[0] * screen_x_sign), float(local[1])))
            curves.append(model.createIfcIndexedPolyCurve(
                model.createIfcCartesianPointList2D(local_points), None, False,
            ))
        self._socket_symbol_count += 1
        return self._add_primitive_annotation(
            symbol_name or f"{self.name} {'Double Socket' if double else 'Socket'} Symbol {self._socket_symbol_count}",
            "LINEWORK", placement, [model.createIfcGeometricCurveSet(curves)],
            f"{classes} {width_class} socket-symbol", "BBIM_SocketSymbol",
            {"Point": json.dumps(point), "Direction": direction, "BranchLength": branch_length,
             "Radius": radius, "Double": double, "Color": color, "LineWidth": line_width},
        )

    def add_switch_symbol(
        self,
        point: Point,
        direction: Literal["up", "down", "left", "right"] = "up",
        *,
        branch_length: Number = 0.225,
        radius: Number = 0.075,
        color: str = "#008000",
        line_width: Number = 0.1,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Branch from a plan point to a small circle with a tilted switch lever.

        Directions refer to the page even when model X is mirrored, like
        add_socket_symbol(). The entire symbol rotates with the branch.
        Lengths use model metres and line_width uses printed millimetres.
        """
        self._require_plan_view("add_switch_symbol")
        point = _point(point, "point")
        direction = _enum(direction, "direction", {"UP", "DOWN", "LEFT", "RIGHT"}).lower()
        branch_length = _number(branch_length, "branch_length")
        radius = _number(radius, "radius")
        if branch_length <= 0 or radius <= 0:
            raise ValueError("branch_length and radius must be greater than zero")
        _, color, classes = _drawing_line_appearance("solid", color)
        line_width, width_class = _drawing_line_width(line_width)
        symbol_name = _name(name, "name") if name is not None else None
        placement = self._annotation_frame(point, "add_switch_symbol")
        along = np.array({"up": (0, 1), "down": (0, -1),
                          "left": (-1, 0), "right": (1, 0)}[direction])
        across = np.array((along[1], -along[0]))
        screen_x_sign = -1 if self.house.mirror_x else 1
        model = self.house.model
        curves = []
        for path in _switch_symbol_paths(branch_length, radius):
            local_points = []
            for x, y in path:
                local = across * x + along * y
                local_points.append((float(local[0] * screen_x_sign), float(local[1])))
            curves.append(model.createIfcIndexedPolyCurve(
                model.createIfcCartesianPointList2D(local_points), None, False,
            ))
        self._switch_symbol_count += 1
        return self._add_primitive_annotation(
            symbol_name or f"{self.name} Switch Symbol {self._switch_symbol_count}",
            "LINEWORK", placement, [model.createIfcGeometricCurveSet(curves)],
            f"{classes} {width_class} switch-symbol", "BBIM_SwitchSymbol",
            {"Point": json.dumps(point), "Direction": direction, "BranchLength": branch_length,
             "Radius": radius, "Color": color, "LineWidth": line_width},
        )

    def add_light_symbol(
        self,
        center: Point,
        *,
        radius: Number = 0.15,
        color: str = "blue",
        line_width: Number = 0.1,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw a blue circle with an inscribed diagonal X (světlo) in a plan.

        The center and radius use model metres; line_width uses printed mm.
        This drawing-only symbol has no physical 3D geometry or branch stem.
        """
        self._require_plan_view("add_light_symbol")
        center = _point(center, "center")
        radius = _number(radius, "radius")
        if radius <= 0:
            raise ValueError("radius must be greater than zero")
        _, color, classes = _drawing_line_appearance("solid", color)
        line_width, width_class = _drawing_line_width(line_width)
        symbol_name = _name(name, "name") if name is not None else None
        placement = self._annotation_frame(center, "add_light_symbol")
        model = self.house.model
        curves = [model.createIfcIndexedPolyCurve(model.createIfcCartesianPointList2D(path), None, False)
                  for path in _light_symbol_paths(radius)]
        self._light_symbol_count += 1
        return self._add_primitive_annotation(
            symbol_name or f"{self.name} Light Symbol {self._light_symbol_count}",
            "LINEWORK", placement, [model.createIfcGeometricCurveSet(curves)],
            f"{classes} {width_class} light-symbol", "BBIM_LightSymbol",
            {"Center": json.dumps(center), "Radius": radius, "Color": color, "LineWidth": line_width},
        )

    def add_ventilation_symbol(
        self,
        center: Point,
        flow: Literal["supply", "extract"] = "supply",
        *,
        radius: Number = .21,
        color: str | None = None,
        line_width: Number = .20,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw the ventilation legend's dot and four arrows at a plan point.

        Supply arrows point out in blue; extraction arrows point in in red.
        Radius is the overall symbol radius in metres. Geometry is native
        drawing annotation only; the return value contains the arrow stems.
        """
        self._require_plan_view("add_ventilation_symbol")
        center = _point(center, "center")
        flow = _enum(flow, "flow", {"SUPPLY", "EXTRACT"}).lower()
        radius = _number(radius, "radius")
        if radius <= 0:
            raise ValueError("radius must be greater than zero")
        _, color, classes = _drawing_line_appearance(
            "solid", color if color is not None else "blue" if flow == "supply" else "red",
        )
        line_width, width_class = _drawing_line_width(line_width)
        symbol_name = _name(name, "name") if name is not None else None
        placement = self._annotation_frame(center, "add_ventilation_symbol")
        model = self.house.model
        fills, stems = [], []
        for path in _ventilation_symbol_paths(flow == "extract"):
            points = [(float(x*radius/.21), float(y*radius/.21)) for x, y in path]
            curve = model.createIfcIndexedPolyCurve(model.createIfcCartesianPointList2D(points), None, False)
            if path[0] == path[-1]:
                fills.append(model.createIfcAnnotationFillArea(curve, None))
            else:
                stems.append(curve)
        self._ventilation_symbol_count += 1
        symbol_name = symbol_name or f"{self.name} Ventilation Symbol {self._ventilation_symbol_count}"
        properties = {"Center": json.dumps(center), "Flow": flow, "Radius": radius,
                      "Color": color, "LineWidth": line_width}
        self._add_primitive_annotation(
            f"{symbol_name} Filled Parts", "FILLAREA", placement, fills,
            f"{classes} ventilation-symbol-fill drawing-foreground", "BBIM_VentilationSymbolFill", properties,
        )
        return self._add_primitive_annotation(
            symbol_name, "LINEWORK", placement, [model.createIfcGeometricCurveSet(stems)],
            f"{classes} {width_class} drawing-foreground", "BBIM_VentilationSymbol", properties,
        )

    def add_drainage_stack(
        self,
        center: Point,
        *,
        diameter: Number = 0.11,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Mark a drainage stack in this plan with a half-white/orange circle.

        Centre coordinates and diameter are in model metres. The diagonal
        split matches the chimney flue symbol, but there is no surrounding
        box. This is a drawing-only annotation, not a physical pipe or hole;
        call it in each desired floor plan with the same centre coordinates.
        Returns the circular outline, with BBIM_DrainageStack source data.
        """
        self._require_plan_view("add_drainage_stack")
        center = _point(center, "center")
        diameter = _number(diameter, "diameter")
        if diameter <= 0:
            raise ValueError("diameter must be greater than zero")
        symbol_name = _name(name, "name") if name is not None else None
        placement = self._annotation_frame(center, "add_drainage_stack")
        self._drainage_stack_count += 1
        symbol_name = symbol_name or f"{self.name} Drainage Stack {self._drainage_stack_count}"
        model = self.house.model
        radius = diameter / 2

        # Both halves have an explicit fill: the white half must also hide
        # any wall hatch or other model linework underneath the symbol.
        for start_angle, part in ((45, "orange"), (225, "white")):
            points = [
                (
                    radius * cos(radians(start_angle + index * 180 / 32)),
                    radius * sin(radians(start_angle + index * 180 / 32)),
                )
                for index in range(33)
            ]
            points.append(points[0])
            curve = model.createIfcIndexedPolyCurve(
                model.createIfcCartesianPointList2D(points), None, False,
            )
            self._add_primitive_annotation(
                f"{symbol_name} {part.title()} Fill", "FILLAREA", placement,
                [model.createIfcAnnotationFillArea(curve, None)],
                f"drainage-stack-fill drainage-stack-{part}", "BBIM_DrainageStackPart",
                {"Center": json.dumps(center), "Diameter": diameter, "Part": part},
            )

        outline = self.add_circle(center, radius, color="orange", name=symbol_name)
        pset = ifcopenshell.api.pset.add_pset(
            model, product=outline, name="BBIM_DrainageStack",
        )
        ifcopenshell.api.pset.edit_pset(
            model, pset=pset,
            properties={"Center": json.dumps(center), "Diameter": diameter},
        )
        diagonal = radius / 2**0.5
        divider = model.createIfcIndexedPolyCurve(
            model.createIfcCartesianPointList2D([
                (-diagonal, -diagonal), (diagonal, diagonal),
            ]), None, False,
        )
        _, _, classes = _drawing_line_appearance("solid", "orange")
        self._add_primitive_annotation(
            f"{symbol_name} Divider", "LINEWORK", placement,
            [model.createIfcGeometricCurveSet([divider])], classes,
            "BBIM_DrainageStackPart",
            {"Center": json.dumps(center), "Diameter": diameter, "Part": "divider"},
        )
        return outline

    def add_basin(
        self,
        x: Number,
        z: Number,
        *,
        width: Number = 0.60,
        height: Number = 0.20,
        outlet_length: Number = 0.10,
        color: str = "black",
        identifier: str | None = None,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw a schematic washbasin: rounded bowl, rim and drain stub.

        X is the horizontal centre and Z the bowl bottom, not the end of
        the drain stub. All dimensions are model metres. In a plan-based
        schematic such as kanal, Z is the diagram's vertical (Y) coordinate;
        axis-aligned elevations use their usual horizontal/height coordinates.
        The bowl is a lower half-ellipse (a semicircle if height=width/2).
        A centred identifier (default "Umyvadlo") is drawn above the rim.
        This drawing-only icon adds no physical sanitary fixture.
        """
        return self._add_sanitary_symbol(
            "basin", x, z, width=width, height=height,
            outlet_length=outlet_length, color=color, identifier=identifier, name=name,
        )

    def add_sink(
        self,
        x: Number,
        z: Number,
        *,
        width: Number = 0.60,
        height: Number = 0.20,
        outlet_length: Number = 0.10,
        color: str = "black",
        identifier: str | None = None,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw a rectangular schematic kitchen sink, using add_basin() coordinates.

        X is the bowl centre, Z its bottom; the outlet extends below Z.
        Width, bowl height and outlet length are in model metres. Set
        outlet_length=0 to omit the stub. The identifier defaults to "Dřez".
        No physical 3D fixture is added.
        """
        return self._add_sanitary_symbol(
            "sink", x, z, width=width, height=height,
            outlet_length=outlet_length, color=color, identifier=identifier, name=name,
        )

    def add_toilet(
        self,
        x: Number,
        z: Number,
        *,
        width: Number = 0.40,
        height: Number = 0.20,
        rim_thickness: Number = 0.025,
        outlet_length: Number = 0,
        color: str = "black",
        identifier: str | None = None,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw a schematic WC bowl with two horizontal lines at the top.

        Coordinates match add_basin(): X is the horizontal centre and Z the
        bowl bottom, in metres. The rounded bowl is a semicircle with the
        default dimensions; the narrow closed rim extends rim_thickness above
        the bowl's height. No drain stub is drawn unless outlet_length>0.
        A centred identifier (default "WC") is drawn above the rim. Drainage
        pipes remain separate annotations. This does not add a 3D toilet.
        """
        return self._add_sanitary_symbol(
            "toilet", x, z, width=width, height=height,
            rim_thickness=rim_thickness, outlet_length=outlet_length,
            color=color, identifier=identifier, name=name,
        )

    def add_washing_machine_connection(
        self,
        x: Number,
        z: Number,
        *,
        width: Number = 0.16,
        height: Number = 0.24,
        color: str = "black",
        identifier: str | None = None,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw a washing-machine wall waste connector, not the appliance.

        X is the horizontal centre and Z the connector box's bottom, in
        metres, using the same diagram coordinates as add_basin(). The symbol
        is a small upright rectangle with an inset circular socket, centred
        at Z + 2*height/3. Its identifier defaults to "Pračka". Pipes are drawn
        separately; no outlet stub or physical 3D plumbing is added.
        """
        return self._add_sanitary_symbol(
            "washing_machine_connection", x, z, width=width, height=height,
            outlet_length=0, color=color, identifier=identifier, name=name,
        )

    def add_roof_vent(
        self,
        x: Number,
        z: Number,
        *,
        width: Number = 0.40,
        height: Number = 0.20,
        color: str = "black",
        identifier: str | None = None,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw an upward-pointing roof-vent triangle labelled "Odvětrání".

        X is the horizontal centre and Z the triangle's bottom edge, in
        metres, using the same diagram coordinates as add_basin(). Connect
        the vent pipe separately at (x, z). This is an unfilled drawing-only
        symbol, not physical roof-vent geometry.
        """
        return self._add_sanitary_symbol(
            "roof_vent", x, z, width=width, height=height,
            outlet_length=0, color=color, identifier=identifier, name=name,
        )

    def add_shower(
        self,
        x: Number,
        z: Number,
        *,
        width: Number = 0.90,
        height: Number = 0.30,
        color: str = "black",
        identifier: str | None = None,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw a rectangular shower-tray symbol anchored at its bottom left.

        Unlike the other sanitary icons, X is the left edge, not the centre.
        Z is the bottom edge; all dimensions are metres. Coordinate mapping
        is the same as add_basin(), including plan-based drainage schematics
        and axis-aligned elevations. This is unfilled drawing-only linework,
        with no extra rim, outlet or physical 3D fixture. The identifier
        defaults to "Sprcha" and is centred above the rectangle.
        """
        x, z = _number(x, "x"), _number(z, "z")
        width, height = _number(width, "width"), _number(height, "height")
        if width <= 0 or height <= 0:
            raise ValueError("width and height must be greater than zero")
        identifier, label_offset = self._sanitary_identifier_layout("shower", identifier)
        symbol = self.add_rectangle(
            (x, z), (x - width, z + height), color=color,
            name=name if name is not None else f"{self.name} Shower Symbol {self._sanitary_symbol_count + 1}",
        )
        self._sanitary_symbol_count += 1
        model = self.house.model
        pset = ifcopenshell.api.pset.add_pset(model, product=symbol, name="BBIM_SanitarySymbol")
        ifcopenshell.api.pset.edit_pset(
            model, pset=pset,
            properties={"Kind": "shower", "X": x, "BottomZ": z, "Width": width,
                        "Height": height, "PositionReference": "bottom-left", "OutletLength": 0,
                        "Identifier": identifier,
                        "Color": ifcopenshell.util.element.get_pset(symbol, "BBIM_DrawingRectangle", "Color")},
        )
        appearance = ifcopenshell.util.element.get_pset(symbol, "EPset_Annotation")
        ifcopenshell.api.pset.edit_pset(
            model, pset=model.by_id(appearance["id"]),
            properties={"Classes": f"{appearance['Classes']} sanitary-symbol sanitary-shower"},
        )
        self._add_sanitary_identifier(symbol, (x - width / 2, z + height + label_offset), identifier)
        return symbol

    def _sanitary_identifier_layout(self, kind, identifier) -> tuple[str, float]:
        """Resolve a type label and its fixed printed distance above the icon."""
        defaults = {"basin": "Umyvadlo", "sink": "Dřez", "toilet": "WC", "shower": "Sprcha",
                    "washing_machine_connection": "Pračka", "roof_vent": "Odvětrání"}
        identifier = defaults[kind] if identifier is None else _name(identifier, "identifier")
        scale_value = ifcopenshell.util.element.get_pset(self.element, "EPset_Drawing", "Scale")
        try:
            scale = float(Fraction(str(scale_value)))
            if not isfinite(scale) or scale <= 0:
                raise ValueError
        except (ValueError, ZeroDivisionError):
            raise ValueError("sanitary identifiers require a positive drawing scale") from None
        # The text centre is 3 printed mm above the actual top edge, leaving
        # clearance for the 2.5 mm lettering at any drawing scale.
        return identifier, 0.003 / scale

    def _add_sanitary_identifier(self, symbol, point, identifier) -> None:
        """Link a native, drawing-scoped text annotation to its sanitary icon."""
        properties = ifcopenshell.util.element.get_pset(symbol, "BBIM_SanitarySymbol")
        label = self.add_text(
            point, identifier, font_size=2.5, color=properties["Color"],
            name=f"{symbol.Name} Identifier",
        )
        model = self.house.model
        ifcopenshell.api.pset.edit_pset(
            model, pset=model.by_id(properties["id"]),
            properties={"IdentifierAnnotation": label.GlobalId},
        )
        pset = ifcopenshell.api.pset.add_pset(model, product=label, name="BBIM_SanitaryIdentifier")
        ifcopenshell.api.pset.edit_pset(
            model, pset=pset, properties={"Symbol": symbol.GlobalId, "Identifier": identifier},
        )

    def _add_sanitary_symbol(
        self, kind, x, z, *, width, height, outlet_length, color, name,
        rim_thickness=0, identifier=None,
    ) -> ifcopenshell.entity_instance:
        """Persist the common rim/bowl/outlet geometry as one native annotation."""
        x, z = _number(x, "x"), _number(z, "z")
        width, height = _number(width, "width"), _number(height, "height")
        outlet_length = _number(outlet_length, "outlet_length")
        if width <= 0 or height <= 0:
            raise ValueError("width and height must be greater than zero")
        if outlet_length < 0:
            raise ValueError("outlet_length must not be negative")
        if kind == "toilet":
            rim_thickness = _number(rim_thickness, "rim_thickness")
            if rim_thickness <= 0:
                raise ValueError("rim_thickness must be greater than zero")
        _, color, classes = _drawing_line_appearance("solid", color)
        symbol_name = _name(name, "name") if name is not None else None
        identifier, label_offset = self._sanitary_identifier_layout(kind, identifier)
        method = f"add_{kind}"
        placement = self._annotation_frame((x, z), method)
        half_width, rim_overhang = width / 2, width / 12
        if kind in {"basin", "toilet"}:
            bowl = [
                (-half_width * cos(index * pi / 32),
                 height * (1 - sin(index * pi / 32)))
                for index in range(33)
            ]
        else:
            bowl = [(-half_width, height), (-half_width, 0),
                    (half_width, 0), (half_width, height)]
        if kind == "roof_vent":
            paths = [[(-half_width, 0), (half_width, 0), (0, height), (-half_width, 0)]]
        elif kind == "washing_machine_connection":
            radius = min(width, height) / 6
            paths = [
                [(-half_width, 0), (half_width, 0), (half_width, height),
                 (-half_width, height), (-half_width, 0)],
                [(radius * cos(index * 2 * pi / 32),
                  2 * height / 3 + radius * sin(index * 2 * pi / 32))
                 for index in range(33)],
            ]
        elif kind == "toilet":
            paths = [bowl, [(-half_width, height),
                            (-half_width, height + rim_thickness),
                            (half_width, height + rim_thickness),
                            (half_width, height), (-half_width, height)]]
        else:
            paths = [bowl, [(-half_width - rim_overhang, height),
                            (half_width + rim_overhang, height)]]
        if outlet_length:
            paths.append([(0, 0), (0, -outlet_length)])
        model = self.house.model
        curves = []
        for path in paths:
            local_points = []
            for dx, dz in path:
                delta = self._annotation_frame((x + dx, z + dz), method)[:3, 3] - placement[:3, 3]
                local_points.append((float(np.dot(delta, placement[:3, 0])),
                                     float(np.dot(delta, placement[:3, 1]))))
            curves.append(model.createIfcIndexedPolyCurve(
                model.createIfcCartesianPointList2D(local_points), None, False,
            ))
        self._sanitary_symbol_count += 1
        properties = {
            "Kind": kind, "X": x, "BottomZ": z, "Width": width, "Height": height,
            "OutletLength": outlet_length, "Color": color, "Identifier": identifier,
        }
        if kind == "toilet":
            properties["RimThickness"] = rim_thickness
        symbol = self._add_primitive_annotation(
            symbol_name or f"{self.name} {kind.title()} Symbol {self._sanitary_symbol_count}",
            "LINEWORK", placement, [model.createIfcGeometricCurveSet(curves)],
            f"{classes} sanitary-symbol sanitary-{kind}", "BBIM_SanitarySymbol",
            properties,
        )
        self._add_sanitary_identifier(symbol, (x, z + height + rim_thickness + label_offset), identifier)
        return symbol

    def add_rectangle(
        self, start: Point, end: Point, *,
        style: Literal["solid", "dashed"] = "solid", color: str = "black", name: str | None = None,
        pattern: str | None = None,
        background: bool = False,
    ) -> ifcopenshell.entity_instance:
        """Draw opposite corners in add_line() coordinates, optionally hatch-filled.

        ``pattern`` is an ID from drawings/assets/patterns.svg, such as
        ``"stone-wall"``. Without a pattern the rectangle remains unfilled.
        ``background=True`` paints it behind model geometry and terrain.
        """
        start, end = _point(start, "start"), _point(end, "end")
        if abs(end[0] - start[0]) < 1e-9 or abs(end[1] - start[1]) < 1e-9:
            raise ValueError("rectangle width and height must be greater than zero")
        style = _enum(style, "style", {"SOLID", "DASHED"}).lower()
        style, color, classes = _drawing_line_appearance(style, color)
        rectangle_name = _name(name, "name") if name is not None else None
        if not isinstance(background, bool):
            raise TypeError("background must be a boolean")
        if background:
            classes += " drawing-background"
        if pattern is not None:
            if pattern not in _drawing_pattern_ids():
                raise ValueError(f"unknown rectangle pattern: {pattern!r}")
            classes += f" drawing-fill-pattern-{pattern}"
        x1, x2 = sorted((start[0], end[0]))
        y1, y2 = sorted((start[1], end[1]))
        placement = self._annotation_frame((x1, y1), "add_rectangle")
        corners = ((x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1))
        points = []
        for corner in corners:
            delta = self._annotation_frame(corner, "add_rectangle")[:3, 3] - placement[:3, 3]
            points.append((float(np.dot(delta, placement[:3, 0])), float(np.dot(delta, placement[:3, 1]))))
        model = self.house.model
        curve = model.createIfcIndexedPolyCurve(model.createIfcCartesianPointList2D(points), None, False)
        self._rectangle_count += 1
        return self._add_primitive_annotation(
            rectangle_name or f"{self.name} Rectangle {self._rectangle_count}",
            "FILLAREA" if pattern is not None else "LINEWORK", placement,
            [model.createIfcAnnotationFillArea(curve, None)] if pattern is not None
            else [model.createIfcGeometricCurveSet([curve])],
            classes, "BBIM_DrawingRectangle",
            {"Start": json.dumps(start), "End": json.dumps(end), "Style": style, "Color": color,
             "Pattern": pattern, "Background": background},
        )

    def add_polygon(
        self, outline: Sequence[Point], *, pattern: str | None = None,
        color: str = "black", name: str | None = None,
        background: bool = False,
        filled: bool = False,
    ) -> ifcopenshell.entity_instance:
        """Draw a closed polygon in add_line() coordinates, optionally hatched.

        ``pattern`` is an ID from drawings/assets/patterns.svg; ``color``
        controls the outline. The polygon is scoped to this drawing.
        ``background=True`` paints it behind model geometry and terrain.
        ``filled=True`` emits a native fill area without a hatch, suitable
        for a solid colour and opacity supplied by the drawing stylesheet.
        """
        points = tuple(_point(point, "outline point") for point in outline)
        if len(points) > 1 and points[0] == points[-1]:
            points = points[:-1]
        polygon = Polygon(points) if len(points) >= 3 else None
        if polygon is None or not polygon.is_valid or polygon.area <= 1e-9:
            raise ValueError("outline must be a simple polygon with non-zero area")
        _, color, classes = _drawing_line_appearance("solid", color)
        polygon_name = _name(name, "name") if name is not None else None
        if not isinstance(background, bool):
            raise TypeError("background must be a boolean")
        if not isinstance(filled, bool):
            raise TypeError("filled must be a boolean")
        if background:
            classes += " drawing-background"
        if pattern is not None:
            if pattern not in _drawing_pattern_ids():
                raise ValueError(f"unknown polygon pattern: {pattern!r}")
            classes += f" drawing-fill-pattern-{pattern}"
        placement = self._annotation_frame(points[0], "add_polygon")
        local_points = []
        for point in (*points, points[0]):
            delta = self._annotation_frame(point, "add_polygon")[:3, 3]-placement[:3, 3]
            local_points.append((float(np.dot(delta, placement[:3, 0])),
                                 float(np.dot(delta, placement[:3, 1]))))
        model = self.house.model
        curve = model.createIfcIndexedPolyCurve(model.createIfcCartesianPointList2D(local_points), None, False)
        self._polygon_count += 1
        return self._add_primitive_annotation(
            polygon_name or f"{self.name} Polygon {self._polygon_count}",
            "FILLAREA" if pattern is not None or filled else "LINEWORK", placement,
            [model.createIfcAnnotationFillArea(curve, None)] if pattern is not None or filled
            else [model.createIfcGeometricCurveSet([curve])],
            classes, "BBIM_DrawingPolygon",
            {"Outline": json.dumps(points), "Pattern": pattern, "Color": color, "Background": background,
             "Filled": filled},
        )

    def add_text(
        self, point: Point, text: str, *, font_size: Number = 3, color: str = "black",
        alignment: Literal["center", "left", "right"] = "center", name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add native text at model coordinates, with font_size in printed millimetres.

        Text is centred vertically; alignment controls horizontal alignment.
        The default center alignment places a label inside a circle/rectangle
        when given its centre. Native export keeps Czech text selectable.
        """
        point = _point(point, "point")
        text = _name(text, "text")
        font_size = _number(font_size, "font_size")
        if font_size <= 0:
            raise ValueError("font_size must be greater than zero")
        _, color, _ = _drawing_line_appearance("solid", color)
        alignment = _enum(alignment, "alignment", {"CENTER", "LEFT", "RIGHT"}).lower()
        text_name = _name(name, "name") if name is not None else None
        placement = self._annotation_frame(point, "add_text")
        model = self.house.model
        literal = model.createIfcTextLiteralWithExtent(
            text, model.createIfcAxis2Placement3D(model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
            model.createIfcDirection((0.0, 0.0, 1.0)), model.createIfcDirection((1.0, 0.0, 0.0))),
            "RIGHT", model.createIfcPlanarExtent(1.0, 1.0),
            "center" if alignment == "center" else f"middle-{alignment}",
        )
        size_token = f"{font_size:.12g}".replace(".", "p").replace("+", "")
        classes = f"drawing-text drawing-text-size-{size_token} drawing-text-color-{color[1:]}"
        self._text_count += 1
        return self._add_primitive_annotation(
            text_name or f"{self.name} Text {self._text_count}", "TEXT", placement, [literal], classes,
            "BBIM_DrawingText", {"Point": json.dumps(point), "Text": text, "FontSize": font_size,
                                 "Color": color, "Alignment": alignment},
        )

    def add_floor_corner_labels(
        self, storey: Storey, *, extra_floors: Sequence[FloorLayer] = (), show: bool = True,
        font_size: Number = 1.8, color: str = "#b00060",
    ) -> dict[str, Point]:
        """Mark every room-floor outline vertex as ``room_id.number``.

        Uses all FLOOR layers created in the storey, their optional room_id
        (falling back to their names), and one-based outline order. Optional
        extra_floors adds selected room floors from other storeys in this
        house without including their physical geometry in the drawing. Returns
        unmirrored model XY coordinates even when show=False, so wire routes
        can keep using the same IDs after the temporary guides are hidden.
        Labels use small circles/leaders, avoid one another where possible,
        and render above model geometry. No physical 3D elements are added.
        """
        self._require_plan_view("add_floor_corner_labels")
        if not isinstance(storey, Storey) or storey.house is not self.house:
            raise ValueError("storey must belong to this house")
        if isinstance(extra_floors, (str, bytes)):
            raise TypeError("extra_floors must be a sequence of FloorLayer objects")
        try:
            extra_floors = tuple(extra_floors)
        except TypeError as error:
            raise TypeError("extra_floors must be a sequence of FloorLayer objects") from error
        for floor in extra_floors:
            if not isinstance(floor, FloorLayer):
                raise TypeError("extra_floors must contain FloorLayer objects")
            if floor.storey.house is not self.house:
                raise ValueError("extra_floors must belong to this house")
        if not isinstance(show, bool):
            raise TypeError("show must be a boolean")
        font_size = _number(font_size, "font_size")
        if font_size <= 0:
            raise ValueError("font_size must be greater than zero")
        _, color, _ = _drawing_line_appearance("solid", color)
        entries = [(f"{floor.room_id or floor.Name}.{number}", point, floor, number)
                   for floor in (*storey.floor_layers, *extra_floors) if floor.PredefinedType == "FLOOR"
                   for number, point in enumerate(floor.outline, start=1)]
        points = {identifier: point for identifier, point, _, _ in entries}
        if len(points) != len(entries):
            raise ValueError("floor corner IDs must be unique; assign distinct room_id values")
        if not show:
            return points
        scale = float(Fraction(str(ifcopenshell.util.element.get_pset(self.element, "EPset_Drawing", "Scale"))))
        text_height = font_size / (1000 * scale)
        gap = 0.001 / scale
        occupied = []
        model = self.house.model
        for identifier, (x, y), floor, number in entries:
            polygon = Polygon(floor.outline)
            inside = polygon.representative_point()
            sx, sy = (1 if inside.x >= x else -1), (1 if inside.y >= y else -1)
            width, height = len(identifier) * text_height * 0.6, text_height * 1.35
            candidates = []
            for extra in (0, 2 * gap, 4 * gap, 7 * gap, 10 * gap):
                for dx, dy in ((sx, sy), (-sx, sy), (sx, -sy), (-sx, -sy)):
                    cx, cy = x + dx * (width / 2 + gap + extra), y + dy * (height / 2 + gap + extra)
                    bounds = Polygon(((cx-width/2, cy-height/2), (cx+width/2, cy-height/2),
                                      (cx+width/2, cy+height/2), (cx-width/2, cy+height/2)))
                    score = (sum(bounds.intersects(other) for other in occupied),
                             not polygon.covers(bounds), (cx-x)**2 + (cy-y)**2)
                    candidates.append((score, (cx, cy), bounds))
            _, label_point, bounds = min(candidates, key=lambda candidate: candidate[0])
            occupied.append(bounds.buffer(gap / 2))
            dx, dy = label_point[0] - x, label_point[1] - y
            fraction = min(width / (2 * abs(dx)), height / (2 * abs(dy)))
            leader_end = (label_point[0] - fraction * dx, label_point[1] - fraction * dy)
            leader = self.add_line((x, y), leader_end, color=color, line_width=0.07,
                                   name=f"{self.name} corner {identifier} Leader")
            marker = self.add_circle((x, y), radius=0.0003 / scale, color=color,
                                     name=f"{self.name} corner {identifier} Point")
            label = self.add_text(label_point, identifier, font_size=font_size, color=color,
                                  name=f"{self.name} corner {identifier}")
            for annotation in (leader, marker, label):
                properties = ifcopenshell.util.element.get_pset(annotation, "EPset_Annotation")
                ifcopenshell.api.pset.edit_pset(
                    model, pset=model.by_id(properties["id"]),
                    properties={"Classes": properties["Classes"] + " floor-corner-guide"},
                )
            pset = ifcopenshell.api.pset.add_pset(model, product=label, name="BBIM_FloorCorner")
            ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={
                "Floor": floor.GlobalId, "RoomIdentifier": floor.room_id or floor.Name,
                "CornerIndex": number, "Point": json.dumps((x, y)), "Identifier": identifier,
            })
        return points

    def add_line(
        self,
        start: Point,
        end: Point,
        *,
        style: Literal["solid", "dashed", "dash-dot", "dashed-arrows"] = "solid",
        color: str = "black",
        line_width: Number = 0.1,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add drawing-only native linework between two 2D model coordinates.

        Coordinates are metres: (x,y) in plans, (y,z) when looking along X,
        and (x,z) when looking along Y. Colors accept names or #RGB/#RRGGBB.
        line_width is the printed stroke width in millimetres (default 0.1),
        independent of drawing scale. Line legends reuse the same thickness.
        dashed-arrows alternates plain dashes and open arrows towards end,
        using the same paper-sized vector pattern as the legend samples.
        """
        start, end = _point(start, "start"), _point(end, "end")
        if hypot(end[0] - start[0], end[1] - start[1]) < 1e-9:
            raise ValueError("line start and end must be different")
        style, color, classes = _drawing_line_appearance(style, color)
        line_width, width_class = _drawing_line_width(line_width)
        classes += f" {width_class}"
        line_name = _name(name, "name") if name is not None else None
        placement = self._annotation_frame(start, "add_line")
        delta = self._annotation_frame(end, "add_line")[:3, 3] - placement[:3, 3]
        local_end = (float(np.dot(delta, placement[:3, 0])), float(np.dot(delta, placement[:3, 1])))
        segments = None
        if style == "dashed-arrows":
            scale_value = ifcopenshell.util.element.get_pset(self.element, "EPset_Drawing", "Scale")
            try:
                scale = float(Fraction(str(scale_value)))
                if not isfinite(scale) or scale <= 0:
                    raise ValueError
            except (ValueError, ZeroDivisionError):
                raise ValueError("dashed-arrows requires a positive drawing scale") from None
            segments = _dashed_arrow_segments((0, 0), local_end, units_per_mm=0.001 / scale)
        self._line_count += 1
        model = self.house.model
        line = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcAnnotation", name=line_name or f"{self.name} Line {self._line_count}",
            predefined_type="LINEWORK",
        )
        if segments is None:
            representation = ifcopenshell.api.geometry.add_axis_representation(
                model, context=self.house._annotation_context, axis=[(0.0, 0.0), local_end],
            )
        else:
            curves = [model.createIfcIndexedPolyCurve(model.createIfcCartesianPointList2D(points), None, False)
                      for points in segments]
            representation = model.createIfcShapeRepresentation(
                self.house._annotation_context, "Annotation", "GeometricCurveSet",
                [model.createIfcGeometricCurveSet(curves)],
            )
        ifcopenshell.api.geometry.assign_representation(model, product=line, representation=representation)
        ifcopenshell.api.geometry.edit_object_placement(model, product=line, matrix=placement, is_si=True)
        for pset_name, properties in (
            ("EPset_Annotation", {"Classes": classes}),
            ("BBIM_DrawingLine", {"Start": json.dumps(start), "End": json.dumps(end), "Style": style,
                                  "Color": color, "LineWidth": line_width}),
        ):
            pset = ifcopenshell.api.pset.add_pset(model, product=line, name=pset_name)
            ifcopenshell.api.pset.edit_pset(model, pset=pset, properties=properties)
        ifcopenshell.api.group.assign_group(model, group=self.group, products=[line])
        ifcopenshell.api.pset.edit_pset(model, pset=self._drawing_pset, properties={"HasAnnotation": True})
        return line

    def add_poly_line(
        self,
        points: Sequence[Point],
        *,
        style: Literal["solid", "dashed", "dash-dot", "dashed-arrows"] = "solid",
        color: str = "black",
        line_width: Number = 0.1,
        arrow_end: bool = False,
        circle_start: bool = False,
        foreground: bool = False,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw a connected path through two or more 2D model points.

        Coordinates, styles and printed-mm line_width match add_line(). In
        kanal, points are (x,z). The path is unfilled; repeat the first point
        at the end to close it. Consecutive duplicate points are rejected.
        dashed-arrows follows the supplied point order and restarts its
        pattern at each corner. arrow_end adds one open arrowhead at the last
        point, directed along the last segment (2 mm long, 1.5 mm wide on paper).
        circle_start adds an unfilled circle of 0.5 mm paper radius at the first
        point. Both default to False, follow export mirroring, and use the line's
        color and width but remain solid even for dashed routes. Returns the
        route LINEWORK annotation, suitable for add_line_legend(); endpoint
        symbols use one companion annotation in the same drawing, with no
        physical 3D geometry. foreground=True keeps the path and its endpoint
        symbols above model fills and opening masks in the rendered drawing.
        """
        if isinstance(points, (str, bytes)):
            raise TypeError("points must be a sequence of 2D points")
        try:
            supplied = list(points)
        except TypeError as error:
            raise TypeError("points must be a sequence of 2D points") from error
        if len(supplied) < 2:
            raise ValueError("points must contain at least two points")
        points = tuple(_point(point, f"point {index}") for index, point in enumerate(supplied, start=1))
        if any(hypot(b[0] - a[0], b[1] - a[1]) < 1e-9 for a, b in zip(points, points[1:])):
            raise ValueError("consecutive points must be different")
        if not isinstance(arrow_end, bool) or not isinstance(circle_start, bool):
            raise TypeError("arrow_end and circle_start must be booleans")
        if not isinstance(foreground, bool):
            raise TypeError("foreground must be a boolean")
        style, color, classes = _drawing_line_appearance(style, color)
        line_width, width_class = _drawing_line_width(line_width)
        classes += f" {width_class}"
        line_name = _name(name, "name") if name is not None else None
        placement = self._annotation_frame(points[0], "add_poly_line")
        local_points = []
        for point in points:
            delta = self._annotation_frame(point, "add_poly_line")[:3, 3] - placement[:3, 3]
            local_points.append((float(np.dot(delta, placement[:3, 0])),
                                 float(np.dot(delta, placement[:3, 1]))))
        paths = [local_points]
        if style == "dashed-arrows" or arrow_end or circle_start:
            scale_value = ifcopenshell.util.element.get_pset(self.element, "EPset_Drawing", "Scale")
            try:
                scale = float(Fraction(str(scale_value)))
                if not isfinite(scale) or scale <= 0:
                    raise ValueError
            except (ValueError, ZeroDivisionError):
                raise ValueError("polyline symbols and dashed-arrows require a positive drawing scale") from None
            units_per_mm = 0.001 / scale
        if style == "dashed-arrows":
            paths = [path for start, end in zip(local_points, local_points[1:])
                     for path in _dashed_arrow_segments(start, end, units_per_mm=units_per_mm)]
        symbols = []
        if arrow_end:
            tip, previous = np.array(local_points[-1]), np.array(local_points[-2])
            tangent = (tip - previous) / np.linalg.norm(tip - previous)
            normal = np.array((-tangent[1], tangent[0]))
            base = tip - tangent * 2 * units_per_mm
            symbols.append([base + normal * .75 * units_per_mm, tip,
                            base - normal * .75 * units_per_mm])
        if circle_start:
            centre = np.array(local_points[0])
            circle = [centre + .5 * units_per_mm * np.array((cos(i * 2 * pi / 32), sin(i * 2 * pi / 32)))
                      for i in range(32)]
            symbols.append([*circle, circle[0]])
        model = self.house.model
        curves = [model.createIfcIndexedPolyCurve(model.createIfcCartesianPointList2D(path), None, False)
                  for path in paths]
        self._poly_line_count += 1
        if foreground:
            classes += " drawing-foreground"
        line = self._add_primitive_annotation(
            line_name or f"{self.name} Poly Line {self._poly_line_count}",
            "LINEWORK", placement, [model.createIfcGeometricCurveSet(curves)], classes,
            "BBIM_DrawingPolyLine", {"Points": json.dumps(points), "Style": style,
                                     "Color": color, "LineWidth": line_width,
                                     "ArrowEnd": arrow_end, "CircleStart": circle_start,
                                     "Foreground": foreground},
        )
        if symbols:
            symbol_curves = [model.createIfcIndexedPolyCurve(model.createIfcCartesianPointList2D(
                                 [(float(x), float(y)) for x, y in path]), None, False)
                             for path in symbols]
            _, _, solid_classes = _drawing_line_appearance("solid", color)
            if foreground:
                solid_classes += " drawing-foreground"
            self._add_primitive_annotation(
                f"{line.Name} Endpoint Symbols", "LINEWORK", placement,
                [model.createIfcGeometricCurveSet(symbol_curves)],
                f"{solid_classes} {width_class} poly-line-endpoint-symbols", "BBIM_DrawingPolyLineSymbols",
                {"Polyline": line.GlobalId, "ArrowEnd": arrow_end, "CircleStart": circle_start,
                 "ArrowLengthMM": 2., "CircleRadiusMM": .5},
            )
        return line

    def add_angle(
        self,
        vertex: Point,
        start: Point,
        end: Point,
        *,
        radius: Number = 0.65,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Dimension the smaller angle between two rays from ``vertex``.

        Points use world (x, y) in plans, (y, z) in elevations looking along
        X, or (x, z) when looking along Y, like add_dimension(). The supplied
        start/end distances only define ray directions; ``radius`` controls
        the arc size in metres. Bonsai measures and labels the native ANGLE
        annotation in degrees. Thin reference lines extend 100 mm beyond the
        arc. Collinear rays are rejected. All annotations belong only to this
        drawing, and export mirroring preserves their measured angle.
        """
        vertex = _point(vertex, "vertex")
        start = _point(start, "start")
        end = _point(end, "end")
        radius = _number(radius, "radius")
        if radius <= 0:
            raise ValueError("radius must be greater than zero")
        start_delta = np.array(start) - vertex
        end_delta = np.array(end) - vertex
        start_length = hypot(*start_delta)
        end_length = hypot(*end_delta)
        if start_length == 0 or end_length == 0:
            raise ValueError("angle ray endpoints must differ from the vertex")
        start_direction = start_delta / start_length
        end_direction = end_delta / end_length
        cross = start_direction[0] * end_direction[1] - start_direction[1] * end_direction[0]
        if abs(cross) < 1e-9:
            raise ValueError("angle must be strictly between 0 and 180 degrees")
        angle_degrees = degrees(atan2(abs(cross), float(np.dot(start_direction, end_direction))))
        angle_name = _name(name, "name") if name is not None else None
        if self.view == "plan":
            annotation_z = max((s.elevation for s in self.storeys if s.elevation <= self.z), default=0.0)

            def to_world(point):
                return np.array((*point, annotation_z), dtype=float)
        elif isclose(abs(self.direction[0]), 1.0, abs_tol=1e-9):
            def to_world(point):
                return np.array((self.x, *point), dtype=float)
        elif isclose(abs(self.direction[1]), 1.0, abs_tol=1e-9):
            def to_world(point):
                return np.array((point[0], self.y, point[1]), dtype=float)
        else:
            raise ValueError("add_angle requires an axis-aligned elevation direction")

        placement = ifcopenshell.util.placement.get_local_placement(self.element.ObjectPlacement).copy()
        centre = to_world(vertex)
        placement[:3, 3] = centre

        def ray_local(direction, length):
            delta = to_world(np.array(vertex) + direction * length) - centre
            return (float(np.dot(delta, placement[:3, 0])),
                    float(np.dot(delta, placement[:3, 1])))

        self._angle_count += 1
        angle_name = angle_name or f"{self.name} Angle {self._angle_count}"
        model = self.house.model
        angle = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcAnnotation", name=angle_name, predefined_type="ANGLE",
        )
        representation = ifcopenshell.api.geometry.add_axis_representation(
            model, context=self.house._annotation_context,
            axis=[ray_local(start_direction, radius), (0.0, 0.0), ray_local(end_direction, radius)],
        )
        ifcopenshell.api.geometry.assign_representation(model, product=angle, representation=representation)
        ifcopenshell.api.geometry.edit_object_placement(model, product=angle, matrix=placement, is_si=True)
        classes = ifcopenshell.api.pset.add_pset(model, product=angle, name="EPset_Annotation")
        ifcopenshell.api.pset.edit_pset(model, pset=classes, properties={"Classes": "angle-dimension"})
        properties = ifcopenshell.api.pset.add_pset(model, product=angle, name="BBIM_AngleDimension")
        ifcopenshell.api.pset.edit_pset(model, pset=properties, properties={
            "Vertex": json.dumps(vertex), "Start": json.dumps(start), "End": json.dumps(end),
            "Radius": radius, "AngleDegrees": angle_degrees,
        })

        references = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcAnnotation", name=f"{angle_name} Reference Lines", predefined_type="LINEWORK",
        )
        curves = [model.createIfcIndexedPolyCurve(
            model.createIfcCartesianPointList2D([(0.0, 0.0), ray_local(direction, radius + 0.1)]),
            None, False,
        ) for direction in (start_direction, end_direction)]
        reference_representation = model.createIfcShapeRepresentation(
            self.house._annotation_context, "Annotation", "GeometricCurveSet",
            [model.createIfcGeometricCurveSet(curves)],
        )
        ifcopenshell.api.geometry.assign_representation(
            model, product=references, representation=reference_representation)
        ifcopenshell.api.geometry.edit_object_placement(
            model, product=references, matrix=placement.copy(), is_si=True)
        reference_pset = ifcopenshell.api.pset.add_pset(model, product=references, name="EPset_Annotation")
        ifcopenshell.api.pset.edit_pset(
            model, pset=reference_pset, properties={"Classes": "angle-reference fine"})
        ifcopenshell.api.group.assign_group(model, group=self.group, products=[angle, references])
        drawing_properties = {"HasAnnotation": True}
        if ifcopenshell.util.element.get_pset(self.element, "EPset_Drawing", "AngleDecimalPlaces") is None:
            drawing_properties["AngleDecimalPlaces"] = 0
        ifcopenshell.api.pset.edit_pset(model, pset=self._drawing_pset, properties=drawing_properties)
        return angle

    def add_elevation_dimension(
        self, x0: Number, x1: Number, z0: Number, z1: Number, *,
        side: Literal["left", "right"] = "right",
        font_size: Number = 2, line_width: Number = 0.1,
        color: str = "black", name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Mark a level with a horizontal line, downward arrow and signed height.

        The line runs from (x0, z1) to (x1, z1); the arrow touches its midpoint.
        z0 is the reference datum, not a second line. The label above/right of
        the arrow shows z1-z0 in whole millimetres without grouping separators
        (+1500, -250 or ±0). Inputs remain metres, as with add_line(): horizontal
        world X when looking along Y, or world Y when looking along X.
        Requires an axis-aligned elevation. Reversed endpoints are supported.
        Arrow, shelf, text and stroke sizes use printed millimetres and remain
        upright under export mirroring. side="left" puts the shelf and label
        to the left on the page, with readable right-aligned text; the default
        "right" retains the right-facing shelf and left-aligned text. Returns the linework;
        both it and its native text label belong only to this drawing.
        """
        if self.view != "elevation":
            raise ValueError("add_elevation_dimension requires an elevation drawing")
        x0, x1, z0, z1 = (_number(value, key) for key, value in
                          (("x0", x0), ("x1", x1), ("z0", z0), ("z1", z1)))
        if abs(x1 - x0) < 1e-9:
            raise ValueError("x0 and x1 must be different")
        side = _enum(side, "side", {"LEFT", "RIGHT"}).lower()
        font_size = _number(font_size, "font_size")
        if font_size <= 0:
            raise ValueError("font_size must be greater than zero")
        _, color, classes = _drawing_line_appearance("solid", color)
        line_width, width_class = _drawing_line_width(line_width)
        dimension_name = _name(name, "name") if name is not None else None
        centre = ((x0 + x1) / 2, z1)
        placement = self._annotation_frame(centre, "add_elevation_dimension")
        scale_value = ifcopenshell.util.element.get_pset(self.element, "EPset_Drawing", "Scale")
        try:
            scale = float(Fraction(str(scale_value)))
            if not isfinite(scale) or scale <= 0:
                raise ValueError
        except (ValueError, ZeroDivisionError):
            raise ValueError("elevation dimensions require a positive drawing scale") from None
        units = 0.001 / scale
        value = round((z1 - z0) * 1000)
        label = "±0" if value == 0 else f"{value:+d}"
        # Native geometry is reflected locally during mirrored export, but
        # text and cameras are kept readable. Precompensate screen-side offsets.
        screen_sign = (-1 if side == "left" else 1) * (-1 if self.house.mirror_x else 1)
        shaft = 2.5 * units
        wing = 0.75 * units
        shelf = (font_size * 0.65 * len(label) + 1.5) * units
        baseline = []
        for point in ((x0, z1), (x1, z1)):
            delta = self._annotation_frame(point, "add_elevation_dimension")[:3, 3] - placement[:3, 3]
            baseline.append((float(np.dot(delta, placement[:3, 0])),
                             float(np.dot(delta, placement[:3, 1]))))
        paths = [baseline, [(0, 0), (0, shaft), (screen_sign * shelf, shaft)],
                 [(-wing, wing), (0, 0), (wing, wing)]]
        model = self.house.model
        curves = [model.createIfcIndexedPolyCurve(model.createIfcCartesianPointList2D(
                      [(float(x), float(y)) for x, y in path]), None, False)
                  for path in paths]
        self._elevation_dimension_count += 1
        dimension_name = dimension_name or f"{self.name} Elevation Dimension {self._elevation_dimension_count}"
        dimension = self._add_primitive_annotation(
            dimension_name, "LINEWORK", placement, [model.createIfcGeometricCurveSet(curves)],
            f"{classes} {width_class} elevation-dimension", "BBIM_ElevationDimension",
            {"X0": x0, "X1": x1, "Z0": z0, "Z1": z1, "Height": z1-z0,
             "Label": label, "FontSize": font_size, "LineWidth": line_width, "Color": color, "Side": side},
        )
        label_origin = (placement[:3, 3] + placement[:3, 0] * screen_sign * 0.7 * units
                        + placement[:3, 1] * (shaft + (font_size / 2 + 0.6) * units))
        horizontal_axis = 1 if abs(self.direction[0]) > 0.5 else 0
        text = self.add_text(
            (float(label_origin[horizontal_axis]), float(label_origin[2])), label,
            font_size=font_size, color=color, alignment="right" if side == "left" else "left",
            name=f"{dimension_name} Label",
        )
        properties = ifcopenshell.util.element.get_pset(text, "EPset_Annotation")
        ifcopenshell.api.pset.edit_pset(
            model, pset=model.by_id(properties["id"]),
            properties={"Classes": properties["Classes"] + " elevation-dimension"},
        )
        return dimension

    def add_dimension(
        self,
        start: Point,
        end: Point,
        *,
        offset: Number = 0,
        highlight: bool = False,
        center_label: bool = True,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add one linear dimension scoped only to this drawing.

        In a plan, ``start`` and ``end`` are world ``(x, y)``.  In an
        elevation looking along X they are world ``(y, z)``; looking along Y
        they are ``(x, z)``.  ``offset`` moves the dimension line to its left
        when positive and to its right when negative, looking from ``start``
        to ``end`` in that coordinate pair.  Coordinates and offset are
        metres; Bonsai displays the measured value in millimetres.  A non-zero
        offset adds extension lines from the measured points to 1 mm beyond
        the dimension line at 1:100.
        ``highlight=True`` adds a white background behind the dimension text
        to keep it readable over overlapping geometry.
        ``center_label=False`` retains Bonsai's placement beyond the endpoint
        for short dimensions, useful in chains with closely spaced labels.
        The caller's source location and original inputs are saved on the
        annotation for the dimension index produced by render().
        """
        start_x, start_y = _point(start, "start")
        end_x, end_y = _point(end, "end")
        offset = _number(offset, "offset")
        if not isinstance(highlight, bool):
            raise TypeError("highlight must be a boolean")
        if not isinstance(center_label, bool):
            raise TypeError("center_label must be a boolean")
        delta_x = end_x - start_x
        delta_y = end_y - start_y
        length = hypot(delta_x, delta_y)
        if length == 0:
            raise ValueError("dimension start and end must be different points")

        self._dimension_count += 1
        dimension_name = (
            _name(name, "name")
            if name is not None
            else f"{self.name} Dimension {self._dimension_count}"
        )
        normal_x = -delta_y / length
        normal_y = delta_x / length
        offset_x = normal_x * offset
        offset_y = normal_y * offset
        dimension_start = (start_x + offset_x, start_y + offset_y)
        dimension_end = (end_x + offset_x, end_y + offset_y)

        elevation_to_world = None
        dimension_start_point = None
        annotation_x = None
        annotation_y = None
        if self.view == "plan":
            selected_storeys_below = [
                storey for storey in self.storeys if storey.elevation <= self.z
            ]
            annotation_z = (
                max(
                    selected_storeys_below,
                    key=lambda storey: storey.elevation,
                ).elevation
                if selected_storeys_below
                else 0.0
            )
            placement = np.eye(4)
            placement[2, 3] = annotation_z
            dimension_axis = [dimension_start, dimension_end]
        else:
            direction_x, direction_y, _ = self.direction
            if isclose(abs(direction_x), 1.0, abs_tol=1e-9):
                def elevation_to_world(point: Point) -> np.ndarray:
                    return np.array((self.x, point[0], point[1]), dtype=float)
            elif isclose(abs(direction_y), 1.0, abs_tol=1e-9):
                def elevation_to_world(point: Point) -> np.ndarray:
                    return np.array((point[0], self.y, point[1]), dtype=float)
            else:
                raise ValueError(
                    "add_dimension requires an axis-aligned elevation direction"
                )

            dimension_start_point = elevation_to_world(dimension_start)
            dimension_end_point = elevation_to_world(dimension_end)
            annotation_x = (
                dimension_end_point - dimension_start_point
            ) / length
            annotation_normal = -np.array(self.direction, dtype=float)
            annotation_y = np.cross(annotation_normal, annotation_x)
            annotation_y /= np.linalg.norm(annotation_y)
            placement = np.eye(4)
            placement[:3, 0] = annotation_x
            placement[:3, 1] = annotation_y
            placement[:3, 2] = annotation_normal
            placement[:3, 3] = dimension_start_point
            dimension_axis = [(0.0, 0.0), (length, 0.0)]

        model = self.house.model
        dimension = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=dimension_name,
            predefined_type="DIMENSION",
        )
        dimension_representation = ifcopenshell.api.geometry.add_axis_representation(
            model,
            context=self.house._annotation_context,
            axis=dimension_axis,
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=dimension,
            representation=dimension_representation,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=dimension,
            matrix=placement,
            is_si=True,
        )

        dimension_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=dimension,
            name="BBIM_Dimension",
        )
        classes = []
        if highlight:
            classes.append("fill-bg")
        if not center_label:
            classes.append("dimension-label-outside")
        if classes:
            appearance = ifcopenshell.api.pset.add_pset(model, product=dimension, name="EPset_Annotation")
            ifcopenshell.api.pset.edit_pset(model, pset=appearance, properties={"Classes": " ".join(classes)})
        unit_choices = (
            "Feet and Inches - Fractional",
            "Feet - Decimal",
            "Inches - Fractional",
            "Inches - Decimal",
            "Meters",
            "Decimeters",
            "Centimeters",
            "Millimeters",
        )
        unit_enumeration = model.createIfcPropertyEnumeration(
            "CustomUnit",
            [model.createIfcText(unit) for unit in unit_choices],
            None,
        )
        custom_unit = model.createIfcPropertyEnumeratedValue(
            "CustomUnit",
            None,
            [model.createIfcText("Millimeters")],
            unit_enumeration,
        )
        dimension_pset.HasProperties = (
            *(dimension_pset.HasProperties or ()),
            custom_unit,
        )

        source_pset = ifcopenshell.api.pset.add_pset(
            model, product=dimension, name="BBIM_DimensionSource",
        )
        ifcopenshell.api.pset.edit_pset(model, pset=source_pset, properties={
            **capture_dimension_source(__file__),
            "Start": json.dumps((start_x, start_y)), "End": json.dumps((end_x, end_y)),
            "Offset": offset, "Length": length,
        })

        drawing_products = [dimension]
        if offset != 0:
            extension_direction = 1.0 if offset > 0 else -1.0
            # Model-space equivalent of 1 mm on this fixed 1:100 drawing.
            extension_length = 0.1
            beyond_x = normal_x * extension_direction * extension_length
            beyond_y = normal_y * extension_direction * extension_length
            extension_segments = (
                (
                    (start_x, start_y),
                    (
                        dimension_start[0] + beyond_x,
                        dimension_start[1] + beyond_y,
                    ),
                ),
                (
                    (end_x, end_y),
                    (
                        dimension_end[0] + beyond_x,
                        dimension_end[1] + beyond_y,
                    ),
                ),
            )
            if self.view == "elevation":
                assert elevation_to_world is not None
                assert dimension_start_point is not None
                assert annotation_x is not None
                assert annotation_y is not None

                def elevation_local(point: Point) -> Point:
                    relative = elevation_to_world(point) - dimension_start_point
                    return (
                        float(np.dot(relative, annotation_x)),
                        float(np.dot(relative, annotation_y)),
                    )

                extension_segments = tuple(
                    (elevation_local(start), elevation_local(end))
                    for start, end in extension_segments
                )
            extension_curves = []
            for measured_point, beyond_dimension_point in extension_segments:
                point_list = model.createIfcCartesianPointList2D(
                    [
                        measured_point,
                        beyond_dimension_point,
                    ]
                )
                extension_curves.append(
                    model.createIfcIndexedPolyCurve(point_list, None, False)
                )
            extension = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcAnnotation",
                name=f"{dimension_name} Extension Lines",
                predefined_type="LINEWORK",
            )
            extension_representation = model.createIfcShapeRepresentation(
                self.house._annotation_context,
                "Annotation",
                "GeometricCurveSet",
                [model.createIfcGeometricCurveSet(extension_curves)],
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=extension,
                representation=extension_representation,
            )
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=extension,
                matrix=placement.copy(),
                is_si=True,
            )
            extension_pset = ifcopenshell.api.pset.add_pset(
                model,
                product=extension,
                name="EPset_Annotation",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=extension_pset,
                properties={"Classes": "dimension-extension fine"},
            )
            drawing_products.append(extension)

        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=drawing_products,
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=self._drawing_pset,
            properties={"HasAnnotation": True},
        )
        return dimension

    def add_opening_dimension(
        self,
        opening: ifcopenshell.entity_instance,
        *,
        offset: Number = 0,
        finished_floor_height: Number | None = None,
        highlight: bool = False,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Dimension a wall opening: width above, clear height (sill) below.

        Accept a door, window, or unfilled wall opening created by Wall. The
        construction opening is measured, not the door leaf/frame. Heights
        and widths are displayed in millimetres; clear height is opening top
        minus bottom, and sill height is bottom minus finished floor.
        A negative sill is displayed as height above floor + depth below
        floor instead of clear height (sill).
        ``finished_floor_height`` is in metres above the host storey base,
        e.g. GROUND_FLOOR_THICKNESS. When omitted, all FLOOR layers in that
        storey must have a common top elevation. ``offset`` has the same
        signed, wall-start-to-end convention as add_dimension().
        ``highlight=True`` adds the same text background as add_dimension().
        """
        self._require_plan_view("add_opening_dimension")
        if not isinstance(opening, ifcopenshell.entity_instance) or not any(
            opening.is_a(kind) for kind in ("IfcDoor", "IfcWindow", "IfcOpeningElement")
        ):
            raise TypeError("opening must be an IfcDoor, IfcWindow, or IfcOpeningElement")
        if opening.file is not self.house.model:
            raise ValueError("opening must belong to this house")
        offset = _number(offset, "offset")
        annotation_name = _name(name, "name") if name is not None else None
        product = opening
        if opening.is_a("IfcDoor") or opening.is_a("IfcWindow"):
            fills = list(opening.FillsVoids or ())
            if len(fills) != 1:
                raise ValueError("door or window must fill exactly one opening")
            opening = fills[0].RelatingOpeningElement
        if opening.PredefinedType == "RECESS":
            raise ValueError("a wall recess cannot have an opening dimension")
        voids = list(opening.VoidsElements or ())
        if len(voids) != 1 or not voids[0].RelatingBuildingElement.is_a("IfcWall"):
            raise ValueError("opening must void exactly one wall")
        wall = next((wall for storey in self.house._storeys for wall in storey.walls
                     if wall.id() == voids[0].RelatingBuildingElement.id()), None)
        if wall is None:
            raise ValueError("opening must be created by Wall")
        if not self._includes_storey(wall.storey):
            raise ValueError("opening storey is not included in this drawing")
        wall_placement = ifcopenshell.util.placement.get_local_placement(wall.ObjectPlacement)
        opening_placement = ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)
        local = np.linalg.inv(wall_placement) @ opening_placement
        intervals = [interval for interval in wall._openings
                     if isclose(interval[0], float(local[0, 3]), abs_tol=1e-7)
                     and isclose(interval[2], float(local[2, 3]) + wall.start_height, abs_tol=1e-7)]
        if len(intervals) != 1:
            raise ValueError("could not resolve the opening dimensions on its wall")
        start, end, bottom, top = intervals[0]
        if finished_floor_height is None:
            levels = [floor.start_height + floor.thickness for floor in wall.storey.floor_layers
                      if ifcopenshell.util.element.get_predefined_type(floor) == "FLOOR"]
            if not levels or max(levels) - min(levels) > 1e-6:
                raise ValueError("specify finished_floor_height: storey has no common finished-floor level")
            finished_floor_height = levels[0]
        else:
            finished_floor_height = _number(finished_floor_height, "finished_floor_height")
        height, sill = top - bottom, bottom - finished_floor_height
        points = [wall_placement @ np.array((x, 0.0, 0.0, 1.0)) for x in (start, end)]
        dimension = self.add_dimension(
            tuple(points[0][:2]), tuple(points[1][:2]), offset=offset,
            highlight=highlight,
            name=annotation_name or f"{self.name} {product.Name or 'Opening'} Dimension",
        )
        # Bonsai natively renders Description below the dimension's measured
        # value, preserving its markers, readable orientation, and text size.
        if sill < 0:
            dimension.Description = (
                f"{round((top - finished_floor_height) * 1000)} + {round(-sill * 1000)}"
            )
        else:
            dimension.Description = f"{round(height * 1000)} ({round(sill * 1000)})"
        pset = ifcopenshell.api.pset.add_pset(
            self.house.model, product=dimension, name="BBIM_OpeningDimension")
        ifcopenshell.api.pset.edit_pset(self.house.model, pset=pset, properties={
            "Opening": opening.GlobalId, "Product": product.GlobalId,
            "Width": end - start, "Height": height, "SillHeight": sill,
            "FinishedFloorHeight": finished_floor_height,
        })
        return dimension

    def add_miako_beam_dimensions(
        self,
        slab: MiakoSlab,
        *,
        side: Literal["start", "end"] = "start",
        offset: Number = 0.35,
    ) -> tuple[ifcopenshell.entity_instance, ...]:
        """Dimension the centre distances between consecutive MIAKO beams.

        The dimension chain is perpendicular to the beams and is placed
        outside their ``start`` or ``end`` ends.  ``offset`` is the signed
        distance from that end in metres; a negative value moves the chain to
        the opposite side.  Beam centres are derived from the slab's actual
        ``structure`` sequence, so partial-width layouts are handled without
        separately specifying the spacings.
        """
        self._require_plan_view("add_miako_beam_dimensions")
        if not isinstance(slab, MiakoSlab):
            raise TypeError(
                "slab must be a MiakoSlab created by Storey.miako_slab"
            )
        if slab.file is not self.house.model:
            raise ValueError("slab must belong to this house")
        selected_side = _enum(side, "side", {"START", "END"}).lower()
        offset = _number(offset, "offset")

        endpoint_index = 0 if selected_side == "start" else 1
        centre_points = tuple(
            centreline[endpoint_index] for centreline in slab.beam_centerlines
        )
        if len(centre_points) < 2:
            return ()

        span_x = (slab.end[0] - slab.start[0]) / slab.length
        span_y = (slab.end[1] - slab.start[1]) / slab.length
        outward_x = -span_x if selected_side == "start" else span_x
        outward_y = -span_y if selected_side == "start" else span_y
        first_delta_x = centre_points[1][0] - centre_points[0][0]
        first_delta_y = centre_points[1][1] - centre_points[0][1]
        centre_distance = hypot(first_delta_x, first_delta_y)
        left_normal_x = -first_delta_y / centre_distance
        left_normal_y = first_delta_x / centre_distance
        signed_offset = (
            offset
            if left_normal_x * outward_x + left_normal_y * outward_y >= 0
            else -offset
        )

        return tuple(
            self.add_dimension(
                start,
                end,
                offset=signed_offset,
                name=f"{slab.Name} Beam Center Distance {index}",
            )
            for index, (start, end) in enumerate(
                zip(centre_points, centre_points[1:]),
                start=1,
            )
        )

    def add_room_annotation(
        self,
        position: Point,
        *,
        identifier: str,
        area: Number,
        window_area: Number | None = None,
        description: str | None = None,
        name: str | None = None,
        show_area: bool = True,
    ) -> ifcopenshell.entity_instance:
        """Add a manual room identifier and area label to this drawing.

        ``position`` is the global model XY coordinate at the centre of the
        separator line.  ``area`` is supplied in square metres and displayed
        with two decimal places and a square-metre suffix.  ``description`` is
        retained as metadata for :meth:`add_room_legend`, but is not displayed
        in the in-room annotation.  Supplying ``window_area`` adds it and its
        percentage of floor area to the room legend.  This helper does not
        create an ``IfcSpace`` or calculate area from room boundaries.
        ``show_area=False`` draws only the identifier at ``position`` while
        retaining the room's name and area for :meth:`add_room_legend`.
        """
        self._require_plan_view("add_room_annotation")
        if not isinstance(show_area, bool):
            raise TypeError("show_area must be a boolean")
        x, y = _point(position, "position")
        identifier = _name(identifier, "identifier")
        if any(
            room["identifier"] == identifier
            for room in self._room_annotations
        ):
            raise ValueError(f'room identifier is duplicated: "{identifier}"')
        if description is not None:
            description = _name(description, "description")
        area = _number(area, "area")
        if area <= 0:
            raise ValueError("area must be greater than zero")
        if window_area is not None:
            window_area = _number(window_area, "window_area")
            if window_area < 0:
                raise ValueError("window_area must not be negative")

        annotation_name = (
            _name(name, "name")
            if name is not None
            else f"{self.name} Room {identifier}"
        )
        selected_storeys_below = [
            storey for storey in self.storeys if storey.elevation <= self.z
        ]
        annotation_z = (
            max(
                selected_storeys_below,
                key=lambda storey: storey.elevation,
            ).elevation
            if selected_storeys_below
            else 0.0
        )
        model = self.house.model

        def create_text_annotation(
            text_name: str,
            literal_value: str,
            vertical_offset: float,
            classes: str,
        ) -> ifcopenshell.entity_instance:
            annotation = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcAnnotation",
                name=text_name,
                predefined_type="TEXT",
            )
            placement = np.eye(4)
            placement[:3, 3] = (x, y + vertical_offset, annotation_z)
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=annotation,
                matrix=placement,
                is_si=True,
            )
            literal_origin = model.createIfcAxis2Placement3D(
                model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                model.createIfcDirection((0.0, 0.0, 1.0)),
                model.createIfcDirection((1.0, 0.0, 0.0)),
            )
            literal = model.createIfcTextLiteralWithExtent(
                literal_value,
                literal_origin,
                "RIGHT",
                model.createIfcPlanarExtent(1.0, 1.0),
                "center",
            )
            representation = model.createIfcShapeRepresentation(
                self.house._annotation_context,
                "Annotation",
                "Annotation2D",
                [literal],
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=annotation,
                representation=representation,
            )
            pset = ifcopenshell.api.pset.add_pset(
                model,
                product=annotation,
                name="EPset_Annotation",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=pset,
                properties={"Classes": classes},
            )
            return annotation

        identifier_annotation = create_text_annotation(
            annotation_name,
            identifier,
            0.18 if show_area else 0,
            "room-annotation room-identifier",
        )
        metadata = ifcopenshell.api.pset.add_pset(
            model,
            product=identifier_annotation,
            name="EPset_RoomAnnotation",
        )
        room_properties = {
            "Identifier": identifier,
            "Description": description,
            "Area": area,
        }
        if window_area is not None:
            room_properties["WindowArea"] = window_area
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=metadata,
            properties=room_properties,
        )

        room_data = {
            "identifier": identifier,
            "description": description,
            "area": area,
        }
        if window_area is not None:
            room_data["window_area"] = window_area
        self._room_annotations.append(room_data)
        if not show_area:
            ifcopenshell.api.group.assign_group(model, group=self.group, products=[identifier_annotation])
            return identifier_annotation

        area_text = f"{area:.2f}".replace(".", ",") + " m²"
        area_annotation = create_text_annotation(
            f"{annotation_name} Area", area_text, -0.15, "room-annotation room-area",
        )

        line_width = max(0.75, len(identifier) * 0.18)
        separator = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{annotation_name} Separator",
            predefined_type="LINEWORK",
        )
        separator_representation = ifcopenshell.api.geometry.add_axis_representation(
            model,
            context=self.house._annotation_context,
            axis=[
                (x - line_width / 2, y),
                (x + line_width / 2, y),
            ],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=separator,
            representation=separator_representation,
        )
        separator_placement = np.eye(4)
        separator_placement[2, 3] = annotation_z
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=separator,
            matrix=separator_placement,
            is_si=True,
        )
        separator_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=separator,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=separator_pset,
            properties={"Classes": "room-annotation-separator"},
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[identifier_annotation, area_annotation, separator],
        )
        return identifier_annotation

    def add_change_floor_symbol(
        self,
        x: Number,
        y: Number,
        type: Literal["to up", "to down", "from up", "from down"],
        *,
        size: Number = 0.6,
        color: str = "black",
        line_width: Number = 0.1,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Draw one 45-degree floor-change arrow anchored at model point (x,y).

        Directions refer to the rendered page, including mirrored X exports:
        'to up' starts at the point and points right/up; 'to down' starts there
        and points left/down; 'from up' comes from right/up to the point;
        'from down' comes from left/down to the point. Coordinates follow
        add_line() (in kanal, y represents the schematic height Z).
        size is the diagonal shaft length in model metres; line_width is in
        printed millimetres. A small outlined circle marks the anchor point;
        its radius is size/12. The arrow has one open head, with no 3D geometry.
        """
        point = _point((x, y), "point")
        type = _enum(type, "type", {"TO UP", "TO DOWN", "FROM UP", "FROM DOWN"}).lower()
        size = _number(size, "size")
        if size <= 0:
            raise ValueError("size must be greater than zero")
        _, color, classes = _drawing_line_appearance("solid", color)
        line_width, width_class = _drawing_line_width(line_width)
        classes += f" {width_class} change-floor-symbol"
        symbol_name = _name(name, "name") if name is not None else None
        placement = self._annotation_frame(point, "add_change_floor_symbol")
        offset = size / 2**0.5
        sign = 1 if type.endswith("up") else -1
        remote = np.array((sign * offset, sign * offset))
        anchor = np.zeros(2)
        start, end = (anchor, remote) if type.startswith("to ") else (remote, anchor)
        tangent = (end - start) / size
        normal = np.array((-tangent[1], tangent[0]))
        head_base = end - tangent * (0.25 * size)
        paths = ([start, end], [head_base + normal * (0.10 * size), end,
                                head_base - normal * (0.10 * size)])
        anchor_radius = size / 12
        circle = [(anchor_radius * cos(index * 2 * pi / 32),
                   anchor_radius * sin(index * 2 * pi / 32)) for index in range(32)]
        circle.append(circle[0])
        paths = (*paths, circle)
        # Export mirrors both model and camera with a compensating local-X
        # reflection. Pre-reflect the annotation's camera-local X so visual
        # right/up and left/down stay unchanged in every supported view.
        screen_x_sign = -1 if self.house.mirror_x else 1
        model = self.house.model
        curves = [model.createIfcIndexedPolyCurve(
            model.createIfcCartesianPointList2D([
                (float(px * screen_x_sign), float(py)) for px, py in path
            ]), None, False,
        ) for path in paths]
        self._change_floor_symbol_count += 1
        return self._add_primitive_annotation(
            symbol_name or f"{self.name} Change Floor Symbol {self._change_floor_symbol_count}",
            "LINEWORK", placement, [model.createIfcGeometricCurveSet(curves)], classes,
            "BBIM_ChangeFloorSymbol", {"Point": json.dumps(point), "Type": type,
                                       "Size": size, "Color": color, "LineWidth": line_width,
                                       "AnchorRadius": anchor_radius},
        )

    def add_entrance_arrow(
        self,
        position: Point,
        *,
        rotation: Number = 0,
        size: Number = 0.6,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add a drawing-specific arrow marking the building entrance.

        ``position`` is the arrow centre in global model XY coordinates.
        ``rotation`` is measured counter-clockwise in degrees; zero points
        right and 180 points left.  ``size`` is the arrow length in metres.
        """
        self._require_plan_view("add_entrance_arrow")
        x, y = _point(position, "position")
        rotation = _number(rotation, "rotation")
        size = _number(size, "size")
        if size <= 0:
            raise ValueError("size must be greater than zero")

        self._entrance_arrow_count += 1
        annotation_name = (
            _name(name, "name")
            if name is not None
            else (
                f"{self.name} Entrance Arrow "
                f"{self._entrance_arrow_count}"
            )
        )
        selected_storeys_below = [
            storey for storey in self.storeys if storey.elevation <= self.z
        ]
        annotation_z = (
            max(
                selected_storeys_below,
                key=lambda storey: storey.elevation,
            ).elevation
            if selected_storeys_below
            else 0.0
        )

        model = self.house.model
        annotation = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=annotation_name,
            predefined_type="LINEWORK",
        )
        half_length = size / 2
        arrow_curves = [
            model.createIfcIndexedPolyCurve(
                model.createIfcCartesianPointList2D(
                    [(-half_length, 0.0), (half_length, 0.0)]
                ),
                None,
                False,
            ),
            model.createIfcIndexedPolyCurve(
                model.createIfcCartesianPointList2D(
                    [
                        (size * 0.15, -size * 0.35),
                        (half_length, 0.0),
                        (size * 0.15, size * 0.35),
                    ]
                ),
                None,
                False,
            ),
        ]
        representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "GeometricCurveSet",
            [model.createIfcGeometricCurveSet(arrow_curves)],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=annotation,
            representation=representation,
        )
        angle = radians(rotation)
        placement = np.eye(4)
        placement[:3, 0] = (cos(angle), sin(angle), 0.0)
        placement[:3, 1] = (-sin(angle), cos(angle), 0.0)
        placement[:3, 3] = (x, y, annotation_z)
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=annotation,
            matrix=placement,
            is_si=True,
        )
        pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=pset,
            properties={"Classes": "entrance-arrow"},
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[annotation],
        )
        return annotation

    def add_lintel(
        self,
        opening: ifcopenshell.entity_instance,
        number: int | str,
        *,
        position: Literal["before", "after"] = "before",
        direction: Literal["in", "out"] = "out",
    ) -> ifcopenshell.entity_instance:
        """Add a numbered lintel tag beside a wall opening in a plan.

        ``opening`` may be an ``IfcDoor``, ``IfcWindow``, or an unfilled
        ``IfcOpeningElement`` created by :class:`Wall`. ``position`` selects
        the jamb at the wall-start (``"before"``) or wall-end
        (``"after"``) side of the opening. ``direction`` selects the side of
        the wall: ``"in"`` is the left side and ``"out"`` the right side
        when looking from the wall's start towards its end.

        The fixed-size split-circle tag contains ``Př`` above ``number``. A
        leader joins its centre to the selected jamb; the tag's white fill
        masks the final part of that line in the rendered drawing.
        """
        self._require_plan_view("add_lintel")
        if (
            not isinstance(opening, ifcopenshell.entity_instance)
            or not any(
                opening.is_a(ifc_class)
                for ifc_class in (
                    "IfcDoor",
                    "IfcWindow",
                    "IfcOpeningElement",
                )
            )
        ):
            raise TypeError(
                "opening must be an IfcDoor, IfcWindow, or IfcOpeningElement"
            )
        if opening.file is not self.house.model:
            raise ValueError("opening must belong to this house")
        if isinstance(number, bool) or not isinstance(number, (int, str)):
            raise TypeError("number must be an integer or string")
        if isinstance(number, int):
            if number <= 0:
                raise ValueError("number must be greater than zero")
            lintel_number = str(number)
        else:
            lintel_number = _name(number, "number")
        position = _enum(position, "position", {"BEFORE", "AFTER"})
        direction = _enum(direction, "direction", {"IN", "OUT"})

        product = opening
        if opening.is_a("IfcDoor") or opening.is_a("IfcWindow"):
            fills = list(opening.FillsVoids or ())
            if len(fills) != 1:
                raise ValueError("door or window must fill exactly one opening")
            opening = fills[0].RelatingOpeningElement
        if opening.PredefinedType == "RECESS":
            raise ValueError("a wall recess cannot have a lintel annotation")
        voids = list(opening.VoidsElements or ())
        if len(voids) != 1:
            raise ValueError("opening must void exactly one wall")
        host_element = voids[0].RelatingBuildingElement
        if not host_element.is_a("IfcWall"):
            raise ValueError("opening must void an IfcWall")

        host_wall = next(
            (
                wall
                for storey in self.house._storeys
                for wall in storey.walls
                if wall.id() == host_element.id()
            ),
            None,
        )
        if host_wall is None:
            raise ValueError("opening must be created by Wall")
        if not self._includes_storey(host_wall.storey):
            raise ValueError("opening storey is not included in this drawing")
        if opening.id() in self._annotated_lintels:
            raise ValueError("opening already has a lintel annotation")

        wall_placement = ifcopenshell.util.placement.get_local_placement(
            host_wall.ObjectPlacement
        )
        opening_placement = ifcopenshell.util.placement.get_local_placement(
            opening.ObjectPlacement
        )
        local_opening_placement = (
            np.linalg.inv(wall_placement) @ opening_placement
        )
        opening_start = float(local_opening_placement[0, 3])
        opening_bottom = (
            float(local_opening_placement[2, 3]) + host_wall.start_height
        )
        matching_intervals = [
            interval
            for interval in host_wall._openings
            if isclose(interval[0], opening_start, abs_tol=1e-7)
            and isclose(interval[2], opening_bottom, abs_tol=1e-7)
        ]
        if len(matching_intervals) != 1:
            raise ValueError("could not resolve the opening width on its wall")
        opening_end = matching_intervals[0][1]

        if position == "BEFORE":
            jamb_x = opening_start
            tag_x = jamb_x - _LINTEL_TAG_ALONG_OFFSET
        else:
            jamb_x = opening_end
            tag_x = jamb_x + _LINTEL_TAG_ALONG_OFFSET
        if direction == "IN":
            wall_face_y = host_wall.body_offset + host_wall.thickness
            tag_y = wall_face_y + _LINTEL_TAG_NORMAL_OFFSET
        else:
            wall_face_y = host_wall.body_offset
            tag_y = wall_face_y - _LINTEL_TAG_NORMAL_OFFSET

        def world_xy(local_x: float, local_y: float) -> tuple[float, float]:
            point = wall_placement @ np.array(
                (local_x, local_y, 0.0, 1.0), dtype=float
            )
            return float(point[0]), float(point[1])

        jamb_point = world_xy(jamb_x, wall_face_y)
        tag_point = world_xy(tag_x, tag_y)
        annotation_z = host_wall.storey.elevation
        model = self.house.model

        leader = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{self.name} Lintel Př{lintel_number} Leader",
            predefined_type="LINEWORK",
        )
        leader_representation = ifcopenshell.api.geometry.add_axis_representation(
            model,
            context=self.house._annotation_context,
            axis=[jamb_point, tag_point],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=leader,
            representation=leader_representation,
        )
        leader_placement = np.eye(4)
        leader_placement[2, 3] = annotation_z
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=leader,
            matrix=leader_placement,
            is_si=True,
        )
        leader_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=leader,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=leader_pset,
            properties={"Classes": "lintel-leader"},
        )

        tag = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{self.name} Lintel Př{lintel_number}",
            predefined_type="TEXT",
        )
        tag_placement = np.eye(4)
        tag_placement[:3, 3] = (*tag_point, annotation_z)
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=tag,
            matrix=tag_placement,
            is_si=True,
        )

        literals = []
        for value in ("Př", lintel_number):
            literal_origin = model.createIfcAxis2Placement3D(
                model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                model.createIfcDirection((0.0, 0.0, 1.0)),
                model.createIfcDirection((1.0, 0.0, 0.0)),
            )
            literals.append(
                model.createIfcTextLiteralWithExtent(
                    value,
                    literal_origin,
                    "RIGHT",
                    model.createIfcPlanarExtent(1.0, 1.0),
                    "center",
                )
            )
        tag_representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "Annotation2D",
            literals,
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=tag,
            representation=tag_representation,
        )
        tag_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=tag,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=tag_pset,
            properties={
                "Classes": "lintel-symbol lintel-tag regular",
                "Symbol": "lintel-tag",
            },
        )
        metadata = ifcopenshell.api.pset.add_pset(
            model,
            product=tag,
            name="BBIM_Lintel",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=metadata,
            properties={
                "Number": lintel_number,
                "OpeningWidth": opening_end - opening_start,
                "Position": position.lower(),
                "Direction": direction.lower(),
                "Opening": opening.GlobalId,
                "HostWall": host_wall.GlobalId,
            },
        )
        for annotation in (leader, tag):
            ifcopenshell.api.drawing.assign_product(
                model,
                relating_product=product,
                related_object=annotation,
            )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[leader, tag],
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=self._drawing_pset,
            properties={"HasAnnotation": True},
        )
        self._annotated_lintels.add(opening.id())
        return tag

    def add_door_annotation(
        self,
        door: ifcopenshell.entity_instance,
        *,
        offset: Number = 0,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add a drawing-specific ``width/height`` label for ``door``.

        The values come from ``IfcDoor.OverallWidth`` and ``OverallHeight``
        and are displayed in millimetres on two lines with a separator between
        them. Swing-door labels sit inside the plan swing and are oriented
        across the wall. Sliding-door labels sit outside the shallow symbol,
        with a centred 6 mm paper-space separator. ``offset`` moves the label
        farther from the wall in model metres; a negative value moves it back.
        """
        self._require_plan_view("add_door_annotation")
        if not isinstance(door, ifcopenshell.entity_instance) or not door.is_a(
            "IfcDoor"
        ):
            raise TypeError("door must be an IfcDoor created by Wall.add_door")
        if door.file is not self.house.model:
            raise ValueError("door must belong to this house")
        if door.id() in self._annotated_doors:
            raise ValueError("door already has an annotation in this drawing")

        storey = ifcopenshell.util.element.get_container(door)
        if storey is None or not storey.is_a("IfcBuildingStorey"):
            raise ValueError("door must belong to a building storey")
        if not self._includes_model_element(door):
            raise ValueError("door storey is not included in this drawing")
        if door.OverallWidth is None or door.OverallHeight is None:
            raise ValueError("door must define OverallWidth and OverallHeight")
        width = float(door.OverallWidth)
        clear_height = ifcopenshell.util.element.get_pset(
            door,
            "EPset_Door",
            "ClearHeight",
        )
        height = float(
            door.OverallHeight if clear_height is None else clear_height
        )
        offset = _number(offset, "offset")

        plan = ifcopenshell.util.representation.get_representation(
            door,
            "Plan",
            "Body",
            "PLAN_VIEW",
        )
        if plan is None:
            raise ValueError("door has no plan representation")
        plan = ifcopenshell.util.representation.resolve_representation(plan)
        y_coordinates = [
            float(point[1])
            for item in plan.Items
            if item.is_a("IfcIndexedPolyCurve")
            for point in item.Points.CoordList
        ]
        if not y_coordinates:
            raise ValueError("door plan representation has no swing geometry")
        swing_y = max(y_coordinates, key=abs)
        swing_sign = 1.0 if swing_y >= 0 else -1.0
        # Swinging leaves reach approximately one door width into the room.
        # Sliding-door plan geometry does not, so ensure that its label still
        # clears the wall lining.
        label_y = swing_y * 0.55 + swing_sign * offset
        if abs(label_y) < 0.2:
            label_y = swing_sign * (0.2 + offset)
        sliding_separator_half_length = None
        if "SLIDING" in (door.OperationType or ""):
            # Sliding leaves have almost no plan depth. Give their label a
            # centred 6 mm paper-space divider, clear of the door symbol.
            sliding_separator_half_length = 3.0 * self.scale / 1000
            label_y = swing_y + swing_sign * (
                sliding_separator_half_length + 0.5 * self.scale / 1000 + offset
            )

        door_placement = ifcopenshell.util.placement.get_local_placement(
            door.ObjectPlacement
        )
        label_point = door_placement @ np.array(
            (width / 2, label_y, 0.0, 1.0),
            dtype=float,
        )
        placement = np.eye(4)
        placement[:3, 0] = swing_sign * door_placement[:3, 1]
        placement[:3, 1] = -swing_sign * door_placement[:3, 0]
        # Keep labels readable when the host wall was drawn in the opposite
        # direction: horizontal text runs left-to-right and vertical text uses
        # a consistent bottom-to-top orientation in the finished plan.
        if (
            placement[0, 0] < -1e-9
            or abs(placement[0, 0]) <= 1e-9
            and placement[1, 0] < 0
        ):
            placement[:3, 0] *= -1
            placement[:3, 1] *= -1
        placement[:3, 2] = door_placement[:3, 2]
        placement[:3, 3] = label_point[:3]
        separator_placement = placement.copy()

        model = self.house.model
        annotation_name = (
            _name(name, "name")
            if name is not None
            else f"{self.name} {door.Name or 'Door'} Dimensions"
        )
        text_extent = max(width, 0.5)

        def create_text_annotation(
            text_name: str,
            value: int,
            text_placement: np.ndarray,
            classes: str,
        ) -> ifcopenshell.entity_instance:
            text_annotation = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcAnnotation",
                name=text_name,
                predefined_type="TEXT",
            )
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=text_annotation,
                matrix=text_placement,
                is_si=True,
            )
            literal_origin = model.createIfcAxis2Placement3D(
                model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                model.createIfcDirection((0.0, 0.0, 1.0)),
                model.createIfcDirection((1.0, 0.0, 0.0)),
            )
            literal = model.createIfcTextLiteralWithExtent(
                str(value),
                literal_origin,
                "RIGHT",
                model.createIfcPlanarExtent(text_extent, text_extent),
                "center",
            )
            representation = model.createIfcShapeRepresentation(
                self.house._annotation_context,
                "Annotation",
                "Annotation2D",
                [literal],
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=text_annotation,
                representation=representation,
            )
            pset = ifcopenshell.api.pset.add_pset(
                model,
                product=text_annotation,
                name="EPset_Annotation",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=pset,
                properties={"Classes": classes},
            )
            return text_annotation

        # Separate products are necessary because Bonsai intentionally lays
        # multiple text literals out at a fixed one-em spacing.
        width_placement = placement.copy()
        width_placement[:3, 3] += (
            placement[:3, 1] * _DOOR_DIMENSION_WIDTH_OFFSET
        )
        height_placement = placement.copy()
        height_placement[:3, 3] -= (
            placement[:3, 1] * _DOOR_DIMENSION_HEIGHT_OFFSET
        )
        annotation = create_text_annotation(
            annotation_name,
            round(width * 1000),
            width_placement,
            "door-dimension door-dimension-width small",
        )
        height_annotation = create_text_annotation(
            f"{annotation_name} Height",
            round(height * 1000),
            height_placement,
            "door-dimension door-dimension-height small",
        )

        separator = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{annotation_name} Separator",
            predefined_type="LINEWORK",
        )
        separator_direction = float(
            np.dot(placement[:3, 0], door_placement[:3, 1])
        )
        separator_start, separator_end = sorted(
            separator_direction * (y - label_y)
            for y in (min(y_coordinates), max(y_coordinates))
        )
        if sliding_separator_half_length is not None:
            separator_start = -sliding_separator_half_length
            separator_end = sliding_separator_half_length
        separator_representation = ifcopenshell.api.geometry.add_axis_representation(
            model,
            context=self.house._annotation_context,
            axis=[
                (separator_start, 0.0),
                (separator_end, 0.0),
            ],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=separator,
            representation=separator_representation,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=separator,
            matrix=separator_placement,
            is_si=True,
        )
        separator_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=separator,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=separator_pset,
            properties={"Classes": "door-dimension-separator"},
        )
        ifcopenshell.api.drawing.assign_product(
            model,
            relating_product=door,
            related_object=annotation,
        )
        ifcopenshell.api.drawing.assign_product(
            model,
            relating_product=door,
            related_object=height_annotation,
        )
        ifcopenshell.api.drawing.assign_product(
            model,
            relating_product=door,
            related_object=separator,
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[annotation, height_annotation, separator],
        )
        self._annotated_doors.add(door.id())
        return annotation

    def add_batting(
        self,
        start: Point | Point3D,
        end: Point | Point3D,
        *,
        thickness: Number,
        name: str | None = None,
        classes: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add a batting annotation scoped only to this drawing.

        Plan drawings accept two-dimensional model XY points.  Elevation
        drawings accept three-dimensional world points lying in the drawing
        plane or one parallel to it. This allows sloped batting to follow
        sectioned roof geometry or retain the real depth of projected work.
        ``classes`` adds drawing-style classes to the annotation.
        """
        thickness = _number(thickness, "thickness")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")
        annotation_classes = (
            _name(classes, "classes") if classes is not None else None
        )

        if self.view == "plan":
            start_x, start_y = _point(start, "start")
            end_x, end_y = _point(end, "end")
            storeys_below = [
                storey
                for storey in self.house._storeys
                if storey.elevation <= self.z
            ]
            annotation_z = (
                max(
                    storeys_below,
                    key=lambda storey: storey.elevation,
                ).elevation
                if storeys_below
                else 0.0
            )
            start_point = np.array(
                (start_x, start_y, annotation_z),
                dtype=float,
            )
            end_point = np.array(
                (end_x, end_y, annotation_z),
                dtype=float,
            )
            annotation_normal = np.array((0.0, 0.0, 1.0))
        else:
            start_point = np.array(_point_3d(start, "start"), dtype=float)
            end_point = np.array(_point_3d(end, "end"), dtype=float)
            drawing_origin = np.array((self.x, self.y, self.z), dtype=float)
            drawing_normal = np.array(self.direction, dtype=float)
            start_depth = float(
                np.dot(start_point - drawing_origin, drawing_normal)
            )
            end_depth = float(np.dot(end_point - drawing_origin, drawing_normal))
            if abs(start_depth - end_depth) > 1e-7:
                raise ValueError(
                    "elevation batting points must lie in one plane parallel "
                    "to the drawing plane"
                )
            annotation_normal = -drawing_normal

        delta = end_point - start_point
        length = float(np.linalg.norm(delta))
        if length <= 1e-9:
            raise ValueError("batting start and end must be different points")

        self._batting_count += 1
        annotation = ifcopenshell.api.root.create_entity(
            self.house.model,
            ifc_class="IfcAnnotation",
            name=(
                _name(name, "name")
                if name is not None
                else f"{self.name} Batting {self._batting_count}"
            ),
            predefined_type="BATTING",
        )

        annotation_x = delta / length
        annotation_y = np.cross(annotation_normal, annotation_x)
        annotation_y /= np.linalg.norm(annotation_y)
        placement = np.eye(4)
        placement[:3, 0] = annotation_x
        placement[:3, 1] = annotation_y
        placement[:3, 2] = annotation_normal
        placement[:3, 3] = start_point
        ifcopenshell.api.geometry.edit_object_placement(
            self.house.model,
            product=annotation,
            matrix=placement,
            is_si=True,
        )

        representation = ifcopenshell.api.geometry.add_axis_representation(
            self.house.model,
            context=self.house._annotation_context,
            axis=[(0.0, 0.0), (length, 0.0)],
        )
        ifcopenshell.api.geometry.assign_representation(
            self.house.model,
            product=annotation,
            representation=representation,
        )
        pset = ifcopenshell.api.pset.add_pset(
            self.house.model,
            product=annotation,
            name="BBIM_Batting",
        )
        ifcopenshell.api.pset.edit_pset(
            self.house.model,
            pset=pset,
            properties={"Thickness": thickness},
        )
        if annotation_classes is not None:
            annotation_pset = ifcopenshell.api.pset.add_pset(
                self.house.model,
                product=annotation,
                name="EPset_Annotation",
            )
            ifcopenshell.api.pset.edit_pset(
                self.house.model,
                pset=annotation_pset,
                properties={"Classes": annotation_classes},
            )
        ifcopenshell.api.group.assign_group(
            self.house.model,
            group=self.group,
            products=[annotation],
        )
        return annotation

    def add_rafter_section_batting(
        self,
        rafters: Sequence[Beam],
        *,
        size_factor: Number = 0.7,
        end_inset: Number = 0.03,
        name: str | None = None,
    ) -> tuple[ifcopenshell.entity_instance, ...]:
        """Add insulation symbols between one row of sectioned rafters.

        Finished IFC geometry is intersected with this elevation's cut plane,
        so projected-only members are ignored and sloped, cut, stronger and
        doubled rafters retain their actual section extents. Overlapping or
        touching sections form one obstacle. Each gap uses the vertical band
        common to its two neighbouring sections, inset by ``size_factor``
        (strictly between zero and one) and ``end_inset`` at either end.
        Only drawing-scoped annotations are added, not insulation solids.
        """
        if self.view != "elevation":
            raise ValueError("rafter section batting requires an elevation drawing")
        size_factor = _number(size_factor, "size_factor")
        end_inset = _number(end_inset, "end_inset")
        if not 0 < size_factor < 1:
            raise ValueError("size_factor must be strictly between zero and one")
        if end_inset < 0:
            raise ValueError("end_inset must not be negative")
        annotation_name = (
            _name(name, "name")
            if name is not None
            else f"{self.name} Rafter section batting"
        )
        if isinstance(rafters, (str, bytes)):
            raise TypeError("rafters must be a sequence of Beam objects")
        members = list(rafters)
        for member in members:
            if not isinstance(member, Beam):
                raise TypeError("rafters must contain Beam objects")
            if member.file is not self.house.model:
                raise ValueError("rafters must belong to this house")

        camera_to_world = ifcopenshell.util.placement.get_local_placement(
            self.element.ObjectPlacement
        )
        world_to_camera = np.linalg.inv(camera_to_world)
        settings = ifcopenshell.geom.settings()
        settings.set(settings.USE_WORLD_COORDS, True)
        sections = []
        for member in members:
            shape = ifcopenshell.geom.create_shape(settings, member.element)
            points = _section_shape_points(
                shape,
                plane_origin=camera_to_world[:3, 3],
                plane_normal=camera_to_world[:3, 2],
                world_to_camera=world_to_camera,
            )
            if len(points) < 3:
                continue
            left = min(x for x, _ in points)
            right = max(x for x, _ in points)
            bottom = min(z for _, z in points)
            top = max(z for _, z in points)
            if right - left > 1e-7 and top - bottom > 1e-7:
                sections.append((left, right, bottom, top))

        merged: list[list[float]] = []
        for left, right, bottom, top in sorted(sections):
            if merged and left <= merged[-1][1] + 1e-7:
                merged[-1][1] = max(merged[-1][1], right)
                merged[-1][2] = max(merged[-1][2], bottom)
                merged[-1][3] = min(merged[-1][3], top)
            else:
                merged.append([left, right, bottom, top])

        annotations = []
        for first, second in zip(merged, merged[1:]):
            left, right = first[1] + end_inset, second[0] - end_inset
            bottom, top = max(first[2], second[2]), min(first[3], second[3])
            if right <= left + 1e-7 or top <= bottom + 1e-7:
                continue
            centre = (bottom + top) / 2
            start = camera_to_world @ np.array((left, centre, 0.0, 1.0))
            end = camera_to_world @ np.array((right, centre, 0.0, 1.0))
            annotations.append(
                self.add_batting(
                    tuple(start[:3]),
                    tuple(end[:3]),
                    thickness=(top - bottom) * size_factor,
                    name=f"{annotation_name} {len(annotations) + 1}",
                    classes="roof-batting rafter-section-batting",
                )
            )
        return tuple(annotations)

    def add_ridge_tile(
        self,
        center: Point3D,
        *,
        width: Number,
        rise: Number,
        thickness: Number,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add a camera-facing ridge-tile section to an elevation drawing.

        ``center`` is the underside crown of the cap in world coordinates.
        The curved band extends downward over the two roof faces, so the
        intersection of their outer faces is a convenient anchor point.
        The annotation belongs only to this drawing and does not add a 3D
        ridge tile to the building model.
        """
        if self.view != "elevation":
            raise ValueError("ridge tiles are only supported in elevation drawings")
        center_point = np.array(_point_3d(center, "center"), dtype=float)
        width = _number(width, "width")
        rise = _number(rise, "rise")
        thickness = _number(thickness, "thickness")
        if width <= 0:
            raise ValueError("width must be greater than zero")
        if rise <= 0:
            raise ValueError("rise must be greater than zero")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")
        if 2 * thickness >= width:
            raise ValueError("thickness must be less than half the width")
        if thickness >= rise:
            raise ValueError("thickness must be less than rise")

        outer_radius_x = width / 2
        outer_radius_y = rise
        inner_radius_x = outer_radius_x - thickness
        inner_radius_y = outer_radius_y - thickness
        vertical_offset = -inner_radius_y
        segment_count = 24
        outer_arc = [
            (
                outer_radius_x * cos(pi - pi * index / segment_count),
                vertical_offset
                + outer_radius_y * sin(pi - pi * index / segment_count),
            )
            for index in range(segment_count + 1)
        ]
        inner_arc = [
            (
                inner_radius_x * cos(pi * index / segment_count),
                vertical_offset
                + inner_radius_y * sin(pi * index / segment_count),
            )
            for index in range(segment_count + 1)
        ]
        outline_points = (*outer_arc, *inner_arc, outer_arc[0])

        model = self.house.model
        self._ridge_tile_count += 1
        annotation = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=(
                _name(name, "name")
                if name is not None
                else f"{self.name} Ridge Tile {self._ridge_tile_count}"
            ),
            predefined_type="FILLAREA",
        )

        direction = np.array(self.direction)
        camera_z = -direction
        camera_y = np.array((0.0, 0.0, 1.0))
        camera_x = np.cross(camera_y, camera_z)
        placement = np.eye(4)
        placement[:3, 0] = camera_x
        placement[:3, 1] = camera_y
        placement[:3, 2] = camera_z
        placement[:3, 3] = center_point
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=annotation,
            matrix=placement,
            is_si=True,
        )

        curve = model.createIfcIndexedPolyCurve(
            model.createIfcCartesianPointList2D(outline_points),
            None,
            False,
        )
        fill_area = model.createIfcAnnotationFillArea(curve, None)
        representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "Annotation2D",
            [fill_area],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=annotation,
            representation=representation,
        )
        pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=pset,
            properties={"Classes": "ridge-tile"},
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[annotation],
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=self._drawing_pset,
            properties={"HasAnnotation": True},
        )
        return annotation

    def _wall_annotation_intervals(
        self,
        wall: Wall,
        *,
        start_extension: float,
        end_extension: float,
    ) -> tuple[tuple[float, float], ...]:
        """Return wall-axis intervals visible at this plan's cut height."""
        interval_start = -start_extension
        interval_end = wall.length + end_extension
        cut_height = self.z - wall.storey.elevation
        blocked = sorted(
            (
                max(interval_start, opening_start),
                min(interval_end, opening_end),
            )
            for (
                opening_start,
                opening_end,
                opening_bottom,
                opening_top,
            ) in wall._openings
            if opening_bottom - 1e-9 <= cut_height <= opening_top + 1e-9
        )
        merged_blocked: list[list[float]] = []
        for opening_start, opening_end in blocked:
            if opening_end <= opening_start + 1e-9:
                continue
            if (
                merged_blocked
                and opening_start <= merged_blocked[-1][1] + 1e-9
            ):
                merged_blocked[-1][1] = max(
                    merged_blocked[-1][1], opening_end
                )
            else:
                merged_blocked.append([opening_start, opening_end])

        clear_intervals = []
        cursor = interval_start
        for opening_start, opening_end in merged_blocked:
            if opening_start > cursor + 1e-9:
                clear_intervals.append((cursor, opening_start))
            cursor = max(cursor, opening_end)
        if cursor < interval_end - 1e-9:
            clear_intervals.append((cursor, interval_end))
        return tuple(clear_intervals)

    def add_wall_outlines(
        self,
        walls: Sequence[Wall],
        *,
        style: Literal["dashed", "solid"] = "dashed",
        color: str | None = None,
        line_width: Number | None = None,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add one merged plan outline of the supplied wall footprints.

        The walls are geometry sources only: hosted openings are ignored and
        the resulting linework belongs exclusively to this drawing.  Wall
        rectangles are unioned before their boundary is drawn, preventing
        internal end lines at corners and T-junctions. Source walls may belong
        to any storey of this house. ``color`` optionally overrides the default
        black outline and is also used by an associated line-legend sample.
        ``line_width`` optionally sets the stroke in printed millimetres;
        omit it to retain the existing thin outline.
        """
        self._require_plan_view("add_wall_outlines")
        if isinstance(walls, (str, bytes)):
            raise TypeError("walls must be a sequence of Wall objects")
        try:
            supplied_walls = list(walls)
        except TypeError as error:
            raise TypeError(
                "walls must be a sequence of Wall objects"
            ) from error
        if not supplied_walls:
            raise ValueError("walls must not be empty")
        for index, wall in enumerate(supplied_walls, start=1):
            if not isinstance(wall, Wall):
                raise TypeError(f"wall {index} must be a Wall")
            if (
                wall.file is not self.house.model
                or wall.storey.house is not self.house
            ):
                raise ValueError(f"wall {index} must belong to this house")
        style_name = _enum(style, "style", {"DASHED", "SOLID"}).lower()
        width_class = ""
        if line_width is not None:
            _, width_class = _drawing_line_width(line_width)
        color_class = ""
        if color is not None:
            _, normalized_color, _ = _drawing_line_appearance(style_name, color)
            color_class = f" drawing-line-color-{normalized_color[1:]}"
        annotation_name = (
            _name(name, "name")
            if name is not None
            else f"{self.name} Wall Outlines"
        )

        footprints = []
        for wall in supplied_walls:
            tangent_x = (wall.end[0] - wall.start[0]) / wall.length
            tangent_y = (wall.end[1] - wall.start[1]) / wall.length
            normal_x = -tangent_y
            normal_y = tangent_x
            near_offset = wall.body_offset
            far_offset = wall.body_offset + wall.thickness

            def point(along: float, offset: float) -> tuple[float, float]:
                return (
                    wall.start[0] + tangent_x * along + normal_x * offset,
                    wall.start[1] + tangent_y * along + normal_y * offset,
                )

            footprints.append(
                Polygon(
                    (
                        point(0.0, near_offset),
                        point(wall.length, near_offset),
                        point(wall.length, far_offset),
                        point(0.0, far_offset),
                    )
                )
            )

        # Differently offset wall paths can leave sub-nanometre segments at
        # shared corners. OpenCascade's SVG serializer rejects those edges.
        merged = unary_union(footprints).simplify(1e-9, preserve_topology=True)
        polygons = (
            (merged,)
            if isinstance(merged, Polygon)
            else tuple(
                geometry
                for geometry in merged.geoms
                if isinstance(geometry, Polygon)
            )
        )
        model = self.house.model
        curves = []
        for polygon in polygons:
            for ring in (polygon.exterior, *polygon.interiors):
                points = [
                    (float(x), float(y))
                    for x, y in ring.coords
                ]
                curves.append(
                    model.createIfcIndexedPolyCurve(
                        model.createIfcCartesianPointList2D(points),
                        None,
                        False,
                    )
                )

        annotation = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=annotation_name,
            predefined_type="LINEWORK",
        )
        placement = np.eye(4)
        # The source walls may be above this plan's cut (e.g. basement
        # walls outlined on a footing section). Keep 2D linework in front
        # of the camera, beyond its near clipping plane.
        placement[2, 3] = min(supplied_walls[0].storey.elevation, self.z-0.01)
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=annotation,
            matrix=placement,
            is_si=True,
        )
        representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "GeometricCurveSet",
            [model.createIfcGeometricCurveSet(curves)],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=annotation,
            representation=representation,
        )
        annotation_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="EPset_Annotation",
        )
        classes = "load-bearing-wall-outline"
        classes += f" {style_name}"
        if width_class:
            classes += f" drawing-line {width_class}"
        classes += color_class
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=annotation_pset,
            properties={"Classes": classes},
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[annotation],
        )
        return annotation

    def add_roof_opening_outline(
        self,
        opening: RoofOpening,
        *,
        inset: Number = 0.05,
        y_min_inset: Number | None = None,
        mask_horizontal_inset: Number = 0.02,
        mask: bool = True,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add a dashed plan outline for one roof opening.

        The dashed outline is moved inward by ``inset`` on every side.
        ``y_min_inset`` may override the inset of only the minimum-Y side.
        The line uses the same fine dash pattern as wall openings.  By default
        a white mask retains the opening's full vertical extent but is
        narrowed by ``mask_horizontal_inset`` on each side, preserving the
        outlines of the adjacent rafters.  Set ``mask=False`` to leave modeled
        framing visible beneath the dashed outline.
        """
        self._require_plan_view("add_roof_opening_outline")
        if not isinstance(opening, RoofOpening) or opening.roof is None:
            raise TypeError(
                "opening must be a RoofOpening created by Roof.add_opening"
            )
        if opening.roof.storey.house is not self.house:
            raise ValueError("opening must belong to this house")
        inset = _number(inset, "inset")
        if inset < 0:
            raise ValueError("inset must not be negative")
        if y_min_inset is None:
            y_min_inset = inset
        else:
            y_min_inset = _number(y_min_inset, "y_min_inset")
            if y_min_inset < 0:
                raise ValueError("y_min_inset must not be negative")
        if not isinstance(mask, bool):
            raise TypeError("mask must be a boolean")
        mask_horizontal_inset = _number(
            mask_horizontal_inset,
            "mask_horizontal_inset",
        )
        if mask_horizontal_inset < 0:
            raise ValueError("mask_horizontal_inset must not be negative")
        opening_identity = id(opening)
        if opening_identity in self._annotated_roof_openings:
            raise ValueError(
                "roof opening already has an outline in this drawing"
            )
        annotation_name = (
            _name(name, "name")
            if name is not None
            else f"{self.name} {opening.name} Outline"
        )
        (x_min, y_min), (x_max, y_max) = opening.rectangle
        if (
            2 * inset >= x_max - x_min
            or y_min_inset + inset >= y_max - y_min
        ):
            raise ValueError("inset must leave a non-empty roof opening outline")
        if mask and 2 * mask_horizontal_inset >= x_max - x_min:
            raise ValueError(
                "mask_horizontal_inset must leave a non-empty roof opening mask"
            )
        mask_points = (
            (x_min + mask_horizontal_inset, y_min),
            (x_max - mask_horizontal_inset, y_min),
            (x_max - mask_horizontal_inset, y_max),
            (x_min + mask_horizontal_inset, y_max),
            (x_min + mask_horizontal_inset, y_min),
        )
        outline_points = (
            (x_min + inset, y_min + y_min_inset),
            (x_max - inset, y_min + y_min_inset),
            (x_max - inset, y_max - inset),
            (x_min + inset, y_max - inset),
            (x_min + inset, y_min + y_min_inset),
        )

        model = self.house.model
        placement = np.eye(4)
        placement[2, 3] = opening.roof.storey.elevation

        def add_rectangle(
            rectangle_name: str,
            points: tuple[tuple[float, float], ...],
            classes: str,
        ) -> ifcopenshell.entity_instance:
            annotation = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcAnnotation",
                name=rectangle_name,
                predefined_type="LINEWORK",
            )
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=annotation,
                matrix=placement,
                is_si=True,
            )
            curve = model.createIfcIndexedPolyCurve(
                model.createIfcCartesianPointList2D(points),
                None,
                False,
            )
            representation = model.createIfcShapeRepresentation(
                self.house._annotation_context,
                "Annotation",
                "GeometricCurveSet",
                [model.createIfcGeometricCurveSet([curve])],
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=annotation,
                representation=representation,
            )
            annotation_pset = ifcopenshell.api.pset.add_pset(
                model,
                product=annotation,
                name="EPset_Annotation",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=annotation_pset,
                properties={"Classes": classes},
            )
            return annotation

        outline = add_rectangle(
            annotation_name,
            outline_points,
            (
                "roof-opening dashed"
                if mask
                else "roof-opening roof-opening-unmasked dashed"
            ),
        )
        drawing_products = [outline]
        if mask:
            mask_source = add_rectangle(
                f"{annotation_name} Mask Source",
                mask_points,
                "roof-opening-mask-source",
            )
            drawing_products.insert(0, mask_source)
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=drawing_products,
        )
        self._annotated_roof_openings.add(opening_identity)
        return outline

    def add_wall_batting(
        self,
        wall: Wall,
        *,
        side: WallSide,
        thickness: Number,
        offset: Number = 0,
        start_extension: Number = 0,
        end_extension: Number = 0,
        segment_inset: Number = 0,
        name: str | None = None,
    ) -> tuple[ifcopenshell.entity_instance, ...]:
        """Add direction-aware batting over a wall layer in this plan.

        ``side`` is relative to looking from the wall's start towards its end.
        ``offset`` is the distance from the axis to the layer's near face.
        The batting runs along the layer centre and is split wherever an
        opening intersects this drawing's cut plane, so insulation waves do
        not cross plan-view doors or windows.  ``start_extension`` and
        ``end_extension`` continue it beyond the corresponding wall ends when
        positive and trim it before those ends when negative.
        ``segment_inset`` shortens the batting at both ends of every resulting
        visible segment.
        The wall must belong to a selected storey or be explicitly included
        with :meth:`include_element`.
        """
        self._require_plan_view("add_wall_batting")
        if not isinstance(wall, Wall):
            raise TypeError("wall must be a Wall")
        if wall.file is not self.house.model or wall.storey.house is not self.house:
            raise ValueError("wall must belong to this house")
        if not self._includes_model_element(wall):
            raise ValueError("wall storey is not included in this drawing")
        side = _enum(side, "side", {"LEFT", "RIGHT"}).lower()
        thickness = _number(thickness, "thickness")
        offset = _number(offset, "offset")
        start_extension = _number(start_extension, "start_extension")
        end_extension = _number(end_extension, "end_extension")
        segment_inset = _number(segment_inset, "segment_inset")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")
        if offset < 0:
            raise ValueError("offset must not be negative")
        if segment_inset < 0:
            raise ValueError("segment_inset must not be negative")
        base_name = _name(name, "name") if name is not None else None

        clear_intervals = self._wall_annotation_intervals(
            wall,
            start_extension=start_extension,
            end_extension=end_extension,
        )

        tangent_x = (wall.end[0] - wall.start[0]) / wall.length
        tangent_y = (wall.end[1] - wall.start[1]) / wall.length
        normal_x = -tangent_y
        normal_y = tangent_x
        side_sign = 1 if side == "left" else -1
        center_offset = side_sign * (offset + thickness / 2)

        batting_intervals = tuple(
            (
                segment_start + segment_inset,
                segment_end - segment_inset,
            )
            for segment_start, segment_end in clear_intervals
            if segment_start + segment_inset
            < segment_end - segment_inset - 1e-9
        )
        batting = []
        for segment_number, (segment_start, segment_end) in enumerate(
            batting_intervals, start=1
        ):
            start = (
                wall.start[0]
                + tangent_x * segment_start
                + normal_x * center_offset,
                wall.start[1]
                + tangent_y * segment_start
                + normal_y * center_offset,
            )
            end = (
                wall.start[0]
                + tangent_x * segment_end
                + normal_x * center_offset,
                wall.start[1]
                + tangent_y * segment_end
                + normal_y * center_offset,
            )
            segment_name = (
                None
                if base_name is None
                else f"{base_name} {segment_number}"
            )
            batting.append(
                self.add_batting(
                    start,
                    end,
                    thickness=thickness,
                    name=segment_name,
                )
            )
        return tuple(batting)

    def _add_wall_insulation_boundary(
        self,
        wall: Wall,
        *,
        clear_intervals: tuple[tuple[float, float], ...],
        inner_face: float,
        outer_face: float,
        name: str,
    ) -> ifcopenshell.entity_instance:
        """Draw closed outlines around the visible Rockwool segments."""
        y_min, y_max = sorted((inner_face, outer_face))
        model = self.house.model
        curves = []
        for segment_start, segment_end in clear_intervals:
            points = (
                (segment_start, y_min),
                (segment_end, y_min),
                (segment_end, y_max),
                (segment_start, y_max),
                (segment_start, y_min),
            )
            curves.append(
                model.createIfcIndexedPolyCurve(
                    model.createIfcCartesianPointList2D(points),
                    None,
                    False,
                )
            )

        boundary = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{name} Boundary",
            predefined_type="LINEWORK",
        )
        insulation_pset = ifcopenshell.api.pset.add_pset(
            model, product=boundary, name="BBIM_WallInsulationBoundary",
        )
        ifcopenshell.api.pset.edit_pset(
            model, pset=insulation_pset, properties={"HostWall": wall.GlobalId},
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=boundary,
            matrix=wall._placement(0, 0),
            is_si=True,
        )
        representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "GeometricCurveSet",
            [model.createIfcGeometricCurveSet(curves)],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=boundary,
            representation=representation,
        )
        annotation_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=boundary,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=annotation_pset,
            properties={
                "Classes": (
                    "wall-insulation wall-insulation-rockwool-boundary"
                )
            },
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[boundary],
        )
        return boundary

    def _add_wall_insulation_opening_boundary(
        self,
        wall: Wall,
        *,
        clear_intervals: tuple[tuple[float, float], ...],
        full_interval: tuple[float, float],
        outer_face: float,
        material: str,
        name: str,
    ) -> ifcopenshell.entity_instance | None:
        """Continue only the outer insulation boundary across openings."""
        opening_intervals = []
        cursor = full_interval[0]
        for segment_start, segment_end in clear_intervals:
            if segment_start > cursor + 1e-9:
                opening_intervals.append((cursor, segment_start))
            cursor = max(cursor, segment_end)
        if cursor < full_interval[1] - 1e-9:
            opening_intervals.append((cursor, full_interval[1]))

        if not opening_intervals:
            return None

        model = self.house.model
        opening_curves = [
            model.createIfcIndexedPolyCurve(
                model.createIfcCartesianPointList2D(
                    (
                        (opening_start, outer_face),
                        (opening_end, outer_face),
                    )
                ),
                None,
                False,
            )
            for opening_start, opening_end in opening_intervals
        ]
        opening_boundary = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{name} Opening Boundary",
            predefined_type="LINEWORK",
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=opening_boundary,
            matrix=wall._placement(0, 0),
            is_si=True,
        )
        opening_representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "GeometricCurveSet",
            [model.createIfcGeometricCurveSet(opening_curves)],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=opening_boundary,
            representation=opening_representation,
        )
        opening_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=opening_boundary,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=opening_pset,
            properties={
                "Classes": (
                    f"wall-insulation wall-insulation-{material}-opening "
                    "wall-insulation-opening"
                )
            },
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[opening_boundary],
        )
        return opening_boundary

    def _add_elevation_wall_insulation(
        self,
        wall: Wall,
        *,
        thickness: float,
        drawn_thickness: float,
        wall_outline_clearance: float,
        material: str,
        side: str,
        start_z: Number | None,
        end_z: Number | None,
        name: str | None,
        opening_walls: tuple[Wall, ...] = (),
    ) -> tuple[ifcopenshell.entity_instance, ...]:
        """Draw insulation where an elevation section cuts a wall end-on."""
        tangent_x = (wall.end[0] - wall.start[0]) / wall.length
        tangent_y = (wall.end[1] - wall.start[1]) / wall.length
        view_x, view_y, _ = self.direction
        alignment = abs(tangent_x * view_x + tangent_y * view_y)
        if alignment < cos(radians(5)):
            raise ValueError(
                "elevation wall insulation requires a wall perpendicular "
                "to the drawing plane"
            )

        plane_normal = np.array((-view_x, -view_y), dtype=float)
        plane_origin = np.array((self.x, self.y), dtype=float)
        wall_start = np.array(wall.start, dtype=float)
        wall_end = np.array(wall.end, dtype=float)
        start_distance = float(
            np.dot(wall_start - plane_origin, plane_normal)
        )
        end_distance = float(np.dot(wall_end - plane_origin, plane_normal))
        distance_delta = end_distance - start_distance
        if abs(distance_delta) <= 1e-9:
            raise ValueError(
                "wall does not cross the elevation drawing plane"
            )
        fraction = -start_distance / distance_delta
        if fraction < -1e-9 or fraction > 1 + 1e-9:
            raise ValueError(
                "wall does not cross the elevation drawing plane"
            )
        fraction = min(1.0, max(0.0, fraction))
        wall_parameter = fraction * wall.length
        section_point = wall_start + fraction * (wall_end - wall_start)

        wall_start_z = wall.storey.elevation + wall.start_height
        wall_end_z = wall.storey.elevation + wall.end_height
        resolved_start_z = (
            wall_start_z
            if start_z is None
            else _number(start_z, "start_z")
        )
        resolved_end_z = (
            wall_end_z
            if end_z is None
            else _number(end_z, "end_z")
        )
        if resolved_start_z > resolved_end_z:
            resolved_start_z, resolved_end_z = (
                resolved_end_z,
                resolved_start_z,
            )
        if resolved_start_z >= resolved_end_z - 1e-9:
            raise ValueError("insulation start_z and end_z must be different")

        blocked_intervals = sorted(
            (
                max(
                    resolved_start_z,
                    source.storey.elevation + opening_bottom,
                ),
                min(
                    resolved_end_z,
                    source.storey.elevation + opening_top,
                ),
            )
            for source in (wall, *opening_walls)
            for (
                opening_start,
                opening_end,
                opening_bottom,
                opening_top,
            ) in source._openings
            if opening_start - 1e-9
            <= float(np.dot(section_point-np.asarray(source.start),
                            (np.asarray(source.end)-source.start)/source.length))
            <= opening_end + 1e-9
        )
        merged_blocked: list[list[float]] = []
        for opening_start_z, opening_end_z in blocked_intervals:
            if opening_end_z <= opening_start_z + 1e-9:
                continue
            if (
                merged_blocked
                and opening_start_z <= merged_blocked[-1][1] + 1e-9
            ):
                merged_blocked[-1][1] = max(
                    merged_blocked[-1][1], opening_end_z
                )
            else:
                merged_blocked.append([opening_start_z, opening_end_z])

        clear_intervals = []
        cursor = resolved_start_z
        for opening_start_z, opening_end_z in merged_blocked:
            if opening_start_z > cursor + 1e-9:
                clear_intervals.append((cursor, opening_start_z))
            cursor = max(cursor, opening_end_z)
        if cursor < resolved_end_z - 1e-9:
            clear_intervals.append((cursor, resolved_end_z))
        if not clear_intervals:
            return ()

        self._wall_insulation_count += 1
        annotation_name = (
            _name(name, "name")
            if name is not None
            else (
                f"{self.name} Wall Insulation "
                f"{self._wall_insulation_count}"
            )
        )
        if side == "right":
            inner_face = wall.body_offset - wall_outline_clearance
            outer_face = wall.body_offset - thickness
        else:
            inner_face = (
                wall.body_offset + wall.thickness + wall_outline_clearance
            )
            outer_face = wall.body_offset + wall.thickness + thickness
        x_min, x_max = sorted((inner_face, outer_face))
        normal_x = -tangent_y
        normal_y = tangent_x
        model = self.house.model

        section_placement = np.eye(4)
        section_placement[:3, 0] = (normal_x, normal_y, 0.0)
        section_placement[:3, 1] = (0.0, 0.0, 1.0)
        section_placement[:3, 2] = (tangent_x, tangent_y, 0.0)
        section_placement[:3, 3] = (
            float(section_point[0]),
            float(section_point[1]),
            0.0,
        )

        common_properties: dict[str, object] = {
            "HostWall": wall.GlobalId,
            "Material": material,
            "Thickness": thickness,
            "DrawnThickness": drawn_thickness,
            "WallOutlineClearance": wall_outline_clearance,
            "Side": side,
            "StartZ": resolved_start_z,
            "EndZ": resolved_end_z,
            "Segments": json.dumps(clear_intervals),
        }

        def assign_annotation_metadata(
            annotation: ifcopenshell.entity_instance,
            classes: str,
            properties: Mapping[str, object],
        ) -> None:
            annotation_pset = ifcopenshell.api.pset.add_pset(
                model,
                product=annotation,
                name="EPset_Annotation",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=annotation_pset,
                properties={"Classes": classes},
            )
            insulation_pset = ifcopenshell.api.pset.add_pset(
                model,
                product=annotation,
                name="BBIM_WallInsulation",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=insulation_pset,
                properties=dict(properties),
            )
            ifcopenshell.api.group.assign_group(
                model,
                group=self.group,
                products=[annotation],
            )

        def add_boundaries() -> None:
            boundary_curves = []
            for segment_start_z, segment_end_z in clear_intervals:
                points = (
                    (x_min, segment_start_z),
                    (x_max, segment_start_z),
                    (x_max, segment_end_z),
                    (x_min, segment_end_z),
                    (x_min, segment_start_z),
                )
                boundary_curves.append(
                    model.createIfcIndexedPolyCurve(
                        model.createIfcCartesianPointList2D(points),
                        None,
                        False,
                    )
                )
            boundary = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcAnnotation",
                name=f"{annotation_name} Boundary",
                predefined_type="LINEWORK",
            )
            insulation_pset = ifcopenshell.api.pset.add_pset(
                model, product=boundary, name="BBIM_WallInsulationBoundary",
            )
            ifcopenshell.api.pset.edit_pset(
                model, pset=insulation_pset, properties={"HostWall": wall.GlobalId},
            )
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=boundary,
                matrix=section_placement,
                is_si=True,
            )
            representation = model.createIfcShapeRepresentation(
                self.house._annotation_context,
                "Annotation",
                "GeometricCurveSet",
                [model.createIfcGeometricCurveSet(boundary_curves)],
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=boundary,
                representation=representation,
            )
            boundary_pset = ifcopenshell.api.pset.add_pset(
                model,
                product=boundary,
                name="EPset_Annotation",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=boundary_pset,
                properties={
                    "Classes": (
                        "wall-insulation wall-insulation-rockwool-boundary"
                    )
                },
            )
            ifcopenshell.api.group.assign_group(
                model,
                group=self.group,
                products=[boundary],
            )

        def add_opening_boundaries() -> None:
            if not merged_blocked:
                return
            curves = [
                model.createIfcIndexedPolyCurve(
                    model.createIfcCartesianPointList2D(
                        (
                            (outer_face, opening_start_z),
                            (outer_face, opening_end_z),
                        )
                    ),
                    None,
                    False,
                )
                for opening_start_z, opening_end_z in merged_blocked
            ]
            boundary = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcAnnotation",
                name=f"{annotation_name} Opening Boundary",
                predefined_type="LINEWORK",
            )
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=boundary,
                matrix=section_placement,
                is_si=True,
            )
            representation = model.createIfcShapeRepresentation(
                self.house._annotation_context,
                "Annotation",
                "GeometricCurveSet",
                [model.createIfcGeometricCurveSet(curves)],
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=boundary,
                representation=representation,
            )
            boundary_pset = ifcopenshell.api.pset.add_pset(
                model,
                product=boundary,
                name="EPset_Annotation",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=boundary_pset,
                properties={
                    "Classes": (
                        f"wall-insulation wall-insulation-{material}-opening "
                        "wall-insulation-opening"
                    )
                },
            )
            ifcopenshell.api.group.assign_group(
                model,
                group=self.group,
                products=[boundary],
            )

        if material == "rockwool":
            batting_inset = min(0.03, drawn_thickness * 0.1)
            batting_end_inset = 0.03
            batting_thickness = drawn_thickness - 2 * batting_inset
            batting_properties = {
                **common_properties,
                "BattingThickness": batting_thickness,
                "BattingInset": batting_inset,
                "BattingEndInset": batting_end_inset,
            }
            batting_center = (inner_face + outer_face) / 2
            annotations = []
            for segment_number, (
                segment_start_z,
                segment_end_z,
            ) in enumerate(clear_intervals, start=1):
                batting_start_z = segment_start_z + batting_end_inset
                batting_end_z = segment_end_z - batting_end_inset
                if batting_start_z >= batting_end_z - 1e-9:
                    continue
                annotation = ifcopenshell.api.root.create_entity(
                    model,
                    ifc_class="IfcAnnotation",
                    name=f"{annotation_name} {segment_number}",
                    predefined_type="BATTING",
                )
                batting_placement = np.eye(4)
                batting_placement[:3, 0] = (0.0, 0.0, 1.0)
                batting_placement[:3, 1] = (normal_x, normal_y, 0.0)
                batting_placement[:3, 2] = (
                    -tangent_x,
                    -tangent_y,
                    0.0,
                )
                batting_placement[:3, 3] = (
                    section_point[0] + normal_x * batting_center,
                    section_point[1] + normal_y * batting_center,
                    batting_start_z,
                )
                ifcopenshell.api.geometry.edit_object_placement(
                    model,
                    product=annotation,
                    matrix=batting_placement,
                    is_si=True,
                )
                representation = ifcopenshell.api.geometry.add_axis_representation(
                    model,
                    context=self.house._annotation_context,
                    axis=[
                        (0.0, 0.0),
                        (batting_end_z - batting_start_z, 0.0),
                    ],
                )
                ifcopenshell.api.geometry.assign_representation(
                    model,
                    product=annotation,
                    representation=representation,
                )
                batting_pset = ifcopenshell.api.pset.add_pset(
                    model,
                    product=annotation,
                    name="BBIM_Batting",
                )
                ifcopenshell.api.pset.edit_pset(
                    model,
                    pset=batting_pset,
                    properties={"Thickness": batting_thickness},
                )
                assign_annotation_metadata(
                    annotation,
                    "wall-insulation wall-insulation-rockwool",
                    batting_properties,
                )
                annotations.append(annotation)
            add_boundaries()
            add_opening_boundaries()
            result = tuple(annotations)
        else:
            fill_areas = []
            for segment_start_z, segment_end_z in clear_intervals:
                points = (
                    (x_min, segment_start_z),
                    (x_max, segment_start_z),
                    (x_max, segment_end_z),
                    (x_min, segment_end_z),
                    (x_min, segment_start_z),
                )
                curve = model.createIfcIndexedPolyCurve(
                    model.createIfcCartesianPointList2D(points),
                    None,
                    False,
                )
                fill_areas.append(
                    model.createIfcAnnotationFillArea(curve, None)
                )
            annotation = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcAnnotation",
                name=annotation_name,
                predefined_type="FILLAREA",
            )
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=annotation,
                matrix=section_placement,
                is_si=True,
            )
            representation = model.createIfcShapeRepresentation(
                self.house._annotation_context,
                "Annotation",
                "Annotation2D",
                fill_areas,
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=annotation,
                representation=representation,
            )
            assign_annotation_metadata(
                annotation,
                f"wall-insulation wall-insulation-{material}",
                common_properties,
            )
            add_opening_boundaries()
            result = (annotation,)

        ifcopenshell.api.pset.edit_pset(
            model,
            pset=self._drawing_pset,
            properties={"HasAnnotation": True},
        )
        return result

    def add_wall_insulation(
        self,
        wall: Wall,
        *,
        thickness: Number,
        material: str,
        side: WallSide = "right",
        start_extension: Number = 0,
        end_extension: Number = 0,
        start_x: Number | None = None,
        end_x: Number | None = None,
        start_y: Number | None = None,
        end_y: Number | None = None,
        start_z: Number | None = None,
        end_z: Number | None = None,
        name: str | None = None,
        opening_walls: Sequence[Wall] | None = None,
    ) -> tuple[ifcopenshell.entity_instance, ...]:
        """Draw opening-aware insulation outside one wall in this drawing.

        This is a drawing-only annotation and does not change the IFC wall or
        its 3D construction.  ``side`` is relative to looking from the wall's
        start towards its end and defaults to ``"right"``.  The insulation
        begins at that side's finished wall face and has the full requested
        ``thickness``.  Zero extensions resolve to 17.5 mm so perpendicular
        insulation strips meet.
        Other positive extensions continue it beyond the wall ends; negative
        extensions trim it before an end.  For horizontal walls, ``start_x``
        and ``end_x`` may instead set either endpoint in absolute model X
        coordinates.  Vertical walls similarly accept ``start_y`` and
        ``end_y``.  Coordinate endpoints follow the wall's start-to-end
        direction, including walls drawn right-to-left or top-to-bottom.  If
        the coordinates are supplied in the opposite order, they are swapped
        automatically.  In an elevation section through a perpendicular wall,
        ``start_z`` and ``end_z`` optionally set the insulation's absolute
        lower and upper elevations.  They default to the wall's bottom and
        top, and are also swapped when supplied in the opposite order.

        ``material="polystyrene"`` draws a transparent hexagonal hatch;
        ``material="xps"`` uses the same hatch with the perimeter-insulation
        pink tint; ``material="rockwool"`` draws direction-aware batting.
        All materials leave gaps for doors and windows intersected by this
        drawing's cut plane.
        In elevations, ``opening_walls`` adds openings from aligned walls on
        other storeys, allowing one continuous insulation strip across floors.
        Walls from another storey are supported when explicitly included
        with :meth:`include_element`, including projected walls below the cut.
        """
        if not isinstance(wall, Wall):
            raise TypeError("wall must be a Wall")
        if wall.file is not self.house.model or wall.storey.house is not self.house:
            raise ValueError("wall must belong to this house")
        if not self._includes_model_element(wall):
            raise ValueError("wall storey is not included in this drawing")
        thickness = _number(thickness, "thickness")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")
        # Insulation is rendered behind the wall linework, so no geometric
        # stand-off is needed to keep the wall outline visible.
        wall_outline_clearance = 0.0
        drawn_thickness = thickness
        # Keep the independent corner-closing heuristic: when no endpoint is
        # supplied, extend a strip slightly so perpendicular strips overlap.
        default_end_extension = 0.0175
        material_name = _enum(
            material,
            "material",
            {"POLYSTYRENE", "ROCKWOOL", "XPS"},
        ).lower()
        side = _enum(side, "side", {"LEFT", "RIGHT"}).lower()
        start_extension = _number(start_extension, "start_extension")
        end_extension = _number(end_extension, "end_extension")
        if self.view == "elevation":
            sources = tuple(opening_walls) if opening_walls is not None else ()
            tangent = (np.asarray(wall.end)-wall.start)/wall.length
            normal = np.array((-tangent[1], tangent[0]))
            for source in sources:
                if not isinstance(source, Wall) or source.file is not self.house.model:
                    raise ValueError("opening_walls must contain walls from this house")
                axis = (np.asarray(source.end)-source.start)/source.length
                if abs(float(axis@tangent)) < 1-1e-9 \
                        or abs(float((np.asarray(source.start)-wall.start)@normal)) > 1e-9:
                    raise ValueError("opening_walls must be aligned with the insulation host")
            if any(
                coordinate is not None
                for coordinate in (start_x, end_x, start_y, end_y)
            ):
                raise ValueError(
                    "start_x, end_x, start_y, and end_y are only supported "
                    "for plan drawings"
                )
            if start_extension != 0 or end_extension != 0:
                raise ValueError(
                    "start_extension and end_extension are only supported "
                    "for plan drawings; use start_z and end_z in elevations"
                )
            return self._add_elevation_wall_insulation(
                wall,
                thickness=thickness,
                drawn_thickness=drawn_thickness,
                wall_outline_clearance=wall_outline_clearance,
                material=material_name,
                side=side,
                start_z=start_z,
                end_z=end_z,
                name=name,
                opening_walls=sources,
            )
        if opening_walls is not None:
            raise ValueError("opening_walls is only supported for elevation insulation")
        if start_z is not None or end_z is not None:
            raise ValueError(
                "start_z and end_z are only supported for elevation drawings"
            )
        supplied_x = start_x is not None or end_x is not None
        supplied_y = start_y is not None or end_y is not None
        if supplied_x and supplied_y:
            raise ValueError("x and y insulation endpoints must not be mixed")

        delta_x = wall.end[0] - wall.start[0]
        delta_y = wall.end[1] - wall.start[1]
        if supplied_x:
            if abs(delta_y) > 1e-9:
                raise ValueError(
                    "start_x and end_x are only supported for horizontal walls"
                )
            if start_x is not None:
                if start_extension != 0:
                    raise ValueError(
                        "start_x and start_extension are alternatives"
                    )
                resolved_start_x = _number(start_x, "start_x")
                start_parameter = (
                    resolved_start_x - wall.start[0]
                ) / (delta_x / wall.length)
                start_extension = -start_parameter
            if end_x is not None:
                if end_extension != 0:
                    raise ValueError("end_x and end_extension are alternatives")
                resolved_end_x = _number(end_x, "end_x")
                end_parameter = (
                    resolved_end_x - wall.start[0]
                ) / (delta_x / wall.length)
                end_extension = end_parameter - wall.length
        elif supplied_y:
            if abs(delta_x) > 1e-9:
                raise ValueError(
                    "start_y and end_y are only supported for vertical walls"
                )
            if start_y is not None:
                if start_extension != 0:
                    raise ValueError(
                        "start_y and start_extension are alternatives"
                    )
                resolved_start_y = _number(start_y, "start_y")
                start_parameter = (
                    resolved_start_y - wall.start[1]
                ) / (delta_y / wall.length)
                start_extension = -start_parameter
            if end_y is not None:
                if end_extension != 0:
                    raise ValueError("end_y and end_extension are alternatives")
                resolved_end_y = _number(end_y, "end_y")
                end_parameter = (
                    resolved_end_y - wall.start[1]
                ) / (delta_y / wall.length)
                end_extension = end_parameter - wall.length

        if start_x is None and start_y is None and start_extension == 0:
            start_extension = default_end_extension
        if end_x is None and end_y is None and end_extension == 0:
            end_extension = default_end_extension
        segment_start = -start_extension
        segment_end = wall.length + end_extension
        if segment_start > segment_end + 1e-9 and (supplied_x or supplied_y):
            segment_start, segment_end = segment_end, segment_start
            start_extension = -segment_start
            end_extension = segment_end - wall.length
        if segment_start >= segment_end - 1e-9:
            raise ValueError(
                "insulation start must precede its end along the wall direction"
            )
        insulation_interval = (segment_start, segment_end)
        clear_intervals = self._wall_annotation_intervals(
            wall,
            start_extension=start_extension,
            end_extension=end_extension,
        )
        if not clear_intervals:
            return ()

        self._wall_insulation_count += 1
        annotation_name = (
            _name(name, "name")
            if name is not None
            else (
                f"{self.name} Wall Insulation "
                f"{self._wall_insulation_count}"
            )
        )
        if side == "right":
            wall_face_offset = -wall.body_offset + wall_outline_clearance
            inner_face = wall.body_offset - wall_outline_clearance
            outer_face = wall.body_offset - thickness
        else:
            wall_face_offset = (
                wall.body_offset + wall.thickness + wall_outline_clearance
            )
            inner_face = (
                wall.body_offset + wall.thickness + wall_outline_clearance
            )
            outer_face = wall.body_offset + wall.thickness + thickness

        model = self.house.model
        if material_name == "rockwool":
            batting_inset = min(0.03, drawn_thickness * 0.1)
            batting_end_inset = 0.03
            batting_thickness = drawn_thickness - 2 * batting_inset
            annotations = self.add_wall_batting(
                wall,
                side=side,
                thickness=batting_thickness,
                offset=wall_face_offset + batting_inset,
                start_extension=start_extension,
                end_extension=end_extension,
                segment_inset=batting_end_inset,
                name=annotation_name,
            )
            self._add_wall_insulation_boundary(
                wall,
                clear_intervals=clear_intervals,
                inner_face=inner_face,
                outer_face=outer_face,
                name=annotation_name,
            )
            self._add_wall_insulation_opening_boundary(
                wall,
                clear_intervals=clear_intervals,
                full_interval=insulation_interval,
                outer_face=outer_face,
                material=material_name,
                name=annotation_name,
            )
            for annotation in annotations:
                annotation_pset = ifcopenshell.api.pset.add_pset(
                    model,
                    product=annotation,
                    name="EPset_Annotation",
                )
                ifcopenshell.api.pset.edit_pset(
                    model,
                    pset=annotation_pset,
                    properties={
                        "Classes": (
                            "wall-insulation wall-insulation-rockwool"
                        )
                    },
                )
                insulation_pset = ifcopenshell.api.pset.add_pset(
                    model,
                    product=annotation,
                    name="BBIM_WallInsulation",
                )
                ifcopenshell.api.pset.edit_pset(
                    model,
                    pset=insulation_pset,
                    properties={
                        "HostWall": wall.GlobalId,
                        "Material": material_name,
                        "Thickness": thickness,
                        "DrawnThickness": drawn_thickness,
                        "BattingThickness": batting_thickness,
                        "BattingInset": batting_inset,
                        "BattingEndInset": batting_end_inset,
                        "WallOutlineClearance": wall_outline_clearance,
                        "Side": side,
                        "StartExtension": start_extension,
                        "EndExtension": end_extension,
                    },
                )
            return annotations

        y_min, y_max = sorted((inner_face, outer_face))
        fill_areas = []
        for segment_start, segment_end in clear_intervals:
            points = (
                (segment_start, y_min),
                (segment_end, y_min),
                (segment_end, y_max),
                (segment_start, y_max),
                (segment_start, y_min),
            )
            curve = model.createIfcIndexedPolyCurve(
                model.createIfcCartesianPointList2D(points),
                None,
                False,
            )
            fill_areas.append(model.createIfcAnnotationFillArea(curve, None))

        annotation = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=annotation_name,
            predefined_type="FILLAREA",
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=annotation,
            matrix=wall._placement(0, 0),
            is_si=True,
        )
        representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "Annotation2D",
            fill_areas,
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=annotation,
            representation=representation,
        )
        annotation_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=annotation_pset,
            properties={
                "Classes": (
                    f"wall-insulation wall-insulation-{material_name}"
                )
            },
        )
        insulation_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="BBIM_WallInsulation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=insulation_pset,
            properties={
                "HostWall": wall.GlobalId,
                "Material": material_name,
                "Thickness": thickness,
                "DrawnThickness": drawn_thickness,
                "WallOutlineClearance": wall_outline_clearance,
                "Side": side,
                "StartExtension": start_extension,
                "EndExtension": end_extension,
                "Segments": json.dumps(clear_intervals),
            },
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[annotation],
        )
        self._add_wall_insulation_opening_boundary(
            wall,
            clear_intervals=clear_intervals,
            full_interval=insulation_interval,
            outer_face=outer_face,
            material=material_name,
            name=annotation_name,
        )
        return (annotation,)

    def add_chimney_annotation(
        self,
        chimney: Chimney,
        *,
        projected: bool = False,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add the chimney body and its flue symbol to this drawing.

        If the chimney is spatially contained in a different storey, its
        GlobalId is added to this drawing's inclusion selector.  This lets one
        continuous multistorey chimney be cut in every annotated floor plan.
        ``projected=True`` draws only a plan-level location marker, with a
        dashed body outline and the flue symbol. The physical chimney is not
        included or moved, so this can show an upstairs chimney on a lower plan.
        """
        self._require_plan_view("add_chimney_annotation")
        if not isinstance(chimney, Chimney):
            raise TypeError("chimney must be a Chimney created by Storey.chimney")
        if chimney.file is not self.house.model:
            raise ValueError("chimney must belong to this house")
        if not isinstance(projected, bool):
            raise TypeError("projected must be a boolean")
        if chimney.id() in self._annotated_chimneys:
            raise ValueError("chimney already has an annotation in this drawing")

        chimney_storey = ifcopenshell.util.element.get_container(chimney)
        if not projected and not self._includes_storey_element(chimney_storey):
            self._include_model_element(chimney)

        annotation_name = (
            _name(name, "name")
            if name is not None
            else f"{self.name} {chimney.Name} Flue Symbol"
        )
        placement = chimney.placement.copy()
        if projected:
            placement[2, 3] = self._annotation_frame(chimney.center, "add_chimney_annotation")[2, 3]
            x, y = chimney.center
            half_x, half_y = chimney.width/2, chimney.depth/2
            self.add_rectangle(
                (x-half_x, y-half_y), (x+half_x, y+half_y), style="dashed",
                name=f"{annotation_name} Projected Body",
            )
        model = self.house.model
        radius = chimney.flue_diameter / 2
        circle_points = [
            (
                radius * cos(radians(index * 360 / 32)),
                radius * sin(radians(index * 360 / 32)),
            )
            for index in range(33)
        ]

        fill = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{annotation_name} Fill",
            predefined_type="FILLAREA",
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=fill,
            matrix=placement,
            is_si=True,
        )
        fill_points = [
            (
                radius * cos(radians(45 + index * 180 / 16)),
                radius * sin(radians(45 + index * 180 / 16)),
            )
            for index in range(17)
        ]
        fill_points.append(fill_points[0])
        fill_curve = model.createIfcIndexedPolyCurve(
            model.createIfcCartesianPointList2D(fill_points),
            None,
            False,
        )
        fill_area = model.createIfcAnnotationFillArea(fill_curve, None)
        fill_representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "Annotation2D",
            [fill_area],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=fill,
            representation=fill_representation,
        )
        fill_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=fill,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=fill_pset,
            properties={"Classes": "chimney-flue-fill"},
        )

        outline = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=annotation_name,
            predefined_type="LINEWORK",
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=outline,
            matrix=placement,
            is_si=True,
        )
        outline_curve = model.createIfcIndexedPolyCurve(
            model.createIfcCartesianPointList2D(circle_points),
            None,
            False,
        )
        outline_representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "GeometricCurveSet",
            [model.createIfcGeometricCurveSet([outline_curve])],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=outline,
            representation=outline_representation,
        )
        outline_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=outline,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=outline_pset,
            properties={"Classes": "chimney-flue"},
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[fill, outline],
        )
        self._annotated_chimneys.add(chimney.id())
        return outline

    def add_stair_annotation(
        self,
        stair: Stair | CustomStair,
        *,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add a conventional plan symbol for ``stair`` to this drawing only.

        A straight stair receives its outline and tread lines. Walking routes
        are drawn separately so one route can span flights and landings.
        A custom stair receives the outline of each
        explicitly supplied tread; no walking direction is inferred from an
        arbitrary layout.  If the stair belongs to a different storey, its
        model elements are explicitly included so their projected structural
        outline remains visible behind the symbol.  This does not alter the
        stair's 3D representation or spatial storey.
        """
        self._require_plan_view("add_stair_annotation")
        if not isinstance(stair, (Stair, CustomStair)):
            raise TypeError(
                "stair must be created by Storey.stair or Storey.custom_stair"
            )
        if stair.file is not self.house.model:
            raise ValueError("stair must belong to this house")
        if stair.id() in self._annotated_stairs:
            raise ValueError("stair already has an annotation in this drawing")

        stair_storey = ifcopenshell.util.element.get_container(stair)
        if not self._includes_storey_element(stair_storey):
            if isinstance(stair, CustomStair):
                for component in stair.components:
                    self._include_model_element(component)
            else:
                self._include_model_element(stair.flight)
                for component in getattr(stair, "components", ()):
                    self._include_model_element(component)

        annotation_name = (
            _name(name, "name")
            if name is not None
            else f"{self.name} {stair.Name} Plan Symbol"
        )
        model = self.house.model
        annotation = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=annotation_name,
            predefined_type="LINEWORK",
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=annotation,
            matrix=stair.placement.copy(),
            is_si=True,
        )

        if isinstance(stair, CustomStair):
            polylines = [
                [*polygon, polygon[0]]
                for polygon in stair.step_polygons
            ]
        else:
            half_width = stair.width / 2
            tread_length = stair.tread_length
            polylines = [
                [
                    (0.0, -half_width),
                    (stair.length, -half_width),
                    (stair.length, half_width),
                    (0.0, half_width),
                    (0.0, -half_width),
                ]
            ]
            for tread in range(1, stair.treads):
                x = tread * tread_length
                polylines.append([(x, -half_width), (x, half_width)])

        curves = []
        for points in polylines:
            point_list = model.createIfcCartesianPointList2D(points)
            curves.append(model.createIfcIndexedPolyCurve(point_list, None, False))
        representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "GeometricCurveSet",
            [model.createIfcGeometricCurveSet(curves)],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=annotation,
            representation=representation,
        )
        annotation_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=annotation_pset,
            properties={"Classes": "stair dashed"},
        )

        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[annotation],
        )
        self._annotated_stairs.add(stair.id())
        return annotation

    def add_stair_landing_annotation(
        self,
        landing: ifcopenshell.entity_instance,
        *,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add a dashed plan outline of an existing stair landing.

        The annotation copies the rectangular footprint created by
        :meth:`Storey.stair_landing` and belongs only to this drawing.  It
        also includes the landing body when it belongs to another storey,
        without moving it from its original spatial storey.
        """
        self._require_plan_view("add_stair_landing_annotation")
        if (
            not isinstance(landing, ifcopenshell.entity_instance)
            or not landing.is_a("IfcSlab")
            or landing.PredefinedType != "LANDING"
        ):
            raise TypeError(
                "landing must be an IfcSlab created by Storey.stair_landing"
            )
        if landing.file is not self.house.model:
            raise ValueError("landing must belong to this house")
        if landing.id() in self._annotated_stair_landings:
            raise ValueError(
                "stair landing already has an annotation in this drawing"
            )

        landing_storey = ifcopenshell.util.element.get_container(landing)
        if not self._includes_storey_element(landing_storey):
            self._include_model_element(landing)

        body = ifcopenshell.util.representation.get_representation(
            landing,
            "Model",
            "Body",
            "MODEL_VIEW",
        )
        solid = next(
            (item for item in body.Items if item.is_a("IfcExtrudedAreaSolid")),
            None,
        ) if body is not None else None
        outer_curve = (
            getattr(getattr(solid, "SweptArea", None), "OuterCurve", None)
            if solid is not None
            else None
        )
        point_list = getattr(outer_curve, "Points", None)
        coordinates = getattr(point_list, "CoordList", None)
        if coordinates is None or len(coordinates) < 3:
            raise ValueError("stair landing must have a polygonal body footprint")

        annotation_name = (
            _name(name, "name")
            if name is not None
            else f"{self.name} {landing.Name} Plan Symbol"
        )
        model = self.house.model
        annotation = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=annotation_name,
            predefined_type="LINEWORK",
        )
        placement = ifcopenshell.util.placement.get_local_placement(
            landing.ObjectPlacement
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=annotation,
            matrix=placement,
            is_si=True,
        )

        outline_points = [*coordinates, coordinates[0]]
        annotation_points = model.createIfcCartesianPointList2D(outline_points)
        outline = model.createIfcIndexedPolyCurve(annotation_points, None, False)
        representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "GeometricCurveSet",
            [model.createIfcGeometricCurveSet([outline])],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=annotation,
            representation=representation,
        )
        annotation_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=annotation_pset,
            properties={"Classes": "stair-landing dashed"},
        )
        ifcopenshell.api.group.assign_group(
            model,
            group=self.group,
            products=[annotation],
        )
        self._annotated_stair_landings.add(landing.id())
        return annotation

    def _fit_door_plan_symbols_below_cut(self) -> None:
        """Keep raised 2D door symbols visible in low plan cuts without moving the doors."""
        if self.view != "plan":
            return
        for door in self.house.model.by_type("IfcDoor"):
            if not self._includes_door(door) or not door.OverallHeight:
                continue
            bottom = float(ifcopenshell.util.placement.get_local_placement(door.ObjectPlacement)[2, 3])
            if not bottom+.012 < self.z < bottom+float(door.OverallHeight):
                continue
            plan = ifcopenshell.util.representation.get_representation(door, "Plan", "Body", "PLAN_VIEW")
            if plan is None:
                continue
            for item in plan.Items:
                if not item.is_a("IfcMappedItem"):
                    continue
                origin = item.MappingTarget.LocalOrigin.Coordinates
                # Bonsai's camera also clips the first 2 mm below the cut.
                maximum_height = self.z-bottom-.01
                if len(origin) == 3 and origin[2] > maximum_height:
                    item.MappingTarget.LocalOrigin.Coordinates = (origin[0], origin[1], maximum_height)

    def render(
        self,
        output: str | PathLike[str],
        *,
        png: bool = False,
        png_dpi: Number = 200,
        pdf: str | PathLike[str] | None = None,
        paper: str = "A4",
        orientation: str = "landscape",
        margin: Number = 10,
        title: str | None = None,
        tables: bool = True,
        blender: str | PathLike[str] = "blender",
        inkscape: str | PathLike[str] = "inkscape",
        stylesheet: str | PathLike[str] | None = None,
    ) -> Path:
        """Render SVG and optionally PNG/PDF through Blender/Bonsai and Inkscape.

        ``pdf`` is an output path or None. PDFs default to A4 landscape with
        10 mm margins, centring the completed drawing without changing its
        scale. Oversized drawings raise ValueError rather than being shrunk.
        A title_block.json beside the output SVG adds a project title block
        to the PDF; compact plans move left to leave space for it, using a
        5 mm left margin. The SVG's own geometry and layout remain unchanged.
        The complete paper sheet is also saved beside the PDF in
        ``src/<PDF filename stem>.svg`` and used for the PDF export.
        A compact title is added to SVG, PNG and PDF. If omitted, use the PDF
        filename stem (or SVG filename stem when pdf=None). The title adds a
        10 mm header without rescaling geometry and appends the drawing scale,
        e.g. "Krov 1:100"; png_dpi affects only PNG.
        Also writes <output stem>.dimensions.tsv, mapping rendered linear
        dimension labels to their Python call sites and original endpoints.
        ``tables=False`` hides the right panel without dropping timber styles
        or changing the drawing's persisted schedule definitions.
        """
        if self.house._ifc_path is None:
            raise RuntimeError("write the house before rendering a drawing")
        _drawing_pdf_options(pdf, paper, orientation, margin)
        if not isinstance(tables, bool):
            raise TypeError("tables must be a boolean")
        if title is not None:
            title = _name(title, "title")

        output_path = Path(output)
        absolute_output = output_path.resolve()
        stylesheet_path = (
            Path(stylesheet)
            if stylesheet is not None
            else Path(__file__).resolve().parent / "bonsai_scripts" / "assets" / "plan.css"
        ).resolve()
        if not stylesheet_path.is_file():
            raise FileNotFoundError(f"drawing stylesheet not found: {stylesheet_path}")

        ifcopenshell.api.document.edit_reference(
            self.house.model,
            reference=self.document,
            attributes={"Location": str(absolute_output)},
        )
        ifcopenshell.api.pset.edit_pset(
            self.house.model,
            pset=self._drawing_pset,
            properties={"Stylesheet": str(stylesheet_path)},
        )
        self._fit_door_plan_symbols_below_cut()
        self.house._write_model(self.house._ifc_path)
        return _render_existing_drawing(
            self.house._ifc_path,
            self.element.GlobalId,
            output_path,
            png=png,
            png_dpi=png_dpi,
            blender=blender,
            inkscape=inkscape,
            pdf=pdf,
            paper=paper,
            orientation=orientation,
            margin=margin,
            title=title,
            tables=tables,
        )


class Beam(ifcopenshell.entity_instance):
    """A rectangular ``IfcBeam`` spanning two world-coordinate points."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        storey: Storey,
        *,
        start: tuple[float, float, float],
        end: tuple[float, float, float],
        size: tuple[float, float],
        length: float,
        kind: str,
        material_name: str,
        rotation: float,
        height_axis: tuple[float, float, float],
        cuts: tuple[PlaneCut, ...],
        placement: np.ndarray,
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "storey", storey)
        object.__setattr__(self, "start", start)
        object.__setattr__(self, "end", end)
        object.__setattr__(self, "size", size)
        object.__setattr__(self, "width", size[0])
        object.__setattr__(self, "height", size[1])
        object.__setattr__(self, "length", length)
        object.__setattr__(self, "kind", kind)
        object.__setattr__(self, "material_name", material_name)
        object.__setattr__(self, "rotation", rotation)
        object.__setattr__(self, "height_axis", height_axis)
        object.__setattr__(self, "cuts", cuts)
        object.__setattr__(self, "placement", placement)

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this beam as its underlying IFC entity."""
        return self

    def finished_length(self) -> float:
        """Return the finished solid's extent along the beam axis in metres.

        Unlike :attr:`length`, this includes all Boolean clipping planes.  The
        tessellation can retain unused vertices from the uncut source solid,
        so only vertices referenced by a finished face are considered.
        """
        settings = ifcopenshell.geom.settings()
        settings.set(settings.USE_WORLD_COORDS, True)
        shape = ifcopenshell.geom.create_shape(settings, self)
        vertices = np.asarray(shape.geometry.verts, dtype=float).reshape(-1, 3)
        faces = np.asarray(shape.geometry.faces, dtype=int)
        if faces.size == 0:
            raise ValueError(f'beam "{self.Name}" has no finished faces')
        used_vertices = vertices[np.unique(faces)]
        placement = ifcopenshell.util.placement.get_local_placement(
            self.ObjectPlacement
        )
        axis = np.asarray(placement[:3, 0], dtype=float)
        axis_length = float(np.linalg.norm(axis))
        if axis_length <= 1e-12:
            raise ValueError(f'beam "{self.Name}" has no usable axis')
        axial_positions = used_vertices @ (axis / axis_length)
        return float(np.ptp(axial_positions))


class Girder(Beam):
    """A concrete IfcBeam with an embedded steel building-element part."""

    def __init__(self, concrete: Beam, steel: ifcopenshell.entity_instance, section: HEBSection):
        super().__init__(concrete, concrete.storey, start=concrete.start, end=concrete.end,
            size=concrete.size, length=concrete.length, kind=concrete.kind,
            material_name=concrete.material_name, rotation=concrete.rotation,
            height_axis=concrete.height_axis, cuts=concrete.cuts, placement=concrete.placement)
        object.__setattr__(self, "steel", steel)
        object.__setattr__(self, "heb_section", section)

    @property
    def concrete(self):
        return self


class FacadeLayer(ifcopenshell.entity_instance):
    """One opening-aware ``IfcCovering`` used as exterior cladding."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        wall: Wall,
        *,
        side: str,
        offset: float,
        thickness: float,
        start_height: float,
        height: float,
        outline: tuple[tuple[float, float], ...] | None = None,
        length: float,
        start_extension: float,
        end_extension: float,
        material_name: str,
        trim_openings: bool,
        opening_walls: tuple[Wall, ...],
        space_before_openings: float,
        space_after_openings: float,
        space_above_openings: float,
        space_below_openings: float,
        openings: tuple[ifcopenshell.entity_instance, ...],
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "wall", wall)
        object.__setattr__(self, "storey", wall.storey)
        object.__setattr__(self, "side", side)
        object.__setattr__(self, "offset", offset)
        object.__setattr__(self, "thickness", thickness)
        object.__setattr__(self, "start_height", start_height)
        object.__setattr__(self, "height", height)
        object.__setattr__(self, "outline", outline)
        object.__setattr__(self, "length", length)
        object.__setattr__(self, "start_extension", start_extension)
        object.__setattr__(self, "end_extension", end_extension)
        object.__setattr__(self, "material_name", material_name)
        object.__setattr__(self, "trim_openings", trim_openings)
        object.__setattr__(self, "opening_walls", opening_walls)
        object.__setattr__(self, "space_before_openings", space_before_openings)
        object.__setattr__(self, "space_after_openings", space_after_openings)
        object.__setattr__(self, "space_above_openings", space_above_openings)
        object.__setattr__(self, "space_below_openings", space_below_openings)
        object.__setattr__(self, "openings", openings)

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this layer as its underlying IFC covering."""
        return self


class HorizontalFrame(ifcopenshell.entity_instance):
    """An ``IfcElementAssembly`` of horizontal wall-spanning laths."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        wall: Wall,
        *,
        side: str,
        offset: float,
        width: float,
        depth: float,
        gap: float,
        length: float,
        lath_offsets: tuple[float, ...],
        lath_positions: tuple[float, ...],
        start_extension: float,
        end_extension: float,
        trim_openings: bool,
        space_before_openings: float,
        space_after_openings: float,
        space_above_openings: float,
        space_below_openings: float,
        insulation_material: str | None,
        insulation_blocks: tuple[ifcopenshell.entity_instance, ...],
        members: tuple[ifcopenshell.entity_instance, ...],
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "wall", wall)
        object.__setattr__(self, "storey", wall.storey)
        object.__setattr__(self, "side", side)
        object.__setattr__(self, "offset", offset)
        object.__setattr__(self, "width", width)
        object.__setattr__(self, "depth", depth)
        object.__setattr__(self, "gap", gap)
        object.__setattr__(self, "length", length)
        object.__setattr__(self, "lath_offsets", lath_offsets)
        object.__setattr__(self, "lath_positions", lath_positions)
        object.__setattr__(self, "start_extension", start_extension)
        object.__setattr__(self, "end_extension", end_extension)
        object.__setattr__(self, "trim_openings", trim_openings)
        object.__setattr__(self, "space_before_openings", space_before_openings)
        object.__setattr__(self, "space_after_openings", space_after_openings)
        object.__setattr__(self, "space_above_openings", space_above_openings)
        object.__setattr__(self, "space_below_openings", space_below_openings)
        object.__setattr__(self, "insulation_material", insulation_material)
        object.__setattr__(self, "insulation_blocks", insulation_blocks)
        object.__setattr__(self, "members", members)

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this frame as its underlying IFC assembly."""
        return self


class VerticalFrame(ifcopenshell.entity_instance):
    """An ``IfcElementAssembly`` of regularly spaced vertical laths."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        wall: Wall,
        *,
        side: str,
        offset: float,
        width: float,
        depth: float,
        start_height: float,
        height: float,
        gap: float,
        lath_offsets: tuple[float, ...],
        lath_positions: tuple[float, ...],
        space_before_openings: float,
        space_after_openings: float,
        space_above_openings: float,
        space_below_openings: float,
        insulation_material: str | None,
        insulation_blocks: tuple[ifcopenshell.entity_instance, ...],
        members: tuple[ifcopenshell.entity_instance, ...],
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "wall", wall)
        object.__setattr__(self, "storey", wall.storey)
        object.__setattr__(self, "side", side)
        object.__setattr__(self, "offset", offset)
        object.__setattr__(self, "width", width)
        object.__setattr__(self, "depth", depth)
        object.__setattr__(self, "start_height", start_height)
        object.__setattr__(self, "height", height)
        object.__setattr__(self, "gap", gap)
        object.__setattr__(self, "lath_offsets", lath_offsets)
        object.__setattr__(self, "lath_positions", lath_positions)
        object.__setattr__(self, "space_before_openings", space_before_openings)
        object.__setattr__(self, "space_after_openings", space_after_openings)
        object.__setattr__(self, "space_above_openings", space_above_openings)
        object.__setattr__(self, "space_below_openings", space_below_openings)
        object.__setattr__(self, "insulation_material", insulation_material)
        object.__setattr__(self, "insulation_blocks", insulation_blocks)
        object.__setattr__(self, "members", members)

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this frame as its underlying IFC assembly."""
        return self


class Roof(ifcopenshell.entity_instance):
    """An ``IfcRoof`` aggregate containing planes and other roof elements."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        storey: Storey,
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "storey", storey)
        object.__setattr__(self, "_planes", [])
        object.__setattr__(self, "_openings", [])

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this roof as its underlying IFC entity."""
        return self

    @property
    def planes(self) -> tuple[RoofPlane, ...]:
        """Return the coordinate planes created beneath this roof."""
        return tuple(self._planes)

    @property
    def openings(self) -> tuple[RoofOpening, ...]:
        """Return the absolute-XY openings registered on this roof."""
        return tuple(self._openings)

    def layer_vertical_extent(
        self, material: str, *, x: Number, y: Number,
    ) -> tuple[float, float]:
        """Return the lowest/highest layer faces at model XY, in absolute Z.

        Intersects the actual IFC solids, including horizontal ceiling parts,
        clipping planes and openings. Coordinates use the source model's
        unmirrored convention, like the other modelling helpers. Raises if
        no layer of the requested material exists at that point.
        """
        material = _name(material, "material")
        x, y = _number(x, "x"), _number(y, "y")
        layers = [
            element for plane in self.planes for element in plane.elements
            if isinstance(element, RoofLayer) and element.material_name == material
        ]
        if not layers:
            raise ValueError(f"roof has no layers of material {material!r}")
        # Uncut source bounds safely enclose the finished geometry, even for
        # roofs below Z=0. Offsets/thickness are measured normal to each plane.
        heights = [
            layer.plane.to_world((local_x, local_y, local_z))[2]
            for layer in layers for local_x, local_y in layer.outline
            for local_z in (layer.z_offset, layer.z_offset + layer.thickness)
        ]
        ray_bottom, ray_top = min(heights) - 1, max(heights) + 1
        settings = ifcopenshell.geom.settings()
        settings.set("iterator-output", ifcopenshell.ifcopenshell_wrapper.NATIVE)
        tree = ifcopenshell.geom.tree()
        for layer in layers:
            tree.add_element(ifcopenshell.geom.create_shape(settings, layer))
        hits = tree.select_ray(
            (x, y, ray_bottom), (0.0, 0.0, 1.0), ray_top - ray_bottom,
        )
        if not hits:
            raise ValueError(f"no {material!r} roof layer at ({x:g}, {y:g})")
        levels = [ray_bottom + hit.distance for hit in hits]
        return min(levels), max(levels)

    def add_opening(
        self,
        name: str | None = None,
        *,
        rectangle: Sequence[Point],
        trimmers: bool = True,
        vertical: bool = False,
    ) -> RoofOpening:
        """Cut a roof-normal or vertical void through roof-plane parts.

        ``rectangle`` contains two opposite corners in absolute global XY
        coordinates where the void crosses each roof plane's local-Z-zero
        datum. Its order does not matter. A separate opening is created for
        every intersecting slab or beam, because IFC permits an opening to
        void only one building element. It follows the host roof normal by
        default, or global Z with ``vertical=True``.

        Openings are also applied to roof-plane elements created later, so an
        opening may be registered before or after the roof build-up.
        ``trimmers`` records whether downstream roof framing should add the
        pair of headers at the opening ends; it does not affect the void.
        ``vertical=True`` keeps the absolute XY footprint at every height,
        suitable for a chimney shaft rather than a slope-aligned roof window.
        """
        opening_name = (
            _name(name, "name")
            if name is not None
            else f"Roof Opening {len(self._openings) + 1}"
        )
        if any(opening.name == opening_name for opening in self._openings):
            raise ValueError(
                f'roof opening name already exists: "{opening_name}"'
            )
        if not isinstance(trimmers, bool):
            raise TypeError("trimmers must be a boolean")
        if not isinstance(vertical, bool):
            raise TypeError("vertical must be a boolean")
        if isinstance(rectangle, (str, bytes)):
            raise TypeError("rectangle must contain exactly two opposite corners")
        try:
            supplied_corners = list(rectangle)
        except TypeError as error:
            raise TypeError(
                "rectangle must contain exactly two opposite corners"
            ) from error
        if len(supplied_corners) != 2:
            raise TypeError("rectangle must contain exactly two opposite corners")
        first = _point(supplied_corners[0], "rectangle corner 1")
        second = _point(supplied_corners[1], "rectangle corner 2")
        x_min, x_max = sorted((first[0], second[0]))
        y_min, y_max = sorted((first[1], second[1]))
        if isclose(x_min, x_max, abs_tol=1e-9) or isclose(
            y_min, y_max, abs_tol=1e-9
        ):
            raise ValueError("rectangle must have a non-zero width and depth")
        rectangle_bounds = ((x_min, y_min), (x_max, y_max))
        for existing in self._openings:
            (existing_x_min, existing_y_min), (
                existing_x_max,
                existing_y_max,
            ) = existing.rectangle
            if (
                x_min < existing_x_max - 1e-9
                and existing_x_min < x_max - 1e-9
                and y_min < existing_y_max - 1e-9
                and existing_y_min < y_max - 1e-9
            ):
                raise ValueError("roof opening overlaps another opening")

        opening = RoofOpening(
            opening_name,
            rectangle_bounds,
            roof=self,
            trimmers=trimmers,
            vertical=vertical,
        )
        self._openings.append(opening)
        for plane in self._planes:
            for element in plane.elements:
                self._apply_opening(opening, element, plane=plane)
        return opening

    def _apply_openings(
        self,
        element: ifcopenshell.entity_instance,
        *,
        plane: RoofPlane,
    ) -> None:
        """Apply every registered roof opening to one completed roof part."""
        for opening in self._openings:
            self._apply_opening(opening, element, plane=plane)

    def _apply_opening(
        self,
        roof_opening: RoofOpening,
        element: ifcopenshell.entity_instance,
        *,
        plane: RoofPlane,
    ) -> None:
        """Create one host-specific roof-normal or vertical opening."""
        if element in roof_opening.lining:
            return
        if any(
            void.RelatedOpeningElement in roof_opening.elements
            for void in (element.HasOpenings or ())
        ):
            return
        body = ifcopenshell.util.representation.get_representation(
            element,
            "Model",
            "Body",
            "MODEL_VIEW",
        )
        if body is None:
            return

        settings = ifcopenshell.geom.settings()
        settings.set(settings.USE_WORLD_COORDS, True)
        try:
            shape = ifcopenshell.geom.create_shape(settings, element)
        except RuntimeError:
            return
        vertices = np.asarray(shape.geometry.verts, dtype=float).reshape((-1, 3))
        if not len(vertices):
            return

        if roof_opening.vertical:
            # Clipped solids can retain unused source vertices; never create
            # shafts through another slope solely because of that overshoot.
            faces = np.asarray(shape.geometry.faces, dtype=int)
            if not faces.size:
                return
            local_vertices = vertices[np.unique(faces)]
        else:
            inverse_plane = np.linalg.inv(plane.coordinate_matrix)
            homogeneous_vertices = np.column_stack(
                (vertices, np.ones(len(vertices), dtype=float))
            )
            local_vertices = (inverse_plane @ homogeneous_vertices.T).T[:, :3]
        minimum = local_vertices.min(axis=0)
        maximum = local_vertices.max(axis=0)
        (x_min, y_min), (x_max, y_max) = roof_opening.rectangle
        rectangle_points = (
            (x_min, y_min),
            (x_max, y_min),
            (x_max, y_max),
            (x_min, y_max),
        )
        opening_outline = (rectangle_points if roof_opening.vertical else
                           tuple(plane.to_local_xy(point) for point in rectangle_points))
        opening_x_min = min(point[0] for point in opening_outline)
        opening_x_max = max(point[0] for point in opening_outline)
        opening_y_min = min(point[1] for point in opening_outline)
        opening_y_max = max(point[1] for point in opening_outline)
        tolerance = 1e-9
        if (
            maximum[0] <= opening_x_min + tolerance
            or opening_x_max <= minimum[0] + tolerance
            or maximum[1] <= opening_y_min + tolerance
            or opening_y_max <= minimum[1] + tolerance
        ):
            return

        overlap = 0.05
        opening_bottom = float(minimum[2]) - overlap
        opening_height = float(maximum[2] - minimum[2]) + 2 * overlap
        model = self.file
        opening = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcOpeningElement",
            name=f"{roof_opening.name} - {element.Name or element.is_a()}",
            predefined_type="OPENING",
        )
        opening.ObjectType = "ROOF_OPENING"
        representation = ifcopenshell.api.geometry.add_slab_representation(
            model,
            context=self.storey.house._body_context,
            depth=opening_height,
            polyline=tuple(
                (local_x, (1 if roof_opening.vertical else plane.geometry_y_sign) * local_y)
                for local_x, local_y in opening_outline
            ),
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=opening,
            representation=representation,
        )
        ifcopenshell.api.feature.add_feature(
            model,
            feature=opening,
            element=element,
        )
        placement = np.eye(4) if roof_opening.vertical else plane.placement.copy()
        placement[:3, 3] = ((0.0, 0.0, opening_bottom) if roof_opening.vertical else
                          plane.to_world((0.0, 0.0, opening_bottom)))
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=opening,
            matrix=placement,
            is_si=True,
        )
        pset = ifcopenshell.api.pset.add_pset(
            model,
            product=opening,
            name="BBIM_RoofOpening",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=pset,
            properties={
                "Roof": self.GlobalId,
                "RoofPlane": plane.GlobalId,
                "Rectangle": json.dumps(roof_opening.rectangle),
                "Host": element.GlobalId,
                "Trimmers": roof_opening.trimmers,
                "Vertical": roof_opening.vertical,
            },
        )
        roof_opening._elements.append(opening)

    def add(
        self,
        *elements: ifcopenshell.entity_instance,
    ) -> ifcopenshell.entity_instance:
        """Aggregate existing IFC elements beneath this roof."""
        if not elements:
            raise ValueError("roof.add requires at least one element")
        normalised = []
        for index, element in enumerate(elements, start=1):
            if not isinstance(element, ifcopenshell.entity_instance) or not element.is_a(
                "IfcElement"
            ):
                raise TypeError(f"element {index} must be an IfcElement")
            if element.file is not self.file:
                raise ValueError(f"element {index} must belong to this house")
            if element == self:
                raise ValueError("a roof cannot aggregate itself")
            normalised.append(element)
        return ifcopenshell.api.aggregate.assign_object(
            self.file,
            products=normalised,
            relating_object=self,
        )

    def plane(
        self,
        name: str,
        *,
        points: Sequence[Point3D],
        cuts: Sequence[PlaneCut] | None = None,
    ) -> RoofPlane:
        """Create a roof-local frame from three global points.

        The first point is the origin, the second defines local positive X,
        and the third defines the roof plane and approximate positive Y.  Y is
        orthogonalised against X.  The perpendicular offset axis is flipped
        when necessary so positive local Z always has a positive global Z
        component, without changing the supplied X or Y directions.  ``cuts``
        are global three-point planes inherited by elements created through
        the returned plane.
        """
        plane_name = _name(name, "name")
        if any(plane.Name == plane_name for plane in self._planes):
            raise ValueError(f'roof plane name already exists: "{plane_name}"')
        if isinstance(points, (str, bytes)):
            raise TypeError("points must contain exactly three points")
        try:
            supplied_points = list(points)
        except TypeError as error:
            raise TypeError("points must contain exactly three points") from error
        if len(supplied_points) != 3:
            raise TypeError("points must contain exactly three points")
        origin, x_point, y_point = (
            _point_3d(point, f"point {index}")
            for index, point in enumerate(supplied_points, start=1)
        )
        origin_vector = np.array(origin, dtype=float)
        x_direction = np.array(x_point, dtype=float) - origin_vector
        x_length = float(np.linalg.norm(x_direction))
        if x_length <= 1e-9:
            raise ValueError("the first and second roof plane points must differ")
        x_axis = x_direction / x_length
        y_hint = np.array(y_point, dtype=float) - origin_vector
        raw_z_axis = np.cross(x_axis, y_hint)
        z_length = float(np.linalg.norm(raw_z_axis))
        if z_length <= 1e-9:
            raise ValueError("roof plane points must not be collinear")
        raw_z_axis /= z_length
        y_axis = np.cross(raw_z_axis, x_axis)
        y_axis /= np.linalg.norm(y_axis)
        if abs(float(raw_z_axis[2])) <= 1e-9:
            raise ValueError(
                "roof plane must have a normal with a non-zero global Z component"
            )
        normal_flipped = bool(raw_z_axis[2] < 0)
        z_axis = -raw_z_axis if normal_flipped else raw_z_axis
        geometry_y_sign = -1.0 if normal_flipped else 1.0

        # IFC placements must remain right-handed.  If the user-defined
        # X/Y directions yield a downward normal, reflect geometry's local Y
        # while preserving the user coordinate transform separately.
        placement = np.eye(4)
        placement[:3, 0] = x_axis
        placement[:3, 1] = geometry_y_sign * y_axis
        placement[:3, 2] = z_axis
        placement[:3, 3] = origin_vector
        coordinate_matrix = np.eye(4)
        coordinate_matrix[:3, 0] = x_axis
        coordinate_matrix[:3, 1] = y_axis
        coordinate_matrix[:3, 2] = z_axis
        coordinate_matrix[:3, 3] = origin_vector
        normalised_cuts = _plane_cuts(cuts)

        assembly = ifcopenshell.api.root.create_entity(
            self.file,
            ifc_class="IfcElementAssembly",
            name=plane_name,
            predefined_type="USERDEFINED",
        )
        assembly.ObjectType = "ROOF_PLANE"
        assembly.AssemblyPlace = "SITE"
        ifcopenshell.api.aggregate.assign_object(
            self.file,
            products=[assembly],
            relating_object=self,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            self.file,
            product=assembly,
            matrix=placement,
            is_si=True,
        )
        pset = ifcopenshell.api.pset.add_pset(
            self.file,
            product=assembly,
            name="BBIM_RoofPlane",
        )
        ifcopenshell.api.pset.edit_pset(
            self.file,
            pset=pset,
            properties={
                "Points": json.dumps((origin, x_point, y_point)),
                "Cuts": json.dumps(normalised_cuts),
                "NormalFlipped": normal_flipped,
            },
        )
        plane = RoofPlane(
            assembly,
            self,
            points=(origin, x_point, y_point),
            cuts=normalised_cuts,
            placement=placement,
            coordinate_matrix=coordinate_matrix,
            normal_flipped=normal_flipped,
        )
        self._planes.append(plane)
        return plane


class RoofPlane(ifcopenshell.entity_instance):
    """An IFC assembly providing a local coordinate frame for one roof slope."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        roof: Roof,
        *,
        points: tuple[
            tuple[float, float, float],
            tuple[float, float, float],
            tuple[float, float, float],
        ],
        cuts: tuple[PlaneCut, ...],
        placement: np.ndarray,
        coordinate_matrix: np.ndarray,
        normal_flipped: bool,
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "roof", roof)
        object.__setattr__(self, "storey", roof.storey)
        object.__setattr__(self, "points", points)
        object.__setattr__(self, "origin", points[0])
        object.__setattr__(self, "cuts", cuts)
        object.__setattr__(self, "placement", placement)
        object.__setattr__(self, "coordinate_matrix", coordinate_matrix)
        object.__setattr__(self, "normal_flipped", normal_flipped)
        object.__setattr__(self, "geometry_y_sign", -1.0 if normal_flipped else 1.0)
        object.__setattr__(self, "_elements", [])
        object.__setattr__(
            self,
            "x_axis",
            tuple(float(v) for v in coordinate_matrix[:3, 0]),
        )
        object.__setattr__(
            self,
            "y_axis",
            tuple(float(v) for v in coordinate_matrix[:3, 1]),
        )
        object.__setattr__(
            self,
            "z_axis",
            tuple(float(v) for v in coordinate_matrix[:3, 2]),
        )

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this roof plane as its underlying IFC assembly."""
        return self

    @property
    def elements(self) -> tuple[ifcopenshell.entity_instance, ...]:
        """Return physical elements created or added in this roof plane."""
        return tuple(self._elements)

    def to_world(self, point: Point3D) -> tuple[float, float, float]:
        """Transform a local XYZ point into global coordinates."""
        local = _point_3d(point, "point")
        world = self.coordinate_matrix @ np.array((*local, 1.0), dtype=float)
        return tuple(float(value) for value in world[:3])

    def to_local(self, point: Point3D) -> tuple[float, float, float]:
        """Transform a global XYZ point into this plane's coordinates."""
        world = _point_3d(point, "point")
        local = np.linalg.inv(self.coordinate_matrix) @ np.array(
            (*world, 1.0), dtype=float
        )
        return tuple(float(value) for value in local[:3])

    def to_local_xy(self, point: Point) -> tuple[float, float]:
        """Map global XY onto this roof plane's local-Z-zero surface."""
        world_x, world_y = _point(point, "point")
        projected_axes = self.coordinate_matrix[:2, :2]
        local_xy = np.linalg.solve(
            projected_axes,
            np.array(
                (world_x - self.origin[0], world_y - self.origin[1]),
                dtype=float,
            ),
        )
        return float(local_xy[0]), float(local_xy[1])

    def add(
        self,
        *elements: ifcopenshell.entity_instance,
        trim_openings: bool = True,
    ) -> ifcopenshell.entity_instance:
        """Aggregate existing IFC elements beneath this roof plane.

        ``trim_openings=False`` leaves framing around an opening uncut, which
        permits a small intentional overlap at a joint.
        """
        if not elements:
            raise ValueError("roof_plane.add requires at least one element")
        if not isinstance(trim_openings, bool):
            raise TypeError("trim_openings must be a boolean")
        normalised = []
        for index, element in enumerate(elements, start=1):
            if not isinstance(element, ifcopenshell.entity_instance) or not element.is_a(
                "IfcElement"
            ):
                raise TypeError(f"element {index} must be an IfcElement")
            if element.file is not self.file:
                raise ValueError(f"element {index} must belong to this house")
            if element in {self, self.roof}:
                raise ValueError("a roof plane cannot aggregate itself or its roof")
            normalised.append(element)
        relationship = ifcopenshell.api.aggregate.assign_object(
            self.file,
            products=normalised,
            relating_object=self,
        )
        for element in normalised:
            if element not in self._elements:
                self._elements.append(element)
            if trim_openings:
                self.roof._apply_openings(element, plane=self)
        return relationship

    def add_window(
        self,
        opening: RoofOpening,
        *,
        top_layer: RoofLayer,
        frame_depth: Number = 0.10,
        frame_thickness: Number = 0.04,
        color: str = "#E8E5DE",
        glass_color: str = "#B7D9E8",
        glass_transparency: Number = 0.6,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Fill a roof opening with a single-panel, slope-aligned IFC window.

        The outside frame face is flush with ``top_layer``'s upper surface;
        ``frame_depth`` extends inward, normal to the roof. Frame width/height
        are derived from the existing roof-normal opening, in surface metres
        (not horizontal plan metres). ``frame_thickness`` is the total border
        width around the 10 mm glazing. The opening must align with the roof
        plane's axes and be contained by this layer. No plan representation is
        added: plans project the tilted 3D body instead of a vertical symbol.
        """
        if not isinstance(opening, RoofOpening):
            raise TypeError("opening must be a RoofOpening")
        if opening.roof is not self.roof or opening not in self.roof.openings:
            raise ValueError("opening must belong to this roof")
        if opening.vertical:
            raise ValueError("roof windows require a roof-normal opening")
        if opening.window is not None:
            raise ValueError("roof opening already has a window")
        if not isinstance(top_layer, RoofLayer):
            raise TypeError("top_layer must be a RoofLayer")
        if top_layer.plane is not self:
            raise ValueError("top_layer must belong to this roof plane")
        host_openings = [void for void in opening.elements
                         if any(rel.RelatingBuildingElement == top_layer
                                for rel in (void.VoidsElements or ()))]
        if len(host_openings) != 1:
            raise ValueError("opening must cut the supplied top_layer")
        if host_openings[0].HasFillings:
            raise ValueError("top_layer opening already has a filling")
        (x_min, y_min), (x_max, y_max) = opening.rectangle
        local = np.array([self.to_local_xy(p) for p in
                          ((x_min, y_min), (x_max, y_min),
                           (x_max, y_max), (x_min, y_max))])
        if not Polygon(top_layer.outline).buffer(1e-9).covers(Polygon(local)):
            raise ValueError("opening must be contained by top_layer")
        geometry_local = local * (1.0, self.geometry_y_sign)
        minimum, maximum = geometry_local.min(axis=0), geometry_local.max(axis=0)
        if not all(all(isclose(v, lo, abs_tol=1e-9) or isclose(v, hi, abs_tol=1e-9)
                       for v, lo, hi in zip(p, minimum, maximum)) for p in geometry_local):
            raise ValueError("opening rectangle must align with the roof-plane axes")
        width, height = (float(v) for v in maximum - minimum)
        frame_depth = _number(frame_depth, "frame_depth")
        frame_thickness = _number(frame_thickness, "frame_thickness")
        if frame_depth < 0.01:
            raise ValueError("frame_depth must be at least 0.01 m to contain the glazing")
        if frame_thickness <= 0 or 2 * frame_thickness >= min(width, height):
            raise ValueError("frame_thickness must be positive and leave space for glazing")
        _color(color, "color")
        _color(glass_color, "glass_color")
        glass_transparency = _number(glass_transparency, "glass_transparency")
        if not 0 <= glass_transparency <= 1:
            raise ValueError("glass_transparency must be between zero and one")
        window_name = _name(name, "name") if name is not None else opening.name
        top_offset = top_layer.z_offset + top_layer.thickness
        # IfcWindow geometry is in its X/Z plane, with depth along +Y.
        # Map +Y inward (-roof normal) and +Z along the right-handed slope Y.
        placement = np.eye(4)
        placement[:3, 0] = self.placement[:3, 0]
        placement[:3, 1] = -self.placement[:3, 2]
        placement[:3, 2] = self.placement[:3, 1]
        placement[:3, 3] = self.to_world(
            (float(minimum[0]), self.geometry_y_sign * float(minimum[1]), top_offset)
        )
        model = self.file
        window = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcWindow", name=window_name, predefined_type="SKYLIGHT",
        )
        window.OverallWidth = width
        window.OverallHeight = height
        window.PartitioningType = "SINGLE_PANEL"
        window.Representation = model.createIfcProductDefinitionShape()
        body = ifcopenshell.api.geometry.add_window_representation(
            model, context=self.storey.house._body_context,
            overall_width=width, overall_height=height, partition_type="SINGLE_PANEL",
            lining_properties={
                "LiningDepth": frame_depth, "LiningThickness": frame_thickness / 2,
                "LiningOffset": 0.0, "LiningToPanelOffsetX": frame_thickness / 2,
                "LiningToPanelOffsetY": 0.0,
            },
            panel_properties=[{"FrameDepth": frame_depth, "FrameThickness": frame_thickness / 2}],
            part_of_product=window.Representation,
        )
        ifcopenshell.api.geometry.assign_representation(model, product=window, representation=body)
        frame_style = self.storey.house._surface_style("window", color=color, transparency=0)
        glass_style = self.storey.house._surface_style(
            "window", color=glass_color, transparency=glass_transparency,
        )
        for aspect in window.Representation.HasShapeAspects:
            style = glass_style if aspect.Name == "Glazing" else frame_style
            for representation in aspect.ShapeRepresentations:
                for item in representation.Items:
                    ifcopenshell.api.style.assign_item_style(model, item=item, style=style)
        self.add(window, trim_openings=False)
        ifcopenshell.api.feature.add_filling(model, opening=host_openings[0], element=window)
        ifcopenshell.api.geometry.edit_object_placement(model, product=window, matrix=placement, is_si=True)
        pset = ifcopenshell.api.pset.add_pset(model, product=window, name="BBIM_RoofWindow")
        ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={
            "RoofPlane": self.GlobalId, "TopLayer": top_layer.GlobalId,
            "TopOffset": top_offset, "FrameDepth": frame_depth,
            "FrameThickness": frame_thickness, "Rectangle": json.dumps(opening.rectangle),
        })
        opening._window = window
        return window

    def add_opening_lining(
        self,
        opening: RoofOpening,
        *,
        bottom_layer: RoofLayer,
        thickness: Number = 0.0125,
        bottom_overlap: Number = 0.001,
        material: str = "Gypsum plasterboard",
        color: str = "#E8E5DE",
    ) -> tuple[ifcopenshell.entity_instance, ...]:
        """Line the four reveals of a window opening, normal to the roof.

        Panels sit just inside the void, reducing its clear width and height
        by twice ``thickness``. They run from the back of ``bottom_layer``
        to the underside of the window frame, with ``bottom_overlap`` embedded
        in that bottom layer. Its opening is reduced by the lining thickness
        on every side, covering the panel ends from the room side. Corners
        are butt-jointed without overlapping solids. The window must already
        have been created with ``add_window`` on this plane. Panels are real
        IFC coverings, exempt from this opening's subtraction, and may be
        reassigned to a visibility storey like other roof elements.
        Adjacent matching bottom-layer pieces may jointly surround the hole.
        """
        if not isinstance(opening, RoofOpening):
            raise TypeError("opening must be a RoofOpening")
        if opening.roof is not self.roof or opening not in self.roof.openings:
            raise ValueError("opening must belong to this roof")
        if opening.lining:
            raise ValueError("roof opening already has a lining")
        if not isinstance(bottom_layer, RoofLayer):
            raise TypeError("bottom_layer must be a RoofLayer")
        if bottom_layer.plane is not self:
            raise ValueError("bottom_layer must belong to this roof plane")
        if not any(void.VoidsElements[0].RelatingBuildingElement == bottom_layer
                   for void in opening.elements):
            raise ValueError("opening must cut the supplied bottom_layer")
        if opening.window is None:
            raise ValueError("create the roof window before its opening lining")
        window_properties = ifcopenshell.util.element.get_pset(opening.window, "BBIM_RoofWindow")
        if not window_properties or window_properties.get("RoofPlane") != self.GlobalId:
            raise ValueError("window must belong to this roof plane")
        (x_min, y_min), (x_max, y_max) = opening.rectangle
        local = np.array([self.to_local_xy(p) for p in
                          ((x_min, y_min), (x_max, y_min),
                           (x_max, y_max), (x_min, y_max))])
        matching_layers = [layer for layer in self.elements
                           if isinstance(layer, RoofLayer)
                           and layer.material_name == bottom_layer.material_name
                           and isclose(layer.z_offset, bottom_layer.z_offset, abs_tol=1e-9)
                           and isclose(layer.thickness, bottom_layer.thickness, abs_tol=1e-9)]
        matching_outlines = [Polygon(layer.outline) for layer in matching_layers]
        if not unary_union(matching_outlines).buffer(1e-9).covers(Polygon(local)):
            raise ValueError("opening must be contained by the matching bottom-layer pieces")
        (left, low), (right, high) = local.min(axis=0), local.max(axis=0)
        thickness = _number(thickness, "thickness")
        if thickness <= 0 or 2 * thickness >= min(right - left, high - low):
            raise ValueError("thickness must be positive and leave a clear opening")
        bottom_overlap = _number(bottom_overlap, "bottom_overlap")
        if not 0 <= bottom_overlap < bottom_layer.thickness:
            raise ValueError("bottom_overlap must be nonnegative and less than bottom_layer thickness")
        material_name = _name(material, "material")
        _color(color, "color")
        bottom = bottom_layer.z_offset + bottom_layer.thickness - bottom_overlap
        top = window_properties["TopOffset"] - window_properties["FrameDepth"]
        if top <= bottom_layer.z_offset + bottom_layer.thickness:
            raise ValueError("window frame must be above bottom_layer")
        rectangles = (
            ("left", left, low, left + thickness, high),
            ("right", right - thickness, low, right, high),
            ("lower", left + thickness, low, right - thickness, low + thickness),
            ("upper", left + thickness, high - thickness, right - thickness, high),
        )
        placement = self.placement.copy()
        placement[:3, 3] = self.to_world((0, 0, bottom))
        model = self.file
        house = self.storey.house
        # Only change host-specific voids in the matching interior finish.
        # Keep the registered rectangle and all structural/outer-layer cuts.
        inner_outline = ((left + thickness, low + thickness),
                         (right - thickness, low + thickness),
                         (right - thickness, high - thickness),
                         (left + thickness, high - thickness))
        for void in opening.elements:
            if void.VoidsElements[0].RelatingBuildingElement not in matching_layers:
                continue
            body = ifcopenshell.util.representation.get_representation(
                void, "Model", "Body", "MODEL_VIEW",
            )
            # These voids were created by Roof._apply_opening as slab prisms;
            # changing the profile preserves their depth, placement and links.
            body.Items[0].SweptArea.OuterCurve.Points.CoordList = tuple(
                (float(x), float(self.geometry_y_sign * y)) for x, y in inner_outline
            )
            pset = ifcopenshell.api.pset.add_pset(model, product=void, name="BBIM_RoofOpening")
            ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={
                "LiningInset": thickness, "LocalOutline": json.dumps(inner_outline),
            })
        style = house._surface_style("slab", color=color, transparency=0)
        ifc_material = house._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model, name=material_name, category=material_name.casefold(),
            )
            house._materials[material_name] = ifc_material
        panels = []
        for side, x1, y1, x2, y2 in rectangles:
            panel = ifcopenshell.api.root.create_entity(
                model, ifc_class="IfcCovering", predefined_type="CLADDING",
                name=f"{opening.name} - {side} reveal",
            )
            panel.ObjectType = "ROOF_OPENING_LINING"
            outline = ((x1, y1), (x2, y1), (x2, y2), (x1, y2))
            body = ifcopenshell.api.geometry.add_slab_representation(
                model, context=house._body_context, depth=top - bottom,
                polyline=tuple((float(x), float(self.geometry_y_sign * y)) for x, y in outline),
            )
            ifcopenshell.api.geometry.assign_representation(model, product=panel, representation=body)
            ifcopenshell.api.style.assign_representation_styles(
                model, shape_representation=body, styles=[style],
            )
            ifcopenshell.api.material.assign_material(
                model, products=[panel], type="IfcMaterial", material=ifc_material,
            )
            self.add(panel, trim_openings=False)
            ifcopenshell.api.geometry.edit_object_placement(model, product=panel, matrix=placement, is_si=True)
            pset = ifcopenshell.api.pset.add_pset(model, product=panel, name="BBIM_RoofOpeningLining")
            ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={
                "RoofPlane": self.GlobalId, "Window": opening.window.GlobalId,
                "BottomLayer": bottom_layer.GlobalId, "Side": side,
                "Thickness": thickness, "BottomOffset": bottom, "TopOffset": top,
                "BottomOverlap": bottom_overlap,
                "Rectangle": json.dumps(opening.rectangle),
            })
            panels.append(panel)
        opening._lining = tuple(panels)
        return opening.lining

    def beam(
        self,
        name: str,
        *,
        start: Point,
        end: Point,
        size: Sequence[Number],
        z_offset: Number = 0,
        material: str = "Wood",
        kind: BeamKind = "BEAM",
        rotation: Number = 0,
        color: str | None = None,
        transparency: Number = 0,
        extra_cuts: Sequence[PlaneCut] | None = None,
        trim_openings: bool = True,
    ) -> Beam:
        """Create a plane-local beam, optionally with additional plane cuts.

        The unrotated section height follows the roof plane's local Z.  When
        ``rotation`` rolls the section, the centreline is raised as necessary
        so its lowest point along local Z remains at ``z_offset``.
        ``extra_cuts`` are global three-point planes appended to the roof
        plane's own boundary cuts; each retains the side containing the
        uncut beam centre.
        ``trim_openings=False`` permits opening-framing members to overlap an
        opening boundary without the registered roof opening cutting them.
        """
        start_x, start_y = _point(start, "start")
        end_x, end_y = _point(end, "end")
        z_offset = _number(z_offset, "z_offset")
        if isinstance(size, (str, bytes)):
            raise TypeError("size must contain exactly two dimensions")
        try:
            width, height = size
        except (TypeError, ValueError) as error:
            raise TypeError(
                "size must contain exactly two dimensions"
            ) from error
        width = _number(width, "size width")
        height = _number(height, "size height")
        if width <= 0 or height <= 0:
            raise ValueError("size dimensions must be greater than zero")
        rotation = _number(rotation, "rotation")
        if not isinstance(trim_openings, bool):
            raise TypeError("trim_openings must be a boolean")
        normalised_extra_cuts = _plane_cuts(extra_cuts, "extra_cuts")
        effective_cuts = (*self.cuts, *normalised_extra_cuts)
        roll = radians(rotation)
        section_extent_below_centre = (
            abs(sin(roll)) * width / 2
            + abs(cos(roll)) * height / 2
        )
        centreline_z_offset = z_offset + section_extent_below_centre
        beam = self.storey.beam(
            name,
            start=self.to_world((start_x, start_y, centreline_z_offset)),
            end=self.to_world((end_x, end_y, centreline_z_offset)),
            size=(width, height),
            material=material,
            kind=kind,
            rotation=rotation,
            color=color,
            transparency=transparency,
            height_axis=self.z_axis,
            cuts=effective_cuts,
        )
        self.add(beam, trim_openings=trim_openings)
        object.__setattr__(beam, "roof_plane", self)
        object.__setattr__(beam, "local_start", (start_x, start_y))
        object.__setattr__(beam, "local_end", (end_x, end_y))
        object.__setattr__(beam, "z_offset", z_offset)
        object.__setattr__(beam, "centerline_z_offset", centreline_z_offset)
        object.__setattr__(beam, "extra_cuts", normalised_extra_cuts)
        return beam

    def layer(
        self,
        name: str,
        *,
        outline: Sequence[Point],
        z_offset: Number = 0,
        thickness: Number,
        material: str,
        color: str | None = None,
        transparency: Number = 0,
        extra_cuts: Sequence[PlaneCut] | None = None,
    ) -> RoofLayer:
        """Create a roof layer, optionally trimmed by additional plane cuts."""
        layer_name = _name(name, "name")
        material_name = _name(material, "material")
        z_offset = _number(z_offset, "z_offset")
        thickness = _number(thickness, "thickness")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")
        if isinstance(outline, (str, bytes)):
            raise TypeError("outline must contain at least three points")
        try:
            supplied_outline = list(outline)
        except TypeError as error:
            raise TypeError("outline must contain at least three points") from error
        if len(supplied_outline) < 3:
            raise ValueError("outline must contain at least three points")
        points = tuple(
            _point(point, f"outline point {index}")
            for index, point in enumerate(supplied_outline, start=1)
        )
        twice_area = 0.0
        centroid_x_sum = 0.0
        centroid_y_sum = 0.0
        for point, next_point in zip(points, (*points[1:], points[0])):
            cross = point[0] * next_point[1] - next_point[0] * point[1]
            twice_area += cross
            centroid_x_sum += (point[0] + next_point[0]) * cross
            centroid_y_sum += (point[1] + next_point[1]) * cross
        if abs(twice_area) <= 1e-9:
            raise ValueError("outline must enclose a non-zero area")
        centroid = (
            centroid_x_sum / (3 * twice_area),
            centroid_y_sum / (3 * twice_area),
        )
        geometry_points = tuple(
            (x, self.geometry_y_sign * y) for x, y in points
        )
        geometry_centroid = (
            centroid[0],
            self.geometry_y_sign * centroid[1],
        )
        normalised_extra_cuts = _plane_cuts(extra_cuts)
        effective_cuts = (
            *self.cuts,
            *normalised_extra_cuts,
        )

        placement = self.placement.copy()
        placement[:3, 3] = np.array(self.to_world((0, 0, z_offset)))
        clippings = _local_clippings(
            effective_cuts,
            placement,
            (geometry_centroid[0], geometry_centroid[1], thickness / 2),
        )
        model = self.file
        element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcSlab",
            name=layer_name,
            predefined_type="ROOF",
        )
        layer = RoofLayer(
            element,
            self,
            outline=points,
            z_offset=z_offset,
            thickness=thickness,
            material_name=material_name,
            placement=placement,
            cuts=effective_cuts,
            extra_cuts=normalised_extra_cuts,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=layer,
            matrix=placement,
            is_si=True,
        )
        body = ifcopenshell.api.geometry.add_slab_representation(
            model,
            context=self.storey.house._body_context,
            depth=thickness,
            polyline=geometry_points,
        )
        _clip_body_representation(model, layer, body, clippings)
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=layer,
            representation=body,
        )
        self.add(layer)
        surface_style = self.storey.house._surface_style(
            "slab",
            color=color,
            transparency=transparency,
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body,
                styles=[surface_style],
            )
        ifc_material = self.storey.house._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model,
                name=material_name,
                category=material_name.casefold(),
            )
            self.storey.house._materials[material_name] = ifc_material
        ifcopenshell.api.material.assign_material(
            model,
            products=[layer],
            type="IfcMaterial",
            material=ifc_material,
        )
        pset = ifcopenshell.api.pset.add_pset(
            model,
            product=layer,
            name="BBIM_RoofLayer",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=pset,
            properties={
                "RoofPlane": self.GlobalId,
                "Outline": json.dumps(points),
                "ZOffset": z_offset,
                "Thickness": thickness,
                "Cuts": json.dumps(effective_cuts),
                "ExtraCuts": json.dumps(normalised_extra_cuts),
            },
        )
        return layer


class RoofOpening:
    """One absolute-XY rectangle and its host-specific IFC void elements."""

    def __init__(
        self,
        name: str,
        rectangle: tuple[tuple[float, float], tuple[float, float]],
        *,
        roof: Roof | None = None,
        trimmers: bool = True,
        vertical: bool = False,
    ) -> None:
        self.name = name
        self.rectangle = rectangle
        self.roof = roof
        self.trimmers = trimmers
        self.vertical = vertical
        self._elements: list[ifcopenshell.entity_instance] = []
        self._window: ifcopenshell.entity_instance | None = None
        self._lining: tuple[ifcopenshell.entity_instance, ...] = ()

    @property
    def lining(self) -> tuple[ifcopenshell.entity_instance, ...]:
        """The four optional covering panels around the window opening."""
        return self._lining

    @property
    def window(self) -> ifcopenshell.entity_instance | None:
        """The optional sloped window filling this opening."""
        return self._window

    @property
    def elements(self) -> tuple[ifcopenshell.entity_instance, ...]:
        """Return the host-specific ``IfcOpeningElement`` objects cutting roof parts."""
        return tuple(self._elements)


class RoofLayer(ifcopenshell.entity_instance):
    """A physical ``IfcSlab/ROOF`` layer created in a roof-plane frame."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        plane: RoofPlane,
        *,
        outline: tuple[tuple[float, float], ...],
        z_offset: float,
        thickness: float,
        material_name: str,
        placement: np.ndarray,
        cuts: tuple[PlaneCut, ...],
        extra_cuts: tuple[PlaneCut, ...],
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "plane", plane)
        object.__setattr__(self, "roof", plane.roof)
        object.__setattr__(self, "storey", plane.storey)
        object.__setattr__(self, "outline", outline)
        object.__setattr__(self, "z_offset", z_offset)
        object.__setattr__(self, "thickness", thickness)
        object.__setattr__(self, "material_name", material_name)
        object.__setattr__(self, "placement", placement)
        object.__setattr__(self, "cuts", cuts)
        object.__setattr__(self, "extra_cuts", extra_cuts)

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this roof layer as its underlying IFC entity."""
        return self

    def set_tile_pattern(self, *, width: Number, course_length: Number) -> RoofLayer:
        """Persist real tile width/course in metres for projected outline hatching.

        This changes drawing metadata only, never the roof slab's 3D geometry.
        """
        width = _number(width, "tile width")
        course_length = _number(course_length, "tile course length")
        if width <= 0 or course_length <= 0:
            raise ValueError("tile width and course length must be positive")
        if self.material_name != "Roof tiles":
            raise ValueError("tile pattern requires a Roof tiles layer")
        existing = ifcopenshell.util.element.get_pset(self, "BBIM_RoofTilePattern")
        pset = (self.file.by_id(existing["id"]) if existing else
                ifcopenshell.api.pset.add_pset(self.file, product=self, name="BBIM_RoofTilePattern"))
        ifcopenshell.api.pset.edit_pset(self.file, pset=pset,
            properties={"TileWidth": width, "CourseLength": course_length})
        return self


class FloorLayer(ifcopenshell.entity_instance):
    """A simplified ``IfcSlab/FLOOR`` with its source polygon and area."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        storey: Storey,
        *,
        outline: tuple[tuple[float, float], ...],
        area: float,
        thickness: float,
        start_height: float,
        material_name: str,
        layers: tuple[tuple[str, float], ...],
        insulation_thickness: float,
        placement: np.ndarray,
        room_id: str | None = None,
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "storey", storey)
        object.__setattr__(self, "outline", outline)
        object.__setattr__(self, "area", area)
        object.__setattr__(self, "thickness", thickness)
        object.__setattr__(self, "start_height", start_height)
        object.__setattr__(self, "material_name", material_name)
        object.__setattr__(self, "layers", layers)
        object.__setattr__(self, "insulation_thickness", insulation_thickness)
        object.__setattr__(
            self,
            "buildup_thickness",
            thickness - insulation_thickness,
        )
        object.__setattr__(self, "placement", placement)
        object.__setattr__(self, "room_id", room_id)

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this floor layer as its underlying IFC entity."""
        return self


class CeilingLayer(ifcopenshell.entity_instance):
    """A simple ``IfcCovering/CEILING`` with its source polygon and area."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        storey: Storey,
        *,
        outline: tuple[tuple[float, float], ...],
        area: float,
        thickness: float,
        start_height: float,
        material_name: str,
        placement: np.ndarray,
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "storey", storey)
        object.__setattr__(self, "outline", outline)
        object.__setattr__(self, "area", area)
        object.__setattr__(self, "thickness", thickness)
        object.__setattr__(self, "start_height", start_height)
        object.__setattr__(self, "end_height", start_height + thickness)
        object.__setattr__(self, "material_name", material_name)
        object.__setattr__(self, "placement", placement)

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this ceiling layer as its underlying IFC entity."""
        return self


class Chimney(ifcopenshell.entity_instance):
    """An ``IfcChimney`` with a rectangular stack and central circular flue."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        storey: Storey,
        *,
        center: tuple[float, float],
        size: float | tuple[float, float],
        height: float,
        flue_diameter: float,
        start_height: float,
        placement: np.ndarray,
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "storey", storey)
        object.__setattr__(self, "center", center)
        object.__setattr__(self, "size", size)
        width, depth = size if isinstance(size, tuple) else (size, size)
        object.__setattr__(self, "width", width)
        object.__setattr__(self, "depth", depth)
        object.__setattr__(self, "height", height)
        object.__setattr__(self, "flue_diameter", flue_diameter)
        object.__setattr__(self, "start_height", start_height)
        object.__setattr__(self, "end_height", start_height + height)
        object.__setattr__(self, "placement", placement)

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this chimney as its underlying IFC entity."""
        return self


@dataclass(frozen=True)
class MiakoStiffeningRib:
    """A transverse rib's centre, width and retained insert height, in metres."""

    at: float
    width: float
    block_height: float


class MiakoSlab(ifcopenshell.entity_instance):
    """A decomposed ``IfcSlab`` made from MIAKO beams, blocks, and topping."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        storey: Storey,
        *,
        start: tuple[float, float],
        end: tuple[float, float],
        direction: tuple[float, float],
        structure: tuple[str, ...],
        length: float,
        width: float,
        width_before_axis: float,
        width_after_axis: float,
        top: float,
        block_length: float,
        block_start_offset: float,
        block_end_offset: float,
        block_height: float,
        beam_height: float,
        topping: float,
        placement: np.ndarray,
        beams: tuple[ifcopenshell.entity_instance, ...],
        beam_shells: tuple[ifcopenshell.entity_instance, ...],
        reinforcements: tuple[ifcopenshell.entity_instance, ...],
        blocks: tuple[ifcopenshell.entity_instance, ...],
        topping_element: ifcopenshell.entity_instance,
        expected_width: float | None = None,
        steel_beams: tuple[ifcopenshell.entity_instance, ...] = (),
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "storey", storey)
        object.__setattr__(self, "start", start)
        object.__setattr__(self, "end", end)
        object.__setattr__(self, "direction", direction)
        object.__setattr__(self, "structure", structure)
        object.__setattr__(self, "length", length)
        object.__setattr__(self, "width", width)
        object.__setattr__(self, "width_before_axis", width_before_axis)
        object.__setattr__(self, "width_after_axis", width_after_axis)
        object.__setattr__(self, "expected_width", expected_width)
        object.__setattr__(self, "top", top)
        object.__setattr__(self, "block_length", block_length)
        object.__setattr__(self, "block_start_offset", block_start_offset)
        object.__setattr__(self, "block_end_offset", block_end_offset)
        object.__setattr__(self, "block_height", block_height)
        object.__setattr__(self, "beam_height", beam_height)
        object.__setattr__(self, "topping", topping)
        object.__setattr__(self, "height", block_height + topping)
        object.__setattr__(self, "bottom", top - (block_height + topping))
        object.__setattr__(self, "placement", placement)
        object.__setattr__(self, "beams", beams)
        object.__setattr__(self, "steel_beams", steel_beams)
        object.__setattr__(self, "beam_shells", beam_shells)
        object.__setattr__(self, "reinforcements", reinforcements)
        object.__setattr__(self, "blocks", blocks)
        object.__setattr__(self, "topping_element", topping_element)
        object.__setattr__(self, "stiffening_ribs", ())
        object.__setattr__(
            self,
            "components",
            (*beams, *steel_beams, *beam_shells, *reinforcements, *blocks, topping_element),
        )

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this MIAKO slab as its underlying IFC entity."""
        return self

    @property
    def footprint(self) -> tuple[tuple[float, float], ...]:
        """Return the four global XY corners covered by this slab."""
        before_x = -self.direction[0] * self.width_before_axis
        before_y = -self.direction[1] * self.width_before_axis
        after_x = self.direction[0] * self.width_after_axis
        after_y = self.direction[1] * self.width_after_axis
        return (
            (self.start[0] + before_x, self.start[1] + before_y),
            (self.end[0] + before_x, self.end[1] + before_y),
            (self.end[0] + after_x, self.end[1] + after_y),
            (self.start[0] + after_x, self.start[1] + after_y),
        )

    @property
    def beam_centerlines(
        self,
    ) -> tuple[tuple[tuple[float, float], tuple[float, float]], ...]:
        """Return the global XY centreline endpoints of every MIAKO beam."""
        centreline_endpoints = []
        offset = -self.width_before_axis
        for item in self.structure:
            if item == "axis":
                continue
            item_width = _MIAKO_WIDTHS[item]
            if item == "beam":
                centre_offset = offset + item_width / 2
                offset_x = self.direction[0] * centre_offset
                offset_y = self.direction[1] * centre_offset
                centreline_endpoints.append(
                    (
                        (self.start[0] + offset_x, self.start[1] + offset_y),
                        (self.end[0] + offset_x, self.end[1] + offset_y),
                    )
                )
            offset += item_width
        return tuple(centreline_endpoints)

    def _subtract_steel_from_cover(self) -> None:
        """Keep concrete and embedded steel disjoint, including after rib unions."""
        if not self.steel_beams:
            return
        model = self.storey.house.model
        builder = ShapeBuilder(model)
        cover = ifcopenshell.util.representation.get_representation(
            self.topping_element, "Model", "Body", "MODEL_VIEW")
        inverse = np.linalg.inv(ifcopenshell.util.placement.get_local_placement(self.topping_element.ObjectPlacement))
        styles = ifcopenshell.util.element.get_styles(self.topping_element)
        boolean_ids = json.loads(ifcopenshell.util.element.get_pset(self.topping_element, "BBIM_Boolean", "Data") or "[]")
        for steel in self.steel_beams:
            relative = inverse @ ifcopenshell.util.placement.get_local_placement(steel.ObjectPlacement)
            source = ifcopenshell.util.representation.resolve_representation(
                ifcopenshell.util.representation.get_representation(steel, "Model", "Body", "MODEL_VIEW"))
            for solid in source.Items:
                cutter = ifcopenshell.util.element.copy_deep(model, solid)
                position = relative @ ifcopenshell.util.placement.get_axis2placement(cutter.Position)
                cutter.Position = builder.create_axis2_placement_3d(
                    position=position[:3, 3], z_axis=position[:3, 2], x_axis=position[:3, 0])
                booleans = ifcopenshell.api.geometry.add_boolean(
                    model, first_item=cover.Items[0], second_items=[cutter], operator="DIFFERENCE")
                boolean_ids.extend(b.id() for b in booleans)
        cover.RepresentationType = "CSG"
        if styles:
            ifcopenshell.api.style.assign_representation_styles(model, shape_representation=cover, styles=styles)
        pset = ifcopenshell.api.pset.add_pset(model, product=self.topping_element, name="BBIM_Boolean")
        ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={"Data": json.dumps(boolean_ids)})

    def add_stiffening_rib(
        self, *, at: Number, width: Number = 0.25, block_height: Number = 0.08,
    ) -> MiakoSlab:
        """Add a transverse concrete rib over lower inserts; return this slab.

        ``at`` is the rib centre measured along the beams from ``start``.
        ``width`` is its extent along the beams. It crosses the entire slab
        width, including both sides of an optional layout axis. ``block_height``
        is the retained ceramic height above the slab bottom. It must be at
        least the beam-shell height and below the normal insert height.

        A rib cuts only this slab's block occurrences and extends its existing
        concrete cover down to the lower inserts. Shared block types, beam
        bodies, shells and beam reinforcement remain unchanged. No transverse
        reinforcement is generated by this geometry helper. Repeated calls
        may add distinct, non-overlapping ribs.
        """
        at = _number(at, "at")
        width = _number(width, "width")
        block_height = _number(block_height, "block_height")
        if width <= 0:
            raise ValueError("width must be greater than zero")
        start, end = at-width/2, at+width/2
        if start < -1e-9 or end > self.length+1e-9:
            raise ValueError("stiffening rib must fit within the slab span")
        if not self.beam_height <= block_height < self.block_height:
            raise ValueError("block_height must be at least beam_height and less than the slab block_height")
        if any(min(end, rib.at+rib.width/2)-max(start, rib.at-rib.width/2) > 1e-9
               for rib in self.stiffening_ribs):
            raise ValueError("stiffening ribs must not overlap")
        # Clamp only roundoff at the ends, preserving the declared dimensions.
        start, end = max(0., start), min(self.length, end)
        model, house = self.storey.house.model, self.storey.house
        builder = ShapeBuilder(model)
        layout_sign = float(np.dot(self.direction, self.placement[:2, 1]))
        y0, y1 = sorted((-layout_sign*self.width_before_axis, layout_sign*self.width_after_axis))
        cover_height = self.block_height+self.topping-block_height

        # Leave mapped type geometry intact: hosted voids trim only individual
        # block occurrences. One shared cutter representation is in slab-local
        # coordinates; every opening receives the slab's world placement.
        inverse = np.linalg.inv(self.placement)
        affected = []
        for block in self.blocks:
            block_placement = inverse @ ifcopenshell.util.placement.get_local_placement(block.ObjectPlacement)
            block_start = float(block_placement[0, 3])
            body = ifcopenshell.util.representation.get_representation(block, "Model", "Body", "MODEL_VIEW")
            source = ifcopenshell.util.representation.resolve_representation(body)
            block_end = block_start+source.Items[0].Depth
            if min(end, block_end)-max(start, block_start) > 1e-9:
                affected.append(block)

        if affected:
            cutter = builder.extrude(
                builder.rectangle(size=(end-start, y1-y0+.1)),
                magnitude=cover_height+.01, position=(start, y0-.05, block_height),
            )
            cutter_body = builder.get_representation(house._body_context, cutter)
            for block in affected:
                opening = ifcopenshell.api.root.create_entity(
                    model, ifc_class="IfcOpeningElement",
                    name=f"{self.Name} Stiffening rib {len(self.stiffening_ribs)+1} insert cut",
                    predefined_type="OPENING",
                )
                ifcopenshell.api.geometry.assign_representation(model, product=opening, representation=cutter_body)
                ifcopenshell.api.feature.add_feature(model, feature=opening, element=block)
                ifcopenshell.api.geometry.edit_object_placement(model, product=opening, matrix=self.placement.copy(), is_si=True)

        # A union keeps the rib and cover monolithic, without overlapping
        # concrete bodies or an artificial horizontal seam in section drawings.
        concrete = builder.extrude(
            builder.rectangle(size=(end-start, y1-y0)),
            magnitude=cover_height, position=(start, y0, block_height),
        )
        cover = ifcopenshell.util.representation.get_representation(
            self.topping_element, "Model", "Body", "MODEL_VIEW")
        styles = ifcopenshell.util.element.get_styles(self.topping_element)
        booleans = ifcopenshell.api.geometry.add_boolean(
            model, first_item=cover.Items[0], second_items=[concrete], operator="UNION")
        cover.RepresentationType = "CSG"
        if styles:
            ifcopenshell.api.style.assign_representation_styles(model, shape_representation=cover, styles=styles)
        previous = json.loads(ifcopenshell.util.element.get_pset(self.topping_element, "BBIM_Boolean", "Data") or "[]")
        boolean_pset = ifcopenshell.api.pset.add_pset(model, product=self.topping_element, name="BBIM_Boolean")
        ifcopenshell.api.pset.edit_pset(model, pset=boolean_pset,
                                      properties={"Data": json.dumps(previous+[b.id() for b in booleans])})
        self._subtract_steel_from_cover()
        ribs = (*self.stiffening_ribs, MiakoStiffeningRib(at, width, block_height))
        object.__setattr__(self, "stiffening_ribs", ribs)
        pset = ifcopenshell.api.pset.add_pset(model, product=self, name="BBIM_MiakoSlab")
        ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={
            "StiffeningRibs": json.dumps([{"at": rib.at, "width": rib.width, "block_height": rib.block_height}
                                         for rib in ribs]),
        })
        return self


class Stair(ifcopenshell.entity_instance):
    """An ``IfcStair`` containing one straight ``IfcStairFlight``."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        storey: Storey,
        *,
        flight: ifcopenshell.entity_instance,
        start: tuple[float, float],
        end: tuple[float, float],
        length: float,
        width: float,
        height: float,
        start_height: float,
        slab_height: float,
        risers: int,
        treads: int,
        riser_height: float,
        tread_length: float,
        construction: Literal["monolithic", "timber"],
        underside: Literal["solid", "sloped", "open"],
        waist_thickness: float | None,
        tread_thickness: float | None,
        stringer_thickness: float | None,
        stringer_height: float | None,
        stringer_position: str,
        stringer_inset: float,
        placement: np.ndarray,
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "storey", storey)
        object.__setattr__(self, "flight", flight)
        object.__setattr__(self, "start", start)
        object.__setattr__(self, "end", end)
        object.__setattr__(self, "length", length)
        object.__setattr__(self, "width", width)
        object.__setattr__(self, "height", height)
        object.__setattr__(self, "start_height", start_height)
        object.__setattr__(self, "slab_height", slab_height)
        object.__setattr__(self, "end_height", start_height + height)
        object.__setattr__(self, "risers", risers)
        object.__setattr__(self, "treads", treads)
        object.__setattr__(self, "riser_height", riser_height)
        object.__setattr__(self, "tread_length", tread_length)
        object.__setattr__(self, "construction", construction)
        object.__setattr__(self, "underside", underside)
        object.__setattr__(self, "waist_thickness", waist_thickness)
        object.__setattr__(self, "tread_thickness", tread_thickness)
        object.__setattr__(self, "stringer_thickness", stringer_thickness)
        object.__setattr__(self, "stringer_height", stringer_height)
        object.__setattr__(self, "stringer_position", stringer_position)
        object.__setattr__(self, "stringer_inset", stringer_inset)
        object.__setattr__(self, "placement", placement)

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this stair as its underlying IFC entity."""
        return self

    def railing_path(self, side: WallSide = "left", *, inset: Number = .03) -> RailingPath:
        """Return an edge's world-XYZ nosing line, looking up the stairs.

        ``inset`` moves the railing centreline inward from the stair edge.
        The returned path retains actual tread heights for posts/balusters.
        Mirroring is applied only when the house is exported.
        """
        side = _enum(side, "side", {"LEFT", "RIGHT"}).lower()
        inset = _number(inset, "inset")
        if not 0 <= inset < self.width/2:
            raise ValueError("inset must be non-negative and less than half the stair width")
        dx, dy = (self.end[0]-self.start[0])/self.length, (self.end[1]-self.start[1])/self.length
        offset = (1 if side == "left" else -1)*(self.width/2-inset)
        start_xy = (self.start[0]-dy*offset, self.start[1]+dx*offset)
        end_xy = (self.end[0]-dy*offset, self.end[1]+dx*offset)
        floor_z = self.storey.elevation+self.start_height

        def support_height(point):
            run = (point[0]-self.start[0])*dx+(point[1]-self.start[1])*dy
            if run < -1e-9:
                return floor_z
            step = min(self.risers, max(1, int(math_floor(run/self.tread_length+1e-9))+1))
            return floor_z+step*self.riser_height

        return RailingPath(((*start_xy, floor_z+self.riser_height),
                            (*end_xy, self.storey.elevation+self.end_height)), support_height)


class CustomStair(ifcopenshell.entity_instance):
    """An ``IfcStair`` made from explicitly shaped horizontal treads."""

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        storey: Storey,
        *,
        flight: ifcopenshell.entity_instance,
        tread_elements: tuple[ifcopenshell.entity_instance, ...],
        step_polygons: tuple[tuple[tuple[float, float], ...], ...],
        height: float,
        start_height: float,
        step_height: float,
        tread_thickness: float,
        placement: np.ndarray,
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "storey", storey)
        object.__setattr__(self, "flight", flight)
        object.__setattr__(self, "tread_elements", tread_elements)
        object.__setattr__(self, "components", tread_elements)
        object.__setattr__(self, "step_polygons", step_polygons)
        object.__setattr__(self, "steps", len(step_polygons))
        object.__setattr__(self, "risers", len(step_polygons))
        object.__setattr__(self, "treads", len(step_polygons))
        object.__setattr__(self, "height", height)
        object.__setattr__(self, "start_height", start_height)
        object.__setattr__(self, "end_height", start_height + height)
        object.__setattr__(self, "step_height", step_height)
        object.__setattr__(self, "riser_height", step_height)
        object.__setattr__(self, "tread_thickness", tread_thickness)
        object.__setattr__(self, "construction", "custom")
        object.__setattr__(self, "underside", "open")
        object.__setattr__(self, "placement", placement)

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this custom stair as its underlying IFC entity."""
        return self


class Wall(ifcopenshell.entity_instance):
    """An ``IfcWall`` with convenience methods for hosted elements.

    The class is an IfcOpenShell entity instance, so it can be passed directly
    to IfcOpenShell APIs.  Door and window ``at`` distances locate the start
    of their wall opening from the wall's supplied start point.
    """

    def __init__(
        self,
        element: ifcopenshell.entity_instance,
        storey: Storey,
        *,
        start: tuple[float, float],
        end: tuple[float, float],
        length: float,
        height: float,
        start_height: float,
        thickness: float,
        body_offset: float,
        surface_style: ifcopenshell.entity_instance | None,
        cuts: tuple[WallCut, ...],
    ) -> None:
        super().__init__(element.wrapped_data, element.file)
        object.__setattr__(self, "storey", storey)
        object.__setattr__(self, "start", start)
        object.__setattr__(self, "end", end)
        object.__setattr__(self, "length", length)
        object.__setattr__(self, "height", height)
        object.__setattr__(self, "start_height", start_height)
        object.__setattr__(self, "end_height", start_height + height)
        object.__setattr__(self, "thickness", thickness)
        object.__setattr__(self, "body_offset", body_offset)
        object.__setattr__(self, "surface_style", surface_style)
        object.__setattr__(self, "cuts", cuts)
        object.__setattr__(self, "_openings", [])
        object.__setattr__(self, "_recesses", [])
        object.__setattr__(self, "_vertical_material_layers", None)

    @property
    def element(self) -> ifcopenshell.entity_instance:
        """Return this wall as its underlying IFC entity."""
        return self

    def set_vertical_material_layers(
        self,
        layers: Sequence[tuple[str, Number]],
        *,
        type_name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Assign bottom-to-top material layers without splitting the wall.

        The wall remains one geometric and semantic element, so its existing
        doors, windows, openings, placement, joins, and body representation
        remain unchanged.  Layer thicknesses are measured upward from the
        wall bottom and must add up to the wall height.  Apply wall joins
        before calling this method because joining regenerates conventional
        ``AXIS2`` wall constructions.

        Walls with the same ``type_name``, thickness, and layer sequence
        reuse one generated ``IfcWallType``.
        """
        if isinstance(layers, (str, bytes)):
            raise TypeError("layers must be a sequence of layer pairs")
        try:
            supplied_layers = list(layers)
        except TypeError as error:
            raise TypeError(
                "layers must be a sequence of layer pairs"
            ) from error
        if not supplied_layers:
            raise ValueError("layers must contain at least one layer")

        normalised_layers: list[tuple[str, float]] = []
        for index, supplied_layer in enumerate(supplied_layers, start=1):
            if isinstance(supplied_layer, (str, bytes)):
                raise TypeError(
                    f"layer {index} must contain a material name and thickness"
                )
            try:
                material_name, layer_thickness = supplied_layer
            except (TypeError, ValueError) as error:
                raise TypeError(
                    f"layer {index} must contain a material name and thickness"
                ) from error
            material_name = _name(
                material_name, f"layer {index} material name"
            )
            layer_thickness = _number(
                layer_thickness, f"layer {index} thickness"
            )
            if layer_thickness <= 0:
                raise ValueError(
                    f"layer {index} thickness must be greater than zero"
                )
            normalised_layers.append((material_name, layer_thickness))

        total_height = sum(
            layer_thickness
            for _, layer_thickness in normalised_layers
        )
        if not isclose(total_height, self.height, abs_tol=1e-9):
            raise ValueError("vertical material layers must equal wall height")

        model = self.storey.house.model
        current_type = ifcopenshell.util.element.get_type(self)
        resolved_type_name = (
            _name(type_name, "type_name")
            if type_name is not None
            else (
                f"{current_type.Name} - vertical material layers"
                if current_type is not None and current_type.Name
                else "Vertical material wall"
            )
        )
        normalised_layer_tuple = tuple(normalised_layers)
        type_key = (
            resolved_type_name,
            self.thickness,
            normalised_layer_tuple,
        )
        vertical_type = self.storey.house._vertical_wall_types.get(type_key)
        if vertical_type is None:
            vertical_type = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcWallType",
                name=resolved_type_name,
            )
            layer_set = ifcopenshell.api.material.add_material_set(
                model,
                name=resolved_type_name,
                set_type="IfcMaterialLayerSet",
            )
            for material_name, layer_thickness in normalised_layer_tuple:
                material = self.storey.house._materials.get(material_name)
                if material is None:
                    material = ifcopenshell.api.material.add_material(
                        model,
                        name=material_name,
                    )
                    self.storey.house._materials[material_name] = material
                material_layer = ifcopenshell.api.material.add_layer(
                    model,
                    layer_set=layer_set,
                    material=material,
                    name=material_name,
                )
                ifcopenshell.api.material.edit_layer(
                    model,
                    layer=material_layer,
                    attributes={"LayerThickness": layer_thickness},
                )
            ifcopenshell.api.material.assign_material(
                model,
                products=[vertical_type],
                type="IfcMaterialLayerSet",
                material=layer_set,
            )
            self.storey.house._vertical_wall_types[type_key] = vertical_type

        ifcopenshell.api.type.assign_type(
            model,
            related_objects=[self],
            relating_type=vertical_type,
            should_map_representations=False,
        )
        material_relationship = ifcopenshell.api.material.assign_material(
            model,
            products=[self],
            type="IfcMaterialLayerSetUsage",
        )
        usage = material_relationship.RelatingMaterial
        ifcopenshell.api.material.edit_layer_usage(
            model,
            usage=usage,
            attributes={
                "LayerSetDirection": "AXIS3",
                "DirectionSense": "POSITIVE",
                "OffsetFromReferenceLine": 0.0,
            },
        )
        object.__setattr__(
            self,
            "_vertical_material_layers",
            normalised_layer_tuple,
        )
        return vertical_type

    def _subtract_material_band(
        self,
        *,
        start_height: float,
        height: float,
        width: float,
        center_offset: float,
        runs: Sequence[tuple[float, float]],
    ) -> None:
        """Remove a structural band without introducing a hosted opening."""
        model = self.storey.house.model
        body = ifcopenshell.util.representation.get_representation(
            self, "Model", "Body", "MODEL_VIEW"
        )
        builder = ShapeBuilder(model)
        overlap = 0.01
        boolean_ids = json.loads(
            ifcopenshell.util.element.get_pset(self, "BBIM_Boolean", "Data") or "[]"
        )
        for start, end in runs:
            # Overrun only the outer wall ends, never the concrete/opening
            # boundaries: a partial-height opening may retain masonry there.
            start = start - overlap if isclose(start, 0.0, abs_tol=1e-9) else start
            end = end + overlap if isclose(end, self.length, abs_tol=1e-9) else end
            cutter = builder.extrude(
                builder.rectangle(size=(end - start, width)),
                magnitude=height,
                position=(start, center_offset - width / 2,
                          start_height - self.start_height),
            )
            for item in tuple(body.Items):
                boolean_ids.extend(boolean.id() for boolean in ifcopenshell.api.geometry.add_boolean(
                    model, first_item=item, second_items=[cutter], operator="DIFFERENCE"
                ))
        body.RepresentationType = "CSG"
        pset = ifcopenshell.api.pset.add_pset(model, product=self, name="BBIM_Boolean")
        ifcopenshell.api.pset.edit_pset(
            model, pset=pset, properties={"Data": json.dumps(boolean_ids)}
        )

    def _validate_opening(
        self,
        *,
        opening_start: Number,
        width: Number,
        height: Number,
        sill_height: Number,
        check_recesses: bool = True,
        allow_height_overflow: bool = False,
    ) -> tuple[float, float, float, float]:
        opening_start = _number(opening_start, "opening start")
        width = _number(width, "width")
        height = _number(height, "height")
        sill_height = _number(sill_height, "sill_height")
        if width <= 0:
            raise ValueError("width must be greater than zero")
        if height <= 0:
            raise ValueError("height must be greater than zero")
        if sill_height < 0 and not allow_height_overflow:
            raise ValueError("sill_height must not be negative")
        if sill_height < self.start_height and not allow_height_overflow:
            raise ValueError("opening must not start below the wall")

        opening_end = opening_start + width
        opening_top = sill_height + height
        tolerance = 1e-9
        if opening_start < -tolerance or opening_end > self.length + tolerance:
            raise ValueError("opening must fit within the wall length")
        if opening_top > self.end_height + tolerance and not allow_height_overflow:
            raise ValueError("opening must fit within the wall height")

        for existing_start, existing_end, existing_bottom, existing_top in self._openings:
            overlaps_horizontally = (
                opening_start < existing_end - tolerance
                and existing_start < opening_end - tolerance
            )
            overlaps_vertically = (
                sill_height < existing_top - tolerance
                and existing_bottom < opening_top - tolerance
            )
            if overlaps_horizontally and overlaps_vertically:
                raise ValueError("opening overlaps another opening in this wall")

        if check_recesses:
            for (
                existing_start,
                existing_end,
                existing_bottom,
                existing_top,
                _,
                _,
            ) in self._recesses:
                overlaps_horizontally = (
                    opening_start < existing_end - tolerance
                    and existing_start < opening_end - tolerance
                )
                overlaps_vertically = (
                    sill_height < existing_top - tolerance
                    and existing_bottom < opening_top - tolerance
                )
                if overlaps_horizontally and overlaps_vertically:
                    raise ValueError("opening overlaps a recess in this wall")

        return opening_start, width, height, sill_height

    def _placement(self, along: float, elevation: float) -> np.ndarray:
        direction_x = (self.end[0] - self.start[0]) / self.length
        direction_y = (self.end[1] - self.start[1]) / self.length
        placement = np.eye(4)
        placement[0, 0] = direction_x
        placement[0, 1] = -direction_y
        placement[1, 0] = direction_y
        placement[1, 1] = direction_x
        placement[0, 3] = self.start[0] + along * direction_x
        placement[1, 3] = self.start[1] + along * direction_y
        placement[2, 3] = self.storey.elevation + elevation
        return placement

    def _create_opening(
        self,
        *,
        name: str,
        opening_start: float,
        width: float,
        height: float,
        sill_height: float,
    ) -> ifcopenshell.entity_instance:
        model = self.storey.house.model
        opening = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcOpeningElement",
            name=name,
            predefined_type="OPENING",
        )
        overlap = 0.05
        representation = ifcopenshell.api.geometry.add_wall_representation(
            model,
            context=self.storey.house._body_context,
            length=width,
            height=height,
            thickness=self.thickness + 2 * overlap,
            offset=self.body_offset - overlap,
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=opening,
            representation=representation,
        )
        ifcopenshell.api.feature.add_feature(
            model,
            feature=opening,
            element=self,
        )
        placement = self._placement(opening_start, sill_height)
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=opening,
            matrix=placement,
            is_si=True,
        )
        return opening

    def add_recess(
        self,
        *,
        at: Number,
        width: Number,
        depth: Number,
        height: Number,
        sill_height: Number = 0,
        side: WallSide = "right",
        top_extension: Number = 0,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Cut a rectangular partial-depth recess into one wall face.

        ``at`` and ``width`` locate the recess along the wall.  ``depth`` is
        measured inward from the selected finished wall face, while
        ``sill_height`` is relative to the storey elevation and ``height`` is
        the vertical extent of the recess.  ``side`` is viewed while looking
        from the wall's ``start`` towards its ``end``.  ``top_extension`` may
        extend the cutting solid into known empty space above a clipped wall;
        it does not change the recorded nominal recess height.

        The cutting solid extends slightly beyond the selected wall face to
        keep the Boolean reliable.  Its inner face, bottom, width, and nominal
        height remain exact.
        """
        side = _enum(side, "side", {"LEFT", "RIGHT"}).lower()
        depth = _number(depth, "depth")
        height = _number(height, "height")
        sill_height = _number(sill_height, "sill_height")
        top_extension = _number(top_extension, "top_extension")
        if depth <= 0:
            raise ValueError("depth must be greater than zero")
        if depth >= self.thickness:
            raise ValueError("depth must be less than the wall thickness")
        if height <= 0:
            raise ValueError("height must be greater than zero")
        if top_extension < 0:
            raise ValueError("top_extension must not be negative")

        recess_start, width, height, sill_height = self._validate_opening(
            opening_start=at,
            width=width,
            height=height,
            sill_height=sill_height,
            check_recesses=False,
        )
        recess_end = recess_start + width
        recess_top = sill_height + height
        tolerance = 1e-9
        for (
            existing_start,
            existing_end,
            existing_bottom,
            existing_top,
            existing_side,
            existing_depth,
        ) in self._recesses:
            overlaps_along_wall = (
                recess_start < existing_end - tolerance
                and existing_start < recess_end - tolerance
            )
            overlaps_vertically = (
                sill_height < existing_top - tolerance
                and existing_bottom < recess_top - tolerance
            )
            overlaps_through_depth = (
                side == existing_side
                or depth + existing_depth > self.thickness + tolerance
            )
            if (
                overlaps_along_wall
                and overlaps_vertically
                and overlaps_through_depth
            ):
                raise ValueError("recess overlaps another recess in this wall")

        self.storey._recess_count += 1
        recess_name = (
            _name(name, "name")
            if name is not None
            else f"Wall Recess {self.storey._recess_count}"
        )
        model = self.storey.house.model
        recess = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcOpeningElement",
            name=recess_name,
            predefined_type="RECESS",
        )
        overlap = 0.01
        if side == "left":
            body_offset = self.body_offset + self.thickness - depth
        else:
            body_offset = self.body_offset - overlap
        representation = ifcopenshell.api.geometry.add_wall_representation(
            model,
            context=self.storey.house._body_context,
            length=width,
            height=height + top_extension,
            thickness=depth + overlap,
            offset=body_offset,
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=recess,
            representation=representation,
        )
        ifcopenshell.api.feature.add_feature(
            model,
            feature=recess,
            element=self,
        )
        placement = self._placement(recess_start, sill_height)
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=recess,
            matrix=placement,
            is_si=True,
        )
        self._recesses.append(
            (
                recess_start,
                recess_end,
                sill_height,
                recess_top,
                side,
                depth,
            )
        )
        return recess

    def _add_overhead_line(
        self,
        *,
        name: str,
        opening_start: float,
        opening_width: float,
        opening_bottom: float,
        opening_top: float,
        wall_faces: bool = False,
        show_line: bool = True,
        wall_face_widths: tuple[float, float] | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add plan opening linework, or invisible sources for its white mask."""
        model = self.storey.house.model
        annotation = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{name} Overhead",
            predefined_type="LINEWORK",
        )
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[annotation],
            relating_structure=self.storey.element,
        )
        if wall_faces:
            curves = []
            for y, face_width in zip(
                (self.body_offset, self.body_offset + self.thickness),
                wall_face_widths or (opening_width, opening_width),
            ):
                inset = min(0.025, face_width / 4)
                point_list = model.createIfcCartesianPointList2D(
                    [(inset, y), (face_width - inset, y)]
                )
                curves.append(
                    model.createIfcIndexedPolyCurve(point_list, None, False)
                )
            representation = model.createIfcShapeRepresentation(
                self.storey.house._annotation_context,
                "Annotation",
                "GeometricCurveSet",
                [model.createIfcGeometricCurveSet(curves)],
            )
            classes = "door-overhead"
        else:
            wall_centre = self.body_offset + self.thickness / 2
            representation = ifcopenshell.api.geometry.add_axis_representation(
                model,
                context=self.storey.house._annotation_context,
                axis=[(0.0, wall_centre), (opening_width, wall_centre)],
            )
            classes = "solid"
        if not show_line:
            classes = "opening-mask-source"
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=annotation,
            representation=representation,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=annotation,
            matrix=self._placement(opening_start, 0),
            is_si=True,
        )
        pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=pset,
            properties={
                "Classes": classes,
                "OpeningBottom": opening_bottom,
                "OpeningTop": opening_top,
            },
        )
        house = self.storey.house
        house._plan_annotations.append(annotation)
        for drawing in house._drawings:
            if (
                drawing.view == "plan"
                and drawing._automatic_plan_annotations
                and drawing._includes_storey(self.storey)
            ):
                ifcopenshell.api.group.assign_group(
                    model,
                    group=drawing.group,
                    products=[annotation],
                )
        return annotation

    def _place_filling(
        self,
        filling: ifcopenshell.entity_instance,
        opening: ifcopenshell.entity_instance,
        placement: np.ndarray,
    ) -> None:
        model = self.storey.house.model
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[filling],
            relating_structure=self.storey.element,
        )
        ifcopenshell.api.feature.add_filling(
            model,
            opening=opening,
            element=filling,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=filling,
            matrix=placement,
            is_si=True,
        )

    def _set_door_open_angle(
        self,
        door: ifcopenshell.entity_instance,
        *,
        operation: str,
        open_angle: float,
        reverse_swing: bool,
        width: float,
        panel_offset_x: float,
        panel_offset_y: float,
    ) -> None:
        """Rotate only the movable items in a door's 3D body representation."""
        _rotate_door_framing(
            self.storey.house.model,
            door,
            operation=operation,
            angle=open_angle,
            reverse_swing=reverse_swing,
            width=width,
            panel_offset_x=panel_offset_x,
            pivot_y=self.body_offset + panel_offset_y,
        )

    def _add_door_casings(
        self,
        door: ifcopenshell.entity_instance,
        body_representation: ifcopenshell.entity_instance,
        *,
        width: float,
        height: float,
        opening_width: float,
        opening_height: float,
        lining_thickness: float,
        casing_overlap: float,
        casing_depth: float,
    ) -> None:
        """Cover the rough-opening clearance on both wall faces."""
        if casing_depth == 0:
            return

        side_clearance = (opening_width - width) / 2
        head_clearance = opening_height - height
        outer_left = -side_clearance - casing_overlap
        outer_right = width + side_clearance + casing_overlap
        outer_top = height + head_clearance + casing_overlap
        inner_left = lining_thickness
        inner_right = width - lining_thickness
        inner_top = height - lining_thickness
        profile_points = [
            (outer_left, 0.0),
            (outer_left, outer_top),
            (outer_right, outer_top),
            (outer_right, 0.0),
            (inner_right, 0.0),
            (inner_right, inner_top),
            (inner_left, inner_top),
            (inner_left, 0.0),
        ]

        builder = ShapeBuilder(self.storey.house.model)
        profile = builder.polyline(profile_points, closed=True)
        casings = [
            builder.extrude(
                profile,
                magnitude=casing_depth,
                **builder.extrude_kwargs("Y"),
            )
            for _ in range(2)
        ]
        builder.translate(
            casings[0],
            (0.0, self.body_offset - casing_depth, 0.0),
        )
        builder.translate(
            casings[1],
            (0.0, self.body_offset + self.thickness, 0.0),
        )
        body_representation.Items = [*body_representation.Items, *casings]
        ifcopenshell.api.geometry.add_shape_aspect(
            self.storey.house.model,
            "Casing",
            items=casings,
            representation=body_representation,
            part_of_product=door.Representation,
        )

    def _reverse_door_plan_swing(
        self,
        representation: ifcopenshell.entity_instance,
    ) -> None:
        """Mirror the plan leaf onto the opposite room-side wall face."""
        items = list(representation.Items)
        if len(items) < 3:
            raise RuntimeError("unexpected door plan representation structure")
        ShapeBuilder(self.storey.house.model).mirror(
            items[2:],
            mirror_axes=(0.0, 1.0),
            mirror_point=(0.0, self.body_offset + self.thickness / 2),
        )

    def add_opening(
        self,
        *,
        at: Number,
        width: Number,
        height: Number,
        sill_height: Number = 0,
        show_overhead: bool = False,
        plan_mask_width: Number | Sequence[Number] | None = None,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Cut an unfilled rectangular opening in this wall.

        ``at`` locates the start of the opening along the wall and
        ``sill_height`` and ``height`` are the bottom and top coordinates
        measured above the storey elevation, matching ``add_window`` and
        ``add_door``. Unfilled openings have no wall-continuation lines by
        default. ``show_overhead=True`` explicitly adds thin solid plan-only
        wall linework across the opening. A white mask still hides projected
        wall edges when the opening intersects the plan's cut height.
        ``plan_mask_width`` can shorten that mask from the opening's end
        when modelled infill occupies part of it. The physical opening and
        its construction-opening dimensions retain the full ``width``.
        A pair of widths sets the ends independently at the two wall faces
        (``body_offset`` first), forming a trapezoid beside angled infill.
        """
        if not isinstance(show_overhead, bool):
            raise TypeError("show_overhead must be a boolean")
        top_height = _number(height, "height")
        sill_height = _number(sill_height, "sill_height")
        if top_height <= sill_height:
            raise ValueError("height must be greater than sill_height")
        opening_height = top_height - sill_height
        opening_start, width, opening_height, sill_height = (
            self._validate_opening(
                opening_start=at,
                width=width,
                height=opening_height,
                sill_height=sill_height,
            )
        )
        if isinstance(plan_mask_width, Sequence) and not isinstance(plan_mask_width, (str, bytes)):
            if len(plan_mask_width) != 2:
                raise ValueError("plan_mask_width must contain exactly two widths")
            mask_widths = tuple(_number(value, "plan_mask_width") for value in plan_mask_width)
        else:
            mask_width = width if plan_mask_width is None else _number(plan_mask_width, "plan_mask_width")
            mask_widths = (mask_width, mask_width)
        if any(not 0 < value <= width for value in mask_widths):
            raise ValueError("plan_mask_width must be greater than zero and no larger than width")

        self.storey._opening_count += 1
        opening_name = (
            _name(name, "name")
            if name is not None
            else f"Wall Opening {self.storey._opening_count}"
        )
        opening = self._create_opening(
            name=opening_name,
            opening_start=opening_start,
            width=width,
            height=opening_height,
            sill_height=sill_height,
        )
        self._openings.append(
            (
                opening_start,
                opening_start + width,
                sill_height,
                sill_height + opening_height,
            )
        )
        # Keep the mask independent of the visible wall-continuation style:
        # Bonsai may project the lintel/wall edges into this clear opening.
        self._add_overhead_line(
            name=opening_name,
            opening_start=opening_start,
            opening_width=width,
            opening_bottom=sill_height,
            opening_top=sill_height + opening_height,
            wall_faces=True,
            show_line=show_overhead,
            wall_face_widths=mask_widths,
        )
        return opening

    def _glaze_door_leaf(
        self,
        door: ifcopenshell.entity_instance,
        body: ifcopenshell.entity_instance,
    ) -> list[ifcopenshell.entity_instance]:
        """Replace generated solid leaves with window-style frames and glass.

        IfcOpenShell groups each leaf and its two handles in the Framing
        aspect. Keep the handles and exact closed-leaf bounds, including
        mirrored second leaves and the different offsets of sliding doors.
        """
        model = self.storey.house.model
        builder = ShapeBuilder(model)
        framing = next(aspect for aspect in door.Representation.HasShapeAspects if aspect.Name == "Framing")
        representation = next(rep for rep in framing.ShapeRepresentations
                              if rep.ContextOfItems == self.storey.house._body_context)
        leaf_count = 2 if door.OperationType.startswith("DOUBLE_DOOR") else 1
        if len(representation.Items) != leaf_count * 3:
            raise RuntimeError("unexpected generated door leaf/handle geometry")
        replacements = {}
        glass_items = []
        for panel in representation.Items[::3]:
            coordinates = builder.get_polyline_coords(panel.SweptArea.OuterCurve)
            base = np.column_stack((coordinates, np.zeros(len(coordinates))))
            top = base + np.asarray(panel.ExtrudedDirection.DirectionRatios) * float(panel.Depth)
            placement = ifcopenshell.util.placement.get_axis2placement(panel.Position)
            points = np.vstack((base, top)) @ placement[:3, :3].T + placement[:3, 3]
            minimum, maximum = points.min(axis=0), points.max(axis=0)
            size = maximum - minimum
            frame_thickness = min(.08, size[0] / 4, size[2] / 4)
            frame, = create_ifc_window_frame_simple(builder, size, frame_thickness, minimum)
            glass_thickness = min(.01, size[1])
            glass_position = minimum + (0, (size[1] - glass_thickness) / 2, 0)
            glass = builder.extrude(
                builder.deep_copy(frame.SweptArea.InnerCurves[0]),
                glass_thickness, position=glass_position, **builder.extrude_kwargs("Y"),
            )
            replacements[panel] = frame
            glass_items.append(glass)
        representation.Items = [replacements.get(item, item) for item in representation.Items]
        body.Items = [replacements.get(item, item) for item in body.Items] + glass_items
        ifcopenshell.api.geometry.add_shape_aspect(
            model, "Glazing", items=glass_items, representation=body,
            part_of_product=door.Representation,
        )
        for panel in replacements:
            ifcopenshell.util.element.remove_deep2(model, panel)
        return glass_items

    def _door_through_wall_spans(
        self,
        walls: Sequence[Wall] | None,
        *,
        at: float,
        width: float,
        bottom: float,
        top: float,
    ) -> tuple[tuple[Wall, float, float, float, float], ...]:
        """Validate all extra wall cuts in world coordinates before changing IFC."""
        if walls is None:
            return ()
        if isinstance(walls, (str, bytes)):
            raise TypeError("through_walls must be a sequence of Wall objects")
        walls = tuple(walls)
        tangent = (np.asarray(self.end)-self.start)/self.length
        opening_start = np.asarray(self.start)+at*tangent
        opening_end = opening_start+width*tangent
        world_bottom = self.storey.elevation+bottom
        world_top = self.storey.elevation+top
        spans = []
        seen = {self.id()}
        for wall in walls:
            if not isinstance(wall, Wall):
                raise TypeError("through_walls must contain Wall objects")
            if wall.file is not self.file or wall.storey.house is not self.storey.house:
                raise ValueError("through_walls must belong to this house")
            if wall.id() in seen:
                raise ValueError("through_walls must contain distinct walls other than the host")
            seen.add(wall.id())
            wall_tangent = (np.asarray(wall.end)-wall.start)/wall.length
            if not isclose(abs(float(tangent @ wall_tangent)), 1.0, abs_tol=1e-9):
                raise ValueError("through_walls must be parallel to the host wall")
            normal = np.array((-tangent[1], tangent[0]))
            if abs(float((np.asarray(wall.start)-self.start) @ normal)) > 1e-8:
                raise ValueError("through_walls must be aligned with the host wall")
            along = sorted(float((point-wall.start) @ wall_tangent)
                           for point in (opening_start, opening_end))
            lo = max(world_bottom, wall.storey.elevation+wall.start_height)-wall.storey.elevation
            hi = min(world_top, wall.storey.elevation+wall.end_height)-wall.storey.elevation
            if hi <= lo+1e-9:
                raise ValueError("each through_wall must intersect the door opening vertically")
            wall._validate_opening(opening_start=along[0], width=along[1]-along[0],
                                   height=hi-lo, sill_height=lo)
            spans.append((wall, along[0], along[1]-along[0], lo, hi))
        if spans:
            all_walls = (self, *walls)
            if (world_bottom < min(w.storey.elevation+w.start_height for w in all_walls)-1e-9
                    or world_top > max(w.storey.elevation+w.end_height for w in all_walls)+1e-9):
                raise ValueError("door opening must fit within the combined wall height")
            if (world_top <= self.storey.elevation+self.start_height+1e-9
                    or world_bottom >= self.storey.elevation+self.end_height-1e-9):
                raise ValueError("door opening must intersect its host wall")
        return tuple(spans)

    def add_door(
        self,
        *,
        at: Number,
        width: Number,
        height: Number,
        clear_height: Number | None = None,
        sill_height: Number = 0,
        opening_width: Number | None = None,
        opening_height: Number | None = None,
        through_walls: Sequence[Wall] | None = None,
        through_elements: Sequence[FloorLayer | CeilingLayer] | None = None,
        operation: DoorOperation = "SINGLE_SWING_LEFT",
        open_angle: Number = 0,
        reverse_swing: bool = False,
        show_overhead: bool = True,
        casing_overlap: Number = 0.025,
        casing_depth: Number = 0.005,
        color: str | None = None,
        transparency: Number = 0,
        glazed: bool = False,
        glass_transparency: Number = 0.75,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Cut and fill a door opening in this wall.

        ``at`` is the start of the rough opening measured from the wall start.
        The actual door is centred horizontally in ``opening_width`` and its
        bottom is ``sill_height`` metres above the storey elevation.  As with
        ``add_window``, ``height`` is the door's top coordinate, not its
        vertical size.  ``opening_height`` is likewise the rough opening's top
        coordinate and defaults to ``height``.  ``clear_height`` remains a
        physical size: it records the usable walking height for plan
        annotations without changing the construction geometry and defaults
        to ``height - sill_height``.  ``open_angle`` rotates only the 3D leaf
        and defaults to zero, so the door is closed in 3D while retaining its
        normal plan swing symbol. The plan symbol is drawn halfway up the
        door so finished-floor layers do not hide doors starting at slab level.
        Plan exports lower that 2D symbol just below the cut when necessary;
        the physical door and its opening keep their original placement.
        ``reverse_swing`` opens the leaf on the opposite side of the wall
        without changing its hinge end, in both 3D and plan. For sliding doors,
        it moves the leaf to the opposite wall face, keeping the sliding direction.
        ``show_overhead``
        adds thin solid plan-only wall linework across the rough opening. Casings
        on both wall faces bridge any clearance between the door and rough
        opening; ``casing_overlap`` is how far they continue over the wall
        beyond the rough opening and ``casing_depth`` is their projection from
        each wall face.  Set ``casing_depth`` to zero to omit them.  ``color``
        and ``transparency`` affect only the 3D body. ``glazed=True`` replaces
        the solid leaf with an 80 mm frame (scaled down for small leaves) and
        a centred 10 mm pane, retaining handles and the plan swing. Glazed
        doors use the window color by default; ``color`` overrides it.
        ``glass_transparency`` controls only the pane, as for windows.

        ``through_walls`` cuts aligned walls on other storeys for one continuous
        door. Heights still use this host's storey datum. The full-height opening
        and the single door belong to this host; additional wall openings are
        clipped to their walls' vertical extents. Reversed wall directions and
        different wall thicknesses are supported. The door is also included in
        drawings scoped to any affected wall. ``through_elements`` optionally
        cuts floor/ceiling layers across the rough opening and host-wall depth.
        """
        operation = _enum(operation, "operation", _DOOR_OPERATIONS)
        open_angle = _number(open_angle, "open_angle")
        if not 0 <= open_angle <= 180:
            raise ValueError("open_angle must be between 0 and 180 degrees")
        if not isinstance(reverse_swing, bool):
            raise TypeError("reverse_swing must be a boolean")
        if not isinstance(show_overhead, bool):
            raise TypeError("show_overhead must be a boolean")
        if not isinstance(glazed, bool):
            raise TypeError("glazed must be a boolean")
        glass_transparency = _number(glass_transparency, "glass_transparency")
        if not 0 <= glass_transparency <= 1:
            raise ValueError("glass_transparency must be between zero and one")
        casing_overlap = _number(casing_overlap, "casing_overlap")
        casing_depth = _number(casing_depth, "casing_depth")
        if casing_overlap < 0:
            raise ValueError("casing_overlap must not be negative")
        if casing_depth < 0:
            raise ValueError("casing_depth must not be negative")
        surface_style = self.storey.house._surface_style(
            "window" if glazed else "door",
            color=color,
            transparency=transparency,
        )
        at = _number(at, "at")
        width = _number(width, "width")
        top_height = _number(height, "height")
        sill_height = _number(sill_height, "sill_height")
        if width <= 0:
            raise ValueError("width must be greater than zero")
        if top_height <= sill_height:
            raise ValueError("height must be greater than sill_height")
        door_height = top_height - sill_height
        clear_height = (
            door_height
            if clear_height is None
            else _number(clear_height, "clear_height")
        )
        if clear_height <= 0:
            raise ValueError("clear_height must be greater than zero")
        if clear_height > door_height + 1e-9:
            raise ValueError(
                "clear_height must not be greater than height - sill_height"
            )
        opening_width = (
            width
            if opening_width is None
            else _number(opening_width, "opening_width")
        )
        opening_top_height = (
            top_height
            if opening_height is None
            else _number(opening_height, "opening_height")
        )
        tolerance = 1e-9
        if opening_width < width - tolerance:
            raise ValueError("opening_width must not be smaller than width")
        if opening_top_height <= sill_height:
            raise ValueError("opening_height must be greater than sill_height")
        if opening_top_height < top_height - tolerance:
            raise ValueError("opening_height must not be smaller than height")
        rough_opening_height = opening_top_height - sill_height
        extra_wall_spans = self._door_through_wall_spans(
            through_walls, at=at, width=opening_width,
            bottom=sill_height, top=opening_top_height,
        )
        if isinstance(through_elements, (str, bytes)):
            raise TypeError("through_elements must be a sequence of floor/ceiling layers")
        extra_elements = () if through_elements is None else tuple(through_elements)
        for element in extra_elements:
            if not isinstance(element, (FloorLayer, CeilingLayer)):
                raise TypeError("through_elements must contain floor/ceiling layers")
            if element.file is not self.file or element.storey.house is not self.storey.house:
                raise ValueError("through_elements must belong to this house")
        if len({element.id() for element in extra_elements}) != len(extra_elements):
            raise ValueError("through_elements must contain distinct layers")
        opening_start, opening_width, opening_height, sill_height = (
            self._validate_opening(
                opening_start=at,
                width=opening_width,
                height=rough_opening_height,
                sill_height=sill_height,
                allow_height_overflow=bool(extra_wall_spans),
            )
        )
        door_start = opening_start + (opening_width - width) / 2
        filling_placement = self._placement(door_start, sill_height)
        self.storey._door_count += 1
        door_name = (
            _name(name, "name")
            if name is not None
            else f"Door {self.storey._door_count}"
        )
        opening = self._create_opening(
            name=f"{door_name} Opening",
            opening_start=opening_start,
            width=opening_width,
            height=opening_height,
            sill_height=sill_height,
        )

        model = self.storey.house.model
        door = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcDoor",
            name=door_name,
            predefined_type="DOOR",
        )
        door.OverallWidth = width
        door.OverallHeight = door_height
        door.OperationType = operation
        panel_offset_x = min(0.025, width / 4)
        panel_offset_y = min(0.025, self.thickness / 4)
        lining_thickness = min(0.05, width / 4, door_height / 4)
        door_properties = ifcopenshell.api.pset.add_pset(
            model,
            product=door,
            name="EPset_Door",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=door_properties,
            properties={
                "ClearHeight": clear_height,
                "OpenAngle": open_angle,
                "ReverseSwing": reverse_swing,
                "PanelOffsetX": panel_offset_x,
                "BodyPivotY": self.body_offset + panel_offset_y,
                "CasingOverlap": casing_overlap,
                "CasingDepth": casing_depth,
                "Glazed": glazed,
                "GlassTransparency": glass_transparency if glazed else None,
                "OpeningWalls": json.dumps([self.GlobalId, *(wall.GlobalId for wall, *_ in extra_wall_spans)])
                    if extra_wall_spans else None,
            },
        )
        lining_properties = {
            "LiningDepth": self.thickness,
            "LiningThickness": lining_thickness,
            "LiningOffset": self.body_offset,
            "LiningToPanelOffsetX": panel_offset_x,
            "LiningToPanelOffsetY": panel_offset_y,
            # IfcOpenShell only creates its built-in casings when
            # LiningOffset is zero.  Add consistently positioned casings below
            # instead, including for centred and asymmetrically layered walls.
            "CasingDepth": 0.0,
            "CasingThickness": 0.0,
        }
        door.Representation = model.createIfcProductDefinitionShape()
        body_representation = ifcopenshell.api.geometry.add_door_representation(
            model,
            context=self.storey.house._body_context,
            overall_height=door_height,
            overall_width=width,
            operation_type=operation,
            lining_properties=lining_properties,
            part_of_product=door.Representation,
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=door,
            representation=body_representation,
        )
        if reverse_swing and "SLIDING" in operation:
            # Mirror the generated vertical leaf solids before glazing replaces
            # them with frames extruded along Y, which ShapeBuilder.mirror does
            # not handle correctly. Glazing then inherits the reversed position.
            framing = next(aspect for aspect in door.Representation.HasShapeAspects
                           if aspect.Name == "Framing")
            items = [item for representation in framing.ShapeRepresentations
                     for item in representation.Items]
            ShapeBuilder(model).mirror(
                items, mirror_axes=(0.0, 1.0),
                mirror_point=(0.0, self.body_offset+self.thickness/2),
            )
        glass_items = self._glaze_door_leaf(door, body_representation) if glazed else []
        self._add_door_casings(
            door,
            body_representation,
            width=width,
            height=door_height,
            opening_width=opening_width,
            opening_height=opening_height,
            lining_thickness=lining_thickness,
            casing_overlap=casing_overlap,
            casing_depth=casing_depth,
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body_representation,
                styles=[surface_style],
            )
        if glass_items:
            glass_color = color
            if glass_color is None and "window" not in self.storey.house._default_colors:
                glass_color = "#B7D9E8"
            glass_style = self.storey.house._surface_style(
                "window", color=glass_color, transparency=glass_transparency,
            )
            for item in glass_items:
                ifcopenshell.api.style.assign_item_style(model, item=item, style=glass_style)
        self._set_door_open_angle(
            door,
            operation=operation,
            open_angle=open_angle,
            reverse_swing=reverse_swing,
            width=width,
            panel_offset_x=panel_offset_x,
            panel_offset_y=panel_offset_y,
        )

        plan_representation = ifcopenshell.api.geometry.add_door_representation(
            model,
            context=self.storey.house._plan_body_context,
            overall_height=door_height,
            overall_width=width,
            operation_type=operation,
            lining_properties=lining_properties,
        )
        if plan_representation is not None:
            if reverse_swing:
                self._reverse_door_plan_swing(plan_representation)
            # Keep the 2D curves above the floor independently of the rough
            # opening's sill. Map them upward without moving the 3D door or
            # changing their XY coordinates, swing direction, or dimensions.
            plan_representation = ifcopenshell.api.geometry.map_representation(
                model, representation=plan_representation,
            )
            plan_symbol_height = door_height / 2
            if extra_wall_spans:
                # A door starting on a lower storey still needs its swing
                # visible above the floor finishes on the upper storey.
                for wall in (self, *(wall for wall, *_ in extra_wall_spans)):
                    for floor in wall.storey.floor_layers:
                        floor_top = floor.storey.elevation+floor.start_height+floor.thickness
                        if floor_top < self.storey.elevation+top_height:
                            plan_symbol_height = max(
                                plan_symbol_height, floor_top-self.storey.elevation-sill_height+.001,
                            )
                plan_symbol_height = min(plan_symbol_height, door_height-.001)
            plan_representation.Items[0].MappingTarget.LocalOrigin.Coordinates = (
                0.0, 0.0, plan_symbol_height,
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=door,
                representation=plan_representation,
            )
        self._place_filling(door, opening, filling_placement)
        self._openings.append(
            (
                opening_start,
                opening_start + opening_width,
                sill_height,
                sill_height + opening_height,
            )
        )
        for wall, part_at, part_width, part_bottom, part_top in extra_wall_spans:
            part = wall._create_opening(
                name=f"{door_name} Opening - {wall.storey.name}",
                opening_start=part_at, width=part_width,
                sill_height=part_bottom, height=part_top-part_bottom,
            )
            wall._openings.append((part_at, part_at+part_width, part_bottom, part_top))
            pset = ifcopenshell.api.pset.add_pset(model, product=part, name="BBIM_DoorOpening")
            ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={"Door": door.GlobalId})
            wall._add_overhead_line(
                name=door_name, opening_start=part_at, opening_width=part_width,
                opening_bottom=part_bottom, opening_top=part_top,
                wall_faces=True, show_line=show_overhead,
            )
        for element in extra_elements:
            part = ifcopenshell.api.root.create_entity(
                model, ifc_class="IfcOpeningElement", name=f"{door_name} Opening - {element.Name}",
                predefined_type="OPENING",
            )
            representation = ifcopenshell.api.geometry.add_wall_representation(
                model, context=self.storey.house._body_context,
                length=opening_width, height=opening_height,
                thickness=self.thickness, offset=self.body_offset,
            )
            ifcopenshell.api.geometry.assign_representation(model, product=part, representation=representation)
            ifcopenshell.api.feature.add_feature(model, feature=part, element=element)
            ifcopenshell.api.geometry.edit_object_placement(
                model, product=part, matrix=self._placement(opening_start, sill_height), is_si=True,
            )
            pset = ifcopenshell.api.pset.add_pset(model, product=part, name="BBIM_DoorOpening")
            ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={"Door": door.GlobalId})
        if show_overhead:
            self._add_overhead_line(
                name=door_name,
                opening_start=opening_start,
                opening_width=opening_width,
                opening_bottom=sill_height,
                opening_top=sill_height + opening_height,
                wall_faces=True,
            )
        for drawing in self.storey.house._drawings:
            if drawing._includes_door(door):
                if not drawing._includes_model_element(door):
                    drawing._include_model_element(door)
                if drawing._automatic_door_annotations:
                    drawing.add_door_annotation(door, offset=drawing._door_annotation_offset)
        return door

    def add_garage_door(
        self,
        opening: ifcopenshell.entity_instance,
        *,
        section_height: Number = 0.5,
        panel_thickness: Number = 0.04,
        frame_width: Number = 0.06,
        name: str | None = None,
        color: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Fill an existing wall opening with a closed sectional garage door.

        The opening must be an unfilled ``IfcOpeningElement`` created by this
        wall. Its width, sill and top are retained, including facade voids and
        opening annotations. ``section_height`` is the maximum panel height;
        equal sections and recessed horizontal joints are modelled in 3D.
        A continuous backing closes the joints. The plan shows the frame and
        closed panel without a swing arc. All dimensions are in metres.

        This is a simplified closed door, without tracks or opening motion.
        """
        if not isinstance(opening, ifcopenshell.entity_instance) or not opening.is_a("IfcOpeningElement"):
            raise TypeError("opening must be an IfcOpeningElement")
        if opening.file is not self.file:
            raise ValueError("opening must belong to this house")
        hosts = list(opening.VoidsElements or ())
        if len(hosts) != 1 or hosts[0].RelatingBuildingElement != self:
            raise ValueError("opening must belong to this wall")
        if opening.PredefinedType == "RECESS":
            raise ValueError("a wall recess cannot contain a garage door")
        if opening.HasFillings:
            raise ValueError("opening already has a filling")
        section_height = _number(section_height, "section_height")
        panel_thickness = _number(panel_thickness, "panel_thickness")
        frame_width = _number(frame_width, "frame_width")
        if min(section_height, panel_thickness, frame_width) <= 0:
            raise ValueError("section_height, panel_thickness and frame_width must be positive")
        if panel_thickness > self.thickness:
            raise ValueError("panel_thickness must fit within the wall")
        door_name = _name(name, "name") if name is not None else "Garage door"
        house, model = self.storey.house, self.file
        local = np.linalg.inv(self._placement(0, 0)) @ ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)
        intervals = [interval for interval in self._openings
                     if isclose(interval[0], float(local[0, 3]), abs_tol=1e-7)
                     and isclose(interval[2], float(local[2, 3]), abs_tol=1e-7)]
        if len(intervals) != 1:
            raise ValueError("opening must be created by this wall")
        start, end, bottom, top = intervals[0]
        width, height = end-start, top-bottom
        panel_width, panel_height = width-2*frame_width, height-frame_width
        if min(panel_width, panel_height) <= 0:
            raise ValueError("frame_width leaves no space for the door panel")
        style = house._surface_style("door", color=color, transparency=0)
        door = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcDoor", name=door_name, predefined_type="DOOR",
        )
        door.OverallWidth, door.OverallHeight = width, height
        door.OperationType = "USERDEFINED"
        door.UserDefinedOperationType = "SECTIONAL_OVERHEAD"
        builder = ShapeBuilder(model)
        frame_depth = min(self.thickness, panel_thickness+0.02)
        panel_y = self.body_offset+(frame_depth-panel_thickness)/2

        def block(x, y, z, w, d, h):
            return builder.extrude(builder.rectangle(size=(w, d)), magnitude=h, position=(x, y, z))

        solids = [
            block(0, self.body_offset, 0, frame_width, frame_depth, height),
            block(width-frame_width, self.body_offset, 0, frame_width, frame_depth, height),
            block(frame_width, self.body_offset, panel_height, panel_width, frame_depth, frame_width),
        ]
        section_count = ceil(panel_height/section_height)
        pitch = panel_height/section_count
        gap = min(0.002, pitch/10)
        backing = min(0.002, panel_thickness/4)
        solids.append(block(frame_width, panel_y+panel_thickness-backing, 0,
                            panel_width, backing, panel_height))
        for index in range(section_count):
            z0 = index*pitch+(gap/2 if index else 0)
            z1 = (index+1)*pitch-(gap/2 if index < section_count-1 else 0)
            solids.append(block(frame_width, panel_y, z0, panel_width, panel_thickness-backing, z1-z0))
        body = builder.get_representation(house._body_context, solids)
        ifcopenshell.api.geometry.assign_representation(model, product=door, representation=body)
        if style is not None:
            ifcopenshell.api.style.assign_representation_styles(model, shape_representation=body, styles=[style])
        curves = [
            builder.rectangle(size=(frame_width, frame_depth), position=(0, self.body_offset)),
            builder.rectangle(size=(frame_width, frame_depth), position=(width-frame_width, self.body_offset)),
            builder.rectangle(size=(panel_width, panel_thickness), position=(frame_width, panel_y)),
        ]
        plan = builder.get_representation(house._plan_body_context, curves)
        plan = ifcopenshell.api.geometry.map_representation(model, representation=plan)
        plan.Items[0].MappingTarget.LocalOrigin.Coordinates = (0.0, 0.0, height/2)
        ifcopenshell.api.geometry.assign_representation(model, product=door, representation=plan)
        pset = ifcopenshell.api.pset.add_pset(model, product=door, name="EPset_Door")
        ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={
            "ClearHeight": panel_height, "OpenAngle": 0.0,
            "SectionCount": section_count, "SectionHeight": pitch,
            "FrameWidth": frame_width, "PanelThickness": panel_thickness,
        })
        self._place_filling(door, opening, self._placement(start, bottom))
        for drawing in house._drawings:
            if drawing._includes_door(door):
                drawing._include_model_element(door)
                if drawing._automatic_door_annotations:
                    drawing.add_door_annotation(door, offset=drawing._door_annotation_offset)
        return door

    def _align_window_panel_to_axis(
        self,
        window: ifcopenshell.entity_instance,
    ) -> None:
        """Move the generated 3D frame and glazing onto the wall axis."""
        aspects = {
            aspect.Name: aspect
            for aspect in window.Representation.HasShapeAspects
        }
        glazing = aspects.get("Glazing")
        if glazing is None:
            raise RuntimeError("window representation has no glazing aspect")
        glazing_representation = next(
            representation
            for representation in glazing.ShapeRepresentations
            if representation.ContextOfItems == self.storey.house._body_context
        )
        glass = glazing_representation.Items[0]
        glass_placement = ifcopenshell.util.placement.get_axis2placement(
            glass.Position
        )
        extrusion_direction = np.array(
            tuple(glass.ExtrudedDirection.DirectionRatios),
            dtype=float,
        )
        glass_center = glass_placement[:3, 3] + (
            glass_placement[:3, :3]
            @ extrusion_direction
            * float(glass.Depth)
            / 2
        )
        offset_y = -float(glass_center[1])

        for aspect_name in ("Framing", "Glazing"):
            aspect = aspects.get(aspect_name)
            if aspect is None:
                raise RuntimeError(
                    f"window representation has no {aspect_name.lower()} aspect"
                )
            for representation in aspect.ShapeRepresentations:
                if representation.ContextOfItems != self.storey.house._body_context:
                    continue
                for item in representation.Items:
                    coordinates = list(item.Position.Location.Coordinates)
                    coordinates[1] += offset_y
                    item.Position.Location.Coordinates = tuple(coordinates)

    def _align_window_plan_to_axis(
        self,
        representation: ifcopenshell.entity_instance,
    ) -> None:
        """Move each generated 2D frame and glass group onto the wall axis."""
        items = list(representation.Items)
        items_per_panel = 8
        if not items or len(items) % items_per_panel:
            raise RuntimeError("unexpected window plan representation structure")

        for start in range(0, len(items), items_per_panel):
            panel_items = items[start : start + items_per_panel]
            glass_line = panel_items[-1]
            glass_coordinates = glass_line.Points.CoordList
            offset_y = -float(glass_coordinates[0][1])
            for item in panel_items[3:]:
                item.Points.CoordList = tuple(
                    (float(x), float(y) + offset_y)
                    for x, y in item.Points.CoordList
                )

    def add_window(
        self,
        *,
        at: Number,
        width: Number,
        height: Number,
        sill_height: Number,
        partition: WindowPartition = "SINGLE_PANEL",
        align: WindowAlignment = "axis",
        glass_transparency: Number = 0.75,
        color: str | None = None,
        transparency: Number = 0,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Cut and fill a window opening in this wall.

        ``at`` is the opening start measured from the wall start and
        ``sill_height`` and ``height`` are the bottom and top coordinates
        measured above the storey elevation.  ``align="axis"`` centres the
        frame and glazing on the wall reference axis in both the 3D and plan
        representations; ``align="inside"`` keeps IfcOpenShell's legacy panel
        position.  ``color`` applies to the whole 3D window, ``transparency``
        controls its lining and frame, and ``glass_transparency`` independently
        controls the glazing.
        """
        partition = _enum(partition, "partition", _WINDOW_PARTITIONS)
        align = _enum(align, "align", _WINDOW_ALIGNMENTS)
        surface_style = self.storey.house._surface_style(
            "window",
            color=color,
            transparency=transparency,
        )
        glass_color = color
        if (
            glass_color is None
            and "window" not in self.storey.house._default_colors
        ):
            glass_color = "#B7D9E8"
        glass_surface_style = self.storey.house._surface_style(
            "window",
            color=glass_color,
            transparency=glass_transparency,
        )
        at = _number(at, "at")
        width = _number(width, "width")
        top_height = _number(height, "height")
        sill_height = _number(sill_height, "sill_height")
        if top_height <= sill_height:
            raise ValueError("height must be greater than sill_height")
        window_height = top_height - sill_height
        opening_start, width, window_height, sill_height = self._validate_opening(
            opening_start=at,
            width=width,
            height=window_height,
            sill_height=sill_height,
        )
        self.storey._window_count += 1
        window_name = (
            _name(name, "name")
            if name is not None
            else f"Window {self.storey._window_count}"
        )
        opening = self._create_opening(
            name=f"{window_name} Opening",
            opening_start=opening_start,
            width=width,
            height=window_height,
            sill_height=sill_height,
        )
        placement = self._placement(opening_start, sill_height)

        model = self.storey.house.model
        window = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcWindow",
            name=window_name,
            predefined_type="WINDOW",
        )
        window.OverallWidth = width
        window.OverallHeight = window_height
        window.PartitioningType = partition
        window.Representation = model.createIfcProductDefinitionShape()
        lining_properties = {
            "LiningDepth": self.thickness,
            "LiningOffset": self.body_offset,
        }
        body_representation = None
        plan_representation = None
        for context in (
            self.storey.house._body_context,
            self.storey.house._plan_body_context,
        ):
            representation = ifcopenshell.api.geometry.add_window_representation(
                model,
                context=context,
                overall_height=window_height,
                overall_width=width,
                partition_type=partition,
                lining_properties=lining_properties,
                part_of_product=(
                    window.Representation
                    if context == self.storey.house._body_context
                    else None
                ),
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=window,
                representation=representation,
            )
            if context == self.storey.house._body_context:
                body_representation = representation
            else:
                plan_representation = representation
        if body_representation is None:
            raise RuntimeError("window has no 3D body representation")
        if plan_representation is None:
            raise RuntimeError("window has no plan representation")
        if align == "AXIS":
            self._align_window_panel_to_axis(window)
            self._align_window_plan_to_axis(plan_representation)
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body_representation,
                styles=[surface_style],
            )
        glazing = next(
            aspect
            for aspect in window.Representation.HasShapeAspects
            if aspect.Name == "Glazing"
        )
        for representation in glazing.ShapeRepresentations:
            if representation.ContextOfItems != self.storey.house._body_context:
                continue
            for item in representation.Items:
                ifcopenshell.api.style.assign_item_style(
                    model,
                    item=item,
                    style=glass_surface_style,
                )
        self._place_filling(window, opening, placement)
        self._openings.append(
            (opening_start, opening_start + width, sill_height, top_height)
        )
        return window


class Storey:
    """A building storey belonging to a :class:`House`."""

    def __init__(self, house: House, name: str, elevation: float) -> None:
        self.house = house
        self.name = name
        self.elevation = elevation
        self.element = ifcopenshell.api.root.create_entity(
            house.model, ifc_class="IfcBuildingStorey", name=name
        )
        self.element.Elevation = elevation
        ifcopenshell.api.aggregate.assign_object(
            house.model, products=[self.element], relating_object=house.building
        )

        placement = np.eye(4)
        placement[2, 3] = elevation
        ifcopenshell.api.geometry.edit_object_placement(
            house.model,
            product=self.element,
            matrix=placement,
            is_si=True,
        )
        self._wall_count = 0
        self._batting_count = 0
        self._opening_count = 0
        self._recess_count = 0
        self._door_count = 0
        self._window_count = 0
        self._stair_count = 0
        self._landing_count = 0
        self._chimney_count = 0
        self._cylinder_count = 0
        self._footing_count = 0
        self._ring_beam_count = 0
        self._walls: list[Wall] = []
        self._floor_layers: list[FloorLayer] = []

    @property
    def walls(self) -> tuple[Wall, ...]:
        """Return walls created in this storey, in insertion order."""
        return tuple(self._walls)

    @property
    def floor_layers(self) -> tuple[FloorLayer, ...]:
        """Return floor layers created in this storey, in insertion order."""
        return tuple(self._floor_layers)

    def add_walls_from(
        self,
        source_storey: Storey,
        *,
        source_wall_type: ifcopenshell.entity_instance | None = None,
        thickness: Number | None = None,
        wall_type: ifcopenshell.entity_instance | None = None,
        height: Number,
        start_height: Number = 0,
        color: str | None = None,
        transparency: Number = 0,
    ) -> tuple[Wall, ...]:
        """Add walls along selected wall paths from another storey.

        ``source_wall_type`` restricts the source paths to occurrences of one
        reusable wall type.  The new walls use ``wall_type`` or ``thickness``;
        when neither is supplied, each source wall's construction is reused.
        Hosted openings, cuts, and wall connections are deliberately omitted.
        """
        if not isinstance(source_storey, Storey):
            raise TypeError("source_storey must be a Storey")
        if source_storey.house is not self.house:
            raise ValueError("source_storey must belong to this house")
        if source_wall_type is not None:
            if not (
                isinstance(source_wall_type, ifcopenshell.entity_instance)
                and source_wall_type.is_a("IfcWallType")
            ):
                raise TypeError("source_wall_type must be an IfcWallType")
            if source_wall_type.file is not self.house.model:
                raise ValueError("source_wall_type must belong to this house")
        if thickness is not None and wall_type is not None:
            raise ValueError("thickness and wall_type must not both be supplied")

        source_walls = (
            wall
            for wall in source_storey.walls
            if source_wall_type is None
            or ifcopenshell.util.element.get_type(wall) == source_wall_type
        )
        copied_walls = []
        for source_wall in source_walls:
            target_thickness = thickness
            target_wall_type = wall_type
            if target_thickness is None and target_wall_type is None:
                target_wall_type = ifcopenshell.util.element.get_type(source_wall)
                if target_wall_type is None:
                    target_thickness = source_wall.thickness
            copied_walls.append(
                self.wall(
                    source_wall.start,
                    source_wall.end,
                    thickness=target_thickness,
                    wall_type=target_wall_type,
                    height=height,
                    start_height=start_height,
                    color=color,
                    transparency=transparency,
                )
            )
        return tuple(copied_walls)

    def add_strip_footings_from(
        self,
        source_storey: Storey,
        *,
        source_wall_type: ifcopenshell.entity_instance | None = None,
        source_walls: Sequence[Wall] | None = None,
        structural_width: Number | None = None,
        structural_center_offset: Number | None = None,
        width: Number,
        height: Number,
        start_height: Number,
        material: str = "Concrete",
        color: str | None = None,
        transparency: Number = 0,
    ) -> tuple[ifcopenshell.entity_instance, ...]:
        """Add strip footings beneath selected source-wall structures.

        Each footing projects past both wall ends by the same distance that it
        projects beyond either wall face.  This makes perpendicular strips
        meet cleanly at corners without extending past the footing outline.
        ``source_walls`` selects individual walls, allowing separate calls with
        different footing sizes without changing the other source walls.

        By default the whole physical wall body is treated as structural.
        ``structural_width`` and ``structural_center_offset`` can instead
        identify a structural core inside a composite wall.  The offset is
        measured from the wall axis along its local positive Y direction
        (the left side when looking from the wall start towards its end).
        """
        if not isinstance(source_storey, Storey):
            raise TypeError("source_storey must be a Storey")
        if source_storey.house is not self.house:
            raise ValueError("source_storey must belong to this house")
        if isinstance(source_walls, (str, bytes)):
            raise TypeError("source_walls must be a sequence of walls")
        selected_walls = source_storey.walls if source_walls is None else tuple(source_walls)
        if any(not isinstance(wall, Wall) or wall not in source_storey.walls
               for wall in selected_walls):
            raise ValueError("source_walls must contain walls from source_storey")
        if len(set(selected_walls)) != len(selected_walls):
            raise ValueError("source_walls must not contain duplicate walls")
        if source_wall_type is not None:
            if not (
                isinstance(source_wall_type, ifcopenshell.entity_instance)
                and source_wall_type.is_a("IfcWallType")
            ):
                raise TypeError("source_wall_type must be an IfcWallType")
            if source_wall_type.file is not self.house.model:
                raise ValueError("source_wall_type must belong to this house")
        width = _number(width, "width")
        height = _number(height, "height")
        start_height = _number(start_height, "start_height")
        if structural_width is not None:
            structural_width = _number(
                structural_width, "structural_width"
            )
            if structural_width <= 0:
                raise ValueError(
                    "structural_width must be greater than zero"
                )
        if structural_center_offset is not None:
            structural_center_offset = _number(
                structural_center_offset, "structural_center_offset"
            )
        material_name = _name(material, "material")
        transparency = _number(transparency, "transparency")
        if width <= 0:
            raise ValueError("width must be greater than zero")
        if height <= 0:
            raise ValueError("height must be greater than zero")
        if not 0 <= transparency <= 1:
            raise ValueError("transparency must be between zero and one")

        model = self.house.model
        surface_style = self.house._surface_style(
            "slab",
            color=color,
            transparency=transparency,
        )
        ifc_material = self.house._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model,
                name=material_name,
                category="foundation",
            )
            self.house._materials[material_name] = ifc_material

        footings = []
        for source_wall in selected_walls:
            if (
                source_wall_type is not None
                and ifcopenshell.util.element.get_type(source_wall)
                != source_wall_type
            ):
                continue
            delta_x = source_wall.end[0] - source_wall.start[0]
            delta_y = source_wall.end[1] - source_wall.start[1]
            normal_x = -delta_y / source_wall.length
            normal_y = delta_x / source_wall.length
            resolved_structural_width = (
                source_wall.thickness
                if structural_width is None
                else structural_width
            )
            resolved_structural_center_offset = (
                source_wall.body_offset + source_wall.thickness / 2
                if structural_center_offset is None
                else structural_center_offset
            )
            end_extension = max(
                (width - resolved_structural_width) / 2,
                0.0,
            )
            tangent_x = delta_x / source_wall.length
            tangent_y = delta_y / source_wall.length
            start_x = (
                source_wall.start[0]
                + normal_x * resolved_structural_center_offset
                - tangent_x * end_extension
            )
            start_y = (
                source_wall.start[1]
                + normal_y * resolved_structural_center_offset
                - tangent_y * end_extension
            )
            footing_length = source_wall.length + 2 * end_extension

            self._footing_count += 1
            footing = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcFooting",
                name=f"Strip footing {self._footing_count}",
                predefined_type="STRIP_FOOTING",
            )
            ifcopenshell.api.spatial.assign_container(
                model,
                products=[footing],
                relating_structure=self.element,
            )
            angle = atan2(delta_y, delta_x)
            placement = np.eye(4)
            placement[0, 0] = cos(angle)
            placement[0, 1] = -sin(angle)
            placement[1, 0] = sin(angle)
            placement[1, 1] = cos(angle)
            placement[0, 3] = start_x
            placement[1, 3] = start_y
            placement[2, 3] = self.elevation + start_height
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=footing,
                matrix=placement,
                is_si=True,
            )
            body = ifcopenshell.api.geometry.add_wall_representation(
                model,
                context=self.house._body_context,
                length=footing_length,
                height=height,
                thickness=width,
                offset=-width / 2,
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=footing,
                representation=body,
            )
            if surface_style is not None:
                ifcopenshell.api.style.assign_representation_styles(
                    model,
                    shape_representation=body,
                    styles=[surface_style],
                )
            axis = ifcopenshell.api.geometry.add_axis_representation(
                model,
                context=self.house._axis_context,
                axis=[(0.0, 0.0), (footing_length, 0.0)],
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=footing,
                representation=axis,
            )
            ifcopenshell.api.material.assign_material(
                model,
                products=[footing],
                type="IfcMaterial",
                material=ifc_material,
            )
            common_pset = ifcopenshell.api.pset.add_pset(
                model,
                product=footing,
                name="Pset_FootingCommon",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=common_pset,
                properties={"LoadBearing": True},
            )
            footing_pset = ifcopenshell.api.pset.add_pset(
                model,
                product=footing,
                name="BBIM_StripFooting",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=footing_pset,
                properties={
                    "SourceWall": source_wall.GlobalId,
                    "Width": width,
                    "Height": height,
                    "Length": footing_length,
                    "StartHeight": start_height,
                    "StructuralWidth": resolved_structural_width,
                    "StructuralCenterOffset": (
                        resolved_structural_center_offset
                    ),
                },
            )
            footings.append(footing)
        return tuple(footings)

    def add_ring_beams_from(
        self,
        source_storey: Storey,
        *,
        source_wall_type: ifcopenshell.entity_instance | None = None,
        source_walls: Sequence[Wall] | None = None,
        structural_width: Number | None = None,
        structural_center_offset: Number | None = None,
        height: Number,
        start_height: Number,
        replace_wall_band: bool = False,
        concrete_material: str = "Concrete topping",
        reinforcement_material: str = "Ring beam reinforcement",
        bar_diameter: Number = 0.016,
        stirrup_diameter: Number = 0.008,
        concrete_cover: Number = 0.045,
        concrete_color: str | None = "#bfc3c5",
        reinforcement_color: str | None = "#333333",
        transparency: Number = 0,
    ) -> tuple[Beam, ...]:
        """Add reinforced-concrete ring beams over selected wall bodies.

        Every beam follows the centre of its source wall's structural body
        and inherits its width.  By default that means the whole physical
        wall. ``source_walls`` selects individual walls independently of their
        shared wall type. ``structural_width`` and ``structural_center_offset``
        override the concrete width and centre, e.g. for a composite wall's
        structural core or a cap wider than the masonry. The offset is
        measured from the wall axis along local positive Y (left when looking
        from start to end).  Four longitudinal reinforcing bars are placed
        behind ``concrete_cover`` at the section corners.  Elevation sections
        connect the four cut-bar dots with a closed line of
        ``stirrup_diameter``.  The returned beams expose their source wall as
        ``source_wall`` and their four :class:`IfcReinforcingBar` occurrences
        as ``reinforcement``.

        With ``replace_wall_band=True``, insert the beams into the selected
        walls rather than above them. Walls wholly outside the band's height
        are skipped; intersecting walls must contain its full height. Split
        beams and reinforcement at every hosted opening intersecting the
        band. Subtract only the concrete's structural band from the masonry,
        preserving wall heights, roof clips, and existing openings. This is
        a body Boolean, not a new window/opening, so facade and plan opening
        annotations are unaffected. Call after wall joins and openings.
        """
        if not isinstance(source_storey, Storey):
            raise TypeError("source_storey must be a Storey")
        if source_storey.house is not self.house:
            raise ValueError("source_storey must belong to this house")
        if isinstance(source_walls, (str, bytes)):
            raise TypeError("source_walls must be a sequence of walls")
        selected_walls = source_storey.walls if source_walls is None else tuple(source_walls)
        if any(not isinstance(wall, Wall) or wall not in source_storey.walls
               for wall in selected_walls):
            raise ValueError("source_walls must contain walls from source_storey")
        if len(set(selected_walls)) != len(selected_walls):
            raise ValueError("source_walls must not contain duplicate walls")
        if source_wall_type is not None:
            if not (
                isinstance(source_wall_type, ifcopenshell.entity_instance)
                and source_wall_type.is_a("IfcWallType")
            ):
                raise TypeError("source_wall_type must be an IfcWallType")
            if source_wall_type.file is not self.house.model:
                raise ValueError("source_wall_type must belong to this house")

        height = _number(height, "height")
        start_height = _number(start_height, "start_height")
        if not isinstance(replace_wall_band, bool):
            raise TypeError("replace_wall_band must be a boolean")
        if structural_width is not None:
            structural_width = _number(
                structural_width, "structural_width"
            )
            if structural_width <= 0:
                raise ValueError(
                    "structural_width must be greater than zero"
                )
        if structural_center_offset is not None:
            structural_center_offset = _number(
                structural_center_offset, "structural_center_offset"
            )
        bar_diameter = _number(bar_diameter, "bar_diameter")
        stirrup_diameter = _number(stirrup_diameter, "stirrup_diameter")
        concrete_cover = _number(concrete_cover, "concrete_cover")
        transparency = _number(transparency, "transparency")
        concrete_material_name = _name(
            concrete_material, "concrete_material"
        )
        reinforcement_material_name = _name(
            reinforcement_material, "reinforcement_material"
        )
        if height <= 0:
            raise ValueError("height must be greater than zero")
        if bar_diameter <= 0:
            raise ValueError("bar_diameter must be greater than zero")
        if stirrup_diameter <= 0:
            raise ValueError("stirrup_diameter must be greater than zero")
        if concrete_cover < 0:
            raise ValueError("concrete_cover must not be negative")
        if not 0 <= transparency <= 1:
            raise ValueError("transparency must be between zero and one")

        source_bottom = self.elevation + start_height - source_storey.elevation
        source_top = source_bottom + height
        beam_runs = []
        band_walls = []
        tolerance = 1e-9
        for source_wall in selected_walls:
            if (
                source_wall_type is not None
                and ifcopenshell.util.element.get_type(source_wall)
                != source_wall_type
            ):
                continue
            runs = [(0.0, source_wall.length)]
            if replace_wall_band:
                if (source_top <= source_wall.start_height + tolerance
                        or source_bottom >= source_wall.end_height - tolerance):
                    continue
                if (source_bottom < source_wall.start_height - tolerance
                        or source_top > source_wall.end_height + tolerance):
                    raise ValueError(
                        f"ring beam band must fit within source wall {source_wall.Name!r}"
                    )
                for opening_start, opening_end, bottom, top in source_wall._openings:
                    if bottom >= source_top - tolerance or top <= source_bottom + tolerance:
                        continue
                    remaining = []
                    for run_start, run_end in runs:
                        if opening_start >= run_end - tolerance or opening_end <= run_start + tolerance:
                            remaining.append((run_start, run_end))
                            continue
                        if opening_start > run_start + tolerance:
                            remaining.append((run_start, opening_start))
                        if opening_end < run_end - tolerance:
                            remaining.append((opening_end, run_end))
                    runs = remaining
                if runs:
                    band_walls.append((source_wall, runs))
            beam_runs.extend((source_wall, start, end) for start, end in runs)

        model = self.house.model
        reinforcement_style = self.house._surface_style(
            "beam",
            color=reinforcement_color,
            transparency=transparency,
        )
        reinforcement_ifc_material = self.house._materials.get(
            reinforcement_material_name
        )
        if reinforcement_ifc_material is None:
            reinforcement_ifc_material = ifcopenshell.api.material.add_material(
                model,
                name=reinforcement_material_name,
                category="steel",
            )
            self.house._materials[reinforcement_material_name] = (
                reinforcement_ifc_material
            )

        ring_beams = []
        radius = bar_diameter / 2
        for source_wall, along_start, along_end in beam_runs:
            run_length = along_end - along_start
            resolved_structural_width = (
                source_wall.thickness
                if structural_width is None
                else structural_width
            )
            resolved_structural_center_offset = (
                source_wall.body_offset + source_wall.thickness / 2
                if structural_center_offset is None
                else structural_center_offset
            )
            if 2 * (concrete_cover + bar_diameter) > min(
                resolved_structural_width, height
            ):
                raise ValueError(
                    "concrete_cover and bar_diameter do not fit inside "
                    f"source wall {source_wall.Name!r}"
                )

            delta_x = source_wall.end[0] - source_wall.start[0]
            delta_y = source_wall.end[1] - source_wall.start[1]
            normal_x = -delta_y / source_wall.length
            normal_y = delta_x / source_wall.length
            start_x = (
                source_wall.start[0]
                + delta_x * along_start / source_wall.length
                + normal_x * resolved_structural_center_offset
            )
            start_y = (
                source_wall.start[1]
                + delta_y * along_start / source_wall.length
                + normal_y * resolved_structural_center_offset
            )
            end_x = (
                source_wall.start[0]
                + delta_x * along_end / source_wall.length
                + normal_x * resolved_structural_center_offset
            )
            end_y = (
                source_wall.start[1]
                + delta_y * along_end / source_wall.length
                + normal_y * resolved_structural_center_offset
            )
            center_z = self.elevation + start_height + height / 2

            self._ring_beam_count += 1
            ring_beam = self.beam(
                f"Ring beam {self._ring_beam_count}",
                start=(start_x, start_y, center_z),
                end=(end_x, end_y, center_z),
                size=(resolved_structural_width, height),
                material=concrete_material_name,
                color=concrete_color,
                transparency=transparency,
            )
            ring_beam.ObjectType = "Ring beam"

            ring_beam_pset = ifcopenshell.api.pset.add_pset(
                model,
                product=ring_beam,
                name="BBIM_RingBeam",
            )
            ifcopenshell.api.pset.edit_pset(
                model,
                pset=ring_beam_pset,
                properties={
                    "SourceWall": source_wall.GlobalId,
                    "ReplacesWallBand": replace_wall_band,
                    "Width": resolved_structural_width,
                    "Height": height,
                    "Length": run_length,
                    "StartAlongWall": along_start,
                    "EndAlongWall": along_end,
                    "StartHeight": start_height,
                    "StructuralCenterOffset": (
                        resolved_structural_center_offset
                    ),
                    "BarDiameter": bar_diameter,
                    "StirrupDiameter": stirrup_diameter,
                    "ConcreteCover": concrete_cover,
                },
            )

            y_offset = (
                resolved_structural_width / 2 - concrete_cover - radius
            )
            z_offset = height / 2 - concrete_cover - radius
            reinforcement = []
            for bar_number, (local_y, local_z) in enumerate(
                (
                    (-y_offset, -z_offset),
                    (y_offset, -z_offset),
                    (-y_offset, z_offset),
                    (y_offset, z_offset),
                ),
                start=1,
            ):
                bar = ifcopenshell.api.root.create_entity(
                    model,
                    ifc_class="IfcReinforcingBar",
                    name=(
                        f"{ring_beam.Name} Reinforcement {bar_number}"
                    ),
                    predefined_type="MAIN",
                )
                bar.NominalDiameter = bar_diameter
                bar.CrossSectionArea = pi * radius**2
                bar.BarLength = run_length
                bar.BarSurface = "PLAIN"

                bar_placement = ring_beam.placement.copy()
                bar_placement[:3, 3] += (
                    ring_beam.placement[:3, 1] * local_y
                    + ring_beam.placement[:3, 2] * local_z
                )
                ifcopenshell.api.geometry.edit_object_placement(
                    model,
                    product=bar,
                    matrix=bar_placement,
                    is_si=True,
                )

                builder = ShapeBuilder(model)
                bar_solid = builder.extrude(
                    builder.circle(center=(0.0, 0.0), radius=radius),
                    magnitude=run_length,
                    position_z_axis=(1.0, 0.0, 0.0),
                    position_x_axis=(0.0, 1.0, 0.0),
                )
                bar_representation = builder.get_representation(
                    self.house._body_context,
                    bar_solid,
                )
                ifcopenshell.api.geometry.assign_representation(
                    model,
                    product=bar,
                    representation=bar_representation,
                )
                if reinforcement_style is not None:
                    ifcopenshell.api.style.assign_representation_styles(
                        model,
                        shape_representation=bar_representation,
                        styles=[reinforcement_style],
                    )
                ifcopenshell.api.material.assign_material(
                    model,
                    products=[bar],
                    type="IfcMaterial",
                    material=reinforcement_ifc_material,
                )
                reinforcement.append(bar)

            ifcopenshell.api.aggregate.assign_object(
                model,
                products=reinforcement,
                relating_object=ring_beam,
            )
            object.__setattr__(ring_beam, "source_wall", source_wall)
            object.__setattr__(
                ring_beam, "reinforcement", tuple(reinforcement)
            )
            object.__setattr__(ring_beam, "start_height", start_height)
            ring_beams.append(ring_beam)

        for wall, runs in band_walls:
            wall._subtract_material_band(
                start_height=source_bottom,
                height=height,
                width=wall.thickness if structural_width is None else structural_width,
                center_offset=(wall.body_offset + wall.thickness / 2
                               if structural_center_offset is None else structural_center_offset),
                runs=runs,
            )

        return tuple(ring_beams)

    def add(
        self,
        *elements: ifcopenshell.entity_instance,
    ) -> ifcopenshell.entity_instance:
        """Spatially contain existing IFC elements in this storey."""
        if not elements:
            raise ValueError("storey.add requires at least one element")
        normalised = []
        for index, element in enumerate(elements, start=1):
            if not isinstance(element, ifcopenshell.entity_instance) or not element.is_a(
                "IfcElement"
            ):
                raise TypeError(f"element {index} must be an IfcElement")
            if element.file is not self.house.model:
                raise ValueError(f"element {index} must belong to this house")
            normalised.append(element)
        return ifcopenshell.api.spatial.assign_container(
            self.house.model,
            products=normalised,
            relating_structure=self.element,
        )

    def roof(self, name: str) -> Roof:
        """Create an ``IfcRoof`` aggregate contained by this storey."""
        roof_name = _name(name, "name")
        element = ifcopenshell.api.root.create_entity(
            self.house.model,
            ifc_class="IfcRoof",
            name=roof_name,
            predefined_type="NOTDEFINED",
        )
        roof = Roof(element, self)
        ifcopenshell.api.spatial.assign_container(
            self.house.model,
            products=[roof],
            relating_structure=self.element,
        )
        placement = np.eye(4)
        placement[2, 3] = self.elevation
        ifcopenshell.api.geometry.edit_object_placement(
            self.house.model,
            product=roof,
            matrix=placement,
            is_si=True,
        )
        return roof

    def floor_layer(
        self,
        name: str,
        *,
        outline: Sequence[Point],
        thickness: Number,
        insulation_thickness: Number = 0,
        insulation_material: str | None = None,
        buildup_material: str = "Floor build-up",
        start_height: Number = 0,
        room_id: str | None = None,
        kind: SlabKind = "FLOOR",
        load_bearing: bool = False,
        color: str | None = None,
        transparency: Number = 0,
    ) -> FloorLayer:
        """Create a floor build-up relative to the storey elevation.

        ``outline`` contains the floor polygon in global XY coordinates.
        ``start_height`` locates its underside relative to this storey's
        elevation and may be negative.  The slab extends upward by
        ``thickness``.  ``kind`` controls its IFC slab type and
        ``load_bearing`` records its structural role.  The returned layer's
        ``area`` is the polygon area in square metres.

        When ``insulation_thickness`` is greater than zero,
        ``insulation_material`` is required and the slab receives two IFC
        material layers: insulation at the bottom and ``buildup_material``
        above it.  Their combined thickness remains equal to ``thickness``.
        With no insulation, the slab consists only of ``buildup_material``.

        ``room_id`` optionally associates a room identifier with this floor
        for plan labels such as those from ``add_floor_corner_labels()``.
        """
        layer_name = _name(name, "name")
        room_id = _name(room_id, "room_id") if room_id is not None else None
        buildup_material_name = _name(
            buildup_material, "buildup_material"
        )
        thickness = _number(thickness, "thickness")
        insulation_thickness = _number(
            insulation_thickness, "insulation_thickness"
        )
        start_height = _number(start_height, "start_height")
        kind = _enum(kind, "kind", _SLAB_KINDS)
        if not isinstance(load_bearing, bool):
            raise TypeError("load_bearing must be a boolean")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")
        if insulation_thickness < 0:
            raise ValueError("insulation_thickness must not be negative")
        if insulation_thickness >= thickness:
            raise ValueError(
                "insulation_thickness must be less than thickness"
            )
        if insulation_thickness:
            if insulation_material is None:
                raise ValueError(
                    "insulation_material is required when "
                    "insulation_thickness is greater than zero"
                )
            insulation_material_name = _name(
                insulation_material, "insulation_material"
            )
        else:
            insulation_material_name = None
        if isinstance(outline, (str, bytes)):
            raise TypeError("outline must contain at least three points")
        try:
            supplied_outline = list(outline)
        except TypeError as error:
            raise TypeError("outline must contain at least three points") from error
        if len(supplied_outline) < 3:
            raise ValueError("outline must contain at least three points")
        points = tuple(
            _point(point, f"outline point {index}")
            for index, point in enumerate(supplied_outline, start=1)
        )
        twice_area = sum(
            point[0] * next_point[1] - next_point[0] * point[1]
            for point, next_point in zip(points, (*points[1:], points[0]))
        )
        if abs(twice_area) <= 1e-9:
            raise ValueError("outline must enclose a non-zero area")
        area = abs(twice_area) / 2

        if insulation_thickness:
            buildup_thickness = thickness - insulation_thickness
            material_layers = (
                (insulation_material_name, insulation_thickness),
                (buildup_material_name, buildup_thickness),
            )
        else:
            buildup_thickness = thickness
            material_layers = ((buildup_material_name, thickness),)

        model = self.house.model
        element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcSlab",
            name=layer_name,
            predefined_type=kind,
        )
        placement = np.eye(4)
        placement[2, 3] = self.elevation + start_height
        layer = FloorLayer(
            element,
            self,
            outline=points,
            area=area,
            thickness=thickness,
            start_height=start_height,
            material_name=buildup_material_name,
            layers=material_layers,
            insulation_thickness=insulation_thickness,
            placement=placement,
            room_id=room_id,
        )
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[layer],
            relating_structure=self.element,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=layer,
            matrix=placement,
            is_si=True,
        )
        body = ifcopenshell.api.geometry.add_slab_representation(
            model,
            context=self.house._body_context,
            depth=thickness,
            polyline=points,
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=layer,
            representation=body,
        )
        surface_style = self.house._surface_style(
            "slab",
            color=color,
            transparency=transparency,
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body,
                styles=[surface_style],
            )

        if insulation_thickness:
            type_key = (
                kind,
                insulation_material_name,
                insulation_thickness,
                buildup_material_name,
                buildup_thickness,
            )
            slab_type = self.house._floor_layer_types.get(type_key)
            if slab_type is None:
                slab_type = ifcopenshell.api.root.create_entity(
                    model,
                    ifc_class="IfcSlabType",
                    name=(
                        f"Floor build-up - {insulation_thickness:.3f} m "
                        f"insulation + {buildup_thickness:.3f} m build-up"
                    ),
                    predefined_type=kind,
                )
                material_set = ifcopenshell.api.material.add_material_set(
                    model,
                    name=slab_type.Name,
                    set_type="IfcMaterialLayerSet",
                )
                for layer_material_name, layer_thickness in material_layers:
                    ifc_material = self.house._materials.get(
                        layer_material_name
                    )
                    if ifc_material is None:
                        ifc_material = ifcopenshell.api.material.add_material(
                            model,
                            name=layer_material_name,
                            category=(
                                "insulation"
                                if layer_material_name
                                == insulation_material_name
                                else "floor"
                            ),
                        )
                        self.house._materials[layer_material_name] = (
                            ifc_material
                        )
                    material_layer = ifcopenshell.api.material.add_layer(
                        model,
                        layer_set=material_set,
                        material=ifc_material,
                        name=layer_material_name,
                    )
                    ifcopenshell.api.material.edit_layer(
                        model,
                        layer=material_layer,
                        attributes={"LayerThickness": layer_thickness},
                    )
                ifcopenshell.api.material.assign_material(
                    model,
                    products=[slab_type],
                    type="IfcMaterialLayerSet",
                    material=material_set,
                )
                self.house._floor_layer_types[type_key] = slab_type
            ifcopenshell.api.type.assign_type(
                model,
                related_objects=[layer],
                relating_type=slab_type,
            )
            material_relationship = ifcopenshell.api.material.assign_material(
                model,
                products=[layer],
                type="IfcMaterialLayerSetUsage",
            )
            usage = material_relationship.RelatingMaterial
            ifcopenshell.api.material.edit_layer_usage(
                model,
                usage=usage,
                attributes={
                    "LayerSetDirection": "AXIS3",
                    "DirectionSense": "POSITIVE",
                    "OffsetFromReferenceLine": 0.0,
                },
            )
        else:
            ifc_material = self.house._materials.get(
                buildup_material_name
            )
            if ifc_material is None:
                ifc_material = ifcopenshell.api.material.add_material(
                    model,
                    name=buildup_material_name,
                    category="floor",
                )
                self.house._materials[buildup_material_name] = ifc_material
            ifcopenshell.api.material.assign_material(
                model,
                products=[layer],
                type="IfcMaterial",
                material=ifc_material,
            )
        common_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=layer,
            name="Pset_SlabCommon",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=common_pset,
            properties={"LoadBearing": load_bearing},
        )
        layer_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=layer,
            name="BBIM_FloorLayer",
        )
        layer_properties = {
            "Outline": json.dumps(points),
            "Area": area,
            "StartHeight": start_height,
            "Thickness": thickness,
            "Material": buildup_material_name,
            "Layers": json.dumps(material_layers),
            "InsulationThickness": insulation_thickness,
            "BuildupMaterial": buildup_material_name,
        }
        if room_id is not None:
            layer_properties["RoomIdentifier"] = room_id
        if insulation_material_name is not None:
            layer_properties["InsulationMaterial"] = (
                insulation_material_name
            )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=layer_pset,
            properties=layer_properties,
        )
        self._floor_layers.append(layer)
        return layer

    def ceiling_layer(
        self,
        name: str,
        *,
        outline: Sequence[Point],
        thickness: Number,
        start_height: Number,
        material: str = "Ceiling finish",
        color: str | None = "#ffffff",
        transparency: Number = 0,
    ) -> CeilingLayer:
        """Create a simple ceiling finish relative to the storey elevation.

        ``outline`` contains the ceiling polygon in global XY coordinates.
        ``start_height`` locates its underside relative to this storey, and
        the covering extends upward by ``thickness``.  The returned object
        retains the normalized ``outline`` and calculated ``area``.
        """
        layer_name = _name(name, "name")
        material_name = _name(material, "material")
        thickness = _number(thickness, "thickness")
        start_height = _number(start_height, "start_height")
        transparency = _number(transparency, "transparency")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")
        if not 0 <= transparency <= 1:
            raise ValueError("transparency must be between zero and one")
        if isinstance(outline, (str, bytes)):
            raise TypeError("outline must contain at least three points")
        try:
            supplied_outline = list(outline)
        except TypeError as error:
            raise TypeError(
                "outline must contain at least three points"
            ) from error
        if len(supplied_outline) < 3:
            raise ValueError("outline must contain at least three points")
        points = tuple(
            _point(point, f"outline point {index}")
            for index, point in enumerate(supplied_outline, start=1)
        )
        twice_area = sum(
            point[0] * next_point[1] - next_point[0] * point[1]
            for point, next_point in zip(
                points, (*points[1:], points[0])
            )
        )
        if abs(twice_area) <= 1e-9:
            raise ValueError("outline must enclose a non-zero area")
        area = abs(twice_area) / 2

        model = self.house.model
        element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcCovering",
            name=layer_name,
            predefined_type="CEILING",
        )
        element.ObjectType = "Ceiling layer"
        placement = np.eye(4)
        placement[2, 3] = self.elevation + start_height
        layer = CeilingLayer(
            element,
            self,
            outline=points,
            area=area,
            thickness=thickness,
            start_height=start_height,
            material_name=material_name,
            placement=placement,
        )
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[layer],
            relating_structure=self.element,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=layer,
            matrix=placement,
            is_si=True,
        )
        body = ifcopenshell.api.geometry.add_slab_representation(
            model,
            context=self.house._body_context,
            depth=thickness,
            polyline=points,
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=layer,
            representation=body,
        )
        surface_style = self.house._surface_style(
            "slab",
            color=color,
            transparency=transparency,
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body,
                styles=[surface_style],
            )

        ifc_material = self.house._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model,
                name=material_name,
                category="ceiling",
            )
            self.house._materials[material_name] = ifc_material
        ifcopenshell.api.material.assign_material(
            model,
            products=[layer],
            type="IfcMaterial",
            material=ifc_material,
        )

        layer_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=layer,
            name="BBIM_CeilingLayer",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=layer_pset,
            properties={
                "Outline": json.dumps(points),
                "Area": area,
                "StartHeight": start_height,
                "Thickness": thickness,
                "Material": material_name,
            },
        )
        return layer

    def batting(
        self,
        start: Point,
        end: Point,
        *,
        thickness: Number,
        name: str | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add a classic batt-insulation annotation along a plan line.

        The annotation and its line geometry are stored in the IFC.  Bonsai
        uses the ``BBIM_Batting.Thickness`` property, expressed in metres, to
        size the loops when producing a drawing.
        """
        start_x, start_y = _point(start, "start")
        end_x, end_y = _point(end, "end")
        thickness = _number(thickness, "thickness")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")

        delta_x = end_x - start_x
        delta_y = end_y - start_y
        length = hypot(delta_x, delta_y)
        if length == 0:
            raise ValueError("batting start and end must be different points")

        self._batting_count += 1
        annotation = ifcopenshell.api.root.create_entity(
            self.house.model,
            ifc_class="IfcAnnotation",
            name=(
                _name(name, "name")
                if name is not None
                else f"Batting {self._batting_count}"
            ),
            predefined_type="BATTING",
        )
        ifcopenshell.api.spatial.assign_container(
            self.house.model,
            products=[annotation],
            relating_structure=self.element,
        )

        angle = atan2(delta_y, delta_x)
        placement = np.eye(4)
        placement[0, 0] = cos(angle)
        placement[0, 1] = -sin(angle)
        placement[1, 0] = sin(angle)
        placement[1, 1] = cos(angle)
        placement[0, 3] = start_x
        placement[1, 3] = start_y
        placement[2, 3] = self.elevation
        ifcopenshell.api.geometry.edit_object_placement(
            self.house.model,
            product=annotation,
            matrix=placement,
            is_si=True,
        )

        representation = ifcopenshell.api.geometry.add_axis_representation(
            self.house.model,
            context=self.house._annotation_context,
            axis=[(0.0, 0.0), (length, 0.0)],
        )
        ifcopenshell.api.geometry.assign_representation(
            self.house.model,
            product=annotation,
            representation=representation,
        )
        pset = ifcopenshell.api.pset.add_pset(
            self.house.model,
            product=annotation,
            name="BBIM_Batting",
        )
        ifcopenshell.api.pset.edit_pset(
            self.house.model,
            pset=pset,
            properties={"Thickness": thickness},
        )
        return annotation

    def beam(
        self,
        name: str,
        *,
        start: Point3D,
        end: Point3D,
        size: Sequence[Number],
        material: str = "Wood",
        kind: BeamKind = "BEAM",
        rotation: Number = 0,
        color: str | None = None,
        transparency: Number = 0,
        height_axis: Point3D | None = None,
        cuts: Sequence[PlaneCut] | None = None,
    ) -> Beam:
        """Create a rectangular beam between two world-coordinate points.

        ``start`` and ``end`` are the beam centreline endpoints in global XYZ
        coordinates.  ``size`` is ``(width, height)`` perpendicular to that
        centreline.  The height axis stays as vertical as the beam direction
        permits, while ``rotation`` applies a right-hand roll in degrees about
        the start-to-end axis.  ``height_axis`` may supply another global
        reference direction, such as a roof-plane normal.  Global three-point
        ``cuts`` retain the side containing the uncut beam centre.

        IFC4 has no dedicated rafter, purlin or wall-plate enum, so ``"RAFTER"``,
        ``"PURLIN"`` and ``"WALL_PLATE"`` are user-defined ``IfcBeam`` types. Wood is
        shown brown by default unless the house has a default beam color or an
        explicit ``color`` is supplied.
        """
        beam_name = _name(name, "name")
        start_point = _point_3d(start, "start")
        end_point = _point_3d(end, "end")
        if isinstance(size, (str, bytes)):
            raise TypeError("size must contain exactly two dimensions")
        try:
            width, height = size
        except (TypeError, ValueError) as error:
            raise TypeError(
                "size must contain exactly two dimensions"
            ) from error
        width = _number(width, "size width")
        height = _number(height, "size height")
        if width <= 0 or height <= 0:
            raise ValueError("size dimensions must be greater than zero")
        material_name = _name(material, "material")
        kind = _enum(kind, "kind", _BEAM_KINDS)
        rotation = _number(rotation, "rotation")

        start_vector = np.array(start_point, dtype=float)
        end_vector = np.array(end_point, dtype=float)
        direction = end_vector - start_vector
        length = float(np.linalg.norm(direction))
        if length == 0:
            raise ValueError("beam start and end must be different points")
        local_x = direction / length

        # Project the requested height reference into the plane normal to the
        # beam.  The default keeps ordinary beam sections as upright as their
        # direction permits; roof planes supply their own normal instead.
        supplied_height_axis = height_axis
        reference_height = np.array(
            (0.0, 0.0, 1.0)
            if supplied_height_axis is None
            else _point_3d(supplied_height_axis, "height_axis"),
            dtype=float,
        )
        reference_length = float(np.linalg.norm(reference_height))
        if reference_length <= 1e-9:
            raise ValueError("height_axis must not be a zero vector")
        reference_height /= reference_length
        local_z = reference_height - np.dot(reference_height, local_x) * local_x
        local_z_length = float(np.linalg.norm(local_z))
        if local_z_length < 1e-9:
            if supplied_height_axis is not None:
                raise ValueError("height_axis must not be parallel to the beam")
            fallback = np.array((0.0, 1.0, 0.0), dtype=float)
            local_z = fallback - np.dot(fallback, local_x) * local_x
            local_z_length = float(np.linalg.norm(local_z))
        local_z /= local_z_length
        local_y = np.cross(local_z, local_x)
        local_y /= np.linalg.norm(local_y)

        roll = radians(rotation)
        rolled_y = cos(roll) * local_y + sin(roll) * local_z
        rolled_z = -sin(roll) * local_y + cos(roll) * local_z
        placement = np.eye(4)
        placement[:3, 0] = local_x
        placement[:3, 1] = rolled_y
        placement[:3, 2] = rolled_z
        placement[:3, 3] = start_vector
        normalised_cuts = _plane_cuts(cuts)
        clippings = _local_clippings(
            normalised_cuts,
            placement,
            (length / 2, 0.0, 0.0),
        )

        predefined_type = (
            "USERDEFINED" if kind in {"RAFTER", "PURLIN", "WALL_PLATE"} else kind
        )
        model = self.house.model
        element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcBeam",
            name=beam_name,
            predefined_type=predefined_type,
        )
        if kind in {"RAFTER", "PURLIN", "WALL_PLATE"}:
            element.ObjectType = kind
        elif kind == "USERDEFINED":
            element.ObjectType = beam_name
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[element],
            relating_structure=self.element,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=element,
            matrix=placement,
            is_si=True,
        )

        profile = model.createIfcRectangleProfileDef(
            "AREA",
            f"{beam_name} Profile",
            None,
            width,
            height,
        )
        body = ifcopenshell.api.geometry.add_profile_representation(
            model,
            context=self.house._body_context,
            profile=profile,
            depth=length,
            cardinal_point="mid-depth centre",
            placement_zx_axes=((1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
        )
        _clip_body_representation(model, element, body, clippings)
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=element,
            representation=body,
        )

        resolved_color = color
        if (
            resolved_color is None
            and "beam" not in self.house._default_colors
            and material_name.casefold() == "wood"
        ):
            resolved_color = "#8B5A2B"
        surface_style = self.house._surface_style(
            "beam",
            color=resolved_color,
            transparency=transparency,
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body,
                styles=[surface_style],
            )

        ifc_material = self.house._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model,
                name=material_name,
                category=material_name.casefold(),
            )
            self.house._materials[material_name] = ifc_material
        ifcopenshell.api.material.assign_material(
            model,
            products=[element],
            type="IfcMaterial",
            material=ifc_material,
        )
        common_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=element,
            name="Pset_BeamCommon",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=common_pset,
            properties={"LoadBearing": True},
        )

        return Beam(
            element,
            self,
            start=start_point,
            end=end_point,
            size=(width, height),
            length=length,
            kind=kind,
            material_name=material_name,
            rotation=rotation,
            height_axis=tuple(float(value) for value in reference_height),
            cuts=normalised_cuts,
            placement=placement,
        )

    def girder(
        self, name: str, *, start: Point3D, end: Point3D,
        width: Number, height: Number, heb: int | str,
        concrete_color: str | None = "#bfc3c5", steel_color: str | None = "#666666",
        transparency: Number = 0,
    ) -> Girder:
        """Create a concrete průvlak enclosing a centred, full-length HEB.

        ``start`` and ``end`` are world-XYZ centreline endpoints, as for
        :meth:`beam`. Width and height are metres perpendicular to the span;
        the section remains as upright as the beam direction permits.
        ``heb`` is a nominal size in millimetres, e.g. 180 or ``"HEB180"``.
        The steel must fit inside the concrete envelope. Its ends are flush
        with the concrete ends; its cross-section is centred both ways.

        The returned girder is one concrete IfcBeam with the steel volume
        subtracted and a steel IfcBuildingElementPart in its decomposition.
        Access the two solids as ``girder.concrete`` and ``girder.steel``.
        """
        name = _name(name, "name")
        start, end = _point_3d(start, "start"), _point_3d(end, "end")
        width, height = _number(width, "width"), _number(height, "height")
        transparency = _number(transparency, "transparency")
        section = heb_section(heb)
        if width <= 0 or height <= 0:
            raise ValueError("girder width and height must be greater than zero")
        if width < section.width or height < section.height:
            raise ValueError(f"{section.name} does not fit inside girder width and height")
        if np.linalg.norm(np.asarray(end)-np.asarray(start)) == 0:
            raise ValueError("girder start and end must be different points")
        if not 0 <= transparency <= 1:
            raise ValueError("transparency must be between zero and one")
        for color, argument in ((concrete_color, "concrete_color"), (steel_color, "steel_color")):
            if color is not None:
                _color(color, argument)

        concrete = self.beam(name, start=start, end=end, size=(width, height),
            material="Girder concrete", color=concrete_color, transparency=transparency)
        concrete.ObjectType = "Concrete girder with embedded HEB"
        model, house = self.house.model, self.house
        builder = ShapeBuilder(model)
        profile = heb_profile(model, section)
        steel_solid = builder.extrude(profile, magnitude=concrete.length,
            position_z_axis=(1., 0., 0.), position_x_axis=(0., 1., 0.))
        steel = ifcopenshell.api.root.create_entity(model, ifc_class="IfcBuildingElementPart",
            name=f"{name} {section.name}", predefined_type="USERDEFINED")
        steel.ObjectType = f"Embedded {section.name}"
        steel_body = builder.get_representation(house._body_context, steel_solid)
        ifcopenshell.api.geometry.assign_representation(model, product=steel, representation=steel_body)
        style = house._surface_style("beam", color=steel_color, transparency=transparency)
        if style is not None:
            ifcopenshell.api.style.assign_representation_styles(model, shape_representation=steel_body, styles=[style])
        if "Structural steel" not in house._materials:
            house._materials["Structural steel"] = ifcopenshell.api.material.add_material(
                model, name="Structural steel", category="steel")
        ifcopenshell.api.material.assign_material(model, products=[steel], type="IfcMaterial",
            material=house._materials["Structural steel"])
        ifcopenshell.api.aggregate.assign_object(model, products=[steel], relating_object=concrete)
        ifcopenshell.api.geometry.edit_object_placement(model, product=steel,
            matrix=concrete.placement.copy(), is_si=True)

        body = ifcopenshell.util.representation.get_representation(concrete, "Model", "Body", "MODEL_VIEW")
        styles = ifcopenshell.util.element.get_styles(concrete)
        cutter = ifcopenshell.util.element.copy_deep(model, steel_solid)
        booleans = ifcopenshell.api.geometry.add_boolean(model, first_item=body.Items[0],
            second_items=[cutter], operator="DIFFERENCE")
        body.RepresentationType = "CSG"
        if styles:
            ifcopenshell.api.style.assign_representation_styles(model, shape_representation=body, styles=styles)
        boolean_pset = ifcopenshell.api.pset.add_pset(model, product=concrete, name="BBIM_Boolean")
        ifcopenshell.api.pset.edit_pset(model, pset=boolean_pset,
            properties={"Data": json.dumps([b.id() for b in booleans])})
        pset = ifcopenshell.api.pset.add_pset(model, product=concrete, name="BBIM_Girder")
        ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={
            "Width": width, "Height": height, "Length": concrete.length,
            "HEB": section.name, "Steel": steel.GlobalId,
            "Start": json.dumps(start), "End": json.dumps(end),
        })
        return Girder(concrete, steel, section)

    def asset(
        self,
        name: str,
        *,
        asset: str | AssetInfo | None = None,
        type_name: str | None = None,
        center: Point,
        size: Sequence[Number] | None = None,
        rotation: Number = 0,
        start_height: Number = 0,
        label: str | None = None,
        label_rotation: Number | None = None,
    ) -> ifcopenshell.entity_instance:
        """Place a plan-ready object from :attr:`House.assets`.

        Use the stable friendly ``asset`` alias returned by
        ``house.assets.search(...)`` or, as an advanced escape hatch, pass the
        library's exact ``type_name``.  ``center`` is the centre of the
        object's 3D bounding box in plan, independent of the library type's
        original drawing origin.  Optional ``size`` is the desired
        ``(width, depth)`` of the complete asset in its local axes; it scales
        both its 3D body and plan symbol while preserving its original height.
        ``rotation`` is counter-clockwise in degrees, and ``start_height``
        places the bottom of the object above this storey's elevation.
        Supplying ``label`` adds centred text to plan drawings and makes the
        label available to :meth:`Drawing.add_furniture_label` in elevations.
        ``label_rotation`` overrides the absolute plan text angle without
        rotating the asset or its elevation labels.
        Plan text is kept readable independently of the object's rotation.
        """
        object_name = _name(name, "name")
        center_x, center_y = _point(center, "center")
        target_size = None
        if size is not None:
            if isinstance(size, (str, bytes)):
                raise TypeError("size must contain exactly two dimensions")
            try:
                width, depth = size
            except (TypeError, ValueError) as error:
                raise TypeError(
                    "size must contain exactly two dimensions"
                ) from error
            width = _number(width, "size width")
            depth = _number(depth, "size depth")
            if width <= 0 or depth <= 0:
                raise ValueError("size dimensions must be greater than zero")
            target_size = (width, depth)
        rotation = _number(rotation, "rotation")
        start_height = _number(start_height, "start_height")
        if start_height < 0:
            raise ValueError("start_height must be zero or greater")
        label_text = None if label is None else _name(label, "label")

        catalog = self.house.assets
        entry = catalog._resolve(asset=asset, type_name=type_name)
        imported_type = catalog._import_type(entry)
        model = self.house.model
        occurrence = ifcopenshell.api.root.create_entity(
            model,
            ifc_class=entry.ifc_class,
            name=object_name,
        )
        ifcopenshell.api.type.assign_type(
            model,
            related_objects=[occurrence],
            relating_type=imported_type,
        )
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[occurrence],
            relating_structure=self.element,
        )

        min_x, min_y, min_z, max_x, max_y, max_z = catalog._local_bounds(
            entry, occurrence
        )
        if target_size is not None:
            original_width = max_x - min_x
            original_depth = max_y - min_y
            if original_width <= 0 or original_depth <= 0:
                raise RuntimeError(
                    f'asset "{entry.alias}" has no usable plan footprint'
                )
            scale_x = target_size[0] / original_width
            scale_y = target_size[1] / original_depth
            for representation in occurrence.Representation.Representations:
                for item in representation.Items:
                    if not item.is_a("IfcMappedItem"):
                        continue
                    mapping_target = item.MappingTarget
                    base_scale_x = mapping_target.Scale or 1.0
                    base_scale_y = (
                        mapping_target.Scale2
                        if mapping_target.is_a(
                            "IfcCartesianTransformationOperator2DnonUniform"
                        )
                        or mapping_target.is_a(
                            "IfcCartesianTransformationOperator3DnonUniform"
                        )
                        else base_scale_x
                    )
                    base_scale_y = base_scale_y or base_scale_x
                    if mapping_target.is_a(
                        "IfcCartesianTransformationOperator3D"
                    ):
                        base_scale_z = (
                            mapping_target.Scale3
                            if mapping_target.is_a(
                                "IfcCartesianTransformationOperator3DnonUniform"
                            )
                            else base_scale_x
                        )
                        item.MappingTarget = model.create_entity(
                            "IfcCartesianTransformationOperator3DnonUniform",
                            Axis1=mapping_target.Axis1,
                            Axis2=mapping_target.Axis2,
                            LocalOrigin=mapping_target.LocalOrigin,
                            Scale=base_scale_x * scale_x,
                            Axis3=mapping_target.Axis3,
                            Scale2=base_scale_y * scale_y,
                            Scale3=base_scale_z or base_scale_x,
                        )
                    else:
                        item.MappingTarget = model.create_entity(
                            "IfcCartesianTransformationOperator2DnonUniform",
                            Axis1=mapping_target.Axis1,
                            Axis2=mapping_target.Axis2,
                            LocalOrigin=mapping_target.LocalOrigin,
                            Scale=base_scale_x * scale_x,
                            Scale2=base_scale_y * scale_y,
                        )
            min_x *= scale_x
            max_x *= scale_x
            min_y *= scale_y
            max_y *= scale_y
        local_center_x = (min_x + max_x) / 2
        local_center_y = (min_y + max_y) / 2
        angle = radians(rotation)
        cosine = cos(angle)
        sine = sin(angle)
        placement = np.eye(4)
        placement[0, 0] = cosine
        placement[0, 1] = -sine
        placement[1, 0] = sine
        placement[1, 1] = cosine
        placement[0, 3] = center_x - (
            cosine * local_center_x - sine * local_center_y
        )
        placement[1, 3] = center_y - (
            sine * local_center_x + cosine * local_center_y
        )
        placement[2, 3] = self.elevation + start_height - min_z
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=occurrence,
            matrix=placement,
            is_si=True,
        )

        if label_text is not None:
            label_placement = placement.copy()
            label_placement[0, 3] = center_x
            label_placement[1, 3] = center_y
            label_placement[2, 3] = self.elevation + start_height
            self._add_furniture_label(
                occurrence,
                name=object_name,
                text=label_text,
                placement=label_placement,
                width=max_x - min_x,
                depth=max_y - min_y,
                height=max_z - min_z,
                label_rotation=label_rotation,
            )
        return occurrence

    def _add_furniture_label(
        self,
        product: ifcopenshell.entity_instance,
        *,
        name: str,
        text: str,
        placement: np.ndarray,
        width: float,
        depth: float,
        height: float,
        label_rotation: Number | None = None,
    ) -> ifcopenshell.entity_instance:
        """Create the plan label and register it for optional elevation use."""
        model = self.house.model
        label_placement = placement.copy()
        # A half-turn changes text direction without changing its centre or
        # footprint. Keep the original object axes for elevation projections.
        if label_placement[0, 0] < -1e-9:
            label_placement[:3, :2] *= -1
        label_width, label_depth = width, depth
        if label_rotation is not None:
            angle = radians(_number(label_rotation, "label_rotation"))
            label_placement[:2, :2] = ((cos(angle), -sin(angle)), (sin(angle), cos(angle)))
            relative_axes = label_placement[:2, :2].T @ placement[:2, :2]
            label_width, label_depth = np.abs(relative_axes) @ np.array((width, depth))
        annotation = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcAnnotation",
            name=f"{name} Label",
            predefined_type="TEXT",
        )
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[annotation],
            relating_structure=self.element,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=annotation,
            matrix=label_placement,
            is_si=True,
        )
        literal_origin = model.createIfcAxis2Placement3D(
            model.createIfcCartesianPoint((0.0, 0.0, 0.0)),
            model.createIfcDirection((0.0, 0.0, 1.0)),
            model.createIfcDirection((1.0, 0.0, 0.0)),
        )
        literal = model.createIfcTextLiteralWithExtent(
            text,
            literal_origin,
            "RIGHT",
            model.createIfcPlanarExtent(float(label_width), float(label_depth)),
            "center",
        )
        label_representation = model.createIfcShapeRepresentation(
            self.house._annotation_context,
            "Annotation",
            "Annotation2D",
            [literal],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=annotation,
            representation=label_representation,
        )
        pset = ifcopenshell.api.pset.add_pset(
            model,
            product=annotation,
            name="EPset_Annotation",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=pset,
            properties={"Classes": "furniture-label small"},
        )
        ifcopenshell.api.drawing.assign_product(
            model,
            relating_product=product,
            related_object=annotation,
        )
        self.house._plan_annotations.append(annotation)
        label_spec = _FurnitureLabelSpec(
            product=product,
            storey=self,
            name=name,
            text=text,
            center=(
                float(placement[0, 3]),
                float(placement[1, 3]),
                float(placement[2, 3] + height / 2),
            ),
            local_x=(float(placement[0, 0]), float(placement[1, 0])),
            local_y=(float(placement[0, 1]), float(placement[1, 1])),
            width=width,
            depth=depth,
            height=height,
        )
        self.house._furniture_label_specs.append(label_spec)
        for drawing in self.house._drawings:
            if (
                drawing.view == "plan"
                and drawing._automatic_plan_annotations
                and drawing._includes_storey(self)
            ):
                ifcopenshell.api.group.assign_group(
                    model,
                    group=drawing.group,
                    products=[annotation],
                )
        return annotation

    def fan_coil(
        self,
        name: str,
        *,
        center: Point,
        size: Sequence[Number] = (.90, .23, .30),
        rotation: Number = 0,
        start_height: Number = 2.10,
        label: str = "FCU",
        label_rotation: Number | None = None,
        color: str = "#f5f5f2",
        form: Literal["wall", "console"] = "wall",
        console_foot_height: Number | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add a generic wall or radiator-style console fan coil and plan symbol.

        ``size`` is local (width, depth, height), in metres; ``center`` is the
        footprint centre. The outlet faces local -Y, the back is at +Y, and
        ``rotation`` turns counter-clockwise in plan. ``start_height`` is the
        casing underside above the storey elevation. The 3D casing remains at
        its real height; its plan footprint and label sit 20 mm above the
        local floor finish (or the storey datum where there is no floor).
        Ordinary plans therefore also show equipment above the cut plane.
        Plan labels sit toward the wall, clear of the outlet symbol.
        ``label_rotation`` overrides their absolute plan angle in degrees
        counter-clockwise from global X, without rotating the casing.
        Dimensions describe a generic placeholder, not a manufacturer's unit.
        ``form="console"`` adds feet and a top grille instead of the wall
        unit's front outlet. Specify its size and floor-level start_height.
        Its size includes the feet; ``console_foot_height`` sets their height
        explicitly instead of the generic four percent of overall height.
        """
        name, label = _name(name, "name"), _name(label, "label")
        form = _enum(form, "form", {"WALL", "CONSOLE"}).lower()
        center_x, center_y = _point(center, "center")
        if isinstance(size, (str, bytes)):
            raise TypeError("size must contain exactly three dimensions")
        try:
            width, depth, height = size
        except (TypeError, ValueError) as error:
            raise TypeError("size must contain exactly three dimensions") from error
        width, depth, height = (_number(v, key) for v, key in
                                ((width, "width"), (depth, "depth"), (height, "height")))
        if min(width, depth, height) <= 0:
            raise ValueError("size dimensions must be greater than zero")
        if console_foot_height is not None:
            console_foot_height = _number(console_foot_height, "console_foot_height")
            if form != "console" or not 0 < console_foot_height < height*.8:
                raise ValueError("console_foot_height requires console form and must be between zero and 80% of height")
        rotation = _number(rotation, "rotation")
        if label_rotation is not None:
            label_rotation = _number(label_rotation, "label_rotation")
        start_height = _number(start_height, "start_height")
        if start_height < 0:
            raise ValueError("start_height must be zero or greater")
        _color(color, "color")
        point = ShapelyPoint(center_x, center_y)
        floor_levels = [floor.start_height+floor.thickness for floor in self.floor_layers
                        if ifcopenshell.util.element.get_predefined_type(floor) == "FLOOR"
                        and Polygon(floor.outline).covers(point)
                        and floor.start_height+floor.thickness <= start_height]
        plan_height = max(floor_levels, default=0)+.02
        house, model = self.house, self.house.model
        unit = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcUnitaryEquipment", name=name, predefined_type="USERDEFINED",
        )
        unit.ObjectType = "FLOOR_MOUNTED_FAN_COIL" if form == "console" else "WALL_MOUNTED_FAN_COIL"
        ifcopenshell.api.spatial.assign_container(model, products=[unit], relating_structure=self.element)
        angle = radians(rotation)
        placement = np.eye(4)
        placement[:2, :2] = ((cos(angle), -sin(angle)), (sin(angle), cos(angle)))
        placement[:3, 3] = (center_x, center_y, self.elevation+start_height)
        ifcopenshell.api.geometry.edit_object_placement(model, product=unit, matrix=placement, is_si=True)
        builder = ShapeBuilder(model)

        # Rounded side profile, extruded across the width of the casing.
        lip = depth*.015
        casing_lip = 0 if form == "console" else lip
        radius = min(depth*.13, height*.10)
        casing_bottom = (console_foot_height if console_foot_height is not None else height*.04) if form == "console" else 0
        casing_top = height*.99 if form == "console" else height
        profile_points = []
        for cy, cz, first in (
            (depth/2-radius, casing_top-radius, 0),
            (-depth/2+casing_lip+radius, casing_top-radius, 90),
            (-depth/2+casing_lip+radius, casing_bottom+radius, 180),
            (depth/2-radius, casing_bottom+radius, 270),
        ):
            for degrees in np.linspace(first, first+90, 6):
                theta = radians(float(degrees))
                profile_points.append((cy+radius*cos(theta), cz+radius*sin(theta)))
        casing = builder.extrude(
            builder.profile(builder.polyline(profile_points, closed=True)), magnitude=width,
            position=(-width/2, 0, 0), position_z_axis=(1., 0., 0.), position_x_axis=(0., 1., 0.),
        )

        def block(x, y, z, w, d, h):
            return builder.extrude(builder.rectangle(size=(w, d)), magnitude=h, position=(x, y, z))

        if form == "console":
            grille = block(-width*.42, -depth*.25, casing_top, width*.84, depth*.50, height*.008)
            slats = [block(float(x), -depth*.25, casing_top, width*.012, depth*.50, height*.01)
                     for x in np.linspace(-width*.40, width*.388, 14)]
            feet = [block(x, -depth*.35, 0, width*.08, depth*.70, casing_bottom)
                    for x in (-width*.36, width*.28)]
        else:
            grille = block(-width*.42, -depth/2+lip*.20, height*.13,
                           width*.84, lip, height*.25)
            slats = [block(-width*.40, -depth/2, height*(.15+index*.075),
                           width*.80, lip*.5, height*.018) for index in range(3)]
            feet = []
        indicator = block(width*.33, -depth/2+lip*.20, height*.62,
                          width*.035, lip, height*.022)
        solids = [casing, grille, *slats, indicator, *feet]
        body = builder.get_representation(house._body_context, solids)
        ifcopenshell.api.geometry.assign_representation(model, product=unit, representation=body)
        for item, item_color in ((casing, color), (grille, "#323940"),
                                 *((slat, color) for slat in slats), (indicator, "#55a480"),
                                 *((foot, color) for foot in feet)):
            style = house._surface_style("box", color=item_color, transparency=0)
            ifcopenshell.api.style.assign_item_style(model, item=item, style=style)

        # Independent plan representation: footprint, front outlet and louvres.
        curves = [builder.rectangle(size=(width, depth), position=(-width/2, -depth/2))]
        # Keep grille linework near the edge, away from the FCU label.
        outlet_limits = (.13, .27)
        for fraction in outlet_limits:
            y = -depth/2+depth*fraction
            curves.append(builder.polyline(((-width*.42, y), (width*.42, y))))
        for x in np.linspace(-width*.35, width*.35, 14 if form == "console" else 6):
            curves.append(builder.polyline(((float(x), -depth/2+depth*outlet_limits[0]),
                                            (float(x), -depth/2+depth*outlet_limits[1]))))
        plan = builder.get_representation(house._plan_body_context, curves)
        plan = ifcopenshell.api.geometry.map_representation(model, representation=plan)
        plan.Items[0].MappingTarget.LocalOrigin.Coordinates = (0., 0., plan_height-start_height)
        ifcopenshell.api.geometry.assign_representation(model, product=unit, representation=plan)
        annotation = self._add_furniture_label(
            unit, name=name, text=label, placement=placement.copy(), width=width, depth=depth, height=height,
        )
        label_placement = ifcopenshell.util.placement.get_local_placement(annotation.ObjectPlacement)
        label_placement[:2, 3] += placement[:2, 1]*depth*.15
        if label_rotation is not None:
            label_angle = radians(label_rotation)
            label_placement[:2, :2] = ((cos(label_angle), -sin(label_angle)),
                                       (sin(label_angle), cos(label_angle)))
        label_placement[2, 3] = self.elevation+plan_height
        ifcopenshell.api.geometry.edit_object_placement(
            model, product=annotation, matrix=label_placement, is_si=True,
        )
        pset = ifcopenshell.api.pset.add_pset(model, product=unit, name="BBIM_FanCoil")
        ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={
            "Width": width, "Depth": depth, "Height": height, "StartHeight": start_height,
            "Rotation": rotation, "Label": label, "PlanSymbolHeight": plan_height,
            "Form": form,
            "FootHeight": casing_bottom,
        })
        return unit

    def furniture(
        self,
        name: str,
        *,
        kind: FurnitureKind,
        size: Sequence[Number],
        center: Point,
        rotation: Number = 0,
        start_height: Number = 0,
        color: str | None = None,
        transparency: Number = 0,
        label: str | None = None,
        shape: Literal["box", "cylinder"] = "box",
        label_rotation: Number | None = None,
    ) -> ifcopenshell.entity_instance:
        """Add labelled furniture with a box or vertical cylindrical body.

        ``size`` is ``(width, depth, height)`` in the furniture's local axes.
        With ``shape="cylinder"``, width and depth must be equal and specify
        the diameter; both the body and plan footprint are round.
        ``center`` locates the middle of the box in plan, ``rotation`` is
        counter-clockwise in degrees from global X, and ``start_height`` is
        measured above this storey's elevation.  The plan representation is a
        dashed footprint with ``label`` centred inside; when omitted, the
        furniture name is used as the label. Plan text stays readable even
        when the furniture is turned through 180 degrees. ``label_rotation``
        overrides its absolute plan angle independently of the body. Use
        :meth:`Drawing.add_furniture_label` to place a camera-facing copy in
        a selected elevation drawing.
        """
        furniture_name = _name(name, "name")
        kind = _enum(kind, "kind", _FURNITURE_KINDS)
        if isinstance(size, (str, bytes)):
            raise TypeError("size must contain exactly three dimensions")
        try:
            width, depth, height = size
        except (TypeError, ValueError) as error:
            raise TypeError(
                "size must contain exactly three dimensions"
            ) from error
        width = _number(width, "size width")
        depth = _number(depth, "size depth")
        height = _number(height, "size height")
        if width <= 0 or depth <= 0 or height <= 0:
            raise ValueError("size dimensions must be greater than zero")
        shape = _enum(shape, "shape", {"BOX", "CYLINDER"}).lower()
        if shape == "cylinder" and abs(width-depth) > 1e-9:
            raise ValueError("cylinder furniture width and depth must be equal")
        center_x, center_y = _point(center, "center")
        rotation = _number(rotation, "rotation")
        start_height = _number(start_height, "start_height")
        #if start_height < 0:
        #    raise ValueError("start_height must be zero or greater")
        label_text = furniture_name if label is None else _name(label, "label")
        surface_style = self.house._surface_style(
            "furniture",
            color=color,
            transparency=transparency,
        )

        model = self.house.model
        furniture = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcFurniture",
            name=furniture_name,
            predefined_type=kind,
        )
        if kind == "USERDEFINED":
            furniture.ObjectType = furniture_name
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[furniture],
            relating_structure=self.element,
        )

        angle = radians(rotation)
        placement = np.eye(4)
        placement[0, 0] = cos(angle)
        placement[0, 1] = -sin(angle)
        placement[1, 0] = sin(angle)
        placement[1, 1] = cos(angle)
        placement[0, 3] = center_x
        placement[1, 3] = center_y
        placement[2, 3] = self.elevation + start_height
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=furniture,
            matrix=placement,
            is_si=True,
        )

        half_width = width / 2
        half_depth = depth / 2
        footprint = [
            (-half_width, -half_depth),
            (half_width, -half_depth),
            (half_width, half_depth),
            (-half_width, half_depth),
        ]
        if shape == "cylinder":
            footprint = [(half_width*cos(2*pi*i/64), half_width*sin(2*pi*i/64))
                         for i in range(64)]
            profile = model.createIfcCircleProfileDef("AREA", f"{furniture_name} Profile", None, half_width)
            body = ifcopenshell.api.geometry.add_profile_representation(
                model, context=self.house._body_context, profile=profile,
                depth=height, cardinal_point=None,
            )
        else:
            body = ifcopenshell.api.geometry.add_slab_representation(
                model,
                context=self.house._body_context,
                depth=height,
                polyline=footprint,
            )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=furniture,
            representation=body,
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body,
                styles=[surface_style],
            )

        plan = ifcopenshell.api.geometry.add_axis_representation(
            model,
            context=self.house._plan_body_context,
            axis=[*footprint, footprint[0]],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=furniture,
            representation=plan,
        )

        self._add_furniture_label(
            furniture,
            name=furniture_name,
            text=label_text,
            placement=placement.copy(),
            width=width,
            depth=depth,
            height=height,
            label_rotation=label_rotation,
        )
        return furniture

    def cylinder(
        self,
        center: Point,
        *,
        radius: Number,
        height: Number,
        start_height: Number = 0,
        material: str = "Generic",
        name: str | None = None,
        color: str | None = None,
        transparency: Number = 0,
    ) -> ifcopenshell.entity_instance:
        """Create a vertical cylinder centred at ``center`` in plan.

        ``radius`` and ``height`` define the cylinder's geometry, while
        ``start_height`` places its bottom above this storey's elevation.
        ``material`` is persisted as an IFC material.  ``color`` and
        ``transparency`` affect only the 3D body.
        """
        center_x, center_y = _point(center, "center")
        radius = _number(radius, "radius")
        height = _number(height, "height")
        start_height = _number(start_height, "start_height")
        material_name = _name(material, "material")
        if radius <= 0:
            raise ValueError("radius must be greater than zero")
        if height <= 0:
            raise ValueError("height must be greater than zero")
        if start_height < 0:
            raise ValueError("start_height must be zero or greater")
        surface_style = self.house._surface_style(
            "cylinder",
            color=color,
            transparency=transparency,
        )

        self._cylinder_count += 1
        cylinder_name = (
            _name(name, "name")
            if name is not None
            else f"Cylinder {self._cylinder_count}"
        )
        model = self.house.model
        cylinder = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcBuildingElementProxy",
            name=cylinder_name,
            predefined_type="USERDEFINED",
        )
        cylinder.ObjectType = "CYLINDER"
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[cylinder],
            relating_structure=self.element,
        )

        placement = np.eye(4)
        placement[0, 3] = center_x
        placement[1, 3] = center_y
        placement[2, 3] = self.elevation + start_height
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=cylinder,
            matrix=placement,
            is_si=True,
        )

        profile = model.createIfcCircleProfileDef(
            "AREA",
            f"{cylinder_name} Profile",
            None,
            radius,
        )
        body = ifcopenshell.api.geometry.add_profile_representation(
            model,
            context=self.house._body_context,
            profile=profile,
            depth=height,
            cardinal_point=None,
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=cylinder,
            representation=body,
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body,
                styles=[surface_style],
            )

        ifc_material = self.house._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model,
                name=material_name,
                category=material_name.casefold(),
            )
            self.house._materials[material_name] = ifc_material
        ifcopenshell.api.material.assign_material(
            model,
            products=[cylinder],
            type="IfcMaterial",
            material=ifc_material,
        )

        pset = ifcopenshell.api.pset.add_pset(
            model,
            product=cylinder,
            name="BBIM_Cylinder",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=pset,
            properties={
                "Radius": radius,
                "Height": height,
                "StartHeight": start_height,
            },
        )
        return cylinder

    def gutter(
        self,
        name: str,
        *,
        start: Point3D,
        end: Point3D,
        diameter: Number = 0.15,
        wall_thickness: Number = 0.001,
        end_caps: bool = True,
        color: str = "#666666",
    ) -> ifcopenshell.entity_instance:
        """Create a horizontal, open-top half-round gutter with optional end caps.

        Start/end are world-coordinate centres of the open rim, in metres.
        The curved shell lies below them. No outlets or downpipes are added.
        """
        gutter_name = _name(name, "name")
        start_point = np.asarray(_point_3d(start, "start"))
        end_point = np.asarray(_point_3d(end, "end"))
        diameter = _number(diameter, "diameter")
        wall_thickness = _number(wall_thickness, "wall_thickness")
        if diameter <= 0 or not 0 < wall_thickness < diameter/2:
            raise ValueError("diameter must be positive and wall_thickness between zero and the radius")
        if not isinstance(end_caps, bool):
            raise TypeError("end_caps must be a boolean")
        delta = end_point-start_point
        length = float(np.linalg.norm(delta))
        if length <= 0 or (end_caps and length <= 2*wall_thickness):
            raise ValueError("gutter must have positive length and room for its end caps")
        if abs(delta[2]) > 1e-9:
            raise ValueError("gutter start and end must have the same Z coordinate")
        style = self.house._surface_style("box", color=color, transparency=0)
        model = self.house.model
        gutter = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcPipeSegment", name=gutter_name, predefined_type="GUTTER",
        )
        ifcopenshell.api.spatial.assign_container(model, products=[gutter], relating_structure=self.element)
        axis = delta/length
        placement = np.eye(4)
        placement[:3, :3] = np.column_stack((np.cross((0, 0, 1), axis), (0, 0, 1), axis))
        placement[:3, 3] = start_point
        ifcopenshell.api.geometry.edit_object_placement(model, product=gutter, matrix=placement, is_si=True)
        builder = ShapeBuilder(model)
        radius, inner = diameter/2, diameter/2-wall_thickness
        shell = builder.polyline(
            ((-radius, 0), (0, -radius), (radius, 0),
             (inner, 0), (0, -inner), (-inner, 0)),
            closed=True, arc_points=(1, 4),
        )
        items = [builder.extrude(builder.profile(shell), magnitude=length)]
        if end_caps:
            cap = builder.profile(builder.polyline(
                ((-inner, 0), (0, -inner), (inner, 0)), closed=True, arc_points=(1,),
            ))
            items.extend(builder.extrude(cap, magnitude=wall_thickness, position=(0, 0, z))
                         for z in (0, length-wall_thickness))
        body = builder.get_representation(self.house._body_context, items)
        ifcopenshell.api.geometry.assign_representation(model, product=gutter, representation=body)
        ifcopenshell.api.style.assign_representation_styles(model, shape_representation=body, styles=[style])
        material_name = "Gutter metal"
        if material_name not in self.house._materials:
            self.house._materials[material_name] = ifcopenshell.api.material.add_material(model, name=material_name)
        ifcopenshell.api.material.assign_material(
            model, products=[gutter], type="IfcMaterial", material=self.house._materials[material_name],
        )
        pset = ifcopenshell.api.pset.add_pset(model, product=gutter, name="BBIM_Gutter")
        ifcopenshell.api.pset.edit_pset(model, pset=pset, properties={
            "Start": json.dumps(start_point.tolist()), "End": json.dumps(end_point.tolist()),
            "Diameter": diameter, "WallThickness": wall_thickness, "Length": length, "EndCaps": end_caps,
        })
        return gutter

    def miako_slab(
        self,
        name: str,
        *,
        start: Point,
        end: Point,
        top: Number,
        direction: Point,
        structure: Sequence[MiakoStructureItem],
        expected_width: Number | None = None,
        block_length: Number = 0.25,
        block_start_offset: Number = 0,
        block_end_offset: Number = 0,
        block_height: Number = 0.19,
        topping: Number = 0.06,
        beam_height: Number | None = None,
        beam_color: str | None = "#bfc3c5",
        beam_shell_color: str | None = "#d98245",
        reinforcement_color: str | None = "#333333",
        wide_color: str | None = "blue",
        narrow_color: str | None = "green",
        concrete_color: str | None = None,
        steel_color: str | None = "#666666",
        transparency: Number = 0,
    ) -> MiakoSlab:
        """Create a detailed MIAKO floor slab from a crosswise strip layout.

        ``start`` and ``end`` define the joist span.  ``direction`` must be
        perpendicular to that line and selects the positive layout side.
        Items in ``structure`` are inserted successively in that direction:
        ``"beam"`` is 0.16 m wide, ``"wide"`` is a 0.455 m block bay, and
        ``"narrow"`` is a 0.33 m block bay. ``"space"`` advances the layout
        by 0.005 m without creating a component; the topping remains continuous
        above it. Spaces are explicit and are never inserted automatically.
        One optional zero-width
        ``"axis"`` marker makes the supplied start-end line an internal
        divider: items after it remain on the positive side, while items
        before it occupy the opposite side.  The array remains a physical
        cross-section: the item immediately before the marker ends at the
        axis and the item immediately after it starts there.  Without an axis
        marker, the existing one-sided behaviour is retained.
        ``structure=["beam"]`` creates one independent beam strip, including
        its ceramic shell, reinforcement and concrete rib, without block rows.
        A wide bay plus a beam forms a 0.615 m module and a narrow bay plus
        a beam forms a 0.490 m module. Two explicit spaces per bay increase
        these to 0.625 m and 0.500 m, respectively. When ``expected_width``
        is supplied, a warning is printed if the total width on both sides
        does not match it.

        ``"heb180+"`` inserts a full-span HE 180 B steel section between two
        ``"beam"`` items (case-insensitive, ignoring an intervening ``"axis"``).
        Its bottom flange sits at ``beam_height``, overlapping each beam by
        30 mm, so the item adds a 120 mm gap to the layout width.
        ``"heb180-"`` aligns the steel bottom with the slab/beam bottoms,
        without overlap, and adds its full 180 mm width to the layout.
        Consecutive ``"heb180-"`` items may share a gap between flanking beams.
        Concrete fills the HEB bays down to the slab bottom. Both profiles
        are cut out of that concrete and must fit below
        the slab top. Bare ``"heb180"`` is no longer accepted. Steel members
        are exposed as ``slab.steel_beams``; ``slab.beams`` and the MIAKO
        schedule count only the prefabricated concrete beams.

        ``block_start_offset`` and ``block_end_offset`` leave the respective
        ends of every block row empty while the beams continue for the full
        start-end span.  Both offsets are measured along the beams in metres.
        Add transverse concrete ribs over lower inserts afterwards with
        :meth:`MiakoSlab.add_stiffening_rib`.

        ``top`` is measured from this storey's elevation.  The whole assembly
        extends downward by ``block_height + topping``.  ``beam_height`` is
        the height of the ceramic U-shell (60 mm by default), not the height
        of the complete concrete rib.  The precast concrete beam body fills
        the shell to that height.  Above it, one cast-in-place concrete cover
        has a stepped underside: 60 mm thick over the blocks and dropped ribs
        between them down to the beam bodies.  Its schematic reinforcement
        can therefore cross the joint between the beam body and cover.  Blocks
        use matching bearing lips at the shell top.  These profiles are
        extruded along the joist span.  Repeated components use mapped type
        geometry and are decomposed beneath one semantic ``IfcSlab`` contained
        by this storey.  The standard beam shell is 160 mm wide and 60 mm high.
        Its two lower reinforcement bars are centred 40 mm above the bottom,
        with a third bar centred at the 175 mm apex.  Two diagonal wires join
        the inner sides of the lower bars to the outer sides of the upper bar.
        Their respective color arguments may override the default 3D styles.
        """
        slab_name = _name(name, "name")
        start_x, start_y = _point(start, "start")
        end_x, end_y = _point(end, "end")
        direction_x, direction_y = _point(direction, "direction")
        top = _number(top, "top")
        block_length = _number(block_length, "block_length")
        block_start_offset = _number(
            block_start_offset,
            "block_start_offset",
        )
        block_end_offset = _number(block_end_offset, "block_end_offset")
        block_height = _number(block_height, "block_height")
        topping = _number(topping, "topping")
        if expected_width is not None:
            expected_width = _number(expected_width, "expected_width")
            if expected_width <= 0:
                raise ValueError("expected_width must be greater than zero")
        if beam_height is None:
            beam_height = 0.06
        else:
            beam_height = _number(beam_height, "beam_height")
        for value, argument in (
            (block_length, "block_length"),
            (block_height, "block_height"),
            (topping, "topping"),
            (beam_height, "beam_height"),
        ):
            if value <= 0:
                raise ValueError(f"{argument} must be greater than zero")
        for value, argument in (
            (block_start_offset, "block_start_offset"),
            (block_end_offset, "block_end_offset"),
        ):
            if value < 0:
                raise ValueError(f"{argument} must not be negative")
        if beam_height > block_height:
            raise ValueError("beam_height must not be greater than block_height")
        if beam_height < 0.046:
            raise ValueError(
                "beam_height must be at least 0.046 m to contain the lower "
                "reinforcement bars"
            )
        if block_height + topping < 0.181:
            raise ValueError(
                "block_height + topping must be at least 0.181 m to contain "
                "the upper reinforcement bar"
            )

        span_x = end_x - start_x
        span_y = end_y - start_y
        length = hypot(span_x, span_y)
        if length == 0:
            raise ValueError("slab start and end must be different points")
        block_run_length = length - block_start_offset - block_end_offset
        if block_run_length <= 0:
            raise ValueError(
                "block_start_offset + block_end_offset must be less than "
                "the beam length"
            )
        direction_length = hypot(direction_x, direction_y)
        if direction_length == 0:
            raise ValueError("direction must not be a zero vector")
        span_x /= length
        span_y /= length
        direction_x /= direction_length
        direction_y /= direction_length
        if abs(span_x * direction_x + span_y * direction_y) > 1e-6:
            raise ValueError("direction must be perpendicular to start-end line")

        if isinstance(structure, (str, bytes)):
            raise TypeError("structure must be a sequence of layout items")
        try:
            supplied_structure = list(structure)
        except TypeError as error:
            raise TypeError(
                "structure must be a sequence of layout items"
            ) from error
        if not supplied_structure:
            raise ValueError("structure must contain at least one item")
        normalised_structure: list[str] = []
        previous_was_block = False
        axis_count = 0
        for index, supplied_item in enumerate(supplied_structure, start=1):
            item = _name(supplied_item, f"structure item {index}").lower()
            if item == "heb180":
                raise ValueError("use 'heb180+' or 'heb180-' instead of 'heb180'")
            if item not in _MIAKO_WIDTHS:
                choices = ", ".join(_MIAKO_WIDTHS)
                raise ValueError(
                    f"structure item {index} must be one of: {choices}"
                )
            if item == "axis":
                axis_count += 1
                if axis_count > 1:
                    raise ValueError("structure must contain at most one axis")
                normalised_structure.append(item)
                previous_was_block = False
                continue
            if item == "space":
                normalised_structure.append(item)
                continue
            is_block = item in {"wide", "narrow"}
            if is_block and previous_was_block:
                raise ValueError("MIAKO block bays must be separated by a beam")
            normalised_structure.append(item)
            previous_was_block = is_block
        if "beam" not in normalised_structure:
            raise ValueError("structure must contain at least one beam")
        structure_tuple = tuple(normalised_structure)
        has_steel = any(item in _MIAKO_HEB_ITEMS for item in structure_tuple)
        physical_structure = tuple(item for item in structure_tuple if item != "axis")
        for index, item in enumerate(physical_structure):
            if item == "heb180+" and (index == 0 or index == len(physical_structure)-1
                or physical_structure[index-1] != "beam" or physical_structure[index+1] != "beam"):
                raise ValueError("HEB180+ must be between two beam items")
            if item == "heb180-" and (index == 0 or physical_structure[index-1] != "heb180-"):
                after = index+1
                while after < len(physical_structure) and physical_structure[after] == "heb180-":
                    after += 1
                if (index == 0 or after == len(physical_structure)
                    or physical_structure[index-1] != "beam" or physical_structure[after] != "beam"):
                    raise ValueError("HEB180- run must be between two beam items")
            if item in _MIAKO_HEB_ITEMS:
                steel_bottom = beam_height if item == "heb180+" else 0.
                if steel_bottom+_HEB180_HEIGHT > block_height+topping+1e-9:
                    raise ValueError(f"{item} must fit within block_height + topping")
        if "axis" in structure_tuple:
            axis_index = structure_tuple.index("axis")
            before_axis_structure = structure_tuple[:axis_index]
            after_axis_structure = structure_tuple[axis_index + 1 :]
        else:
            before_axis_structure = ()
            after_axis_structure = structure_tuple
        width_before_axis = sum(
            _MIAKO_WIDTHS[item] for item in before_axis_structure
        )
        width_after_axis = sum(
            _MIAKO_WIDTHS[item] for item in after_axis_structure
        )
        width = width_before_axis + width_after_axis
        if expected_width is not None and not isclose(
            width,
            expected_width,
            rel_tol=0,
            abs_tol=1e-9,
        ):
            print(
                f"WARNING: MIAKO slab {slab_name!r} width is {width:g} m; "
                f"expected {expected_width:g} m"
            )

        beam_style = self.house._surface_style(
            "beam", color=beam_color, transparency=transparency
        )
        beam_shell_style = self.house._surface_style(
            "block", color=beam_shell_color, transparency=transparency
        )
        reinforcement_style = self.house._surface_style(
            "beam", color=reinforcement_color, transparency=transparency
        )
        wide_style = self.house._surface_style(
            "block", color=wide_color, transparency=transparency
        )
        narrow_style = self.house._surface_style(
            "block", color=narrow_color, transparency=transparency
        )
        concrete_style = self.house._surface_style(
            "slab", color=concrete_color, transparency=transparency
        )
        steel_style = (self.house._surface_style("beam", color=steel_color, transparency=transparency)
                       if has_steel else None)

        # Keep +Z upward and the placement right-handed.  The requested
        # direction is represented as a sign along the placement's local Y.
        local_y_x = -span_y
        local_y_y = span_x
        layout_sign = (
            1.0
            if direction_x * local_y_x + direction_y * local_y_y > 0
            else -1.0
        )
        bottom_elevation = self.elevation + top - block_height - topping
        placement = np.eye(4)
        placement[0, 0] = span_x
        placement[1, 0] = span_y
        placement[0, 1] = local_y_x
        placement[1, 1] = local_y_y
        placement[0, 3] = start_x
        placement[1, 3] = start_y
        placement[2, 3] = bottom_elevation

        model = self.house.model
        slab_element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcSlab",
            name=slab_name,
            predefined_type="FLOOR",
        )
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[slab_element],
            relating_structure=self.element,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=slab_element,
            matrix=placement,
            is_si=True,
        )

        signed_before_axis = -layout_sign * width_before_axis
        signed_after_axis = layout_sign * width_after_axis
        plan = ifcopenshell.api.geometry.add_axis_representation(
            model,
            context=self.house._plan_body_context,
            axis=[
                (0.0, signed_before_axis),
                (length, signed_before_axis),
                (length, signed_after_axis),
                (0.0, signed_after_axis),
                (0.0, signed_before_axis),
            ],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=slab_element,
            representation=plan,
        )

        common_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=slab_element,
            name="Pset_SlabCommon",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=common_pset,
            properties={"LoadBearing": True},
        )
        miako_pset = ifcopenshell.api.pset.add_pset(
            model,
            product=slab_element,
            name="BBIM_MiakoSlab",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=miako_pset,
            properties={
                "Structure": ",".join(structure_tuple),
                "SpanLength": length,
                "OverallWidth": width,
                "WidthBeforeAxis": width_before_axis,
                "WidthAfterAxis": width_after_axis,
                "BlockLength": block_length,
                "BlockStartOffset": block_start_offset,
                "BlockEndOffset": block_end_offset,
                "BlockHeight": block_height,
                "BeamHeight": beam_height,
                "BeamShellHeight": beam_height,
                "ConcreteRibHeight": block_height + topping,
                "ConcreteCoverRibDepth": block_height + topping - beam_height,
                "ReinforcementApexHeight": 0.175,
                "ToppingThickness": topping,
            },
        )

        def get_material(
            material_name: str,
            category: str,
        ) -> ifcopenshell.entity_instance:
            material = self.house._materials.get(material_name)
            if material is None:
                material = ifcopenshell.api.material.add_material(
                    model,
                    name=material_name,
                    category=category,
                )
                self.house._materials[material_name] = material
            return material

        beam_material = get_material("MIAKO concrete", "concrete")
        beam_shell_material = get_material(
            "MIAKO beam ceramic", "ceramic"
        )
        block_material = get_material("MIAKO block ceramic", "ceramic")
        reinforcement_material = get_material(
            "MIAKO reinforcement", "steel"
        )
        concrete_material = get_material("Concrete topping", "concrete")
        steel_material = get_material("Structural steel", "steel") if has_steel else None

        beam_module_width = _MIAKO_WIDTHS["beam"]
        beam_bearing = 0.035
        beam_shell_thickness = 0.02
        beam_shell_height = beam_height
        reinforcement_wire_thickness = 0.003
        reinforcement_dot_z = 0.04
        reinforcement_dot_radius = 0.006
        reinforcement_base_inset = 0.055
        reinforcement_apex_z = 0.175
        reinforcement_apex_y = beam_module_width / 2
        block_lip_bottom = beam_shell_height

        def get_component_type(
            *,
            component: Literal[
                "beam",
                "beam_shell",
                "beam_reinforcement",
                "wide",
                "narrow",
                "heb180+",
                "heb180-",
            ],
            component_length: float,
            component_width: float,
            component_height: float,
            style: ifcopenshell.entity_instance | None,
            material: ifcopenshell.entity_instance,
        ) -> ifcopenshell.entity_instance:
            style_id = style.id() if style is not None else None
            key = (
                component,
                round(component_length, 9),
                round(component_width, 9),
                round(component_height, 9),
                round(block_lip_bottom, 9),
                int(layout_sign),
                style_id,
            )
            component_type = self.house._miako_component_types.get(key)
            if component_type is not None:
                return component_type

            if component in _MIAKO_HEB_ITEMS:
                type_class = "IfcBeamType"
                predefined_type = "BEAM"
                type_name = f"{component.upper()}, L={component_length:.3f} m"
            elif component == "beam":
                type_class = "IfcBeamType"
                predefined_type = "JOIST"
                type_name = (
                    f"MIAKO concrete beam core "
                    f"{component_width * 1000:.0f}x"
                    f"{component_height * 1000:.0f}, L={component_length:.3f} m"
                )
            elif component in {"beam_shell", "beam_reinforcement"}:
                type_class = "IfcBuildingElementPartType"
                predefined_type = "USERDEFINED"
                detail_name = (
                    "ceramic U-shell"
                    if component == "beam_shell"
                    else "reinforcement"
                )
                type_name = (
                    f"MIAKO beam {detail_name} "
                    f"{component_width * 1000:.0f}x"
                    f"{component_height * 1000:.0f}, L={component_length:.3f} m"
                )
            else:
                type_class = "IfcBuildingElementPartType"
                predefined_type = "USERDEFINED"
                type_name = (
                    f"MIAKO {component} block "
                    f"{component_length * 1000:.0f}x"
                    f"{component_width * 1000:.0f}x"
                    f"{component_height * 1000:.0f}"
                )
            component_type = ifcopenshell.api.root.create_entity(
                model,
                ifc_class=type_class,
                name=type_name,
                predefined_type=predefined_type,
            )
            if component in _MIAKO_HEB_ITEMS:
                component_type.ElementType = "HEB180"
            elif component in {"wide", "narrow"}:
                component_type.ElementType = f"MIAKO {component} block"
            elif component == "beam_shell":
                component_type.ElementType = "MIAKO beam ceramic U-shell"
            elif component == "beam_reinforcement":
                component_type.ElementType = "MIAKO beam reinforcement"
            signed_component_width = layout_sign * component_width
            builder = ShapeBuilder(model)

            def reinforcement_wire_profile(
                start: tuple[float, float],
                end: tuple[float, float],
            ) -> list[tuple[float, float]]:
                """Return a constant-width diagonal joining two bar sides."""
                delta_y = end[0] - start[0]
                delta_z = end[1] - start[1]
                wire_length = hypot(delta_y, delta_z)
                half_thickness = reinforcement_wire_thickness / 2
                normal_y = -delta_z / wire_length * half_thickness
                normal_z = delta_y / wire_length * half_thickness
                unsigned_points = [
                    (start[0] + normal_y, start[1] + normal_z),
                    (end[0] + normal_y, end[1] + normal_z),
                    (end[0] - normal_y, end[1] - normal_z),
                    (start[0] - normal_y, start[1] - normal_z),
                ]
                return [
                    (layout_sign * y, z) for y, z in unsigned_points
                ]

            # Each wire touches its lower bar on the side facing the centre
            # and the apex bar on the corresponding outside face.
            reinforcement_wire_profiles = [
                reinforcement_wire_profile(
                    (
                        reinforcement_base_inset + reinforcement_dot_radius,
                        reinforcement_dot_z,
                    ),
                    (
                        reinforcement_apex_y - reinforcement_dot_radius,
                        reinforcement_apex_z,
                    ),
                ),
                reinforcement_wire_profile(
                    (
                        component_width
                        - reinforcement_base_inset
                        - reinforcement_dot_radius,
                        reinforcement_dot_z,
                    ),
                    (
                        reinforcement_apex_y + reinforcement_dot_radius,
                        reinforcement_apex_z,
                    ),
                ),
            ]
            reinforcement_dot_centers = [
                (
                    layout_sign * reinforcement_base_inset,
                    reinforcement_dot_z,
                ),
                (
                    layout_sign
                    * (component_width - reinforcement_base_inset),
                    reinforcement_dot_z,
                ),
                (
                    layout_sign * reinforcement_apex_y,
                    reinforcement_apex_z,
                ),
            ]

            if component in _MIAKO_HEB_ITEMS:
                steel_bottom = beam_height if component == "heb180+" else 0.
                profile = heb_profile(model, heb_section(180))
                solids = [builder.extrude(profile, magnitude=component_length,
                    position=(0., signed_component_width/2, steel_bottom+_HEB180_HEIGHT/2),
                    position_z_axis=(1., 0., 0.), position_x_axis=(0., 1., 0.))]
            elif component == "beam":
                # The precast concrete beam body only fills the ceramic
                # U-shell.  The cast-in-place cover supplies the narrower rib
                # above it, leaving a real material boundary at shell height.
                inner_start = layout_sign * beam_shell_thickness
                inner_end = (
                    signed_component_width
                    - layout_sign * beam_shell_thickness
                )
                profile_points = [
                    (inner_start, beam_shell_thickness),
                    (inner_end, beam_shell_thickness),
                    (inner_end, component_height),
                    (inner_start, component_height),
                ]
                outer_curve = builder.polyline(profile_points, closed=True)
                profile = builder.profile(outer_curve)
                solids = [
                    builder.extrude(
                        profile,
                        magnitude=component_length,
                        position_z_axis=(1.0, 0.0, 0.0),
                        position_x_axis=(0.0, 1.0, 0.0),
                    )
                ]
            elif component == "beam_shell":
                # A single concave polygon makes the orange precast ceramic
                # base a true U rather than three overlapping rectangles.
                inner_start = layout_sign * beam_shell_thickness
                inner_end = (
                    signed_component_width
                    - layout_sign * beam_shell_thickness
                )
                profile_points = [
                    (0.0, 0.0),
                    (signed_component_width, 0.0),
                    (signed_component_width, beam_shell_height),
                    (inner_end, beam_shell_height),
                    (inner_end, beam_shell_thickness),
                    (inner_start, beam_shell_thickness),
                    (inner_start, beam_shell_height),
                    (0.0, beam_shell_height),
                ]
                profile = builder.polyline(profile_points, closed=True)
                solids = [
                    builder.extrude(
                        profile,
                        magnitude=component_length,
                        position_z_axis=(1.0, 0.0, 0.0),
                        position_x_axis=(0.0, 1.0, 0.0),
                    )
                ]
            elif component == "beam_reinforcement":
                solids = [
                    builder.extrude(
                        builder.polyline(wire_profile, closed=True),
                        magnitude=component_length,
                        position_z_axis=(1.0, 0.0, 0.0),
                        position_x_axis=(0.0, 1.0, 0.0),
                    )
                    for wire_profile in reinforcement_wire_profiles
                ]
                solids.extend(
                    builder.extrude(
                        builder.circle(
                            center=center,
                            radius=reinforcement_dot_radius,
                        ),
                        magnitude=component_length,
                        position_z_axis=(1.0, 0.0, 0.0),
                        position_x_axis=(0.0, 1.0, 0.0),
                    )
                    for center in reinforcement_dot_centers
                )
            else:
                # Every block uses the same symmetric bearing profile,
                # including blocks at slab boundaries.  The 455 and 330 mm
                # bases extend 35 mm over each adjacent beam, giving upper
                # widths of 525 and 400 mm.  The rectangular underside rises
                # beside the beam shell, then steps outward to the concrete
                # rib or edge support.
                lip_bottom = min(block_lip_bottom, component_height)
                previous_edge = -layout_sign * beam_bearing
                next_edge = (
                    signed_component_width + layout_sign * beam_bearing
                )
                profile_points = [
                    (0.0, 0.0),
                    (signed_component_width, 0.0),
                    (signed_component_width, lip_bottom),
                    (next_edge, lip_bottom),
                    (next_edge, component_height),
                    (previous_edge, component_height),
                    (previous_edge, lip_bottom),
                    (0.0, lip_bottom),
                ]
                profile = builder.polyline(profile_points, closed=True)
                solids = [
                    builder.extrude(
                        profile,
                        magnitude=component_length,
                        position_z_axis=(1.0, 0.0, 0.0),
                        position_x_axis=(0.0, 1.0, 0.0),
                    )
                ]
            representation = builder.get_representation(
                self.house._body_context,
                solids,
            )
            if style is not None:
                ifcopenshell.api.style.assign_representation_styles(
                    model,
                    shape_representation=representation,
                    styles=[style],
                )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=component_type,
                representation=representation,
            )
            ifcopenshell.api.material.assign_material(
                model,
                products=[component_type],
                type="IfcMaterial",
                material=material,
            )
            self.house._miako_component_types[key] = component_type
            return component_type

        def component_placement(
            local_x: float,
            local_y: float,
            local_z: float,
        ) -> np.ndarray:
            result = placement.copy()
            result[:3, 3] = (
                placement
                @ np.array((local_x, local_y, local_z, 1.0), dtype=float)
            )[:3]
            return result

        components: list[ifcopenshell.entity_instance] = []
        component_placements: list[np.ndarray] = []
        beams: list[ifcopenshell.entity_instance] = []
        steel_beams: list[ifcopenshell.entity_instance] = []
        beam_shells: list[ifcopenshell.entity_instance] = []
        reinforcements: list[ifcopenshell.entity_instance] = []
        blocks: list[ifcopenshell.entity_instance] = []
        beam_number = 0
        bay_number = 0
        tolerance = 1e-9
        full_block_count = int(block_run_length / block_length)
        remainder = block_run_length - full_block_count * block_length
        if remainder < tolerance:
            remainder = 0.0
        elif block_length - remainder < tolerance:
            full_block_count += 1
            remainder = 0.0

        offset = -width_before_axis
        for item in structure_tuple:
            if item == "axis":
                continue
            item_width = _MIAKO_WIDTHS[item]
            signed_offset = layout_sign * offset
            if item == "beam":
                beam_number += 1
                beam = ifcopenshell.api.root.create_entity(
                    model,
                    ifc_class="IfcBeam",
                    name=f"{slab_name} Beam {beam_number}",
                    predefined_type="JOIST",
                )
                beam_type = get_component_type(
                    component="beam",
                    component_length=length,
                    component_width=item_width,
                    component_height=beam_height,
                    style=beam_style,
                    material=beam_material,
                )
                ifcopenshell.api.type.assign_type(
                    model,
                    related_objects=[beam],
                    relating_type=beam_type,
                )
                beam_shell = ifcopenshell.api.root.create_entity(
                    model,
                    ifc_class="IfcBuildingElementPart",
                    name=f"{slab_name} Beam {beam_number} Ceramic U-shell",
                    predefined_type="USERDEFINED",
                )
                beam_shell.ObjectType = "MIAKO beam ceramic U-shell"
                beam_shell_type = get_component_type(
                    component="beam_shell",
                    component_length=length,
                    component_width=item_width,
                    component_height=beam_height,
                    style=beam_shell_style,
                    material=beam_shell_material,
                )
                ifcopenshell.api.type.assign_type(
                    model,
                    related_objects=[beam_shell],
                    relating_type=beam_shell_type,
                )
                reinforcement = ifcopenshell.api.root.create_entity(
                    model,
                    ifc_class="IfcBuildingElementPart",
                    name=f"{slab_name} Beam {beam_number} Reinforcement",
                    predefined_type="USERDEFINED",
                )
                reinforcement.ObjectType = "MIAKO beam reinforcement"
                reinforcement_type = get_component_type(
                    component="beam_reinforcement",
                    component_length=length,
                    component_width=item_width,
                    component_height=(
                        reinforcement_apex_z + reinforcement_dot_radius
                    ),
                    style=reinforcement_style,
                    material=reinforcement_material,
                )
                ifcopenshell.api.type.assign_type(
                    model,
                    related_objects=[reinforcement],
                    relating_type=reinforcement_type,
                )
                beams.append(beam)
                beam_shells.append(beam_shell)
                reinforcements.append(reinforcement)
                beam_placement = component_placement(
                    0.0,
                    signed_offset,
                    0.0,
                )
                components.extend((beam, beam_shell, reinforcement))
                component_placements.extend(
                    (
                        beam_placement,
                        beam_placement.copy(),
                        beam_placement.copy(),
                    )
                )
            elif item in _MIAKO_HEB_ITEMS:
                steel = ifcopenshell.api.root.create_entity(model, ifc_class="IfcBeam",
                    name=f"{slab_name} {item.upper()} {len(steel_beams)+1}", predefined_type="BEAM")
                steel.ObjectType = item.upper()
                steel_type = get_component_type(component=item, component_length=length,
                    component_width=item_width, component_height=_HEB180_HEIGHT,
                    style=steel_style, material=steel_material)
                ifcopenshell.api.type.assign_type(model, related_objects=[steel], relating_type=steel_type)
                steel_beams.append(steel)
                components.append(steel)
                component_placements.append(component_placement(0., signed_offset, 0.))
            elif item in {"wide", "narrow"}:
                bay_number += 1
                block_lengths = [block_length] * full_block_count
                if remainder:
                    block_lengths.append(remainder)
                along = block_start_offset
                for block_number, current_length in enumerate(
                    block_lengths,
                    start=1,
                ):
                    block = ifcopenshell.api.root.create_entity(
                        model,
                        ifc_class="IfcBuildingElementPart",
                        name=(
                            f"{slab_name} {item.title()} Block "
                            f"{bay_number}.{block_number}"
                        ),
                        predefined_type="USERDEFINED",
                    )
                    block.ObjectType = f"MIAKO {item} block"
                    block_type = get_component_type(
                        component=item,
                        component_length=current_length,
                        component_width=item_width,
                        component_height=block_height,
                        style=wide_style if item == "wide" else narrow_style,
                        material=block_material,
                    )
                    ifcopenshell.api.type.assign_type(
                        model,
                        related_objects=[block],
                        relating_type=block_type,
                    )
                    blocks.append(block)
                    components.append(block)
                    component_placements.append(
                        component_placement(along, signed_offset, 0.0)
                    )
                    along += current_length
            offset += item_width

        topping_element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcBuildingElementPart",
            name=f"{slab_name} Concrete Cover",
            predefined_type="USERDEFINED",
        )
        topping_element.ObjectType = "Concrete cover with ribs"

        # Create the cover as one continuous comb-shaped section.  Its lower
        # face is at block height over every ceramic bay, but drops to the top
        # of each 60 mm beam body through the concrete stem.  Consecutive
        # beams and HEB bays share one stem. HEB gaps drop to the slab bottom,
        # while beam strips stop at the precast bodies; steel is subtracted
        # afterwards.
        # Stems reach the slab boundary at exposed
        # first/last beams; the 35 mm inset exists only beside a block bearing.
        # A single profile avoids an artificial horizontal joint at block
        # height.
        def bearing_reach(index, step):
            """How far a neighbouring block lip reaches across any spaces."""
            gap = 0.0
            while 0 <= index < len(physical_structure) and physical_structure[index] == "space":
                gap += _MIAKO_WIDTHS["space"]
                index += step
            if 0 <= index < len(physical_structure) and physical_structure[index] in {"wide", "narrow"}:
                return max(0.0, beam_bearing-gap)
            return 0.0

        cover_bottom_points: list[tuple[float, float]] = [
            (signed_before_axis, block_height)
        ]
        cover_offset = -width_before_axis
        item_index = 0
        while item_index < len(physical_structure):
            item = physical_structure[item_index]
            if item not in {"beam"} | _MIAKO_HEB_ITEMS:
                cover_offset += _MIAKO_WIDTHS[item]
                item_index += 1
                continue

            run_start = cover_offset
            run_first_index = item_index
            steel_gaps: list[tuple[float, float]] = []
            while (
                item_index < len(physical_structure)
                and physical_structure[item_index] in {"beam"} | _MIAKO_HEB_ITEMS
            ):
                current_item = physical_structure[item_index]
                item_start = cover_offset
                cover_offset += _MIAKO_WIDTHS[current_item]
                if current_item in _MIAKO_HEB_ITEMS:
                    # Consecutive HEBs share a bottom face. Do not trace up
                    # and down again at their common edge (an invalid wire).
                    if steel_gaps and isclose(steel_gaps[-1][1], item_start, rel_tol=0, abs_tol=1e-9):
                        steel_gaps[-1] = (steel_gaps[-1][0], cover_offset)
                    else:
                        steel_gaps.append((item_start, cover_offset))
                item_index += 1
            run_end = cover_offset
            # Block lips project 35 mm beyond the nominal bay. Explicit
            # spaces reduce how far that lip reaches onto the adjacent beam.
            stem_start = run_start + bearing_reach(run_first_index-1, -1)
            stem_end = run_end - bearing_reach(item_index, 1)
            stem_points = [
                (layout_sign * stem_start, block_height),
                (layout_sign * stem_start, beam_height),
            ]
            for gap_start, gap_end in steel_gaps:
                stem_points.extend((
                    (layout_sign * gap_start, beam_height),
                    (layout_sign * gap_start, 0.),
                    (layout_sign * gap_end, 0.),
                    (layout_sign * gap_end, beam_height),
                ))
            stem_points.extend((
                (layout_sign * stem_end, beam_height),
                (layout_sign * stem_end, block_height),
            ))
            for point in stem_points:
                if not np.allclose(point, cover_bottom_points[-1], rtol=0, atol=1e-9):
                    cover_bottom_points.append(point)
        final_bottom_point = (signed_after_axis, block_height)
        if not np.allclose(final_bottom_point, cover_bottom_points[-1], rtol=0, atol=1e-9):
            cover_bottom_points.append(final_bottom_point)
        cover_profile_points = [
            *cover_bottom_points,
            (signed_after_axis, block_height + topping),
            (signed_before_axis, block_height + topping),
        ]
        cover_builder = ShapeBuilder(model)
        cover_profile = cover_builder.polyline(
            cover_profile_points,
            closed=True,
        )
        cover_solid = cover_builder.extrude(
            cover_profile,
            magnitude=length,
            position_z_axis=(1.0, 0.0, 0.0),
            position_x_axis=(0.0, 1.0, 0.0),
        )
        topping_representation = cover_builder.get_representation(
            self.house._body_context,
            cover_solid,
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=topping_element,
            representation=topping_representation,
        )
        if concrete_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=topping_representation,
                styles=[concrete_style],
            )
        ifcopenshell.api.material.assign_material(
            model,
            products=[topping_element],
            type="IfcMaterial",
            material=concrete_material,
        )
        components.append(topping_element)
        component_placements.append(
            component_placement(0.0, 0.0, 0.0)
        )

        ifcopenshell.api.aggregate.assign_object(
            model,
            products=components,
            relating_object=slab_element,
        )
        for component, component_matrix in zip(
            components,
            component_placements,
        ):
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=component,
                matrix=component_matrix,
                is_si=True,
            )

        slab = MiakoSlab(
            slab_element,
            self,
            start=(start_x, start_y),
            end=(end_x, end_y),
            direction=(direction_x, direction_y),
            structure=structure_tuple,
            length=length,
            width=width,
            width_before_axis=width_before_axis,
            width_after_axis=width_after_axis,
            expected_width=expected_width,
            top=top,
            block_length=block_length,
            block_start_offset=block_start_offset,
            block_end_offset=block_end_offset,
            block_height=block_height,
            beam_height=beam_height,
            topping=topping,
            placement=placement,
            beams=tuple(beams),
            steel_beams=tuple(steel_beams),
            beam_shells=tuple(beam_shells),
            reinforcements=tuple(reinforcements),
            blocks=tuple(blocks),
            topping_element=topping_element,
        )
        slab._subtract_steel_from_cover()
        return slab

    def chimney(
        self,
        center: Point,
        *,
        size: Number | Point,
        height: Number,
        flue_diameter: Number,
        start_height: Number = 0,
        material: str = "Chimney",
        name: str | None = None,
        color: str | None = None,
        transparency: Number = 0,
    ) -> Chimney:
        """Create a chimney with a central circular flue void.

        ``center`` locates the stack in plan. ``size`` is either one outside
        side length for a square, or ``(width_x, depth_y)`` for a rectangle;
        ``width`` and ``depth`` on the result always expose both dimensions.
        ``height`` is its vertical extent. ``start_height`` is
        measured above this storey's elevation.  ``material`` is persisted as
        an IFC material and supplies the drawing material class.  ``color``
        and ``transparency`` affect only the 3D body.
        """
        center_x, center_y = _point(center, "center")
        if isinstance(size, (tuple, list)):
            width, depth = _point(size, "size")
            size = (width, depth)
        else:
            size = _number(size, "size")
            width = depth = size
        height = _number(height, "height")
        flue_diameter = _number(flue_diameter, "flue_diameter")
        start_height = _number(start_height, "start_height")
        material_name = _name(material, "material")
        if min(width, depth) <= 0:
            raise ValueError("size must be greater than zero")
        if height <= 0:
            raise ValueError("height must be greater than zero")
        if flue_diameter <= 0:
            raise ValueError("flue_diameter must be greater than zero")
        if flue_diameter >= min(width, depth):
            raise ValueError("flue_diameter must be smaller than size")
        surface_style = self.house._surface_style(
            "chimney",
            color=color,
            transparency=transparency,
        )

        self._chimney_count += 1
        chimney_name = (
            _name(name, "name")
            if name is not None
            else f"Chimney {self._chimney_count}"
        )
        model = self.house.model
        chimney_element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcChimney",
            name=chimney_name,
            predefined_type="NOTDEFINED",
        )
        placement = np.eye(4)
        placement[0, 3] = center_x
        placement[1, 3] = center_y
        placement[2, 3] = self.elevation + start_height
        chimney = Chimney(
            chimney_element,
            self,
            center=(center_x, center_y),
            size=size,
            height=height,
            flue_diameter=flue_diameter,
            start_height=start_height,
            placement=placement,
        )
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[chimney],
            relating_structure=self.element,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=chimney,
            matrix=placement,
            is_si=True,
        )

        half_x, half_y = width/2, depth/2
        outer_points = model.createIfcCartesianPointList2D(
            [
                (-half_x, -half_y),
                (half_x, -half_y),
                (half_x, half_y),
                (-half_x, half_y),
                (-half_x, -half_y),
            ]
        )
        outer_curve = model.createIfcIndexedPolyCurve(
            outer_points,
            None,
            False,
        )
        flue_position = model.createIfcAxis2Placement2D(
            model.createIfcCartesianPoint((0.0, 0.0)),
            model.createIfcDirection((1.0, 0.0)),
        )
        flue_curve = model.createIfcCircle(flue_position, flue_diameter / 2)
        profile = model.createIfcArbitraryProfileDefWithVoids(
            "AREA",
            f"{chimney_name} Profile",
            outer_curve,
            [flue_curve],
        )
        body = ifcopenshell.api.geometry.add_profile_representation(
            model,
            context=self.house._body_context,
            profile=profile,
            depth=height,
            cardinal_point=None,
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=chimney,
            representation=body,
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body,
                styles=[surface_style],
            )
        ifc_material = self.house._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(
                model,
                name=material_name,
                category="masonry",
            )
            self.house._materials[material_name] = ifc_material
        ifcopenshell.api.material.assign_material(
            model,
            products=[chimney],
            type="IfcMaterial",
            material=ifc_material,
        )

        pset = ifcopenshell.api.pset.add_pset(
            model,
            product=chimney,
            name="Pset_ChimneyCommon",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=pset,
            properties={"NumberOfDrafts": 1},
        )
        return chimney

    def railing(
        self, name: str, *, path: Sequence[Point3D], height: Number = 1.0,
        post_spacing: Number = .9, infill: Literal["vertical", "none"] = "vertical",
        material: str = "Wood", color: str | None = None,
        post_size: Sequence[Number] = (.06, .06), handrail_size: Sequence[Number] = (.06, .04),
        baluster_size: Sequence[Number] = (.025, .025), baluster_spacing: Number = .12,
    ) -> Railing:
        """Add a continuous railing along a world-XYZ base or stair pitch line.

        Use ``stair.railing_path(side='left')`` to derive a stair edge and
        actual tread supports, or pass XYZ points for landings and galleries.
        Height is vertical to the handrail top. Spacings are maximum horizontal
        centre distances. Shared corners have a single post. Repeat the first
        point to close the path. The result is one ordinary IFC model element.
        """
        return create_railing(self, name, path=path, height=height, post_spacing=post_spacing,
                              infill=infill, material=material, color=color, post_size=post_size,
                              handrail_size=handrail_size, baluster_size=baluster_size,
                              baluster_spacing=baluster_spacing)

    def stair_landing(
        self,
        start: Point,
        end: Point,
        *,
        height: Number,
        thickness: Number,
        name: str | None = None,
        material: str = "Concrete",
        color: str | None = None,
        transparency: Number = 0,
    ) -> ifcopenshell.entity_instance:
        """Create a rectangular stair landing between two opposite corners.

        ``height`` is the coordinate of the landing's top surface measured
        above this storey's elevation.  The slab extends downward by
        ``thickness``. ``material`` controls its drawing style; ``color`` and
        ``transparency`` affect only its 3D body.
        """
        start_x, start_y = _point(start, "start")
        end_x, end_y = _point(end, "end")
        height = _number(height, "height")
        thickness = _number(thickness, "thickness")
        material_name = _name(material, "material")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")
        min_x, max_x = sorted((start_x, end_x))
        min_y, max_y = sorted((start_y, end_y))
        width = max_x - min_x
        depth = max_y - min_y
        if width == 0 or depth == 0:
            raise ValueError("landing corners must define a rectangle")
        surface_style = self.house._surface_style(
            "stair",
            color=color,
            transparency=transparency,
        )

        self._landing_count += 1
        landing_name = (
            _name(name, "name")
            if name is not None
            else f"Stair Landing {self._landing_count}"
        )
        model = self.house.model
        landing = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcSlab",
            name=landing_name,
            predefined_type="LANDING",
        )
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[landing],
            relating_structure=self.element,
        )
        placement = np.eye(4)
        placement[0, 3] = min_x
        placement[1, 3] = min_y
        placement[2, 3] = self.elevation + height - thickness
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=landing,
            matrix=placement,
            is_si=True,
        )
        body = ifcopenshell.api.geometry.add_slab_representation(
            model,
            context=self.house._body_context,
            depth=thickness,
            polyline=[
                (0.0, 0.0),
                (width, 0.0),
                (width, depth),
                (0.0, depth),
            ],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=landing,
            representation=body,
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body,
                styles=[surface_style],
            )
        ifc_material = self.house._materials.get(material_name)
        if ifc_material is None:
            ifc_material = ifcopenshell.api.material.add_material(model, name=material_name)
            self.house._materials[material_name] = ifc_material
        ifcopenshell.api.material.assign_material(
            model, products=[landing], type="IfcMaterial", material=ifc_material,
        )
        return landing

    def stair(
        self,
        start: Point,
        end: Point,
        *,
        width: Number,
        height: Number,
        risers: int,
        start_height: Number = 0,
        slab_height: Number | None = None,
        construction: Literal["monolithic", "timber"] = "monolithic",
        underside: Literal["solid", "sloped"] = "solid",
        waist_thickness: Number = 0.15,
        tread_thickness: Number = 0.04,
        stringer_thickness: Number = 0.05,
        stringer_height: Number = 0.30,
        stringer_position: Literal["side", "under", "none"] = "side",
        stringer_inset: Number = 0.10,
        name: str | None = None,
        color: str | None = None,
        transparency: Number = 0,
    ) -> Stair:
        """Create a semantic straight stair rising from ``start`` to ``end``.

        The points define the centre line of the horizontal run, with ``start``
        at the bottom and ``end`` at the upper landing edge.  ``start_height``
        is measured above this storey's elevation and defaults to zero.
        ``slab_height`` sets the lower clipping elevation of the timber side
        stringers, also relative to the storey; it defaults to ``start_height``
        and may be lowered so the stringers overlap a landing beneath the
        flight.  The stair is centred on its plan line.  Its tread count is one
        less than ``risers``; riser height and tread length are calculated from
        the total rise ``height`` and horizontal run.  The returned stair
        exposes its calculated ``end_height`` for chaining another flight.
        ``color`` and ``transparency`` affect only its 3D flight body.  The
        default ``"monolithic"`` construction creates the original stepped
        mass.  Set
        ``construction`` to ``"timber"`` for individual open-riser treads
        spanning between two inclined side stringers.  ``tread_thickness``,
        ``stringer_thickness``, and ``stringer_height`` configure that timber
        assembly.  For a monolithic stair, set ``underside`` to ``"sloped"``
        to leave the space beneath the flight open; ``waist_thickness`` is the
        perpendicular structural thickness between the stair pitch line and
        its planar underside.

        ``stringer_position="under"`` instead creates full-width treads over
        two beams and triangular timber seats. ``stringer_inset`` is measured
        from each tread end to the beam centreline; ``stringer_height`` is then
        the beam depth perpendicular to its slope. The beam tops pass through
        the treads' underside back corners. Beam heels/seats are clipped at
        ``slab_height``; their final bearing/connection detail is not designed
        by this geometric representation.
        ``stringer_position="none"`` creates only the full-width timber
        treads, for a separately modelled steel support frame.
        """
        start_x, start_y = _point(start, "start")
        end_x, end_y = _point(end, "end")
        width = _number(width, "width")
        height = _number(height, "height")
        start_height = _number(start_height, "start_height")
        slab_height = (
            start_height
            if slab_height is None
            else _number(slab_height, "slab_height")
        )
        if slab_height > start_height:
            raise ValueError("slab_height must not be above start_height")
        if not isinstance(construction, str):
            raise TypeError("construction must be 'monolithic' or 'timber'")
        if construction not in {"monolithic", "timber"}:
            raise ValueError("construction must be 'monolithic' or 'timber'")
        if not isinstance(underside, str):
            raise TypeError("underside must be 'solid' or 'sloped'")
        if underside not in {"solid", "sloped"}:
            raise ValueError("underside must be 'solid' or 'sloped'")
        waist_thickness = _number(waist_thickness, "waist_thickness")
        tread_thickness = _number(tread_thickness, "tread_thickness")
        stringer_thickness = _number(stringer_thickness, "stringer_thickness")
        stringer_height = _number(stringer_height, "stringer_height")
        stringer_inset = _number(stringer_inset, "stringer_inset")
        if stringer_position not in {"side", "under", "none"}:
            raise ValueError("stringer_position must be 'side', 'under' or 'none'")
        if width <= 0:
            raise ValueError("width must be greater than zero")
        if height <= 0:
            raise ValueError("height must be greater than zero")
        if construction == "monolithic" and waist_thickness <= 0:
            raise ValueError("waist_thickness must be greater than zero")
        if isinstance(risers, bool) or not isinstance(risers, int):
            raise TypeError("risers must be an integer")
        if risers < 2:
            raise ValueError("risers must be at least 2")

        delta_x = end_x - start_x
        delta_y = end_y - start_y
        length = hypot(delta_x, delta_y)
        if length == 0:
            raise ValueError("stair start and end must be different points")
        treads = risers - 1
        riser_height = height / risers
        tread_length = length / treads
        stepped_rise = treads * riser_height
        pitch_cosine = length / hypot(length, stepped_rise)
        underside_vertical_offset = waist_thickness / pitch_cosine
        if (
            construction == "monolithic"
            and underside == "sloped"
            and underside_vertical_offset >= stepped_rise
        ):
            raise ValueError("waist_thickness is too large for the stair flight")
        if construction == "timber":
            if tread_thickness <= 0 or tread_thickness >= riser_height:
                raise ValueError(
                    "tread_thickness must be greater than zero and smaller "
                    "than the riser height"
                )
            if stringer_thickness <= 0 or 2 * stringer_thickness >= width:
                raise ValueError(
                    "stringer_thickness must leave positive space between "
                    "the two stringers"
                )
            if stringer_height <= 0:
                raise ValueError("stringer_height must be greater than zero")
            if stringer_position == "under" and not (
                stringer_thickness / 2 <= stringer_inset < (width-stringer_thickness)/2
            ):
                raise ValueError("stringer_inset must keep both under-beams inside the tread and separate")
        surface_style = self.house._surface_style(
            "stair",
            color=color,
            transparency=transparency,
        )

        self._stair_count += 1
        stair_name = (
            _name(name, "name")
            if name is not None
            else f"Stair {self._stair_count}"
        )
        print(
            f"{stair_name} step height: {riser_height:.3f} m "
            f"({riser_height * 100:.2f} cm)"
        )
        model = self.house.model
        stair_element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcStair",
            name=stair_name,
            predefined_type="STRAIGHT_RUN_STAIR",
        )
        flight = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcStairFlight",
            name=f"{stair_name} Flight",
            predefined_type="STRAIGHT",
        )
        flight.NumberOfRisers = risers
        flight.NumberOfTreads = treads
        flight.RiserHeight = riser_height
        flight.TreadLength = tread_length

        angle = atan2(delta_y, delta_x)
        placement = np.eye(4)
        placement[0, 0] = cos(angle)
        placement[0, 1] = -sin(angle)
        placement[1, 0] = sin(angle)
        placement[1, 1] = cos(angle)
        placement[0, 3] = start_x
        placement[1, 3] = start_y
        placement[2, 3] = self.elevation + start_height
        stair = Stair(
            stair_element,
            self,
            flight=flight,
            start=(start_x, start_y),
            end=(end_x, end_y),
            length=length,
            width=width,
            height=height,
            start_height=start_height,
            slab_height=slab_height,
            risers=risers,
            treads=treads,
            riser_height=riser_height,
            tread_length=tread_length,
            construction=construction,
            underside=(underside if construction == "monolithic" else "open"),
            waist_thickness=(
                waist_thickness
                if construction == "monolithic" and underside == "sloped"
                else None
            ),
            tread_thickness=(
                tread_thickness if construction == "timber" else None
            ),
            stringer_thickness=(
                stringer_thickness if construction == "timber" else None
            ),
            stringer_height=(
                stringer_height if construction == "timber" else None
            ),
            stringer_position=stringer_position,
            stringer_inset=stringer_inset,
            placement=placement,
        )
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[stair],
            relating_structure=self.element,
        )
        ifcopenshell.api.aggregate.assign_object(
            model,
            products=[flight],
            relating_object=stair,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=stair,
            matrix=placement,
            is_si=True,
        )
        ifcopenshell.api.geometry.edit_object_placement(
            model,
            product=flight,
            matrix=placement,
            is_si=True,
        )

        half_width = width / 2
        if construction == "monolithic":
            # Build one closed stepped solid.  A sloped underside is parallel
            # to the stair pitch line and clipped at the flight's starting
            # elevation, leaving a short solid bearing at the bottom.  The
            # final riser is separate because the upper floor is the landing.
            profile: list[tuple[float, float]] = [(0.0, 0.0)]
            if underside == "sloped":
                underside_end_z = stepped_rise - underside_vertical_offset
                underside_start_x = (
                    underside_vertical_offset * length / stepped_rise
                )
                profile.extend(
                    [
                        (underside_start_x, 0.0),
                        (length, underside_end_z),
                    ]
                )
            else:
                profile.append((length, 0.0))
            profile.append((length, stepped_rise))
            for tread in range(treads, 0, -1):
                x = (tread - 1) * tread_length
                profile.append((x, tread * riser_height))
                if tread > 1:
                    profile.append((x, (tread - 1) * riser_height))

            vertices = [
                (x, -half_width, z)
                for x, z in profile
            ] + [
                (x, half_width, z)
                for x, z in profile
            ]
            profile_size = len(profile)
            faces: list[tuple[int, ...]] = [
                tuple(reversed(range(profile_size))),
                tuple(range(profile_size, 2 * profile_size)),
            ]
            for index in range(profile_size):
                next_index = (index + 1) % profile_size
                faces.append(
                    (
                        index,
                        next_index,
                        next_index + profile_size,
                        index + profile_size,
                    )
                )
            final_riser_depth = min(tread_length * 0.025, 0.005)
            final_riser_x = length - final_riser_depth
            final_riser_z = treads * riser_height
            final_riser_vertices = [
                (final_riser_x, -half_width, final_riser_z),
                (length, -half_width, final_riser_z),
                (length, half_width, final_riser_z),
                (final_riser_x, half_width, final_riser_z),
                (final_riser_x, -half_width, height),
                (length, -half_width, height),
                (length, half_width, height),
                (final_riser_x, half_width, height),
            ]
            final_riser_start = len(vertices)
            vertices.extend(final_riser_vertices)
            faces.extend(
                [
                    tuple(final_riser_start + index for index in (1, 2, 3, 0)),
                    tuple(final_riser_start + index for index in (7, 6, 5, 4)),
                    tuple(final_riser_start + index for index in (4, 5, 1, 0)),
                    tuple(final_riser_start + index for index in (5, 6, 2, 1)),
                    tuple(final_riser_start + index for index in (6, 7, 3, 2)),
                    tuple(final_riser_start + index for index in (7, 4, 0, 3)),
                ]
            )
        else:
            # One mesh item may contain disconnected closed shells.  Use one
            # shell for every tread and one for each inclined side stringer.
            vertices = []
            faces = []

            def append_extruded_profile(
                profile: list[tuple[float, float]],
                y_min: float,
                y_max: float,
            ) -> None:
                start_index = len(vertices)
                profile_size = len(profile)
                vertices.extend((x, y_min, z) for x, z in profile)
                vertices.extend((x, y_max, z) for x, z in profile)
                faces.append(
                    tuple(
                        start_index + index
                        for index in reversed(range(profile_size))
                    )
                )
                faces.append(
                    tuple(
                        start_index + profile_size + index
                        for index in range(profile_size)
                    )
                )
                for index in range(profile_size):
                    next_index = (index + 1) % profile_size
                    faces.append(
                        (
                            start_index + index,
                            start_index + next_index,
                            start_index + profile_size + next_index,
                            start_index + profile_size + index,
                        )
                    )

            tread_y_min = -half_width + (stringer_thickness if stringer_position == "side" else 0)
            tread_y_max = half_width - (stringer_thickness if stringer_position == "side" else 0)
            for tread in range(treads):
                tread_x_min = tread * tread_length
                tread_x_max = (tread + 1) * tread_length
                tread_top = (tread + 1) * riser_height
                append_extruded_profile(
                    [
                        (tread_x_min, tread_top - tread_thickness),
                        (tread_x_max, tread_top - tread_thickness),
                        (tread_x_max, tread_top),
                        (tread_x_min, tread_top),
                    ],
                    tread_y_min,
                    tread_y_max,
                )

            if stringer_position == "under":
                slab_cut_z = slab_height - start_height
                slope = riser_height / tread_length
                vertical_depth = stringer_height / pitch_cosine

                def clip_at_floor(profile):
                    clipped = []
                    for first, last in zip(profile, profile[1:] + profile[:1]):
                        if first[1] >= slab_cut_z:
                            clipped.append(first)
                        if (first[1] < slab_cut_z) != (last[1] < slab_cut_z):
                            fraction = (slab_cut_z-first[1])/(last[1]-first[1])
                            clipped.append((first[0]+fraction*(last[0]-first[0]), slab_cut_z))
                    return clipped

                profile = clip_at_floor([
                    (0., -tread_thickness-vertical_depth),
                    (length, stepped_rise-tread_thickness-vertical_depth),
                    (length, stepped_rise-tread_thickness),
                    (0., -tread_thickness),
                ])
                for centre in (-half_width+stringer_inset, half_width-stringer_inset):
                    y0, y1 = centre-stringer_thickness/2, centre+stringer_thickness/2
                    append_extruded_profile(profile, y0, y1)
                    for tread in range(treads):
                        x0, x1 = tread*tread_length, (tread+1)*tread_length
                        z_top = (tread+1)*riser_height-tread_thickness
                        seat = clip_at_floor([
                            (x0, slope*x0-tread_thickness),
                            (x1, z_top), (x0, z_top),
                        ])
                        if len(seat) >= 3:
                            append_extruded_profile(seat, y0, y1)

            # The straight top edge passes through every tread's inner back
            # corner and reaches the upper landing.  The nominal lower edge
            # is parallel; its lower end is clipped or extended to
            # slab_height so an upper flight overlaps the landing beneath it.
            stringer_top_start = riser_height
            stringer_top_end = height
            stringer_bottom_start = stringer_top_start - stringer_height
            stringer_bottom_end = stringer_top_end - stringer_height
            slab_cut_z = slab_height - start_height
            if slab_cut_z < stringer_bottom_start:
                # Extend the lower end to the requested landing elevation.
                # The underside remains one clean, straight edge and tapers
                # back to the configured stringer height at the upper end.
                stringer_profile = [
                    (0.0, slab_cut_z),
                    (length, stringer_bottom_end),
                    (length, stringer_top_end),
                    (0.0, stringer_top_start),
                ]
            elif stringer_bottom_end <= slab_cut_z:
                stringer_profile = [
                    (0.0, slab_cut_z),
                    (length, slab_cut_z),
                    (length, stringer_top_end),
                    (0.0, stringer_top_start),
                ]
            elif stringer_bottom_start < slab_cut_z:
                bottom_cut_x = (
                    (slab_cut_z - stringer_bottom_start)
                    * length
                    / stepped_rise
                )
                stringer_profile = [
                    (0.0, slab_cut_z),
                    (bottom_cut_x, slab_cut_z),
                    (length, stringer_bottom_end),
                    (length, stringer_top_end),
                    (0.0, stringer_top_start),
                ]
            else:
                stringer_profile = [
                    (0.0, stringer_bottom_start),
                    (length, stringer_bottom_end),
                    (length, stringer_top_end),
                    (0.0, stringer_top_start),
                ]
            if stringer_position == "side":
                append_extruded_profile(
                    stringer_profile,
                    -half_width,
                    -half_width + stringer_thickness,
                )
                append_extruded_profile(
                    stringer_profile,
                    half_width - stringer_thickness,
                    half_width,
                )
        body = ifcopenshell.api.geometry.add_mesh_representation(
            model,
            context=self.house._body_context,
            vertices=[vertices],
            faces=[faces],
        )
        ifcopenshell.api.geometry.assign_representation(
            model,
            product=flight,
            representation=body,
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                model,
                shape_representation=body,
                styles=[surface_style],
            )
        if construction == "timber":
            wood = self.house._materials.get("Wood")
            if wood is None:
                wood = ifcopenshell.api.material.add_material(
                    model,
                    name="Wood",
                    category="wood",
                )
                self.house._materials["Wood"] = wood
            ifcopenshell.api.material.assign_material(
                model,
                products=[flight],
                type="IfcMaterial",
                material=wood,
            )

        pset = ifcopenshell.api.pset.add_pset(
            model,
            product=flight,
            name="Pset_StairFlightCommon",
        )
        pset_properties = {
            "NumberOfRiser": risers,
            "NumberOfTreads": treads,
            "RiserHeight": riser_height,
            "TreadLength": tread_length,
        }
        if construction == "monolithic" and underside == "sloped":
            pset_properties["WaistThickness"] = waist_thickness
        if construction == "timber":
            pset_properties.update(TreadThickness=tread_thickness,
                StringerThickness=stringer_thickness, StringerHeight=stringer_height,
                StringerPosition=stringer_position, StringerInset=stringer_inset)
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=pset,
            properties=pset_properties,
        )
        return stair

    def custom_stair(
        self,
        step_polygons: Sequence[Sequence[Point]],
        *,
        height: Number,
        start_height: Number = 0,
        tread_thickness: Number = 0.04,
        name: str | None = None,
        color: str | None = None,
        transparency: Number = 0,
    ) -> CustomStair:
        """Create an open stair from explicitly shaped tread polygons.

        ``step_polygons`` contains one XY polygon of at least four points per tread. Points
        follow the polygon perimeter clockwise or counter-clockwise, and the
        polygons are ordered from bottom to top.  The treads are distributed
        evenly through ``height``: with N polygons and a final rise to the
        upper landing, their top surfaces are at 1/(N+1), 2/(N+1), ...,
        N/(N+1) of the total rise above ``start_height``.  Reverse
        ``step_polygons`` before calling this method when the geometric first
        tread should be the highest.  Each polygon becomes a separate
        horizontal wooden board of ``tread_thickness``.  No riser boards or
        side stringers are generated.
        """
        if isinstance(step_polygons, (str, bytes)):
            raise TypeError("step_polygons must be a sequence of polygons")
        try:
            supplied_polygons = list(step_polygons)
        except TypeError as error:
            raise TypeError(
                "step_polygons must be a sequence of polygons"
            ) from error
        if not supplied_polygons:
            raise ValueError("step_polygons must contain at least one step")

        polygons: list[tuple[tuple[float, float], ...]] = []
        for polygon_index, supplied_polygon in enumerate(
            supplied_polygons,
            start=1,
        ):
            if isinstance(supplied_polygon, (str, bytes)):
                raise TypeError(
                    f"step polygon {polygon_index} must contain at least four points"
                )
            try:
                supplied_points = list(supplied_polygon)
            except TypeError as error:
                raise TypeError(
                    f"step polygon {polygon_index} must contain at least four points"
                ) from error
            if len(supplied_points) < 4:
                raise ValueError(
                    f"step polygon {polygon_index} must contain at least four points"
                )
            points = tuple(
                _point(point, f"step polygon {polygon_index} point {point_index}")
                for point_index, point in enumerate(supplied_points, start=1)
            )
            if len(set(points)) != len(points):
                raise ValueError(
                    f"step polygon {polygon_index} must contain distinct points"
                )
            twice_area = sum(
                point[0] * next_point[1] - next_point[0] * point[1]
                for point, next_point in zip(
                    points,
                    (*points[1:], points[0]),
                )
            )
            if abs(twice_area) <= 1e-9:
                raise ValueError(
                    f"step polygon {polygon_index} must enclose a non-zero area"
                )
            # Normalise top-face winding for predictable closed mesh shells.
            if twice_area < 0:
                points = tuple(reversed(points))
            polygons.append(points)

        height = _number(height, "height")
        start_height = _number(start_height, "start_height")
        tread_thickness = _number(tread_thickness, "tread_thickness")
        if height <= 0:
            raise ValueError("height must be greater than zero")
        step_height = height / (len(polygons) + 1)
        if tread_thickness <= 0 or tread_thickness >= step_height:
            raise ValueError(
                "tread_thickness must be greater than zero and smaller "
                "than the step height"
            )
        surface_style = self.house._surface_style(
            "stair",
            color=color,
            transparency=transparency,
        )

        self._stair_count += 1
        stair_name = (
            _name(name, "name")
            if name is not None
            else f"Custom Stair {self._stair_count}"
        )
        print(
            f"{stair_name} step height: {step_height:.3f} m "
            f"({step_height * 100:.2f} cm)"
        )
        model = self.house.model
        stair_element = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcStair",
            name=stair_name,
            predefined_type="USERDEFINED",
        )
        stair_element.ObjectType = "CUSTOM_STAIR"
        flight = ifcopenshell.api.root.create_entity(
            model,
            ifc_class="IfcStairFlight",
            name=f"{stair_name} Flight",
            predefined_type="USERDEFINED",
        )
        flight.ObjectType = "FREEFORM_TREADS"
        flight.NumberOfRisers = len(polygons)
        flight.NumberOfTreads = len(polygons)
        flight.RiserHeight = step_height

        placement = np.eye(4)
        placement[2, 3] = self.elevation + start_height
        ifcopenshell.api.spatial.assign_container(
            model,
            products=[stair_element],
            relating_structure=self.element,
        )
        ifcopenshell.api.aggregate.assign_object(
            model,
            products=[flight],
            relating_object=stair_element,
        )
        for product in (stair_element, flight):
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=product,
                matrix=placement,
                is_si=True,
            )

        wood = self.house._materials.get("Wood")
        if wood is None:
            wood = ifcopenshell.api.material.add_material(
                model,
                name="Wood",
                category="wood",
            )
            self.house._materials["Wood"] = wood
        ifcopenshell.api.material.assign_material(
            model,
            products=[flight],
            type="IfcMaterial",
            material=wood,
        )

        tread_elements: list[ifcopenshell.entity_instance] = []
        for step_index, polygon in enumerate(polygons, start=1):
            tread = ifcopenshell.api.root.create_entity(
                model,
                ifc_class="IfcBuildingElementPart",
                name=f"{stair_name} Tread {step_index}",
                predefined_type="USERDEFINED",
            )
            tread.ObjectType = "STAIR_TREAD"
            vertices = [
                *((x, y, 0.0) for x, y in polygon),
                *((x, y, tread_thickness) for x, y in polygon),
            ]
            polygon_size = len(polygon)
            faces = [
                tuple(reversed(range(polygon_size))),
                tuple(
                    polygon_size + index
                    for index in range(polygon_size)
                ),
            ]
            for point_index in range(polygon_size):
                next_index = (point_index + 1) % polygon_size
                faces.append(
                    (
                        point_index,
                        next_index,
                        polygon_size + next_index,
                        polygon_size + point_index,
                    )
                )
            body = ifcopenshell.api.geometry.add_mesh_representation(
                model,
                context=self.house._body_context,
                vertices=[vertices],
                faces=[faces],
            )
            ifcopenshell.api.geometry.assign_representation(
                model,
                product=tread,
                representation=body,
            )
            if surface_style is not None:
                ifcopenshell.api.style.assign_representation_styles(
                    model,
                    shape_representation=body,
                    styles=[surface_style],
                )
            ifcopenshell.api.material.assign_material(
                model,
                products=[tread],
                type="IfcMaterial",
                material=wood,
            )
            tread_elements.append(tread)

        ifcopenshell.api.aggregate.assign_object(
            model,
            products=tread_elements,
            relating_object=flight,
        )
        for step_index, tread in enumerate(tread_elements, start=1):
            tread_placement = placement.copy()
            tread_placement[2, 3] += (
                step_index * step_height - tread_thickness
            )
            ifcopenshell.api.geometry.edit_object_placement(
                model,
                product=tread,
                matrix=tread_placement,
                is_si=True,
            )

        stair = CustomStair(
            stair_element,
            self,
            flight=flight,
            tread_elements=tuple(tread_elements),
            step_polygons=tuple(polygons),
            height=height,
            start_height=start_height,
            step_height=step_height,
            tread_thickness=tread_thickness,
            placement=placement,
        )
        pset = ifcopenshell.api.pset.add_pset(
            model,
            product=flight,
            name="Pset_StairFlightCommon",
        )
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=pset,
            properties={
                "NumberOfRiser": len(polygons),
                "NumberOfTreads": len(polygons),
                "RiserHeight": step_height,
            },
        )
        return stair

    def wall(
        self,
        start: Point,
        end: Point,
        *,
        thickness: Number | None = None,
        height: Number,
        start_height: Number = 0,
        wall_type: ifcopenshell.entity_instance | None = None,
        cuts: Sequence[WallCut] | None = None,
        color: str | None = None,
        transparency: Number = 0,
    ) -> Wall:
        """Create a straight wall whose axis runs from ``start`` to ``end``.

        Points, thickness and height are in metres.  ``start_height`` is the
        wall bottom relative to this storey's elevation and may be negative;
        ``height`` is its vertical extent.  Supply either a direct thickness
        or a reusable ``wall_type`` created by :meth:`House.wall_type`.
        Direct-thickness
        walls are centred on their axis; layered walls use their type's
        optional ``"axis"`` marker.
        Each item in ``cuts`` contains three world-coordinate points defining
        an infinite clipping plane.  Point order does not matter: the side
        containing the original wall centre is retained and the opposite
        half-space is removed.  Multiple planes are applied cumulatively.
        ``color`` and ``transparency`` affect only the 3D body.
        """
        start_x, start_y = _point(start, "start")
        end_x, end_y = _point(end, "end")
        if thickness is None and wall_type is None:
            raise ValueError("either thickness or wall_type must be supplied")
        if thickness is not None and wall_type is not None:
            raise ValueError("thickness and wall_type must not both be supplied")
        body_offset: float
        usage_offset: float
        if wall_type is not None:
            is_wall_type = isinstance(
                wall_type, ifcopenshell.entity_instance
            ) and wall_type.is_a("IfcWallType")
            if not is_wall_type:
                raise TypeError("wall_type must be an IfcWallType")
            if wall_type.file is not self.house.model:
                raise ValueError("wall_type must belong to this house")
            layer_set = ifcopenshell.util.element.get_material(wall_type)
            if not layer_set or not layer_set.is_a("IfcMaterialLayerSet"):
                raise ValueError("wall_type must have an IfcMaterialLayerSet")
            thickness = sum(layer.LayerThickness for layer in layer_set.MaterialLayers)
            body_offset, usage_offset = self.house._wall_type_layouts.get(
                wall_type.id(), (-thickness / 2, thickness / 2)
            )
        else:
            thickness = _number(thickness, "thickness")
            body_offset = -thickness / 2
            usage_offset = thickness / 2
        height = _number(height, "height")
        start_height = _number(start_height, "start_height")
        if thickness <= 0:
            raise ValueError("thickness must be greater than zero")
        if height <= 0:
            raise ValueError("height must be greater than zero")
        transparency = _number(transparency, "transparency")
        if not 0 <= transparency <= 1:
            raise ValueError("transparency must be between 0 and 1")

        if color is None and transparency == 0 and wall_type is not None:
            surface_style = self.house._wall_type_styles.get(wall_type.id())
        else:
            surface_style = self.house._surface_style(
                "wall",
                color=color,
                transparency=transparency,
            )

        delta_x = end_x - start_x
        delta_y = end_y - start_y
        length = hypot(delta_x, delta_y)
        if length == 0:
            raise ValueError("wall start and end must be different points")

        angle = atan2(delta_y, delta_x)
        placement = np.eye(4)
        placement[0, 0] = cos(angle)
        placement[0, 1] = -sin(angle)
        placement[1, 0] = sin(angle)
        placement[1, 1] = cos(angle)
        placement[0, 3] = start_x
        placement[1, 3] = start_y
        placement[2, 3] = self.elevation + start_height

        if cuts is None:
            supplied_cuts: list[WallCut] = []
        else:
            if isinstance(cuts, (str, bytes)):
                raise TypeError("cuts must be a sequence of three-point planes")
            try:
                supplied_cuts = list(cuts)
            except TypeError as error:
                raise TypeError(
                    "cuts must be a sequence of three-point planes"
                ) from error

        normalised_cuts: list[WallCut] = []
        clippings: list[dict[str, tuple[float, float, float]]] = []
        world_to_local = np.linalg.inv(placement)
        wall_centre = np.array(
            (length / 2, body_offset + thickness / 2, height / 2),
            dtype=float,
        )
        for cut_index, supplied_cut in enumerate(supplied_cuts, start=1):
            if isinstance(supplied_cut, (str, bytes)):
                raise TypeError(
                    f"cut {cut_index} must contain exactly three points"
                )
            try:
                supplied_points = list(supplied_cut)
            except TypeError as error:
                raise TypeError(
                    f"cut {cut_index} must contain exactly three points"
                ) from error
            if len(supplied_points) != 3:
                raise TypeError(
                    f"cut {cut_index} must contain exactly three points"
                )
            world_points = tuple(
                _point_3d(point, f"cut {cut_index} point {point_index}")
                for point_index, point in enumerate(supplied_points, start=1)
            )
            local_points = [
                (
                    world_to_local
                    @ np.array((*point, 1.0), dtype=float)
                )[:3]
                for point in world_points
            ]
            normal = np.cross(
                local_points[1] - local_points[0],
                local_points[2] - local_points[0],
            )
            normal_length = float(np.linalg.norm(normal))
            if normal_length <= 1e-9:
                raise ValueError(f"cut {cut_index} points must not be collinear")
            normal /= normal_length
            centre_side = float(
                np.dot(normal, wall_centre - local_points[0])
            )
            if abs(centre_side) <= 1e-9:
                raise ValueError(
                    f"cut {cut_index} passes through the wall centre; "
                    "the retained side is ambiguous"
                )
            # If the normal points at the centre, reverse it.  IfcOpenShell's
            # clipping normal points into removed rather than retained matter.
            if centre_side > 0:
                normal *= -1
            normalised_cuts.append(world_points)
            clippings.append(
                {
                    "location": tuple(float(value) for value in local_points[0]),
                    "normal": tuple(float(value) for value in normal),
                }
            )

        self._wall_count += 1
        wall_element = ifcopenshell.api.root.create_entity(
            self.house.model,
            ifc_class="IfcWall",
            name=f"Wall {self._wall_count}",
        )
        wall = Wall(
            wall_element,
            self,
            start=(start_x, start_y),
            end=(end_x, end_y),
            length=length,
            height=height,
            start_height=start_height,
            thickness=thickness,
            body_offset=body_offset,
            surface_style=surface_style,
            cuts=tuple(normalised_cuts),
        )
        ifcopenshell.api.spatial.assign_container(
            self.house.model, products=[wall], relating_structure=self.element
        )
        if wall_type is not None:
            ifcopenshell.api.type.assign_type(
                self.house.model,
                related_objects=[wall],
                relating_type=wall_type,
            )
            material_relationship = ifcopenshell.api.material.assign_material(
                self.house.model,
                products=[wall],
                type="IfcMaterialLayerSetUsage",
            )
            usage = material_relationship.RelatingMaterial
            ifcopenshell.api.material.edit_layer_usage(
                self.house.model,
                usage=usage,
                attributes={
                    "DirectionSense": "NEGATIVE",
                    "OffsetFromReferenceLine": usage_offset,
                },
            )

        ifcopenshell.api.geometry.edit_object_placement(
            self.house.model,
            product=wall,
            matrix=placement,
            is_si=True,
        )

        body = ifcopenshell.api.geometry.add_wall_representation(
            self.house.model,
            context=self.house._body_context,
            length=length,
            height=height,
            thickness=thickness,
            offset=body_offset,
        )
        if clippings:
            item = body.Items[0]
            clipping_ids: list[int] = []
            for clipping in clippings:
                item = ifcopenshell.api.geometry.clip_solid(
                    self.house.model,
                    item=item,
                    location=clipping["location"],
                    normal=clipping["normal"],
                )
                clipping_ids.append(item.id())
            body.Items = [item]
            body.RepresentationType = "Clipping"
            boolean_pset = ifcopenshell.api.pset.add_pset(
                self.house.model,
                product=wall,
                name="BBIM_Boolean",
            )
            ifcopenshell.api.pset.edit_pset(
                self.house.model,
                pset=boolean_pset,
                properties={"Data": json.dumps(clipping_ids)},
            )
        ifcopenshell.api.geometry.assign_representation(
            self.house.model, product=wall, representation=body
        )
        if surface_style is not None:
            ifcopenshell.api.style.assign_representation_styles(
                self.house.model,
                shape_representation=body,
                styles=[surface_style],
            )

        axis = ifcopenshell.api.geometry.add_axis_representation(
            self.house.model,
            context=self.house._axis_context,
            axis=[(0.0, 0.0), (length, 0.0)],
        )
        ifcopenshell.api.geometry.assign_representation(
            self.house.model, product=wall, representation=axis
        )
        self._walls.append(wall)
        return wall

    def connect_wall(
        self,
        wall_1: ifcopenshell.entity_instance,
        wall_2: ifcopenshell.entity_instance,
        *,
        is_atpath: bool = False,
    ) -> ifcopenshell.entity_instance:
        """Connect two layered walls and regenerate their joined bodies.

        By default, the nearest end of each wall is joined, which produces an
        L-shaped mitre for two equally prioritised layers.  Set ``is_atpath``
        to true when the end of ``wall_1`` should terminate along the path of
        ``wall_2``, such as at a T-junction.
        """
        if wall_1 == wall_2:
            raise ValueError("a wall cannot be connected to itself")
        if not isinstance(is_atpath, bool):
            raise TypeError("is_atpath must be a boolean")

        for wall, argument in ((wall_1, "wall_1"), (wall_2, "wall_2")):
            is_wall = isinstance(
                wall, ifcopenshell.entity_instance
            ) and wall.is_a("IfcWall")
            if not is_wall:
                raise TypeError(f"{argument} must be an IfcWall")
            if wall.file is not self.house.model:
                raise ValueError(f"{argument} must belong to this house")
            container = ifcopenshell.util.element.get_container(
                wall,
                ifc_class="IfcBuildingStorey",
            )
            if container != self.element:
                raise ValueError(f"{argument} must belong to this storey")
            usage = ifcopenshell.util.element.get_material(wall)
            if not usage or not usage.is_a("IfcMaterialLayerSetUsage"):
                raise ValueError(
                    f"{argument} must use an IfcMaterialLayerSetUsage"
                )
            if usage.LayerSetDirection != "AXIS2":
                raise ValueError(
                    "wall connections must be created before assigning "
                    "vertical material layers"
                )

        connection = ifcopenshell.api.geometry.connect_wall(
            self.house.model,
            wall_1,
            wall_2,
            is_atpath=is_atpath,
        )
        if connection is None:
            raise ValueError("wall axes must intersect")

        for wall in (wall_1, wall_2):
            representation = (
                ifcopenshell.api.geometry.regenerate_wall_representation(
                    self.house.model,
                    wall,
                )
            )
            if representation is None:
                raise ValueError("wall body could not be regenerated")
            surface_style = wall.surface_style if isinstance(wall, Wall) else None
            if surface_style is not None:
                ifcopenshell.api.style.assign_representation_styles(
                    self.house.model,
                    shape_representation=representation,
                    styles=[surface_style],
                )
        return connection
