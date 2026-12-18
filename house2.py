"""Alternative house: export with `python3 house2.py`; plans plus `pohledy` for all four exterior views."""

# Dispatch whole-project publication before constructing the IFC. The worker
# invocation receives individual drawing keys, so it constructs the house once.
if __name__ == "__main__":
    import sys as _build_sys
    if _build_sys.argv[1:2] == ["cad"]:
        import subprocess as _cad_subprocess
        from pathlib import Path as _CadPath
        _cad_root = _CadPath(__file__).resolve().parent
        _cad_python = _cad_root / "build/cad-venv/bin/python"
        raise SystemExit(_cad_subprocess.call([
            str(_cad_python) if _cad_python.is_file() else _build_sys.executable,
            str(_cad_root / "cad_publish.py"), *_build_sys.argv[2:]]))
    from project_build import dispatch as _dispatch_project_build
    if _build_sys.argv[1:2] in (["all"], ["--all"], ["reports"]):
        raise SystemExit(_dispatch_project_build(_build_sys.argv[1:]))

from pathlib import Path
from math import floor
import math
import json
import sys
from uuid import UUID

import ifcopenshell.api.pset
import ifcopenshell.api.feature
import ifcopenshell.api.geometry
import ifcopenshell.api.material
import ifcopenshell.api.root
import ifcopenshell.api.spatial
import ifcopenshell.api.style
import ifcopenshell.geom
import ifcopenshell.util.element
import ifcopenshell.util.placement
import ifcopenshell.util.representation
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union

from ifc_utils import CutDefinition, DrawingSheet, House, RailingPath, offset_plane, plane_height_at, window_area
from stair_components import (ellipse_winder_layout, reshape_stair_landing, add_winder_supports,
                              add_steel_stair_frame, add_split_basement_stairs)
from foundations import FoundationHeightMap, step_strip_footings, strip_footing_footprint
from foundation_reinforcement import PLAN_NOTES as FOUNDATION_REINFORCEMENT_NOTES
from materials import resolve_timber_grade
from pdf_utils import PDFFolder
from steel_profiles import add_heb_concrete_infill, heb_profile, heb_section
from cov_design import PIPE_CLEARANCE_BELOW_FOOTING, PIPE_OUTSIDE_DIAMETER
from electrical_schematic import Circuit, add_distribution_board, specify_circuits
from garage_ventilation import (
    GARAGE_EXTRACT_FLOW_M3H, GARAGE_EXTRACT_DIAMETER_M, GARAGE_INLET_FREE_AREA_M2,
    GARAGE_FAN_ALLOWANCE_VA, GARAGE_FAN_OVERRUN_MINUTES, garage_ventilation_check,
)
from lightning_protection import roof_layout, add_roof_plan, add_chimney_detail


HOUSE_WIDTH = 8.74
HOUSE_DEPTH = 8.99
BWT = 0.24
FRONT_WALL_THICKNESS = 0.24
BACK_WALL_THICKNESS = 0.24
UPPER_FRONT_WALL_THICKNESS = 0.24
UPPER_BACK_WALL_THICKNESS = 0.24
UPPER_EXTERIOR_WALL_MATERIAL = "VPC Cihla 240 mm (10-1,8)"
UPPER_EXTERIOR_WALL_COLOR = "#e6f3ff"
INNER_BWT = 0.24
MID_WALL_THICKNESS = 0.30
GARDEN_ROOMS_WALL_THICKNESS = 0.30
GARDEN_ROOMS_WALL_MATERIAL = "Porfix P2-440 PDK 300 mm"
GARDEN_ROOMS_WALL_COLOR = "#ffffff"
GARDEN_PARTITION_THICKNESS = GARDEN_ROOMS_WALL_THICKNESS
DRY_WALL_WIDTH = 0.10
FACADE_INSULATION_THICKNESS = 0.20
EXTERIOR_XPS_INSULATION_THICKNESS = 0.12
FACADE_THICKNESS = 0.01
GARDEN_ROOMS_DEPTH = 3.23  # Clear depth, from the divider's garden face to the back wall's inner face.
GARDEN_ROOMS_WALL_CENTER_Y = (
    HOUSE_DEPTH-BACK_WALL_THICKNESS-GARDEN_ROOMS_DEPTH-GARDEN_ROOMS_WALL_THICKNESS/2
)
GARDEN_ROOMS_WALL_Y = GARDEN_ROOMS_WALL_CENTER_Y-GARDEN_ROOMS_WALL_THICKNESS/2
ROOM_DOOR_OPENING_WIDTH = 1.0
GARDEN_DOOR_CENTER_CLEARANCE = 0.375  # Each construction opening stops this far from the centreline.
THIRD_ROOM_DRYWALL_DOOR_CLEARANCE = 0.05  # Hallway face to the near jamb of the Pokoj 1 opening.
THIRD_ROOM_NARROW_WALL_X = (
    HOUSE_WIDTH/2-GARDEN_DOOR_CENTER_CLEARANCE-ROOM_DOOR_OPENING_WIDTH-THIRD_ROOM_DRYWALL_DOOR_CLEARANCE
)
THIRD_ROOM_NARROW_WIDTH = THIRD_ROOM_NARROW_WALL_X-BWT-DRY_WALL_WIDTH
# Retain the former 240 mm walls' centrelines while changing their thickness.
THIRD_ROOM_REFERENCE_WIDTH = 3.48
THIRD_ROOM_WALL_CENTER_X = BWT+THIRD_ROOM_REFERENCE_WIDTH+MID_WALL_THICKNESS/2
THIRD_ROOM_WALL_X = THIRD_ROOM_WALL_CENTER_X+MID_WALL_THICKNESS/2
THIRD_ROOM_WIDTH = THIRD_ROOM_WALL_X-MID_WALL_THICKNESS-BWT
STAIRWAY_REFERENCE_WIDTH = 2.23
STAIRWAY_WALL_CENTER_X = HOUSE_WIDTH-BWT-STAIRWAY_REFERENCE_WIDTH-MID_WALL_THICKNESS/2.0
STAIRWAY_WALL_X = STAIRWAY_WALL_CENTER_X+MID_WALL_THICKNESS/2
STAIRWAY_WIDTH = HOUSE_WIDTH-BWT-STAIRWAY_WALL_X
BATHROOM_LEFT_X = THIRD_ROOM_WALL_X
BATHROOM_RIGHT_X = STAIRWAY_WALL_X-MID_WALL_THICKNESS
STAIRWAY_OPENING_START_Y = BWT+3.255 + 0.05
HALLWAY_OPENING_LENGTH = GARDEN_ROOMS_WALL_Y-STAIRWAY_OPENING_START_Y
STAIRWAY_OPENING_FRONT_Y = STAIRWAY_OPENING_START_Y
BATHROOM_DEPTH = 1.75  # Clear depth between the street wall and the bathroom face of the SDK.
BATHROOM_PARTITION_Y = FRONT_WALL_THICKNESS+BATHROOM_DEPTH
BATHROOM_TOILET_SIDE_CLEARANCE = .125  # Casing to the hallway partition, with the WC facing east.
BATHROOM_BASIN_SIDE_CLEARANCE = .15
DHW_TANK_SIZE = (0.710, 0.710, 1.670)  # QUANTUM Q7-400-WWM, including insulation.
DHW_TANK_BOTTOM_ABOVE_FLOOR = .03
BATHROOM_HYDROBOX_WALL_GAP = 0.05
HALLWAY_DHW_POCKET_DEPTH = 1.00  # Clear distance between the two SDK wall faces.
HALLWAY_DHW_TANK_STAIRWAY_CLEARANCE = .05
HALLWAY_DHW_TANK_BATHROOM_CLEARANCE = .05
SHOW_HALLWAY_HYDROBOX_SERVICE_SPACE = False  # Hide the planning overlay; retain the clearance issue in TODO.md.
HYDROBOX_SIZE = (.315, .490, .850)  # LG HN091MR NK5: depth X, width along wall Y, height.
HYDROBOX_ROTATION = -90  # Local front (-X) faces the garden (+Y).
HYDROBOX_BOTTOM_ABOVE_FLOOR = 1.36
HALLWAY_HYDROBOX_WALL_LENGTH = .90
HALLWAY_HYDROBOX_WALL_STREET_Y = BATHROOM_PARTITION_Y+DRY_WALL_WIDTH+HALLWAY_DHW_POCKET_DEPTH
HALLWAY_HYDROBOX_WALL_LEFT_X = BATHROOM_RIGHT_X-HALLWAY_HYDROBOX_WALL_LENGTH
RECUPERATION_SIZE = (.796, .492, .759)  # HERU 100 T EC-y2: width, depth, overall height.
RECUPERATION_WALL_CLEARANCE = .05
RECUPERATION_OPENING_CLEARANCE = .15
RECUPERATION_ROOM_ID = "S.05"
RECUPERATION_BOTTOM_ABOVE_FLOOR = .80
RECUPERATION_SERVICE_CLEARANCE = .80
THIRD_ROOM_OPENING_LENGTH = HALLWAY_OPENING_LENGTH  # Room 3 to hallway; independent of the stairway opening.
THIRD_ROOM_OPENING_START_Y = GARDEN_ROOMS_WALL_Y-THIRD_ROOM_OPENING_LENGTH
THIRD_ROOM_STEP_Y = THIRD_ROOM_OPENING_START_Y-DRY_WALL_WIDTH  # Hallway face meets the opening end.
THIRD_ROOM_NARROW_DEPTH = GARDEN_ROOMS_WALL_Y-THIRD_ROOM_STEP_Y
HALLWAY_OPENING_TOP_GAP = 0.25  # Masonry below the underside of the ground-floor ceiling.

UPPER_BATHROOM_WIDTH = 1.0
UPPER_BEARING_WALL_THICKNESS = GARDEN_ROOMS_WALL_THICKNESS
UPPER_STAIRWAY_WALL_THICKNESS = MID_WALL_THICKNESS
UPPER_BEARING_WALL_RAFTER_TOP_CLEARANCE = 0.05  # Perpendicular to the roof slope.
KITCHEN_UNIT_SIZE = (0.64, 0.64, 0.75)
FRIDGE_SIZE = (0.64, 1.0, 1.95)
DINING_TABLE_SIZE = (1.25, 1.7)  # Complete asset footprint, including chairs.
DINING_TABLE_WALL_GAP = 1.0  # Clear distance from the east wall's inner face.
DINING_TABLE_FAN_COIL_CLEARANCE = .45  # Clear from the street FCU front to the chairs.
KITCHEN_WALL_GAP = 0.03  # Same 350 mm centre offset as the old house's 640 mm units.
STOVE_SIZE = (.460, .488, 1.441)  # HAAS+SOHN PISA RLU, casing envelope.
SOFA_SIZE = (2.5, 1.1)
ARMCHAIR_SIZE = (1.1, 1.1)
SEATING_WALL_GAP = 0.10
SEATING_GAP = 0.10
HEAT_PUMP_SIZE = (.950, .330, .834)  # LG HU071MR U44: width, depth, height.
HEAT_PUMP_CENTER = (-1.0, -1.35)  # Acoustic placement: east and streetward of the masonry corner.
HEAT_PUMP_GROUND_CLEARANCE = .10  # Bottom of the casing above the street-east terrain.
ROZVADEC_SIZE = (0.7, 0.3, 0.50)  # Width along X, depth, height.
ROZVADEC_BOTTOM_ABOVE_FLOOR = 1.60
ROZVADEC_WALL_GAP = 0.05
FAN_COIL_FOOT_HEIGHT = .080
FAN_COIL_SIZE = (1.135, .129, .579+FAN_COIL_FOOT_HEIGHT)  # IVAR SL 600 DC; overall height includes feet.
BATHROOM_FAN_COIL_SIZE = (.565, .156, 1.100)  # Reverso BT400; 122 mm casing, 156 mm including towel rails.
BATHROOM_FAN_COIL_BOTTOM_ABOVE_FLOOR = .20  # Wall-mounted; manufacturer's minimum floor clearance.
LIVING_ROOM_FAN_COIL_SIZE = (1.535, .129, .579+FAN_COIL_FOOT_HEIGHT)  # Single SL 1000 DC unit.
GARDEN_FAN_COIL_WALL_GAP = .05
GARDEN_FAN_COIL_GARDEN_WALL_CLEARANCE = .75  # Inside wall face to nearest casing end.
ROOM3_FAN_COIL_WALL_GAP = .05
BASEMENT_FAN_COIL_WALL_GAP = .05
BASEMENT_FAN_COIL_GARDEN_END_CLEARANCE = .05  # Keep the unit beneath the basement upper flight.
HEATING_BUFFER_DIAMETER = .480  # Regulus PS 50 ZC, 51 l, including insulation.
HEATING_BUFFER_HEIGHT = .579
HEATING_BUFFER_WALL_GAP = .020  # Mounting allowance; total projection reserved at 500 mm.
HEATING_BUFFER_DHW_CLEARANCE = .10  # Clear vertical gap above the TUV casing.
HEATING_BUFFER_BOTTOM_ABOVE_FLOOR = (
    DHW_TANK_BOTTOM_ABOVE_FLOOR+DHW_TANK_SIZE[2]+HEATING_BUFFER_DHW_CLEARANCE
)
LIVING_ROOM_FAN_COIL_WALL_GAP = .01
# Bathroom placement references, independent of casing size.
BATHROOM_FAN_COIL_CENTER_WALL_OFFSET = .020+BATHROOM_FAN_COIL_SIZE[1]/2
BATHROOM_FAN_COIL_DOOR_WALL_CLEARANCE = .080  # Manufacturer's minimum clearance at the casing end.

ZAKLADACI_MALTA = 0.02
GROUND_WALL_BASE_COURSE_HEIGHT = ZAKLADACI_MALTA + 0.125
GROUND_WALL_BASE_COURSE_MATERIAL = "Liapor brick"
ground_floor_height = GROUND_WALL_BASE_COURSE_HEIGHT + 2.5+0.2
CEMFLOW_AND_FINISH_THICKNESS = 0.07
GROUND_FLOOR_INSULATION_THICKNESS = 0.06+0.06+0.03
GROUND_FLOOR_THICKNESS = GROUND_FLOOR_INSULATION_THICKNESS+CEMFLOW_AND_FINISH_THICKNESS
PERIMETER_TOP_HEIGHT = -0.21#GROUND_FLOOR_THICKNESS
GROUND_FINISHED_FLOOR_ELEVATION = 418.07  # Metres above sea level.
# Corner terrain elevations above sea level: X=0 east, X=HOUSE_WIDTH west;
# Y=0 street, Y=HOUSE_DEPTH garden.
TERRAIN_STREET_EAST_ELEVATION = 415.8
TERRAIN_STREET_WEST_ELEVATION = 415.3
TERRAIN_GARDEN_EAST_ELEVATION = 416.8
TERRAIN_GARDEN_WEST_ELEVATION = 416.8
WEST_STONE_WALL_DISTANCE = 4.5  # Beyond the garden end, measured from Y=HOUSE_DEPTH.
WEST_STONE_WALL_WIDTH = 0.5
STONE_WALL_SIDE_OVERHANG = 1.0
WEST_STONE_WALL_TOP_ELEVATION = 418.9
WEST_STONE_WALL_TERRAIN_SLOPE_DEGREES = 10.0
WEST_STONE_WALL_TERRAIN_LENGTH = 2.0
WEST_BACKGROUND_WALL_HOUSE_GAP = 0.05
EAST_STONE_WALL_TERRAIN_SLOPE_DEGREES = 10.0
EAST_STONE_WALL_TERRAIN_LENGTH = 2.0
EAST_VIEW_STONE_WALL_OVERHANG = 2.0
EAST_VIEW_STONE_WALL_LEFT_ELEVATION = 418.8
EAST_VIEW_STONE_WALL_RIGHT_ELEVATION = 417.8
STREET_STONE_WALL_DISTANCE = 3.5
STREET_STONE_WALL_WIDTH = 0.5
STREET_STONE_WALL_TOP_ELEVATION = 418.0
STREET_STONE_WALL_TERRAIN_SLOPE_DEGREES = 10.0
STREET_STONE_WALL_TERRAIN_LENGTH = 2.0
GARAGE_RETAINING_WALL_WIDTH = 0.30
GARAGE_RETAINING_WALL_TOP_ELEVATION = 416.0
SHOW_STREET_BACKGROUND_STONE_WALL = True
STREET_BACKGROUND_WALL_HOUSE_GAP = 0.05
STREET_BACKGROUND_WALL_WEST_EXTENT = 1.0
STREET_BACKGROUND_TERRAIN_BELOW_STAIRS = 0.05
CEILING_THICKNESS = 0.21
CEILING_PLASTER_THICKNESS = 0.015  # Allowance below the slab for clear-height dimensions.
BASEMENT_CEILING_PLASTER_ALLOWANCE = 0.015  # Reserved gap; plaster is not modelled.
BASEMENT_CEILING_FINISH_THICKNESS = BASEMENT_CEILING_PLASTER_ALLOWANCE
BASEMENT_STORAGE_VENT_DIAMETER = .125
BASEMENT_STORAGE_VENT_MID_WALL_DISTANCE = .500  # Centre from the room-side face of the shared wall.
BASEMENT_STORAGE_VENT_TOP_CLEARANCE = .250  # Below the finished ceiling, leaving the lintel zone.
BASEMENT_TRANSFER_VENT_DIAMETER = .125
BASEMENT_TRANSFER_RETURN_HEIGHT = .300  # Centre above finished floor.
# Retain the former bathroom-wall reference for the upper-floor fixtures.
CEILING_ROOM3_SPLIT_Y = BWT+3.0
BASEMENT_WALL_HEIGHT = ZAKLADACI_MALTA + 2.35 # 7*25 + 3*20 = 235cm
BASEMENT_WALL_THICKNESS = 0.30
BASEMENT_SLAB_THICKNESS = 0.15
FOUNDATION_FOOTING_WIDTH = 0.74
FOUNDATION_FOOTING_HEIGHT = 0.60
FOUNDATION_STREET_STEP_Y = 1.55-0.08
FOUNDATION_STREET_STEP_DROP = 0.40
GROUNDING_LEAD_LENGTH = 1.0  # Length beyond the outside masonry face/corner.
BASEMENT_WALL_TOP_Z = -CEILING_THICKNESS  # Ground-floor layers start at Z = 0.
BASEMENT_FINISHED_CEILING_Z = BASEMENT_WALL_TOP_Z-BASEMENT_CEILING_FINISH_THICKNESS
BASEMENT_FLOOR_START = BASEMENT_WALL_TOP_Z-BASEMENT_WALL_HEIGHT
BASEMENT_WATERPROOFING_THICKNESS = .005
# Layers above the common waterproofing, bottom to top. The dry-floor element
# is non-load-bearing; the unchanged reinforced-concrete slab carries the floor.
BASEMENT_ROOM_FLOOR_LAYERS = {
    "S.01": (("Polystyrene", .020), ("Floor build-up", .060)),
    "S.02": (("Polystyrene", .020), ("Floor build-up", .060)),
    "S.03": (("Floor build-up", .070),),
    "S.04": (("Polystyrene", .020), ("Floor build-up", .060)),
    "S.05": (("PIR", .080), ("Gypsum fibreboard", .020)),
}
BASEMENT_ROOM_FLOOR_THICKNESSES = {
    room_id: BASEMENT_WATERPROOFING_THICKNESS+sum(thickness for _, thickness in layers)
    for room_id, layers in BASEMENT_ROOM_FLOOR_LAYERS.items()
}
# Default datum for S.04 equipment and external helper scripts. Other rooms
# must use their own level, especially the garage and the S.05 stair landing.
BASEMENT_FLOOR_THICKNESS = BASEMENT_ROOM_FLOOR_THICKNESSES["S.04"]
# Cold-room linings around S.05. The outer 50 mm contains the CW framing;
# the inner 100 mm is continuous behind it. No cold-side vapour barrier.
BASEMENT_LINING_CONTINUOUS_WOOL = .100
BASEMENT_LINING_FRAMED_WOOL = .050
BASEMENT_LINING_BOARD = .0125
BASEMENT_LINING_THICKNESS = (
    BASEMENT_LINING_CONTINUOUS_WOOL+BASEMENT_LINING_FRAMED_WOOL+BASEMENT_LINING_BOARD
)
BASEMENT_LINING_CHIMNEY_CLEARANCE = .030
BASEMENT_FINISHED_FLOOR_HEIGHT = BASEMENT_FLOOR_START+BASEMENT_FLOOR_THICKNESS
BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS = {
    room_id: BASEMENT_FLOOR_START+thickness
    for room_id, thickness in BASEMENT_ROOM_FLOOR_THICKNESSES.items()
}
BASEMENT_TO_GROUND_RISE = GROUND_FLOOR_THICKNESS-BASEMENT_FINISHED_FLOOR_HEIGHT
BASEMENT_STAIR_RISE = GROUND_FLOOR_THICKNESS-BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS["S.05"]
BASEMENT_WATER_METER_SIZE = (.60, .55, .50)
BASEMENT_WATER_METER_WALL_GAP = .05
BASEMENT_WATER_METER_DOOR_CLEARANCE = .10
BASEMENT_OPENING_WIDTH = 1.0
BASEMENT_FRONT_DOOR_GARAGE_WALL_CLEARANCE = 0.7  # From the S.04 face of the garage divider to the opening.
BASEMENT_S01_S02_DIVIDER_CLEARANCE = 1.00
BASEMENT_S02_S05_WEST_CLEARANCE = 0.50
BASEMENT_S01_S03_MIDDLE_CLEARANCE = 1.00
BASEMENT_S04_S05_DIVIDER_CLEARANCE = 1.00
BASEMENT_OPENING_TOP_HEIGHT = BASEMENT_WALL_HEIGHT-0.25  # Below the structural ceiling, excluding plaster.
GARAGE_FRONT_OPENING_SIDE_CLEARANCE = 0.70  # From the inner east wall face.
GARAGE_FRONT_OPENING_WIDTH = 2.275
GARAGE_FRONT_OPENING_TOP_HEIGHT = BASEMENT_OPENING_TOP_HEIGHT
BASEMENT_SLAB_BOTTOM_Z = BASEMENT_FLOOR_START-BASEMENT_SLAB_THICKNESS
PERIMETER_BOTTOM_Z = BASEMENT_SLAB_BOTTOM_Z  # Top of the foundation footings.
FOUNDATION_FOOTING_BOTTOM_Z = BASEMENT_SLAB_BOTTOM_Z-FOUNDATION_FOOTING_HEIGHT
SECTION_SOIL_EXTENT = 2.0  # Visible ground beyond each exterior basement wall.
SECTION_SOIL_DEPTH = 0.4  # Visible soil below the footings.
SECTION_GRAVEL_BOTTOM_WIDTH = 0.3
SECTION_GRAVEL_SLOPE = 0.5  # Horizontal widening per metre of height; drawing geometry.
CEILING_BEAM_BEARING = 0.125  # Minimum at each end, before rounding the beam length up.
CEILING_BEAM_LENGTH_STEP = 0.25
CEILING_LAYOUT_TOLERANCE = 0.07  # Total width mismatch, not the gap at each side.
CEILING_STRIP_WIDTHS = {"beam": 0.16, "wide": 0.455, "narrow": 0.33, "space": 0.005}
# Shared garden-side beam grid for the basement and ground-floor ceilings.
CEILING_BEAM_SPACING_OUTSIDE_OFFSETS = (1.0, 1.5)  # Alternate beyond the exterior wall faces.
UPPER_FLOOR_THICKNESS = 0.03+CEMFLOW_AND_FINISH_THICKNESS
UPPER_MASONRY_COURSE_HEIGHT = 0.125
UPPER_FLOOR_START = ground_floor_height+CEILING_THICKNESS
UPPER_FINISHED_FLOOR_HEIGHT = UPPER_FLOOR_START+UPPER_FLOOR_THICKNESS
UPPER_RING_BEAM_HEIGHT = 0.33
UPPER_SIDE_RING_BEAM_OVERHANG = 0.04  # Each side of the east/west masonry.
UPPER_SIDE_RING_BEAM_WIDTH = BWT+2*UPPER_SIDE_RING_BEAM_OVERHANG
UPPER_SIDE_RING_BEAM_BAR_DIAMETER = 0.020  # Four corner bars, two per side face.
UPPER_SIDE_RING_BEAM_STIRRUP_SPACING = 0.15
ROOF_BOARDING_THICKNESS = 0.024
UNDERLAY_THICKNESS = 0.00045  # SOLITEX MENTO 3000, manufacturer thickness.
ROOF_REFERENCE_KNEE_WALL_HEIGHT = ZAKLADACI_MALTA+1.125+UPPER_RING_BEAM_HEIGHT
ROOF_REFERENCE_PURLIN_TOP_HEIGHT = 3.75
WALL_PLATE_SIZE = (0.16, 0.12)
WALL_PLATE_OVERHANG = 0.2
PURLIN_SIZE = (0.18, 0.26)
ROOF_TIMBER_MATERIAL = resolve_timber_grade("c22").name
PURLIN_WALL_DISTANCE = 2.95
PURLIN_X_POSITIONS = (
	BWT+PURLIN_WALL_DISTANCE-PURLIN_SIZE[0]/2.0,
	HOUSE_WIDTH-BWT-PURLIN_WALL_DISTANCE+PURLIN_SIZE[0]/2.0
)
ROOF_REFERENCE_SLOPE = (
    (ROOF_REFERENCE_PURLIN_TOP_HEIGHT-ROOF_REFERENCE_KNEE_WALL_HEIGHT-WALL_PLATE_SIZE[1])
    /(PURLIN_X_POSITIONS[0]-PURLIN_SIZE[0]/2-(BWT/2-WALL_PLATE_SIZE[0]/2))
)
# Preserve the existing tile planes, ridge and eaves when replacing the
# former 15mm MDF +1mm underlay with timber boarding +MENTO 3000.
ROOF_SUPPORT_VERTICAL_ADJUSTMENT = (
    -(ROOF_BOARDING_THICKNESS+UNDERLAY_THICKNESS-.015-.001)
    *math.sqrt(1+ROOF_REFERENCE_SLOPE*ROOF_REFERENCE_SLOPE)
)
NADEZDIVKA = ROOF_REFERENCE_KNEE_WALL_HEIGHT+ROOF_SUPPORT_VERTICAL_ADJUSTMENT
WALL_PLATE_Z = UPPER_FLOOR_START+NADEZDIVKA+WALL_PLATE_SIZE[1]/2
PURLIN_CENTER_HEIGHT = ROOF_REFERENCE_PURLIN_TOP_HEIGHT+ROOF_SUPPORT_VERTICAL_ADJUSTMENT
PURLIN_Z = UPPER_FLOOR_START+PURLIN_CENTER_HEIGHT-PURLIN_SIZE[1]/2
PURLIN_SUPPORT_SIZE = (0.16, 0.16)
PURLIN_SUPPORT_GIRDER_HEB = 160
STAIRWAY_EDGE_HEB = 160
PURLIN_SUPPORT_GIRDER_BEARING = 0.10
# Centre the remaining posts between the facing masonry surfaces.
PURLIN_BEARING_WALL_Y = GARDEN_ROOMS_WALL_Y+GARDEN_ROOMS_WALL_THICKNESS/2
PURLIN_SUPPORT_STREET_Y = BWT+2.5
PURLIN_SUPPORT_Y_POSITIONS = tuple((PURLIN_SUPPORT_STREET_Y,) for _ in PURLIN_X_POSITIONS)
UPPER_TECHNICAL_CROSS_Y = (
    min(PURLIN_SUPPORT_Y_POSITIONS[-1])-PURLIN_SUPPORT_SIZE[1]/2
    +DRY_WALL_WIDTH/2
)
PURLIN_SADDLE_LENGTH = 1.50
PURLIN_SADDLE_SIZE = PURLIN_SIZE
PURLIN_CONNECTION_GARDEN_Y = BWT+2.52+3  # Retain the transverse connector after removing its old posts.
PURLIN_CONNECTION_BEAM_SIZE = (0.16, 0.16)  # Width along Y, height along Z.
PURLIN_CONNECTION_WALL_CLEARANCE = 0.10  # Clear gap from each gable wall's inner face.
PURLIN_CONNECTION_Y_POSITIONS = (
    *sorted({y for positions in PURLIN_SUPPORT_Y_POSITIONS for y in positions}),
    PURLIN_CONNECTION_GARDEN_Y,
    BWT+PURLIN_CONNECTION_WALL_CLEARANCE+PURLIN_CONNECTION_BEAM_SIZE[0]/2,
    HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS-PURLIN_CONNECTION_WALL_CLEARANCE-PURLIN_CONNECTION_BEAM_SIZE[0]/2,
)
# Legacy simulator comparison settings; the IFC model has sedla, no diagonal braces.
PURLIN_BRACE_SIZE = (0.12, 0.12)
PURLIN_BRACE_DROP = 0.80  # Brace anchor below the post top; braces rise at 45 degrees.
PURLIN_CONNECTION_BRACE_DROP = 0.60  # Anchor drop below the connector underside.
RAFTER_THICKNESS = 0.08
RAFTER_HEIGHT = 0.20
RAFTER_SIZE = (RAFTER_THICKNESS, RAFTER_HEIGHT)
COLLAR_TIE_SIZE = (0.05, 0.15)
RAFTER_Z_OFFSET = -0.06  # Perpendicular to the support-contact roof plane.
RAFTER_SPACING = 0.67
RAFTER_FIRST_Y = -0.125
RAFTER_LAST_Y = HOUSE_DEPTH+0.125
ROOF_EAVE_OVERHANG = .6
ROOF_EAVE_DROP_BELOW_WALL_PLATE = 0.20
ROOF_EAVE_CUT_Z = (
    WALL_PLATE_Z-WALL_PLATE_SIZE[1]/2-ROOF_EAVE_DROP_BELOW_WALL_PLATE
    -ROOF_SUPPORT_VERTICAL_ADJUSTMENT
)
ROOF_GABLE_OVERHANG = 0.25 + 0.125
CHIMNEY_SIZE = (0.50, 0.40)  # Outside dimensions along global X and Y.
CHIMNEY_CEILING_INFILL_CLEARANCE = 0.03
# From the garden rooms wall centreline to the chimney's garden face.
CHIMNEY_WALL_CENTER_OFFSET = 0.125 + 0.075
CHIMNEY_FOOTING_OVERHANG = 0.20
CHIMNEY_FLUE_DIAMETER = 0.20
CHIMNEY_ABOVE_ROOF = 1.25
LIGHTNING_CHIMNEY_AIR_CLEARANCE = 1.00  # Reference envelope for standard ~1030 mm chimney spacers; final assembly sets s.
LIGHTNING_CHIMNEY_TERMINAL_RISE = 1.80  # Reference tip height, preserving crown coverage at the larger stand-off.
SHOW_PURLIN_SUPPORT_PLANNING_MARKERS = False  # Ground-floor post footprints; ceiling plans always show posts.
SHOW_STOVE_PLANNING_MARKER = False  # Independent projection of the upstairs stove into the ground-floor plan.
ROOF_EAVE_SETBACK = 0.02
ROOF_SLOPED_SIDING_BOARD_COUNT = 4
ROOF_WOOD_SIDING_COLOR = "#f2d08b"
ROOF_EDGE_TRIM_THICKNESS = 0.02  # Beyond the front/back tile edges along Y.
GUTTER_DIAMETER = 0.15
GUTTER_WALL_THICKNESS = 0.001
GUTTER_EDGE_GAP = 0.005  # Horizontal clearance outside the tile edge.
GUTTER_DROP_BELOW_TILES = 0.02  # Open rim below the tile edge's underside.
GUTTER_COLOR = "#666666"
# Roof offsets are normal to each slope. The installation space stays empty.
THERMAL_INSULATION_UNDER_RAFTERS = 0.2
VAPOUR_BARRIER_THICKNESS = 0.00025  # INTELLO; no OSB layer.
ROOF_LINING_BATTEN_SIZE = (0.060, 0.040)  # width, depth normal to the lining
ROOF_LINING_BATTEN_SPACING = 0.400
ROOF_LINING_SCREW_DIAMETER = 0.0039
ROOF_LINING_SCREW_LENGTHS = (0.030, 0.040, 0.055)  # each layer fixed to timber
ROOF_LINING_SCREW_SPACING = 0.200
ROOF_LINING_MIN_EMBEDMENT = 0.020  # initial penetration; not a fire rating
INSTALLATION_SPACE_THICKNESS = ROOF_LINING_BATTEN_SIZE[1]
ROOF_FERMACELL_LAYER_THICKNESS = 0.010
ROOF_FERMACELL_LAYER_COUNT = 3
# Retain this geometry name for the ceiling-profile readers; material is gypsum fibre.
GYPSUM_PLASTERBOARD_THICKNESS = ROOF_FERMACELL_LAYER_COUNT*ROOF_FERMACELL_LAYER_THICKNESS
COUNTER_BATTEN_SIZE = (0.06, 0.06)
TILE_BATTEN_SIZE = (0.06, 0.04)
TILE_BATTEN_SPACING = 0.32
ROOF_TILE_THICKNESS = 0.03
ROOF_TILE_COLOR = "#e46b55"
ROOF_TILE_PATTERN_WIDTH = 0.30
THERMAL_INSULATION_UNDER_RAFTERS_BOTTOM = RAFTER_Z_OFFSET-THERMAL_INSULATION_UNDER_RAFTERS
VAPOUR_BARRIER_BOTTOM = THERMAL_INSULATION_UNDER_RAFTERS_BOTTOM-VAPOUR_BARRIER_THICKNESS
GYPSUM_PLASTERBOARD_BOTTOM = VAPOUR_BARRIER_BOTTOM-INSTALLATION_SPACE_THICKNESS-GYPSUM_PLASTERBOARD_THICKNESS
ROOF_BOARDING_BOTTOM = RAFTER_Z_OFFSET+RAFTER_HEIGHT
UNDERLAY_BOTTOM = ROOF_BOARDING_BOTTOM+ROOF_BOARDING_THICKNESS
COUNTER_BATTEN_BOTTOM = UNDERLAY_BOTTOM+UNDERLAY_THICKNESS
TILE_BATTEN_BOTTOM = COUNTER_BATTEN_BOTTOM+COUNTER_BATTEN_SIZE[1]
ROOF_TILE_BOTTOM = TILE_BATTEN_BOTTOM+TILE_BATTEN_SIZE[1]
# Global IDs are shared by all section sheets; each cut selects its own marks.
# Dimensions follow the model, including the separate thin INTELLO membrane.
# Maximum declared insulation conductivities, W/(m K). These are procurement
# limits; the energy assessment must apply any required design corrections.
INSULATION_LAMBDA_D_MAX = {
    "roof_wool": 0.04,
    "facade_wool": 0.04,
    "floor_wool": 0.04,
    "floor_eps": 0.04,
    "perimeter_xps": 0.04,
    "stair_floor_wool": 0.04,
}

CONSTRUCTION_ASSEMBLIES = {
    1: {"title": "Střešní plášť", "layers": (
        f"Střešní taška | {ROOF_TILE_THICKNESS*1000:g} mm",
        f"Latě {TILE_BATTEN_SIZE[1]*1000:g}×{TILE_BATTEN_SIZE[0]*1000:g} | {TILE_BATTEN_SIZE[1]*1000:g} mm",
        f"Kontralatě {COUNTER_BATTEN_SIZE[1]*1000:g}×{COUNTER_BATTEN_SIZE[0]*1000:g} | {COUNTER_BATTEN_SIZE[1]*1000:g} mm",
        f"SOLITEX MENTO 3000 | {UNDERLAY_THICKNESS*1000:g} mm",
        f"Dřevěný záklop | {ROOF_BOARDING_THICKNESS*1000:g} mm",
        f"Krokve {RAFTER_SIZE[0]*1000:g}×{RAFTER_SIZE[1]*1000:g} | {RAFTER_HEIGHT*1000:g} mm",
        f"Mezikrokevní kamenná vata | {RAFTER_HEIGHT*1000:g} mm | λD ≤ {INSULATION_LAMBDA_D_MAX['roof_wool']:.3f} W/(m·K)",
        f"Podkrokevní kamenná vata | {THERMAL_INSULATION_UNDER_RAFTERS*1000:g} mm | λD ≤ {INSULATION_LAMBDA_D_MAX['roof_wool']:.3f} W/(m·K)",
        f"Parobrzda INTELLO | {VAPOUR_BARRIER_THICKNESS*1000:g} mm",
        f"Prázdný rošt {ROOF_LINING_BATTEN_SIZE[1]*1000:g}×{ROOF_LINING_BATTEN_SIZE[0]*1000:g} | {INSTALLATION_SPACE_THICKNESS*1000:g} mm",
        f"3×10 mm Fermacell | {GYPSUM_PLASTERBOARD_THICKNESS*1000:g} mm",
    )},
    2: {"title": "Podlaha podkroví a strop nad 1.NP", "layers": (
        "Finální povrch podlahy | 10 mm",
        f"Cementový potěr | {(CEMFLOW_AND_FINISH_THICKNESS-.01)*1000:g} mm",
        f"Kročejová minerální vata | {(UPPER_FLOOR_THICKNESS-CEMFLOW_AND_FINISH_THICKNESS)*1000:g} mm | λD ≤ {INSULATION_LAMBDA_D_MAX['floor_wool']:.3f} W/(m·K)",
        f"Stropní konstrukce MIAKO | {CEILING_THICKNESS*1000:g} mm",
        f"Omítka | {CEILING_PLASTER_THICKNESS*1000:g} mm",
    )},
    3: {"title": "Podlaha 1.NP a strop nad suterénem", "layers": (
        "Finální povrch podlahy | 10 mm",
        f"Cementový potěr | {(CEMFLOW_AND_FINISH_THICKNESS-.01)*1000:g} mm",
        f"Kročejová minerální vata | 30 mm | λD ≤ {INSULATION_LAMBDA_D_MAX['floor_wool']:.3f} W/(m·K)",
        f"Podlahový polystyren EPS | {(GROUND_FLOOR_INSULATION_THICKNESS-.03)*1000:g} mm | λD ≤ {INSULATION_LAMBDA_D_MAX['floor_eps']:.3f} W/(m·K)",
        f"Stropní konstrukce MIAKO | {CEILING_THICKNESS*1000:g} mm",
        f"Omítka | {BASEMENT_CEILING_PLASTER_ALLOWANCE*1000:g} mm",
    )},
    4: {"title": "Podlaha suterénu S.01, S.02, S.04", "layers": (
        "Betonový potěr | 60 mm",
        "Podlahový polystyren EPS | 20 mm",
        "Hydroizolace | 5 mm",
        f"Železobetonová deska | {BASEMENT_SLAB_THICKNESS*1000:g} mm",
    )},
    8: {"title": "Podlaha suterénu S.05", "layers": (
        "Sádrovláknitý podlahový prvek | 20 mm",
        "Podlahový PIR | 80 mm | λD ≤ 0.023 W/(m·K)",
        "Hydroizolace | 5 mm",
        f"Železobetonová deska | {BASEMENT_SLAB_THICKNESS*1000:g} mm",
    )},
    9: {"title": "Podlaha garáže S.03", "layers": (
        "Betonový potěr | 70 mm",
        "Hydroizolace | 5 mm",
        f"Železobetonová deska | {BASEMENT_SLAB_THICKNESS*1000:g} mm",
    )},
    5: {"title": "Obvodové zdi", "layers": (
        f"Finální vrstva fasády | {FACADE_THICKNESS*1000:g} mm",
        f"Fasádní minerální vata | {FACADE_INSULATION_THICKNESS*1000:g} mm | λD ≤ {INSULATION_LAMBDA_D_MAX['facade_wool']:.3f} W/(m·K)",
        f"VPC cihla / {UPPER_EXTERIOR_WALL_MATERIAL} | {BWT*1000:g} mm",
        "Vnitřní omítka | 5 mm",
    )},
    6: {"title": "Obvodové zdi sklepa", "layers": (
        f"Finální vrstva fasády | {FACADE_THICKNESS*1000:g} mm",
        f"Perimetrický polystyren XPS | {EXTERIOR_XPS_INSULATION_THICKNESS*1000:g} mm | λD ≤ {INSULATION_LAMBDA_D_MAX['perimeter_xps']:.3f} W/(m·K)",
        f"Ztracené bednění | {BASEMENT_WALL_THICKNESS*1000:g} mm",
        "Bez vnitřní omítky | 0 mm",
    )},

}
SECTION_CONSTRUCTION_ASSEMBLY_IDS = {
    "aa": (1, 2, 3, 4, 5, 6, 8, 9),
    "bb": (1, 2, 3, 4, 5, 6, 9),
    "cc": (1, 2, 3, 4, 5, 6, 8),
}
STAIR_UPPER_FLIGHT_WIDTH = 1.0
STAIR_FLIGHT_GAP = .05
STAIR_LANDING_LENGTH = 1.05
STAIR_TREAD_LENGTH = 0.27
STAIR_LOWER_RISERS = 8
STAIR_UPPER_RISERS = 8
STAIR_LOWER_RUN_LENGTH = (STAIR_LOWER_RISERS-1)*STAIR_TREAD_LENGTH
STAIR_UPPER_RUN_LENGTH = (STAIR_UPPER_RISERS-1)*STAIR_TREAD_LENGTH
STAIR_RISER_HEIGHT = (UPPER_FINISHED_FLOOR_HEIGHT-GROUND_FLOOR_THICKNESS)/(STAIR_LOWER_RISERS+STAIR_UPPER_RISERS)
# Keep the accepted elliptical solution available if the single landing rise
# is not accepted. Both alternatives retain fifteen equal rises in total.
BASEMENT_STAIR_LAYOUT = "split_landing"  # Plan B: "elliptical".
if BASEMENT_STAIR_LAYOUT not in {"split_landing", "elliptical"}:
    raise ValueError("Unknown basement stair layout")
BASEMENT_STAIR_LANDING_RISERS = 1 if BASEMENT_STAIR_LAYOUT == "split_landing" else 0
BASEMENT_STAIR_LOWER_RISERS = 7-BASEMENT_STAIR_LANDING_RISERS
BASEMENT_STAIR_UPPER_RISERS = 8
BASEMENT_STAIR_FLIGHT_GAP = STAIR_FLIGHT_GAP
BASEMENT_STAIR_LOWER_RUN_LENGTH = (BASEMENT_STAIR_LOWER_RISERS-1)*STAIR_TREAD_LENGTH
BASEMENT_STAIR_UPPER_RUN_LENGTH = (BASEMENT_STAIR_UPPER_RISERS-1)*STAIR_TREAD_LENGTH
BASEMENT_STAIR_RISER_HEIGHT = BASEMENT_STAIR_RISE/(BASEMENT_STAIR_LOWER_RISERS
    +BASEMENT_STAIR_LANDING_RISERS+BASEMENT_STAIR_UPPER_RISERS)
# Keep the bathroom drywall face fixed; centre upper masonry above the ground wall.
STAIR_LEFT_X = STAIRWAY_WALL_CENTER_X+INNER_BWT/2
UPPER_STAIRWAY_WALL_X = STAIRWAY_WALL_CENTER_X+UPPER_STAIRWAY_WALL_THICKNESS/2
GROUND_STAIR_LEFT_X = STAIRWAY_WALL_X
STAIR_RIGHT_X = HOUSE_WIDTH-BWT
# Use the common stairway wall face as the shared upper-flight edge.
# The thinner outer wall leaves the ground-floor lower flight 30 mm wider.
STAIR_UPPER_LEFT_X = max(GROUND_STAIR_LEFT_X,
    STAIRWAY_WALL_CENTER_X+BASEMENT_WALL_THICKNESS/2)
STAIR_LOWER_LEFT_X = STAIR_UPPER_LEFT_X+STAIR_UPPER_FLIGHT_WIDTH+STAIR_FLIGHT_GAP
STAIR_LOWER_FLIGHT_WIDTH = STAIR_RIGHT_X-STAIR_LOWER_LEFT_X
STAIR_UPPER_CENTER_X = STAIR_UPPER_LEFT_X+STAIR_UPPER_FLIGHT_WIDTH/2
STAIR_LOWER_CENTER_X = STAIR_RIGHT_X-STAIR_LOWER_FLIGHT_WIDTH/2
STAIR_LANDING_START_Y = FRONT_WALL_THICKNESS
STAIR_LANDING_END_Y = STAIR_LANDING_START_Y+STAIR_LANDING_LENGTH
STAIR_LOWER_START_Y = STAIR_LANDING_END_Y+STAIR_LOWER_RUN_LENGTH
STAIR_UPPER_END_Y = STAIR_LANDING_END_Y+STAIR_UPPER_RUN_LENGTH
# The basement wall is centred beneath the garden-room divider.
BASEMENT_GARDEN_WALL_CENTER_Y = GARDEN_ROOMS_WALL_Y+GARDEN_ROOMS_WALL_THICKNESS/2
CHIMNEY_CENTER = (
    HOUSE_WIDTH/2.0,
    GARDEN_ROOMS_WALL_CENTER_Y-CHIMNEY_WALL_CENTER_OFFSET-CHIMNEY_SIZE[1]/2,
)
chimney_ceiling_opening_region = box(
    CHIMNEY_CENTER[0]-CHIMNEY_SIZE[0]/2-CHIMNEY_CEILING_INFILL_CLEARANCE,
    CHIMNEY_CENTER[1]-CHIMNEY_SIZE[1]/2-CHIMNEY_CEILING_INFILL_CLEARANCE,
    CHIMNEY_CENTER[0]+CHIMNEY_SIZE[0]/2+CHIMNEY_CEILING_INFILL_CLEARANCE,
    CHIMNEY_CENTER[1]+CHIMNEY_SIZE[1]/2+CHIMNEY_CEILING_INFILL_CLEARANCE,
)
print("CHIMNEY_CENTER =", CHIMNEY_CENTER)
for purlin_index, purlin_x in enumerate(PURLIN_X_POSITIONS, 1):
    purlin_chimney_clearance = abs(purlin_x-CHIMNEY_CENTER[0])-(PURLIN_SIZE[0]+CHIMNEY_SIZE[0])/2
    # Ignore sub-nanometre roundoff at the exact 100 mm warning boundary.
    warning_prefix = "**** WARNING: " if purlin_chimney_clearance < 0.10-1e-9 else ""
    print(f"{warning_prefix}Purlin {purlin_index} to chimney clearance: {purlin_chimney_clearance*1000:.1f} mm")
STAIR_WAIST_THICKNESS = 0.15
STAIR_LANDING_HEB = 180
STAIR_LANDING_HEB_BEARING = .20
STAIR_LANDING_FIREBOARD_THICKNESS = .015
STAIR_LANDING_FIREBOARD_MATERIAL = "PROMATECT-200"
STAIR_LANDING_PADSTONE_LENGTH = .40
STAIR_LANDING_PADSTONE_HEIGHT = .10
INTERNAL_STAIR_CONSTRUCTION = "timber"
INTERNAL_STAIR_MATERIAL = "Wood" if INTERNAL_STAIR_CONSTRUCTION == "timber" else "Concrete"
INTERNAL_STAIR_COLOR = "#C8B090" if INTERNAL_STAIR_CONSTRUCTION == "timber" else None
INTERNAL_STAIR_TIMBER_SPEC = dict(
    tread_thickness=.06, stringer_thickness=.12, stringer_height=.20,
    stringer_position="none", stringer_inset=.10,
)
STAIR_LANDING_GARDEN_HEB_STREETWARD_SHIFT = .10
STAIR_RAILING_HEIGHT = 1.0
STAIR_RAILING_INSET = 0.03  # Centreline inset onto each flight and the middle landing.
if STAIR_FLIGHT_GAP < 0:
    raise ValueError("stair flights do not fit between the stairway wall and the west wall")
if max(STAIR_LOWER_START_Y, STAIR_UPPER_END_Y) > GARDEN_ROOMS_WALL_Y+1e-9:
    raise ValueError("rotated stairs reach the garden-room dividing wall")
FLOOR_INSULATION_MATERIAL = "tepelna/krocejova izolace"
FLOOR_BUILDUP_MATERIAL = "Floor build-up"
ENTRANCE_OPENING_WIDTH = 1.125
ENTRANCE_STAIR_RISERS = 8
ENTRANCE_STAIR_TREAD_LENGTH = 0.30
ENTRANCE_STAIR_WIDTH = ENTRANCE_OPENING_WIDTH
ENTRANCE_LANDING_DEPTH = 1.125  # Projection beyond the facade, as in house_ifc.py.
ENTRANCE_LANDING_LENGTH = 2.0  # Along Y, from the door's street edge towards the garden.
ENTRANCE_LANDING_THICKNESS = 0.20
ENTRANCE_DOOR_WIDTH = 0.9
ENTRANCE_DOOR_HEIGHT = GROUND_FLOOR_THICKNESS+2.135
ENTRANCE_CLEAR_HEIGHT = 2.1
ROOM_DOOR_WIDTH = 0.9
ROOM_DOOR_HEIGHT = ground_floor_height-0.45
ROOM_DOOR_CLEAR_HEIGHT = 2.1
ENTRANCE_OPENING_TOP_HEIGHT = ROOM_DOOR_HEIGHT
UPPER_DOOR_TOP_HEIGHT = ZAKLADACI_MALTA+18*UPPER_MASONRY_COURSE_HEIGHT
UPPER_DOOR_CLEAR_HEIGHT = 2.1
LIVING_ROOM_DOOR_WEST_CLEARANCE = 0.005 + 1.75  # From the inner west wall face to the construction opening.
LIVING_ROOM_OPENING_EAST_CLEARANCE = 0.005 + 1.75  # From the inner east wall face to the unfilled opening.
LIVING_ROOM_OPENING_WIDTH = 2.625
LIVING_ROOM_OPENING_END_X = BWT+LIVING_ROOM_OPENING_EAST_CLEARANCE+LIVING_ROOM_OPENING_WIDTH
LIVING_ROOM_PARTITION_RETURN_CLEARANCE = 0.70  # Clear distance to the street face of the middle VPC wall.
UPPER_TOILET_DEPTH = 1.2  # Clear depth from the lower cross-wall's toilet face.
UPPER_TOILET_DOOR_WIDTH = 0.7
UPPER_TOILET_DOOR_OPENING_WIDTH = 0.8
UPPER_TOILET_DOOR_SIDE_CLEARANCE = 0.05  # From the vertical living-room wall's toilet face.
THIRD_ROOM_DOOR_GARDEN_CLEARANCE = 0.05  # Garden-room wall's street face to the nearest opening jamb.
BATHROOM_DOOR_SIDE_CLEARANCE = 0.05
BATHROOM_DOOR_WIDTH = 0.70
BATHROOM_DOOR_OPENING_WIDTH = BATHROOM_DOOR_WIDTH+0.10
ENTRANCE_OPENING_AT = 4.0 - 0.005 + 0.025  # absolute y position
GARDEN_WINDOW_WIDTH = 1.25
ROOM_WINDOW_WIDTH = 1.50
GARDEN_WINDOW_CENTER_CLEARANCE = 0.75+0.125  # House centreline to the nearest opening jamb.
THIRD_ROOM_WINDOW_EAST_CLEARANCE = 1.255  # Inside east wall face to the opening.
GROUND_WINDOW_TOP_HEIGHT = ground_floor_height-0.25
GROUND_WINDOW_SILL_HEIGHT = GROUND_WALL_BASE_COURSE_HEIGHT+1.0
GARDEN_WINDOW_SILL_HEIGHT = GROUND_WALL_BASE_COURSE_HEIGHT+0.375
UPPER_WINDOW_WIDTH = 1.5
UPPER_BACK_WINDOW_WIDTH = 1.5
UPPER_BACK_WINDOW_GAP = 1.0
UPPER_FRONT_WINDOW_EAST_CLEARANCE = 2.255
UPPER_WINDOW_SILL_HEIGHT = ZAKLADACI_MALTA+8*UPPER_MASONRY_COURSE_HEIGHT
UPPER_WINDOW_TOP_HEIGHT = ZAKLADACI_MALTA+19*UPPER_MASONRY_COURSE_HEIGHT
UPPER_WINDOW_HEIGHT = UPPER_WINDOW_TOP_HEIGHT-UPPER_WINDOW_SILL_HEIGHT
BATHROOM_WINDOW_WIDTH = 0.625
BATHROOM_WINDOW_SILL_HEIGHT = GROUND_WALL_BASE_COURSE_HEIGHT+1.875
BATHROOM_WINDOW_HEIGHT = GROUND_WINDOW_TOP_HEIGHT-BATHROOM_WINDOW_SILL_HEIGHT
BATHROOM_WINDOW_STAIRWAY_CLEARANCE = 0.38  # Inside stairway wall face to the opening jamb.
UPPER_BASIN_SIZE = (0.60, 0.5)
BATHROOM_WINDOW_CENTER_X = 5.0 + 0.5 + 0.125/2.0 - 0.005

from project_documents import (PROJECT_DIR, WORK_DIR, ARCHITECTURE, ELE, VYT, VZT, ZTI,
                               document_path, expand_drawing_targets)

sys.argv[1:] = expand_drawing_targets(sys.argv[1:])

WORK_DIR.mkdir(parents=True, exist_ok=True)
DIR_ARCHITEKTONICKO_STAVEBNI_RESENI = PROJECT_DIR / ARCHITECTURE
DIR_ZDRAVOTECHNICKE_INSTALACE = PROJECT_DIR / ZTI
DIR_ELEKTRO = PROJECT_DIR / ELE
DIR_VYTAPENI = PROJECT_DIR / VYT
DIR_VETRANI = PROJECT_DIR / VZT
POHLEDY_SCALE = 130
PDF_GROUND = document_path("ground", PROJECT_DIR)
PDF_CEILING = document_path("ceiling", PROJECT_DIR)
PDF_UPPER = document_path("upper", PROJECT_DIR)
PDF_ROOF = document_path("roof", PROJECT_DIR)
PDF_POHLEDY = document_path("pohledy", PROJECT_DIR)
PDF_BASEMENT = document_path("basement", PROJECT_DIR)
PDF_FOUND = document_path("found", PROJECT_DIR)
PDF_AA = document_path("aa", PROJECT_DIR)
PDF_BB = document_path("bb", PROJECT_DIR)
PDF_BASEMENT_CEILING = document_path("basement_ceiling", PROJECT_DIR)
PDF_BASEMENT_CEILING2 = document_path("basement_ceiling2", PROJECT_DIR)
PDF_CEILING2 = document_path("ceiling2", PROJECT_DIR)
PDF_CC = document_path("cc", PROJECT_DIR)
PDF_ZASTINENI = document_path("zastineni", PROJECT_DIR)
PDF_SOUSEDI = document_path("sousede", PROJECT_DIR)
PDF_KANAL_BASEMENT = document_path("kanal_basement", PROJECT_DIR)
PDF_KANAL_GROUND = document_path("kanal_ground", PROJECT_DIR)
PDF_KANAL_UPPER = document_path("kanal_upper", PROJECT_DIR)
PDF_KANAL = document_path("kanal", PROJECT_DIR)
PDF_VODA_GROUND = document_path("voda_ground", PROJECT_DIR)
PDF_VODA_UPPER = document_path("voda_upper", PROJECT_DIR)
PDF_VODA_BASEMENT = document_path("voda_basement", PROJECT_DIR)
PDF_ELEKTRO_GROUND = document_path("elektro_ground", PROJECT_DIR)
PDF_ELEKTRO_UPPER = document_path("elektro_upper", PROJECT_DIR)
PDF_ELEKTRO_BASEMENT = document_path("elektro_basement", PROJECT_DIR)
PDF_ROZVADEC = document_path("rozvadec", PROJECT_DIR)
PDF_HROMOSVOD = document_path("hromosvod", PROJECT_DIR)
PDF_VYTAPENI_GROUND = document_path("vytapeni_ground", PROJECT_DIR)
PDF_VYTAPENI_UPPER = document_path("vytapeni_upper", PROJECT_DIR)
PDF_VYTAPENI_BASEMENT = document_path("vytapeni_basement", PROJECT_DIR)
PDF_VETRANI_GROUND = document_path("vetrani_ground", PROJECT_DIR)
PDF_VETRANI_UPPER = document_path("vetrani_upper", PROJECT_DIR)
PDF_VETRANI_BASEMENT = document_path("vetrani_basement", PROJECT_DIR)

ELECTRICAL_LINE_WIDTH = 0.30  # Printed millimetres, matching the reference electrical plans.
ELECTRICAL_FLOOR_CHANGE_LINE_WIDTH = 0.30  # Black riser symbols, matching sewer and water drawings.
ELECTRICAL_LIGHT_OFFSETS = {}  # Optional room-specific offsets from the calculated centre.
ELECTRICAL_ROOM_LABEL_OFFSETS = {"0.04": (.55, .40), "1.03": (-.60, .95), "1.01": (-.60, 0.0), "S.03": (.55, 0.0), "S.01": (.55, 0.0), "S.02": (.55, 0.0), "S.04": (.55, 0.0)}  # Keep IDs clear of wiring.
ELECTRICAL_ENTRANCE_LIGHT_WALL_GAP = 0.25  # Outside the finished west facade.
ELECTRICAL_TRUNK_LINE_WIDTH = 0.70  # Printed millimetres: bundled cable routes.
ELECTRICAL_TRUNK_SEPARATION = 0.15
ELECTRICAL_TRUNK_CHIMNEY_CLEARANCE = 0.55  # From the chimney's street-facing surface.
ELECTRICAL_SOCKET_WALL_OFFSET = 0.08
ELECTRICAL_SOCKET_CORNER_DISTANCE = 0.65
ELECTRICAL_LIGHT_CIRCUIT_COLOR = "#f080f0"
ELECTRICAL_FAN_COIL_CIRCUIT_COLOR = "#e6c200"
ELECTRICAL_BONDING_COLOR = "#80f080"  # Match the old house's bonding/earthing detail.
ELECTRICAL_OUTPUT_PORT_CLOCKS = {
    "basement": 9.5, "upper": 12.0, "0.01_light": 9.95, "0.01_sockets": 10.35,
    "0.02_sockets": 11.0, "0.02_light": 13.1, "0.04_light": 13.75,
    "outside_light": 2.5, "stair_landing_light": 3.0,
    "0.05_sockets": 5.0, "0.05_light": 6.0, "0.03_sockets": 8.3, "0.03_light": 8.65,
    "fan_coils": 9.0,
    "hydrobox_backup": 6.7, "dhw_booster": 7.1,
}
WATER_WALL_CLEARANCE = 0.10  # Plan centreline distance from the room-facing wall surface.
WATER_HOT_ROUTE_OFFSET = 0.10  # Hot water is drawn farther into the room than cold water.
WATER_BASEMENT_RISER_OFFSET_Y = 0.50  # From the drawn bottom-right corner towards the garden.
WATER_LINE_WIDTH = 0.30  # Printed millimetres.
SEWER_WALL_CLEARANCE = 0.10  # Plan centreline distance from the room-facing wall surface.
SEWER_GROUND_FRONT_WALL_CLEARANCE = .05
SEWER_TEMP_KITCHEN_WALL_CLEARANCE = .10  # Capped preparation just inside room 3.
DISHWASHER_PIPE_POST_CLEARANCE = 0.05  # Shared water/sewer route left of the west post.
SEWER_LINE_WIDTH = 0.30  # Printed millimetres.
SECTION_OUTLINE_WIDTH = 0.3
HYDROIZOLACE_LINE_WIDTH = 0.4  # Printed millimetres; drawing-only waterproofing.

RAFTER_Y_POSITIONS = (
	-0.11,
	0.89,
	0.89+0.89,
	0.89+0.89+0.95,
	0.89+0.89+2*0.95,
	CHIMNEY_CENTER[1]-0.2-0.05-0.05-0.05 - 0.05,
	GARDEN_ROOMS_WALL_CENTER_Y+UPPER_BEARING_WALL_THICKNESS/2+0.05,
	5.57+0.67,
	8.1-0.89,
	8.1,
	9.1,
)

aa_cut = CutDefinition(
    start=(-2.0, CHIMNEY_CENTER[1]-0.18),
    end=(HOUSE_WIDTH+0.9, CHIMNEY_CENTER[1]-0.18),
    identifier="A", direction=-1,  # Look towards -Y.
)
bb_cut = CutDefinition(
    start=(PURLIN_X_POSITIONS[0], -1.5),
    end=(PURLIN_X_POSITIONS[0], HOUSE_DEPTH+1.5),
    identifier="B", direction=-1,  # Look towards +X.
)
cc_cut = CutDefinition(
    start=(HOUSE_WIDTH-1.01, -1.5),
    end=(HOUSE_WIDTH-1.01, HOUSE_DEPTH+1.5),
    identifier="C", direction=1,  # Look towards -X.
)
roof_xx_cut = CutDefinition(
    start=(-2, 4.0),
    end=(HOUSE_WIDTH+1, 4.0),
    identifier="X", direction=-1,  # Fixed Y; independent of AA. Look towards -Y.
)
roof_yy_cut = CutDefinition(
    start=(HOUSE_WIDTH/2, -1.3),
    end=(HOUSE_WIDTH/2, HOUSE_DEPTH+1),
    identifier="Y", direction=1,  # Along the ridge; look towards -X.
)


def add_house_cut_symbols(drawing):
    """Keep the AA/BB/CC markers identical across the house plans."""
    aa_cut.add_symbol(drawing)
    bb_cut.add_symbol(drawing)
    cc_cut.add_symbol(drawing)


def add_purlin_support_planning_markers(drawing):
    """Project timber post footprints into a plan as green crossed rectangles."""
    half_x, half_y = (dimension/2 for dimension in PURLIN_SUPPORT_SIZE)
    for post in purlin_supports:
        x, y = post.start[:2]
        lower = (x-half_x, y-half_y)
        upper = (x+half_x, y+half_y)
        name = f"{drawing.name} {post.Name} Planning Footprint"
        drawing.add_rectangle(lower, upper, color="#2e7d32", name=name)
        drawing.add_line(lower, upper, color="#2e7d32", name=f"{name} Diagonal 1")
        drawing.add_line(
            (x-half_x, y+half_y), (x+half_x, y-half_y),
            color="#2e7d32", name=f"{name} Diagonal 2",
        )


def add_purlin_support_girder_plan(drawing):
    """Outline the bare HEBs and dimension their span, bearings and position."""
    front_wall_inner_y = wall_front_g.start[1]+wall_front_g.body_offset+wall_front_g.thickness
    for girder in purlin_support_girders:
        x0, y = girder.start[:2]
        x1 = girder.end[0]
        left_face, right_face = purlin_support_girder_wall_faces[girder]
        bearing_offset = 0.35 if left_face == room3_ceiling_east_face_x else 0.65
        half_width = girder.width/2
        drawing.add_rectangle(
            (x0, y-half_width), (x1, y+half_width),
            name=f"{girder.Name} Plan outline",
        )
        drawing.add_text(
            (x0+(x1-x0)*0.18, y),
            girder.ObjectType,
            font_size=1.5, name=f"{girder.Name} Plan label",
        )
        drawing.add_dimension((x0, y), (x1, y), offset=-0.7, name=f"{girder.Name} Length")
        drawing.add_dimension(
            (x0, y), (left_face, y), offset=bearing_offset,
            name=f"{girder.Name} Start wall bearing",
        )
        drawing.add_dimension(
            (right_face, y), (x1, y), offset=bearing_offset,
            name=f"{girder.Name} End wall bearing",
        )
        if left_face == room3_ceiling_east_face_x:
            drawing.add_dimension(
                (BWT, front_wall_inner_y), (BWT, y), offset=-0.5,
                name=f"{girder.Name} Centre distance from front wall",
            )


def add_ceiling_beam_plan(drawing, slab, *, wall_bounds, bearing_offset=-0.3, dimension_offset=0.0):
    """Show beam axes and dimensions; return an axis for use in line legends."""
    for index, (start, end) in enumerate(slab.beam_centerlines, 1):
        axis = drawing.add_line(
            start, end, style="dash-dot", color="red", line_width=0.08,
            name=f"{slab.Name} Beam {index} Centreline",
        )
        appearance = ifcopenshell.util.element.get_pset(axis, "EPset_Annotation")
        ifcopenshell.api.pset.edit_pset(
            drawing.house.model, pset=drawing.house.model.by_id(appearance["id"]),
            properties={"Classes": appearance["Classes"]+" ceiling-beam-axis"},
        )
    # Dimension directly at midspan so black extension lines do not cover the red axes.
    midpoints = tuple(np.mean(centreline, axis=0) for centreline in slab.beam_centerlines)
    for index, (first, second) in enumerate(zip(midpoints, midpoints[1:]), 1):
        drawing.add_dimension(
            start=tuple(first), end=tuple(second),
            name=f"{slab.Name} Beam Center Distance {index}",
			offset=dimension_offset,
        )

    start, end = (np.asarray(point) for point in slab.beam_centerlines[0])
    along = (end-start)/slab.length
    span_axis = int(np.argmax(np.abs(along)))
    start_wall, end_wall = start.copy(), end.copy()
    start_wall[span_axis], end_wall[span_axis] = wall_bounds[span_axis], wall_bounds[span_axis+2]
    drawing.add_dimension(
        start=tuple(start), end=tuple(start_wall), offset=bearing_offset,
        name=f"{slab.Name} Start Bearing",
    )
    drawing.add_dimension(
        start=tuple(end_wall), end=tuple(end), offset=bearing_offset,
        name=f"{slab.Name} End Bearing",
    )

    # Keep wall offsets beside the spacing chain, clear of the chimney and small end spacings.
    across_axis = int(np.argmax(np.abs(slab.direction)))
    near_face, far_face = wall_bounds[across_axis], wall_bounds[across_axis+2]
    if slab.direction[across_axis] < 0:
        near_face, far_face = far_face, near_face
    wall_reference_shift = along*min(0.4, slab.length/4)
    first_beam, last_beam = midpoints[0]+wall_reference_shift, midpoints[-1]+wall_reference_shift
    first_wall, last_wall = first_beam.copy(), last_beam.copy()
    first_wall[across_axis], last_wall[across_axis] = near_face, far_face
    for dimension_start, dimension_end, label in (
        (first_wall, first_beam, "First Beam to Wall"),
        (last_beam, last_wall, "Last Beam to Wall"),
    ):
        distance = np.linalg.norm(dimension_end-dimension_start)
        if distance < 1e-9:
            drawing.add_text(
                tuple(dimension_start), "0", font_size=2,
                name=f"{slab.Name} {label}",
            )
            continue
        drawing.add_dimension(
            start=tuple(dimension_start), end=tuple(dimension_end),
            name=f"{slab.Name} {label}",
			offset=dimension_offset,
        )
    return axis


def wall_body_centreline_point(wall):
    tangent = (np.asarray(wall.end)-wall.start)/wall.length
    normal = np.array((-tangent[1], tangent[0]))
    return np.asarray(wall.start)+normal*(wall.body_offset+wall.thickness/2)


def add_steel_heb(storey, name, *, start_x, end_x, axis_y, axis_z, heb=180):
    """Create an upright rolled HEB without concrete or fire protection."""
    section = heb_section(heb)
    beam = storey.beam(
        name, start=(start_x, axis_y, axis_z), end=(end_x, axis_y, axis_z),
        size=(section.width, section.height), material="Structural steel", color="#666666",
    )
    beam.ObjectType = section.name
    body = ifcopenshell.util.representation.get_representation(beam, "Model", "Body", "MODEL_VIEW")
    old_profile = body.Items[0].SweptArea
    body.Items[0].SweptArea = heb_profile(storey.house.model, section)
    ifcopenshell.util.element.remove_deep2(storey.house.model, old_profile)
    return beam


def add_ceiling_heb(storey, name, *, start_x, end_x, axis_y, heb=180):
    """Create a centred HEB with R30 concrete infill between its flanges."""
    beam = add_steel_heb(
        storey, name, start_x=start_x, end_x=end_x, axis_y=axis_y,
        axis_z=storey.elevation+CEILING_THICKNESS/2, heb=heb,
    )
    add_heb_concrete_infill(storey, beam, heb_section(heb))
    return beam


def add_landing_support_block(storey, name, bounds, *, material, covering=True):
    """Rectangular fireboard covering or concrete bearing block in world XYZ."""
    x0, y0, z0, x1, y1, z1 = bounds
    model = storey.house.model
    block = ifcopenshell.api.root.create_entity(
        model, ifc_class="IfcCovering" if covering else "IfcBuildingElementPart",
        predefined_type="CLADDING" if covering else "USERDEFINED", name=name,
    )
    ifcopenshell.api.spatial.assign_container(model, products=[block], relating_structure=storey.element)
    placement = np.eye(4)
    placement[:3, 3] = (x0, y0, z0)
    ifcopenshell.api.geometry.edit_object_placement(model, product=block, matrix=placement, is_si=True)
    body = ifcopenshell.api.geometry.add_slab_representation(
        model, context=storey.house._body_context, depth=z1-z0,
        polyline=[(0., 0.), (x1-x0, 0.), (x1-x0, y1-y0), (0., y1-y0)],
    )
    ifcopenshell.api.geometry.assign_representation(model, product=block, representation=body)
    ifcopenshell.api.style.assign_representation_styles(
        model, shape_representation=body,
        styles=[storey.house._surface_style("slab", color="#eeeeee" if covering else "#b8b8b8", transparency=0)],
    )
    if material not in storey.house._materials:
        storey.house._materials[material] = ifcopenshell.api.material.add_material(model, name=material)
    ifcopenshell.api.material.assign_material(
        model, products=[block], type="IfcMaterial", material=storey.house._materials[material],
    )
    return block


def add_stairway_edge_heb(storey, name, *, left_face, right_face, front_y, bearing, end_bearing=None):
    """Place the selected stair-edge HEB with wall-derived bearings."""
    section = heb_section(STAIRWAY_EDGE_HEB)
    if end_bearing is None:
        end_bearing = bearing
    return add_ceiling_heb(
        storey, name, start_x=left_face-bearing, end_x=right_face+end_bearing,
        axis_y=front_y+section.width/2, heb=STAIRWAY_EDGE_HEB,
    )


def add_stairway_plan_dimensions(drawing, *, landing_bounds=None, flights=None):
    """Place the landing size and both flight widths inside the middle landing."""
    if landing_bounds is None:
        landing_bounds = (GROUND_STAIR_LEFT_X, STAIR_LANDING_START_Y,
                          STAIR_RIGHT_X, STAIR_LANDING_END_Y)
    if flights is None:
        flights = (lower_stairs, upper_stairs)
    x0, y0, x1, y1 = landing_bounds
    drawing.add_dimension(
        (x0, y0), (x1, y0),
        offset=.25, highlight=True, name=f"{drawing.name} Stair landing width",
    )
    drawing.add_dimension(
        (x0, y0), (x0, y1),
        offset=-.22, highlight=True, name=f"{drawing.name} Stair landing depth",
    )
    for flight, label in zip(flights, ("Lower", "Upper")):
        # A skew nosing on the rounded fallback is not a straight flight width.
        if flight.construction == "custom":
            continue
        x = flight.start[0]
        drawing.add_dimension(
            (x-flight.width/2, y1),
            (x+flight.width/2, y1),
            offset=-.25, highlight=True,
            name=f"{drawing.name} {label} stair flight width",
        )


def add_stairway_edge_heb_plan(drawing, beam, *, front_wall_y, dimension_x):
    """Identify the stair-opening HEB and dimension its front flange edge."""
    x0, y = beam.start[:2]
    x1 = beam.end[0]
    front_y = y-beam.width/2
    drawing.add_rectangle(
        (x0, front_y), (x1, y+beam.width/2),
        name=f"{beam.Name} Plan outline",
    )
    drawing.add_text(
        ((x0+x1)/2, y), beam.ObjectType, font_size=1.5,
        name=f"{beam.Name} Plan label",
    )
    drawing.add_dimension(
        (dimension_x, front_wall_y), (dimension_x, front_y),
        name=f"{beam.Name} Front edge distance from front wall",
    )


def add_basement_s05_section_spacing(drawing):
    """Dimension the garden MIAKO clearance from the stair-opening HEB."""
    garden_street_y = min(y for x, y in basement_ceiling_s05.footprint)
    drawing.add_dimension(
        (basement_s05_ceiling_end_x, BASEMENT_S05_HEB_GARDEN_Y),
        (basement_s05_ceiling_end_x, garden_street_y),
        offset=-.95, center_label=False, name="S.05 Garden ceiling to HEB clearance",
    )


def add_ground_ceiling_heb_clearances(drawing):
    """Show the actual MIAKO clearances around the ground-floor HEBs."""
    for room, garden, street in (
        ("0.03", ceiling_room3, ceiling_room3_front),
        ("0.05", ceiling_bathroom, ceiling_bathroom_front),
    ):
        x = (garden.start[0]+garden.end[0])/2
        for y0, y1, offset, side in (
            (ceiling_purlin_heb_garden_y, min(y for x, y in garden.footprint), .65, "Garden"),
            (max(y for x, y in street.footprint), ceiling_front_girder_edge_y, -.65, "Street"),
        ):
            drawing.add_dimension(
                (x, y0), (x, y1), offset=offset, center_label=False,
                name=f"{room} {side} ceiling to HEB clearance",
            )
    x = ceiling_stairway.end[0]
    drawing.add_dimension(
        (x, ceiling_stairway_heb_front_y+ceiling_stairway_edge_heb.width),
        (x, min(y for x, y in ceiling_stairway.footprint)),
        offset=-.55, center_label=False, name="Stairway ceiling to HEB clearance",
    )


def add_chimney_footing(chimney):
    """Add a concrete pad beneath the foundation slab, centred under the stack."""
    width = chimney.width+2*CHIMNEY_FOOTING_OVERHANG
    depth = chimney.depth+2*CHIMNEY_FOOTING_OVERHANG
    half_x, half_y = width/2, depth/2
    model = house.model
    footing = ifcopenshell.api.root.create_entity(
        model, ifc_class="IfcFooting", predefined_type="PAD_FOOTING", name="Chimney pad footing",
    )
    ifcopenshell.api.spatial.assign_container(model, products=[footing], relating_structure=foundation.element)
    placement = np.eye(4)
    placement[:3, 3] = (*chimney.center, BASEMENT_SLAB_BOTTOM_Z-FOUNDATION_FOOTING_HEIGHT)
    ifcopenshell.api.geometry.edit_object_placement(model, product=footing, matrix=placement, is_si=True)
    body = ifcopenshell.api.geometry.add_slab_representation(
        model, context=house._body_context, depth=FOUNDATION_FOOTING_HEIGHT,
        polyline=[(-half_x, -half_y), (half_x, -half_y), (half_x, half_y), (-half_x, half_y), (-half_x, -half_y)],
    )
    ifcopenshell.api.geometry.assign_representation(model, product=footing, representation=body)
    ifcopenshell.api.style.assign_representation_styles(
        model, shape_representation=body, styles=[house._surface_style("slab", color="#969696", transparency=0)],
    )
    ifcopenshell.api.material.assign_material(
        model, products=[footing], type="IfcMaterial", material=house._materials["Concrete"],
    )
    for name, properties in (
        ("Pset_FootingCommon", {"LoadBearing": True}),
        ("BBIM_ChimneyFooting", {"Chimney": chimney.GlobalId, "Width": width, "Length": depth,
                                 "Height": FOUNDATION_FOOTING_HEIGHT, "Overhang": CHIMNEY_FOOTING_OVERHANG}),
    ):
        pset = ifcopenshell.api.pset.add_pset(model, product=footing, name=name)
        ifcopenshell.api.pset.edit_pset(model, pset=pset, properties=properties)
    return footing


def earth_to_z(m_above_sea):
    """Convert survey heights while keeping the ground-floor wall base at Z=0."""
    return m_above_sea-(GROUND_FINISHED_FLOOR_ELEVATION-GROUND_FLOOR_THICKNESS)


house = House("House 2", mirror_x=False, colors={"wall": "#ffffff", "window": "#ffffff"})
foundation = house.storey("Foundation", elevation=FOUNDATION_FOOTING_BOTTOM_Z)
basement = house.storey("Basement", elevation=BASEMENT_FLOOR_START)
basement_ceiling_storey = house.storey("Basement ceiling", elevation=BASEMENT_WALL_TOP_Z)
ground = house.storey("Ground floor", elevation=0)
ceiling_storey = house.storey("Ceiling", elevation=ground_floor_height)
upper = house.storey("Upper floor", elevation=UPPER_FLOOR_START)

load_bearing_wall = house.wall_type(
    "Load bearing wall - VPC 240 mm",
    layers=[("Brick", BWT), "axis"],
)
load_bearing_wall_inner = house.wall_type(
    f"Load bearing wall - VPC {INNER_BWT*1000:g} mm",
    layers=[("Brick", INNER_BWT), "axis"],
)
back_wall_type = house.wall_type(
    f"Load bearing wall - VPC {BACK_WALL_THICKNESS*1000:g} mm",
    layers=[("Brick", BACK_WALL_THICKNESS), "axis"],
)
front_wall_type = (back_wall_type if FRONT_WALL_THICKNESS == BACK_WALL_THICKNESS else house.wall_type(
    f"Load bearing wall - VPC {FRONT_WALL_THICKNESS*1000:g} mm",
    layers=[("Brick", FRONT_WALL_THICKNESS), "axis"],
))
upper_back_wall_type = house.wall_type(
    f"Load bearing wall - {UPPER_EXTERIOR_WALL_MATERIAL}",
    layers=[(UPPER_EXTERIOR_WALL_MATERIAL, UPPER_BACK_WALL_THICKNESS), "axis"],
    color=UPPER_EXTERIOR_WALL_COLOR,
)
upper_front_wall_type = (upper_back_wall_type
                        if UPPER_FRONT_WALL_THICKNESS == UPPER_BACK_WALL_THICKNESS
                        else house.wall_type(
                            f"Load bearing wall - {UPPER_EXTERIOR_WALL_MATERIAL}",
                            layers=[(UPPER_EXTERIOR_WALL_MATERIAL, UPPER_FRONT_WALL_THICKNESS), "axis"],
                            color=UPPER_EXTERIOR_WALL_COLOR,
                        ))
upper_side_wall_type = (upper_back_wall_type if BWT == UPPER_BACK_WALL_THICKNESS
                       else house.wall_type(
                           f"Load bearing wall - {UPPER_EXTERIOR_WALL_MATERIAL}",
                           layers=[(UPPER_EXTERIOR_WALL_MATERIAL, BWT), "axis"],
                           color=UPPER_EXTERIOR_WALL_COLOR,
                       ))
garden_rooms_wall_type = house.wall_type(
    f"Load bearing wall - {GARDEN_ROOMS_WALL_MATERIAL}",
    layers=[(GARDEN_ROOMS_WALL_MATERIAL, GARDEN_ROOMS_WALL_THICKNESS), "axis"],
    color=GARDEN_ROOMS_WALL_COLOR,
)
mid_wall_type = house.wall_type(
    f"Load bearing wall - {GARDEN_ROOMS_WALL_MATERIAL}",
    layers=[(GARDEN_ROOMS_WALL_MATERIAL, MID_WALL_THICKNESS), "axis"],
    color=GARDEN_ROOMS_WALL_COLOR,
)
garden_partition_wall = house.wall_type(
    f"Load bearing wall - {GARDEN_ROOMS_WALL_MATERIAL}",
    layers=[(GARDEN_ROOMS_WALL_MATERIAL, GARDEN_PARTITION_THICKNESS)],  # Centred between rooms.
    color=GARDEN_ROOMS_WALL_COLOR,
)
partition_wall = garden_partition_wall  # Legacy alias for the garden-room wall type.
upper_bearing_wall_type = house.wall_type(
    f"Upper load bearing wall - {GARDEN_ROOMS_WALL_MATERIAL}",
    layers=[(GARDEN_ROOMS_WALL_MATERIAL, UPPER_BEARING_WALL_THICKNESS)],  # Centred over the wall below.
    color=GARDEN_ROOMS_WALL_COLOR,
)
dry_wall = house.wall_type(
    f"drywall - {DRY_WALL_WIDTH*1000:g} mm", layers=[("SDK", DRY_WALL_WIDTH)], color="#ffffff",
)
basement_wall_type = house.wall_type(
    f"Basement wall - ztracene bedneni {BASEMENT_WALL_THICKNESS*1000:g} mm",
    layers=[("ztracene bedneni", BASEMENT_WALL_THICKNESS)],
    color="#ffffff",
)

# Outer-face reference lines, with all material toward the interior.
# Side walls span the full depth; front/back walls fit between their inner faces.
wall_front_g = ground.wall(
    (BWT, 0), (HOUSE_WIDTH-BWT, 0), wall_type=front_wall_type, height=ground_floor_height,
)
wall_west_g = ground.wall(
    (HOUSE_WIDTH, 0), (HOUSE_WIDTH, HOUSE_DEPTH),
    wall_type=load_bearing_wall, height=ground_floor_height,
)
wall_back_g = ground.wall(
    (HOUSE_WIDTH-BWT, HOUSE_DEPTH), (BWT, HOUSE_DEPTH),
    wall_type=back_wall_type, height=ground_floor_height,
)
wall_east_g = ground.wall(
    (0, HOUSE_DEPTH), (0, 0), wall_type=load_bearing_wall, height=ground_floor_height,
)
for wall in (wall_front_g, wall_back_g, wall_east_g, wall_west_g):
    wall.Description = f"VPC Cihla {wall.thickness*1000:g} mm (10-2,0)"
wall_garden_rooms_g = ground.wall(
    (BWT, GARDEN_ROOMS_WALL_Y), (HOUSE_WIDTH-BWT, GARDEN_ROOMS_WALL_Y),
    wall_type=garden_rooms_wall_type, height=ground_floor_height,
)
wall_garden_rooms_g.Description = GARDEN_ROOMS_WALL_MATERIAL
wall_garden_partition_g = ground.wall(
    (HOUSE_WIDTH/2, GARDEN_ROOMS_WALL_Y+GARDEN_ROOMS_WALL_THICKNESS),
    (HOUSE_WIDTH/2, HOUSE_DEPTH-BACK_WALL_THICKNESS),
    wall_type=garden_partition_wall, height=ground_floor_height,
)
wall_garden_partition_g.Description = GARDEN_ROOMS_WALL_MATERIAL
wall_third_room_g = ground.wall(
    (THIRD_ROOM_WALL_X, FRONT_WALL_THICKNESS), (THIRD_ROOM_WALL_X, GARDEN_ROOMS_WALL_Y),
    wall_type=mid_wall_type, height=ground_floor_height,
)
wall_third_room_g.Name = "Hallway - Pokoj 3 lower wall"
# Keep the room-facing surfaces fixed when replacing the recess walls with SDK.
wall_third_room_return_g = ground.wall(
    (THIRD_ROOM_NARROW_WALL_X-DRY_WALL_WIDTH, THIRD_ROOM_STEP_Y+DRY_WALL_WIDTH/2),
    (THIRD_ROOM_WALL_X-MID_WALL_THICKNESS, THIRD_ROOM_STEP_Y+DRY_WALL_WIDTH/2),
    wall_type=dry_wall, height=ground_floor_height,
)
wall_third_room_return_g.Name = "Hallway - Pokoj 3 wall return"
wall_third_room_top_g = ground.wall(
    (THIRD_ROOM_NARROW_WALL_X-DRY_WALL_WIDTH/2, THIRD_ROOM_STEP_Y+DRY_WALL_WIDTH),
    (THIRD_ROOM_NARROW_WALL_X-DRY_WALL_WIDTH/2, GARDEN_ROOMS_WALL_Y),
    wall_type=dry_wall, height=ground_floor_height,
)
wall_third_room_top_g.Name = "Hallway - Pokoj 3 upper wall"
wall_stairway_g = ground.wall(
    (STAIRWAY_WALL_X, FRONT_WALL_THICKNESS), (STAIRWAY_WALL_X, GARDEN_ROOMS_WALL_Y),
    wall_type=mid_wall_type, height=ground_floor_height,
)
wall_stairway_g.Name = "Stairway - hallway and bathroom wall"
wall_bathroom_partition_g = ground.wall(
    (BATHROOM_LEFT_X, BATHROOM_PARTITION_Y+DRY_WALL_WIDTH/2),
    (BATHROOM_RIGHT_X, BATHROOM_PARTITION_Y+DRY_WALL_WIDTH/2),
    wall_type=dry_wall, height=ground_floor_height,
)
wall_bathroom_partition_g.Name = "Hallway - bathroom SDK wall"
wall_hallway_hydrobox_g = ground.wall(
    (HALLWAY_HYDROBOX_WALL_LEFT_X, HALLWAY_HYDROBOX_WALL_STREET_Y+DRY_WALL_WIDTH/2),
    (BATHROOM_RIGHT_X, HALLWAY_HYDROBOX_WALL_STREET_Y+DRY_WALL_WIDTH/2),
    wall_type=dry_wall, height=ground_floor_height,
)
wall_hallway_hydrobox_g.Name = "Hallway - reinforced SDK hydrobox support wall"
wall_hallway_hydrobox_g.Description = "SDK 100 mm se zesíleným rámem a podkladem pro zavěšení hydroboxu a akumulační nádoby 51 l"
stairway_opening = wall_stairway_g.add_opening(
    name="Hallway - stairway opening",
    at=STAIRWAY_OPENING_FRONT_Y-wall_stairway_g.start[1],
    width=HALLWAY_OPENING_LENGTH,
    height=ground_floor_height-HALLWAY_OPENING_TOP_GAP,
)
bathroom_left_opening = wall_third_room_g.add_opening(
    name="Hallway - bathroom left wall opening",
    at=THIRD_ROOM_OPENING_START_Y-wall_third_room_g.start[1],
    width=THIRD_ROOM_OPENING_LENGTH,
    height=ground_floor_height-HALLWAY_OPENING_TOP_GAP,
)
entrance_door = wall_west_g.add_door(
    name="Entrance door",
    at=ENTRANCE_OPENING_AT-wall_west_g.start[1],
    opening_width=ENTRANCE_OPENING_WIDTH,
    width=ENTRANCE_DOOR_WIDTH,
    height=ENTRANCE_DOOR_HEIGHT,
    opening_height=ENTRANCE_OPENING_TOP_HEIGHT,
    clear_height=ENTRANCE_CLEAR_HEIGHT,
    sill_height=GROUND_FLOOR_THICKNESS,
    operation="SINGLE_SWING_RIGHT",
)
pokoj1_door = wall_garden_rooms_g.add_door(
    name="Pokoj 1 door",
    at=(HOUSE_WIDTH/2-GARDEN_DOOR_CENTER_CLEARANCE
        -ROOM_DOOR_OPENING_WIDTH-wall_garden_rooms_g.start[0]),
    opening_width=ROOM_DOOR_OPENING_WIDTH,
    width=ROOM_DOOR_WIDTH,
    height=ROOM_DOOR_HEIGHT,
    clear_height=ROOM_DOOR_CLEAR_HEIGHT,
    sill_height=0,
    operation="SINGLE_SWING_RIGHT",
)
pokoj2_door = wall_garden_rooms_g.add_door(
    name="Pokoj 2 door",
    at=HOUSE_WIDTH/2+GARDEN_DOOR_CENTER_CLEARANCE-wall_garden_rooms_g.start[0],
    opening_width=ROOM_DOOR_OPENING_WIDTH,
    width=ROOM_DOOR_WIDTH,
    height=ROOM_DOOR_HEIGHT,
    clear_height=ROOM_DOOR_CLEAR_HEIGHT,
    sill_height=0,
    operation="SINGLE_SWING_LEFT",
)
pokoj3_door = wall_third_room_top_g.add_door(
    name="Pokoj 3 door",
    at=wall_third_room_top_g.length-THIRD_ROOM_DOOR_GARDEN_CLEARANCE-ROOM_DOOR_OPENING_WIDTH,
    opening_width=ROOM_DOOR_OPENING_WIDTH,
    width=ROOM_DOOR_WIDTH,
    height=ROOM_DOOR_HEIGHT,
    clear_height=ROOM_DOOR_CLEAR_HEIGHT,
    sill_height=0,
    operation="SINGLE_SWING_RIGHT",
)
bathroom_door = wall_bathroom_partition_g.add_door(
    name="Koupelna door",
    at=BATHROOM_DOOR_SIDE_CLEARANCE,
    opening_width=BATHROOM_DOOR_OPENING_WIDTH,
    width=BATHROOM_DOOR_WIDTH,
    height=ROOM_DOOR_HEIGHT,
    clear_height=ROOM_DOOR_CLEAR_HEIGHT,
    sill_height=0,
    operation="SINGLE_SWING_LEFT",
    reverse_swing=False,  # Open into the hallway, keeping the small bathroom clear.
)
ground_load_bearing_walls = (
    wall_front_g, wall_west_g, wall_back_g, wall_east_g, wall_garden_rooms_g, wall_third_room_g,
    wall_stairway_g, wall_garden_partition_g,
)
# Apply the base course to all ground-floor masonry walls.
# Add subsequent ground-floor walls above this common finishing pass.
for wall in ground.walls:
    load_bearing = wall in ground_load_bearing_walls
    role = "load bearing" if load_bearing else "partition"
    material_set = ifcopenshell.util.element.get_material(wall, should_skip_usage=True)
    wall_material = material_set.MaterialLayers[0].Material.Name
    if wall_material in ("Brick", GARDEN_ROOMS_WALL_MATERIAL):
        layers = [
            (GROUND_WALL_BASE_COURSE_MATERIAL, GROUND_WALL_BASE_COURSE_HEIGHT),
            (wall_material, wall.height-GROUND_WALL_BASE_COURSE_HEIGHT),
        ]
        masonry_name = "VPC" if wall_material == "Brick" else wall_material
        if wall_material == GARDEN_ROOMS_WALL_MATERIAL:
            wall.Description = GARDEN_ROOMS_WALL_MATERIAL
        wall.set_vertical_material_layers(
            layers,
            type_name=(f"Ground {role} wall - {wall_material} - Liapor base course"
                       if wall_material == GARDEN_ROOMS_WALL_MATERIAL else
                       f"Ground {role} wall - {masonry_name} {wall.thickness*1000:g} mm - Liapor base course"),
        )
    common = ifcopenshell.api.pset.add_pset(house.model, product=wall, name="Pset_WallCommon")
    ifcopenshell.api.pset.edit_pset(house.model, pset=common, properties={"LoadBearing": load_bearing})

# Retain basement supports independently when changing the masonry above.
basement_walls = []
basement_wall_corners = []
basement_wall_footprints = []
basement_source_walls = tuple(
    wall for wall in ground.walls
    if wall not in (wall_third_room_return_g, wall_third_room_top_g,
                    wall_bathroom_partition_g, wall_hallway_hydrobox_g)
)
for source in basement_source_walls:
    wall_type = basement_wall_type
    thickness = BASEMENT_WALL_THICKNESS
    tangent = (np.asarray(source.end)-source.start)/source.length
    normal = np.array((-tangent[1], tangent[0]))
    centre_offset = source.body_offset+source.thickness/2
    reference_thickness = source.thickness
    reference_start, reference_end = np.asarray(source.start).copy(), np.asarray(source.end).copy()
    if source in (wall_front_g, wall_back_g):
        reference_thickness = BWT
        centre_offset = BWT/2
        # Keep basement supports independent of the above-ground corner joints.
        reference_start[0], reference_end[0] = (
            (0, HOUSE_WIDTH) if source == wall_front_g else (HOUSE_WIDTH, 0)
        )
    elif source == wall_garden_rooms_g:
        reference_thickness = INNER_BWT
    elif source == wall_garden_partition_g:
        reference_start[1] = GARDEN_ROOMS_WALL_CENTER_Y+INNER_BWT/2
        reference_end[1] = HOUSE_DEPTH-BWT
    elif source == wall_west_g:
        reference_start[1] = BWT
        reference_end[1] = HOUSE_DEPTH-BWT
    elif source == wall_east_g:
        reference_start[1] = HOUSE_DEPTH-BWT
        reference_end[1] = BWT
    elif source in (wall_third_room_g, wall_stairway_g):
        reference_thickness = INNER_BWT
        reference_start[1] = BWT
        reference_end[1] = GARDEN_ROOMS_WALL_CENTER_Y-INNER_BWT/2
    # Retain the garden-room basement support's endpoints independently of
    # the thinner load-bearing wall above.
    # Front/back walls span to the outside faces of the 300 mm side walls.
    end_thickness = BASEMENT_WALL_THICKNESS if source in (wall_front_g, wall_back_g) else thickness
    extension = (0 if source == wall_garden_partition_g
                 else max(0, (end_thickness-reference_thickness)/2))
    start = reference_start+normal*centre_offset-tangent*extension
    end = reference_end+normal*centre_offset+tangent*extension
    wall = basement.wall(
        tuple(float(v) for v in start), tuple(float(v) for v in end),
        wall_type=wall_type, height=BASEMENT_WALL_HEIGHT,
    )
    wall.Name = f"Basement - {source.Name}"
    object.__setattr__(wall, "source_wall", source)
    common = ifcopenshell.api.pset.add_pset(house.model, product=wall, name="Pset_WallCommon")
    ifcopenshell.api.pset.edit_pset(house.model, pset=common, properties={"LoadBearing": True})
    provenance = ifcopenshell.api.pset.add_pset(house.model, product=wall, name="BBIM_BasementWall")
    ifcopenshell.api.pset.edit_pset(house.model, pset=provenance, properties={"SourceWall": source.GlobalId})
    basement_walls.append(wall)
    basement_wall_footprints.append(Polygon((
        start-normal*thickness/2,
        end-normal*thickness/2,
        end+normal*thickness/2,
        start+normal*thickness/2,
    )))
    for point in (start, end):
        for sign in (-1, 1):
            basement_wall_corners.append(point+sign*normal*thickness/2)
basement_walls = tuple(basement_walls)

# One continuous slab covers the full outer footprint of the thicker walls.
basement_plan_min = np.min(basement_wall_corners, axis=0)
basement_plan_max = np.max(basement_wall_corners, axis=0)
# Rooms and floor layers follow the clear spaces between the basement walls.
basement_clear_floor = box(*basement_plan_min, *basement_plan_max).difference(
    unary_union(basement_wall_footprints),
)
basement_room_regions = (
    (basement_clear_floor,) if basement_clear_floor.geom_type == "Polygon"
    else tuple(basement_clear_floor.geoms)
)
basement_rooms = []
for index, region in enumerate(sorted(
    (region for region in basement_room_regions if region.area > 1e-8),
    key=lambda region: (-round(region.centroid.y, 8), region.centroid.x),
), 1):
    center = region.representative_point()
    name = "Skladovací prostor"
    if center.y < GARDEN_ROOMS_WALL_Y and center.x < THIRD_ROOM_WALL_X:
        name = "Garáž"
    elif index == 5:
        name = "Schodiště"
    basement_rooms.append(dict(identifier=f"S.{index:02d}", name=name, region=region))
basement_base_plate = basement.floor_layer(
    "Foundation base plate",
    outline=(
        (float(basement_plan_min[0]), float(basement_plan_min[1])),
        (float(basement_plan_max[0]), float(basement_plan_min[1])),
        (float(basement_plan_max[0]), float(basement_plan_max[1])),
        (float(basement_plan_min[0]), float(basement_plan_max[1])),
    ),
    thickness=BASEMENT_SLAB_THICKNESS, start_height=-BASEMENT_SLAB_THICKNESS,
    kind="BASESLAB", load_bearing=True,
    buildup_material="Base plate concrete", color="#b8b8b8",
)
# Resolve each host from its ground-floor source; room extents stay separate
# from the circulation openings so the five room identifiers remain stable.
basement_walls_by_source = {wall.source_wall: wall for wall in basement_walls}
basement_rooms_by_id = {room["identifier"]: room["region"] for room in basement_rooms}


def basement_floor_height_at(x, y):
    """Finished floor at a plan location, keeping the three room levels distinct."""
    point = Point(x, y)
    room_id = min(basement_rooms_by_id, key=lambda identifier: basement_rooms_by_id[identifier].distance(point))
    return BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS[room_id]


wall_basement_s03_s04 = basement_walls_by_source[wall_third_room_g]
wall_basement_s04_s05 = basement_walls_by_source[wall_stairway_g]
wall_basement_garden_rooms = basement_walls_by_source[wall_garden_rooms_g]
wall_basement_s01_s02 = basement_walls_by_source[wall_garden_partition_g]
wall_basement_front = basement_walls_by_source[wall_front_g]
wall_basement_east = basement_walls_by_source[wall_east_g]
wall_basement_west = basement_walls_by_source[wall_west_g]
wall_basement_back = basement_walls_by_source[wall_back_g]

# Wall-centre rectangles position the ceiling layouts independently of wall
# thickness. Actual room faces determine block offsets and physical bearings.
layout_east = float(wall_body_centreline_point(wall_basement_east)[0])
layout_west = float(wall_body_centreline_point(wall_basement_west)[0])
layout_front = float(wall_body_centreline_point(wall_basement_front)[1])
layout_back = float(wall_body_centreline_point(wall_basement_back)[1])
layout_garden_divider = float(wall_body_centreline_point(wall_basement_garden_rooms)[1])
layout_garden_partition = float(wall_body_centreline_point(wall_basement_s01_s02)[0])
layout_middle = float(wall_body_centreline_point(wall_basement_s03_s04)[0])
layout_stairway = float(wall_body_centreline_point(wall_basement_s04_s05)[0])
basement_ceiling_layout_bounds = {
    "S.01": (layout_east, layout_garden_divider, layout_garden_partition, layout_back),
    "S.02": (layout_garden_partition, layout_garden_divider, layout_west, layout_back),
    "S.03": (layout_east, layout_front, layout_middle, layout_garden_divider),
    "S.04": (layout_middle, layout_front, layout_stairway, layout_garden_divider),
    "S.05": (layout_stairway, layout_front, layout_west, layout_garden_divider),
}
basement_garden_wall_inner_y = basement_rooms_by_id["S.04"].bounds[3]
basement_s04_x0, _, basement_s04_x1, _ = basement_rooms_by_id["S.04"].bounds
basement_s05_x0, _, basement_s05_x1, _ = basement_rooms_by_id["S.05"].bounds
basement_s05_front_door = wall_basement_front.add_door(
    name="Basement front door S.05",
    at=basement_s04_x0+BASEMENT_FRONT_DOOR_GARAGE_WALL_CLEARANCE-wall_basement_front.start[0],
    width=0.9, opening_width=BASEMENT_OPENING_WIDTH,
    height=BASEMENT_OPENING_TOP_HEIGHT, sill_height=BASEMENT_FLOOR_THICKNESS,
    operation="SINGLE_SWING_RIGHT",
)

# Align the two S.04 side-wall openings at the same Y, measured from the
# garden divider. Keep the existing S.03–S.04 opening when adding its door.
basement_s04_side_door_start_y = (
    basement_garden_wall_inner_y-BASEMENT_S04_S05_DIVIDER_CLEARANCE-BASEMENT_OPENING_WIDTH
)
basement_s03_s04_door = wall_basement_s03_s04.add_door(
    name="Basement door S.03 - S.04",
    at=basement_s04_side_door_start_y-wall_basement_s03_s04.start[1],
    width=.9, opening_width=BASEMENT_OPENING_WIDTH,
    height=BASEMENT_OPENING_TOP_HEIGHT, sill_height=BASEMENT_FLOOR_THICKNESS,
    operation="SINGLE_SWING_RIGHT",
	reverse_swing=True,
)
basement_garage_opening = basement_s03_s04_door.FillsVoids[0].RelatingOpeningElement
basement_s01_s03_end_x = min(basement_rooms_by_id["S.01"].bounds[2], basement_rooms_by_id["S.03"].bounds[2])
basement_s01_s03_door = wall_basement_garden_rooms.add_door(
    name="Basement door S.01 - S.03",
    at=basement_s01_s03_end_x-BASEMENT_S01_S03_MIDDLE_CLEARANCE-BASEMENT_OPENING_WIDTH-wall_basement_garden_rooms.start[0],
    width=0.9, opening_width=BASEMENT_OPENING_WIDTH,
    height=BASEMENT_OPENING_TOP_HEIGHT, sill_height=BASEMENT_FLOOR_THICKNESS,
    operation="SINGLE_SWING_LEFT",
)
for door in (basement_s01_s03_door, basement_s03_s04_door):
    door.Description = "Dveřní samozavírač; obvodové a spodní těsnění; bez větrací mřížky"
    common = ifcopenshell.api.pset.add_pset(house.model, product=door, name="Pset_DoorCommon")
    ifcopenshell.api.pset.edit_pset(house.model, pset=common, properties={"SelfClosing": True})
    sealing = ifcopenshell.api.pset.add_pset(house.model, product=door, name="BasementDoorSealing")
    ifcopenshell.api.pset.edit_pset(house.model, pset=sealing, properties={
        "PerimeterSeals": True, "BottomSeal": True, "VentilationGrille": False,
    })
basement_stairway_door = wall_basement_s04_s05.add_door(
    name="Basement door S.04 - S.05",
    at=basement_s04_side_door_start_y-wall_basement_s04_s05.start[1],
    width=.9, opening_width=BASEMENT_OPENING_WIDTH,
    height=BASEMENT_OPENING_TOP_HEIGHT, sill_height=BASEMENT_ROOM_FLOOR_THICKNESSES["S.05"],
    operation="SINGLE_SWING_RIGHT",
	reverse_swing=True,
)
basement_stairway_opening = basement_stairway_door.FillsVoids[0].RelatingOpeningElement
basement_stair_room_x0, _, basement_stair_room_x1, _ = basement_rooms_by_id["S.05"].bounds
basement_garden_door = wall_basement_garden_rooms.add_door(
    name="Basement door S.02 - S.05",
    at=basement_stair_room_x1-BASEMENT_S02_S05_WEST_CLEARANCE-BASEMENT_OPENING_WIDTH-wall_basement_garden_rooms.start[0],
    width=.9, opening_width=BASEMENT_OPENING_WIDTH,
    height=BASEMENT_OPENING_TOP_HEIGHT, sill_height=BASEMENT_ROOM_FLOOR_THICKNESSES["S.05"],
    operation="SINGLE_SWING_RIGHT",
)
basement_garden_opening = basement_garden_door.FillsVoids[0].RelatingOpeningElement
for door in (basement_stairway_door, basement_garden_door):
    door.Description = "Tepelněizolační dveře Ud <= 1,20 W/(m².K) včetně rámu; obvodové a spodní těsnění"
_, basement_garden_room_y0, _, basement_garden_room_y1 = basement_rooms_by_id["S.01"].bounds
basement_storage_opening = wall_basement_s01_s02.add_opening(
    name="Basement opening S.01 - S.02",
    at=basement_garden_room_y0+BASEMENT_S01_S02_DIVIDER_CLEARANCE-wall_basement_s01_s02.start[1],
    width=BASEMENT_OPENING_WIDTH,
    height=BASEMENT_OPENING_TOP_HEIGHT, sill_height=BASEMENT_FLOOR_THICKNESS,
)

# Keep the masonry room bounds above: ceiling bearings, stairs and footings
# must not move when a non-load-bearing finish is added to a cold room.
basement_lining_type = house.wall_type(
    "Basement lining - 100+50 mm mineral wool and 12.5 mm plasterboard",
    layers=["axis", ("Basement lining mineral wool", BASEMENT_LINING_CONTINUOUS_WOOL),
            ("Basement lining mineral wool", BASEMENT_LINING_FRAMED_WOOL),
            ("SDK", BASEMENT_LINING_BOARD)], color="#ffffff",
)
_s04 = basement_rooms_by_id["S.04"].bounds
_s02 = basement_rooms_by_id["S.02"].bounds
_chimney_right = CHIMNEY_CENTER[0]+CHIMNEY_SIZE[0]/2+BASEMENT_LINING_CHIMNEY_CLEARANCE
basement_lining_specs = (
    ("S.04 right", "S.04", wall_basement_s04_s05,
     (_s04[2], _s04[3]), (_s04[2], _s04[1])),
    ("S.04 garden return", "S.04", wall_basement_garden_rooms,
     (_chimney_right, _s04[3]), (_s04[2]-BASEMENT_LINING_THICKNESS, _s04[3])),
    ("S.02 street", "S.02", wall_basement_garden_rooms,
     (_s02[2], _s02[1]), (_s02[0], _s02[1])),
)
basement_insulated_linings = []
basement_lining_footprints = []
for label, room_id, host, start, end in basement_lining_specs:
    lining = basement.wall(
        start, end, wall_type=basement_lining_type,
        start_height=BASEMENT_WATERPROOFING_THICKNESS,
        height=BASEMENT_FINISHED_CEILING_Z-(basement.elevation+BASEMENT_WATERPROOFING_THICKNESS),
    )
    lining.Name = f"Insulated lining {label}"
    lining.Description = (
        "100 mm continuous mineral wool + CW 50 frame filled with 50 mm wool; "
        "12.5 mm plasterboard; no cold-side vapour barrier. "
        "Framing is specified, not individually modelled."
    )
    common = ifcopenshell.api.pset.add_pset(house.model, product=lining, name="Pset_WallCommon")
    ifcopenshell.api.pset.edit_pset(house.model, pset=common, properties={"LoadBearing": False})
    direction = (np.asarray(end)-start)/lining.length
    right_normal = np.array((direction[1], -direction[0]))
    footprint = Polygon((start, end,
                         tuple(np.asarray(end)+right_normal*BASEMENT_LINING_THICKNESS),
                         tuple(np.asarray(start)+right_normal*BASEMENT_LINING_THICKNESS)))
    host_direction = (np.asarray(host.end)-host.start)/host.length
    # Repeat the host's openings through the complete lining, including its head.
    for first, last, bottom, top in host._openings:
        distances = sorted(float((np.asarray(host.start)+distance*host_direction-start)@direction)
                           for distance in (first, last))
        first, last = max(0., distances[0]), min(lining.length, distances[1])
        if last-first > 1e-8:
            lining.add_opening(at=first, width=last-first, sill_height=bottom, height=top,
                               name=f"{lining.Name} opening")
    basement_insulated_linings.append(lining)
    basement_lining_footprints.append((room_id, footprint))
basement_insulated_linings = tuple(basement_insulated_linings)
basement_finished_room_regions = {
    identifier: region.difference(unary_union([
        footprint for room_id, footprint in basement_lining_footprints if room_id == identifier
    ]))
    for identifier, region in basement_rooms_by_id.items()
}
for room in basement_rooms:
    room["region"] = basement_finished_room_regions[room["identifier"]]
basement_room_floors = tuple(
    basement.floor_layer(
        room["name"], room_id=room["identifier"],
        outline=tuple(room["region"].exterior.coords)[:-1],
        start_height=BASEMENT_WATERPROOFING_THICKNESS,
        thickness=sum(thickness for _, thickness in BASEMENT_ROOM_FLOOR_LAYERS[room["identifier"]]),
        insulation_thickness=(BASEMENT_ROOM_FLOOR_LAYERS[room["identifier"]][0][1]
                              if room["identifier"] != "S.03" else 0),
        insulation_material=(BASEMENT_ROOM_FLOOR_LAYERS[room["identifier"]][0][0]
                             if room["identifier"] != "S.03" else None),
        buildup_material=BASEMENT_ROOM_FLOOR_LAYERS[room["identifier"]][-1][0], color="#b8b8b8",
    )
    for room in basement_rooms
)
basement_floor_waterproofing = tuple(
    basement.floor_layer(
        f"Floor waterproofing {room['identifier']}",
        outline=tuple(basement_rooms_by_id[room["identifier"]].exterior.coords)[:-1],
        thickness=BASEMENT_WATERPROOFING_THICKNESS,
        buildup_material="Waterproofing", color="#333333",
    )
    for room in basement_rooms
)
for floor in basement_room_floors:
    if floor.room_id == "S.05":
        floor.Description = (
            "80 mm floor-grade PIR, lambda_D <= 0.023 W/(m K), compression >= 200 kPa; "
            "20 mm gypsum-fibre dry-floor element, e.g. Rigidur E20; "
            "non-load-bearing build-up over the concrete foundation slab."
        )
basement_garage_x0, _, basement_garage_x1, _ = basement_rooms_by_id["S.03"].bounds
garage_front_opening = wall_basement_front.add_opening(
    name="Garage front opening",
    at=basement_garage_x0+GARAGE_FRONT_OPENING_SIDE_CLEARANCE-wall_basement_front.start[0],
    width=GARAGE_FRONT_OPENING_WIDTH,
    height=GARAGE_FRONT_OPENING_TOP_HEIGHT, sill_height=BASEMENT_ROOM_FLOOR_THICKNESSES["S.03"],
)
garage_front_door = wall_basement_front.add_garage_door(
    garage_front_opening, name="Garage sectional door", color="#ffffff",
)
heat_pump = basement.furniture(
    "Tepelné\nČerpadlo", kind="USERDEFINED", size=HEAT_PUMP_SIZE, color="#ffffff",
    center=HEAT_PUMP_CENTER,
    start_height=earth_to_z(TERRAIN_STREET_EAST_ELEVATION)+HEAT_PUMP_GROUND_CLEARANCE-basement.elevation,
)
heat_pump.Description = "LG THERMA V HU071MR U44, 7 kW R32 refrigerant split, single-phase 230 V; hydrobox HN091MR NK5"
# Per-wall (width, height) overrides in metres; other strips keep the defaults.
foundation_footing_dimensions = {
    wall_basement_east: (0.9, 0.60),
    wall_basement_west: (0.8, 0.60),
    wall_basement_back: (0.8, 0.60),
    wall_basement_s03_s04: (0.9, 0.60),
    wall_basement_s04_s05: (0.9, 0.60),
    wall_basement_front: (0.8, 0.60),
    wall_basement_garden_rooms: (0.70, 0.60),
    wall_basement_s01_s02: (0.60, 0.60),
}
foundation_footings = []
for source_wall in basement_walls:
    footer_width, footer_height = foundation_footing_dimensions.get(
        source_wall, (FOUNDATION_FOOTING_WIDTH, FOUNDATION_FOOTING_HEIGHT),
    )
    foundation_footings.extend(foundation.add_strip_footings_from(
        basement, source_walls=(source_wall,), width=footer_width, height=footer_height,
        start_height=0, material="Concrete", color="#969696",
    ))
foundation_footings = tuple(foundation_footings)
footings_by_source_wall = {
    ifcopenshell.util.element.get_pset(footing, "BBIM_StripFooting", "SourceWall"): footing
    for footing in foundation_footings
}
# Square all outside corners: front/back ends reach the side strips' outside
# faces, and the side strips reach the front/back strips' outside faces.
front_bounds = strip_footing_footprint(footings_by_source_wall[wall_basement_front.GlobalId]).bounds
back_bounds = strip_footing_footprint(footings_by_source_wall[wall_basement_back.GlobalId]).bounds
east_bounds = strip_footing_footprint(footings_by_source_wall[wall_basement_east.GlobalId]).bounds
west_bounds = strip_footing_footprint(footings_by_source_wall[wall_basement_west.GlobalId]).bounds
for wall, footprint, axis in (
    (wall_basement_front, box(east_bounds[0], front_bounds[1], west_bounds[2], front_bounds[3]), 0),
    (wall_basement_back, box(east_bounds[0], back_bounds[1], west_bounds[2], back_bounds[3]), 0),
    (wall_basement_east, box(east_bounds[0], front_bounds[1], east_bounds[2], back_bounds[3]), 1),
    (wall_basement_west, box(west_bounds[0], front_bounds[1], west_bounds[2], back_bounds[3]), 1),
):
    footing = footings_by_source_wall[wall.GlobalId]
    properties = ifcopenshell.util.element.get_pset(footing, "BBIM_StripFooting")
    ifcopenshell.api.pset.edit_pset(house.model, pset=house.model.by_id(properties["id"]), properties={
        "Footprint": json.dumps(tuple(footprint.exterior.coords)[:-1]),
        "Length": footprint.bounds[axis+2]-footprint.bounds[axis],
    })
# Reference bottoms for the default height; individual footing heights grow
# downward from the same tops (the plate underside, or the lowered street top).
FOUNDATION_HEIGHT_MAP = FoundationHeightMap((
    (0.0, FOUNDATION_FOOTING_BOTTOM_Z-FOUNDATION_STREET_STEP_DROP),
    (FOUNDATION_STREET_STEP_Y, FOUNDATION_FOOTING_BOTTOM_Z),
))
step_strip_footings(
    foundation, foundation_footings, height_map=FOUNDATION_HEIGHT_MAP,
    reference_height=FOUNDATION_FOOTING_HEIGHT,
)
foundation_footing_properties = tuple(
    ifcopenshell.util.element.get_pset(footing, "BBIM_StripFooting")
    for footing in foundation_footings
)
foundation_lowest_footing_bottom_z = min(p["MinimumBottomZ"] for p in foundation_footing_properties)
foundation_normal_footing_bottom_z = min(
    json.loads(p["HeightMap"])[-1][1] for p in foundation_footing_properties
)
east_footing = next(
    footing for footing in foundation_footings
    if ifcopenshell.util.element.get_pset(footing, "BBIM_StripFooting", "SourceWall")
       == wall_basement_east.GlobalId
)
west_footing = next(
    footing for footing in foundation_footings
    if ifcopenshell.util.element.get_pset(footing, "BBIM_StripFooting", "SourceWall")
       == wall_basement_west.GlobalId
)
front_footing = next(
    footing for footing in foundation_footings
    if ifcopenshell.util.element.get_pset(footing, "BBIM_StripFooting", "SourceWall")
       == wall_basement_front.GlobalId
)
front_footing_top_z = ifcopenshell.util.element.get_pset(front_footing, "BBIM_StripFooting", "TopZ")
zz_cut = CutDefinition(
    start=(float(wall_body_centreline_point(wall_basement_east)[0])-0.05, -1.5),
    end=(float(wall_body_centreline_point(wall_basement_east)[0])-0.05, HOUSE_DEPTH+1.5),
    identifier="Z", direction=-1,  # From east, looking west (+X).
)


def add_foundation_wall_below_base_plate(source_wall, start, end, bottom_z, name):
    wall = foundation.wall(
        start, end, wall_type=ifcopenshell.util.element.get_type(source_wall),
        start_height=bottom_z-foundation.elevation,
        height=BASEMENT_SLAB_BOTTOM_Z-bottom_z,
    )
    wall.Name = name
    for pset_name, properties in (
        ("Pset_WallCommon", {"LoadBearing": True}),
        ("BBIM_FoundationWall", {
            "SourceWall": source_wall.GlobalId,
            "BottomZ": bottom_z, "TopZ": BASEMENT_SLAB_BOTTOM_Z,
            "Thickness": source_wall.thickness,
        }),
    ):
        pset = ifcopenshell.api.pset.add_pset(house.model, product=wall, name=pset_name)
        ifcopenshell.api.pset.edit_pset(house.model, pset=pset, properties=properties)
    return wall


foundation_front_wall = add_foundation_wall_below_base_plate(
    wall_basement_front, wall_basement_front.start, wall_basement_front.end,
    front_footing_top_z, "Foundation wall below basement front wall",
)
foundation_walls_below_base_plate = [foundation_front_wall]
front_foundation_inside_y = (
    wall_basement_front.start[1]+wall_basement_front.body_offset+wall_basement_front.thickness
)
# Clip the four returns to the front wall's inside face, avoiding overlapping
# wall volumes at the corners. Only lowered footing bands need infill walls.
for source_wall in (wall_basement_east, wall_basement_west,
                    wall_basement_s03_s04, wall_basement_s04_s05):
    y0, y1 = sorted((source_wall.start[1], source_wall.end[1]))
    y0 = max(y0, front_foundation_inside_y)
    footing_properties = ifcopenshell.util.element.get_pset(
        footings_by_source_wall[source_wall.GlobalId], "BBIM_StripFooting",
    )
    footing_map = FoundationHeightMap(json.loads(footing_properties["HeightMap"]))
    for band_start, band_end, footing_bottom_z in footing_map.bands(y0, y1):
        wall_bottom_z = footing_bottom_z+footing_properties["Height"]
        if wall_bottom_z >= BASEMENT_SLAB_BOTTOM_Z-1e-9:
            continue
        start, end = list(source_wall.start), list(source_wall.end)
        start[1], end[1] = ((band_start, band_end) if start[1] < end[1]
                           else (band_end, band_start))
        foundation_walls_below_base_plate.append(add_foundation_wall_below_base_plate(
            source_wall, tuple(start), tuple(end), wall_bottom_z,
            f"Foundation wall below {source_wall.Name} at street step",
        ))
foundation_walls_below_base_plate = tuple(foundation_walls_below_base_plate)
print(
    "Foundation footing bottom below ground-floor finished floor: "
    f"{ground.elevation+GROUND_FLOOR_THICKNESS-foundation_normal_footing_bottom_z:.3f} m"
)

floor_layer_settings = dict(
    thickness=GROUND_FLOOR_THICKNESS,
    insulation_thickness=GROUND_FLOOR_INSULATION_THICKNESS,
    insulation_material=FLOOR_INSULATION_MATERIAL,
    buildup_material=FLOOR_BUILDUP_MATERIAL,
    color="#ffff80",
)
pokoj1 = ground.floor_layer(
    "Pokoj 1", room_id="0.01",
    outline=(
        (BWT, GARDEN_ROOMS_WALL_Y+GARDEN_ROOMS_WALL_THICKNESS),
        (HOUSE_WIDTH/2-GARDEN_PARTITION_THICKNESS/2, GARDEN_ROOMS_WALL_Y+GARDEN_ROOMS_WALL_THICKNESS),
        (HOUSE_WIDTH/2-GARDEN_PARTITION_THICKNESS/2, HOUSE_DEPTH-BACK_WALL_THICKNESS),
        (BWT, HOUSE_DEPTH-BACK_WALL_THICKNESS),
    ),
    **floor_layer_settings,
)
pokoj2 = ground.floor_layer(
    "Pokoj 2", room_id="0.02",
    outline=(
        (HOUSE_WIDTH/2+GARDEN_PARTITION_THICKNESS/2, GARDEN_ROOMS_WALL_Y+GARDEN_ROOMS_WALL_THICKNESS),
        (HOUSE_WIDTH-BWT, GARDEN_ROOMS_WALL_Y+GARDEN_ROOMS_WALL_THICKNESS),
        (HOUSE_WIDTH-BWT, HOUSE_DEPTH-BACK_WALL_THICKNESS),
        (HOUSE_WIDTH/2+GARDEN_PARTITION_THICKNESS/2, HOUSE_DEPTH-BACK_WALL_THICKNESS),
    ),
    **floor_layer_settings,
)
pokoj3 = ground.floor_layer(
    "Pokoj 3", room_id="0.03",
    outline=(
        (BWT, FRONT_WALL_THICKNESS), (THIRD_ROOM_WALL_X-MID_WALL_THICKNESS, FRONT_WALL_THICKNESS),
        (THIRD_ROOM_WALL_X-MID_WALL_THICKNESS, THIRD_ROOM_STEP_Y),
        (THIRD_ROOM_NARROW_WALL_X-DRY_WALL_WIDTH, THIRD_ROOM_STEP_Y),
        (THIRD_ROOM_NARROW_WALL_X-DRY_WALL_WIDTH, GARDEN_ROOMS_WALL_Y), (BWT, GARDEN_ROOMS_WALL_Y),
    ),
    **floor_layer_settings,
)
# Follow the bathroom partition; extend under the stairs after defining S.05's ceiling.
hallway_front_y = BATHROOM_PARTITION_Y+DRY_WALL_WIDTH
hallway_outline = box(
    THIRD_ROOM_WALL_X, hallway_front_y, HOUSE_WIDTH-BWT, GARDEN_ROOMS_WALL_Y,
).union(box(
    THIRD_ROOM_NARROW_WALL_X, THIRD_ROOM_STEP_Y+DRY_WALL_WIDTH,
    THIRD_ROOM_WALL_X, GARDEN_ROOMS_WALL_Y,
))
for wall_start_y, wall_end_y in (
    (hallway_front_y, STAIRWAY_OPENING_FRONT_Y),
    (STAIRWAY_OPENING_FRONT_Y+HALLWAY_OPENING_LENGTH, GARDEN_ROOMS_WALL_Y),
):
    if wall_end_y > wall_start_y:
        hallway_outline = hallway_outline.difference(box(
            BATHROOM_RIGHT_X, wall_start_y, STAIRWAY_WALL_X, wall_end_y,
        ))
hallway_outline = hallway_outline.difference(box(
    HALLWAY_HYDROBOX_WALL_LEFT_X, HALLWAY_HYDROBOX_WALL_STREET_Y,
    BATHROOM_RIGHT_X, HALLWAY_HYDROBOX_WALL_STREET_Y+DRY_WALL_WIDTH,
))
koupelna = ground.floor_layer(
    "Koupelna", room_id="0.05",
    outline=(
        (BATHROOM_LEFT_X, FRONT_WALL_THICKNESS), (BATHROOM_RIGHT_X, FRONT_WALL_THICKNESS),
        (BATHROOM_RIGHT_X, BATHROOM_PARTITION_Y), (BATHROOM_LEFT_X, BATHROOM_PARTITION_Y),
    ),
    **floor_layer_settings,
)

# The back wall runs toward decreasing X: `at` is measured from its right end.
window_pokoj1 = wall_back_g.add_window(
    name="Pokoj 1 window",
    at=wall_back_g.start[0]-(HOUSE_WIDTH/2-GARDEN_WINDOW_CENTER_CLEARANCE),
    width=GARDEN_WINDOW_WIDTH,
    sill_height=GARDEN_WINDOW_SILL_HEIGHT,
    height=GROUND_WINDOW_TOP_HEIGHT,
)
window_pokoj2 = wall_back_g.add_window(
    name="Pokoj 2 window",
    at=wall_back_g.start[0]-(HOUSE_WIDTH/2+GARDEN_WINDOW_CENTER_CLEARANCE+GARDEN_WINDOW_WIDTH),
    width=GARDEN_WINDOW_WIDTH,
    sill_height=GARDEN_WINDOW_SILL_HEIGHT,
    height=GROUND_WINDOW_TOP_HEIGHT,
)
window_pokoj3 = wall_front_g.add_window(
    name="Pokoj 3 window",
    at=BWT+THIRD_ROOM_WINDOW_EAST_CLEARANCE-wall_front_g.start[0],
    width=ROOM_WINDOW_WIDTH,
    sill_height=GROUND_WINDOW_SILL_HEIGHT,
    height=GROUND_WINDOW_TOP_HEIGHT,
)
window_koupelna = wall_front_g.add_window(
    name="Koupelna window",
    at=BATHROOM_WINDOW_CENTER_X-BATHROOM_WINDOW_WIDTH/2-wall_front_g.start[0],
    width=BATHROOM_WINDOW_WIDTH,
    sill_height=BATHROOM_WINDOW_SILL_HEIGHT,
    height=GROUND_WINDOW_TOP_HEIGHT,
)


def add_ground_room_annotations(drawing, *, include_legend=True):
    """Share ground-floor room identifiers and an optional table between plans."""
    for room in ground_room_floors:
        match room:
            case (room, offset_x, offset_y):
                pass
            case _:
                offset_x = 0.0
                offset_y = 0.0
        position = Polygon(room.outline).representative_point().coords[0]
        position = (position[0]+offset_x, position[1]+offset_y)
        if room == chodba:
            position = ((GROUND_STAIR_LEFT_X+HOUSE_WIDTH-BWT)/2-.30,
                        ENTRANCE_OPENING_AT+.03+.20)
        elif room == koupelna:
            position = (BATHROOM_RIGHT_X-.65-.60,
                        BATHROOM_PARTITION_Y-BATHROOM_TOILET_SIDE_CLEARANCE-.55/2)
        elif room == pokoj3:
            position = (position[0]-0.5, position[1])
        drawing.add_room_annotation(
            position, identifier=room.room_id, description=room.Name, area=room.area,
            window_area=window_area(*ground_room_windows[room.room_id]),
        )
    if include_legend:
        drawing.add_room_legend()


# Garden-room consoles face away from the divider; room 3 sits under its window.
ground_fan_coils = []
for room, wall, room_normal in (
    (pokoj1, wall_garden_partition_g, (-1., 0.)),
    (pokoj2, wall_garden_partition_g, (1., 0.)),
    (pokoj3, wall_front_g, (0., 1.)),
):
    inward = np.asarray(room_normal)
    if room in (pokoj1, pokoj2):
        divider_x = float(wall_body_centreline_point(wall)[0])
        garden_wall_face_y = (float(wall_body_centreline_point(wall_garden_rooms_g)[1])
                              +wall_garden_rooms_g.thickness/2)
        center = np.array((
            divider_x+inward[0]*(wall.thickness/2+GARDEN_FAN_COIL_WALL_GAP+FAN_COIL_SIZE[1]/2),
            garden_wall_face_y+GARDEN_FAN_COIL_GARDEN_WALL_CLEARANCE+FAN_COIL_SIZE[0]/2,
        ))
    else:
        window_placement = ifcopenshell.util.placement.get_local_placement(window_pokoj3.ObjectPlacement)
        window_center = (window_placement[:2, 3]
                         +window_placement[:2, 0]*window_pokoj3.OverallWidth/2)
        front_wall_inner_y = float(wall_body_centreline_point(wall)[1])+wall.thickness/2
        center = np.array((window_center[0],
                           front_wall_inner_y+ROOM3_FAN_COIL_WALL_GAP+FAN_COIL_SIZE[1]/2))
    ground_fan_coils.append(ground.fan_coil(
        f"Fan coil {room.room_id}", center=tuple(float(v) for v in center), size=FAN_COIL_SIZE,
        start_height=GROUND_FLOOR_THICKNESS, form="console", console_foot_height=FAN_COIL_FOOT_HEIGHT,
        rotation=math.degrees(math.atan2(inward[1], inward[0]))+90,
        label="FCU",
    ))
ground_fan_coils = tuple(ground_fan_coils)

# Keep the board as the garden-side reference for the hallway equipment.
hallway_board_center = (
    BATHROOM_RIGHT_X-ROZVADEC_SIZE[0]/2,
    STAIRWAY_OPENING_FRONT_Y+ROZVADEC_WALL_GAP+ROZVADEC_SIZE[1]/2,
)
rozvadec = ground.furniture(
    "Rozvaděč", kind="USERDEFINED", size=ROZVADEC_SIZE, color="#ffffff",
    center=hallway_board_center,
    start_height=GROUND_FLOOR_THICKNESS+ROZVADEC_BOTTOM_ABOVE_FLOOR,
)

# Compact bathroom: WC against the stairway wall, shower below it,
# and the basin against the street wall on the room-3 side.
bathroom_right_x = BATHROOM_RIGHT_X
bathroom_toilet_center_y = BATHROOM_PARTITION_Y-BATHROOM_TOILET_SIDE_CLEARANCE-.55/2
bathroom_toilet = ground.asset(
    "WC", asset="toilet_with_cistern",
    center=(bathroom_right_x-.65/2, bathroom_toilet_center_y),
    start_height=GROUND_FLOOR_THICKNESS,
    rotation=-90,
)
bathroom_basin = ground.asset(
    "Umyvadlo", asset="basin_large",
    center=(BATHROOM_LEFT_X+BATHROOM_BASIN_SIDE_CLEARANCE+.60/2,
            FRONT_WALL_THICKNESS+.55/2),
    start_height=GROUND_FLOOR_THICKNESS+0.85-0.25,
    rotation=180,  # Back against the street wall, bowl facing into the room.
)
bathroom_shower = ground.asset(
    "Sprcha", asset="shower_90x90", label="Sprcha", label_rotation=0,
    center=(BATHROOM_RIGHT_X-.90/2, FRONT_WALL_THICKNESS+.90/2),
    start_height=GROUND_FLOOR_THICKNESS+0.03,
    rotation=270,  # Drain in the street/stairway-wall corner (bottom right in plan).
)
# Hallway tank: use its actual circular footprint, with service fittings facing east.
bathroom_services_center_x = BATHROOM_RIGHT_X-HALLWAY_DHW_TANK_STAIRWAY_CLEARANCE-DHW_TANK_SIZE[0]/2
bathroom_tuv_center_y = (
    BATHROOM_PARTITION_Y+DRY_WALL_WIDTH+HALLWAY_DHW_TANK_BATHROOM_CLEARANCE+DHW_TANK_SIZE[1]/2
)
bathroom_water_heater = ground.furniture(
    "Zásobník\nTUV", kind="USERDEFINED",
    size=DHW_TANK_SIZE, shape="cylinder",
    center=(bathroom_services_center_x, bathroom_tuv_center_y),
    start_height=GROUND_FLOOR_THICKNESS+DHW_TANK_BOTTOM_ABOVE_FLOOR,
    color="#ffffff",
)
bathroom_water_heater.Description = "QUANTUM Q7-400-WWM, 400 l, výměník 4.7 m², statická ztráta 66 W, třída B"
# Mount on the new reinforced support wall; front faces +Y toward the garden.
bathroom_hydrobox_center = (
    HALLWAY_HYDROBOX_WALL_LEFT_X+HALLWAY_HYDROBOX_WALL_LENGTH/2,
    HALLWAY_HYDROBOX_WALL_STREET_Y+DRY_WALL_WIDTH+BATHROOM_HYDROBOX_WALL_GAP+HYDROBOX_SIZE[0]/2,
)
bathroom_hydrobox = ground.furniture(
    "Hydro-\nbox", kind="USERDEFINED", size=HYDROBOX_SIZE, color="#ffffff", label_rotation=0,
    center=bathroom_hydrobox_center,
    rotation=HYDROBOX_ROTATION,
    start_height=GROUND_FLOOR_THICKNESS+HYDROBOX_BOTTOM_ABOVE_FLOOR,
)
bathroom_hydrobox.Description = "LG HN091MR NK5; heating/cooling, 8 l internal plus 8 l external expansion; 6 kW single-phase backup limited to 3 kW"
bathroom_fan_coil_center = (
    BATHROOM_LEFT_X+BATHROOM_FAN_COIL_CENTER_WALL_OFFSET,
    BATHROOM_PARTITION_Y-BATHROOM_FAN_COIL_DOOR_WALL_CLEARANCE-BATHROOM_FAN_COIL_SIZE[0]/2,
)
bathroom_fan_coil = ground.fan_coil(
    "Fan coil 0.05 bathroom", center=bathroom_fan_coil_center, size=BATHROOM_FAN_COIL_SIZE,
    start_height=GROUND_FLOOR_THICKNESS+BATHROOM_FAN_COIL_BOTTOM_ABOVE_FLOOR,
    rotation=90, form="wall", label="FCU",
)
bathroom_fan_coil.Description = (
    "Reverso BT400, IPX4; casing 565 x 1100 x 122 mm, depth with towel rails 156 mm; "
    "MIU.REBATH.015.22; wall-mounted 200 mm above finished floor"
)
# Hang above the TUV on the pocket side of the short support wall, with the
# left casing edge aligned with the wall end.
heating_buffer_center = (
    HALLWAY_HYDROBOX_WALL_LEFT_X+HEATING_BUFFER_DIAMETER/2,
    HALLWAY_HYDROBOX_WALL_STREET_Y-HEATING_BUFFER_WALL_GAP-HEATING_BUFFER_DIAMETER/2,
)
heating_buffer = ground.furniture(
    "Akumulační\nnádoba 51 l", kind="USERDEFINED",
    size=(HEATING_BUFFER_DIAMETER, HEATING_BUFFER_DIAMETER, HEATING_BUFFER_HEIGHT), shape="cylinder",
    center=heating_buffer_center,
    start_height=GROUND_FLOOR_THICKNESS+HEATING_BUFFER_BOTTOM_ABOVE_FLOOR,
    color="#ffffff", label="51 l",
)
heating_buffer.Description = "Regulus PS 50 ZC, 51 l, Ø480 × 579 mm, wall-hung; serial heating/cooling return buffer"
basement_water_meter = basement.furniture(
    "Vodo-\nměr", kind="USERDEFINED",
    size=BASEMENT_WATER_METER_SIZE,
    center=(
        basement_finished_room_regions["S.04"].bounds[2]-BASEMENT_WATER_METER_WALL_GAP-BASEMENT_WATER_METER_SIZE[0]/2,
        basement_rooms_by_id["S.04"].bounds[1]+basement_s05_front_door.OverallWidth
        +BASEMENT_WATER_METER_DOOR_CLEARANCE+BASEMENT_WATER_METER_SIZE[1]/2,
    ),
    start_height=BASEMENT_FLOOR_THICKNESS + 0.8,
    color="#ffffff",
)

# Basement stairs follow the S.05 wall faces and its higher finished floor.
basement_stair_room = basement_rooms_by_id["S.05"]
basement_stair_left_x, basement_landing_start_y, basement_stair_room_right_x, basement_stair_room_back_y = basement_stair_room.bounds
basement_stair_right_x = basement_stair_room_right_x
basement_upper_flight_width = STAIR_UPPER_FLIGHT_WIDTH
basement_lower_flight_width = basement_stair_right_x-STAIR_LOWER_LEFT_X
basement_stair_width = basement_upper_flight_width  # Historical helpers mean the upper flight.
basement_landing_end_y = basement_landing_start_y+STAIR_LANDING_LENGTH
basement_lower_start_y = basement_landing_end_y+BASEMENT_STAIR_LOWER_RUN_LENGTH
basement_upper_end_y = basement_landing_end_y+BASEMENT_STAIR_UPPER_RUN_LENGTH
if (min(basement_upper_flight_width,basement_lower_flight_width) <= 0
        or max(basement_lower_start_y, basement_upper_end_y) > basement_stair_room_back_y+1e-9):
    raise ValueError("basement stairs do not fit inside the clear stairway room")
if not math.isclose(basement_stair_left_x,STAIR_UPPER_LEFT_X,abs_tol=1e-8):
    raise ValueError("Basement and ground upper flights must share the same left edge")
basement_upper_center_x = STAIR_UPPER_CENTER_X
basement_lower_center_x = basement_stair_right_x-basement_lower_flight_width/2
basement_winder_layout = None
basement_split_layout = None
basement_winder_supports = ()
basement_split_stair_supports = ()
if BASEMENT_STAIR_LAYOUT == "elliptical":
    basement_winder_layout = ellipse_winder_layout(dict(
        basement_stair_room=basement_stair_room, basement_landing_end_y=basement_landing_end_y,
        BASEMENT_STAIR_LOWER_RISERS=BASEMENT_STAIR_LOWER_RISERS,
        STAIR_TREAD_LENGTH=STAIR_TREAD_LENGTH, BASEMENT_STAIR_RISER_HEIGHT=BASEMENT_STAIR_RISER_HEIGHT,
        BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS=BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS,
    ))
    basement_lower_stairs = basement.custom_stair(
        [tuple(polygon.exterior.coords)[:-1] for polygon in basement_winder_layout['polygons']],
        name="Basement lower stair flight",
        color=INTERNAL_STAIR_COLOR, tread_thickness=.06,
        start_height=BASEMENT_ROOM_FLOOR_THICKNESSES["S.05"],
        height=BASEMENT_STAIR_RISER_HEIGHT*BASEMENT_STAIR_LOWER_RISERS,
    )
    for key, value in dict(risers=BASEMENT_STAIR_LOWER_RISERS,
        width=basement_winder_layout['clear_width'], tread_length=basement_winder_layout['going'],
        start=tuple(basement_winder_layout['walk_noses'][0]),
        end=tuple(basement_winder_layout['walk_noses'][-1]),
        walking_points=basement_winder_layout['xyz'],
        walking_normals=basement_winder_layout['normals']).items():
        object.__setattr__(basement_lower_stairs, key, value)
    basement_lower_stairs.flight.NumberOfRisers = BASEMENT_STAIR_LOWER_RISERS
    stair_pset = ifcopenshell.util.element.get_pset(basement_lower_stairs.flight, 'Pset_StairFlightCommon')
    ifcopenshell.api.pset.edit_pset(house.model, pset=house.model.by_id(stair_pset['id']),
        properties={'NumberOfRiser': BASEMENT_STAIR_LOWER_RISERS, 'TreadLength': basement_winder_layout['going']})
    basement_lower_stairs.Description = ('Elliptical floor-supported winders; six 60 mm treads + extended landing; '
        f"{basement_winder_layout['going']*1000:g} mm chord goings, 140 mm shortest nosing gaps; "
        'outer semi-axes 1200/1800 mm; main semi-axes 800/1400 mm; '
        f"{basement_winder_layout['main_lead_deg']:g} degree middle-curve lead; "
        f"nosing lengths {min(basement_winder_layout['nosing_lengths'])*1000:.1f} to 1000 mm")
    walking_pset = ifcopenshell.api.pset.add_pset(house.model,
        product=basement_lower_stairs, name='BBIM_StairWalkingLine')
    ifcopenshell.api.pset.edit_pset(house.model, pset=walking_pset, properties={
        'MinimumNosingLength': float(min(basement_winder_layout['nosing_lengths'])),
        'MinimumNosingGap': float(min(basement_winder_layout['minimum_nose_distances'])),
        'OuterSemiAxisX': 1.20, 'OuterSemiAxisY': 1.80,
        'MainSemiAxisX': float(basement_winder_layout['main_axes'][0]),
        'MainSemiAxisY': float(basement_winder_layout['main_axes'][1]),
        'MainLeadDegrees': basement_winder_layout['main_lead_deg'],
        'ChordGoing': basement_winder_layout['going'],
    })
    basement_middle_stair_landing = basement.stair_landing(
        (basement_stair_left_x, basement_landing_start_y),
        (basement_stair_left_x+1., basement_landing_end_y),
        name="Basement middle stair landing",
        height=basement_lower_stairs.end_height,
        thickness=STAIR_WAIST_THICKNESS,
        material=INTERNAL_STAIR_MATERIAL, color=INTERNAL_STAIR_COLOR,
    )
    reshape_stair_landing(basement_middle_stair_landing,basement_winder_layout['retained'])
    basement_winder_supports = add_winder_supports(basement, basement_lower_stairs,
        basement_winder_layout, basement_middle_stair_landing,
        floor_z=BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS['S.05'])
    basement_upper_stairs = basement.stair(
        (basement_upper_center_x, basement_landing_end_y),
        (basement_upper_center_x, basement_upper_end_y),
        name="Basement upper stair flight",
        **INTERNAL_STAIR_TIMBER_SPEC,
        construction=INTERNAL_STAIR_CONSTRUCTION, color=INTERNAL_STAIR_COLOR,
        width=basement_stair_width,
        start_height=basement_lower_stairs.end_height,
        height=BASEMENT_STAIR_RISER_HEIGHT*BASEMENT_STAIR_UPPER_RISERS,
        risers=BASEMENT_STAIR_UPPER_RISERS,
        underside="sloped", waist_thickness=STAIR_WAIST_THICKNESS,
    )
    basement_stair_landings = (basement_middle_stair_landing,)
else:
    basement_split_layout = add_split_basement_stairs(
        basement, left_x=basement_stair_left_x, right_x=basement_stair_right_x,
        front_y=basement_landing_start_y, landing_end_y=basement_landing_end_y,
        upper_width=basement_upper_flight_width, gap=BASEMENT_STAIR_FLIGHT_GAP,
        lower_rises=BASEMENT_STAIR_LOWER_RISERS, upper_rises=BASEMENT_STAIR_UPPER_RISERS,
        rise=BASEMENT_STAIR_RISER_HEIGHT,
        floor_height=BASEMENT_ROOM_FLOOR_THICKNESSES["S.05"], going=STAIR_TREAD_LENGTH,
        timber_spec=INTERNAL_STAIR_TIMBER_SPEC, construction=INTERNAL_STAIR_CONSTRUCTION,
        colour=INTERNAL_STAIR_COLOR, landing_thickness=STAIR_WAIST_THICKNESS,
        railing_height=STAIR_RAILING_HEIGHT,
    )
    basement_lower_stairs = basement_split_layout['lower']
    basement_upper_stairs = basement_split_layout['upper']
    basement_stair_landings = basement_split_layout['landings']
    basement_lower_stair_landing, basement_middle_stair_landing = basement_stair_landings
    basement_split_stair_supports = basement_split_layout['supports']
# One SL600 heats S.05 and the open hallways above. Keep the retained name
# for the common-space branch; its physical storey is now the basement.
hallway_fan_coil_center = (
    basement_stair_left_x+BASEMENT_FAN_COIL_WALL_GAP+FAN_COIL_SIZE[1]/2,
    basement_upper_end_y-BASEMENT_FAN_COIL_GARDEN_END_CLEARANCE-FAN_COIL_SIZE[0]/2,
)
hallway_fan_coil = basement.fan_coil(
    "Fan coil S.05 console", center=hallway_fan_coil_center, size=FAN_COIL_SIZE,
    start_height=BASEMENT_ROOM_FLOOR_THICKNESSES["S.05"],
    rotation=90, form="console", label="FCU", label_rotation=0,
    console_foot_height=FAN_COIL_FOOT_HEIGHT,
)
hallway_fan_coil.Description = "IVAR.SL DC 600, below the basement upper flight; serves S.05, 0.04 and 1.03"

if BASEMENT_STAIR_LAYOUT == "elliptical":
    basement_stair_railings = tuple(
        basement.railing(
            name, path=flight.railing_path("right", inset=STAIR_RAILING_INSET),
            height=STAIR_RAILING_HEIGHT, color="#C8B090",
        )
        for name, flight in (("Basement upper flight railing", basement_upper_stairs),)
    )
    def basement_winder_support_height(point):
        # The rail is inset from the narrow edge; its first post may overhang
        # the nosing slightly. Resolve that post to the nearest actual tread.
        index = min(range(len(basement_winder_layout['polygons'])),
            key=lambda i: basement_winder_layout['polygons'][i].distance(Point(point[:2])))
        return BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS['S.05']+(index+1)*BASEMENT_STAIR_RISER_HEIGHT
    basement_winder_railing = basement.railing(
        'Basement lower flight railing',
        path=RailingPath(tuple(map(tuple,basement_winder_layout['inner_guard_path'])),
            basement_winder_support_height),
        height=STAIR_RAILING_HEIGHT, color='#C8B090')
    def basement_winder_outer_support_height(point):
        if basement_winder_layout['retained'].covers(Point(point[:2])):
            return basement.elevation+basement_lower_stairs.end_height
        if any(p.buffer(.035).covers(Point(point[:2])) for p in basement_winder_layout['polygons']):
            return basement_winder_support_height(point)
        return BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS['S.05']
    basement_winder_outer_railing = basement.railing(
        'Basement lower flight outer elliptical railing',
        path=RailingPath(tuple(map(tuple, basement_winder_layout['outer_guard_path'])),
                         basement_winder_outer_support_height),
        height=STAIR_RAILING_HEIGHT, color='#C8B090')
    basement_stair_railings = (basement_winder_railing, *basement_stair_railings,
                              basement_winder_outer_railing)
    basement_stair_landing_gap_railing = basement.railing(
        "Basement middle landing - flight gap railing",
        path=tuple(
            (point[0], basement_landing_end_y-STAIR_RAILING_INSET,
             basement.elevation+basement_lower_stairs.end_height)
            for point in (basement_stair_railings[1].path[0], basement_stair_railings[0].path[-1])
        ),
        height=STAIR_RAILING_HEIGHT, color="#C8B090",
    )
    basement_stair_walking_route = (
        *(tuple(point) for point in basement_winder_layout['xyz'][::30,:2]),
        (basement_upper_center_x, (basement_landing_start_y+basement_landing_end_y)/2),
        basement_upper_stairs.end,
    )
else:
    basement_stair_railings = basement_split_layout['railings']
    basement_stair_landing_gap_railing = basement_split_layout['connector']
    basement_stair_walking_route = basement_split_layout['route']
    basement_winder_railing = basement_winder_outer_railing = None
print(f"Basement stairs: {BASEMENT_STAIR_LOWER_RISERS}+{BASEMENT_STAIR_LANDING_RISERS}+{BASEMENT_STAIR_UPPER_RISERS} rises "
      f"x {BASEMENT_STAIR_RISER_HEIGHT*1000:.1f} mm; upper {basement_upper_flight_width*1000:.0f} mm, "
      f"lower {basement_lower_flight_width*1000:.0f} mm; gap {BASEMENT_STAIR_FLIGHT_GAP*1000:.0f} mm")

# Stairs use the ceiling and future upper-floor levels.
lower_stairs = ground.stair(
    (STAIR_LOWER_CENTER_X, STAIR_LOWER_START_Y),
    (STAIR_LOWER_CENTER_X, STAIR_LANDING_END_Y),
    name="Lower stair flight",
    **INTERNAL_STAIR_TIMBER_SPEC,
    construction=INTERNAL_STAIR_CONSTRUCTION, color=INTERNAL_STAIR_COLOR,
    width=STAIR_LOWER_FLIGHT_WIDTH,
    start_height=GROUND_FLOOR_THICKNESS,
    height=STAIR_RISER_HEIGHT*STAIR_LOWER_RISERS,
    risers=STAIR_LOWER_RISERS,
    underside="sloped",
    waist_thickness=STAIR_WAIST_THICKNESS,
)
middle_stair_landing = ground.stair_landing(
    (GROUND_STAIR_LEFT_X, STAIR_LANDING_START_Y), (STAIR_RIGHT_X, STAIR_LANDING_END_Y),
    name="Middle stair landing",
    material=INTERNAL_STAIR_MATERIAL, color=INTERNAL_STAIR_COLOR,
    height=lower_stairs.end_height,
    thickness=STAIR_WAIST_THICKNESS,
)
# Two wall-supported girders replace the six temporary landing posts.
# Fireboard covers all four faces over the clear span, including the timber side.
landing_section = heb_section(STAIR_LANDING_HEB)
landing_board = STAIR_LANDING_FIREBOARD_THICKNESS
landing_support_x0, landing_support_x1 = GROUND_STAIR_LEFT_X, STAIR_RIGHT_X
landing_girder_length = landing_support_x1-landing_support_x0+2*STAIR_LANDING_HEB_BEARING
landing_underside_z = float(ifcopenshell.util.placement.get_local_placement(
    middle_stair_landing.ObjectPlacement,
)[2, 3])
landing_girder_top_z = landing_underside_z-landing_board
landing_girder_bottom_z = landing_girder_top_z-landing_section.height
landing_girder_axis_z = (landing_girder_top_z+landing_girder_bottom_z)/2
landing_girder_ys = (
    STAIR_LANDING_START_Y+landing_section.width/2+landing_board,
    STAIR_LANDING_END_Y-landing_section.width/2-landing_board-STAIR_LANDING_GARDEN_HEB_STREETWARD_SHIFT,
)
stair_landing_girders = []
stair_landing_fireboards = []
stair_landing_padstones = []
for label, axis_y in zip(("Street", "Garden"), landing_girder_ys):
    beam = add_steel_heb(
        ground, f"Middle stair landing - {label} HEB{STAIR_LANDING_HEB}",
        start_x=landing_support_x0-STAIR_LANDING_HEB_BEARING,
        end_x=landing_support_x1+STAIR_LANDING_HEB_BEARING,
        axis_y=axis_y, axis_z=landing_girder_axis_z, heb=STAIR_LANDING_HEB,
    )
    beam.Description = (
        "S235; 200 mm end bearings on concrete load-spreading blocks; "
        "four-sided 15 mm PROMATECT-200 enclosure over the clear span, "
        "including the top flange below the timber landing."
    )
    design = ifcopenshell.api.pset.add_pset(house.model, product=beam, name="BBIM_LandingGirderDesign")
    steel_area_lower_bound = (2*landing_section.width*landing_section.flange
                             +(landing_section.height-2*landing_section.flange)*landing_section.web)
    ifcopenshell.api.pset.edit_pset(house.model, pset=design, properties={
        "RequiredFireRating": "R15", "ProtectionSystemTarget": "R30",
        "ProtectionMaterial": STAIR_LANDING_FIREBOARD_MATERIAL,
        "BoardThickness": landing_board, "ProtectedSides": 4,
        "BoardTableDesignTemperatureC": 450.,
        "BoxSectionFactorUpperBound": 2*(landing_section.width+landing_section.height)/steel_area_lower_bound,
        "EndBearing": STAIR_LANDING_HEB_BEARING,
        "SupportedStructure": "Upper stair middle landing only",
    })
    stair_landing_girders.append(beam)
    front, back = axis_y-landing_section.width/2, axis_y+landing_section.width/2
    for side, bounds in (
        ("top", (landing_support_x0, front-landing_board, landing_girder_top_z,
                 landing_support_x1, back+landing_board, landing_underside_z)),
        ("bottom", (landing_support_x0, front-landing_board, landing_girder_bottom_z-landing_board,
                    landing_support_x1, back+landing_board, landing_girder_bottom_z)),
        ("street", (landing_support_x0, front-landing_board, landing_girder_bottom_z,
                    landing_support_x1, front, landing_girder_top_z)),
        ("garden", (landing_support_x0, back, landing_girder_bottom_z,
                    landing_support_x1, back+landing_board, landing_girder_top_z)),
    ):
        stair_landing_fireboards.append(add_landing_support_block(
            ground, f"{beam.Name} fireboard {side}", bounds, material=STAIR_LANDING_FIREBOARD_MATERIAL,
        ))
    pad_y0 = max(STAIR_LANDING_START_Y, axis_y-STAIR_LANDING_PADSTONE_LENGTH/2)
    for side, first_x, last_x in (
        ("left", landing_support_x0-STAIR_LANDING_HEB_BEARING, landing_support_x0),
        ("right", landing_support_x1, landing_support_x1+STAIR_LANDING_HEB_BEARING),
    ):
        stair_landing_padstones.append(add_landing_support_block(
            ground, f"{beam.Name} {side} bearing padstone",
            (first_x, pad_y0, landing_girder_bottom_z-STAIR_LANDING_PADSTONE_HEIGHT,
             last_x, pad_y0+STAIR_LANDING_PADSTONE_LENGTH, landing_girder_bottom_z),
            material="Landing bearing concrete", covering=False,
        ))
stair_landing_girders = tuple(stair_landing_girders)
stair_landing_fireboards = tuple(stair_landing_fireboards)
stair_landing_padstones = tuple(stair_landing_padstones)
stair_landing_posts = ()  # Former timber supports removed, including their 3D bodies.
landing_girder_clearance = (landing_girder_bottom_z-landing_board
                           -(basement.elevation+basement_upper_stairs.start_height))
print(f"Landing support: 2x HEB{STAIR_LANDING_HEB}, length {landing_girder_length:.3f} m, "
      f"bearings {STAIR_LANDING_HEB_BEARING*1000:.0f} mm, "
      f"clearance over basement landing {landing_girder_clearance:.3f} m")
upper_stairs = ground.stair(
    (STAIR_UPPER_CENTER_X, STAIR_LANDING_END_Y),
    (STAIR_UPPER_CENTER_X, STAIR_UPPER_END_Y),
    name="Upper stair flight",
    **INTERNAL_STAIR_TIMBER_SPEC,
    construction=INTERNAL_STAIR_CONSTRUCTION, color=INTERNAL_STAIR_COLOR,
    width=STAIR_UPPER_FLIGHT_WIDTH,
    start_height=lower_stairs.end_height,
    height=STAIR_RISER_HEIGHT*STAIR_UPPER_RISERS,
    risers=STAIR_UPPER_RISERS,
    underside="sloped",
    waist_thickness=STAIR_WAIST_THICKNESS,
)
steel_stair_frame_components = tuple(
    part for flight in (basement_upper_stairs, lower_stairs, upper_stairs)
    for part in add_steel_stair_frame(flight.storey, flight)
)
stair_railing = ground.railing(
    "Stair flight railing",
    path=upper_stairs.railing_path("right", inset=STAIR_RAILING_INSET),
    height=STAIR_RAILING_HEIGHT,
    color="#C8B090",
)
lower_stair_railing = ground.railing(
    "Lower stair flight railing",
    path=lower_stairs.railing_path("right", inset=STAIR_RAILING_INSET),
    height=STAIR_RAILING_HEIGHT, color="#C8B090",
)
stair_landing_gap_railing = ground.railing(
    "Middle landing - flight gap railing",
    path=tuple(
        (point[0], STAIR_LANDING_END_Y-STAIR_RAILING_INSET,
         ground.elevation+lower_stairs.end_height)
        for point in (stair_railing.path[0], lower_stair_railing.path[-1])
    ),
    height=STAIR_RAILING_HEIGHT, color="#C8B090",
)
upper_stair_exit_railing = upper.railing(
    "Upper stair exit - west wall railing",
    path=(
        (STAIR_UPPER_CENTER_X+STAIR_UPPER_FLIGHT_WIDTH/2-STAIR_RAILING_INSET,
         STAIR_UPPER_END_Y+STAIR_RAILING_INSET, UPPER_FINISHED_FLOOR_HEIGHT),
        (HOUSE_WIDTH-BWT-0.03,
         STAIR_UPPER_END_Y+STAIR_RAILING_INSET, UPPER_FINISHED_FLOOR_HEIGHT),
    ),
    height=STAIR_RAILING_HEIGHT, color="#C8B090",
)
stair_route_landing_y = (STAIR_LANDING_START_Y+STAIR_LANDING_END_Y)/2
stair_walking_route = (
    lower_stairs.start, (STAIR_LOWER_CENTER_X, stair_route_landing_y),
    (STAIR_UPPER_CENTER_X, stair_route_landing_y), upper_stairs.end,
)
# Keep one quarter circle aligned with the street edge of the stairway opening.
stair_entry_clearance_points = tuple(
    (center_x+STAIR_LOWER_FLIGHT_WIDTH*math.cos(angle), center_y+STAIR_LOWER_FLIGHT_WIDTH*math.sin(angle))
    for center_x, center_y, angle_start, angle_end in (
        (STAIR_LOWER_CENTER_X-STAIR_LOWER_FLIGHT_WIDTH/2, BWT+3.0, math.pi/2, 0),
    )
    for angle in np.linspace(angle_start, angle_end, 33)
)
def stairway_notes_for(lower, upper):
    return [
        f"Šířka 1. ramene: {lower.width*1000:.0f} mm",
        f"Šířka 2. ramene: {upper.width*1000:.0f} mm",
        f"Nášlap: {lower.tread_length*1000:.0f} mm",
        f"Výška stupně: {lower.riser_height*1000:.1f} mm".replace(".", ","),
        f"Počet výšek: {lower.risers} + {upper.risers} = {lower.risers+upper.risers}",
    ]


stairway_notes = stairway_notes_for(lower_stairs, upper_stairs)


def add_entrance_stairs():
    """West entrance landing and timber flight, descending towards the garden."""
    opening = entrance_door.FillsVoids[0].RelatingOpeningElement
    opening_placement = ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)
    landing_street_y = float(opening_placement[1, 3])
    if not math.isfinite(ENTRANCE_LANDING_LENGTH) or ENTRANCE_LANDING_LENGTH < ENTRANCE_OPENING_WIDTH:
        raise ValueError("entrance landing length must be finite and cover the door opening")
    landing_garden_y = landing_street_y+ENTRANCE_LANDING_LENGTH
    foot_y = landing_garden_y+(ENTRANCE_STAIR_RISERS-1)*ENTRANCE_STAIR_TREAD_LENGTH
    fraction = min(1.0, max(0.0, foot_y/HOUSE_DEPTH))
    foot_elevation = TERRAIN_STREET_WEST_ELEVATION+fraction*(
        TERRAIN_GARDEN_WEST_ELEVATION-TERRAIN_STREET_WEST_ELEVATION
    )
    foot_z = earth_to_z(foot_elevation)
    landing_z = float(ifcopenshell.util.placement.get_local_placement(entrance_door.ObjectPlacement)[2, 3])
    if foot_z >= landing_z:
        raise ValueError("entrance stair foot must be below the door threshold")
    if not 0 < ENTRANCE_STAIR_WIDTH <= ENTRANCE_LANDING_DEPTH:
        raise ValueError("entrance flight must fit within the landing projection")
    facade_x = HOUSE_WIDTH+FACADE_INSULATION_THICKNESS+FACADE_THICKNESS
    outer_x = facade_x+ENTRANCE_LANDING_DEPTH
    center_x = outer_x-ENTRANCE_STAIR_WIDTH/2
    stairs = ground.stair(
        (center_x, foot_y), (center_x, landing_garden_y),
        name="Entrance stair", width=ENTRANCE_STAIR_WIDTH,
        start_height=foot_z-ground.elevation, height=landing_z-foot_z,
        risers=ENTRANCE_STAIR_RISERS, construction="timber",
        color="#bfc3c5",
    )
    # Extend through the facade reveal to the west wall's outer face.
    landing = ground.stair_landing(
        (HOUSE_WIDTH, landing_street_y), (outer_x, landing_garden_y),
        name="Entrance landing", height=stairs.end_height,
        thickness=ENTRANCE_LANDING_THICKNESS, color="#bfc3c5",
    )
    inset = 0.03
    path = stairs.railing_path("left", inset=inset)
    path = path.extended((
        (path[-1][0], landing_street_y+inset, landing_z),
        (facade_x+inset, landing_street_y+inset, landing_z),
    ))
    railing = ground.railing(
        "Entrance stair and landing railing", path=path,
        height=STAIR_RAILING_HEIGHT, color="#C8B090",
    )
    return stairs, landing, railing


entrance_stairs, entrance_landing, entrance_railing = add_entrance_stairs()
entrance_stairway_notes = [
    f"{entrance_stairs.risers} výšek po {entrance_stairs.riser_height*1000:.1f} mm".replace(".", ",")+".",
    f"Šířka {entrance_stairs.width*1000:.0f} mm; nášlap {entrance_stairs.tread_length*1000:.0f} mm.",
]
print(f"Entrance stairs: {entrance_stairs.risers} risers x {entrance_stairs.riser_height*1000:.1f} mm; "
      f"tread {entrance_stairs.tread_length*1000:.0f} mm; "
      f"2h+b = {(2*entrance_stairs.riser_height+entrance_stairs.tread_length)*1000:.1f} mm")


def design_miako_structure(covered_width):
    """Fit a beam/block alternation, preferring the fewest narrow block rows."""
    widths = CEILING_STRIP_WIDTHS
    max_bays = math.ceil((covered_width+CEILING_LAYOUT_TOLERANCE-widths["beam"])
                         /(widths["beam"]+widths["narrow"]))
    candidates = []
    for bays in range(1, max_bays+1):
        for narrow in range(bays+1):
            width = ((bays+1)*widths["beam"]+(bays-narrow)*widths["wide"]
                     +narrow*widths["narrow"])
            error = abs(width-covered_width)
            if error <= CEILING_LAYOUT_TOLERANCE+1e-9:
                candidates.append((narrow, error, bays))
    if not candidates:
        raise ValueError(f"no MIAKO layout fits {covered_width:.3f} m within the width tolerance")
    narrow, _, bays = min(candidates)
    wide = bays-narrow
    blocks = ["wide"]*(wide//2)+["narrow"]*narrow+["wide"]*(wide-wide//2)
    return tuple(["beam"]+[item for block in blocks for item in (block, "beam")])


def add_miako_ceiling(
    storey, name, bounds, *, beam_axis, structure=None,
    width_alignment="center", reverse_width=False, support_bounds,
    min_center_bearing=0.0,
):
    """Place a layout between wall centres, with bearings measured past them.

    ``min_center_bearing`` is the minimum extension beyond each supporting
    wall centre before rounding up the beam length. ``support_bounds`` holds
    actual clear wall faces for block offsets and physical bearing dimensions.
    """
    x0, y0, x1, y1 = bounds
    if x1 <= x0 or y1 <= y0 or beam_axis not in {"x", "y"}:
        raise ValueError(f"invalid ceiling bounds or beam axis for {name}")
    center_span, layout_width = (x1-x0, y1-y0) if beam_axis == "x" else (y1-y0, x1-x0)
    span_axis = 0 if beam_axis == "x" else 1
    width_axis = 1-span_axis
    clear_width = support_bounds[width_axis+2]-support_bounds[width_axis]
    structure = design_miako_structure(clear_width) if structure is None else tuple(structure)
    width = sum(CEILING_STRIP_WIDTHS[item] for item in structure)
    length = math.ceil((center_span+2*min_center_bearing-1e-9)
                       /CEILING_BEAM_LENGTH_STEP)*CEILING_BEAM_LENGTH_STEP
    cx, cy = (x0+x1)/2, (y0+y1)/2
    width_start = y0 if beam_axis == "x" else x0
    if width_alignment == "center":
        width_start += (layout_width-width)/2
    elif width_alignment == "end":
        width_start += layout_width-width
    elif width_alignment != "start":
        raise ValueError(f"invalid width alignment for {name}")
    # Start row numbering at the far edge when laying out towards the street.
    width_origin = width_start+width if reverse_width else width_start
    layout_sign = -1 if reverse_width else 1
    if beam_axis == "x":
        start, end = (cx-length/2, width_origin), (cx+length/2, width_origin)
        direction = (0, layout_sign)
    else:
        start, end = (width_origin, cy-length/2), (width_origin, cy+length/2)
        direction = (layout_sign, 0)
    start_bearing = support_bounds[span_axis]-start[span_axis]
    end_bearing = end[span_axis]-support_bounds[span_axis+2]
    slab = storey.miako_slab(
        name, start=start, end=end, top=CEILING_THICKNESS,
        direction=direction, structure=structure,
        topping=0.06, beam_height=0.06, block_height=CEILING_THICKNESS-0.06,
        block_start_offset=start_bearing, block_end_offset=end_bearing,
    )
    print(f"{name}: {len(slab.beams)} beams x {length:.3f} m along {beam_axis}; "
          f"{structure.count('wide')} wide + {structure.count('narrow')} narrow rows; "
          f"width {width:.3f}/{clear_width:.3f} m (difference {(width-clear_width)*1000:+.0f} mm); "
          f"bearing {start_bearing*1000:.1f}/{end_bearing*1000:.1f} mm")
    return slab


def add_horizontal_opening(host, name, region, *, bottom_z, height):
    """Cut one occurrence without changing mapped geometry shared by other parts."""
    opening = ifcopenshell.api.root.create_entity(
        house.model, ifc_class="IfcOpeningElement", predefined_type="OPENING", name=name,
    )
    body = ifcopenshell.api.geometry.add_slab_representation(
        house.model, context=house._body_context, depth=height,
        polyline=tuple(region.exterior.coords)[:-1],
    )
    ifcopenshell.api.geometry.assign_representation(house.model, product=opening, representation=body)
    ifcopenshell.api.feature.add_feature(house.model, feature=opening, element=host)
    placement = np.eye(4)
    placement[2, 3] = bottom_z
    ifcopenshell.api.geometry.edit_object_placement(house.model, product=opening, matrix=placement, is_si=True)
    return opening


def trim_first_miako_block_row(slab, region):
    """Retain blocks on both sides of a bounded opening in the first bay."""
    xmin, ymin, xmax, ymax = region.bounds
    block_cut = box(xmin, ymin-0.1, xmax, ymax+0.1)  # Include the ceramic bearing lips.
    removed = []
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    for block in slab.blocks:
        if " Block 1." not in block.Name:
            continue
        shape = ifcopenshell.geom.create_shape(settings, block)
        vertices = np.asarray(shape.geometry.verts).reshape(-1, 3)
        first_x, last_x = vertices[:, 0].min(), vertices[:, 0].max()
        if last_x <= xmin+1e-9 or first_x >= xmax-1e-9:
            continue
        if first_x >= xmin-1e-9 and last_x <= xmax+1e-9:
            removed.append(block)
        else:
            add_horizontal_opening(
                block, f"{slab.Name} First block row chimney trim", block_cut,
                bottom_z=slab.storey.elevation-0.01, height=CEILING_THICKNESS+0.02,
            )
    removed_ids = {block.id() for block in removed}
    object.__setattr__(slab, "blocks", tuple(block for block in slab.blocks if block.id() not in removed_ids))
    object.__setattr__(slab, "components", tuple(part for part in slab.components if part.id() not in removed_ids))
    for block in removed:
        ifcopenshell.api.root.remove_product(house.model, product=block)
    return add_horizontal_opening(
        slab.topping_element, f"{slab.Name} Chimney opening", region,
        bottom_z=slab.storey.elevation-0.01, height=CEILING_THICKNESS+0.02,
    )


# Separate garden-room ceilings, centred between their supporting wall bodies.
# The existing ring beam above the room divider remains clear of both layouts.
ground_garden_ceiling_support_bounds = (
    Polygon(pokoj1.outline).bounds, Polygon(pokoj2.outline).bounds,
)
ground_garden_ceiling_layout_bounds = (
    (float(wall_body_centreline_point(wall_east_g)[0]),
     float(wall_body_centreline_point(wall_garden_rooms_g)[1]),
     float(wall_body_centreline_point(wall_garden_partition_g)[0]),
     float(wall_body_centreline_point(wall_back_g)[1])),
    (float(wall_body_centreline_point(wall_garden_partition_g)[0]),
     float(wall_body_centreline_point(wall_garden_rooms_g)[1]),
     float(wall_body_centreline_point(wall_west_g)[0]),
     float(wall_body_centreline_point(wall_back_g)[1])),
)
GARDEN_CEILING_MIN_CENTER_BEARING = max(
    0.0, CEILING_BEAM_BEARING-min(wall_garden_rooms_g.thickness, wall_back_g.thickness)/2,
)
ceiling_pokoj1 = add_miako_ceiling(
    ceiling_storey, "Ceiling - 0.01 Pokoj 1",
    ground_garden_ceiling_layout_bounds[0], support_bounds=ground_garden_ceiling_support_bounds[0],
    beam_axis="y", min_center_bearing=GARDEN_CEILING_MIN_CENTER_BEARING,
    structure=[  # East to west; seven beams and six wide bays.
        "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
    ],
)
ceiling_pokoj2 = add_miako_ceiling(
    ceiling_storey, "Ceiling - 0.02 Pokoj 2",
    ground_garden_ceiling_layout_bounds[1], support_bounds=ground_garden_ceiling_support_bounds[1],
    beam_axis="y", min_center_bearing=GARDEN_CEILING_MIN_CENTER_BEARING,
    structure=[  # East to west; seven beams and six wide bays.
        "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
    ],
)
ceiling_garden_rooms = (ceiling_pokoj1, ceiling_pokoj2)

# Independent spans on either side of the middle load-bearing wall.
room3_ceiling_east_face_x = wall_east_g.start[0]+wall_east_g.body_offset+wall_east_g.thickness
room3_ceiling_middle_face_x = wall_third_room_g.start[0]-(wall_third_room_g.body_offset+wall_third_room_g.thickness)
bathroom_ceiling_middle_face_x = wall_third_room_g.start[0]-wall_third_room_g.body_offset
bathroom_ceiling_stairway_face_x = wall_stairway_g.start[0]-(wall_stairway_g.body_offset+wall_stairway_g.thickness)
ROOM3_CEILING_BEAM_LENGTH = 3.75  # 135 mm bearing each side across the 3480 mm clear room.
ROOM3_CEILING_EAST_BEARING = (
    ROOM3_CEILING_BEAM_LENGTH
    -(room3_ceiling_middle_face_x-room3_ceiling_east_face_x)
)/2
ROOM3_CEILING_MIDDLE_BEARING = ROOM3_CEILING_EAST_BEARING
ceiling_room3_start_x = room3_ceiling_east_face_x-ROOM3_CEILING_EAST_BEARING
ceiling_room3_end_x = room3_ceiling_middle_face_x+ROOM3_CEILING_MIDDLE_BEARING
BATHROOM_CEILING_BEARING = 0.15
ceiling_bathroom_start_x = bathroom_ceiling_middle_face_x-BATHROOM_CEILING_BEARING
ceiling_bathroom_end_x = bathroom_ceiling_stairway_face_x+BATHROOM_CEILING_BEARING
BATHROOM_CEILING_BEAM_LENGTH = ceiling_bathroom_end_x-ceiling_bathroom_start_x


# Independently editable room-3 sections, each referenced to its HEB face.
ROOM3_CEILING_HEB_CLEARANCE = 0.06  # Retain MIAKO positions with HEB160 instead of HEB180.
ceiling_front_girder_edge_y = min(
    y for positions in PURLIN_SUPPORT_Y_POSITIONS for y in positions
)-heb_section(PURLIN_SUPPORT_GIRDER_HEB).width/2
ceiling_purlin_heb_garden_y = ceiling_front_girder_edge_y+heb_section(PURLIN_SUPPORT_GIRDER_HEB).width
room3_ceiling_garden_structure = [  # Wide end bays; narrow bays just inside them.
    "beam",
    "space", "wide", "space", "beam",
    "space", "narrow", "space", "beam",
    "space", "narrow", "space", "beam",
    "space", "wide", "space", "beam",
]
room3_ceiling_garden_y = (
    ceiling_purlin_heb_garden_y+ROOM3_CEILING_HEB_CLEARANCE
    +sum(CEILING_STRIP_WIDTHS[item] for item in room3_ceiling_garden_structure)
)
ceiling_room3 = ceiling_storey.miako_slab(
    "Ceiling - 0.03 Pokoj 3",
    start=(ceiling_room3_start_x, room3_ceiling_garden_y),
    end=(ceiling_room3_end_x, room3_ceiling_garden_y),
    direction=(0, -1), top=CEILING_THICKNESS,
    structure=room3_ceiling_garden_structure,
    block_length=0.25,
    block_start_offset=ROOM3_CEILING_EAST_BEARING,
    block_end_offset=ROOM3_CEILING_MIDDLE_BEARING,
    block_height=CEILING_THICKNESS-0.06, topping=0.06, beam_height=0.06,
)

# Match S.04 around the chimney; the room-1/2 beams intentionally stay in place.
BATHROOM_CEILING_HEB_CLEARANCE = 0.06  # Same MIAKO grid; narrower HEB increases the gap.
upper_bathroom_garden_y = chimney_ceiling_opening_region.bounds[3]+CEILING_STRIP_WIDTHS["beam"]
ceiling_bathroom = ceiling_storey.miako_slab(
    "Ceiling - 0.05 Koupelna a chodba",
    start=(ceiling_bathroom_start_x, upper_bathroom_garden_y),
    end=(ceiling_bathroom_end_x, upper_bathroom_garden_y),
    direction=(0, -1), top=CEILING_THICKNESS,
    structure=[  # First wide bay surrounds the chimney; one narrow bay near that end.
        "beam",
        "space", "wide", "space", "beam",
        "space", "narrow", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
    ],
    block_length=0.25,
    block_start_offset=BATHROOM_CEILING_BEARING,
    block_end_offset=BATHROOM_CEILING_BEARING,
    block_height=CEILING_THICKNESS-0.06, topping=0.06, beam_height=0.06,
)

upper_bathroom_chimney_opening = trim_first_miako_block_row(
    ceiling_bathroom, chimney_ceiling_opening_region,
)

room3_front_garden_y = ceiling_front_girder_edge_y-ROOM3_CEILING_HEB_CLEARANCE
ceiling_room3_front = ceiling_storey.miako_slab(
    "Ceiling - 0.03 Pokoj 3 u ulice",
    start=(ceiling_room3_start_x, room3_front_garden_y),
    end=(ceiling_room3_end_x, room3_front_garden_y),
    direction=(0, -1), top=CEILING_THICKNESS,
    structure=[  # HEB to street; wide outer bays, narrow bays just inside them.
        "beam",
        "space", "wide", "space", "beam",
        "space", "narrow", "space", "beam",
        "space", "narrow", "space", "beam",
        "space", "wide", "space", "beam",
    ],
    block_length=0.25,
    block_start_offset=ROOM3_CEILING_EAST_BEARING,
    block_end_offset=ROOM3_CEILING_MIDDLE_BEARING,
    block_height=CEILING_THICKNESS-0.06, topping=0.06, beam_height=0.06,
)

bathroom_front_garden_y = ceiling_front_girder_edge_y-BATHROOM_CEILING_HEB_CLEARANCE
ceiling_bathroom_front = ceiling_storey.miako_slab(
    "Ceiling - 0.05 Koupelna u ulice",
    start=(ceiling_bathroom_start_x, bathroom_front_garden_y),
    end=(ceiling_bathroom_end_x, bathroom_front_garden_y),
    direction=(0, -1), top=CEILING_THICKNESS,
    structure=[  # HEB to street; wide outer bays, two narrow bays between them.
        "beam",
        "space", "wide", "space", "beam",
        "space", "narrow", "space", "beam",
        "space", "narrow", "space", "beam",
        "space", "wide", "space", "beam",
    ],
    block_length=0.25,
    block_start_offset=BATHROOM_CEILING_BEARING,
    block_end_offset=BATHROOM_CEILING_BEARING,
    block_height=CEILING_THICKNESS-0.06, topping=0.06, beam_height=0.06,
)

STAIRWAY_CEILING_BEAM_LENGTH = 2.50
# Both walls run along +Y, with their material towards -X.
stairway_ceiling_stairway_face_x = wall_stairway_g.start[0]-wall_stairway_g.body_offset
stairway_ceiling_west_face_x = wall_west_g.start[0]-(wall_west_g.body_offset+wall_west_g.thickness)
STAIRWAY_CEILING_WEST_BEARING = (
    STAIRWAY_CEILING_BEAM_LENGTH
    -(stairway_ceiling_west_face_x-stairway_ceiling_stairway_face_x)
)/2
STAIRWAY_CEILING_STAIRWAY_BEARING = STAIRWAY_CEILING_WEST_BEARING
ceiling_stairway_start_x = stairway_ceiling_stairway_face_x-STAIRWAY_CEILING_STAIRWAY_BEARING
ceiling_stairway_end_x = stairway_ceiling_west_face_x+STAIRWAY_CEILING_WEST_BEARING
STAIRWAY_CEILING_HEB_CLEARANCE = 0.07  # Keep MIAKO and the stair-opening edge in place.
ceiling_stairway_structure = [  # Garden to HEB; wide end bays and one narrow bay.
    "beam",
    "space", "wide", "space", "beam",
    "space", "narrow", "space", "beam",
    "space", "narrow", "space", "beam",
]

# Span east/west to the S.01/S.02 divider; centre the rows in the room depth.
# Blocks follow the actual wall faces, independently of the wall-centre layout.
BASEMENT_GARDEN_CEILING_MIN_CENTER_BEARING = 0.0
basement_ceiling_s01 = add_miako_ceiling(
    basement_ceiling_storey, "Basement ceiling - S.01",
    basement_ceiling_layout_bounds["S.01"], support_bounds=basement_rooms_by_id["S.01"].bounds,
    beam_axis="x", min_center_bearing=BASEMENT_GARDEN_CEILING_MIN_CENTER_BEARING,
    structure=[  # Six beams; three wide and two narrow bays, arranged symmetrically.
        "beam",
        "space", "wide", "space", "beam",
        "space", "narrow", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
    ],
)
basement_ceiling_s02 = add_miako_ceiling(
    basement_ceiling_storey, "Basement ceiling - S.02",
    basement_ceiling_layout_bounds["S.02"], support_bounds=basement_rooms_by_id["S.02"].bounds,
    beam_axis="x", min_center_bearing=BASEMENT_GARDEN_CEILING_MIN_CENTER_BEARING,
    structure=[  # Six beams; three wide and two narrow bays, arranged symmetrically.
        "beam",
        "space", "wide", "space", "beam",
        "space", "narrow", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
    ],
)
basement_s03_x0, basement_s03_y0, basement_s03_x1, basement_s03_y1 = basement_rooms_by_id["S.03"].bounds
basement_s04_x0, basement_s04_y0, basement_s04_x1, basement_s04_y1 = basement_rooms_by_id["S.04"].bounds
basement_s05_x0, basement_s05_y0, basement_s05_x1, basement_s05_y1 = basement_rooms_by_id["S.05"].bounds
# Independent basement specifications; no upstairs HEB limits these layouts.
BASEMENT_S03_BEARING = 0.15
basement_s03_ceiling_start_x = basement_s03_x0-BASEMENT_S03_BEARING
basement_s03_ceiling_end_x = basement_s03_x1+BASEMENT_S03_BEARING
BASEMENT_S03_BEAM_LENGTH = basement_s03_ceiling_end_x-basement_s03_ceiling_start_x
basement_s03_ceiling_structure = [  # Garden to street; narrow bays just inside the outer wide bays.
    "beam",
    "space", "wide", "space", "beam",
    "space", "narrow", "space", "beam",
    "space", "wide", "space", "beam",
    "space", "wide", "space", "beam",
    "space", "wide", "space", "beam",
    "space", "wide", "space", "beam",
    "space", "wide", "space", "beam",
    "space", "wide", "space", "beam",
]
basement_s03_ceiling_width = sum(CEILING_STRIP_WIDTHS[item] for item in basement_s03_ceiling_structure)
basement_s03_ceiling_garden_y = (basement_s03_y0+basement_s03_y1+basement_s03_ceiling_width)/2
BASEMENT_S04_BEAM_LENGTH = 2.25
BASEMENT_S04_MIDDLE_CENTER_BEARING = 0.0
basement_s04_ceiling_start_x = basement_ceiling_layout_bounds["S.04"][0]-BASEMENT_S04_MIDDLE_CENTER_BEARING
basement_s04_ceiling_end_x = basement_s04_ceiling_start_x+BASEMENT_S04_BEAM_LENGTH

basement_ceiling_s03 = basement_ceiling_storey.miako_slab(
    "Basement ceiling - S.03",
    start=(basement_s03_ceiling_start_x, basement_s03_ceiling_garden_y),
    end=(basement_s03_ceiling_end_x, basement_s03_ceiling_garden_y),
    direction=(0, -1), top=CEILING_THICKNESS,
    structure=basement_s03_ceiling_structure,
    block_length=0.25,
    block_start_offset=basement_s03_x0-basement_s03_ceiling_start_x,
    block_end_offset=basement_s03_ceiling_end_x-basement_s03_x1,
    block_height=CEILING_THICKNESS-0.06, topping=0.06, beam_height=0.06,
)

# The first beam's street face sits beyond the chimney's garden clearance edge.
# Its 160 mm width lies almost entirely over the garden-room wall.
basement_s04_ceiling_garden_y = chimney_ceiling_opening_region.bounds[3]+CEILING_STRIP_WIDTHS["beam"]
basement_ceiling_s04 = basement_ceiling_storey.miako_slab(
    "Basement ceiling - S.04",
    start=(basement_s04_ceiling_start_x, basement_s04_ceiling_garden_y),
    end=(basement_s04_ceiling_end_x, basement_s04_ceiling_garden_y),
    direction=(0, -1), top=CEILING_THICKNESS,
    structure=[  # Garden to street; wide bays continue to the front wall.
        "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "wide", "space", "beam",
        "space", "narrow", "space", "beam",
        "space", "narrow", "space", "beam",
        "space", "narrow", "space", "beam",
        "space", "narrow", "space", "beam",
        "space", "narrow", "space", "beam",
    ],
    block_length=0.25,
    block_start_offset=basement_s04_x0-basement_s04_ceiling_start_x,
    block_end_offset=basement_s04_ceiling_end_x-basement_s04_x1,
    block_height=CEILING_THICKNESS-0.06, topping=0.06, beam_height=0.06,
)
basement_chimney_opening = trim_first_miako_block_row(
    basement_ceiling_s04, chimney_ceiling_opening_region,
)

BASEMENT_S05_BEAM_LENGTH = 2.50
BASEMENT_S05_STAIRWAY_BEARING = 0.125
BASEMENT_S05_HEB_CLEARANCE = 0.07  # Preserve MIAKO positions after reducing the HEB width.
BASEMENT_S05_MIN_STAIR_OPENING = 1.20
basement_s05_ceiling_start_x = basement_s05_x0-BASEMENT_S05_STAIRWAY_BEARING
basement_s05_ceiling_end_x = basement_s05_ceiling_start_x+BASEMENT_S05_BEAM_LENGTH
basement_s05_actual_start_bearing = basement_s05_x0-basement_s05_ceiling_start_x
if min(basement_s05_actual_start_bearing, basement_s05_ceiling_end_x-basement_s05_x1) <= 0:
    raise ValueError("S.05 ceiling must bear on both supporting walls")

# Align the stair-opening HEBs in plan, preserving each level's bearings.
STAIRWAY_HEB_BEARING = 0.10
STAIRWAY_HEB_FRONT_WALL_DISTANCE = 3.00  # From the original 240 mm wall's inside face.
BASEMENT_S05_HEB_MIDDLE_BEARING = 0.12
BASEMENT_S05_HEB_WEST_BEARING = 0.15
ground_front_wall_inner_y = wall_front_g.start[1]+wall_front_g.body_offset+wall_front_g.thickness
ceiling_stairway_heb_front_y = BWT+STAIRWAY_HEB_FRONT_WALL_DISTANCE
basement_s05_heb_front_y = ceiling_stairway_heb_front_y
BASEMENT_S05_HEB_GARDEN_Y = basement_s05_heb_front_y+heb_section(STAIRWAY_EDGE_HEB).width
BASEMENT_S05_HEB_FRONT_WALL_DISTANCE = basement_s05_heb_front_y-ground_front_wall_inner_y
basement_s05_edge_heb = add_stairway_edge_heb(
    basement_ceiling_storey,
    f"Basement ceiling - S.05 stair-opening HEB{STAIRWAY_EDGE_HEB}",
    left_face=basement_s05_x0, right_face=basement_s05_x1,
    front_y=basement_s05_heb_front_y,
    bearing=BASEMENT_S05_HEB_MIDDLE_BEARING, end_bearing=BASEMENT_S05_HEB_WEST_BEARING,
)
ceiling_stairway_edge_heb = add_stairway_edge_heb(
    ceiling_storey, f"Ceiling - Schodiště stair-opening HEB{STAIRWAY_EDGE_HEB}",
    left_face=stairway_ceiling_stairway_face_x, right_face=stairway_ceiling_west_face_x,
    front_y=ceiling_stairway_heb_front_y, bearing=STAIRWAY_HEB_BEARING,
)

# The street side remains the full stair opening; MIAKO stops beyond the HEB.
ceiling_stairway_start_y = (
    ceiling_stairway_heb_front_y+ceiling_stairway_edge_heb.width+STAIRWAY_CEILING_HEB_CLEARANCE
    +sum(CEILING_STRIP_WIDTHS[item] for item in ceiling_stairway_structure)
)
ceiling_stairway = ceiling_storey.miako_slab(
    "Ceiling - Schodiště",
    start=(ceiling_stairway_start_x, ceiling_stairway_start_y),
    end=(ceiling_stairway_end_x, ceiling_stairway_start_y),
    direction=(0, -1), top=CEILING_THICKNESS,
    structure=ceiling_stairway_structure,
    block_length=0.25,
    block_start_offset=STAIRWAY_CEILING_STAIRWAY_BEARING,
    block_end_offset=STAIRWAY_CEILING_WEST_BEARING,
    block_height=CEILING_THICKNESS-0.06, topping=0.06, beam_height=0.06,
)

# Match the ceiling above; retain a separate editable garden-side specification.
# The street side is a full opening for the basement stairs.
basement_s05_garden_structure = [  # Garden to street.
    "beam",
    "space", "wide", "space", "beam",
    "space", "narrow", "space", "beam",
    "space", "narrow", "space", "beam",
]
basement_s05_ceiling_garden_y = (
    BASEMENT_S05_HEB_GARDEN_Y+BASEMENT_S05_HEB_CLEARANCE
    +sum(CEILING_STRIP_WIDTHS[item] for item in basement_s05_garden_structure)
)
basement_ceiling_s05 = basement_ceiling_storey.miako_slab(
    "Basement ceiling - S.05",
    start=(basement_s05_ceiling_start_x, basement_s05_ceiling_garden_y),
    end=(basement_s05_ceiling_end_x, basement_s05_ceiling_garden_y),
    direction=(0, -1), top=CEILING_THICKNESS,
    structure=basement_s05_garden_structure,
    block_length=0.25,
    block_start_offset=basement_s05_actual_start_bearing,
    block_end_offset=basement_s05_ceiling_end_x-basement_s05_x1,
    block_height=CEILING_THICKNESS-0.06, topping=0.06, beam_height=0.06,
)
basement_stair_opening_end_y = max(
    basement_s05_y0,
    min(
        basement_s05_heb_front_y, min(point[1] for point in basement_ceiling_s05.footprint),
    ),
)
basement_stair_opening_length = basement_stair_opening_end_y-basement_s05_y0
if basement_stair_opening_length < BASEMENT_S05_MIN_STAIR_OPENING-1e-9:
    raise ValueError("S.05 ceiling must leave at least 1.20 m clear from the front wall")

basement_ceilings_by_room = {
    "S.01": (basement_ceiling_s01,),
    "S.02": (basement_ceiling_s02,),
    "S.03": (basement_ceiling_s03,),
    "S.04": (basement_ceiling_s04,),
    "S.05": (basement_ceiling_s05,),
}
basement_ceiling_slabs = tuple(slab for slabs in basement_ceilings_by_room.values() for slab in slabs)
# Keep the full stair opening clear through the ground-floor build-up too.
ground_stair_opening_region = box(
    GROUND_STAIR_LEFT_X, ground_front_wall_inner_y, STAIR_RIGHT_X, basement_stair_opening_end_y,
)
if basement_stair_opening_end_y < hallway_front_y:
    hallway_outline = hallway_outline.union(box(
        GROUND_STAIR_LEFT_X, basement_stair_opening_end_y, STAIR_RIGHT_X, hallway_front_y,
    ))
hallway_outline = hallway_outline.difference(ground_stair_opening_region)
chodba = ground.floor_layer(
    "Chodba", room_id="0.04",
    outline=tuple(hallway_outline.exterior.coords)[:-1],
    **floor_layer_settings,
)
ground_room_floors = (pokoj1, pokoj2, pokoj3, (chodba, 0.3, -0.2), koupelna)
ground_room_windows = {
    pokoj1.room_id: (window_pokoj1,),
    pokoj2.room_id: (window_pokoj2,),
    pokoj3.room_id: (window_pokoj3,),
    chodba.room_id: (),
    koupelna.room_id: (window_koupelna,),
}
# The former SK7 timber/insulation/plasterboard closure is removed for the
# basement stairs. The remaining MIAKO and HEB bound the enlarged opening.
ground_stair_opening_board = None
basement_stair_opening_plasterboard = None
# Retain the chimney opening through both materials of the ground-floor build-up.
for layer in (chodba,):
    add_horizontal_opening(
        layer, f"{layer.Name} Chimney opening", chimney_ceiling_opening_region,
        bottom_z=layer.storey.elevation+layer.start_height-0.01,
        height=layer.thickness+0.02,
    )
    net_area = Polygon(layer.outline).difference(chimney_ceiling_opening_region).area
    object.__setattr__(layer, "area", net_area)
    ifcopenshell.api.pset.edit_pset(
        house.model,
        pset=house.model.by_id(ifcopenshell.util.element.get_pset(layer, "BBIM_FloorLayer")["id"]),
        properties={"Area": net_area},
    )
basement_ceiling_finishes = ()
def miako_schedule_rows_by_length(ceilings_by_room):
    """Combine only rooms supplying the same displayed beam length, in millimetres."""
    groups = {}
    for location, slabs in ceilings_by_room.items():
        for slab in slabs:
            group = groups.setdefault(round(slab.length*1000), {"locations": [], "slabs": []})
            if location not in group["locations"]:
                group["locations"].append(location)
            group["slabs"].append(slab)
    return [{"location": ", ".join(group["locations"]), "slab": tuple(group["slabs"])}
            for group in groups.values()]


basement_ceiling_schedule_rows = miako_schedule_rows_by_length(basement_ceilings_by_room)


ceiling_slabs = (
    *ceiling_garden_rooms, ceiling_room3, ceiling_bathroom,
    ceiling_room3_front, ceiling_bathroom_front, ceiling_stairway,
)
# Actual wall faces and HEB edges bounding each section's dimension chains.
ceiling_wall_bounds = (
    *ground_garden_ceiling_support_bounds,
    (room3_ceiling_east_face_x, ceiling_purlin_heb_garden_y, room3_ceiling_middle_face_x, GARDEN_ROOMS_WALL_Y),
    (bathroom_ceiling_middle_face_x, ceiling_purlin_heb_garden_y, bathroom_ceiling_stairway_face_x, GARDEN_ROOMS_WALL_Y),
    (room3_ceiling_east_face_x, FRONT_WALL_THICKNESS, room3_ceiling_middle_face_x, ceiling_front_girder_edge_y),
    (bathroom_ceiling_middle_face_x, FRONT_WALL_THICKNESS, bathroom_ceiling_stairway_face_x, ceiling_front_girder_edge_y),
    (STAIRWAY_WALL_X, ceiling_stairway_heb_front_y+ceiling_stairway_edge_heb.width,
     HOUSE_WIDTH-BWT, GARDEN_ROOMS_WALL_Y),
)

ceiling_plan_min, ceiling_plan_max = (0., 0.), (HOUSE_WIDTH, HOUSE_DEPTH)
ceiling_stair_opening_end_y = min(
    ceiling_stairway_edge_heb.start[1]-ceiling_stairway_edge_heb.width/2,
    min(point[1] for point in ceiling_stairway.footprint),
)
ground_ceilings_by_room = {
    "0.01": (ceiling_pokoj1,),
    "0.02": (ceiling_pokoj2,),
    "0.03": (ceiling_room3, ceiling_room3_front),
    "0.04": (ceiling_stairway,),
    "0.05": (ceiling_bathroom, ceiling_bathroom_front),
}
ceiling_schedule_rows = miako_schedule_rows_by_length(ground_ceilings_by_room)

def add_ceiling_spacing_dimension(drawing, start, end, *, side, index, name):
    """Alternate consecutive spacing dimensions between the two outside lines."""
    distance = CEILING_BEAM_SPACING_OUTSIDE_OFFSETS[index % 2]
    if side == "garden":
        dimension_coordinate = HOUSE_DEPTH+distance
        normal = 1 if end[0] > start[0] else -1
        offset = (dimension_coordinate-start[1])/normal
    else:
        dimension_coordinate = -distance if side == "left" else HOUSE_WIDTH+distance
        normal = 1 if end[1] < start[1] else -1
        offset = (dimension_coordinate-start[0])/normal
    drawing.add_dimension(
        start, end, offset=offset, name=name,
    )


def add_ceiling_beam_spacing_dimensions(drawing, slab, *, side):
    """Dimension beam centres outside the plan or around the slab's centre."""
    # Aligned room-3/bathroom rows share one outside spacing chain.
    counterpart = {ceiling_bathroom: ceiling_room3,
                   ceiling_bathroom_front: ceiling_room3_front}.get(slab)
    if counterpart is not None and side != "center":
        rows = [start[1] for start, end in slab.beam_centerlines]
        other_rows = [start[1] for start, end in counterpart.beam_centerlines]
        # Aligned subsets can share a chain even when their end rows differ.
        if any(all(math.isclose(first, second, rel_tol=0, abs_tol=1e-9)
                   for first, second in zip(rows, other_rows[offset:offset+len(rows)]))
               for offset in range(len(other_rows)-len(rows)+1)):
            return
    endpoint = 0 if side == "left" else 1
    lines = slab.beam_centerlines
    for index, (first, second) in enumerate(zip(lines, lines[1:]), 1):
        if side == "center":
            drawing.add_dimension(
                tuple(np.mean(first, axis=0)), tuple(np.mean(second, axis=0)),
                offset=(-0.25 if index % 2 else 0.25),
                name=f"{slab.Name} Beam Center Distance {index}",
            )
            continue
        add_ceiling_spacing_dimension(
            drawing, first[endpoint], second[endpoint], side=side, index=index-1,
            name=f"{slab.Name} Beam Center Distance {index}",
        )


def add_stairway_ceiling_bearing_dimensions(drawing):
    """Dimension the main stairway ceiling's bearings against its wall faces."""
    start, end = ceiling_stairway.beam_centerlines[0]
    drawing.add_dimension(
        start, (stairway_ceiling_stairway_face_x, start[1]), offset=0.65,
        name="Stairway ceiling stairway-wall bearing",
    )
    drawing.add_dimension(
        (stairway_ceiling_west_face_x, end[1]), end, offset=0.65,
        name="Stairway ceiling west-wall bearing",
    )

wall_plate_east = upper.beam(
    "Pozednice - východ",
    start=(BWT/2, -WALL_PLATE_OVERHANG, WALL_PLATE_Z),
    end=(BWT/2, HOUSE_DEPTH+WALL_PLATE_OVERHANG, WALL_PLATE_Z),
    size=WALL_PLATE_SIZE,
    kind="WALL_PLATE",
)
wall_plate_west = upper.beam(
    "Pozednice - západ",
    start=(HOUSE_WIDTH-BWT/2, -WALL_PLATE_OVERHANG, WALL_PLATE_Z),
    end=(HOUSE_WIDTH-BWT/2, HOUSE_DEPTH+WALL_PLATE_OVERHANG, WALL_PLATE_Z),
    size=WALL_PLATE_SIZE,
    kind="WALL_PLATE",
)
purlins = tuple(
    upper.beam(
        f"Vaznice {index}",
        start=(x, -WALL_PLATE_OVERHANG, PURLIN_Z),
        end=(x, HOUSE_DEPTH+WALL_PLATE_OVERHANG, PURLIN_Z),
        size=PURLIN_SIZE,
        kind="PURLIN",
    )
    for index, x in enumerate(PURLIN_X_POSITIONS, 1)
)
if len(PURLIN_SUPPORT_Y_POSITIONS) != len(purlins) or any(
    not positions for positions in PURLIN_SUPPORT_Y_POSITIONS
):
    raise ValueError("PURLIN_SUPPORT_Y_POSITIONS must contain a nonempty tuple of Y coordinates for each purlin")
purlin_bottom_z = PURLIN_Z-PURLIN_SIZE[1]/2
purlin_saddle_center_z = purlin_bottom_z-PURLIN_SADDLE_SIZE[1]/2
purlin_support_top_z = purlin_bottom_z-PURLIN_SADDLE_SIZE[1]
purlin_connection_bottom_z = PURLIN_Z-PURLIN_CONNECTION_BEAM_SIZE[1]/2
support_east_x, support_west_x = sorted(PURLIN_X_POSITIONS)
purlin_connection_beams = tuple(
    upper.beam(
        f"Spojovací trám mezi vaznicemi {index}",
        start=(support_east_x+PURLIN_SIZE[0]/2, y, PURLIN_Z),
        end=(support_west_x-PURLIN_SIZE[0]/2, y, PURLIN_Z),
        size=PURLIN_CONNECTION_BEAM_SIZE,
    )
    for index, y in enumerate(PURLIN_CONNECTION_Y_POSITIONS, 1)
)
purlin_supports = tuple(
    upper.beam(
        f"Sloupek vaznice {purlin_index}.{support_index}",
        start=(x, y, UPPER_FLOOR_START),
        end=(x, y, purlin_support_top_z),
        size=PURLIN_SUPPORT_SIZE,
        kind="USERDEFINED",
    )
    for purlin_index, (x, positions) in enumerate(zip(PURLIN_X_POSITIONS, PURLIN_SUPPORT_Y_POSITIONS), 1)
    for support_index, y in enumerate(positions, 1)
)

# Each post row has vertically centred, concrete-infilled HEBs beside the middle wall.
purlin_support_girders = []
purlin_support_girder_wall_faces = {}
for index, y in enumerate(sorted({post.start[1] for post in purlin_supports}), 1):
    for room, left_face, right_face in (
        ("0.03", room3_ceiling_east_face_x, room3_ceiling_middle_face_x),
        ("0.05", bathroom_ceiling_middle_face_x, bathroom_ceiling_stairway_face_x),
    ):
        girder = add_ceiling_heb(
            ceiling_storey,
            f"Průvlak pod sloupky vaznic {index} - {room}",
            start_x=left_face-PURLIN_SUPPORT_GIRDER_BEARING,
            end_x=right_face+PURLIN_SUPPORT_GIRDER_BEARING, axis_y=y,
            heb=PURLIN_SUPPORT_GIRDER_HEB,
        )
        purlin_support_girders.append(girder)
        purlin_support_girder_wall_faces[girder] = (left_face, right_face)
purlin_support_girders = tuple(purlin_support_girders)


if not math.isfinite(PURLIN_SADDLE_LENGTH) or PURLIN_SADDLE_LENGTH <= 0:
    raise ValueError("PURLIN_SADDLE_LENGTH must be positive and finite")
if purlin_support_top_z <= UPPER_FINISHED_FLOOR_HEIGHT:
    raise ValueError("sedla leave no height for the purlin posts")
purlin_saddles = tuple(
    upper.beam(
        f"Sedlo vaznice {purlin_index}.{support_index}",
        start=(x, y-PURLIN_SADDLE_LENGTH/2, purlin_saddle_center_z),
        end=(x, y+PURLIN_SADDLE_LENGTH/2, purlin_saddle_center_z),
        size=PURLIN_SADDLE_SIZE,
    )
    for purlin_index, (x, positions) in enumerate(zip(PURLIN_X_POSITIONS, PURLIN_SUPPORT_Y_POSITIONS), 1)
    for support_index, y in enumerate(positions, 1)
)

# Each reference plane passes through the outer top corners of its supports.
roof = upper.roof("Roof")
roof_ridge_x = HOUSE_WIDTH/2
wall_plate_top_z = WALL_PLATE_Z+WALL_PLATE_SIZE[1]/2
purlin_top_z = PURLIN_Z+PURLIN_SIZE[1]/2
east_contact_x = BWT/2-WALL_PLATE_SIZE[0]/2
west_contact_x = HOUSE_WIDTH-BWT/2+WALL_PLATE_SIZE[0]/2
ridge_cut = ((roof_ridge_x, 0, 0), (roof_ridge_x, 1, 0), (roof_ridge_x, 0, 1))
horizontal_eave_cut = ((0, 0, ROOF_EAVE_CUT_Z), (1, 0, ROOF_EAVE_CUT_Z), (0, 1, ROOF_EAVE_CUT_Z))
east_eave_x = -ROOF_EAVE_OVERHANG
west_eave_x = HOUSE_WIDTH+ROOF_EAVE_OVERHANG
roof_east = roof.plane(
    "East slope",
    points=((east_contact_x, 0, wall_plate_top_z),
            (east_contact_x, -1, wall_plate_top_z),
            (PURLIN_X_POSITIONS[0]-PURLIN_SIZE[0]/2, 0, purlin_top_z)),
    cuts=[ridge_cut, horizontal_eave_cut,
          ((east_eave_x, 0, 0), (east_eave_x, 1, 0), (east_eave_x, 0, 1))],
)
roof_west = roof.plane(
    "West slope",
    points=((west_contact_x, 0, wall_plate_top_z),
            (west_contact_x, 1, wall_plate_top_z),
            (PURLIN_X_POSITIONS[1]+PURLIN_SIZE[0]/2, 0, purlin_top_z)),
    cuts=[ridge_cut, horizontal_eave_cut,
          ((west_eave_x, 0, 0), (west_eave_x, 1, 0), (west_eave_x, 0, 1))],
)
# Match the visible plasterboard faces at the inner edge of the east purlin.
# Layer offsets are perpendicular to the slope, so the purlin bottom alone
# does not give the height of this junction. The west junction is symmetric.
ROOF_REFERENCE_FLAT_LINING_BOTTOM_Z = plane_height_at(
    *offset_plane(*roof_east.points, offset=GYPSUM_PLASTERBOARD_BOTTOM),
    x=PURLIN_X_POSITIONS[0]+PURLIN_SIZE[0]/2, y=0,
)
FLAT_VAPOUR_BARRIER_TOP_Z = (
    ROOF_REFERENCE_FLAT_LINING_BOTTOM_Z+GYPSUM_PLASTERBOARD_THICKNESS
    +INSTALLATION_SPACE_THICKNESS+VAPOUR_BARRIER_THICKNESS
)
# Only the lining is lowered: retain the existing insulation/INTELLO profile.
# Reserve the 40 mm timber batten above all three boards below the timber.
FLAT_GYPSUM_PLASTERBOARD_BOTTOM_Z = min(
    ROOF_REFERENCE_FLAT_LINING_BOTTOM_Z,
    purlin_bottom_z-ROOF_LINING_BATTEN_SIZE[1]-GYPSUM_PLASTERBOARD_THICKNESS,
)
KITCHEN_GYPSUM_PLASTERBOARD_BOTTOM_Z = (
    purlin_support_top_z-ROOF_LINING_BATTEN_SIZE[1]-GYPSUM_PLASTERBOARD_THICKNESS
)
ROOF_LINING_STEP_Y = GARDEN_ROOMS_WALL_CENTER_Y
ROOF_LINING_ZONES = (
    ("Kitchen", UPPER_FRONT_WALL_THICKNESS, ROOF_LINING_STEP_Y,
     KITCHEN_GYPSUM_PLASTERBOARD_BOTTOM_Z),
    ("Garden", ROOF_LINING_STEP_Y, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS,
     FLAT_GYPSUM_PLASTERBOARD_BOTTOM_Z),
)
if KITCHEN_GYPSUM_PLASTERBOARD_BOTTOM_Z-UPPER_FINISHED_FLOOR_HEIGHT < 2.60:
    raise ValueError("Kitchen ceiling below the saddles must retain 2600 mm clear height")


def roof_lining_bottom_at(x, y):
    """Finished lining profile, including the lower street-side ceiling."""
    flat = (KITCHEN_GYPSUM_PLASTERBOARD_BOTTOM_Z if y < ROOF_LINING_STEP_Y
            else FLAT_GYPSUM_PLASTERBOARD_BOTTOM_Z)
    return min(flat, *(plane_height_at(
        *offset_plane(*plane.points, offset=GYPSUM_PLASTERBOARD_BOTTOM), x=x, y=y,
    ) for plane in (roof_east, roof_west)))


def roof_lining_junction_x(plane, bottom_z):
    """Meet a horizontal lining with the unchanged sloped visible face."""
    points = offset_plane(*plane.points, offset=GYPSUM_PLASTERBOARD_BOTTOM)
    z0 = plane_height_at(*points, x=0, y=0)
    dz_dx = plane_height_at(*points, x=1, y=0)-z0
    return (bottom_z-z0)/dz_dx
roof_angle_degrees = math.degrees(math.atan2(
    math.hypot(roof_east.z_axis[0], roof_east.z_axis[1]), roof_east.z_axis[2],
))
roof_slope_percent = 100*math.tan(math.radians(roof_angle_degrees))
print(f"Roof angle: {roof_angle_degrees:.2f}° ({roof_slope_percent:.2f}%)")
rafter_support_span = math.dist(roof_east.points[0], roof_east.points[2])
roof_ridge_point = roof_east.to_world((*roof_east.to_local_xy((roof_ridge_x, 0)), 0))
rafter_upper_span = math.dist(roof_east.points[2], roof_ridge_point)
print(f"Rafter span (wall plate to purlin): {rafter_support_span:.3f} m")
print(f"Rafter upper span (purlin to ridge): {rafter_upper_span:.3f} m")

# Keep the roof slopes at the gable sides and cap the masonry below the purlins.
gable_wall_cuts = tuple(
    offset_plane(*plane.points, offset=RAFTER_Z_OFFSET)
    for plane in (roof_east, roof_west)
)
gable_wall_height = roof_ridge_point[2]-UPPER_FLOOR_START+RAFTER_HEIGHT
gable_masonry_height = purlin_bottom_z-UPPER_FLOOR_START
gable_masonry_cuts = (
    *gable_wall_cuts,
    ((0, 0, purlin_bottom_z), (1, 0, purlin_bottom_z), (0, 1, purlin_bottom_z)),
)
wall_front_u = upper.wall(
    (BWT, 0), (HOUSE_WIDTH-BWT, 0), wall_type=upper_front_wall_type,
    height=gable_masonry_height, cuts=gable_masonry_cuts,
)
wall_west_u = upper.wall(
    (HOUSE_WIDTH, 0), (HOUSE_WIDTH, HOUSE_DEPTH),
    wall_type=upper_side_wall_type, height=NADEZDIVKA,
)
wall_back_u = upper.wall(
    (HOUSE_WIDTH-BWT, HOUSE_DEPTH), (BWT, HOUSE_DEPTH),
    wall_type=upper_back_wall_type, height=gable_masonry_height, cuts=gable_masonry_cuts,
)
wall_east_u = upper.wall(
    (0, HOUSE_DEPTH), (0, 0), wall_type=upper_side_wall_type, height=NADEZDIVKA,
)
upper_exterior_walls = (wall_front_u, wall_west_u, wall_back_u, wall_east_u)
for wall, name in zip(upper_exterior_walls, ("front", "west", "back", "east")):
    wall.Name = f"Upper {name} wall"
    wall.Description = UPPER_EXTERIOR_WALL_MATERIAL
    common = ifcopenshell.api.pset.add_pset(house.model, product=wall, name="Pset_WallCommon")
    ifcopenshell.api.pset.edit_pset(house.model, pset=common, properties={"LoadBearing": True})

windows_living_room_back = tuple(
    wall_back_u.add_window(
        name=f"Living room back window {index+1}",
        at=(wall_back_u.length-2*UPPER_BACK_WINDOW_WIDTH-UPPER_BACK_WINDOW_GAP)/2
           +index*(UPPER_BACK_WINDOW_WIDTH+UPPER_BACK_WINDOW_GAP),
        width=UPPER_BACK_WINDOW_WIDTH,
        sill_height=UPPER_WINDOW_SILL_HEIGHT,
        height=UPPER_WINDOW_TOP_HEIGHT,
    )
    for index in range(2)
)
window_living_room_front = wall_front_u.add_window(
    name="Living room front window",
    at=BWT+UPPER_FRONT_WINDOW_EAST_CLEARANCE-wall_front_u.start[0],
    width=UPPER_WINDOW_WIDTH,
    sill_height=UPPER_WINDOW_SILL_HEIGHT,
    height=UPPER_WINDOW_TOP_HEIGHT,
)

# Keep clear living-room strips along the east and back sides of the house.
upper_technical_right_x = STAIR_LEFT_X-DRY_WALL_WIDTH
LIVING_ROOM_WIDTH = upper_technical_right_x-UPPER_BATHROOM_WIDTH-DRY_WALL_WIDTH-BWT
living_room_wall_x = BWT+LIVING_ROOM_WIDTH+DRY_WALL_WIDTH/2
upper_partition_cuts = (
    *(offset_plane(*plane.points, offset=GYPSUM_PLASTERBOARD_BOTTOM)
      for plane in (roof_east, roof_west)),
    ((0, 0, FLAT_GYPSUM_PLASTERBOARD_BOTTOM_Z),
     (1, 0, FLAT_GYPSUM_PLASTERBOARD_BOTTOM_Z),
     (0, 1, FLAT_GYPSUM_PLASTERBOARD_BOTTOM_Z)),
)
# The side partition steps towards the chimney before the middle masonry wall.
upper_bearing_wall_center_y = (
    wall_garden_rooms_g.start[1]+wall_garden_rooms_g.body_offset+wall_garden_rooms_g.thickness/2
)
living_room_right_wall_y = upper_bearing_wall_center_y
living_room_right_wall_front_y = living_room_right_wall_y-UPPER_BEARING_WALL_THICKNESS/2
living_room_back_face_y = living_room_right_wall_y+UPPER_BEARING_WALL_THICKNESS/2
living_room_return_back_y = living_room_right_wall_front_y-LIVING_ROOM_PARTITION_RETURN_CLEARANCE
living_room_return_y = living_room_return_back_y-DRY_WALL_WIDTH/2
living_room_return_front_y = living_room_return_y-DRY_WALL_WIDTH/2
living_room_chimney_face_x = CHIMNEY_CENTER[0]-CHIMNEY_SIZE[0]/2
living_room_chimney_wall_x = living_room_chimney_face_x+DRY_WALL_WIDTH/2
upper_hallway_living_wall_x = living_room_chimney_face_x+DRY_WALL_WIDTH
living_room_step_towards_west = living_room_chimney_wall_x > living_room_wall_x
living_room_step_y = living_room_return_back_y if living_room_step_towards_west else living_room_return_front_y
upper_hallway_living_step_y = living_room_return_front_y if living_room_step_towards_west else living_room_return_back_y
wall_living_room_side_u = upper.wall(
    (living_room_wall_x, UPPER_TECHNICAL_CROSS_Y-DRY_WALL_WIDTH/2),
    (living_room_wall_x, living_room_return_y),
    wall_type=dry_wall, height=gable_wall_height, cuts=upper_partition_cuts,
)
wall_living_room_return_u = upper.wall(
    (living_room_wall_x, living_room_return_y), (living_room_chimney_wall_x, living_room_return_y),
    wall_type=dry_wall, height=gable_wall_height, cuts=upper_partition_cuts,
)
# Leave the chimney itself exposed on the same plane, rather than putting
# a second drywall volume through its masonry.
wall_living_room_chimney_front_u = upper.wall(
    (living_room_chimney_wall_x, living_room_return_y),
    (living_room_chimney_wall_x, CHIMNEY_CENTER[1]-CHIMNEY_SIZE[1]/2),
    wall_type=dry_wall, height=gable_wall_height, cuts=upper_partition_cuts,
)
# The living-room face runs straight from the chimney to the masonry opening's
# garden-side jamb. Horizontal/vertical end cuts keep it out of both solids.
living_room_diagonal_start = np.array((living_room_chimney_face_x, CHIMNEY_CENTER[1]+CHIMNEY_SIZE[1]/2))
living_room_diagonal_end = np.array((LIVING_ROOM_OPENING_END_X, living_room_back_face_y))
living_room_diagonal_delta = living_room_diagonal_end-living_room_diagonal_start
if np.any(living_room_diagonal_delta <= 0):
    raise ValueError("the chimney diagonal must lead towards the opening's garden-side jamb")
living_room_diagonal_tangent = living_room_diagonal_delta/np.linalg.norm(living_room_diagonal_delta)
living_room_diagonal_normal = np.array((-living_room_diagonal_tangent[1], living_room_diagonal_tangent[0]))

def living_room_diagonal_living_x(y):
    return float(living_room_diagonal_start[0]+living_room_diagonal_delta[0]
                 *(y-living_room_diagonal_start[1])/living_room_diagonal_delta[1])

def living_room_diagonal_hall_x(y):
    return living_room_diagonal_living_x(y)+DRY_WALL_WIDTH/abs(living_room_diagonal_normal[0])

living_room_diagonal_hall_end_y = living_room_diagonal_end[1]-DRY_WALL_WIDTH/living_room_diagonal_normal[1]
wall_living_room_chimney_back_u = upper.wall(
    tuple(living_room_diagonal_start-living_room_diagonal_normal*DRY_WALL_WIDTH/2-living_room_diagonal_tangent*.2),
    tuple(living_room_diagonal_end-living_room_diagonal_normal*DRY_WALL_WIDTH/2+living_room_diagonal_tangent*.2),
    wall_type=dry_wall, height=gable_wall_height,
    cuts=(*upper_partition_cuts,
          ((0, living_room_diagonal_start[1], 0), (1, living_room_diagonal_start[1], 0), (0, living_room_diagonal_start[1], 1)),
          ((LIVING_ROOM_OPENING_END_X, 0, 0), (LIVING_ROOM_OPENING_END_X, 1, 0), (LIVING_ROOM_OPENING_END_X, 0, 1))),
)
# Above the opening head, the masonry already occupies this part of the wall.
living_room_diagonal_masonry_clearance = ifcopenshell.api.root.create_entity(
    house.model, ifc_class="IfcOpeningElement", predefined_type="OPENING",
    name="Living room diagonal - masonry clearance",
)
living_room_diagonal_clearance_body = ifcopenshell.api.geometry.add_slab_representation(
    house.model, context=house._body_context, depth=gable_wall_height,
    polyline=((living_room_chimney_face_x-.2, living_room_right_wall_front_y),
              (LIVING_ROOM_OPENING_END_X+.2, living_room_right_wall_front_y),
              (LIVING_ROOM_OPENING_END_X+.2, living_room_back_face_y+.2),
              (living_room_chimney_face_x-.2, living_room_back_face_y+.2)),
)
ifcopenshell.api.geometry.assign_representation(house.model, product=living_room_diagonal_masonry_clearance, representation=living_room_diagonal_clearance_body)
ifcopenshell.api.feature.add_feature(house.model, feature=living_room_diagonal_masonry_clearance, element=wall_living_room_chimney_back_u)
living_room_diagonal_clearance_placement = np.eye(4)
living_room_diagonal_clearance_placement[2, 3] = UPPER_FLOOR_START+UPPER_DOOR_TOP_HEIGHT
ifcopenshell.api.geometry.edit_object_placement(house.model, product=living_room_diagonal_masonry_clearance, matrix=living_room_diagonal_clearance_placement, is_si=True)
upper.connect_wall(wall_living_room_side_u, wall_living_room_return_u)
upper.connect_wall(wall_living_room_return_u, wall_living_room_chimney_front_u)
upper_technical_left_x = wall_living_room_side_u.start[0]-wall_living_room_side_u.body_offset
upper_kitchen_right_x = UPPER_STAIRWAY_WALL_X-UPPER_STAIRWAY_WALL_THICKNESS
# Align the cross-wall's street face with the west purlin post's street face.
upper_technical_cross_y = UPPER_TECHNICAL_CROSS_Y
upper_technical_cross_front_y = upper_technical_cross_y-DRY_WALL_WIDTH/2
upper_technical_cross_back_y = upper_technical_cross_y+DRY_WALL_WIDTH/2
upper_toilet_end_front_y = upper_technical_cross_back_y+UPPER_TOILET_DEPTH
upper_toilet_end_y = upper_toilet_end_front_y+DRY_WALL_WIDTH/2
upper_toilet_end_back_y = upper_toilet_end_y+DRY_WALL_WIDTH/2
upper_toilet_door_x = upper_technical_left_x+UPPER_TOILET_DOOR_SIDE_CLEARANCE
upper_toilet_door_end_x = upper_toilet_door_x+UPPER_TOILET_DOOR_OPENING_WIDTH
upper_toilet_door_y = upper_toilet_end_y
LIVING_ROOM_WALL_FRONT_Y = living_room_right_wall_front_y
LIVING_ROOM_DEPTH = HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS-living_room_back_face_y
living_room_wall_y = living_room_right_wall_y
# Keep the source-wall centre below the sloped ceiling so the clipping
# retains the wall below it rather than the wedge above the roof plane.
living_room_right_wall_height = min(
    gable_wall_height,
    2*(min(plane_height_at(
        *cut, x=(living_room_wall_x+DRY_WALL_WIDTH/2+HOUSE_WIDTH-BWT)/2,
        y=living_room_right_wall_y,
    ) for cut in upper_partition_cuts)-UPPER_FLOOR_START)-0.01,
)
# One continuous masonry wall replaces both VPC returns and the SDK between them.
# Cut the slopes 50 mm below the rafter tops; keep the cap below the purlins.
upper_bearing_wall_cuts = (
    *(offset_plane(
        *plane.points,
        offset=RAFTER_Z_OFFSET+RAFTER_HEIGHT-UPPER_BEARING_WALL_RAFTER_TOP_CLEARANCE,
    ) for plane in (roof_east, roof_west)),
    gable_masonry_cuts[-1],  # Horizontal plane at the purlin underside.
)
wall_living_room_back_u = upper.wall(
    (BWT, upper_bearing_wall_center_y), (HOUSE_WIDTH-BWT, upper_bearing_wall_center_y),
    wall_type=upper_bearing_wall_type, height=gable_masonry_height, cuts=upper_bearing_wall_cuts,
)
wall_living_room_back_u.Name = f"Upper load-bearing wall - {GARDEN_ROOMS_WALL_MATERIAL}"
wall_living_room_back_u.Description = GARDEN_ROOMS_WALL_MATERIAL
common = ifcopenshell.api.pset.add_pset(house.model, product=wall_living_room_back_u, name="Pset_WallCommon")
ifcopenshell.api.pset.edit_pset(house.model, pset=common, properties={"LoadBearing": True})
upper_bearing_wall_region = box(
    BWT, living_room_right_wall_front_y, HOUSE_WIDTH-BWT, living_room_back_face_y,
)
# Centre the Porfix section over the ground wall. The bathroom drywall keeps
# its existing face, stepping 30 mm in from the thicker masonry on the stair side.
upper_technical_wall_x = STAIR_LEFT_X-DRY_WALL_WIDTH/2
living_room_door_opening_x = HOUSE_WIDTH-BWT-LIVING_ROOM_DOOR_WEST_CLEARANCE-ROOM_DOOR_OPENING_WIDTH
wall_kitchen_stairway_u = upper.wall(
    (UPPER_STAIRWAY_WALL_X, UPPER_FRONT_WALL_THICKNESS),
    (UPPER_STAIRWAY_WALL_X, upper_technical_cross_front_y),
    wall_type=mid_wall_type, height=gable_masonry_height,
    cuts=upper_bearing_wall_cuts,
)
wall_kitchen_stairway_u.Name = f"Kitchen - stairway load-bearing wall - {GARDEN_ROOMS_WALL_MATERIAL}"
wall_kitchen_stairway_u.Description = GARDEN_ROOMS_WALL_MATERIAL
common = ifcopenshell.api.pset.add_pset(house.model, product=wall_kitchen_stairway_u, name="Pset_WallCommon")
ifcopenshell.api.pset.edit_pset(house.model, pset=common, properties={"LoadBearing": True})
wall_technical_stairway_u = upper.wall(
    (upper_technical_wall_x, upper_technical_cross_front_y),
    (upper_technical_wall_x, upper_toilet_end_y),
    wall_type=dry_wall, height=living_room_right_wall_height, cuts=upper_partition_cuts,
)
wall_toilet_end_u = upper.wall(
    (upper_technical_left_x, upper_toilet_end_y),
    (upper_technical_wall_x, upper_toilet_end_y),
    wall_type=dry_wall, height=living_room_right_wall_height, cuts=upper_partition_cuts,
)
upper.connect_wall(wall_technical_stairway_u, wall_toilet_end_u)
wall_technical_cross_u = upper.wall(
    (upper_technical_left_x, upper_technical_cross_y),
    (upper_technical_right_x, upper_technical_cross_y),
    wall_type=dry_wall, height=living_room_right_wall_height, cuts=upper_partition_cuts,
)
upper_toilet_door = wall_toilet_end_u.add_door(
    name="Upper toilet door",
    at=upper_toilet_door_x-wall_toilet_end_u.start[0],
    opening_width=UPPER_TOILET_DOOR_OPENING_WIDTH,
    width=UPPER_TOILET_DOOR_WIDTH,
    height=UPPER_DOOR_TOP_HEIGHT,
    clear_height=UPPER_DOOR_CLEAR_HEIGHT,
    sill_height=UPPER_FLOOR_THICKNESS,
    operation="SINGLE_SWING_LEFT",  # Opens north into the hallway, outside the bathroom.
)
living_room_door = wall_living_room_back_u.add_door(
    name="Living room door",
    # Measure the construction opening from the west wall's inner face.
    at=living_room_door_opening_x-wall_living_room_back_u.start[0],
    opening_width=ROOM_DOOR_OPENING_WIDTH,
    width=ROOM_DOOR_WIDTH,
    height=UPPER_DOOR_TOP_HEIGHT,
    clear_height=UPPER_DOOR_CLEAR_HEIGHT,
    sill_height=0.0,
    operation="SINGLE_SWING_RIGHT",
)
living_room_opening = wall_living_room_back_u.add_opening(
    name="Living room - kitchen opening",
    at=BWT+LIVING_ROOM_OPENING_EAST_CLEARANCE-wall_living_room_back_u.start[0],
    width=LIVING_ROOM_OPENING_WIDTH,
    plan_mask_width=tuple(
        living_room_diagonal_living_x(y)-(BWT+LIVING_ROOM_OPENING_EAST_CLEARANCE)
        for y in (living_room_right_wall_front_y, living_room_back_face_y)
    ),
    height=UPPER_DOOR_TOP_HEIGHT,
    sill_height=0.0,
)
# Continue the finished floor through this passage between the two parts of 1.01.
upper_bearing_wall_region = upper_bearing_wall_region.difference(box(
    BWT+LIVING_ROOM_OPENING_EAST_CLEARANCE, living_room_right_wall_front_y,
    BWT+LIVING_ROOM_OPENING_EAST_CLEARANCE+LIVING_ROOM_OPENING_WIDTH, living_room_back_face_y,
))
for wall, name in (
    (wall_living_room_side_u, "Living room - side partition"),
    (wall_living_room_return_u, "Living room - chimney return"),
    (wall_living_room_chimney_front_u, "Living room - partition before chimney"),
    (wall_living_room_chimney_back_u, "Living room - diagonal partition after chimney"),
    (wall_technical_stairway_u, "Technika - stairway partition"),
    (wall_toilet_end_u, "Toilet - end partition"),
    (wall_technical_cross_u, "Technika - toilet cross partition"),
):
    wall.Name = name
    common = ifcopenshell.api.pset.add_pset(house.model, product=wall, name="Pset_WallCommon")
    ifcopenshell.api.pset.edit_pset(house.model, pset=common, properties={"LoadBearing": False})

upper_floor_layer_settings = dict(
    thickness=UPPER_FLOOR_THICKNESS,
    insulation_thickness=UPPER_FLOOR_THICKNESS-CEMFLOW_AND_FINISH_THICKNESS,
    insulation_material=FLOOR_INSULATION_MATERIAL,
    buildup_material=FLOOR_BUILDUP_MATERIAL,
    color="#ffff80",
)
living_room_outline = Polygon((
    (BWT, UPPER_FRONT_WALL_THICKNESS),
    (upper_kitchen_right_x, UPPER_FRONT_WALL_THICKNESS),
    (upper_kitchen_right_x, upper_technical_cross_front_y),
    (living_room_wall_x-DRY_WALL_WIDTH/2, upper_technical_cross_front_y),
    (living_room_wall_x-DRY_WALL_WIDTH/2, living_room_step_y),
    (living_room_chimney_face_x, living_room_step_y),
    tuple(living_room_diagonal_start),
    tuple(living_room_diagonal_end),
    (HOUSE_WIDTH-BWT, living_room_back_face_y),
    (HOUSE_WIDTH-BWT, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS),
    (BWT, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS),
)).difference(upper_bearing_wall_region).difference(box(
    CHIMNEY_CENTER[0]-CHIMNEY_SIZE[0]/2, CHIMNEY_CENTER[1]-CHIMNEY_SIZE[1]/2,
    CHIMNEY_CENTER[0]+CHIMNEY_SIZE[0]/2, CHIMNEY_CENTER[1]+CHIMNEY_SIZE[1]/2,
))
# Both sides retain room 1.01, whether connected through a passage or separate.
living_room_regions = sorted(
    (living_room_outline,) if living_room_outline.geom_type == "Polygon" else living_room_outline.geoms,
    key=lambda region: -region.centroid.y,
)
living_room_floor_parts = tuple(
    upper.floor_layer(
        "Obývací pokoj + KK" if index == 0 else "Obývací pokoj - kuchyňská část",
        room_id="1.01", outline=tuple(region.exterior.coords)[:-1],
        **upper_floor_layer_settings,
    )
    for index, region in enumerate(living_room_regions)
)
living_room = living_room_floor_parts[0]
upper_toilet_outline = box(
    upper_technical_left_x, upper_technical_cross_back_y,
    upper_technical_right_x, upper_toilet_end_front_y,
)
upper_toilet_room = upper.floor_layer(
    "Zachod", room_id="1.02", outline=tuple(upper_toilet_outline.exterior.coords)[:-1],
    **upper_floor_layer_settings,
)
upper_hallway_outline = Polygon((
    (STAIR_LEFT_X, STAIR_UPPER_END_Y),
    (HOUSE_WIDTH-BWT, STAIR_UPPER_END_Y),
    (HOUSE_WIDTH-BWT, living_room_right_wall_front_y),
    (living_room_diagonal_hall_x(living_room_right_wall_front_y), living_room_right_wall_front_y),
    (living_room_diagonal_hall_x(living_room_diagonal_start[1]), living_room_diagonal_start[1]),
    (upper_hallway_living_wall_x, living_room_diagonal_start[1]),
    (upper_hallway_living_wall_x, upper_hallway_living_step_y),
    (upper_technical_left_x, upper_hallway_living_step_y),
    (upper_technical_left_x, upper_toilet_end_back_y),
    (STAIR_LEFT_X, upper_toilet_end_back_y),
)).union(box(
    upper_toilet_door_x, upper_toilet_end_front_y,
    upper_toilet_door_end_x, upper_toilet_end_back_y,
)).union(Polygon((
    (living_room_diagonal_hall_x(living_room_right_wall_front_y), living_room_right_wall_front_y),
    (LIVING_ROOM_OPENING_END_X, living_room_right_wall_front_y),
    (LIVING_ROOM_OPENING_END_X, living_room_diagonal_hall_end_y),
))).difference(box(
    CHIMNEY_CENTER[0]-CHIMNEY_SIZE[0]/2, CHIMNEY_CENTER[1]-CHIMNEY_SIZE[1]/2,
    CHIMNEY_CENTER[0]+CHIMNEY_SIZE[0]/2, CHIMNEY_CENTER[1]+CHIMNEY_SIZE[1]/2,
)).difference(upper_bearing_wall_region)
upper_hallway = upper.floor_layer(
    "Chodba", room_id="1.03", outline=tuple(upper_hallway_outline.exterior.coords)[:-1],
    **upper_floor_layer_settings,
)
upper_room_floors = (living_room, upper_toilet_room, upper_hallway)
upper_room_windows = {
    living_room.room_id: (window_living_room_front, *windows_living_room_back),
    upper_hallway.room_id: (),
    upper_toilet_room.room_id: (),
}

# Single living-room unit on the street face of the middle wall, east of the
# large opening. Cold-weather operation may use higher fan speed or the stove.
upper_fan_coil_center = (
    BWT+LIVING_ROOM_OPENING_EAST_CLEARANCE/2,
    living_room_right_wall_front_y-LIVING_ROOM_FAN_COIL_WALL_GAP-LIVING_ROOM_FAN_COIL_SIZE[1]/2,
)
upper_fan_coil_bottom = UPPER_FINISHED_FLOOR_HEIGHT-upper.elevation
upper_fan_coil = upper.fan_coil(
    "Fan coil 1.01 street console", center=upper_fan_coil_center, size=LIVING_ROOM_FAN_COIL_SIZE,
    start_height=upper_fan_coil_bottom, rotation=0, form="console", label="FCU",
    console_foot_height=FAN_COIL_FOOT_HEIGHT,
)
upper_fan_coils = (upper_fan_coil,)

# Reuse the old house's technical-equipment sizes, with small wall gaps.
upper_fixture_wall_gap = 0.05
# Keep the upper washer fixed when the ground-floor bathroom partition moves.
upper_fixture_front_reference_y = CEILING_ROOM3_SPLIT_Y+0.175  # Retain the former partition face independently of ground-floor wall thickness.
upper_hallway_right_depth = living_room_right_wall_front_y-STAIR_UPPER_END_Y
upper_washing_machine = upper.furniture(
    "Pračka", kind="USERDEFINED", size=(0.7, 0.7, 0.8), color="#ffffff",
    center=(HOUSE_WIDTH-BWT-0.3-upper_fixture_wall_gap-0.35,
            max(STAIR_UPPER_END_Y+upper_hallway_right_depth/4,
                upper_fixture_front_reference_y+upper_fixture_wall_gap+0.35)),
    start_height=UPPER_FLOOR_THICKNESS+0.03,
)
# Return the basin to the gardenward half of the hallway beside the washer.
upper_basin_center_x = HOUSE_WIDTH-BWT-0.4-upper_fixture_wall_gap-UPPER_BASIN_SIZE[1]/2
upper_basin_center_y = min(
    STAIR_UPPER_END_Y+3*upper_hallway_right_depth/4,
    living_room_right_wall_front_y-upper_fixture_wall_gap-UPPER_BASIN_SIZE[0]/2,
)
upper_hallway_basin = upper.asset(
    "Umyvadlo", asset="basin_large", size=UPPER_BASIN_SIZE,
    center=(upper_basin_center_x, upper_basin_center_y),
    start_height=UPPER_FLOOR_THICKNESS+0.85-0.25,
    rotation=-90,  # Front towards -X, facing into the hallway from the west wall.
)
# Top-left corner of warm S.05, on the concrete S.04/S.05 wall.
# The service face points right into S.05; both corner gaps remain 50 mm.
recuperation_room = basement_finished_room_regions[RECUPERATION_ROOM_ID]
recuperation_wall_face_x = recuperation_room.bounds[0]
recuperation_opening_y = float(ifcopenshell.util.placement.get_local_placement(
    basement_stairway_opening.ObjectPlacement,
)[1, 3])
basement_recuperation_center = (
    recuperation_wall_face_x+RECUPERATION_WALL_CLEARANCE+RECUPERATION_SIZE[1]/2,
    recuperation_room.bounds[3]-RECUPERATION_WALL_CLEARANCE-RECUPERATION_SIZE[0]/2,
)
recuperation_door_clearance = (
    basement_recuperation_center[1]-RECUPERATION_SIZE[0]/2
    -recuperation_opening_y-BASEMENT_OPENING_WIDTH
)
if recuperation_door_clearance < RECUPERATION_OPENING_CLEARANCE-1e-9:
    raise ValueError("HERU must clear the S.04/S.05 doorway by at least 150 mm")
upper_toilet_center = (
    upper_technical_right_x - 0.5,
    UPPER_TECHNICAL_CROSS_Y+PURLIN_SUPPORT_SIZE[1]/2+upper_fixture_wall_gap+0.35,
)
basement_recuperation = basement.furniture(
    "Rekuperace", kind="USERDEFINED", size=RECUPERATION_SIZE, color="#ffff00",
    center=basement_recuperation_center,
    rotation=90, label_rotation=0,  # Service face right into S.05.
    start_height=BASEMENT_ROOM_FLOOR_THICKNESSES[RECUPERATION_ROOM_ID]+RECUPERATION_BOTTOM_ABOVE_FLOOR,
)
basement_recuperation_service_region = box(
    basement_recuperation_center[0]+RECUPERATION_SIZE[1]/2,
    basement_recuperation_center[1]-RECUPERATION_SIZE[0]/2,
    basement_recuperation_center[0]+RECUPERATION_SIZE[1]/2+RECUPERATION_SERVICE_CLEARANCE,
    basement_recuperation_center[1]+RECUPERATION_SIZE[0]/2,
)
if not recuperation_room.covers(basement_recuperation_service_region):
    raise ValueError("HERU service space must fit inside S.05")
upper_toilet = upper.asset(
    "Upper bathroom WC", asset="toilet_with_cistern",
    center=upper_toilet_center,
    rotation=180,
    start_height=UPPER_FLOOR_THICKNESS,
)
# Kitchen on the living-room side of the vertical SDK wall, toward the front.
kitchen_wall_face_x = wall_living_room_side_u.start[0]-(
    wall_living_room_side_u.body_offset+wall_living_room_side_u.thickness
)
kitchen_center_x = kitchen_wall_face_x-KITCHEN_WALL_GAP-KITCHEN_UNIT_SIZE[0]/2
kitchen_lower_wall_face_x = upper_kitchen_right_x
kitchen_lower_center_x = kitchen_lower_wall_face_x-KITCHEN_WALL_GAP-KITCHEN_UNIT_SIZE[0]/2
kitchen_cooker_y = upper_bearing_wall_center_y-1.0-KITCHEN_UNIT_SIZE[1]/2
kitchen_sink_start_y = upper_technical_cross_front_y
kitchen_sink_end_y = kitchen_cooker_y-KITCHEN_UNIT_SIZE[1]/2
kitchen_sink_length = kitchen_sink_end_y-kitchen_sink_start_y
if kitchen_sink_length <= 0:
    raise ValueError("the sink unit must fit between the cooker and bathroom street wall")
kitchen_sink_y = (kitchen_sink_start_y+kitchen_sink_end_y)/2
kitchen_dishwasher_y = kitchen_sink_start_y-KITCHEN_WALL_GAP-KITCHEN_UNIT_SIZE[1]/2
kitchen_fridge_y = kitchen_dishwasher_y-KITCHEN_UNIT_SIZE[1]/2-FRIDGE_SIZE[1]/2
kitchen_start_height = UPPER_FLOOR_THICKNESS+0.03
kitchen_cooker = upper.furniture(
    "Sporák", kind="USERDEFINED", size=KITCHEN_UNIT_SIZE,
    center=(kitchen_center_x, kitchen_cooker_y), start_height=kitchen_start_height,
)
kitchen_sink = upper.furniture(
    "Dřez", kind="USERDEFINED",
    size=(KITCHEN_UNIT_SIZE[0], kitchen_sink_length, KITCHEN_UNIT_SIZE[2]),
    center=(kitchen_center_x, kitchen_sink_y), start_height=kitchen_start_height,
)
kitchen_dishwasher = upper.furniture(
    "Myčka", kind="USERDEFINED", size=KITCHEN_UNIT_SIZE,
    center=(kitchen_lower_center_x, kitchen_dishwasher_y), start_height=kitchen_start_height,
)
kitchen_fridge = upper.furniture(
    "Lednice", kind="USERDEFINED", size=FRIDGE_SIZE,
    center=(kitchen_lower_center_x, kitchen_fridge_y),
    start_height=kitchen_start_height,
)
kitchen_front_counter_start_y = UPPER_FRONT_WALL_THICKNESS+KITCHEN_WALL_GAP
kitchen_front_counter_start_x = BWT+KITCHEN_WALL_GAP
kitchen_front_counter_end_x = kitchen_lower_wall_face_x-KITCHEN_WALL_GAP
kitchen_front_counter = upper.furniture(
    "Kuchyňská linka - přední stěna", label="Kuch.\nLinka", kind="USERDEFINED",
    size=(kitchen_front_counter_end_x-kitchen_front_counter_start_x,
          KITCHEN_UNIT_SIZE[0], KITCHEN_UNIT_SIZE[2]),
    center=((kitchen_front_counter_start_x+kitchen_front_counter_end_x)/2,
            kitchen_front_counter_start_y+KITCHEN_UNIT_SIZE[0]/2),
    start_height=kitchen_start_height,
)
dining_table_center_y = min(
    kitchen_cooker_y,
    upper_fan_coil_center[1]-LIVING_ROOM_FAN_COIL_SIZE[1]/2
    -DINING_TABLE_FAN_COIL_CLEARANCE-DINING_TABLE_SIZE[1]/2,
)
living_room_dining_table = upper.asset(
    "Jídelní stůl", asset="retail_4_seater_rectangular_table", size=DINING_TABLE_SIZE,
    center=(BWT+DINING_TABLE_WALL_GAP+DINING_TABLE_SIZE[0]/2, dining_table_center_y),
    start_height=UPPER_FLOOR_THICKNESS,
)
# Reuse the old seating assets in an L at the garden/east corner.
living_room_sofa = upper.asset(
    "Gauč", asset="3_seater_sofa", size=SOFA_SIZE, rotation=90,
    center=(BWT+SEATING_WALL_GAP+SOFA_SIZE[1]/2,
            HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS-SEATING_WALL_GAP-SOFA_SIZE[0]/2),
    start_height=UPPER_FLOOR_THICKNESS,
)
living_room_armchair = upper.asset(
    "Křeslo", asset="1_seater_sofa", size=ARMCHAIR_SIZE,
    center=(BWT+SEATING_WALL_GAP+SOFA_SIZE[1]+SEATING_GAP+ARMCHAIR_SIZE[0]/2,
            HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS-SEATING_WALL_GAP-ARMCHAIR_SIZE[1]/2),
    start_height=UPPER_FLOOR_THICKNESS,
)
kamna = upper.furniture(
    "Kamna", kind="USERDEFINED", size=STOVE_SIZE, color="#ffff2B",
    center=(kitchen_center_x-0.6, CHIMNEY_CENTER[1]+0.6),
    start_height=UPPER_FLOOR_THICKNESS+0.05,
    rotation=45,  # Front toward the garden / back wall (+Y).
)
# Keep the plan label upright independently of the stove's facing direction.
for assignment in kamna.ReferencedBy:
    for annotation in assignment.RelatedObjects:
        if annotation.is_a("IfcAnnotation") and annotation.Name == "Kamna Label":
            label_placement = ifcopenshell.util.placement.get_local_placement(annotation.ObjectPlacement)
            label_placement[:3, :3] = np.eye(3)
            ifcopenshell.api.geometry.edit_object_placement(
                house.model, product=annotation, matrix=label_placement, is_si=True,
            )

rafter_pairs = tuple(
    tuple(
        plane.beam(
            f"Krokev {index} - {side}",
            start=plane.to_local_xy((eave_x+overshoot, y)),
            end=plane.to_local_xy((roof_ridge_x-overshoot, y)),
            size=RAFTER_SIZE,
            z_offset=RAFTER_Z_OFFSET,
            kind="RAFTER",
            extra_cuts=(
                ((eave_x+(ROOF_EAVE_SETBACK if side == "východ" else -ROOF_EAVE_SETBACK), 0, 0),
                 (eave_x+(ROOF_EAVE_SETBACK if side == "východ" else -ROOF_EAVE_SETBACK), 1, 0),
                 (eave_x+(ROOF_EAVE_SETBACK if side == "východ" else -ROOF_EAVE_SETBACK), 0, 1)),
            ),
        )
        for plane, side, eave_x, overshoot in (
            (roof_east, "východ", east_eave_x, -1.0),
            (roof_west, "západ", west_eave_x, 1.0),
        )
    )
    for index, y in enumerate(RAFTER_Y_POSITIONS, 1)
)

collar_tie_cuts = tuple(
    offset_plane(*plane.points, offset=RAFTER_Z_OFFSET+RAFTER_HEIGHT)
    for plane in (roof_east, roof_west)
)
collar_ties = tuple(
    upper.beam(
        f"Kleština {index} - {side}",
        start=(0, y+offset, purlin_top_z+COLLAR_TIE_SIZE[1]/2),
        end=(HOUSE_WIDTH, y+offset, purlin_top_z+COLLAR_TIE_SIZE[1]/2),
        size=COLLAR_TIE_SIZE, cuts=collar_tie_cuts,
    )
    for index, y in enumerate(RAFTER_Y_POSITIONS, 1)
    for side, offset in (
        ("ulice", -(RAFTER_THICKNESS+COLLAR_TIE_SIZE[0])/2),
        ("zahrada", (RAFTER_THICKNESS+COLLAR_TIE_SIZE[0])/2),
    )
)

roof_layer_storeys = {
    name: house.storey(f"Roof - {name}", elevation=UPPER_FLOOR_START)
    for name in (
        "Thermal insulation under rafters", "Vapour barrier", "Gypsum fibreboard",
        "Timber boarding", "Roofing underlay", "Counter-battens", "Tile battens", "Roof tiles",
    )
}
for layer_name, layer_storey in roof_layer_storeys.items():
    layer_storey.element.ObjectType = "ROOF_LAYER"
    layer_storey.element.Description = f"Visibility container for {layer_name}"


def roof_slope_limits(plane, x_limits, offsets, *, cover=False):
    """Intersect the vertical and horizontal eave limits at each layer face."""
    intervals = []
    for z in offsets:
        lo, hi = sorted((x-plane.origin[0]-z*plane.z_axis[0])/plane.y_axis[0] for x in x_limits)
        cut_y = (ROOF_EAVE_CUT_Z-plane.origin[2]-z*plane.z_axis[2])/plane.y_axis[2]
        if plane.y_axis[2]>0:
            lo = max(lo, cut_y)
        else:
            hi = min(hi, cut_y)
        if lo>=hi:
            raise ValueError(f"{plane.Name}: roof eave cut leaves no layer span")
        intervals.append((lo, hi))
    if cover:
        return min(lo for lo, hi in intervals), max(hi for lo, hi in intervals)
    return max(lo for lo, hi in intervals), min(hi for lo, hi in intervals)


def roof_layer_outline(plane, x_limits, y_limits, offset, thickness):
    """Overshoot only the clipped slope ends; retain exact gable endpoints."""
    lo, hi = roof_slope_limits(plane, x_limits, (offset, offset+thickness), cover=True)
    first, last = sorted(plane.to_local_xy((plane.origin[0], y))[0] for y in y_limits)
    return ((first, lo-0.1), (last, lo-0.1), (last, hi+0.1), (first, hi+0.1))


def roof_vertical_cut(x):
    return ((x, 0, 0), (x, 1, 0), (x, 0, 1))


def cut_roof_layer_at_purlin(layer, index):
    """Leave exposed supporting timber where it crosses the sloped inner finish."""
    opening = ifcopenshell.api.root.create_entity(
        house.model, ifc_class="IfcOpeningElement", predefined_type="OPENING",
        name=f"{layer.Name} - purlin clearance",
    )
    opening.ObjectType = "ROOF_SUPPORT_CLEARANCE"
    half_width = PURLIN_SIZE[0]/2
    x = PURLIN_X_POSITIONS[index]
    # The opening matches the timber volume, extending beyond the finish along Y.
    representation = ifcopenshell.api.geometry.add_slab_representation(
        house.model, context=house._body_context, depth=PURLIN_SIZE[1],
        polyline=((x-half_width, -WALL_PLATE_OVERHANG),
                  (x+half_width, -WALL_PLATE_OVERHANG),
                  (x+half_width, HOUSE_DEPTH+WALL_PLATE_OVERHANG),
                  (x-half_width, HOUSE_DEPTH+WALL_PLATE_OVERHANG)),
    )
    ifcopenshell.api.geometry.assign_representation(house.model, product=opening, representation=representation)
    ifcopenshell.api.feature.add_feature(house.model, feature=opening, element=layer)
    placement = np.eye(4)
    placement[2, 3] = PURLIN_Z-PURLIN_SIZE[1]/2
    ifcopenshell.api.geometry.edit_object_placement(house.model, product=opening, matrix=placement, is_si=True)


def add_timber_clearances(elements, members):
    """Expose the new frame where its actual solids pass through inner finishes."""
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)

    def bounds(element):
        shape = ifcopenshell.geom.create_shape(settings, element)
        vertices = np.asarray(shape.geometry.verts).reshape(-1, 3)
        used = vertices[np.unique(shape.geometry.faces)]
        return used.min(axis=0), used.max(axis=0)

    member_bounds = [(member, bounds(member)) for member in members]
    for element in elements:
        low, high = bounds(element)
        for member, (member_low, member_high) in member_bounds:
            if np.any(np.minimum(high, member_high)-np.maximum(low, member_low) <= 1e-8):
                continue
            opening = ifcopenshell.api.root.create_entity(
                house.model, ifc_class="IfcOpeningElement", predefined_type="OPENING",
                name=f"{element.Name} - {member.Name} clearance",
            )
            opening.ObjectType = "ROOF_SUPPORT_CLEARANCE"
            body = next(rep for rep in member.Representation.Representations
                        if rep.RepresentationIdentifier == "Body")
            ifcopenshell.api.geometry.assign_representation(house.model, product=opening, representation=body)
            ifcopenshell.api.feature.add_feature(house.model, feature=opening, element=element)
            ifcopenshell.api.geometry.edit_object_placement(
                house.model, product=opening,
                matrix=ifcopenshell.util.placement.get_local_placement(member.ObjectPlacement), is_si=True,
            )


def add_roof_build_up(plane, side, purlin_index, eave_x, inner_wall_x):
    """Build the timber/INTELLO roof, leaving the installation cavity empty."""
    purlin_inner_x = PURLIN_X_POSITIONS[purlin_index]+(1 if purlin_index == 0 else -1)*PURLIN_SIZE[0]/2
    inner_x = (inner_wall_x, purlin_inner_x)
    purlin_bottom_cut = ((0, 0, purlin_bottom_z),
                         (1, 0, purlin_bottom_z), (0, 1, purlin_bottom_z))
    inner_y = (UPPER_FRONT_WALL_THICKNESS, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS)
    outer_x = (eave_x, roof_ridge_x)
    inset_eave_x = eave_x+(ROOF_EAVE_SETBACK if eave_x<roof_ridge_x else -ROOF_EAVE_SETBACK)
    board_x = (inset_eave_x, roof_ridge_x)
    tile_y = (-ROOF_GABLE_OVERHANG, HOUSE_DEPTH+ROOF_GABLE_OVERHANG)
    board_y = (tile_y[0]+ROOF_EAVE_SETBACK, tile_y[1]-ROOF_EAVE_SETBACK)
    definitions = (
        ("Thermal insulation under rafters", THERMAL_INSULATION_UNDER_RAFTERS_BOTTOM,
         THERMAL_INSULATION_UNDER_RAFTERS, "Thermal insulation", "#E8D36D", 0),
        ("Vapour barrier", VAPOUR_BARRIER_BOTTOM, VAPOUR_BARRIER_THICKNESS, "Vapour barrier", "#4A90E2", 0.35),
        ("Timber boarding", ROOF_BOARDING_BOTTOM, ROOF_BOARDING_THICKNESS, "Wood", "#f4d35e", 0),
        ("Roofing underlay", UNDERLAY_BOTTOM, UNDERLAY_THICKNESS, "Roofing underlay", "#3B4148", 0),
        ("Roof tiles", ROOF_TILE_BOTTOM, ROOF_TILE_THICKNESS, "Roof tiles", ROOF_TILE_COLOR, 0),
    )
    layers = []
    for key, offset, thickness, material, color, transparency in definitions:
        is_inner = key in {"Thermal insulation under rafters", "Vapour barrier", "Gypsum fibreboard"}
        is_tile = key=="Roof tiles"
        x_limits = inner_x if is_inner else outer_x if is_tile else board_x
        y_limits = inner_y if is_inner else tile_y if is_tile else board_y
        extra_cuts = (
            (roof_vertical_cut(inner_wall_x), roof_vertical_cut(purlin_inner_x), purlin_bottom_cut) if is_inner
            else () if is_tile else (roof_vertical_cut(inset_eave_x),)
        )
        layer_name = f"{side} {key}"
        if key == "Gypsum fibreboard":
            index = round((offset-GYPSUM_PLASTERBOARD_BOTTOM)/ROOF_FERMACELL_LAYER_THICKNESS)+1
            layer_name = f"{side} Fermacell {index}/{ROOF_FERMACELL_LAYER_COUNT}"
        elif key == "Vapour barrier":
            layer_name = f"{side} INTELLO vapour control membrane"
        elif key == "Roofing underlay":
            layer_name = f"{side} SOLITEX MENTO 3000"
        layer = plane.layer(
            layer_name, outline=roof_layer_outline(plane, x_limits, y_limits, offset, thickness),
            z_offset=offset, thickness=thickness, material=material, color=color,
            transparency=transparency, extra_cuts=extra_cuts,
        )
        if is_tile:
            layer.set_tile_pattern(width=ROOF_TILE_PATTERN_WIDTH, course_length=TILE_BATTEN_SPACING)
        roof_layer_storeys[key].add(layer)
        layers.append(layer)

    # The lower kitchen ceiling meets the slopes outside the saddles.  Keep
    # all three boards below the timber instead of cutting pockets into them.
    for zone, y0, y1, bottom_z in ROOF_LINING_ZONES:
        junction_x = roof_lining_junction_x(plane, bottom_z)
        for index in range(ROOF_FERMACELL_LAYER_COUNT):
            offset = GYPSUM_PLASTERBOARD_BOTTOM+index*ROOF_FERMACELL_LAYER_THICKNESS
            layer = plane.layer(
                f"{side} {zone} Fermacell {index+1}/{ROOF_FERMACELL_LAYER_COUNT}",
                outline=roof_layer_outline(plane, (inner_wall_x, junction_x), (y0, y1),
                                           offset, ROOF_FERMACELL_LAYER_THICKNESS),
                z_offset=offset, thickness=ROOF_FERMACELL_LAYER_THICKNESS,
                material="Gypsum fibreboard", color="#E8E5DE",
                extra_cuts=(roof_vertical_cut(inner_wall_x), roof_vertical_cut(junction_x)),
            )
            roof_layer_storeys["Gypsum fibreboard"].add(layer)
            layers.append(layer)

    # Counter-battens follow the actual, nonuniformly spaced rafter stations.
    lo, hi = roof_slope_limits(
        plane, board_x, (COUNTER_BATTEN_BOTTOM, COUNTER_BATTEN_BOTTOM+COUNTER_BATTEN_SIZE[1]), cover=True,
    )
    for index, y in enumerate(RAFTER_Y_POSITIONS, 1):
        local_x = plane.to_local_xy((plane.origin[0], y))[0]
        batten = plane.beam(
            f"{side} counter-batten {index}", start=(local_x, lo-0.1), end=(local_x, hi+0.1),
            z_offset=COUNTER_BATTEN_BOTTOM, size=COUNTER_BATTEN_SIZE,
            extra_cuts=(roof_vertical_cut(inset_eave_x),),
        )
        roof_layer_storeys["Counter-battens"].add(batten)

    # Tile battens run along the ridge, 320 mm apart measured on the slope.
    lo, hi = roof_slope_limits(plane, board_x, (TILE_BATTEN_BOTTOM, TILE_BATTEN_BOTTOM+TILE_BATTEN_SIZE[1]))
    first, last = sorted(plane.to_local_xy((plane.origin[0], y))[0] for y in board_y)
    row, local_y = 1, lo+TILE_BATTEN_SPACING/2
    while local_y+TILE_BATTEN_SIZE[0]/2 <= hi:
        batten = plane.beam(
            f"{side} tile batten {row}", start=(first, local_y), end=(last, local_y),
            z_offset=TILE_BATTEN_BOTTOM, size=TILE_BATTEN_SIZE,
            extra_cuts=(roof_vertical_cut(inset_eave_x),),
        )
        roof_layer_storeys["Tile battens"].add(batten)
        row += 1
        local_y += TILE_BATTEN_SPACING
    return tuple(layers)


flat_ceiling_plane = roof.plane(
    "Horizontal ceiling",
    points=((0, 0, FLAT_VAPOUR_BARRIER_TOP_Z),
            (1, 0, FLAT_VAPOUR_BARRIER_TOP_Z),
            (0, 1, FLAT_VAPOUR_BARRIER_TOP_Z)),
)


def add_horizontal_roof_layers():
    """Retain INTELLO and form separate kitchen/garden Fermacell ceilings."""
    left = PURLIN_X_POSITIONS[0]+PURLIN_SIZE[0]/2
    right = PURLIN_X_POSITIONS[1]-PURLIN_SIZE[0]/2
    if left >= right:
        raise ValueError("purlins leave no space for the horizontal ceiling")
    outline = ((left, UPPER_FRONT_WALL_THICKNESS), (right, UPPER_FRONT_WALL_THICKNESS),
               (right, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS), (left, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS))
    membrane = flat_ceiling_plane.layer(
        "Horizontal INTELLO vapour control membrane", outline=outline,
        z_offset=-VAPOUR_BARRIER_THICKNESS, thickness=VAPOUR_BARRIER_THICKNESS,
        material="Vapour barrier", color="#4A90E2", transparency=.35,
    )
    roof_layer_storeys["Vapour barrier"].add(membrane)
    layers = [membrane]
    for zone, y0, y1, bottom_z in ROOF_LINING_ZONES:
        left = roof_lining_junction_x(roof_east, bottom_z)
        right = roof_lining_junction_x(roof_west, bottom_z)
        outline = ((left, y0), (right, y0), (right, y1), (left, y1))
        for index in range(ROOF_FERMACELL_LAYER_COUNT):
            layer = flat_ceiling_plane.layer(
                f"Horizontal {zone} Fermacell {index+1}/{ROOF_FERMACELL_LAYER_COUNT}",
                outline=outline,
                z_offset=bottom_z-FLAT_VAPOUR_BARRIER_TOP_Z+index*ROOF_FERMACELL_LAYER_THICKNESS,
                thickness=ROOF_FERMACELL_LAYER_THICKNESS,
                material="Gypsum fibreboard", color="#E8E5DE",
            )
            roof_layer_storeys["Gypsum fibreboard"].add(layer)
            layers.append(layer)
    return tuple(layers)


horizontal_roof_layers = add_horizontal_roof_layers()
roof_layers = (
    *add_roof_build_up(roof_east, "East", 0, east_eave_x, BWT),
    *add_roof_build_up(roof_west, "West", 1, west_eave_x, HOUSE_WIDTH-BWT),
    *horizontal_roof_layers,
)
# Both lining levels terminate inside the transverse masonry wall. Its solid
# head continues above the higher ceiling, including over the openings, so
# the change of height needs no separate Fermacell riser.
# The masonry wall already ends below the purlins; the lining needs a timber pocket.
cut_roof_layer_at_purlin(wall_technical_cross_u, 1)
add_timber_clearances((wall_living_room_back_u, wall_kitchen_stairway_u, wall_technical_stairway_u,
                       wall_toilet_end_u, wall_technical_cross_u), purlin_supports)
add_timber_clearances(
    (wall_living_room_side_u, wall_living_room_return_u,
     wall_living_room_chimney_front_u, wall_living_room_chimney_back_u, wall_living_room_back_u,
     wall_kitchen_stairway_u, wall_technical_stairway_u, wall_toilet_end_u, wall_technical_cross_u,
     *(layer for layer in roof_layers if layer.material_name in
       {"Thermal insulation", "Vapour barrier", "Gypsum fibreboard"})),
    (*purlin_connection_beams, *purlin_saddles, *collar_ties),
)
# Posts still pass through the lining; their tight penetration joints need
# the lining system's fire detail.  Do not remove any saddle-shaped pockets.
add_timber_clearances(
    tuple(layer for layer in roof_layers if layer.material_name == "Gypsum fibreboard"),
    purlin_supports,
)
roof_tiles_top_z = max(
    plane_height_at(
        *offset_plane(*layer.plane.points, offset=layer.z_offset+layer.thickness),
        x=roof_ridge_x, y=HOUSE_DEPTH/2,
    )
    for layer in roof_layers if layer.material_name=="Roof tiles"
)
roof_tiles_lowest_z = min(
    max(ROOF_EAVE_CUT_Z, plane_height_at(
        *offset_plane(*layer.plane.points, offset=layer.z_offset),
        x=east_eave_x if layer.plane is roof_east else west_eave_x,
        y=HOUSE_DEPTH/2,
    ))
    for layer in roof_layers if layer.material_name=="Roof tiles"
)
chimney_top_z = roof_tiles_top_z+CHIMNEY_ABOVE_ROOF
chimney = basement.chimney(
    center=CHIMNEY_CENTER,
    size=CHIMNEY_SIZE,
    height=chimney_top_z-basement.elevation,
    flue_diameter=CHIMNEY_FLUE_DIAMETER,
    start_height=0,
    name="Main chimney",
    material="Chimney",
    color="#B8A99A",
)
chimney_footing = add_chimney_footing(chimney)
chimney_roof_opening = roof.add_opening(
    name="Chimney roof penetration",
    rectangle=(
        (chimney.center[0]-chimney.width/2, chimney.center[1]-chimney.depth/2),
        (chimney.center[0]+chimney.width/2, chimney.center[1]+chimney.depth/2),
    ),
    trimmers=False,
    vertical=True,
)
total_house_height = roof_tiles_top_z-(ground.elevation+GROUND_FLOOR_THICKNESS)
print(f"Total house height from ground-floor finished floor to top of roof tiles: {total_house_height:.3f} m")
print(f"Roof ridge elevation (top of roof tiles): {GROUND_FINISHED_FLOOR_ELEVATION+total_house_height:.3f} m above sea level")
print(f"Basement finished-floor elevation: {GROUND_FINISHED_FLOOR_ELEVATION-BASEMENT_TO_GROUND_RISE:.3f} m above sea level")
plasterboard_wall_heights = {}

plasterboard_height_at_wall = plane_height_at(
        *offset_plane(*roof_east.points, offset=GYPSUM_PLASTERBOARD_BOTTOM),
        x=BWT, y=HOUSE_DEPTH/2,
    )-UPPER_FINISHED_FLOOR_HEIGHT
print(f"Plasterboard inner-face height at wall, above finished upper floor: {plasterboard_height_at_wall:.3f} m")
for zone, _, _, bottom_z in ROOF_LINING_ZONES:
    print(f"{zone} horizontal Fermacell height above finished upper floor: "
          f"{bottom_z-UPPER_FINISHED_FLOOR_HEIGHT:.3f} m")
stair_arrival_west_corner = (upper_stairs.end[0]+STAIR_UPPER_FLIGHT_WIDTH/2, upper_stairs.end[1])
stair_arrival_roof_plane = roof_east if stair_arrival_west_corner[0] <= roof_ridge_x else roof_west
plasterboard_height_at_stairs = roof_lining_bottom_at(
    *stair_arrival_west_corner,
)-UPPER_FINISHED_FLOOR_HEIGHT
print(
    "Plasterboard inner-face height at upper stair arrival, west corner "
    f"(x={stair_arrival_west_corner[0]:.3f}, y={stair_arrival_west_corner[1]:.3f}), "
    f"above finished upper floor: {plasterboard_height_at_stairs:.3f} m"
)

def add_facade_insulation(drawing, walls=None):
    """Add drawing-only Rockwool around the exterior walls, including the corners."""
    if walls is None:
        walls = (wall_front_g, wall_west_g, wall_back_g, wall_east_g)
    for wall in walls:
        if math.isclose(wall.start[1], wall.end[1], abs_tol=1e-9):
            endpoints = dict(start_x=-FACADE_INSULATION_THICKNESS,
                             end_x=HOUSE_WIDTH+FACADE_INSULATION_THICKNESS)
        else:
            endpoints = dict(start_y=0, end_y=HOUSE_DEPTH)
        drawing.add_wall_insulation(
            wall,
            thickness=FACADE_INSULATION_THICKNESS,
            material="rockwool",
            **endpoints,
        )


def add_finished_plan_dimensions(drawing, masonry_bounds, insulation_thickness):
    """Dimension the finished envelope, outside the garden and east walls."""
    finish_offset = insulation_thickness+FACADE_THICKNESS
    x0, y0, x1, y1 = map(float, masonry_bounds)
    x0, y0, x1, y1 = (x0-finish_offset, y0-finish_offset,
                      x1+finish_offset, y1+finish_offset)
    drawing.add_dimension(
        (x0, y1), (x1, y1), offset=.9,
        name=f"{drawing.name} Overall width including insulation and facade",
    )
    drawing.add_dimension(
        (x0, y0), (x0, y1), offset=1.15,
        name=f"{drawing.name} Overall depth including insulation and facade",
    )


def add_perimeter_insulation(drawing):
    """Draw pink XPS around the basement, down to the footing tops in sections."""
    exterior = (wall_front_g, wall_west_g, wall_back_g, wall_east_g)
    for wall in basement_walls:
        if wall.source_wall not in exterior:
            continue
        if drawing.view == "elevation":
            dx, dy = wall.end[0]-wall.start[0], wall.end[1]-wall.start[1]
            if abs((dx*drawing.direction[0]+dy*drawing.direction[1])/wall.length) < 1-1e-9:
                continue
            endpoints = dict(
                start_z=front_footing_top_z if wall == wall_basement_front else PERIMETER_BOTTOM_Z,
                end_z=PERIMETER_TOP_HEIGHT,
            )
        elif math.isclose(wall.start[1], wall.end[1], abs_tol=1e-9):
            endpoints = dict(start_x=float(basement_plan_min[0])-EXTERIOR_XPS_INSULATION_THICKNESS,
                             end_x=float(basement_plan_max[0])+EXTERIOR_XPS_INSULATION_THICKNESS)
        else:
            endpoints = dict(start_y=float(basement_plan_min[1])-EXTERIOR_XPS_INSULATION_THICKNESS,
                             end_y=float(basement_plan_max[1])+EXTERIOR_XPS_INSULATION_THICKNESS)
        drawing.add_wall_insulation(
            wall, thickness=EXTERIOR_XPS_INSULATION_THICKNESS, material="xps", **endpoints,
        )


def add_house_facades():
    """Continuous grey/white wall finishes, with openings from both floors."""
    perimeter, white = [], []
    for side, ground_wall, upper_wall in (
        ("Street", wall_front_g, wall_front_u),
        ("Garden", wall_back_g, wall_back_u),
        ("East", wall_east_g, wall_east_u),
        ("West", wall_west_g, wall_west_u),
    ):
        tangent = (np.asarray(ground_wall.end)-ground_wall.start)/ground_wall.length
        normal = np.array((-tangent[1], tangent[0]))
        axis = 0 if abs(tangent[0]) > .5 else 1
        def panel_options(host, reference_wall, insulation_thickness):
            # Front/back panels cover side-panel ends. The thicker basement
            # masonry projects slightly beyond the ground-floor wall faces.
            extension = insulation_thickness+(FACADE_THICKNESS if axis == 0 else 0)
            if reference_wall == basement_wall:
                low, high = float(basement_plan_min[axis])-extension, float(basement_plan_max[axis])+extension
            else:
                low, high = -extension, (HOUSE_WIDTH if axis == 0 else HOUSE_DEPTH)+extension
            first, last = (low, high) if tangent[axis] > 0 else (high, low)
            reference_face = np.asarray(reference_wall.start)+normal*reference_wall.body_offset
            host_face = np.asarray(host.start)+normal*host.body_offset
            offset = insulation_thickness+float((reference_face-host_face)@(-normal))
            return dict(
                offset=offset, thickness=FACADE_THICKNESS, side="right",
                start_extension=float((host.start[axis]-first)*tangent[axis]),
                end_extension=float((last-host.end[axis])*tangent[axis]),
            )

        basement_wall = next(w for w in basement_walls if w.source_wall == ground_wall)
        perimeter_bottom_z = front_footing_top_z if basement_wall == wall_basement_front else PERIMETER_BOTTOM_Z
        perimeter.append(house.add_facade_layer(
            basement_wall, name=f"{side} facade - grey perimeter",
            material="Perimeter facade finish", color="#d9d9d9",
            start_height=perimeter_bottom_z-basement.elevation,
            height=PERIMETER_TOP_HEIGHT-perimeter_bottom_z,
            cuts=(), **panel_options(basement_wall, basement_wall, EXTERIOR_XPS_INSULATION_THICKNESS),
        ))
        face_midpoint = (np.asarray(ground_wall.start)+ground_wall.end)/2
        face_midpoint -= normal*(FACADE_INSULATION_THICKNESS+FACADE_THICKNESS/2)
        # A low source centre retains the wall below the sloped cuts, also
        # at the eaves where using the full ridge height would keep a wedge.
        top = min(plane_height_at(*cut, x=float(face_midpoint[0]), y=float(face_midpoint[1]))
                  for cut in gable_wall_cuts)+.05
        white.append(house.add_facade_layer(
            ground_wall, name=f"{side} facade - white",
            material="Facade finish", color="#ffffff",
            start_height=PERIMETER_TOP_HEIGHT-ground.elevation,
            height=top-PERIMETER_TOP_HEIGHT,
            cuts=gable_wall_cuts, opening_walls=(upper_wall,),
            **panel_options(ground_wall, ground_wall, FACADE_INSULATION_THICKNESS),
        ))
    return tuple(perimeter), tuple(white)


def add_roof_edge_facades():
    """Timber siding and red trim along the sloped roof ends, plus eave boards."""
    if ROOF_EAVE_SETBACK <= 0:
        return ()
    boards = []

    def add_sloped_board(name, plane, lo, hi, edge_y, normal_y,
                         bottom_offset, top_offset, thickness, material, color):
        bottom = offset_plane(*plane.points, offset=bottom_offset)
        top = offset_plane(*plane.points, offset=top_offset)
        profile = Polygon((
            (lo, plane_height_at(*bottom, x=lo, y=edge_y)),
            (hi, plane_height_at(*bottom, x=hi, y=edge_y)),
            (hi, plane_height_at(*top, x=hi, y=edge_y)),
            (lo, plane_height_at(*top, x=lo, y=edge_y)),
        ))
        profile = profile.intersection(box(lo, ROOF_EAVE_CUT_Z, hi, profile.bounds[3]+1))
        if profile.is_empty or profile.geom_type != "Polygon":
            raise ValueError(f"{name} has no continuous profile")
        outline = [(float(x), edge_y, float(z)) for x, z in list(profile.exterior.coords)[:-1]]
        vertices = np.asarray(outline)
        area_normal = np.sum(np.cross(vertices, np.roll(vertices, -1, axis=0)), axis=0)
        if area_normal[1]*normal_y < 0:
            outline.reverse()
        board = house.add_panel(
            name, outline=outline, thickness=thickness, material=material, color=color,
        )
        board.ObjectType = "ROOF_EDGE_CLADDING"
        boards.append(board)

    for side, edge_y, normal_y in (
        ("Street", -ROOF_GABLE_OVERHANG, 1),
        ("Garden", HOUSE_DEPTH+ROOF_GABLE_OVERHANG, -1),
    ):
        for slope, plane, lo, hi in (
            ("east", roof_east, east_eave_x, roof_ridge_x),
            ("west", roof_west, roof_ridge_x, west_eave_x),
        ):
            board_width = (ROOF_TILE_BOTTOM-GYPSUM_PLASTERBOARD_BOTTOM)/ROOF_SLOPED_SIDING_BOARD_COUNT
            for index in range(ROOF_SLOPED_SIDING_BOARD_COUNT):
                # Equal widths perpendicular to the slope; each board runs eave to ridge.
                bottom_offset = GYPSUM_PLASTERBOARD_BOTTOM+index*board_width
                add_sloped_board(
                    f"{side} {slope} roof-edge siding {index+1}", plane, lo, hi, edge_y, normal_y,
                    bottom_offset, bottom_offset+board_width,
                    ROOF_EAVE_SETBACK, "Wood siding solid", ROOF_WOOD_SIDING_COLOR,
                )
            add_sloped_board(
                f"{side} {slope} red roof-edge trim", plane, lo, hi, edge_y, -normal_y,
                TILE_BATTEN_BOTTOM, ROOF_TILE_BOTTOM+ROOF_TILE_THICKNESS,
                ROOF_EDGE_TRIM_THICKNESS, "Roof edge trim", ROOF_TILE_COLOR,
            )
    y0, y1 = -ROOF_GABLE_OVERHANG+ROOF_EAVE_SETBACK, HOUSE_DEPTH+ROOF_GABLE_OVERHANG-ROOF_EAVE_SETBACK
    for side, plane, x0, x1 in (
        ("East", roof_east, east_eave_x, east_eave_x+ROOF_EAVE_SETBACK),
        ("West", roof_west, west_eave_x-ROOF_EAVE_SETBACK, west_eave_x),
    ):
        bottom = offset_plane(*plane.points, offset=GYPSUM_PLASTERBOARD_BOTTOM)
        top = offset_plane(*plane.points, offset=ROOF_TILE_BOTTOM)
        z0 = min(plane_height_at(*bottom, x=x, y=y0) for x in (x0, x1))-.1
        z1 = max(plane_height_at(*top, x=x, y=y0) for x in (x0, x1))+.1
        xmid, ymid = (x0+x1)/2, (y0+y1)/2
        zbottom = max(ROOF_EAVE_CUT_Z, plane_height_at(*bottom, x=xmid, y=ymid))
        ztop = plane_height_at(*top, x=xmid, y=ymid)
        if ztop <= zbottom:
            raise ValueError(f"{side} eave board has no height above the horizontal roof cut")
        board = house.add_box(
            f"{side} eave siding", origin=(x0, y0, z0), size=(x1-x0, y1-y0, z1-z0),
            material="Wood siding solid", color=ROOF_WOOD_SIDING_COLOR,
            cuts=(bottom, top, horizontal_eave_cut), retained_point=(xmid, ymid, (zbottom+ztop)/2),
        )
        board.ObjectType = "ROOF_EDGE_CLADDING"
        boards.append(board)
    return tuple(boards)


def add_roof_gutters(*, gutter_diameter=GUTTER_DIAMETER, color=GUTTER_COLOR):
    """Follow the actual clipped tile edges, with no downpipes or outlets."""
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    gutters = []
    for side, plane, outward in (("East", roof_east, -1), ("West", roof_west, 1)):
        tiles = next(layer for layer in roof_layers
                     if layer.material_name == "Roof tiles" and layer.plane is plane)
        shape = ifcopenshell.geom.create_shape(settings, tiles)
        vertices = np.asarray(shape.geometry.verts).reshape(-1, 3)
        tile_edge_x = vertices[:, 0].min() if outward < 0 else vertices[:, 0].max()
        edge = vertices[np.isclose(vertices[:, 0], tile_edge_x, rtol=0, atol=1e-7)]
        x = tile_edge_x+outward*(gutter_diameter/2+GUTTER_EDGE_GAP)
        rim_z = edge[:, 2].min()-GUTTER_DROP_BELOW_TILES
        gutters.append(rainwater_storey.gutter(
            f"{side} roof gutter",
            start=(x, vertices[:, 1].min(), rim_z),
            end=(x, vertices[:, 1].max(), rim_z),
            diameter=gutter_diameter, wall_thickness=GUTTER_WALL_THICKNESS, color=color,
        ))
    return tuple(gutters)


# Concrete at each ceiling occupies the reserved band directly above its walls.
# Keep these beams with the corresponding ceiling so visibility follows it.
basement_ring_beams = basement_ceiling_storey.add_ring_beams_from(
    basement, height=CEILING_THICKNESS, start_height=0,
)
ground_ring_beams = tuple(
    beam
    for source_type in dict.fromkeys(
        ifcopenshell.util.element.get_type(wall) for wall in ground_load_bearing_walls
    )
    for beam in ceiling_storey.add_ring_beams_from(
        ground, source_wall_type=source_type, height=CEILING_THICKNESS, start_height=0,
    )
)
# Insert the common horizontal band below the wall plates into masonry,
# after all upper-wall openings have been created.
upper_ring_beam_walls = (*upper_exterior_walls, wall_kitchen_stairway_u)
upper_ring_beams = tuple(
    beam
    for wall in upper_ring_beam_walls
    for beam in upper.add_ring_beams_from(
        upper, source_walls=(wall,),
        structural_width=(UPPER_SIDE_RING_BEAM_WIDTH
                          if wall in (wall_east_u, wall_west_u) else None),
        bar_diameter=(UPPER_SIDE_RING_BEAM_BAR_DIAMETER
                      if wall in (wall_east_u, wall_west_u) else 0.016),
        height=UPPER_RING_BEAM_HEIGHT,
        start_height=NADEZDIVKA-UPPER_RING_BEAM_HEIGHT,
        replace_wall_band=True,
    )
)
for beam in upper_ring_beams:
    if beam.source_wall in (wall_east_u, wall_west_u):
        properties = ifcopenshell.util.element.get_pset(beam, "BBIM_RingBeam", should_inherit=False)
        ifcopenshell.api.pset.edit_pset(
            house.model, pset=house.model.by_id(properties["id"]),
            properties={"ConcreteGrade": "C25/30", "ReinforcementGrade": "B500B",
                        "StirrupSpacing": UPPER_SIDE_RING_BEAM_STIRRUP_SPACING},
        )

perimeter_facades, wall_facades = add_house_facades()
roof_edge_facades = add_roof_edge_facades()
facade_storey = house.storey("Facades", elevation=0)
facade_storey.element.ObjectType = "FACADE_LAYER"
facade_storey.element.Description = "Visibility container for grey/white facades and timber roof-edge boards"
facade_storey.add(*perimeter_facades, *wall_facades, *roof_edge_facades)

rainwater_storey = house.storey("Rainwater drainage", elevation=0)
rainwater_storey.element.Description = "Roof gutters without downpipes"
roof_gutters = add_roof_gutters()


house.write("house2.ifc")

if "situace" in sys.argv:
    from cadastral_situation import render_situation
    render_situation(output=WORK_DIR / "situace.svg", pdf=document_path("situace", PROJECT_DIR))

if "situace_prehled" in sys.argv:
    from cadastral_overview import render_overview
    render_overview(source_map=WORK_DIR / "situace.svg",
                    output=WORK_DIR / "situace_prehled.svg", pdf=document_path("situace_prehled", PROJECT_DIR))

if "zastineni" in sys.argv:
    from cadastral_shading import render_shading
    render_shading(output=WORK_DIR / "zastineni.svg", pdf=PDF_ZASTINENI)


def sewer_fixture_center(fixture):
    """Use the actual plan centre, including library assets with shifted origins."""
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    shape = ifcopenshell.geom.create_shape(settings, fixture)
    vertices = np.asarray(shape.geometry.verts).reshape(-1, 3)
    used = np.unique(np.asarray(shape.geometry.faces, dtype=int))
    points = vertices[used, :2]
    return tuple(float(v) for v in (points.min(axis=0)+points.max(axis=0))/2)


def hydrobox_plan_point(depth, width):
    """Transform a point from the cabinet's local depth/width axes into plan."""
    placement = ifcopenshell.util.placement.get_local_placement(bathroom_hydrobox.ObjectPlacement)
    point = placement @ np.array((depth, width, 0., 1.))
    return tuple(float(v) for v in point[:2])


def hydrobox_plan_outline(*, front_clearance=0., side_clearance=0.):
    """Cabinet footprint, optionally extended for front and side service access."""
    back, front = HYDROBOX_SIZE[0]/2, -HYDROBOX_SIZE[0]/2-front_clearance
    half_width = HYDROBOX_SIZE[1]/2+side_clearance
    return tuple(hydrobox_plan_point(d, w) for d, w in (
        (back, -half_width), (back, half_width),
        (front, half_width), (front, -half_width), (back, -half_width),
    ))


def dishwasher_plan_connection():
    """Keep the connection inside the appliance and clear of the purlin post."""
    x, y = sewer_fixture_center(kitchen_dishwasher)
    post_left = max(PURLIN_X_POSITIONS)-PURLIN_SUPPORT_SIZE[0]/2
    return min(x, post_left-DISHWASHER_PIPE_POST_CLEARANCE), y


def sewer_plan_layout():
    """Shared floor-change coordinates keep the three drainage plans aligned."""
    clearance = SEWER_WALL_CLEARANCE
    sink = sewer_fixture_center(kitchen_sink)
    dishwasher = dishwasher_plan_connection()
    upstairs_toilet = sewer_fixture_center(upper_toilet)
    upstairs_basin = sewer_fixture_center(upper_hallway_basin)
    washing_machine = sewer_fixture_center(upper_washing_machine)
    toilet = sewer_fixture_center(bathroom_toilet)
    basin = sewer_fixture_center(bathroom_basin)
    kitchen_run_x = kitchen_wall_face_x-clearance
    bathroom_street_y = upper_technical_cross_back_y+clearance
    # Use the ground-floor masonry face, rather than the upper SDK.
    stairway_room_face_x = wall_stairway_g.start[0]-(
        wall_stairway_g.body_offset+wall_stairway_g.thickness
    )
    bathroom_run_x = stairway_room_face_x-clearance
    upper_drop = (bathroom_run_x, bathroom_street_y)
    roof_vent = (upstairs_toilet[0], bathroom_street_y)
    west_wall_face_x = wall_west_u.start[0]-(wall_west_u.body_offset+wall_west_u.thickness)
    west_run_x = west_wall_face_x-clearance
    hallway_turn_y = STAIR_UPPER_END_Y-clearance  # Along the street side, outside room 1.03.
    bathroom_drop = (bathroom_run_x, toilet[1])
    ground_front_y = FRONT_WALL_THICKNESS+SEWER_GROUND_FRONT_WALL_CLEARANCE
    room3_wall_face_x = wall_third_room_g.start[0]-(
        wall_third_room_g.body_offset+wall_third_room_g.thickness
    )
    temporary_kitchen = (room3_wall_face_x-SEWER_TEMP_KITCHEN_WALL_CLEARANCE, ground_front_y)
    # Drain circle in the shower_90x90 library asset; transform with its rotation.
    shower_placement = ifcopenshell.util.placement.get_local_placement(bathroom_shower.ObjectPlacement)
    shower_drain = tuple(float(v) for v in (shower_placement @ np.array((.775, .775, 0., 1.)))[:2])
    # Keep the collectors clear of the unchanged basement front wall.
    bathroom_corner = (bathroom_run_x, BWT+clearance)
    outlet = bathroom_corner
    return dict(
        upper_drop=upper_drop, roof_vent=roof_vent,
        bathroom_drop=bathroom_drop, bathroom_corner=bathroom_corner,
        shower_drain=shower_drain, temporary_kitchen=temporary_kitchen, outlet=outlet,
        upper_routes=(
            ("Kitchen sink branch", (sink, (kitchen_run_x, sink[1]))),
            ("Dishwasher branch", (dishwasher, (dishwasher[0], bathroom_street_y))),
            ("Kitchen vertical run", ((kitchen_run_x, max(sink[1], bathroom_street_y)),
                                      (kitchen_run_x, min(sink[1], bathroom_street_y)))),
            ("Kitchen to bathroom", ((kitchen_run_x, bathroom_street_y), upper_drop)),
            ("Upper toilet branch", (upstairs_toilet, roof_vent)),
            ("Upper hallway basin branch", (upstairs_basin, (west_run_x, upstairs_basin[1]))),
            ("Upper washing machine branch", (washing_machine, (west_run_x, washing_machine[1]))),
            ("West wall collector", ((west_run_x, max(upstairs_basin[1], washing_machine[1], hallway_turn_y)),
                                     (west_run_x, min(upstairs_basin[1], washing_machine[1], hallway_turn_y)))),
            ("Hallway to upper bathroom", ((west_run_x, hallway_turn_y),
                                           (bathroom_run_x, hallway_turn_y), upper_drop)),
        ),
        ground_routes=(
            ("Front wall collector", (temporary_kitchen, (bathroom_run_x, ground_front_y))),
            ("Shower branch", (shower_drain, (shower_drain[0], ground_front_y))),
            ("Toilet branch", (toilet, (bathroom_run_x, toilet[1]))),
            ("Basin branch", (basin, (basin[0], ground_front_y))),
            ("Bathroom to basement", ((bathroom_run_x, max(toilet[1], basin[1], upper_drop[1])),
                                      (bathroom_run_x, ground_front_y))),
        ),
        basement_routes=(
            ("Basement collector to down", (bathroom_drop, outlet)),
        ),
        # Route, segment index, nominal diameter, one-time text offset (metres).
        # Fixture offsets are from the connection point; basement offsets are
        # from the segment midpoint. All offsets are editable for clarity.
        upper_pipe_labels=(
            ("Kitchen sink branch", 0, 50, (0, .20)),
            ("Dishwasher branch", 0, 50, (.20, .10)),
            ("Upper toilet branch", 0, 100, (0, .20)),
            ("Upper hallway basin branch", 0, 50, (0, .20)),
            ("Upper washing machine branch", 0, 50, (0, .20)),
        ),
        ground_pipe_labels=(
            ("Shower branch", 0, 50, (-.35, .50)),
            ("Toilet branch", 0, 100, (0, .20)),
            ("Basin branch", 0, 50, (0, .50)),
        ),
        basement_pipe_labels=(
            ("Basement collector to down", 0, 100, (-.45, .50)),
        ),
    )


def water_basement_layout():
    """Shared basement/ground connection, aligned with the bathroom cold-water run."""
    corner = (BATHROOM_RIGHT_X-WATER_WALL_CLEARANCE, BWT+WATER_WALL_CLEARANCE)
    riser = (corner[0], corner[1]+WATER_BASEMENT_RISER_OFFSET_Y)
    return corner, riser


def water_riser_positions():
    """Shared risers at the street-facing back wall of the upstairs WC."""
    # Anchor to the upper room, independently of the movable bathroom below.
    cold = (BATHROOM_RIGHT_X-WATER_WALL_CLEARANCE,
            upper_technical_cross_back_y+WATER_WALL_CLEARANCE)
    hot = (cold[0]-WATER_HOT_ROUTE_OFFSET, cold[1])
    return cold, hot


def add_basement_stair_plan(drawing):
    for flight in (basement_lower_stairs, basement_upper_stairs):
        drawing.add_stair_annotation(flight)
    for landing in basement_stair_landings:
        drawing.add_stair_landing_annotation(landing)
    if basement_split_layout is not None:
        drawing.add_text(
            (basement_split_layout['split_x']+.75,basement_landing_start_y+.57),
            f"vyrovnávací\nstupeň\n{BASEMENT_STAIR_RISER_HEIGHT*1000:.0f} mm",font_size=1.3,
            name=f"{drawing.name} Split basement landing rise",
        )
    for railing in (*basement_stair_railings, basement_stair_landing_gap_railing):
        drawing.include_element(railing)
    drawing.add_poly_line(basement_stair_walking_route, arrow_end=True, circle_start=True,
                         name=f"{drawing.name} Basement stair walking route")


def add_plumbing_plan(name, storey, cut_height, room_floors, *, room_positions=None,
                      include_room_legend=True, include_stairs=True):
    """Bare-wall services plan with rooms, equipment, chimney and stair symbols."""
    drawing = house.add_drawing(
        name, x=HOUSE_WIDTH/2, y=HOUSE_DEPTH/2,
        z=storey.elevation+cut_height, radius=6.5, storeys=[storey],
        door_annotations=False, automatic_plan_annotations=True,
        right_panel_width=60,
        section_outline_width=SECTION_OUTLINE_WIDTH,
    )
    if include_stairs and storey == basement:
        add_basement_stair_plan(drawing)
    if include_stairs and storey in (ground, upper):
        if storey == upper:
            for railing in (stair_railing, lower_stair_railing, stair_landing_gap_railing):
                drawing.include_element(railing)
        drawing.add_stair_annotation(lower_stairs)
        drawing.add_stair_annotation(upper_stairs)
        drawing.add_stair_landing_annotation(middle_stair_landing)
    # Facade boards are offset past insulation and otherwise appear as a
    # detached outer contour. Show the same bare masonry at every level.
    for facade in (*perimeter_facades, *wall_facades, *roof_edge_facades):
        drawing.exclude_element(facade)
    for entry in room_floors:
        room = entry[0] if isinstance(entry, tuple) else entry
        position = Polygon(room.outline).representative_point().coords[0]
        position = (room_positions or {}).get(room.room_id, position)
        drawing.add_room_annotation(
            position, identifier=room.room_id, description=room.Name,
            area=living_room_outline.area if room == living_room else room.area,
            show_area=False, name=f"{name} Room {room.room_id}",
        )
    if include_room_legend:
        drawing.add_room_legend()
    drawing.add_chimney_annotation(chimney)
    if storey == basement:
        add_basement_fan_coil_projection(
            drawing, color="#ff8000" if name.startswith("vytapeni") else "#6FB9D6",
        )
    return drawing


def add_basement_fan_coil_projection(drawing, *, color="#6FB9D6"):
    """Keep the under-stairs FCU visible in plan."""
    for name, (x, y), half_depth, half_width in (
        ("S.05 FCU", hallway_fan_coil_center, FAN_COIL_SIZE[1]/2, FAN_COIL_SIZE[0]/2),
    ):
        outline = [
            (x-half_depth, y-half_width), (x+half_depth, y-half_width),
            (x+half_depth, y+half_width), (x-half_depth, y+half_width),
            (x-half_depth, y-half_width),
        ]
        drawing.add_poly_line(
            outline, style="dashed", color=color, line_width=.25, foreground=True,
            name=f"{drawing.name} {name} below stair flight - projected outline",
        )


def add_heating_buffer_projection(drawing, *, color="#6FB9D6"):
    """Show the round buffer above the TUV, including above the plan cut."""
    x, y = heating_buffer_center
    radius = HEATING_BUFFER_DIAMETER/2
    outline = [(x+radius*math.cos(2*math.pi*i/64), y+radius*math.sin(2*math.pi*i/64))
               for i in range(65)]
    drawing.add_poly_line(
        outline, style="dashed", color=color, line_width=.25, foreground=True,
        name=f"{drawing.name} Heating buffer above TUV - projected outline",
    )

def equipment_plan_stylesheet(drawing, equipment):
    """Reuse architectural styles with orange equipment and optional heating arrows."""
    equipment_selectors = [
        f"#product-{UUID(hex=ifcopenshell.guid.expand(unit.GlobalId))}"
        for unit in equipment
    ]
    label_selectors = [
        f'.furniture-label[class~="GlobalId-{annotation.GlobalId}"]'
        for unit in equipment
        for relation in unit.ReferencedBy
        if relation.is_a("IfcRelAssignsToProduct")
        for annotation in relation.RelatedObjects
        if annotation.is_a("IfcAnnotation")
    ]
    stylesheet = WORK_DIR / "cache" / f"{drawing.name}.css"
    stylesheet.parent.mkdir(parents=True, exist_ok=True)
    stylesheet.write_text(
        (Path(__file__).resolve().parent / "bonsai_scripts/assets/plan.css").read_text()
        + "\n/* Equipment emphasis, limited to this drawing. */\n"
        + ",\n".join(equipment_selectors)
        + " { stroke: #ff8000 !important; stroke-width: 0.25 !important; }\n"
        + ",\n".join(label_selectors)
        + " { fill: #ff8000 !important; }\n"
        + ".PredefinedType-FILLAREA.heating-connection-arrow { "
          "fill: #e82030 !important; stroke: none !important; opacity: 0.40; }\n",
        encoding="utf-8",
    )
    return stylesheet


def add_heating_connection_arrow(drawing, start, control1, control2, end, *, name):
    """Broad translucent arrow following a cubic Bezier, in plan metres.

    The sampled filled outline is native drawing geometry, so it survives
    IFC/Bonsai export without adding a physical pipe to the model.
    """
    start, control1, control2, end = (np.asarray(point, dtype=float)
                                    for point in (start, control1, control2, end))
    t = np.linspace(0, 1, 121)[:, None]
    curve = ((1-t)**3*start + 3*(1-t)**2*t*control1
             + 3*(1-t)*t**2*control2 + t**3*end)
    distances = np.linalg.norm(np.diff(curve, axis=0), axis=1)
    remaining = np.r_[np.cumsum(distances[::-1])[::-1], 0.]
    # At 1:100: 1.8 mm shaft, 5 mm wide / 4.5 mm long filled head.
    base_index = np.flatnonzero(remaining >= .45)[-1]
    shaft = curve[:base_index+1]
    tangents = np.gradient(shaft, axis=0)
    normals = np.column_stack((-tangents[:, 1], tangents[:, 0]))
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    outline = np.vstack((shaft+.09*normals,
                         shaft[-1]+.25*normals[-1], end,
                         shaft[-1]-.25*normals[-1],
                         (shaft-.09*normals)[::-1]))
    arrow = drawing.add_polygon(
        [tuple(point) for point in outline], color="red", filled=True, name=name,
    )
    appearance = ifcopenshell.util.element.get_pset(arrow, "EPset_Annotation")
    ifcopenshell.api.pset.edit_pset(
        house.model, pset=house.model.by_id(appearance["id"]),
        properties={"Classes": appearance["Classes"]+" heating-connection-arrow drawing-foreground"},
    )
    return arrow


def add_ground_heating_connections(drawing):
    """Show connectivity from the hydrobox, without prescribing pipe routes."""
    start = np.array(hydrobox_plan_point(-HYDROBOX_SIZE[0]/2-.05, 0.))
    for unit, control_offset, approach_offset in (
        (ground_fan_coils[0], (-2.2, .9), (-.8, -.4)),
        (ground_fan_coils[1], (1.4, 1.5), (1.3, -.6)),
        (ground_fan_coils[2], (-1.3, .35), (.6, .8)),
        (bathroom_fan_coil, (-1.2, 1.1), (0., -.6)),
    ):
        placement = ifcopenshell.util.placement.get_local_placement(unit.ObjectPlacement)
        depth = ifcopenshell.util.element.get_pset(unit, "BBIM_FanCoil", "Depth")
        # Keep 120 mm clear of the garden units' street ends and room 3's front.
        # The bathroom arrow meets the casing's bottom end directly.
        end = placement[:2, 3]-placement[:2, 1]*(depth/2+.12)
        if unit in ground_fan_coils[:2]:
            width = ifcopenshell.util.element.get_pset(unit, "BBIM_FanCoil", "Width")
            end = placement[:2, 3]+np.array((0., -width/2-.12))
        elif unit == bathroom_fan_coil:
            end = placement[:2, 3]-placement[:2, 1]*(depth/2)
        add_heating_connection_arrow(
            drawing, start, start+control_offset, end+approach_offset, end,
            name=f"Hydrobox connection to {unit.Name}",
        )

    pump = np.array(sewer_fixture_center(heat_pump))
    pump_start = pump+(HEAT_PUMP_SIZE[0]/2+.05, 0.)
    hydrobox_inlet = np.array(hydrobox_plan_point(0., -HYDROBOX_SIZE[1]/2))
    add_heating_connection_arrow(
        drawing, pump_start, pump_start+(.45, -.05),
        hydrobox_inlet+(-.1, -.5), hydrobox_inlet,
        name="Heat pump connection to hydrobox",
    )

    tuv = np.array(sewer_fixture_center(bathroom_water_heater))
    tuv_start = np.array(hydrobox_plan_point(0., HYDROBOX_SIZE[1]/2+.05))
    tuv_end = tuv+(DHW_TANK_SIZE[0]/2, 0.)
    # Bow into the stairway, then return left toward the tank's right edge.
    add_heating_connection_arrow(
        drawing, tuv_start, tuv_start+(1.3, 0.), tuv_end+(1.3, 0.), tuv_end,
        name="Hydrobox connection to TUV via stairway side",
    )


def lightning_side_earth_connection():
    """Existing east-side FeZn exit, shared by foundation and lightning plans."""
    return (float(wall_body_centreline_point(wall_basement_east)[0]),
            float(wall_body_centreline_point(wall_basement_garden_rooms)[1]))


def bathroom_grounding_layout():
    """Reuse the bathroom foundation lead for HEP below the hallway board."""
    wall = wall_basement_s03_s04
    tangent = (np.asarray(wall.end)-wall.start)/wall.length
    normal = np.array((-tangent[1], tangent[0]))
    centreline = np.asarray(wall.start)+normal*(wall.body_offset+wall.thickness/2)
    shared_x = float(centreline[0])
    ring_y = float(wall_body_centreline_point(wall_basement_front)[1])
    footing_front_y = ring_y-FOUNDATION_FOOTING_WIDTH/2
    end = (shared_x, footing_front_y-GROUNDING_LEAD_LENGTH)
    shower = sewer_fixture_center(bathroom_shower)
    hep = sewer_fixture_center(rozvadec)
    wall_track_y = BATHROOM_PARTITION_Y+DRY_WALL_WIDTH+.10
    return dict(
        bonding_route=(shower, (shared_x, shower[1]), end),
        hep_route=(end, (shared_x, wall_track_y), (hep[0], wall_track_y), hep),
        hep=hep,
        hep_label=(hep[0]-1.25, hep[1]+.65),
        footing_lead=((shared_x, ring_y), end),
        bonding_label=(shared_x+.50, end[1]+.20),
        footing_label=(shared_x-.55, end[1]-.20),
    )


def electrical_board_ports():
    """Clock-positioned outputs on the cabinet perimeter."""
    board_x, board_y = sewer_fixture_center(rozvadec)
    half_width, half_depth = ROZVADEC_SIZE[0]/2, ROZVADEC_SIZE[1]/2
    ports = {}
    for name, clock in ELECTRICAL_OUTPUT_PORT_CLOCKS.items():
        angle = math.radians(90-30*clock)
        dx, dy = math.cos(angle), math.sin(angle)
        distance = min(half_width/abs(dx) if abs(dx)>1e-9 else math.inf,
                       half_depth/abs(dy) if abs(dy)>1e-9 else math.inf)
        ports[name] = (board_x+distance*dx, board_y+distance*dy)
    return ports


def electrical_trunk_layout():
    """Basement bundle beside the chimney; upper bundle in front of the upper bathroom door."""
    ports = electrical_board_ports()
    front_y = CHIMNEY_CENTER[1]-CHIMNEY_SIZE[1]/2-ELECTRICAL_TRUNK_CHIMNEY_CLEARANCE
    half_gap = ELECTRICAL_TRUNK_SEPARATION/2
    down = (CHIMNEY_CENTER[0]-half_gap, front_y)
    up = (ports["upper"][0], CHIMNEY_CENTER[1])
    routes = []
    for name, port, end in (("down", "basement", down), ("up", "upper", up)):
        routes.append((name, (ports[port], end)))
    return dict(down=down, up=up, routes=tuple(routes))


def electrical_ground_fan_coil_layout():
    """Shared FCU circuit with bathroom, hallway and garden-room branches."""
    port = electrical_board_ports()["fan_coils"]
    junction = (CHIMNEY_CENTER[0], port[1])

    def center(unit):
        placement = ifcopenshell.util.placement.get_local_placement(unit.ObjectPlacement)
        return tuple(float(v) for v in placement[:2, 3])

    room1, room2, room3 = (center(unit) for unit in ground_fan_coils)
    bathroom = center(bathroom_fan_coil)
    bathroom_connection = (bathroom[0], bathroom[1]+.15)
    branch = (THIRD_ROOM_NARROW_WALL_X+ELECTRICAL_SOCKET_WALL_OFFSET, junction[1])
    # Keep the final vertical leg outside the casing, then meet it at mid-height.
    room3_placement = ifcopenshell.util.placement.get_local_placement(ground_fan_coils[2].ObjectPlacement)
    room3_connection = tuple(room3_placement[:2, 3]-room3_placement[:2, 1]*FAN_COIL_SIZE[1]/2)
    room3_wall_run_x = room3_connection[0]-.10
    basement_riser = (STAIRWAY_WALL_X+.30, junction[1]-.20)
    return dict(junction=junction, basement_riser=basement_riser, routes=(
        ("feed", (port, junction)),
        ("0.05", (junction, (junction[0], bathroom_connection[1]), bathroom_connection)),
        ("S.05 riser", (junction, (basement_riser[0], junction[1]), basement_riser)),
        ("0.03", (junction, branch, (room3_wall_run_x, junction[1]),
                  (room3_wall_run_x, room3_connection[1]), room3_connection)),
        ("0.01", (branch, (branch[0], room1[1]), room1)),
        ("0.02", (room1, room2)),
    ))


def electrical_basement_fan_coil_layout():
    """Receive the shared FCU circuit and follow the S.05 wall to the unit."""
    riser = electrical_ground_fan_coil_layout()["basement_riser"]
    x, y = sewer_fixture_center(hallway_fan_coil)
    end = (x+FAN_COIL_SIZE[1]/2, y)
    wall_run_x = end[0]+.10
    return dict(riser=riser, route=(riser, (wall_run_x, riser[1]),
                                   (wall_run_x, end[1]), end))


def electrical_upper_fan_coil_layout():
    """Receive the shared circuit and feed the single street-side living-room FCU."""
    riser = electrical_ground_fan_coil_layout()["junction"]
    clear_x = CHIMNEY_CENTER[0]-CHIMNEY_SIZE[0]/2-.10
    placement = ifcopenshell.util.placement.get_local_placement(upper_fan_coil.ObjectPlacement)
    end = tuple(placement[:2, 3]-placement[:2, 1]*LIVING_ROOM_FAN_COIL_SIZE[1]/2)
    street_run_y = end[1]-.10
    return dict(
        riser=riser, route=(riser, (clear_x, riser[1]), (clear_x, street_run_y),
                            (end[0], street_run_y), end),
    )


def add_electrical_trunk_legend(drawing, extra_lines=()):
    drawing.add_line_legend([
        {"style": "solid", "color": "black", "line_width": ELECTRICAL_TRUNK_LINE_WIDTH,
         "description": "Sdružená trasa kabelů"},
        *extra_lines,
    ])


def electrical_room01_layout():
    """Room 0.01 branches, with an open counter-clockwise socket route."""
    x0, y0, x1, y1 = Polygon(pokoj1.outline).bounds
    left, bottom = x0+ELECTRICAL_SOCKET_WALL_OFFSET, y0+ELECTRICAL_SOCKET_WALL_OFFSET
    right, top = x1-ELECTRICAL_SOCKET_WALL_OFFSET, y1-ELECTRICAL_SOCKET_WALL_OFFSET
    opening = pokoj1_door.FillsVoids[0].RelatingOpeningElement
    door_left = float(ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)[0, 3])
    door_right = door_left+ROOM_DOOR_OPENING_WIDTH
    ports = electrical_board_ports()
    switch = (door_left-.20, bottom)
    light = electrical_room_centres((pokoj1,))[0][pokoj1.room_id]
    light_port = ports["0.01_light"]
    # Retain the existing horizontal run below the chimney, referenced to the cabinet corner.
    cabinet_left = sewer_fixture_center(rozvadec)[0]-ROZVADEC_SIZE[0]/2
    chimney_turn = (CHIMNEY_CENTER[0], light_port[1]+cabinet_left-CHIMNEY_CENTER[0])
    light_wall_x = THIRD_ROOM_NARROW_WALL_X+2*ELECTRICAL_SOCKET_WALL_OFFSET
    socket_entry = ((door_right+x1)/2, bottom)
    socket_end = (door_left-.40, bottom)
    socket_wall_y = wall_garden_rooms_g.start[1]+wall_garden_rooms_g.body_offset-.11
    setback = ELECTRICAL_SOCKET_CORNER_DISTANCE
    return dict(
        lighting=(light_port, (light_port[0], chimney_turn[1]), chimney_turn, (light_wall_x, chimney_turn[1]),
                  (light_wall_x, switch[1]), switch, light),
        switch=switch,
        socket_feed=(ports["0.01_sockets"], (ports["0.01_sockets"][0], socket_wall_y),
                     (socket_entry[0], socket_wall_y), socket_entry),
        socket_perimeter=(socket_entry, (right, bottom), (right, top), (left, top),
                          (left, bottom), socket_end),
        sockets=(
            ("bottom-right right wall", (right, y0+setback), "left", .1125),
            ("top-right right wall", (right, y1-setback), "left", .1125),
            ("top-right top wall", (x1-setback, top), "down", .1125),
            ("top-left top wall", (x0+setback, top), "down", .1125),
            ("top-left left wall", (left, y1-setback), "right", .1125),
            ("bottom-left left wall", (left, y0+setback), "right", .1125),
            ("bottom-left bottom wall", (x0+setback, bottom), "up", .1125),
            ("loop end before door", socket_end, "up", .1125),
        ),
    )


def electrical_room02_layout():
    """Mirror the socket perimeter; keep the switch clear of the open door on its right."""
    x0, y0, x1, y1 = Polygon(pokoj2.outline).bounds
    left, bottom = x0+ELECTRICAL_SOCKET_WALL_OFFSET, y0+ELECTRICAL_SOCKET_WALL_OFFSET
    right, top = x1-ELECTRICAL_SOCKET_WALL_OFFSET, y1-ELECTRICAL_SOCKET_WALL_OFFSET
    opening = pokoj2_door.FillsVoids[0].RelatingOpeningElement
    door_left = float(ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)[0, 3])
    door_right = door_left+ROOM_DOOR_OPENING_WIDTH
    ports = electrical_board_ports()
    switch = (door_right+.20, bottom)
    switch_radius = .075
    light = electrical_room_centres((pokoj2,))[0][pokoj2.room_id]
    light_port = ports["0.02_light"]
    socket_entry, socket_end = (left, bottom), (door_right+.40, bottom)
    socket_wall_y = wall_garden_rooms_g.start[1]+wall_garden_rooms_g.body_offset-.05
    setback = ELECTRICAL_SOCKET_CORNER_DISTANCE
    return dict(
        lighting=(light_port, (light_port[0], switch[1]), switch, light),
        switch=switch, switch_radius=switch_radius,
        socket_feed=(ports["0.02_sockets"], (ports["0.02_sockets"][0], socket_wall_y),
                     (socket_entry[0], socket_wall_y), socket_entry),
        socket_perimeter=(socket_entry, (left, top), (right, top), (right, bottom), socket_end),
        sockets=(
            ("bottom-left left wall", (left, y0+setback), "right", .1125),
            ("top-left left wall", (left, y1-setback), "right", .1125),
            ("top-left top wall", (x0+setback, top), "down", .1125),
            ("top-right top wall", (x1-setback, top), "down", .1125),
            ("top-right right wall", (right, y1-setback), "left", .1125),
            ("bottom-right right wall", (right, y0+setback), "left", .1125),
            ("bottom-right bottom wall", (x1-setback, bottom), "up", .1125),
            ("loop end before door", socket_end, "up", .1125),
        ),
    )


def electrical_room03_layout():
    """Clockwise sockets from the wide section; light switched below the narrow-side door."""
    x0, y0, _, y1 = Polygon(pokoj3.outline).bounds
    wide_x = THIRD_ROOM_WALL_X-MID_WALL_THICKNESS
    narrow_x = THIRD_ROOM_NARROW_WALL_X-DRY_WALL_WIDTH
    left, bottom = x0+ELECTRICAL_SOCKET_WALL_OFFSET, y0+ELECTRICAL_SOCKET_WALL_OFFSET
    wide_right = wide_x-ELECTRICAL_SOCKET_WALL_OFFSET
    narrow_right = narrow_x-ELECTRICAL_SOCKET_WALL_OFFSET
    wide_top = THIRD_ROOM_STEP_Y-ELECTRICAL_SOCKET_WALL_OFFSET
    top = y1-ELECTRICAL_SOCKET_WALL_OFFSET
    opening = pokoj3_door.FillsVoids[0].RelatingOpeningElement
    door_bottom = float(ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)[1, 3])
    door_top = door_bottom+ROOM_DOOR_OPENING_WIDTH
    ports = electrical_board_ports()
    switch = (narrow_right, (wall_third_room_top_g.start[1]+door_bottom)/2)
    light = electrical_room_centres((pokoj3,))[0][pokoj3.room_id]
    socket_entry = (wide_right, wide_top)
    socket_end = (narrow_right, (door_top+y1)/2)
    setback = ELECTRICAL_SOCKET_CORNER_DISTANCE
    # A short shoulder-side branch supplies the second socket at the starting corner.
    shoulder_socket = ((narrow_x+wide_x)/2, wide_top)
    return dict(
        lighting=(ports["0.03_light"], (switch[0], ports["0.03_light"][1]), switch,
                  (switch[0], light[1]), light),
        switch=switch, switch_direction="left",
        socket_feed=(ports["0.03_sockets"], (socket_entry[0], ports["0.03_sockets"][1]), socket_entry),
        socket_perimeter=(shoulder_socket, socket_entry, (wide_right, bottom), (left, bottom),
                          (left, top), (narrow_right, top), socket_end),
        sockets=(
            ("wide top-right shoulder wall", shoulder_socket, "down", .1125),
            ("wide top-right right wall", (wide_right, THIRD_ROOM_STEP_Y-setback), "left", .1125),
            ("bottom-right right wall", (wide_right, y0+setback), "left", .1125),
            ("bottom-right bottom wall", (wide_x-.25, bottom), "up", .1125),
            ("bottom-left bottom wall", (x0+setback, bottom), "up", .1125),
            ("bottom-left left wall", (left, y0+setback), "right", .1125),
            ("top-left left wall", (left, y1-setback), "right", .1125),
            ("top-left top wall", (x0+setback, top), "down", .1125),
            ("narrow top-right top wall", (narrow_x-.75, top), "down", .1125),
            ("loop end above door", socket_end, "left", .1125),
        ),
    )


def electrical_room04_layout():
    """Vertical feed to the garden-room wall, then via the existing hall switch."""
    port = electrical_board_ports()["0.04_light"]
    opening = pokoj2_door.FillsVoids[0].RelatingOpeningElement
    door_right = float(ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)[0, 3])+ROOM_DOOR_OPENING_WIDTH
    wall_y = wall_garden_rooms_g.start[1]+wall_garden_rooms_g.body_offset-ELECTRICAL_SOCKET_WALL_OFFSET
    switch = (door_right+.20, wall_y)
    switch_departure = (switch[0]+.30, switch[1])
    light = electrical_room_centres((chodba,))[0][chodba.room_id]
    return dict(
        lighting=(port, (port[0], wall_y), switch, switch_departure,
                  (switch_departure[0], light[1]), light),
        switch=switch, switch_direction="down",
    )


def electrical_room05_layout():
    """One basin socket, with an orthogonal feed and separate light/HEP tracks."""
    x0, _, x1, y1 = Polygon(koupelna.outline).bounds
    left = x0+ELECTRICAL_SOCKET_WALL_OFFSET
    right, top = x1-ELECTRICAL_SOCKET_WALL_OFFSET, y1-ELECTRICAL_SOCKET_WALL_OFFSET
    ports = electrical_board_ports()
    opening = bathroom_door.FillsVoids[0].RelatingOpeningElement
    door_right = float(ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)[0, 3])+BATHROOM_DOOR_OPENING_WIDTH
    switch = (door_right+.38, top)
    light = electrical_room_centres((koupelna,))[0][koupelna.room_id]
    # The HEP lead follows the board centre; keep the light cable beside it.
    light_track_x = ports["0.05_light"][0]-.12
    light_wall_entry = (light_track_x, top)
    light_turn = (light[0], top)
    basin = sewer_fixture_center(bathroom_basin)
    socket_track_y = top-.12  # Separate the blue run from the pink switch cable.
    socket_entry = (left, socket_track_y)
    basin_socket = (left, basin[1])
    socket_port = ports["0.05_sockets"]

    return dict(
        lighting=(ports["0.05_light"], (light_track_x, ports["0.05_light"][1]),
                  light_wall_entry, switch, light_turn, light),
        switch=switch, switch_direction="down",
        socket_feed=(socket_port, (right, socket_port[1]), (right, socket_track_y), socket_entry),
        socket_perimeter=(socket_entry, basin_socket),
        sockets=(
            ("basin", basin_socket, "right", .1125),
        ),
    )


def electrical_stair_lighting_layout():
    """Entrance-side switches and a shared ground/upper stair-light continuation."""
    ports = electrical_board_ports()
    opening = entrance_door.FillsVoids[0].RelatingOpeningElement
    door_bottom = float(ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)[1, 3])
    west_inner_x = wall_west_g.start[0]-(wall_west_g.body_offset+wall_west_g.thickness)
    wall_x = west_inner_x-ELECTRICAL_SOCKET_WALL_OFFSET
    outside_switch = (wall_x, door_bottom-.20)
    inside_switch = (wall_x, outside_switch[1]-.40)
    outside_approach = (wall_x, ports["outside_light"][1])
    inside_approach = (wall_x, inside_switch[1]+.20)
    landing_y = (STAIR_LANDING_START_Y+STAIR_LANDING_END_Y)/2
    riser = (wall_x, landing_y)
    outside_light = (
        HOUSE_WIDTH+FACADE_INSULATION_THICKNESS+FACADE_THICKNESS+ELECTRICAL_ENTRANCE_LIGHT_WALL_GAP,
        door_bottom+ENTRANCE_OPENING_WIDTH/2,
    )
    landing_light = ((GROUND_STAIR_LEFT_X+STAIR_RIGHT_X)/2, landing_y)
    upper_wall_x = STAIR_LEFT_X+ELECTRICAL_SOCKET_WALL_OFFSET
    upper_switch = (upper_wall_x, STAIR_UPPER_END_Y+.25)
    return dict(
        outside_switch=outside_switch, inside_switch=inside_switch,
        outside_light=outside_light, landing_light=landing_light, riser=riser,
        upper_switch=upper_switch,
        upper_route=(riser, landing_light, (upper_wall_x, landing_y), upper_switch),
        outside_route=(ports["outside_light"], outside_approach, outside_switch,
                       (wall_x, outside_light[1]), outside_light),
        inside_route=(ports["stair_landing_light"], inside_approach, inside_switch, riser),
    )


def electrical_basement_socket_layout():
    """One shared socket circuit, down the S.04 divider then counter-clockwise."""
    rooms = {identifier: region.bounds for identifier, region in basement_rooms_by_id.items()}
    offset = ELECTRICAL_SOCKET_WALL_OFFSET
    setback = ELECTRICAL_SOCKET_CORNER_DISTANCE
    x0, y0, _, y1 = rooms["S.04"]
    divider_x, front_y = x0+offset, y0+offset
    east_x = rooms["S.03"][0]+offset
    west_x = rooms["S.05"][2]-offset
    garden_y = rooms["S.01"][3]-offset
    origin = electrical_trunk_layout()["down"]
    entry = (divider_x, origin[1]-(origin[0]-divider_x))
    end = (east_x, rooms["S.03"][1]+setback)
    sockets = [
        ("S.04 divider front", (divider_x, y0+setback), "right", .1125),
        ("S.04 divider garden", (divider_x, min(y1-setback, entry[1]-.25)), "right", .1125),
    ]
    for identifier, wall in (("S.05", "front"), ("S.05", "west"),
                             ("S.02", "west"), ("S.02", "garden"),
                             ("S.01", "garden"), ("S.01", "east")):
        x0, y0, x1, y1 = rooms[identifier]
        point, direction = {
            "front": (((x0+x1)/2, front_y), "up"),
            "west": ((west_x, (y0+y1)/2), "left"),
            "garden": (((x0+x1)/2, garden_y), "down"),
            "east": ((east_x, (y0+y1)/2), "right"),
        }[wall]
        sockets.append((f"{identifier} {wall} wall", point, direction, .1125))
    x0, y0, x1, y1 = rooms["S.03"]
    for index, fraction in enumerate((1/3, 2/3), 1):
        sockets.append((f"S.03 east wall {index}", (east_x, y0+(y1-y0)*fraction), "right", .1125))
    return dict(
        socket_feed=(origin, entry),
        socket_perimeter=(entry, (divider_x, front_y), (west_x, front_y),
                          (west_x, garden_y), (east_x, garden_y), end),
        sockets=tuple(sockets),
    )


def garage_ventilation_layout():
    """High east-wall extract at the back; low makeup grille in the garage door."""
    east_x, front_y, _, garden_y = basement_rooms_by_id["S.03"].bounds
    opening = ifcopenshell.util.placement.get_local_placement(garage_front_opening.ObjectPlacement)
    garage = basement_rooms_by_id["S.03"]
    sizing = garage_ventilation_check(
        garage.area,
        BASEMENT_FINISHED_CEILING_Z-BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS["S.03"],
    )
    if not sizing["passes"]:
        raise ValueError("Garage extract or inlet grille is too small")
    center_z = (BASEMENT_FINISHED_CEILING_Z-BASEMENT_STORAGE_VENT_TOP_CLEARANCE
                -GARAGE_EXTRACT_DIAMETER_M/2)
    return dict(fan=(east_x+.18, garden_y-.35),
                wall_center=(float(wall_body_centreline_point(wall_basement_east)[0]), garden_y-.35),
                diameter=GARAGE_EXTRACT_DIAMETER_M,
                center_z=center_z,
                height_above_floor=center_z-BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS["S.03"],
                inlet=(float(opening[0, 3])+GARAGE_FRONT_OPENING_WIDTH/2, front_y),
                sizing=sizing)


def add_circulation_fan_symbol(drawing, center, *, radius=.14, name="Fan"):
    """Three-blade plan symbol, independent of supply/extract airflow colours."""
    x, y = center
    drawing.add_poly_line(
        tuple((x+radius*math.cos(t), y+radius*math.sin(t))
              for t in np.linspace(0, 2*math.pi, 33)),
        line_width=.20, foreground=True, name=f"{drawing.name} {name} rim",
    )
    for i in range(3):
        angle = 2*math.pi*i/3
        points = tuple((x+r*math.cos(angle+a), y+r*math.sin(angle+a))
                       for r, a in ((0., 0.), (radius*.79, .25), (radius*.57, .85), (0., 0.)))
        drawing.add_poly_line(points, line_width=.18, foreground=True,
                              name=f"{drawing.name} {name} blade {i}")


def add_garage_fan_symbol(drawing):
    """Plan symbol for the overhead fan, shared by VZT and ELE."""
    x, y = garage_ventilation_layout()["fan"]
    add_circulation_fan_symbol(drawing, (x, y), name="Garage V1 fan")
    drawing.add_text((x+.35, y+.17), "V1", font_size=2.5, alignment="left",
                     name=f"{drawing.name} Garage V1 label")


def basement_storage_vent_layouts():
    """Rear-wall penetration annotations, above the plan cut; no fan selection."""
    wall_y = float(wall_body_centreline_point(wall_basement_back)[1])
    top_z = BASEMENT_FINISHED_CEILING_Z-BASEMENT_STORAGE_VENT_TOP_CLEARANCE
    center_z = top_z-BASEMENT_STORAGE_VENT_DIAMETER/2
    return tuple(dict(
        identifier=identifier, room=room,
        center=(bounds[2]-BASEMENT_STORAGE_VENT_MID_WALL_DISTANCE if room == "S.01"
                else bounds[0]+BASEMENT_STORAGE_VENT_MID_WALL_DISTANCE, wall_y),
        inner_face_y=bounds[3],
        diameter=BASEMENT_STORAGE_VENT_DIAMETER,
        top_z=top_z, center_z=center_z,
        height_above_floor=center_z-BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS[room],
    ) for identifier, room in (("V2", "S.01"), ("V3", "S.02"))
      for bounds in (basement_rooms_by_id[room].bounds,))


def add_basement_storage_vent_annotations(drawing):
    """Dashed sleeve edges and a leader to each high-level ventilation opening."""
    for vent in basement_storage_vent_layouts():
        x, y = vent["center"]
        half = vent["diameter"]/2
        inner_y = vent["inner_face_y"]
        outer_y = y+wall_basement_back.thickness/2+EXTERIOR_XPS_INSULATION_THICKNESS+FACADE_THICKNESS
        prefix = f"{drawing.name} {vent['identifier']} storage vent"
        for side in (-1, 1):
            drawing.add_poly_line(
                ((x+side*half, inner_y-.08), (x+side*half, outer_y+.08)),
                style="dashed", line_width=.18, foreground=True,
                name=f"{prefix} projected sleeve {side}",
            )
        drawing.add_poly_line(
            ((x+.45, outer_y+.35), (x, outer_y+.15), (x, y)),
            line_width=.15, arrow_end=True, foreground=True, name=f"{prefix} leader",
        )
        drawing.add_text(
            (x+.45, outer_y+.72), f"{vent['identifier']}  Ø{vent['diameter']*1000:g}",
            font_size=2.5, name=f"{prefix} callout",
        )
        drawing.add_text(
            (x+.45, outer_y+.51), f"osa +{vent['height_above_floor']*1000:.0f}",
            font_size=2.0, name=f"{prefix} center height",
        )


def add_basement_garage_vent_annotation(drawing, *, callout=True):
    """Project the high east-wall exhaust, independently of the fan schematic."""
    vent = garage_ventilation_layout()
    x, y = vent["wall_center"]
    inner_x = basement_rooms_by_id["S.03"].bounds[0]
    outer_x = x-wall_basement_east.thickness/2-EXTERIOR_XPS_INSULATION_THICKNESS-FACADE_THICKNESS
    prefix = f"{drawing.name} Garage V1 penetration"
    for side in (-1, 1):
        drawing.add_poly_line(
            ((inner_x+.08, y+side*vent["diameter"]/2),
             (outer_x-.08, y+side*vent["diameter"]/2)),
            style="dashed", line_width=.18, foreground=True,
            name=f"{prefix} projected sleeve {side}",
        )
    if callout:
        drawing.add_poly_line(
            ((inner_x+1.95, y-1.30), (inner_x+.45, y-1.30), (x, y)),
            line_width=.15, arrow_end=True, foreground=True, name=f"{prefix} leader",
        )
        drawing.add_text(
            (inner_x+1.95, y-.90), f"V1  Ø{vent['diameter']*1000:g}", font_size=2.5,
            name=f"{prefix} diameter",
        )
        drawing.add_text(
            (inner_x+1.95, y-1.11), f"osa +{round(vent['height_above_floor']*1000, 3):.0f}", font_size=2.0,
            name=f"{prefix} center height",
        )


def basement_transfer_vent_layouts():
    """Internal drying-air loop; both penetrations stay in the shared cold-room wall."""
    s02 = basement_rooms_by_id["S.02"].bounds
    s04 = basement_rooms_by_id["S.04"].bounds
    left, right = max(s02[0], s04[0]), min(s02[2], s04[2])
    wall_y = float(wall_body_centreline_point(wall_basement_garden_rooms)[1])
    diameter = BASEMENT_TRANSFER_VENT_DIAMETER
    if right-left < .70+diameter:
        raise ValueError("Shared S.02/S.04 wall is too short for the transfer grilles")
    layouts = []
    for identifier, x, height, fan, label_x in (
        ("V4", left+.35,
         BASEMENT_FINISHED_CEILING_Z-BASEMENT_STORAGE_VENT_TOP_CLEARANCE-diameter/2,
         True, left+.53),
        ("V5", right-.35,
         BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS["S.04"]+BASEMENT_TRANSFER_RETURN_HEIGHT,
         False, right+.33),
    ):
        # Find the actual finished faces, including the linings on both sides.
        section = LineString(((x, s04[1]), (x, s02[3])))
        face04 = basement_finished_room_regions["S.04"].intersection(section).bounds[3]
        face02 = basement_finished_room_regions["S.02"].intersection(section).bounds[1]
        layouts.append(dict(identifier=identifier, center=(x, wall_y), diameter=diameter,
                            center_z=height, height_above_floor=height-BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS["S.04"],
                            face04=face04, face02=face02, fan=fan,
                            fan_center=(x, face04-.20), label=(label_x, face02+.62)))
    return tuple(layouts)


def add_basement_transfer_vent_annotations(drawing, *, labels=True, compact=False):
    """Projected wall sleeves, circulation arrows and one small fan."""
    for vent in basement_transfer_vent_layouts():
        x, y = vent["center"]
        prefix = f"{drawing.name} {vent['identifier']} internal circulation"
        for side in (-1, 1):
            drawing.add_poly_line(
                ((x+side*vent["diameter"]/2, vent["face04"]-.05),
                 (x+side*vent["diameter"]/2, vent["face02"]+.05)),
                style="dashed", line_width=.18, foreground=True, name=f"{prefix} sleeve {side}",
            )
        route = ((x, vent["face02"]+.15), (x, vent["face04"]-.45))
        drawing.add_poly_line(route if vent["fan"] else route[::-1],
                              arrow_end=True, line_width=.18, foreground=True, name=f"{prefix} airflow")
        if vent["fan"]:
            add_circulation_fan_symbol(drawing, vent["fan_center"], radius=.10, name="V4 circulation fan")
        if labels:
            lx, ly = vent["label"]
            if compact and vent["fan"]:
                lx += .10  # Clear the architectural opening's vertical dimension.
            drawing.add_poly_line(((lx, ly-.30), (x, vent["face02"]+.20), (x, y)),
                                  arrow_end=True, line_width=.15, foreground=True, name=f"{prefix} leader")
            text = vent["identifier"] if compact else f"{vent['identifier']}  Ø{vent['diameter']*1000:g}"
            drawing.add_text((lx, ly+.12), text,
                             font_size=2.5, name=f"{prefix} label")
            if not compact:
                drawing.add_text((lx, ly-.09), f"osa +{round(vent['height_above_floor']*1000, 3):.0f}",
                                 font_size=2.0, name=f"{prefix} height")


def electrical_basement_garage_light_layout():
    """8-o'clock garage feed, switch below the S.04 passage, then via the front wall."""
    _, front_y, divider_x, _ = basement_rooms_by_id["S.03"].bounds
    wall_x = divider_x-ELECTRICAL_SOCKET_WALL_OFFSET
    front_y += ELECTRICAL_SOCKET_WALL_OFFSET
    origin = electrical_trunk_layout()["down"]
    entry = (wall_x, origin[1]-(origin[0]-wall_x)*math.tan(math.radians(30)))
    opening = basement_garage_opening
    door_bottom = float(ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)[1, 3])
    switch = (wall_x, door_bottom-.20)
    garage_floor = next(room for room in basement_room_floors if room.room_id == "S.03")
    light = electrical_room_centres((garage_floor,))[0]["S.03"]
    return dict(
        lighting=(origin, entry, switch, (wall_x, front_y), (light[0], front_y), light),
        switch=switch, switch_direction="left",
        # L and switched Ls from the same FA17 circuit, with N and PE.
        lighting_branches=(("V1 fan", (switch, (wall_x, garage_ventilation_layout()["fan"][1]),
                                      garage_ventilation_layout()["fan"])),),
    )


def electrical_basement_s01_light_layout():
    """Diagonal S.01 feed, then along the door wall and up to the existing light."""
    _, bottom, right, _ = basement_rooms_by_id["S.01"].bounds
    bottom += ELECTRICAL_SOCKET_WALL_OFFSET
    # Inset the corner approach so the straight diagonal clears the chimney.
    corner = (right-.30, bottom)
    opening = basement_s01_s03_door.FillsVoids[0].RelatingOpeningElement
    door_right = float(ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)[0, 3])+BASEMENT_OPENING_WIDTH
    switch = (door_right+.20, bottom)
    room = next(room for room in basement_room_floors if room.room_id == "S.01")
    light = electrical_room_centres((room,))[0]["S.01"]
    return dict(
        lighting=(electrical_trunk_layout()["down"], corner, switch, (light[0], bottom), light),
        switch=switch, switch_direction="up",
    )


def electrical_basement_s02_light_layout():
    """S.02 feed via its bottom-left corner, right along the wall, then up."""
    left, bottom, _, _ = basement_rooms_by_id["S.02"].bounds
    bottom += ELECTRICAL_SOCKET_WALL_OFFSET
    corner = (left+.30, bottom)
    origin = electrical_trunk_layout()["down"]
    room = next(room for room in basement_room_floors if room.room_id == "S.02")
    light = electrical_room_centres((room,))[0]["S.02"]
    switch = (light[0], bottom+.20)
    return dict(
        # Approach beside the chimney instead of crossing its masonry.
        lighting=(origin, (corner[0], origin[1]), corner, (light[0], bottom), switch, light),
        switch=switch, switch_direction="right",
    )


def electrical_basement_garden_socket_layout():
    """Outside garden socket, following the S.02 wall closer than its light cable."""
    left, bottom, _, _ = basement_rooms_by_id["S.02"].bounds
    wall_x = left+.16
    origin = electrical_trunk_layout()["down"]
    corner = (wall_x, bottom+ELECTRICAL_SOCKET_WALL_OFFSET)
    socket = (wall_x, float(basement_plan_max[1])+ELECTRICAL_SOCKET_WALL_OFFSET)
    return dict(route=(origin, (wall_x, origin[1]), corner, socket), socket=socket)


def electrical_basement_s04_light_layout():
    """Diagonal to the S.04 light, then down to the switch before the front wall."""
    _, front_y, _, _ = basement_rooms_by_id["S.04"].bounds
    room = next(room for room in basement_room_floors if room.room_id == "S.04")
    light = electrical_room_centres((room,))[0]["S.04"]
    switch = (light[0], front_y+.20)
    return dict(
        lighting=(electrical_trunk_layout()["down"], light, switch),
        switch=switch, switch_direction="left",
    )


def electrical_basement_s05_light_layout():
    """Shallow diagonal through the S.04 opening, down the wall, then right."""
    left, _, _, _ = basement_rooms_by_id["S.05"].bounds
    wall_x = left+ELECTRICAL_SOCKET_WALL_OFFSET
    opening_bottom = float(ifcopenshell.util.placement.get_local_placement(
        basement_stairway_opening.ObjectPlacement,
    )[1, 3])
    entry = (wall_x, opening_bottom+ELECTRICAL_SOCKET_WALL_OFFSET)
    room = next(room for room in basement_room_floors if room.room_id == "S.05")
    light = electrical_room_centres((room,))[0]["S.05"]
    switch = (wall_x, light[1]+.20)
    return dict(
        lighting=(electrical_trunk_layout()["down"], entry, switch, (wall_x, light[1]), light),
        switch=switch, switch_direction="right",
    )


def electrical_basement_three_phase_layout():
    """Garage socket and separate three-phase fixed feed to the heat pump."""
    origin = electrical_trunk_layout()["down"]
    garage = (basement_rooms_by_id["S.03"].bounds[2]-ELECTRICAL_SOCKET_WALL_OFFSET, origin[1])
    pump = sewer_fixture_center(heat_pump)
    # Follow the east wall and enter the actual unit at its rear casing face.
    # Offset from the garage feed so two independent circuits remain visible.
    east, front, _, _ = basement_rooms_by_id["S.03"].bounds
    wall_x = east+ELECTRICAL_SOCKET_WALL_OFFSET
    wall_y = front+ELECTRICAL_SOCKET_WALL_OFFSET
    pump_connection = (pump[0], pump[1]+HEAT_PUMP_SIZE[1]/2)
    pump_route = (origin, (origin[0], origin[1]-.15),
                  (wall_x, origin[1]-.15), (wall_x, wall_y),
                  (pump_connection[0], wall_y), pump_connection)
    return (
        ("Garage", (origin, garage), garage, "left"),
        ("Heat pump", pump_route, pump_connection, "down"),
    )


def electrical_ground_equipment_layouts():
    """Independent fixed heater feeds, separate from the basin socket."""
    ports = electrical_board_ports()
    tx, ty = sewer_fixture_center(bathroom_water_heater)
    top = hallway_board_center[1]-ROZVADEC_SIZE[1]/2+.10
    # Show the connection on the cabinet side near its supporting short wall.
    hydrobox_end = hydrobox_plan_point(HYDROBOX_SIZE[0]*.25, -HYDROBOX_SIZE[1]/2)
    tank_end = (tx-DHW_TANK_SIZE[0]/2, ty)
    feeds = []
    for key, port_name, end, entry_y, clearance, color, label in (
        ("hydrobox-backup", "hydrobox_backup", hydrobox_end, top-.12, .20, "blue", "Hydrobox 230 V"),
        ("dhw-booster", "dhw_booster", tank_end, top-.26, .10, "blue", "TV 230 V"),
    ):
        port = ports[port_name]
        track_x = end[0]-clearance
        label_position = (hydrobox_plan_point(HYDROBOX_SIZE[0]*.25, -HYDROBOX_SIZE[1]*.30) if key == "hydrobox-backup"
                          else (tx, ty+DHW_TANK_SIZE[1]*.35))
        if key == "hydrobox-backup":
            route = (port, (port[0], end[1]), end)
        else:
            route = (port, (port[0], entry_y), (track_x, entry_y),
                     (track_x, end[1]), end)
        feeds.append(dict(key=key, kind="fixed", color=color,
            route=route,
            label=label, compact_label=True,
            label_position=label_position, alignment="center"))
    return tuple(feeds)


def electrical_basement_ventilation_layout():
    """Dedicated HERU socket on the S.05 wall, beside the street casing edge."""
    origin = electrical_trunk_layout()["down"]
    _, vy = sewer_fixture_center(basement_recuperation)
    wall_x = recuperation_wall_face_x+ELECTRICAL_SOCKET_WALL_OFFSET
    casing_street_y = vy-RECUPERATION_SIZE[0]/2
    door_garden_y = recuperation_opening_y+BASEMENT_OPENING_WIDTH
    socket = (wall_x, (casing_street_y+door_garden_y)/2)
    return dict(key="ventilation", kind="socket", color="blue", direction="right",
                route=(origin, (origin[0]+.12, origin[1]-.12),
                       (wall_x, origin[1]-.12), socket),
                label="HERU 230 V", label_position=(socket[0]+.12,socket[1]-.17),
                alignment="left")


def electrical_upper_living_light_layout():
    """Diagonal feed to the switch, then orthogonal runs to both living-room lights."""
    opening = living_room_door.FillsVoids[0].RelatingOpeningElement
    door_left = float(ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)[0, 3])
    switch = (door_left-.20, living_room_back_face_y+ELECTRICAL_SOCKET_WALL_OFFSET)
    lights = []
    for name, region in (
        ("garden-side", living_room_outline.intersection(box(0, living_room_back_face_y, HOUSE_WIDTH, HOUSE_DEPTH))),
        ("street-side", living_room_outline.intersection(box(0, 0, HOUSE_WIDTH, living_room_right_wall_front_y))),
    ):
        centre = electrical_region_centre(region)
        lights.append((name, (centre.x, centre.y)))
    upper_light, lower_light = lights[0][1], lights[1][1]
    switch_jog = (switch[0]-.30, switch[1])
    upper_turn = (switch_jog[0], upper_light[1])
    lower_branch = (upper_light, (lower_light[0], upper_light[1]), lower_light)
    return dict(
        lighting=(electrical_trunk_layout()["up"], switch, switch_jog, upper_turn, upper_light),
        lighting_branches=(("lower light", lower_branch),),
        switch=switch, switch_direction="up", lights=tuple(lights),
    )


def electrical_upper_living_garden_socket_layout():
    """First 1.01 socket circuit: 60-degree feed and an open garden-side perimeter."""
    region = living_room_outline.intersection(box(0, living_room_back_face_y, HOUSE_WIDTH, HOUSE_DEPTH))
    x0, y0, x1, y1 = region.bounds
    left, bottom = x0+ELECTRICAL_SOCKET_WALL_OFFSET, y0+ELECTRICAL_SOCKET_WALL_OFFSET
    right, top = x1-ELECTRICAL_SOCKET_WALL_OFFSET, y1-ELECTRICAL_SOCKET_WALL_OFFSET
    origin = electrical_trunk_layout()["up"]
    entry = (origin[0]+(bottom-origin[1])/math.tan(math.radians(60)), bottom)
    opening_left = float(ifcopenshell.util.placement.get_local_placement(living_room_opening.ObjectPlacement)[0, 3])
    end = (opening_left-.40, bottom)
    setback = ELECTRICAL_SOCKET_CORNER_DISTANCE
    return dict(
        socket_feed=(origin, entry),
        socket_perimeter=(entry, (right, bottom), (right, top), (left, top), (left, bottom), end),
        sockets=(
            ("garden bottom-right bottom wall", (x1-setback, bottom), "up", .1125),
            ("garden bottom-right right wall", (right, y0+setback), "left", .1125),
            ("garden top-right right wall", (right, y1-setback), "left", .1125),
            ("garden top-right top wall", (x1-setback, top), "down", .1125),
            ("garden top-left top wall", (x0+setback, top), "down", .1125),
            ("garden top-left left wall", (left, y1-setback), "right", .1125),
            ("garden bottom-left left wall", (left, y0+setback), "right", .1125),
            ("garden bottom-left bottom wall", (x0+setback, bottom), "up", .1125),
        ),
    )


def electrical_upper_living_street_socket_layout():
    """Second 1.01 socket circuit along the kitchen, front and east walls."""
    offset = ELECTRICAL_SOCKET_WALL_OFFSET
    left, bottom = BWT+offset, UPPER_FRONT_WALL_THICKNESS+offset
    right = kitchen_wall_face_x-offset
    lower_right = kitchen_lower_wall_face_x-offset
    turn_y = upper_technical_cross_front_y-offset
    wall_entry = (right, living_room_return_front_y-.20)
    end = (left, living_room_right_wall_front_y-offset)
    setback = ELECTRICAL_SOCKET_CORNER_DISTANCE
    front_start, front_end = BWT+setback, kitchen_lower_wall_face_x-setback
    return dict(
        socket_feed=(electrical_trunk_layout()["up"], wall_entry),
        socket_perimeter=(wall_entry, (right, turn_y), (lower_right, turn_y),
                          (lower_right, bottom), (left, bottom), end),
        sockets=(
            *((f"front wall {index+1}", (float(x), bottom), "up", .1125)
              for index, x in enumerate(np.linspace(front_start, front_end, 5))),
            ("corner before VPC", (left, living_room_right_wall_front_y-setback), "right", .1125),
            ("east wall below corner", (left, living_room_right_wall_front_y-setback-2.0), "right", .1125),
        ),
    )


def electrical_upper_cooker_layout():
    """Dedicated five-core hob feed; only L1/L2 are used."""
    origin = electrical_trunk_layout()["up"]
    diagonal = (origin[0]-.20, origin[1]+.20)
    cooker = sewer_fixture_center(kitchen_cooker)
    connection = (kitchen_wall_face_x-ELECTRICAL_SOCKET_WALL_OFFSET-.14, cooker[1])
    return dict(key="cooker", kind="fixed", color="red",
                route=(origin, diagonal, (connection[0], diagonal[1]), connection),
                label="Varná deska L1/L2", label_position=(connection[0]-.24, connection[1]+.14),
                alignment="right", compact_label=True)


def electrical_upper_oven_layout():
    """Independent 230 V oven feed beside the hob, without joining its circuit."""
    origin = electrical_trunk_layout()["up"]
    cooker = electrical_upper_cooker_layout()
    hob_end = cooker["route"][-1]
    connection = (hob_end[0]-.14, hob_end[1]-.22)
    diagonal = (origin[0]-.32, origin[1]+.32)
    return dict(key="oven", kind="fixed", color="blue",
                route=(origin, diagonal, (connection[0], diagonal[1]), connection),
                label="Trouba 230 V", label_position=(connection[0]-.24, connection[1]-.16),
                alignment="right", compact_label=True)


def electrical_upper_appliance_layouts():
    """Independent socket feeds for the dishwasher, fridge and washing machine.

    Follow parallel tracks rather than joining the general socket loops.
    Feed endpoints follow the current appliance and wall positions.
    """
    origin = electrical_trunk_layout()["up"]
    wall_offset = ELECTRICAL_SOCKET_WALL_OFFSET
    dishwasher = sewer_fixture_center(kitchen_dishwasher)
    fridge = sewer_fixture_center(kitchen_fridge)
    washer = sewer_fixture_center(upper_washing_machine)
    west_face = wall_west_u.start[0]-(wall_west_u.body_offset+wall_west_u.thickness)
    washer_x = west_face-wall_offset
    kitchen_x = kitchen_lower_wall_face_x-wall_offset
    turn_y = upper_technical_cross_front_y-wall_offset
    return (
        *(dict(key=key, label=label, room=living_room.room_id,
               route=(origin, (kitchen_x-track, origin[1]-.25-track),
                      (kitchen_x-track, turn_y), (kitchen_x-track, fixture[1])),
               socket=(kitchen_x-track, fixture[1]), direction="left")
          for key, label, fixture, track in (
              ("dishwasher", "Myčka", dishwasher, .12),
              ("fridge", "Lednice", fridge, .24))),
        dict(key="washing-machine", label="Pračka", room=upper_hallway.room_id,
             route=(origin, (washer_x-.12, origin[1]-.12),
                    (washer_x-.12, washer[1])),
             socket=(washer_x-.12, washer[1]), direction="left"),
    )


def electrical_upper_hallway_layout():
    """Keep sockets nearest the VPC wall, with lighting on the lower track."""
    origin = electrical_trunk_layout()["up"]
    stairs_switch = electrical_stair_lighting_layout()["upper_switch"]
    switch = (stairs_switch[0], stairs_switch[1]+.40)
    light = electrical_room_centres((upper_hallway,))[0][upper_hallway.room_id]
    opening = living_room_door.FillsVoids[0].RelatingOpeningElement
    door_right = float(ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)[0, 3])+ROOM_DOOR_OPENING_WIDTH
    socket_wall_y = living_room_right_wall_front_y-ELECTRICAL_SOCKET_WALL_OFFSET
    light_wall_y = socket_wall_y-.10
    door_switch = (door_right+.20, light_wall_y)
    door_approach = (door_switch[0]+.30, door_switch[1])
    wall_rise = door_switch[1]-origin[1]
    wall_entry = (origin[0]+wall_rise/math.tan(math.radians(30)), light_wall_y)
    socket_wall_entry = (origin[0]+socket_wall_y-origin[1], socket_wall_y)
    west_inner_x = wall_west_u.start[0]-(wall_west_u.body_offset+wall_west_u.thickness)
    socket_wall_x = west_inner_x-ELECTRICAL_SOCKET_WALL_OFFSET
    basin = sewer_fixture_center(upper_hallway_basin)
    socket_end = (socket_wall_x, basin[1])
    return dict(
        lighting=(origin, wall_entry, door_switch), switch=switch, switch_direction="right",
        lighting_branches=(("stair switch", (light, (switch[0], light[1]), switch)),
                           ("living-room door switch", (light, (door_approach[0], light[1]),
                                                       door_approach, door_switch))),
        extra_switches=(("living-room door", door_switch, "down"),),
        socket_feed=(origin, socket_wall_entry, (socket_wall_x, socket_wall_y), socket_end),
        sockets=(("basin", (socket_wall_x, basin[1]), "left", .1125),),
    )


def electrical_upper_toilet_layout():
    """Drop, approach the bathroom wall at 45 degrees, then follow it down."""
    x0, _, _, y1 = Polygon(upper_toilet_room.outline).bounds
    switch = (x0+ELECTRICAL_SOCKET_WALL_OFFSET, y1-.20)
    light = electrical_room_centres((upper_toilet_room,))[0][upper_toilet_room.room_id]
    origin = electrical_trunk_layout()["up"]
    diagonal_run = abs(origin[0]-switch[0])
    wall_entry_y = min(living_room_return_front_y-ELECTRICAL_SOCKET_WALL_OFFSET,
                       origin[1]-.20-diagonal_run)
    diagonal_start = (origin[0], wall_entry_y+diagonal_run)
    wall_entry = (switch[0], wall_entry_y)
    return dict(
        lighting=(origin, diagonal_start, wall_entry, switch, light),
        switch=switch, switch_direction="right",
    )


def add_ground_stair_lighting_routes(drawing, layout):
    for name in ("outside", "inside"):
        drawing.add_poly_line(
            layout[f"{name}_route"], color=ELECTRICAL_LIGHT_CIRCUIT_COLOR,
            line_width=ELECTRICAL_LINE_WIDTH, foreground=True,
            name=f"{drawing.name} {name.capitalize()} stair light cable",
        )
        drawing.add_switch_symbol(
            layout[f"{name}_switch"], "left", line_width=ELECTRICAL_LINE_WIDTH,
            name=f"{drawing.name} {name.capitalize()} stair light switch",
        )
    drawing.add_change_floor_symbol(
        *layout["riser"], "to up", color="black", line_width=ELECTRICAL_FLOOR_CHANGE_LINE_WIDTH,
        name=f"{drawing.name} Stair light to upper floor",
    )


def add_room_electrical_routes(drawing, identifier, layout):
    prefix = f"{drawing.name} Room {identifier}"
    drawing.add_poly_line(
        layout["lighting"], color=ELECTRICAL_LIGHT_CIRCUIT_COLOR, line_width=ELECTRICAL_LINE_WIDTH,
        foreground=True,
        name=f"{prefix} light cable",
    )
    for name, points in layout.get("lighting_branches", ()):
        drawing.add_poly_line(
            points, color=ELECTRICAL_LIGHT_CIRCUIT_COLOR, line_width=ELECTRICAL_LINE_WIDTH,
            foreground=True, name=f"{prefix} {name} cable",
        )
    drawing.add_switch_symbol(
        layout["switch"], layout.get("switch_direction", "up"), radius=layout.get("switch_radius", .075),
        line_width=ELECTRICAL_LINE_WIDTH,
        name=f"{prefix} light switch",
    )
    for name, point, direction in layout.get("extra_switches", ()):
        drawing.add_switch_symbol(
            point, direction, line_width=ELECTRICAL_LINE_WIDTH,
            name=f"{prefix} {name} light switch",
        )
    add_room_socket_routes(drawing, identifier, layout)


def add_room_socket_routes(drawing, identifier, layout):
    prefix = f"{drawing.name} Room {identifier}"
    for name, key in (("socket feed", "socket_feed"), ("socket perimeter", "socket_perimeter")):
        points = layout.get(key)
        if points is None:
            continue
        drawing.add_poly_line(
            points, color="blue", line_width=ELECTRICAL_LINE_WIDTH,
            foreground=True,
            name=f"{prefix} {name}",
        )
    for name, points in layout.get("socket_branches", ()):
        drawing.add_poly_line(
            points, color="blue", line_width=ELECTRICAL_LINE_WIDTH, foreground=True,
            name=f"{prefix} {name} socket branch",
        )
    for name, point, direction, radius in layout.get("sockets", ()):
        drawing.add_socket_symbol(
            point, direction, double=True, radius=radius, line_width=ELECTRICAL_LINE_WIDTH,
            name=f"{prefix} double socket {name}",
        )


def electrical_region_centre(region, offset=(0.0, 0.0)):
    """Keep a light near an area's centre with space for its full symbol."""
    centre = region.centroid
    centre = Point(centre.x+offset[0], centre.y+offset[1])
    clear_region = region.buffer(-.25)
    if not clear_region.is_empty and not clear_region.covers(centre):
        centre = nearest_points(clear_region, centre)[0]
    elif not region.contains(centre):
        centre = region.representative_point()
    return centre


def electrical_room_centres(room_floors):
    """Place lights near room centroids with clearance for the full symbol."""
    centres, labels = {}, {}
    for entry in room_floors:
        room = entry[0] if isinstance(entry, tuple) else entry
        region = living_room_outline if room == living_room else Polygon(room.outline)
        centre = electrical_region_centre(region, ELECTRICAL_LIGHT_OFFSETS.get(room.room_id, (0.0, 0.0)))
        centres[room.room_id] = (centre.x, centre.y)
        # Keep the room ID clear of its light symbol, including small rooms.
        label_dx, label_dy = ELECTRICAL_ROOM_LABEL_OFFSETS.get(room.room_id, (0.0, 0.0))
        for dx, dy in ((0, -.40), (0, .40), (.40, 0), (-.40, 0)):
            label = Point(centre.x+dx+label_dx, centre.y+dy+label_dy)
            if region.contains(label):
                labels[room.room_id] = (label.x, label.y)
                break
    return centres, labels


def add_electrical_plan(name, storey, cut_height, room_floors, *, skip_lights=(), extra_symbols=()):
    centres, labels = electrical_room_centres(room_floors)
    drawing = add_plumbing_plan(
        name, storey, cut_height, room_floors, room_positions=labels,
        include_room_legend=True, include_stairs=False,  # Electrical plans add their stair symbols below.
    )
    drawing.add_symbol_legend([("light", "Světlo"), *extra_symbols])
    for identifier, centre in centres.items():
        if identifier in skip_lights:
            continue
        drawing.add_light_symbol(
            centre, color="blue", line_width=ELECTRICAL_LINE_WIDTH,
            name=f"{name} Room {identifier} light",
        )
    return drawing


def electrical_distribution_circuits():
    """One entry per protected circuit; lighting branches share a floor circuit."""
    circuits = [Circuit("ground-lighting", "1.NP", "Podlaží, vstup a schodiště",
                        "light", "0.01–0.05")]

    def room_socket_circuit(group, room, layout):
        if "socket_feed" in layout:
            circuits.append(Circuit(f"{room.room_id}-sockets", group, room.Name, "socket", room.room_id))

    for room, layout in (
        (pokoj1, electrical_room01_layout()), (pokoj2, electrical_room02_layout()),
        (pokoj3, electrical_room03_layout()), (chodba, electrical_room04_layout()),
        (koupelna, electrical_room05_layout()),
    ):
        room_socket_circuit("1.NP", room, layout)
    circuits.extend((
        Circuit("fan-coils", "1.NP", "Společný okruh", "fan_coil", "1.PP + 1.NP + podkroví"),
        Circuit("hydrobox-backup", "1.NP", "Hydrobox, dohřev max. 3 kW", "appliance", "0.04"),
        Circuit("dhw-booster", "1.NP", "Patrona TV 2,5 kW", "appliance", "0.04"),
    ))
    circuits.append(Circuit("upper-lighting", "Podkroví", "Celé podlaží", "light", "1.01–1.03"))
    for side, label in (("garden", "zahrada"), ("street", "ulice + KK")):
        circuits.append(Circuit(f"living-{side}-sockets", "Podkroví", f"Obývací pokoj {label}",
                                "socket", living_room.room_id))
    room_socket_circuit("Podkroví", upper_hallway, electrical_upper_hallway_layout())
    circuits.append(Circuit("cooker", "Podkroví", "Varná deska",
                            "two_phase_appliance", living_room.room_id))
    for appliance in electrical_upper_appliance_layouts():
        circuits.append(Circuit(appliance["key"], "Podkroví", appliance["label"],
                                "socket", appliance["room"]))

    circuits.extend((
        Circuit("basement-lighting", "Suterén", "Suterén + V1", "light", "S.01–S.05"),
        Circuit("basement-sockets", "Suterén", "Celý suterén", "socket", "S.01–S.05"),
        Circuit("garden-socket", "Suterén", "Zahrada", "socket", "venku"),
        Circuit("ventilation", "Suterén", "HERU 100 T EC-y2", "socket", RECUPERATION_ROOM_ID),
    ))
    for name, _, _, _ in electrical_basement_three_phase_layout():
        description, room = {"Garage": ("Garáž", "S.03"), "Heat pump": ("Tepelné čerpadlo", "venku")}[name]
        circuits.append(Circuit(f"basement-{name}", "Suterén", description,
                                "three_phase" if name == "Garage" else "appliance", room))
    circuits.append(Circuit("cov-blower", "Suterén", "ČOV – dmychadlo",
                            "appliance"))
    # Append to preserve all existing FA/FI/WL tags, including heat pump and ČOV.
    circuits.append(Circuit("oven", "Podkroví", "Trouba", "appliance", living_room.room_id))
    return specify_circuits(circuits)


def electrical_circuit_ids():
    """Keep equipment tags in the plans identical to the board schedule."""
    return {circuit.key: f"FA{index:02}"
            for index, circuit in enumerate(electrical_distribution_circuits(), 1)}


def add_electrical_equipment_feed(drawing, layout):
    identifier = electrical_circuit_ids()[layout["key"]]
    prefix = f"{drawing.name} Dedicated {layout['key']} {identifier}"
    drawing.add_poly_line(layout["route"], color=layout["color"],
        line_width=ELECTRICAL_LINE_WIDTH, foreground=True, name=f"{prefix} feed")
    end = layout["route"][-1]
    if layout["kind"] == "socket":
        drawing.add_socket_symbol(end, layout["direction"], double=False, radius=.09,
            line_width=ELECTRICAL_LINE_WIDTH, name=f"{prefix} socket")
    else:
        drawing.add_poly_line(tuple((end[0]+dx,end[1]+dy) for dx,dy in
            ((-.06,-.06),(.06,-.06),(.06,.06),(-.06,.06),(-.06,-.06))),
            line_width=ELECTRICAL_LINE_WIDTH, foreground=True, name=f"{prefix} fixed connection")
    label = identifier if layout.get("compact_label") else f"{identifier}\n{layout['label']}"
    drawing.add_text(layout["label_position"], label,
        font_size=1.8 if layout.get("compact_label") else 1.6,
        alignment=layout.get("alignment", "left"), name=f"{prefix} label")


def add_sewer_routes(drawing, routes):
    for name, points in routes:
        drawing.add_poly_line(points, color="orange", line_width=SEWER_LINE_WIDTH,
                              name=f"{drawing.name} {name}")


def add_sewer_pipe_labels(drawing, routes, labels, *, at_start=False):
    """Place nominal pipe sizes near the selected branch or collector segment."""
    routes_by_name = dict(routes)
    for route_name, segment, diameter, offset in labels:
        points = routes_by_name[route_name]
        anchor = np.asarray(points[segment]) if at_start else (np.asarray(points[segment])+points[segment+1])/2
        position = anchor+offset
        drawing.add_text(
            tuple(float(value) for value in position), f"DN{diameter}", font_size=2.2,
            name=f"{drawing.name} {route_name} DN{diameter}",
        )


def add_sewer_floor_change(drawing, point, direction, name):
    drawing.add_change_floor_symbol(
        *point, direction, color="black", line_width=SEWER_LINE_WIDTH,
        name=f"{drawing.name} {name}",
    )


if "basement" in sys.argv:
    drawing1 = house.add_drawing(
        "basement", x=HOUSE_WIDTH/2, y=HOUSE_DEPTH/2,
        # Cut through the basement openings and the outdoor heat-pump casing.
        z=BASEMENT_FINISHED_FLOOR_HEIGHT+1.65,
        radius=7, storeys=[basement], right_panel_width=60,
        door_annotations=False, automatic_plan_annotations=True,
        section_outline_width=SECTION_OUTLINE_WIDTH,
    )
    for door in house.model.by_type("IfcDoor"):
        if ifcopenshell.util.element.get_container(door) == basement.element:
            drawing1.add_door_annotation(
                door,
            )
    add_basement_stair_plan(drawing1)
    add_stairway_plan_dimensions(
        drawing1,
        landing_bounds=(basement_stair_left_x, basement_landing_start_y,
                        basement_stair_right_x, basement_landing_end_y),
        flights=(basement_lower_stairs, basement_upper_stairs),
    )
    add_basement_fan_coil_projection(drawing1)
    drawing1.add_material_legend([
        ("ztracene-bedneni", f"Ztracené bednění {BASEMENT_WALL_THICKNESS*1000:.0f} mm"),
        ("perimeter-polystyrene", f"Perimetrická izolace {EXTERIOR_XPS_INSULATION_THICKNESS*1000:.0f} mm"),
        ("thermal-impact-insulation", "Předstěna: minerální vata 100 + 50 mm"),
        ("drywall-diagonal1", "Opláštění předstěny: SDK 12,5 mm"),
    ])
    add_perimeter_insulation(drawing1)
    add_basement_storage_vent_annotations(drawing1)
    add_basement_garage_vent_annotation(drawing1)
    add_basement_transfer_vent_annotations(drawing1, compact=True)
    # Keep the already full A4 legend column unchanged; explain the high-level
    # projections in the free space below the plan instead.
    for index, text in enumerate((
        "V1 / V2 / V3: VĚTRACÍ PROSTUPY Ø125 mm",
        "Horní hrana 250 mm pod podhledem; osa od hotové podlahy.",
        "V2 / V3: izolovaný prostup a uzávěr, akustická vložka.",
        "Venkovní kryt a spád ven. Čárkovaně: nad rovinou řezu.",
        "V1: odtah garáže 60 m³/h; přívod mřížkou ve vratech min. 250 cm².",
        "Dveře S.03–S.01 a S.03–S.04: samozavírač a obvodové i spodní těsnění.",
        "V4 / V5: propojení S.02–S.04 Ø125 mm; V4 cirkulační ventilátor, V5 vratná mřížka.",
        "V4: osa +1958 mm; V5: osa +300 mm nad hotovou podlahou.",
    )):
        drawing1.add_text(
            (float(basement_plan_min[0]), float(basement_plan_min[1])-2.1-index*.30),
            text, alignment="left", font_size=2.2,
            name=f"basement Storage vent explanatory note {index+1}",
        )
    drawing1.add_notes([
        "Garáž je určená pro vozidlo s délkou do 4.4m",
        "Předstěny: vata 100 + 50 mm v CW50, SDK 12,5 mm; na studeném líci bez parozábrany.",
        "Rekuperace: kotvení ke stěně S.04, servisní čelo do S.05.",
        "Podlahy nad hydroizolací 5 mm: S.01/02/04 EPS 20 + beton 60 mm; S.05 PIR 80 + sádrovlákno 20 mm; S.03 beton 70 mm.",
        "S.05 je o 20 mm výše než S.02/S.04; přechod těsněným prahem.",
        "Horní podesta: 2× HEB180, uložení 200 mm, PROMATECT-200 15 mm ze čtyř stran.",
        *( [
            f"Schodiště: 6 + 1 + 8 výšek po {BASEMENT_STAIR_RISER_HEIGHT*1000:.1f} mm, nášlap 270 mm; stupnice 60 mm.",
            f"Ramena: horní {basement_upper_flight_width*1000:.0f} mm, dolní {basement_lower_flight_width*1000:.0f} mm; mezera 50 mm.",
            "Podesty spojuje jeden stupeň; horní rameno IPE120 + PROMATECT-200 15 mm; dolní skříně + PROMATECT-H 15 mm. Spoje dle D.2.",
        ] if basement_split_layout is not None else [
            f"Eliptické rameno: nášlap {basement_winder_layout['going']*1000:g} mm; nejkratší mezery nosů 140 mm.",
            f"Poloosy 1200/1800 mm, předtočení {basement_winder_layout['main_lead_deg']:g}°; "
            f"nosy {min(basement_winder_layout['nosing_lengths'])*1000:.0f}–1000 mm, rozšířená podesta.",
            "Přímé rameno: 2× IPE120 + PROMATECT-200 15 mm. Kosé stupně: dřevěná skříň + PROMATECT-H 15 mm.",
        ]),
    ])
    for room in basement_rooms:
        region = room["region"]
        x0, y0, x1, y1 = region.bounds
        position = region.representative_point().coords[0]
        # Keep the centre room's symbol clear of the BB section line.
        if abs(position[0]-bb_cut.center[0]) < 0.4:
            position = (min(x1-0.45, position[0]+0.45), position[1])
        if room["identifier"] == "S.04":
            position = (position[0]-.30, position[1]-.90)
        elif room["identifier"] == "S.05":
            position = (position[0]+0.45, (basement_upper_end_y+y1)/2-.2)
        drawing1.add_room_annotation(
            position, identifier=room["identifier"], description=room["name"], area=region.area,
        )
        inset = min(0.7, (x1-x0)/3, (y1-y0)/3)
        if room["identifier"] in ("S.01", "S.02"):
            width_inset = 1.15 if room["identifier"] == "S.01" else 1.0
            width_y = y1-min(width_inset, (y1-y0)/3)
        elif room["identifier"] == "S.05":
            width_y = recuperation_opening_y+BASEMENT_OPENING_WIDTH+recuperation_door_clearance/2
        elif room["identifier"] == "S.03":
            width_y = y0+min(0.9, (y1-y0)/3)
        elif room["identifier"] == "S.04":
            width_y = y0+min(2.0, (y1-y0)/2)
        else:
            width_y = y0+min(1.2, (y1-y0)/3)
        depth_x = x1+0.45 if room["identifier"] == "S.05" else x0+inset
        if room["identifier"] == "S.02":
            depth_x = x0+1.2
        drawing1.add_dimension(
            start=(x0, width_y), end=(x1, width_y),
            name=f"{room['identifier']} clear width",
            highlight=room["identifier"] == "S.04",
        )
        drawing1.add_dimension(
            start=(depth_x, y0), end=(depth_x, y1),
            name=f"{room['identifier']} clear depth",
			offset=-0.4
        )
    drawing1.add_room_legend()
    basement_opening_widths = {}
    for opening, offset in (
        (basement_garage_opening, 1.15),
        (basement_s01_s03_door, 1.0),
        (basement_stairway_opening, -1.0),
        (basement_garden_opening, 1.0),
        (basement_storage_opening, -0.55),
        (garage_front_opening, +0.40),
        (basement_s05_front_door, -0.7),
    ):
        opening_floor_room = ("S.03" if opening == garage_front_opening else
                              "S.05" if opening in (basement_stairway_opening, basement_garden_opening)
                              else "S.04")
        dimension = drawing1.add_opening_dimension(
            opening, offset=offset,
            finished_floor_height=BASEMENT_ROOM_FLOOR_THICKNESSES[opening_floor_room],
        )
        basement_opening_widths[opening] = ifcopenshell.util.element.get_pset(
            dimension, "BBIM_OpeningDimension", "Width",
        )
    # Dimension actual construction jambs from the clear faces of the adjacent room.
    for opening, identifier, side, offset in (
        (garage_front_opening, "S.03", "street", 0.4),
        (basement_s05_front_door, "S.04", "street", 0.4),
        (basement_s01_s03_door, "S.03", "garden", -0.4),
        (basement_garden_opening, "S.05", "garden", 0.6),
        (basement_garage_opening, "S.03", "west", 1.0),
        (basement_stairway_opening, "S.05", "east", -0.85),
        (basement_storage_opening, "S.02", "east", -0.4),
    ):
        void = opening.FillsVoids[0].RelatingOpeningElement if opening.is_a("IfcDoor") else opening
        placement = ifcopenshell.util.placement.get_local_placement(void.ObjectPlacement)
        axis = 0 if side in ("street", "garden") else 1
        jamb0, jamb1 = sorted(
            float((placement @ np.array((x, 0., 0., 1.)))[axis])
            for x in (0., basement_opening_widths[opening])
        )
        bounds = basement_rooms_by_id[identifier].bounds
        face = bounds[{"street": 1, "garden": 3, "east": 0, "west": 2}[side]]
        labels = ("east", "west") if axis == 0 else ("street", "garden")
        for first, last, label in (
            (bounds[axis], jamb0, labels[0]),
            (jamb1, bounds[axis+2], labels[1]),
        ):
            start, end = ((first, face), (last, face)) if axis == 0 else ((face, first), (face, last))
            dimension_offset = (-1.25 if opening == basement_stairway_opening and label == "garden"
                                else offset)
            drawing1.add_dimension(
                start, end, offset=dimension_offset,
                name=f"{identifier} {opening.Name} clearance to {label} wall",
                highlight=True,
            )
    drawing1.add_lintel(basement_garage_opening, 1, position="after", direction="in")
    drawing1.add_lintel(basement_s01_s03_door, 1, direction="in")
    drawing1.add_lintel(basement_stairway_opening, 1, direction="in")
    drawing1.add_lintel(basement_garden_opening, 1, direction="in")
    drawing1.add_lintel(basement_storage_opening, 1, position="after", direction="in")
    drawing1.add_lintel(garage_front_opening, 2, position="after")
    drawing1.add_lintel(basement_s05_front_door, 1)
    drawing1.add_lintel_legend()
    drawing1.add_dimension(
        start=tuple(float(v) for v in basement_plan_min),
        end=(float(basement_plan_max[0]), float(basement_plan_min[1])), offset=-1.2,
    )
    drawing1.add_dimension(
        start=tuple(float(v) for v in basement_plan_min),
        end=(float(basement_plan_min[0]), float(basement_plan_max[1])), offset=.7,
    )
    add_finished_plan_dimensions(
        drawing1, (*basement_plan_min, *basement_plan_max), EXTERIOR_XPS_INSULATION_THICKNESS,
    )
    drawing1.add_dimension(
        start=(float(basement_plan_max[0])+.6, float(basement_plan_min[1])),
        end=(float(basement_plan_max[0])+.6, float(basement_plan_min[1])+wall_basement_front.thickness),
    )
    drawing1.add_chimney_annotation(chimney)
    add_house_cut_symbols(drawing1)
    drawing1.render(WORK_DIR / "basement.svg", pdf=PDF_BASEMENT)

if "found" in sys.argv or "foundation" in sys.argv:
    drawing1 = house.add_drawing(
        "found", x=HOUSE_WIDTH/2, y=HOUSE_DEPTH/2,
        z=BASEMENT_SLAB_BOTTOM_Z-min(p["Height"] for p in foundation_footing_properties)/2,
        radius=6.5, storeys=[foundation], right_panel_width=60,
        door_annotations=False, automatic_plan_annotations=False,
    )
    drawing1.add_material_legend([
        ("ztracene-bedneni", f"Ztracené bednění {BASEMENT_WALL_THICKNESS*1000:.0f} mm"),
        ("perimeter-polystyrene", f"Perimetrická izolace {EXTERIOR_XPS_INSULATION_THICKNESS*1000:g} mm"),
    ])
    wall_outline = drawing1.add_wall_outlines(basement_walls, style="dashed")
    ground_wall_outline = drawing1.add_wall_outlines(
        ground_load_bearing_walls, style="dashed", color="blue",
        name="Ground-floor load-bearing wall outlines",
    )
    chimney_half_x, chimney_half_y = chimney.width/2, chimney.depth/2
    chimney_corners = tuple(
        (chimney.center[0]+dx*chimney_half_x, chimney.center[1]+dy*chimney_half_y)
        for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    )
    chimney_outline = drawing1.add_poly_line(
        (*chimney_corners, chimney_corners[0]), style="dashed", color="green",
        line_width=.15, name="Chimney outline above footing",
    )
    # The common plan style hides individual footing cut edges to avoid
    # junction seams. Draw the boundary of their actual merged footprints.
    chimney_footing_half_x = chimney.width/2+CHIMNEY_FOOTING_OVERHANG
    chimney_footing_half_y = chimney.depth/2+CHIMNEY_FOOTING_OVERHANG
    footing_polygons = [box(
        chimney.center[0]-chimney_footing_half_x, chimney.center[1]-chimney_footing_half_y,
        chimney.center[0]+chimney_footing_half_x, chimney.center[1]+chimney_footing_half_y,
    )]
    for footing in foundation_footings:
        properties = ifcopenshell.util.element.get_pset(footing, "BBIM_StripFooting")
        if "Footprint" in properties:
            footing_polygons.append(Polygon(json.loads(properties["Footprint"])))
            continue
        length, width = properties["Length"], properties["Width"]
        placement = ifcopenshell.util.placement.get_local_placement(footing.ObjectPlacement)
        corners = ((0, -width/2), (length, -width/2), (length, width/2), (0, width/2))
        footing_polygons.append(Polygon([
            tuple((placement @ np.array((x, y, 0, 1)))[:2]) for x, y in corners
        ]))
    footing_region = unary_union(footing_polygons).simplify(1e-9, preserve_topology=True)
    footing_regions = (footing_region,) if footing_region.geom_type == "Polygon" else footing_region.geoms
    for region in footing_regions:
        for ring in (region.exterior, *region.interiors):
            drawing1.add_poly_line(tuple(ring.coords), line_width=.15, name="Strip footing boundary")
    # Projected strip edges are hidden, so mark the actual top-level step
    # explicitly, only where it crosses the concrete strip footprints.
    step_footprint = unary_union(footing_polygons[1:])
    step_crossing = step_footprint.intersection(LineString((
        (step_footprint.bounds[0]-1, FOUNDATION_STREET_STEP_Y),
        (step_footprint.bounds[2]+1, FOUNDATION_STREET_STEP_Y),
    )))
    step_segments = (step_crossing.geoms if step_crossing.geom_type == "MultiLineString"
                     else (step_crossing,))
    footing_step_lines = [
        drawing1.add_line(
            segment.coords[0], segment.coords[-1], line_width=.30,
            name=f"Foundation footing level step {index}",
        )
        for index, segment in enumerate(step_segments, 1) if not segment.is_empty
    ]
    # Closed grounding ring through the exterior basement-wall centrelines.
    grounding_min = np.array((wall_body_centreline_point(wall_basement_east)[0],
                             wall_body_centreline_point(wall_basement_front)[1]))
    grounding_max = np.array((wall_body_centreline_point(wall_basement_west)[0],
                             wall_body_centreline_point(wall_basement_back)[1]))
    grounding_corners = (
        (float(grounding_min[0]), float(grounding_min[1])),
        (float(grounding_max[0]), float(grounding_min[1])),
        (float(grounding_max[0]), float(grounding_max[1])),
        (float(grounding_min[0]), float(grounding_max[1])),
    )
    grounding_ring = drawing1.add_poly_line(
        (*grounding_corners, grounding_corners[0]), style="dashed", color="red",
        name="FeZn grounding ring",
    )
    corner_wall_widths = (
        (wall_basement_east.thickness, wall_basement_front.thickness),
        (wall_basement_west.thickness, wall_basement_front.thickness),
        (wall_basement_west.thickness, wall_basement_back.thickness),
        (wall_basement_east.thickness, wall_basement_back.thickness),
    )
    for index, (corner, signs, widths) in enumerate(zip(
        grounding_corners, ((-1, -1), (1, -1), (1, 1), (-1, 1)), corner_wall_widths,
    ), 1):
        drawing1.add_line(
            corner, tuple(value+sign*(width/2+GROUNDING_LEAD_LENGTH/math.sqrt(2))
                          for value, sign, width in zip(corner, signs, widths)),
            style="dashed", color="red", name=f"FeZn corner lead {index}",
        )
    # Align both side exits with the centreline of the garden-room divider.
    divider = wall_basement_garden_rooms
    divider_tangent = (np.asarray(divider.end)-divider.start)/divider.length
    divider_normal = np.array((-divider_tangent[1], divider_tangent[0]))
    divider_centre = (np.asarray(divider.start)+np.asarray(divider.end))/2
    divider_centre += divider_normal*(divider.body_offset+divider.thickness/2)
    lead_offset = BASEMENT_WALL_THICKNESS/2+GROUNDING_LEAD_LENGTH
    for side, x, sign in (("east", grounding_min[0], -1), ("west", grounding_max[0], 1)):
        drawing1.add_line(
            (float(x), float(divider_centre[1])),
            (float(x+sign*lead_offset), float(divider_centre[1])),
            style="dashed", color="red", name=f"FeZn {side} garden-room wall lead",
        )
        if side == "east":
            s5_x, s5_y = lightning_side_earth_connection()
            drawing1.add_text((s5_x-.9, s5_y+.30), "Vývod S5 / SZ5", font_size=2,
                              color="red", name="Foundation east lightning S5 earth exit")
    garden_mid_x = float((grounding_min[0]+grounding_max[0])/2)
    drawing1.add_line(
        (garden_mid_x, float(grounding_max[1])),
        (garden_mid_x, float(grounding_max[1]+lead_offset)),
        style="dashed", color="red", name="FeZn garden-wall centre lead",
    )
    bathroom_grounding = bathroom_grounding_layout()
    drawing1.add_poly_line(
        bathroom_grounding["footing_lead"], style="dashed", color="red",
        name="FeZn bathroom lead at room-3 wall",
    )
    drawing1.add_text(
        bathroom_grounding["footing_label"], "FeZn – HEP", font_size=2, color="red",
        name="Foundation bathroom FeZn lead label",
    )
    # Match the old house's foundation-plan service lines and water sleeve.
    foundation_service_center_x = (basement_s04_x0+basement_s04_x1)/2
    foundation_service_offset = .20
    front_service_bounds = strip_footing_footprint(front_footing).bounds
    service_outside_y = front_service_bounds[1]-.60
    service_inside_y = front_service_bounds[3]+.60
    sewer_service_x = foundation_service_center_x+foundation_service_offset
    water_service_x = foundation_service_center_x-foundation_service_offset
    sewer_service = drawing1.add_line(
        (sewer_service_x, service_inside_y), (sewer_service_x, service_outside_y),
        style="dashed-arrows", color="orange", name="Foundation sewer service through front footing",
    )
    water_service = drawing1.add_line(
        (water_service_x, service_outside_y), (water_service_x, service_inside_y),
        style="dashed-arrows", color="blue", name="Foundation water service through front footing",
    )
    sleeve_outside_y = front_service_bounds[1]-.20
    sleeve_inside_y = front_service_bounds[3]+.20
    water_sleeve = drawing1.add_poly_line((
        (water_service_x-.05, sleeve_outside_y), (water_service_x+.05, sleeve_outside_y),
        (water_service_x+.05, sleeve_inside_y), (water_service_x-.05, sleeve_inside_y),
        (water_service_x-.05, sleeve_outside_y),
    ), color="blue", name="Foundation water protective sleeve")
    drawing1.add_line_legend([
        {"style": "solid", "color": "black", "description": "Obrys základových pasů"},
        (wall_outline, "Obrys suterénních stěn nad pasy"),
        (ground_wall_outline, "Obrys nosných stěn 1.NP"),
        (chimney_outline, "Obrys komína"),
        (grounding_ring, "Zemnící pásovina FeZn 30×4 mm"),
        (footing_step_lines[0], f"Výškový odskok pasů {FOUNDATION_STREET_STEP_DROP*1000:g} mm"),
        (sewer_service, "Splašková kanalizace"),
        (water_service, "Vodovod"),
        (water_sleeve, "Chránička"),
    ])
    drawing1.add_notes([
		f"Uliční část základových pasů je snížena o {FOUNDATION_STREET_STEP_DROP*1000:g} mm.",
		"Výška základových pasů: "+" / ".join(
            f"{height*1000:g}" for height in sorted({p["Height"] for p in foundation_footing_properties})
        )+" mm",
    ])
    drawing1.add_notes(FOUNDATION_REINFORCEMENT_NOTES, title="Výztuž základových pasů")
    footing_plan_min = np.array(footing_region.bounds[:2])
    footing_plan_max = np.array(footing_region.bounds[2:])
    drawing1.add_dimension(
        start=tuple(float(v) for v in footing_plan_min),
        end=(float(footing_plan_max[0]), float(footing_plan_min[1])), offset=-.7,
    )
    drawing1.add_dimension(
        start=tuple(float(v) for v in footing_plan_min),
        end=(float(footing_plan_min[0]), float(footing_plan_max[1])), offset=.7,
    )
    drawing1.add_dimension(
        (float(footing_plan_max[0]), float(footing_plan_min[1])),
        (float(footing_plan_max[0]), FOUNDATION_STREET_STEP_Y),
        offset=-1.2, highlight=True,
        name="Front footing outside edge to foundation level step",
    )
    for footing, side in (
        (front_footing, "Front"),
        (footings_by_source_wall[wall_basement_back.GlobalId], "Back"),
    ):
        footing_bounds = Polygon(json.loads(ifcopenshell.util.element.get_pset(
            footing, "BBIM_StripFooting", "Footprint",
        ))).bounds
        drawing1.add_dimension(
            start=(float(footing_plan_max[0])-2.0, footing_bounds[1]),
            end=(float(footing_plan_max[0])-2.0, footing_bounds[3]),
            name=f"{side} outside wall footing width",
			offset=-2.6
        )
    # Keep the vertical chain left of the S.03 horizontal gap label.
    vertical_footing_dimension_x = 1.6
    vertical_footing_dimensions = sorted([
        (Polygon(json.loads(ifcopenshell.util.element.get_pset(
            footing, "BBIM_StripFooting", "Footprint",
        ))).bounds, label)
        for footing, label in (
            (front_footing, "Front outside wall"),
            (footings_by_source_wall[wall_basement_garden_rooms.GlobalId], "Garden-room dividing wall"),
            (footings_by_source_wall[wall_basement_back.GlobalId], "Back outside wall"),
        )
    ], key=lambda item: item[0][1])
    for index, (bounds, label) in enumerate(vertical_footing_dimensions):
        drawing1.add_dimension(
            (vertical_footing_dimension_x, bounds[1]),
            (vertical_footing_dimension_x, bounds[3]),
            offset=.35, highlight=True, name=f"{label} footing width",
        )
        if index:
            previous_bounds, previous_label = vertical_footing_dimensions[index-1]
            drawing1.add_dimension(
                (vertical_footing_dimension_x, previous_bounds[3]),
                (vertical_footing_dimension_x, bounds[1]),
                offset=.35, highlight=True,
                name=f"Clear gap between {previous_label} and {label} footings",
            )
    # Garden and street chains each combine strip widths and clear gaps.
    footing_dimension_rows = (
        (HOUSE_DEPTH-2.5, (
            (east_footing, "East outside wall"),
            (footings_by_source_wall[wall_basement_s01_s02.GlobalId], "S.01-S.02 wall"),
            (west_footing, "West outside wall"),
        )),
        (2.0, (
            (east_footing, "East outside wall"),
            (footings_by_source_wall[wall_basement_s03_s04.GlobalId], "S.03-S.04 wall"),
            (footings_by_source_wall[wall_basement_s04_s05.GlobalId], "S.04-S.05 wall"),
            (west_footing, "West outside wall"),
        )),
    )
    for dimension_y, row_footings in footing_dimension_rows:
        dimensions = sorted(
            (Polygon(json.loads(ifcopenshell.util.element.get_pset(
                footing, "BBIM_StripFooting", "Footprint",
            ))).bounds, label)
            for footing, label in row_footings
        )
        for index, (bounds, label) in enumerate(dimensions):
            drawing1.add_dimension(
                (bounds[0], dimension_y),
                (bounds[2], dimension_y),
                offset=.35, highlight=True, name=f"{label} footing width",
            )
            if index:
                previous_bounds, previous_label = dimensions[index-1]
                drawing1.add_dimension(
                    (previous_bounds[2], dimension_y),
                    (bounds[0], dimension_y),
                    offset=.35, highlight=True,
                    name=f"Clear gap between {previous_label} and {label} footings",
                )
    add_house_cut_symbols(drawing1)
    zz_cut.add_symbol(drawing1)
    foundation_plan = drawing1  # Composed with ZZ after the section helpers below.

if "ground" in sys.argv:
    drawing1 = house.add_drawing(
        "ground",
        x=HOUSE_WIDTH/2,
        y=HOUSE_DEPTH/2,
        z=2.25,
        radius=6.5,
        storeys=[ground],
        right_panel_width=60,
        section_outline_width=SECTION_OUTLINE_WIDTH,
    )
    drawing1.add_material_legend([
        ("solid-white", f"Nosná zeď - VPC Cihla {BACK_WALL_THICKNESS*1000:g} mm (10-2,0)"),
        ("ytong-klasik", f"Nosná zeď - {GARDEN_ROOMS_WALL_MATERIAL}"),
        *[("ytong-klasik", f"Nosná zeď - Porfix P2-440 PDK {MID_WALL_THICKNESS*1000:g} mm")
          for _ in (0,) if MID_WALL_THICKNESS != GARDEN_ROOMS_WALL_THICKNESS],
        ("drywall-diagonal1", f"Příčka - SDK {DRY_WALL_WIDTH*1000:g} mm"),
        ("rockwool-wave", f"Fasádní izolace"),
    ])
    add_facade_insulation(drawing1)
    add_ground_room_annotations(drawing1)
    # Only openings in load-bearing masonry need lintel tags. The Pokoj 3
    # and bathroom doors are in drywall partitions and are omitted.
    drawing1.add_lintel(entrance_door, 1)
    drawing1.add_lintel(pokoj1_door, 2, direction="in")
    drawing1.add_lintel(pokoj2_door, 2, position="after", direction="in")
    drawing1.add_lintel(bathroom_left_opening, 3, direction="in")
    drawing1.add_lintel(stairway_opening, 3, position="after")
    drawing1.add_lintel(window_pokoj1, 7)
    drawing1.add_lintel(window_pokoj2, 7, position="after")
    drawing1.add_lintel(window_pokoj3, 4)
    drawing1.add_lintel(window_koupelna, 5, position="after")
    drawing1.add_lintel_legend()
    drawing1.add_stair_annotation(lower_stairs)
    drawing1.add_stair_annotation(upper_stairs)
    drawing1.add_stair_landing_annotation(middle_stair_landing)
    add_stairway_plan_dimensions(drawing1)
    drawing1.add_poly_line(
        stair_walking_route,
        arrow_end=True, circle_start=True,
    )
    drawing1.add_poly_line(
        stair_entry_clearance_points, style="dashed", name="Stair entry clearance",
    )
    if HOUSE_WIDTH-BWT-STAIR_RIGHT_X > 1e-9:
        drawing1.add_dimension(
            start=(STAIR_RIGHT_X, STAIR_LOWER_START_Y),
            end=(HOUSE_WIDTH-BWT, STAIR_LOWER_START_Y), offset=0.35,
            name="Stairway clearance to west wall",
        )
    # Along Y to a point 100 mm gardenward of the street-side entrance jamb.
    entrance_opening_street_y = ENTRANCE_OPENING_AT
    drawing1.add_dimension(
        start=(STAIR_RIGHT_X, lower_stairs.start[1]+0.02),
        end=(STAIR_RIGHT_X, entrance_opening_street_y+0.08), offset=0.35,
        name="Ground stairway clearance to entrance opening plus 100 mm",
    )
    drawing1.add_notes([
        ("Hlavní:", stairway_notes),
        ("Vstupní:", entrance_stairway_notes),
    ], title="SCHODIŠTĚ")
    drawing1.add_stair_annotation(entrance_stairs)
    drawing1.add_stair_landing_annotation(entrance_landing)
    drawing1.add_poly_line(
        (entrance_stairs.start, entrance_stairs.end), arrow_end=True, circle_start=True,
        name="Entrance stair walking route",
    )
    drawing1.add_opening_dimension(entrance_door, offset=-1.6, finished_floor_height=GROUND_FLOOR_THICKNESS)
    drawing1.add_dimension(
        start=(HOUSE_WIDTH-BWT, wall_front_g.start[1]+wall_front_g.body_offset+wall_front_g.thickness),
        end=(HOUSE_WIDTH-BWT, entrance_opening_street_y), offset=-1.45,
        name="Entrance opening clearance from front wall",
    )
    drawing1.add_opening_dimension(
        pokoj1_door, offset=1.5, finished_floor_height=GROUND_FLOOR_THICKNESS,
    )
    drawing1.add_opening_dimension(
        pokoj2_door, offset=1.5, finished_floor_height=GROUND_FLOOR_THICKNESS,
    )
    garden_door_wall_y = (wall_garden_rooms_g.start[1]+wall_garden_rooms_g.body_offset
                          +wall_garden_rooms_g.thickness)
    for door, outside_face_x, local_jamb_x, name in (
        (pokoj1_door, BWT, 0., "Pokoj 1 door opening to east outside wall"),
        (pokoj2_door, HOUSE_WIDTH-BWT, ROOM_DOOR_OPENING_WIDTH,
         "Pokoj 2 door opening to west outside wall"),
    ):
        opening = door.FillsVoids[0].RelatingOpeningElement
        placement = ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)
        jamb_x = float((placement @ np.array((local_jamb_x, 0., 0., 1.)))[0])
        x0, x1 = sorted((outside_face_x, jamb_x))
        drawing1.add_dimension(
            (x0, garden_door_wall_y), (x1, garden_door_wall_y), offset=.4, name=name,
        )
    drawing1.add_opening_dimension(
        pokoj3_door, offset=1.0, finished_floor_height=GROUND_FLOOR_THICKNESS,
        highlight=True,
    )
    drawing1.add_opening_dimension(
        bathroom_door, offset=1.05, finished_floor_height=GROUND_FLOOR_THICKNESS,
    )
    drawing1.add_opening_dimension(
        bathroom_left_opening,
        offset=wall_third_room_g.body_offset+wall_third_room_g.thickness/2,
        finished_floor_height=GROUND_FLOOR_THICKNESS,
        name="Ground Pokoj 3 to hallway opening",
    )
    drawing1.add_opening_dimension(
        stairway_opening,
        offset=wall_stairway_g.body_offset+wall_stairway_g.thickness/2,
        finished_floor_height=GROUND_FLOOR_THICKNESS,
        name="Ground hallway to stairway opening",
    )
    for window, offset in (
        (window_pokoj1, -0.65), (window_pokoj2, -0.65),
        (window_pokoj3, -1.0), (window_koupelna, -1.0),
    ):
        drawing1.add_opening_dimension(
            window, offset=offset, finished_floor_height=GROUND_FLOOR_THICKNESS,
        )
    drawing1.add_entrance_arrow(
        (HOUSE_WIDTH+0.5, entrance_opening_street_y+ENTRANCE_OPENING_WIDTH/2),
        rotation=180,
        size=0.35,
    )

	# delka domu (bez izolace)
    drawing1.add_dimension(start=(0, 0), end=(HOUSE_WIDTH, 0), offset=-1.75)
	# hloubka domu (bez izolace)
    drawing1.add_dimension(start=(0, 0), end=(0, HOUSE_DEPTH), offset=0.7)
    add_finished_plan_dimensions(
        drawing1, (0, 0, HOUSE_WIDTH, HOUSE_DEPTH), FACADE_INSULATION_THICKNESS,
    )
	# hloubka mistnosti do zahrady
    drawing1.add_dimension(
        start=(BWT+0.5, GARDEN_ROOMS_WALL_Y+GARDEN_ROOMS_WALL_THICKNESS),
        end=(BWT+0.5, HOUSE_DEPTH-BACK_WALL_THICKNESS),
    )
	# delka leva zahradni mistnost
    drawing1.add_dimension(
        start=(BWT, HOUSE_DEPTH-BACK_WALL_THICKNESS-0.95),
        end=(HOUSE_WIDTH/2-GARDEN_PARTITION_THICKNESS/2, HOUSE_DEPTH-BACK_WALL_THICKNESS-0.95),
        name="Pokoj 1 clear width",
    )
	# delka prava zahradni mistnost
    drawing1.add_dimension(
        start=(HOUSE_WIDTH/2+GARDEN_PARTITION_THICKNESS/2, HOUSE_DEPTH-BACK_WALL_THICKNESS-0.95),
        end=(HOUSE_WIDTH-BWT, HOUSE_DEPTH-BACK_WALL_THICKNESS-0.95),
        name="Pokoj 2 clear width",
    )
	# delka tretiho pokoje
    drawing1.add_dimension(
        start=(BWT, BWT+1.0), end=(THIRD_ROOM_WALL_X-MID_WALL_THICKNESS, BWT+1.0),
        name="Pokoj 3 clear width",
    )
    # Resolve jambs from the actual openings, including the reversed back wall.
    room_window_x_bounds = {}
    for window in (window_pokoj1, window_pokoj2, window_pokoj3, window_koupelna):
        opening = window.FillsVoids[0].RelatingOpeningElement
        placement = ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)
        room_window_x_bounds[window] = sorted(
            float((placement @ np.array((x, 0., 0., 1.)))[0])
            for x in (0., window.OverallWidth)
        )
    garden_left_x0, garden_left_x1 = room_window_x_bounds[window_pokoj1]
    garden_right_x0, garden_right_x1 = room_window_x_bounds[window_pokoj2]
    garden_opening_wall_y = HOUSE_DEPTH-BACK_WALL_THICKNESS
    for x0, x1, name in (
        (BWT, garden_left_x0, "Pokoj 1 window to east wall"),
        (garden_left_x1, garden_right_x0, "Garden window opening gap"),
        (garden_right_x1, HOUSE_WIDTH-BWT, "Pokoj 2 window to west wall"),
    ):
        # The centred gap label crosses the partition hatch.
        drawing1.add_dimension(
            (x0, garden_opening_wall_y), (x1, garden_opening_wall_y), offset=-0.4, name=name,
            highlight=name == "Garden window opening gap",
        )
    room3_window_x0, room3_window_x1 = room_window_x_bounds[window_pokoj3]
    room3_opening_wall_y = FRONT_WALL_THICKNESS
    for x0, x1, name in (
        (BWT, room3_window_x0, "Pokoj 3 window to east wall"),
        (room3_window_x1, THIRD_ROOM_WALL_X-MID_WALL_THICKNESS, "Pokoj 3 window to middle wall"),
    ):
        drawing1.add_dimension(
            (x0, room3_opening_wall_y), (x1, room3_opening_wall_y), offset=0.4, name=name,
        )
    bathroom_window_x0, bathroom_window_x1 = room_window_x_bounds[window_koupelna]
    for x0, x1, name in (
        (BATHROOM_LEFT_X, bathroom_window_x0, "Bathroom window to room 3 wall"),
        (bathroom_window_x1, BATHROOM_RIGHT_X, "Bathroom window to stairway wall"),
    ):
        # Show these as window clearances outside the facade, clear of the shower.
        drawing1.add_dimension(
            (x0, FRONT_WALL_THICKNESS), (x1, FRONT_WALL_THICKNESS), offset=-0.7, name=name,
            highlight=True,
        )
    # Clear width and depth of Pokoj 3's narrowed garden-side end.
    drawing1.add_dimension(
        start=(BWT, THIRD_ROOM_STEP_Y+0.1),
        end=(THIRD_ROOM_NARROW_WALL_X-DRY_WALL_WIDTH, THIRD_ROOM_STEP_Y+0.1),
    )
    drawing1.add_dimension(
        start=(THIRD_ROOM_NARROW_WALL_X-DRY_WALL_WIDTH, THIRD_ROOM_STEP_Y),
        end=(THIRD_ROOM_NARROW_WALL_X-DRY_WALL_WIDTH, GARDEN_ROOMS_WALL_Y),
        offset=1.5, name="Pokoj 3 narrow section depth",
        highlight=True,
    )
    # hloubka tretiho pokoje
    drawing1.add_dimension(
        start=(BWT+0.5, FRONT_WALL_THICKNESS), end=(BWT+0.5, GARDEN_ROOMS_WALL_Y),
    )
    drawing1.add_dimension(
        start=(GROUND_STAIR_LEFT_X, 2.0),
        end=(STAIR_RIGHT_X, 2.0),
        name="Stairway clear width",
		offset=1.5
    )
    drawing1.add_dimension(
        start=(BATHROOM_LEFT_X+0.3, FRONT_WALL_THICKNESS),
        end=(BATHROOM_LEFT_X+0.3, BATHROOM_PARTITION_Y),
        name="Bathroom clear depth",
    )
    drawing1.add_dimension(
        start=(BATHROOM_LEFT_X+1.7, GARDEN_ROOMS_WALL_Y),
        end=(BATHROOM_LEFT_X+1.7, BATHROOM_PARTITION_Y+DRY_WALL_WIDTH),
        name="Hallway clear depth",
    )
    tank_x, tank_y = sewer_fixture_center(bathroom_water_heater)
    drawing1.add_dimension(
        (BATHROOM_LEFT_X, tank_y), (tank_x-DHW_TANK_SIZE[0]/2, tank_y),
        offset=1.09, highlight=True, name="Hallway passage beside hot-water tank",
    )
    drawing1.add_dimension(
        (HALLWAY_HYDROBOX_WALL_LEFT_X-.10, BATHROOM_PARTITION_Y+DRY_WALL_WIDTH),
        (HALLWAY_HYDROBOX_WALL_LEFT_X-.10, HALLWAY_HYDROBOX_WALL_STREET_Y),
        highlight=True, name="Hot-water tank pocket clear depth",
    )
    if SHOW_HALLWAY_HYDROBOX_SERVICE_SPACE:
        service_color = "#b36b00"
        drawing1.add_poly_line(
            hydrobox_plan_outline(front_clearance=.50, side_clearance=.15),
            style="dashed", color=service_color, name="Hydrobox service space planning envelope",
        )
        drawing1.add_text(
            hydrobox_plan_point(-HYDROBOX_SIZE[0]/2-.25, 0.), "Servis",
            color=service_color, font_size=1.4, alignment="center", name="Hydrobox service space planning label",
        )
    drawing1.add_dimension(
        start=(BATHROOM_LEFT_X, FRONT_WALL_THICKNESS+.70),
        end=(BATHROOM_RIGHT_X, FRONT_WALL_THICKNESS+.70),
        name="Bathroom clear width", highlight=True,
    )

    drawing1.add_chimney_annotation(chimney)
    drawing1.add_dimension(
        start=(chimney.center[0]+chimney.width/2, chimney.center[1]),
        end=(BATHROOM_RIGHT_X, chimney.center[1]),
        name="Ground chimney clearance to stairway wall",
    )
    room3_opening_placement = ifcopenshell.util.placement.get_local_placement(
        bathroom_left_opening.ObjectPlacement,
    )
    room3_opening_street_y = float(room3_opening_placement[1, 3])
    drawing1.add_dimension(
        start=(chimney.center[0]-chimney.width/2, chimney.center[1]-chimney.depth/2),
        end=(chimney.center[0]-chimney.width/2, room3_opening_street_y),
        offset=0.3, name="Ground chimney walking clearance to Pokoj 3 wall opening",
    )
    if SHOW_PURLIN_SUPPORT_PLANNING_MARKERS:
        add_purlin_support_planning_markers(drawing1)
    if SHOW_STOVE_PLANNING_MARKER:
        # Project the upstairs stove for planning, following its actual rotation.
        stove_placement = ifcopenshell.util.placement.get_local_placement(kamna.ObjectPlacement)
        stove_corners = [
            tuple((stove_placement @ np.array((x, y, 0., 1.)))[:2])
            for x, y in ((-STOVE_SIZE[0]/2, -STOVE_SIZE[1]/2),
                         (STOVE_SIZE[0]/2, -STOVE_SIZE[1]/2),
                         (STOVE_SIZE[0]/2, STOVE_SIZE[1]/2),
                         (-STOVE_SIZE[0]/2, STOVE_SIZE[1]/2))
        ]
        drawing1.add_poly_line(
            (*stove_corners, stove_corners[0]), color="#2e7d32",
            name="Upper-floor stove planning footprint",
        )
        drawing1.add_text(
            tuple(stove_placement[:2, 3]), "Kamna", font_size=1.7, color="#2e7d32",
            name="Upper-floor stove planning label",
        )
    add_house_cut_symbols(drawing1)
    # Keep the legends on A4 at 1:100.
    drawing1.render(WORK_DIR / "ground.svg", pdf=PDF_GROUND, margin=6)

if "ceiling" in sys.argv:
    drawing1 = house.add_drawing(
        "ceiling", x=HOUSE_WIDTH/2, y=HOUSE_DEPTH/2,
        z=ceiling_storey.elevation+CEILING_THICKNESS+0.1,
        radius=7, storeys=[], right_panel_width=60,
        door_annotations=False, automatic_plan_annotations=False,
    )
    drawing1.add_symbol_legend([
        ("purlin_post", "Uložení sloupku krovu"),
    ])
    drawing1.add_wall_outlines(
        ground_load_bearing_walls, style="solid", color="black",
        name="Ground-floor ceiling load-bearing wall outlines",
    )
    # Deliberate copy of the basement diagram: this level will be edited independently.
    for slab, wall_bounds in zip(ceiling_slabs, ceiling_wall_bounds):
        for index, (start, end) in enumerate(slab.beam_centerlines, 1):
            axis = drawing1.add_line(
                start, end, style="dash-dot", color="red", line_width=0.08,
                name=f"{slab.Name} Beam {index} Centreline",
            )
            appearance = ifcopenshell.util.element.get_pset(axis, "EPset_Annotation")
            ifcopenshell.api.pset.edit_pset(
                drawing1.house.model, pset=drawing1.house.model.by_id(appearance["id"]),
                properties={"Classes": appearance["Classes"]+" ceiling-beam-axis"},
            )
            if slab == ceiling_pokoj1 and index == 1:
                drawing1.add_line_legend([(axis, "Nosník MIAKO")])
        add_ceiling_beam_spacing_dimensions(
            drawing1, slab, side=("garden" if slab in ceiling_garden_rooms
                                 else "center" if slab == ceiling_bathroom
                                 else "right" if slab == ceiling_stairway else "left"),
        )
        # Room wall-offset dimensions still reference the inner wall faces.
        midpoints = tuple(np.mean(centreline, axis=0) for centreline in slab.beam_centerlines)

        # Put each garden-room ceiling bearing chain outside its exterior side wall.
        garden_slab = slab in ceiling_garden_rooms
        bearing_row = -1 if slab == ceiling_pokoj2 else 0
        bearing_offset = (0.85 if slab == ceiling_pokoj1 else -0.85 if garden_slab else -0.65
                          if slab in (ceiling_bathroom, ceiling_bathroom_front) else -0.3)
        start, end = (np.asarray(point) for point in slab.beam_centerlines[bearing_row])
        along = (end-start)/slab.length
        # Measure against the real wall faces at this level, not the cloned insert offsets.
        span_axis = int(np.argmax(np.abs(along)))
        start_wall, end_wall = start.copy(), end.copy()
        start_wall[span_axis], end_wall[span_axis] = wall_bounds[span_axis], wall_bounds[span_axis+2]
        drawing1.add_dimension(
            start=tuple(start), end=tuple(start_wall), offset=bearing_offset,
            name=f"{slab.Name} Start Bearing",
        )
        drawing1.add_dimension(
            start=tuple(end_wall), end=tuple(end), offset=bearing_offset,
            name=f"{slab.Name} End Bearing",
        )

        # Keep room wall offsets clear of the chimney and small end spacings.
        across_axis = int(np.argmax(np.abs(slab.direction)))
        near_face, far_face = wall_bounds[across_axis], wall_bounds[across_axis+2]
        if slab.direction[across_axis] < 0:
            near_face, far_face = far_face, near_face
        wall_reference_shift = along*min(0.75 if slab == ceiling_pokoj2 else 0.4, slab.length/4)
        first_beam, last_beam = midpoints[0]+wall_reference_shift, midpoints[-1]+wall_reference_shift
        first_wall, last_wall = first_beam.copy(), last_beam.copy()
        first_wall[across_axis], last_wall[across_axis] = near_face, far_face
        for dimension_start, dimension_end, label in (
            (first_wall, first_beam, "First Beam to Wall"),
            (last_beam, last_wall, "Last Beam to Wall"),
        ):
            distance = np.linalg.norm(dimension_end-dimension_start)
            if distance < 1e-9:
                drawing1.add_text(
                    tuple(dimension_start), "0", font_size=2,
                    name=f"{slab.Name} {label}",
                )
                continue
            drawing1.add_dimension(
                start=tuple(dimension_start), end=tuple(dimension_end),
                name=f"{slab.Name} {label}",
            )
    add_purlin_support_girder_plan(drawing1)
    add_ground_ceiling_heb_clearances(drawing1)
    add_stairway_edge_heb_plan(
        drawing1, ceiling_stairway_edge_heb,
        front_wall_y=ground_front_wall_inner_y, dimension_x=stairway_ceiling_stairway_face_x+.25,
    )
    drawing1.add_miako_beam_schedule(ceiling_schedule_rows)
    add_ground_room_annotations(drawing1, include_legend=False)
    drawing1.add_chimney_annotation(chimney)
    add_purlin_support_planning_markers(drawing1)
    drawing1.render(WORK_DIR / "ceiling.svg", pdf=PDF_CEILING)

if "ceiling2" in sys.argv:
    drawing1 = house.add_drawing(
        "ceiling2", x=HOUSE_WIDTH/2, y=HOUSE_DEPTH/2,
        z=ceiling_storey.elevation+0.1,
        radius=7, storeys=[ceiling_storey], right_panel_width=60,
        door_annotations=False, automatic_plan_annotations=False,
        section_outline_width=SECTION_OUTLINE_WIDTH,
    )
    # Include only supporting walls as context, without furniture or floor finishes.
    for wall in ground_load_bearing_walls:
        drawing1.include_element(wall)
    add_facade_insulation(drawing1)
    drawing1.add_material_legend([
        ("rockwool-wave", f"Fasádní izolace"),
        ("reinforced-concrete", "Železobetonový věnec a dobetonávka"),
        ("purlin-support-footprint", "Uložení sloupku krovu"),
    ])
    for slab in ceiling_slabs:
        add_ceiling_beam_spacing_dimensions(
            drawing1, slab, side=("garden" if slab in ceiling_garden_rooms
                                 else "center" if slab == ceiling_bathroom
                                 else "right" if slab == ceiling_stairway else "left"),
        )
    add_stairway_ceiling_bearing_dimensions(drawing1)
    add_stairway_edge_heb_plan(
        drawing1, ceiling_stairway_edge_heb,
        front_wall_y=ground_front_wall_inner_y, dimension_x=stairway_ceiling_stairway_face_x+.25,
    )
    add_purlin_support_girder_plan(drawing1)
    add_ground_ceiling_heb_clearances(drawing1)
    drawing1.add_dimension(
        start=tuple(ceiling_plan_min),
        end=(float(ceiling_plan_max[0]), float(ceiling_plan_min[1])), offset=-1.0,
    )
    drawing1.add_dimension(
        start=tuple(ceiling_plan_min),
        end=(float(ceiling_plan_min[0]), float(ceiling_plan_max[1])), offset=1.2,
    )
    for slab in ceiling_garden_rooms:
        exterior_row = 0 if slab == ceiling_pokoj1 else -1
        start, end = slab.beam_centerlines[exterior_row]
        drawing1.add_dimension(
            start=start, end=end, offset=.65 if slab == ceiling_pokoj1 else -.65,
            name=f"{slab.Name} Beam length",
        )
        drawing1.add_dimension(
            start=slab.end,
            end=tuple(np.asarray(slab.end)+slab.width*np.asarray(slab.direction)),
            offset=.45, name=f"{slab.Name} Ceiling width",
        )
    for slab, left_face, right_face in (
        (ceiling_room3, room3_ceiling_east_face_x, room3_ceiling_middle_face_x),
        (ceiling_bathroom, bathroom_ceiling_middle_face_x, bathroom_ceiling_stairway_face_x),
    ):
        street_edge_y = min(point[1] for point in slab.footprint)
        drawing1.add_dimension(
            start=(slab.start[0], street_edge_y), end=(slab.end[0], street_edge_y),
            offset=-1.0, name=f"{slab.Name} Beam length",
        )
        start, end = slab.beam_centerlines[0]
        bearing_offset = 0.65 if slab == ceiling_bathroom else 0.35
        drawing1.add_dimension(
            start, (left_face, start[1]), offset=bearing_offset,
            name=f"{slab.Name} Start bearing",
        )
        drawing1.add_dimension(
            (right_face, end[1]), end, offset=bearing_offset,
            name=f"{slab.Name} End bearing",
        )
    ceiling_stairway_street_y = min(point[1] for point in ceiling_stairway.footprint)
    drawing1.add_dimension(
        start=(ceiling_stairway.start[0], ceiling_stairway_street_y),
        end=(ceiling_stairway.end[0], ceiling_stairway_street_y),
        offset=-0.35,
    )
    if abs(ceiling_stair_opening_end_y-ceiling_stairway_heb_front_y) > 1e-9:
        ceiling_stair_opening_dimension_x = (ceiling_wall_bounds[-1][0]+ceiling_wall_bounds[-1][2])/2
        drawing1.add_dimension(
            start=(ceiling_stair_opening_dimension_x, ground_front_wall_inner_y),
            end=(ceiling_stair_opening_dimension_x, ceiling_stair_opening_end_y),
            name="Ground stairwell clear ceiling opening",
        )
    drawing1.add_miako_beam_schedule(ceiling_schedule_rows)
    drawing1.add_notes([
        (f"Pokoje 1 a 2: dva samostatné stropy, každý {len(ceiling_pokoj1.beams)} nosníků "
         f"{ceiling_pokoj1.length*1000:g} mm ve směru Y a {ceiling_pokoj1.structure.count('wide')} širokých řad."),
        (f"Šířka každé skladby {ceiling_pokoj1.width*1000:g} mm, vystředěno nad místností; "
         "mezery 5 mm. Mezi skladbami věnec nad střední nosnou stěnou."),
        (f"Uložení na příčné / zahradní stěně: {ceiling_pokoj1.block_start_offset*1000:g} / "
         f"{ceiling_pokoj1.block_end_offset*1000:g} mm."),
        f"0.03: nosníky {ROOM3_CEILING_BEAM_LENGTH*1000:.0f} mm; uložení obvod {ROOM3_CEILING_EAST_BEARING*1000:.0f} mm / střed {ROOM3_CEILING_MIDDLE_BEARING*1000:.0f} mm.",
        f"0.05: nosníky {BATHROOM_CEILING_BEAM_LENGTH*1000:.0f} mm; uložení {BATHROOM_CEILING_BEARING*1000:.0f} mm na obou koncích.",
        "Uložení nosníků je nutné upravit podle stěn v 1.NP.",
        f"Pod sloupky vaznic: HEB{PURLIN_SUPPORT_GIRDER_HEB} s betonovou výplní mezi pásnicemi pro R30; uložení {PURLIN_SUPPORT_GIRDER_BEARING*1000:.0f} mm na všech stěnách.",
        f"Otvor schodiště: {(ceiling_stair_opening_end_y-FRONT_WALL_THICKNESS)*1000:.0f} mm od vnitřního líce uliční stěny.",
        f"Schodiště: HEB{STAIRWAY_EDGE_HEB} s uložením {STAIRWAY_HEB_BEARING*1000:.0f} mm.",
        f"0.03: dvě samostatné skladby, odstup od HEB {ROOM3_CEILING_HEB_CLEARANCE*1000:g} mm na obou stranách.",
        f"0.04: odstup MIAKO od HEB {STAIRWAY_CEILING_HEB_CLEARANCE*1000:g} mm; uliční strana zůstává otvorem schodiště.",
        f"0.05: nosníky po obou stranách komínu, odstup {CHIMNEY_CEILING_INFILL_CLEARANCE*1000:g} mm; první široká řada vyříznuta kolem komínu. Bez betonové výplně.",
        (f"0.05: mezera k HEB zahradní / uliční část {(min(y for x,y in ceiling_bathroom.footprint)-ceiling_purlin_heb_garden_y)*1000:g} / "
         f"{(ceiling_front_girder_edge_y-max(y for x,y in ceiling_bathroom_front.footprint))*1000:g} mm."),
    ])
    drawing1.add_chimney_annotation(chimney)
    add_purlin_support_planning_markers(drawing1)
    add_house_cut_symbols(drawing1)
    drawing1.render(WORK_DIR / "ceiling2.svg", pdf=PDF_CEILING2)

if "basement_ceiling" in sys.argv:
    drawing1 = house.add_drawing(
        "basement_ceiling", x=HOUSE_WIDTH/2, y=HOUSE_DEPTH/2,
        # Keep diagram linework below the camera.
        z=0.1, radius=7, storeys=[], right_panel_width=60,
        door_annotations=False, automatic_plan_annotations=False,
    )
    drawing1.add_wall_outlines(
        [wall for wall in basement_walls
         if ifcopenshell.util.element.get_pset(wall, "Pset_WallCommon", "LoadBearing")],
        style="solid", color="black",
        name="Basement ceiling load-bearing wall outlines",
    )
    for identifier, slabs in basement_ceilings_by_room.items():
        for slab in slabs:
            wall_bounds = list(basement_rooms_by_id[identifier].bounds)
            dimension_offset = 0.0
            if slab == basement_ceiling_s05:
                dimension_offset = 0.2
            axis = add_ceiling_beam_plan(
                drawing1, slab, wall_bounds=wall_bounds,
                bearing_offset=(0.3 if identifier == "S.02" else
                                -0.65 if identifier == "S.04" else -0.3),
				dimension_offset=dimension_offset,
            )
            if slab == basement_ceiling_s01:
                drawing1.add_line_legend([(axis, "Nosník MIAKO")])
    add_stairway_edge_heb_plan(
        drawing1, basement_s05_edge_heb, front_wall_y=basement_s05_y0, dimension_x=basement_s05_x0+.25,
    )
    add_basement_s05_section_spacing(drawing1)
    drawing1.add_miako_beam_schedule(basement_ceiling_schedule_rows)
    for room in basement_rooms:
        region = room["region"]
        position = region.representative_point().coords[0]
        # Leave the beam-spacing dimension chains at midspan clear.
        if room["identifier"] in ("S.03", "S.04", "S.05"):
            position = (position[0]-0.5, position[1])
        else:
            position = (position[0]-0.95, position[1]-0.5)
        drawing1.add_room_annotation(
            position, identifier=room["identifier"], description=room["name"], area=region.area,
        )
    drawing1.add_chimney_annotation(chimney)
    drawing1.render(WORK_DIR / "basement_ceiling.svg", pdf=PDF_BASEMENT_CEILING)

if "basement_ceiling2" in sys.argv:
    drawing1 = house.add_drawing(
        "basement_ceiling2", x=HOUSE_WIDTH/2, y=HOUSE_DEPTH/2,
        z=basement_ceiling_storey.elevation+0.1,
        radius=7, storeys=[basement_ceiling_storey], right_panel_width=60,
        door_annotations=False, automatic_plan_annotations=False,
        section_outline_width=SECTION_OUTLINE_WIDTH,
    )
    for finish in basement_ceiling_finishes:
        drawing1.exclude_element(finish)
    # Include only supporting walls as context, without furniture or floor finishes.
    for wall in basement_walls:
        drawing1.include_element(wall)
    add_perimeter_insulation(drawing1)
    drawing1.add_material_legend([
        ("ztracene-bedneni", f"Ztracené bednění {BASEMENT_WALL_THICKNESS*1000:.0f} mm"),
        ("reinforced-concrete", "Železobetonový věnec a dobetonávka"),
        ("perimeter-polystyrene", f"Perimetrická izolace {EXTERIOR_XPS_INSULATION_THICKNESS*1000:.0f} mm"),
    ])
    drawing1.add_miako_beam_dimensions(basement_ceiling_s01, side="start", offset=0.7)
    drawing1.add_miako_beam_dimensions(basement_ceiling_s02, side="end", offset=0.7)
    drawing1.add_miako_beam_dimensions(basement_ceiling_s03, side="start", offset=0.7)
    drawing1.add_miako_beam_dimensions(basement_ceiling_s04, side="end", offset=0.45)
    drawing1.add_miako_beam_dimensions(basement_ceiling_s05, side="end", offset=0.65)
    add_stairway_edge_heb_plan(
        drawing1, basement_s05_edge_heb, front_wall_y=basement_s05_y0, dimension_x=basement_s05_x0+.25,
    )
    add_basement_s05_section_spacing(drawing1)
    drawing1.add_dimension(
        start=tuple(basement_plan_min),
        end=(float(basement_plan_max[0]), float(basement_plan_min[1])), offset=-1.0,
    )
    drawing1.add_dimension(
        start=tuple(basement_plan_min),
        end=(float(basement_plan_min[0]), float(basement_plan_max[1])), offset=1.2,
    )
    for slab in (basement_ceiling_s01, basement_ceiling_s02):
        across = np.asarray(slab.direction)*slab.width
        drawing1.add_dimension(
            start=tuple(np.asarray(slab.start)+across),
            end=tuple(np.asarray(slab.end)+across), offset=0.65,
        )
        width_start = slab.start if slab == basement_ceiling_s01 else slab.end
        drawing1.add_dimension(
            start=width_start, end=tuple(np.asarray(width_start)+across),
            offset=1.15 if slab == basement_ceiling_s01 else -1.15,
        )
    for slab in (basement_ceiling_s03, basement_ceiling_s04):
        street_edge_y = min(point[1] for point in slab.footprint)
        drawing1.add_dimension(
            start=(slab.start[0], street_edge_y), end=(slab.end[0], street_edge_y), offset=-0.75,
        )
    basement_s05_ceiling_street_y = min(
        point[1] for slab in basement_ceilings_by_room["S.05"] for point in slab.footprint
    )
    drawing1.add_dimension(
        start=(basement_ceiling_s05.start[0], basement_s05_ceiling_street_y),
        end=(basement_ceiling_s05.end[0], basement_s05_ceiling_street_y),
        offset=-0.35,
    )
    if (basement_stair_opening_length > 1e-9
            and abs(basement_stair_opening_end_y-basement_s05_heb_front_y) > 1e-9):
        # The HEB edge dimension already gives the opening when it is nearer.
        basement_stair_opening_dimension_x = (basement_s05_x0+basement_s05_x1)/2
        drawing1.add_dimension(
            start=(basement_stair_opening_dimension_x, basement_s05_y0),
            end=(basement_stair_opening_dimension_x, basement_stair_opening_end_y),
            name="S.05 clear ceiling opening from inside street wall",
        )
    drawing1.add_miako_beam_schedule(basement_ceiling_schedule_rows)
    drawing1.add_notes([
        "Uložení nosníků dle kót; délky po 250 mm.",
        (f"S.01/S.02: {len(basement_ceiling_s01.beams)} nosníků {basement_ceiling_s01.length*1000:g} mm ve směru X, "
         f"{basement_ceiling_s01.structure.count('wide')} široké a {basement_ceiling_s01.structure.count('narrow')} úzké řady, "
         "mezery 5 mm, vystředěno nad místnostmi."),
        f"S.03: samostatná vystředěná skladba; uložení {BASEMENT_S03_BEARING*1000:g} mm na obou stranách. Úzké řady za krajními širokými řadami.",
        (f"S.05: zahradní skladba jako nad schodištěm 1.NP, odstup od HEB {BASEMENT_S05_HEB_CLEARANCE*1000:g} mm. "
         "Uliční strana zůstává otvorem schodiště."),
        (f"Otvor nad S.05: {basement_stair_opening_length*1000:.0f} mm od vnitřního líce uliční stěny."
         if basement_stair_opening_length > 1e-9
         else "S.05: uliční část dosahuje k čelní stěně; u stěny není volný otvor."),
        f"S.05: {len(basement_ceiling_s05.beams)} nosníky, {basement_ceiling_s05.structure.count('wide')} široká a {basement_ceiling_s05.structure.count('narrow')} úzké řady.",
        f"S.05 HEB{STAIRWAY_EDGE_HEB}: přední hrana {BASEMENT_S05_HEB_FRONT_WALL_DISTANCE*1000:.0f} mm od líce uliční stěny 1.NP, {(basement_s05_heb_front_y-basement_s05_y0)*1000:.0f} mm v suterénu; uložení {(basement_s05_x0-basement_s05_edge_heb.start[0])*1000:.0f}/{(basement_s05_edge_heb.end[0]-basement_s05_x1)*1000:.0f} mm.",
        "Styk protilehlých nosníků na společných stěnách zatím není řešen.",
        (f"S.04: první nosník na zahradní straně komínu, odstup {CHIMNEY_CEILING_INFILL_CLEARANCE*1000:g} mm; "
         f"{len(basement_ceiling_s04.beams)} nosníků, {basement_ceiling_s04.structure.count('wide')} širokých řad až k uliční stěně. "
         "První řada vložek vyříznuta kolem komínu. Bez betonové výplně u komínu."),
    ])
    drawing1.add_chimney_annotation(chimney)
    add_house_cut_symbols(drawing1)
    drawing1.render(WORK_DIR / "basement_ceiling2.svg", pdf=PDF_BASEMENT_CEILING2)

if "upper" in sys.argv:
    drawing1 = house.add_drawing(
        "upper",
        x=HOUSE_WIDTH/2,
        y=HOUSE_DEPTH/2,
        z=UPPER_FLOOR_START+1.021,
        radius=6.5,
        storeys=[upper],
        door_annotations=False,
        right_panel_width=70,
        right_panel_text_scale=50/90,
        section_outline_width=SECTION_OUTLINE_WIDTH,
    )
    drawing1.add_material_legend([
        ("vpc-240-10-18-solid", f"Nosná zeď - {UPPER_EXTERIOR_WALL_MATERIAL}"),
        ("ytong-klasik", f"Nosná zeď - {GARDEN_ROOMS_WALL_MATERIAL}"),
        *[("ytong-klasik", f"Nosná zeď - Porfix P2-440 PDK {MID_WALL_THICKNESS*1000:g} mm")
          for _ in (0,) if MID_WALL_THICKNESS != GARDEN_ROOMS_WALL_THICKNESS],
        ("drywall-diagonal1", f"Sádrokartonová příčka {DRY_WALL_WIDTH*1000:.0f} mm"),
        ("rockwool-wave", f"Fasádní izolace"),
    ])
    drawing1.add_symbol_legend([
        ("timber_post_section",
         f"Dřevěný sloupek pod vaznicí\n{PURLIN_SUPPORT_SIZE[0]*1000:g} × {PURLIN_SUPPORT_SIZE[1]*1000:g} mm"),
    ], title="LEGENDA PRVKŮ")
    add_facade_insulation(drawing1, upper_exterior_walls)
    # These continuous coverings are hosted downstairs but span both floors.
    for facade in wall_facades:
        drawing1.include_element(facade)
    drawing1.add_chimney_annotation(chimney)
    drawing1.add_door_annotation(living_room_door)
    # Use the standard label position inside the swing symbol.
    drawing1.add_door_annotation(upper_toilet_door)
    drawing1.add_dimension(
        start=(upper_technical_left_x, STAIR_UPPER_END_Y),
        end=(upper_technical_right_x, STAIR_UPPER_END_Y),
        offset=0.1,
        name="Toilet clear width between vertical walls",
    )
    technical_purlin_index = max(range(len(PURLIN_X_POSITIONS)), key=lambda i: PURLIN_X_POSITIONS[i])
    technical_post_x = PURLIN_X_POSITIONS[technical_purlin_index]
    technical_post_y = min(PURLIN_SUPPORT_Y_POSITIONS[technical_purlin_index])
    drawing1.add_dimension(
        start=(upper_technical_left_x, technical_post_y),
        end=(technical_post_x-PURLIN_SUPPORT_SIZE[0]/2, technical_post_y),
        offset=-0.5,
        name="Front west purlin post clearance to living room wall",
    )
    drawing1.add_dimension(
        start=(technical_post_x+PURLIN_SUPPORT_SIZE[0]/2, technical_post_y),
        end=(upper_technical_right_x, technical_post_y),
        offset=-0.5,
        name="Front west purlin post clearance to stairway wall",
    )
    hallway_dimension_x = upper_stairs.end[0]+ROOM_DOOR_OPENING_WIDTH/2+0.1
    drawing1.add_dimension(
        start=(STAIR_LEFT_X, upper_stairs.end[1]),
        end=(STAIR_LEFT_X, upper_toilet_end_back_y),
        offset=-0.40,
        name="Bathroom end wall clearance from stair exit",
    )
    drawing1.add_dimension(
        start=(STAIR_LEFT_X, upper_technical_cross_back_y),
        end=(STAIR_LEFT_X, upper_toilet_end_front_y),
        offset=0.8,
        name="Upper toilet clear depth",
    )
    drawing1.add_dimension(
        start=(STAIR_LEFT_X, upper_toilet_end_back_y),
        end=(STAIR_LEFT_X, living_room_right_wall_front_y),
        offset=0.10,
        name="Bathroom garden wall clearance to VPC wall",
    )
    drawing1.add_dimension(
        start=(hallway_dimension_x, upper_stairs.end[1]),
        end=(hallway_dimension_x, living_room_right_wall_front_y),
        name="Living room wall clearance from stairs",
    )
    living_room_return_dimension_x = living_room_wall_x-DRY_WALL_WIDTH/2
    drawing1.add_dimension(
        start=(living_room_return_dimension_x, living_room_return_back_y),
        end=(living_room_return_dimension_x, living_room_right_wall_front_y),
        name="Living room drywall return clearance to VPC wall",
    )
    for room in upper_room_floors:
        position = Polygon(room.outline).representative_point().coords[0]
        if room == living_room:
            position = (3.5, 7)
        elif room == upper_hallway:
            position = (STAIR_LEFT_X+0.5,
                        (upper_toilet_end_back_y+LIVING_ROOM_WALL_FRONT_Y)/2)
        elif room == upper_toilet_room:
            position = ((upper_technical_left_x+upper_technical_right_x)/2,
                        (upper_toilet_center[1]-0.1))
        drawing1.add_room_annotation(
            position, identifier=room.room_id, description=room.Name,
            area=living_room_outline.area if room == living_room else room.area,
            window_area=window_area(*upper_room_windows[room.room_id]),
        )
    drawing1.add_room_legend()
    # Keep numbers consistent with equal-width openings on the ground floor.
    drawing1.add_lintel(living_room_door, 2, position="after", direction="in")
    drawing1.add_lintel(living_room_opening, 6, direction="in")
    drawing1.add_lintel(window_living_room_front, 4)
    for index, window in enumerate(windows_living_room_back):
        drawing1.add_lintel(window, 4, position="before" if index == 0 else "after")
    drawing1.add_lintel_legend()
    drawing1.add_opening_dimension(
        living_room_door, offset=1.15, finished_floor_height=UPPER_FLOOR_THICKNESS,
    )
    drawing1.add_opening_dimension(
        living_room_opening, offset=0.0, finished_floor_height=UPPER_FLOOR_THICKNESS,
    )
    drawing1.add_dimension(
        start=(BWT, living_room_back_face_y),
        end=(BWT+LIVING_ROOM_OPENING_EAST_CLEARANCE, living_room_back_face_y), offset=1.0,
        name="Living-room wide opening clearance from east wall",
    )
    drawing1.add_dimension(
        start=(LIVING_ROOM_OPENING_END_X, living_room_back_face_y),
        end=(living_room_door_opening_x, living_room_back_face_y), offset=1.0,
        name="VPC wall segment between living-room openings",
    )
    drawing1.add_dimension(
        start=(living_room_door_opening_x+ROOM_DOOR_OPENING_WIDTH, living_room_back_face_y),
        end=(HOUSE_WIDTH-BWT, living_room_back_face_y), offset=1.0,
        name="Living-room door opening clearance from west wall",
    )
    for window, offset in (
        (window_living_room_front, -1.3),
        *((window, -0.65) for window in windows_living_room_back),
    ):
        drawing1.add_opening_dimension(
            window, offset=offset, finished_floor_height=UPPER_FLOOR_THICKNESS,
        )
    drawing1.include_element(stair_railing)
    drawing1.include_element(lower_stair_railing)
    drawing1.include_element(stair_landing_gap_railing)
    drawing1.add_stair_annotation(lower_stairs)
    drawing1.add_stair_annotation(upper_stairs)
    drawing1.add_stair_landing_annotation(middle_stair_landing)
    add_stairway_plan_dimensions(drawing1)
    drawing1.add_poly_line(
        stair_walking_route,
        arrow_end=True, circle_start=True,
    )
    if HOUSE_WIDTH-BWT-STAIR_RIGHT_X > 1e-9:
        drawing1.add_dimension(
            start=(STAIR_RIGHT_X, STAIR_LOWER_START_Y),
            end=(HOUSE_WIDTH-BWT, STAIR_LOWER_START_Y), offset=0.35,
            name="Stairway clearance to west wall",
        )
    drawing1.add_dimension(start=(0, 0), end=(HOUSE_WIDTH, 0), offset=-1.75)
    drawing1.add_dimension(start=(0, 0), end=(0, HOUSE_DEPTH), offset=0.7)
    add_finished_plan_dimensions(
        drawing1, (0, 0, HOUSE_WIDTH, HOUSE_DEPTH), FACADE_INSULATION_THICKNESS,
    )
    drawing1.add_dimension(
        start=(BWT, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS-0.95),
        end=(HOUSE_WIDTH-BWT, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS-0.95),
        name="Living room garden-side clear width",
    )
    upper_window_x_bounds = {}
    for window in (window_living_room_front, *windows_living_room_back):
        opening = window.FillsVoids[0].RelatingOpeningElement
        placement = ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)
        upper_window_x_bounds[window] = sorted(
            float((placement @ np.array((x, 0., 0., 1.)))[0])
            for x in (0., window.OverallWidth)
        )
    garden_left, garden_right = sorted(
        upper_window_x_bounds[window] for window in windows_living_room_back
    )
    garden_window_wall_y = HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS
    for x0, x1, name in (
        (BWT, garden_left[0], "Upper garden window clearance to east wall"),
        (garden_left[1], garden_right[0], "Upper garden window opening gap"),
        (garden_right[1], HOUSE_WIDTH-BWT, "Upper garden window clearance to west wall"),
    ):
        drawing1.add_dimension(
            (x0, garden_window_wall_y), (x1, garden_window_wall_y), offset=-0.6, name=name,
        )
    front_x0, front_x1 = upper_window_x_bounds[window_living_room_front]
    street_window_wall_y = UPPER_FRONT_WALL_THICKNESS
    for x0, x1, name in (
        (BWT, front_x0, "Upper street window clearance to east wall"),
        (front_x1, upper_kitchen_right_x, "Upper street window clearance to stairway wall"),
    ):
        drawing1.add_dimension(
            (x0, street_window_wall_y), (x1, street_window_wall_y), offset=0.75, name=name,
        )
    drawing1.add_dimension(
        start=(BWT+0.5, UPPER_FRONT_WALL_THICKNESS),
        end=(BWT+0.5, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS),
    )
    # Clear sections on each side of the full-width masonry wall.
    for index, (start_y, end_y) in enumerate((
        (UPPER_FRONT_WALL_THICKNESS, living_room_right_wall_front_y),
        (living_room_back_face_y, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS),
    ), 1):
        drawing1.add_dimension(
            start=(BWT+1.25, start_y), end=(BWT+1.25, end_y),
            offset=-0.35, name=f"East VPC wall clear section {index}",
        )
    drawing1.add_dimension(
        start=(BWT, 2.3),
        end=(upper_kitchen_right_x, 2.3),
        name="Street-side living room clear width",
    )
    drawing1.add_dimension(
        start=(HOUSE_WIDTH-BWT-1.0, living_room_back_face_y),
        end=(HOUSE_WIDTH-BWT-1.0, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS),
    )
    # Locate the east posts by their configured coordinates, even if the
    # purlin or support arrays are reordered. Dimension only this side.
    east_purlin_index = min(range(len(PURLIN_X_POSITIONS)), key=lambda i: PURLIN_X_POSITIONS[i])
    east_support_x = PURLIN_X_POSITIONS[east_purlin_index]
    east_support_ys = sorted(PURLIN_SUPPORT_Y_POSITIONS[east_purlin_index])
    east_front_y = east_support_ys[0]
    support_dimension_ys = [UPPER_FRONT_WALL_THICKNESS, *east_support_ys, HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS]
    for index, (start_y, end_y) in enumerate(zip(support_dimension_ys, support_dimension_ys[1:])):
        if index == 0:
            label = "Front wall to east purlin support centre"
        elif index == len(east_support_ys):
            label = "East purlin support centre to back wall"
        else:
            label = f"East purlin support centre spacing {index}"
        drawing1.add_dimension(
            start=(east_support_x, start_y), end=(east_support_x, end_y),
            offset=0.55, name=label,
        )
    drawing1.add_dimension(
        start=(east_support_x+PURLIN_SUPPORT_SIZE[0]/2, east_front_y),
        end=(kitchen_center_x-KITCHEN_UNIT_SIZE[0]/2, east_front_y),
        name="East front purlin support clearance to kitchen run",
    )
    west_purlin_index = max(range(len(PURLIN_X_POSITIONS)), key=lambda i: PURLIN_X_POSITIONS[i])
    west_support_x = PURLIN_X_POSITIONS[west_purlin_index]
    west_front_y = min(PURLIN_SUPPORT_Y_POSITIONS[west_purlin_index])
    drawing1.add_dimension(
        start=(east_support_x, east_front_y),
        end=(east_support_x, living_room_right_wall_front_y), offset=0.35,
        name="Street est purlin support clearance to living room wall",
    )
    add_house_cut_symbols(drawing1)
    drawing1.render(WORK_DIR / "upper.svg", pdf=PDF_UPPER)

def roof_member_axial_ends(beam, reference, *, horizontal_axis=0):
    """Project finished timber tips onto a reference line in XZ or YZ."""
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    shape = ifcopenshell.geom.create_shape(settings, beam)
    vertices = np.asarray(shape.geometry.verts).reshape(-1, 3)
    axes = (horizontal_axis, 2)
    used = vertices[np.unique(np.asarray(shape.geometry.faces, dtype=int))][:, axes]
    axis = np.asarray(beam.end)[list(axes)]-np.asarray(beam.start)[list(axes)]
    axis = axis/np.linalg.norm(axis)
    reference = np.asarray(reference)
    stations = (used-reference) @ axis
    return tuple(tuple(float(v) for v in reference+axis*station)
                 for station in (stations.min(), stations.max()))


def add_roof_framing_dimensions(drawing, *, rafter_index):
    """Dimension finished timber extents and bearing stations in a roof section.

    Project the clipped rafter tips onto the support-contact line: all three
    segments then use the same longitudinal stations as the procurement length.
    Bearing stations are the supports' outer top corners. The ridge station
    is the actual longest timber tip, including the oblique ridge end cut.
    """
    axial_ends = roof_member_axial_ends
    _, west_rafter = rafter_pairs[rafter_index]
    wall_seat = (west_contact_x, wall_plate_top_z)
    purlin_seat = (PURLIN_X_POSITIONS[1]+PURLIN_SIZE[0]/2, purlin_top_z)
    eave, ridge = axial_ends(west_rafter, wall_seat)
    for start, end, name in (
        (eave, wall_seat, "rafter eave to wall plate"),
        (wall_seat, purlin_seat, "rafter wall plate to purlin"),
        (purlin_seat, ridge, "rafter purlin to ridge"),
    ):
        drawing.add_dimension(start, end, offset=-.55, name=f"{drawing.name} {name}")
    drawing.add_dimension(
        eave, ridge, offset=-1.15, name=f"{drawing.name} rafter total finished length",
    )
    drawing.add_dimension(
        (PURLIN_X_POSITIONS[0], PURLIN_Z), (PURLIN_X_POSITIONS[1], PURLIN_Z),
        offset=+0.35, name=f"{drawing.name} purlin centre distance",
    )
    tie = collar_ties[2*rafter_index+1]
    tie_start, tie_end = axial_ends(tie, (tie.start[0], tie.start[2]-tie.height/2))
    drawing.add_dimension(
        tie_start, tie_end, offset=2.3, name=f"{drawing.name} collar tie total finished length",
    )
    support = max(
        (post for post in purlin_supports
         if math.isclose(post.start[0], PURLIN_X_POSITIONS[0]) and post.start[1] < drawing.y),
        key=lambda post: post.start[1],
    )
    support_start, support_end = axial_ends(support, (support.start[0], support.start[2]))
    drawing.add_dimension(
        support_start, support_end, offset=.5, name=f"{drawing.name} support height",
    )
    saddle = next(beam for beam in purlin_saddles
                  if math.isclose(beam.start[0], PURLIN_X_POSITIONS[1]))
    drawing.add_dimension(
        (saddle.start[0], saddle.start[2]-PURLIN_SADDLE_SIZE[1]/2),
        (saddle.start[0], saddle.start[2]+PURLIN_SADDLE_SIZE[1]/2),
        offset=1.0, name=f"{drawing.name} sedlo height",
    )


def add_roof_framing_section(name, cut, *, framing_elements, schedule_rows):
    """Create a framing-only section with the shared roof palette and context."""
    drawing = cut.add_drawing(
        house, name, z=(UPPER_FLOOR_START+roof_tiles_top_z)/2+0.5,
        radius=7, storeys=[], door_annotations=False, automatic_plan_annotations=False,
        model_line_width=0.06, right_panel_width=65,
        hide_projected_ring_beam_seams=True,
    )
    for element in framing_elements:
        drawing.include_element(element)
    # Keep the colour definitions even when the sheet hides this view's table.
    drawing.add_timber_schedule(schedule_rows)
    return drawing


if "roof" in sys.argv:
    drawing1 = house.add_drawing(
        "roof",
        x=HOUSE_WIDTH/2,
        y=HOUSE_DEPTH/2,
        z=max(roof_tiles_top_z, chimney.storey.elevation+chimney.end_height)+0.5,
        radius=6.5,
        storeys=[],
        door_annotations=False,
        automatic_plan_annotations=False,
        projected_wood_color="#c8e6c9",
        surface_fills=True,
        model_line_width=0.06,
        right_panel_width=65,
        section_outline_width=SECTION_OUTLINE_WIDTH,
        section_outline_projected_walls=True,
    )
    roof_rafters = tuple(member for pair in rafter_pairs for member in pair)
    roof_framing_elements = (
        *upper_exterior_walls, wall_living_room_back_u, wall_kitchen_stairway_u,
        *upper_ring_beams, wall_plate_east, wall_plate_west, *purlins,
        *purlin_connection_beams, *purlin_supports, *purlin_saddles, *roof_rafters, *collar_ties,
    )
    for element in roof_framing_elements:
        drawing1.include_element(element)
    drawing1.add_chimney_annotation(chimney)
    for index, y in enumerate(RAFTER_Y_POSITIONS, 1):
        drawing1.add_line(
            (east_eave_x-.15, y), (west_eave_x+.15, y),
            style="dash-dot", line_width=.08, name=f"Rafter centreline {index}",
        )
    for index, (start_y, end_y) in enumerate(zip(RAFTER_Y_POSITIONS, RAFTER_Y_POSITIONS[1:]), 1):
        drawing1.add_dimension(
            start=(east_eave_x, start_y), end=(east_eave_x, end_y), offset=0.65,
            name=f"Rafter spacing {index}",
        )
    support_x_positions = (BWT/2, *PURLIN_X_POSITIONS, HOUSE_WIDTH-BWT/2)
    for index, (start_x, end_x) in enumerate(zip(support_x_positions, support_x_positions[1:]), 1):
        drawing1.add_dimension(
            start=(start_x, -WALL_PLATE_OVERHANG), end=(end_x, -WALL_PLATE_OVERHANG), offset=-0.5,
            name=f"Roof support centre distance {index}",
        )
    drawing1.add_dimension(start=(0, 0), end=(HOUSE_WIDTH, 0), offset=-2.0)
    drawing1.add_dimension(
        start=(HOUSE_WIDTH, 0),
        end=(HOUSE_WIDTH, HOUSE_DEPTH),
		offset=-1.0
    )
    roof_timber_schedule_rows = [
        ("Pozednice", (wall_plate_east, wall_plate_west), 0,
         {"color": "#f4d35e"}),
        ("Vaznice", purlins, 0, {"color": "#f4a261"}),
        ("Sloupky pod vaznice", purlin_supports, 0, {"color": "#c8e6c9"}),
        ("Spojovací trámy", purlin_connection_beams, 0, {"color": "#c8e6c9"}),
        ("Sedla pod vaznice", purlin_saddles, 0, {"color": "#c8e6c9"}),
        ("Krokve", roof_rafters, 0, {"color": "#ffeb3b"}),
        ("Kleštiny", collar_ties, 0, {"color": "#f4d35e"}),
    ]
    roof_timber_schedule_rows = [
        (name, members, extra_length, {**settings, "material": ROOF_TIMBER_MATERIAL})
        for name, members, extra_length, settings in roof_timber_schedule_rows
    ]
    drawing1.add_timber_schedule(roof_timber_schedule_rows)
    #add_house_cut_symbols(drawing1)
    roof_xx_cut.add_symbol(drawing1)
    roof_yy_cut.add_symbol(drawing1)
    roof_plan = drawing1
    roof_xx = add_roof_framing_section(
        "roof_xx", roof_xx_cut, framing_elements=roof_framing_elements,
        schedule_rows=roof_timber_schedule_rows,
    )
    roof_yy = add_roof_framing_section(
        "roof_yy", roof_yy_cut, framing_elements=roof_framing_elements,
        schedule_rows=roof_timber_schedule_rows,
    )
    xx_rafter_index = max(
        (index for index, y in enumerate(RAFTER_Y_POSITIONS) if y < roof_xx.y),
        key=lambda index: RAFTER_Y_POSITIONS[index],
    )
    add_roof_framing_dimensions(roof_xx, rafter_index=xx_rafter_index)
    # Show the longitudinal sedlo replacing the diagonal purlin braces.
    yy_purlin_x = min(x for x in PURLIN_X_POSITIONS if x > roof_yy.x)
    yy_saddle = next(beam for beam in purlin_saddles if math.isclose(beam.start[0], yy_purlin_x))
    yy_start, yy_end = roof_member_axial_ends(
        yy_saddle, (yy_saddle.start[1], yy_saddle.start[2]), horizontal_axis=1,
    )
    roof_yy.add_dimension(yy_start, yy_end, offset=-.35, name="roof_yy sedlo length")
    roof_sheet = DrawingSheet(paper="A3", orientation="portrait")
    roof_sheet.add(roof_plan, x=0.5, y=0.25, title=PDF_ROOF.stem, crop=False)
    roof_sheet.add(roof_xx, x=0.5, y=0.65, title="Řez XX", tables=False)
    roof_sheet.add(roof_yy, x=0.5, y=0.87, title="Řez YY", tables=False)
    roof_sheet.render(WORK_DIR / "roof.svg", pdf=PDF_ROOF)


def bb_roof_batting_bands(x):
    """Return the two horizontal insulation bands at the BB section's X."""
    plane = roof_east if x <= roof_ridge_x else roof_west
    rafter_center_z = plane_height_at(
        *offset_plane(*plane.points, offset=RAFTER_Z_OFFSET+RAFTER_HEIGHT/2), x=x, y=0,
    )
    return (
        ("between-rafter insulation", rafter_center_z, RAFTER_HEIGHT),
        ("horizontal ceiling insulation", FLAT_VAPOUR_BARRIER_TOP_Z+THERMAL_INSULATION_UNDER_RAFTERS/2,
         THERMAL_INSULATION_UNDER_RAFTERS),
    )


def add_bb_roof_batting(drawing, *, include_ceiling=True):
    """Overlay roof insulation, optionally omitting the concealed flat ceiling."""
    for label, center_z, thickness in bb_roof_batting_bands(drawing.x):
        if label == "horizontal ceiling insulation" and not include_ceiling:
            continue
        drawing.add_batting(
            (drawing.x, -FACADE_INSULATION_THICKNESS, center_z),
            (drawing.x, HOUSE_DEPTH+FACADE_INSULATION_THICKNESS, center_z),
            thickness=thickness, name=f"{drawing.name.upper()} {label}",
            classes="roof-batting roof-batting-overlay",
        )


def add_aa_roof_batting(drawing):
    """Draw the two roof-insulation layers in the section plane."""
    clearance = 0.01
    purlin_overlap = 0.10  # Batting overlap above the purlin bottom, in metres.
    for index, side, plane in ((0, "East", roof_east), (1, "West", roof_west)):
        inward = 1 if index == 0 else -1

        def point(x, offset):
            return (x, drawing.y, plane_height_at(
                *offset_plane(*plane.points, offset=offset), x=x, y=drawing.y,
            ))

        # The first layer occupies the full rafter depth, up to the ridge.
        offset = RAFTER_Z_OFFSET+RAFTER_HEIGHT/2
        half_x = abs(plane.z_axis[0])*RAFTER_HEIGHT/2
        wall_plate_x = BWT/2 if index == 0 else HOUSE_WIDTH-BWT/2
        drawing.add_batting(
            point(wall_plate_x+inward*clearance, offset),
            point(roof_ridge_x-inward*(half_x+clearance), offset),
            thickness=RAFTER_HEIGHT, name=f"AA {side} between-rafter insulation",
            classes="roof-batting roof-batting-overlay",
        )

        # The second sloped layer follows the actual under-rafter space,
        # ending slightly above the purlin bottom for a fuller batting symbol.
        thickness = THERMAL_INSULATION_UNDER_RAFTERS
        offset = THERMAL_INSULATION_UNDER_RAFTERS_BOTTOM+thickness/2
        half_x = abs(plane.z_axis[0])*thickness/2
        half_z = plane.z_axis[2]*thickness/2
        wall_x = BWT if index == 0 else HOUSE_WIDTH-BWT
        purlin_inner_x = PURLIN_X_POSITIONS[index]+inward*PURLIN_SIZE[0]/2
        start = point(wall_x+inward*(half_x+clearance), offset)
        end = point(purlin_inner_x-inward*(half_x+clearance), offset)
        end_z_limit = purlin_bottom_z-half_z+purlin_overlap
        if end[2] > end_z_limit:
            fraction = (end_z_limit-start[2])/(end[2]-start[2])
            end = point(start[0]+fraction*(end[0]-start[0]), offset)
        drawing.add_batting(
            start, end, thickness=thickness,
            name=f"AA {side} under-rafter insulation", classes="roof-batting roof-batting-overlay",
        )

    center_z = FLAT_VAPOUR_BARRIER_TOP_Z+THERMAL_INSULATION_UNDER_RAFTERS/2
    drawing.add_batting(
        (PURLIN_X_POSITIONS[0]+PURLIN_SIZE[0]/2+clearance, drawing.y, center_z),
        (PURLIN_X_POSITIONS[1]-PURLIN_SIZE[0]/2-clearance, drawing.y, center_z),
        thickness=THERMAL_INSULATION_UNDER_RAFTERS,
        name="AA horizontal ceiling insulation", classes="roof-batting roof-batting-overlay",
    )


def add_section_ground(drawing):
    """Draw section-only natural soil and compacted backfill around the foundations."""
    if math.isclose(abs(drawing.direction[0]), 1.0):
        axis, length = 1, HOUSE_DEPTH
        fraction = min(1.0, max(0.0, drawing.x/HOUSE_WIDTH))
        first = TERRAIN_STREET_EAST_ELEVATION+fraction*(TERRAIN_STREET_WEST_ELEVATION-TERRAIN_STREET_EAST_ELEVATION)
        last = TERRAIN_GARDEN_EAST_ELEVATION+fraction*(TERRAIN_GARDEN_WEST_ELEVATION-TERRAIN_GARDEN_EAST_ELEVATION)
    else:
        axis, length = 0, HOUSE_WIDTH
        fraction = min(1.0, max(0.0, drawing.y/HOUSE_DEPTH))
        first = TERRAIN_STREET_EAST_ELEVATION+fraction*(TERRAIN_GARDEN_EAST_ELEVATION-TERRAIN_STREET_EAST_ELEVATION)
        last = TERRAIN_STREET_WEST_ELEVATION+fraction*(TERRAIN_GARDEN_WEST_ELEVATION-TERRAIN_STREET_WEST_ELEVATION)
    first, last = earth_to_z(first), earth_to_z(last)
    wall_start, wall_end = float(basement_plan_min[axis]), float(basement_plan_max[axis])
    left, right = wall_start-SECTION_SOIL_EXTENT, wall_end+SECTION_SOIL_EXTENT
    bottom = foundation_lowest_footing_bottom_z-SECTION_SOIL_DEPTH
    ground_region = Polygon(((left, bottom), (right, bottom), (right, last),
                             (length, last), (0, first), (left, first)))
    finish = EXTERIOR_XPS_INSULATION_THICKNESS+FACADE_THICKNESS
    inner_left, inner_right = wall_start-finish, wall_end+finish
    interior = box(inner_left, BASEMENT_SLAB_BOTTOM_Z, inner_right, max(first, last)+1)
    gravel_regions = []
    for face, outward, terrain_z in ((inner_left, -1, first), (inner_right, 1, last)):
        gravel_bottom_z = BASEMENT_SLAB_BOTTOM_Z
        if drawing.name in ("bb", "cc", "zz") and axis == 1 and outward == -1:
            # Follow the lowered street footing's top; the garden side retains its
            # existing backfill depth. Use the same profile as the IFC footers.
            gravel_bottom_z = front_footing_top_z
        if terrain_z <= gravel_bottom_z:
            continue
        top_width = SECTION_GRAVEL_BOTTOM_WIDTH+(terrain_z-gravel_bottom_z)*SECTION_GRAVEL_SLOPE
        gravel_regions.append(Polygon((
            (face, gravel_bottom_z),
            (face+outward*SECTION_GRAVEL_BOTTOM_WIDTH, gravel_bottom_z),
            (face+outward*top_width, terrain_z), (face, terrain_z),
        )).intersection(ground_region))
    inner_gravel = Polygon()
    if drawing.name in ("bb", "cc") and axis == 1 and front_footing_top_z < BASEMENT_SLAB_BOTTOM_Z:
        # Backfill the inside of the short street foundation wall, up to the plate.
        face = front_foundation_inside_y
        height = BASEMENT_SLAB_BOTTOM_Z-front_footing_top_z
        top_width = SECTION_GRAVEL_BOTTOM_WIDTH+height*SECTION_GRAVEL_SLOPE
        inner_gravel = Polygon((
            (face, front_footing_top_z),
            (face+SECTION_GRAVEL_BOTTOM_WIDTH, front_footing_top_z),
            (face+top_width, BASEMENT_SLAB_BOTTOM_Z),
            (face, BASEMENT_SLAB_BOTTOM_Z),
        )).intersection(ground_region)
        if inner_gravel.area > 1e-9:
            drawing.add_polygon(
                tuple(inner_gravel.exterior.coords)[:-1], pattern="gravel", background=True,
                name=f"{drawing.name} Zhutněná zemina - vnitřní zásyp",
            )
    soil = ground_region.difference(unary_union((interior, *gravel_regions, inner_gravel)))
    for region, pattern, label in ((soil, "earth-section", "Rostlý terén"),
                                   *((region, "gravel", "Zhutněná zemina") for region in gravel_regions)):
        parts = (region,) if region.geom_type == "Polygon" else region.geoms
        for index, part in enumerate(parts, 1):
            if part.area > 1e-9:
                drawing.add_polygon(tuple(part.exterior.coords)[:-1], pattern=pattern,
                                    background=True, name=f"{drawing.name} {label} {index}")
    # Background profiles add the ground line without hiding the foundations.
    for start, end, z in ((left, inner_left, first), (inner_right, right, last)):
        drawing.add_terrain(((start, z), (end, z)), hatch_depth=0, background=True, line_width=0.2)


def add_section_waterproofing(drawing):
    """Draw waterproofing above the foundation slab and behind the perimeter XPS."""
    axis = 1 if math.isclose(abs(drawing.direction[0]), 1.0) else 0
    outer_start, outer_end = float(basement_plan_min[axis]), float(basement_plan_max[axis])
    line = drawing.add_poly_line(
        (
            (outer_start, PERIMETER_TOP_HEIGHT),
            (outer_start, BASEMENT_FLOOR_START),
            (outer_end, BASEMENT_FLOOR_START),
            (outer_end, PERIMETER_TOP_HEIGHT),
        ),
        style="dashed", line_width=HYDROIZOLACE_LINE_WIDTH, name="Hydroizolace",
    )
    appearance = ifcopenshell.util.element.get_pset(line, "EPset_Annotation")
    ifcopenshell.api.pset.edit_pset(
        house.model, pset=house.model.by_id(appearance["id"]),
        properties={"Classes": appearance["Classes"]+" hydroizolace"},
    )
    return line


def add_aa_elevation_marks(drawing):
    """Mark section levels relative to the finished ground floor, in millimetres."""
    datum_z = ground.elevation+GROUND_FLOOR_THICKNESS
    # Use opposite sides for close levels to keep their arrows and labels apart.
    for z, west_side, label in (
        (datum_z, False, "Ground finished floor level"),
        (ceiling_storey.elevation-CEILING_PLASTER_THICKNESS, True, "Ground plastered ceiling level"),
        (UPPER_FINISHED_FLOOR_HEIGHT, False, "Upper finished floor level"),
        (roof_tiles_lowest_z, False, "Lowest roof tile level"),
        (roof_tiles_top_z, False, "Roof ridge level"),
        (BASEMENT_FINISHED_CEILING_Z, True, "Basement finished ceiling level"),
        (BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS["S.03"], False, "Basement garage finished floor level"),
        (BASEMENT_SLAB_BOTTOM_Z, True, "Foundation slab bottom level"),
        (foundation_normal_footing_bottom_z, False, "Foundation footing bottom level"),
        (foundation_lowest_footing_bottom_z, False, "Lowered foundation footing bottom level"),
    ):
        x0, x1 = (HOUSE_WIDTH+.4, HOUSE_WIDTH+1.0) if west_side else (-1.0, -0.4)
        drawing.add_elevation_dimension(
            x0=x0, x1=x1, z0=datum_z, z1=z, side="left" if west_side else "right", name=label,
        )


def exclude_buried_foundation_projections(drawing, cut):
    """Keep buried wall fills only where this section crosses their footprint."""
    section_normal = np.asarray(cut.view_direction[:2])
    for wall in foundation_walls_below_base_plate:
        tangent = (np.asarray(wall.end)-wall.start)/wall.length
        normal = np.array((-tangent[1], tangent[0]))
        corners = np.array([
            np.asarray(point)+normal*offset
            for point in (wall.start, wall.end)
            for offset in (wall.body_offset, wall.body_offset+wall.thickness)
        ])
        distances = (corners-np.asarray(cut.center))@section_normal
        if distances.min() > 1e-9 or distances.max() < -1e-9:
            drawing.exclude_element(wall)


def add_house_section(cut, name, pdf):
    """Create a complete vertical section using the same cut as its plan markers."""
    section_top = max(roof_tiles_top_z, chimney.storey.elevation+chimney.end_height)
    section_bottom = foundation_lowest_footing_bottom_z-SECTION_SOIL_DEPTH
    drawing = cut.add_drawing(
        house, name, z=(section_bottom+section_top)/2,
        radius=max(6.5, (section_top-section_bottom)/2+.5),
        storeys=None, doors_closed=True,
        door_annotations=False, automatic_plan_annotations=False,
        right_panel_width=60, section_outline_width=SECTION_OUTLINE_WIDTH,
        hide_projected_ring_beam_seams=True,
    )
    add_section_ground(drawing)
    exclude_buried_foundation_projections(drawing, cut)
    if name == "aa":
        # The front finish is also behind AA's cut plane.
        for facade in perimeter_facades:
            if facade.wall == wall_basement_front:
                drawing.exclude_element(facade)
    # Batting is drawing-only. Add it only where this section crosses an
    # exterior wall, and let the wall helper leave gaps at openings.
    view_x, view_y, _ = cut.view_direction
    for wall, upper_wall in zip(
        (wall_front_g, wall_west_g, wall_back_g, wall_east_g), upper_exterior_walls,
    ):
        dx, dy = wall.end[0]-wall.start[0], wall.end[1]-wall.start[1]
        if abs((dx*view_x+dy*view_y)/wall.length) < 1-1e-9:
            continue
        if upper_wall in (wall_east_u, wall_west_u):
            insulation_top = wall_plate_top_z
        else:
            fraction = -((wall.start[0]-cut.center[0])*view_x
                         +(wall.start[1]-cut.center[1])*view_y)/(dx*view_x+dy*view_y)
            section_x = wall.start[0]+fraction*dx
            roof_plane = roof_east if section_x <= roof_ridge_x else roof_west
            roof_bottom_z = plane_height_at(
                *offset_plane(*roof_plane.points, offset=RAFTER_Z_OFFSET),
                x=section_x, y=cut.center[1],
            )
            insulation_top = min(upper_wall.storey.elevation+upper_wall.end_height, roof_bottom_z)
            if name in ("bb", "cc"):
                _, center_z, thickness = bb_roof_batting_bands(section_x)[0]
                insulation_top = center_z-thickness/2
        drawing.add_wall_insulation(
            wall, thickness=FACADE_INSULATION_THICKNESS, material="rockwool",
            start_z=PERIMETER_TOP_HEIGHT, end_z=insulation_top, opening_walls=(upper_wall,),
        )
    add_perimeter_insulation(drawing)
    waterproofing = add_section_waterproofing(drawing)
    for label_spec in house._furniture_label_specs:
        drawing.add_furniture_label(label_spec.product)
    basement_height_dimension_x = BWT+0.4
    if name in ("bb", "cc"):
        basement_height_dimension_x = (
            float(wall_body_centreline_point(wall_basement_back)[1])-wall_basement_back.thickness/2-0.5
        )
    drawing.add_dimension(
        start=(basement_height_dimension_x, basement_floor_height_at(
            basement_height_dimension_x if name == "aa" else drawing.x,
            drawing.y if name == "aa" else basement_height_dimension_x,
        )),
        end=(basement_height_dimension_x, BASEMENT_FINISHED_CEILING_Z),
        name="Basement finished floor to plastered ceiling",
    )
    if name in ("bb", "cc"):
        add_bb_roof_batting(drawing, include_ceiling=name != "cc")
        ground_height_dimension_y = (
            float(wall_body_centreline_point(wall_back_g)[1])-wall_back_g.thickness/2-0.5
        )
        drawing.add_dimension(
            start=(ground_height_dimension_y, ground.elevation+GROUND_FLOOR_THICKNESS),
            end=(ground_height_dimension_y, ceiling_storey.elevation-CEILING_PLASTER_THICKNESS),
            name="Ground finished floor to plastered ceiling",
        )
    if name == "bb":
        # Dimension the two horizontal finished faces, not the nearby slope.
        for zone, y0, y1, ceiling_z in ROOF_LINING_ZONES:
            dimension_y = y0+0.70*(y1-y0)
            drawing.add_dimension(
                start=(dimension_y, UPPER_FINISHED_FLOOR_HEIGHT),
                end=(dimension_y, ceiling_z),
                name=f"BB upper {zone} finished floor to horizontal ceiling",
                highlight=True,
            )
    if name == "cc":
        # Dimension the upper basement flight below the landing girder.
        flight = basement_upper_stairs
        pitch = math.atan(flight.riser_height/flight.tread_length)
        tangent = np.array(((flight.end[1]-flight.start[1])/flight.length*math.cos(pitch),
                            math.sin(pitch)))
        normal = np.array((-tangent[1], tangent[0]))
        first_nosing = np.array((flight.start[1],
            flight.storey.elevation+flight.start_height+flight.riser_height))
        heb_corner = np.array((landing_girder_ys[1]+landing_section.width/2+landing_board,
                               landing_girder_bottom_z-landing_board))
        clearance = float((heb_corner-first_nosing)@normal)
        foot = heb_corner-clearance*normal
        drawing.add_poly_line(
            (tuple(first_nosing), (flight.end[1], flight.storey.elevation+flight.end_height)),
            style="dashed", line_width=.10, name="CC basement upper flight nosing line",
        )
        drawing.add_dimension(
            start=tuple(foot), end=tuple(heb_corner), highlight=True,
            name="CC perpendicular upper basement stair clearance below landing HEB",
        )
    if name == "aa":
        add_aa_roof_batting(drawing)
        add_aa_elevation_marks(drawing)
        # AA looks toward -Y, so the west slope is on the page's left.
        # Match the old house: a 1 m angular arc just above the roof covering.
        angle_x = HOUSE_WIDTH-2.2
        angle_z = plane_height_at(
            *offset_plane(*roof_west.points, offset=ROOF_TILE_BOTTOM), x=angle_x, y=drawing.y,
        )+.2
        slope = (plane_height_at(*roof_west.points, x=angle_x+1, y=drawing.y)
                 -plane_height_at(*roof_west.points, x=angle_x, y=drawing.y))
        drawing.add_angle(
            vertex=(angle_x, angle_z), start=(angle_x+1, angle_z),
            end=(angle_x+1, angle_z+slope), radius=1.0,
            name="AA roof pitch on left slope",
        )
        drawing.add_dimension(
            start=(BWT+0.4, ground.elevation+GROUND_FLOOR_THICKNESS),
            end=(BWT+0.4, ceiling_storey.elevation-CEILING_PLASTER_THICKNESS),
            name="Ground finished floor to plastered ceiling",
        )
        drawing.add_dimension(
            start=(roof_ridge_x-0.5, UPPER_FINISHED_FLOOR_HEIGHT),
            end=(roof_ridge_x-0.5, roof_lining_bottom_at(roof_ridge_x-0.5, drawing.y)),
            name="Upper finished floor to horizontal plasterboard underside",
        )
        for x, y, offset, label in (
            (*stair_arrival_west_corner, 0.0, "Lowest ceiling clearance at west edge of upper stair exit"),
            (BWT, HOUSE_DEPTH/2, -.4, "Lowest ceiling clearance at east wall"),
        ):
            ceiling_z = roof_lining_bottom_at(x, y)
            drawing.add_dimension(
                start=(x, UPPER_FINISHED_FLOOR_HEIGHT), end=(x, ceiling_z),
                offset=offset, name=label,
                highlight=label == "Lowest ceiling clearance at west edge of upper stair exit",
            )
    drawing.add_material_legend([
        ("wood-solid", "Dřevo"),
        ("vapour-barrier-solid", "Parobrzda INTELLO"),
        ("solid-white", "Sádrovláknitý podhled Fermacell"),
        ("solid-white", "PROMATECT-200, obklad 15 mm"),
        ("solid-white", "PROMATECT-H, obklad 15 mm"),
        ("solid-white", f"Nosná zeď - VPC Cihla {BWT*1000:g} mm (10-2,0)"),
        ("ytong-klasik", f"Nosná zeď - {GARDEN_ROOMS_WALL_MATERIAL}"),
        ("vpc-240-10-18-solid", f"Nosná zeď - {UPPER_EXTERIOR_WALL_MATERIAL}"),
        *[("brick", f"Nosná zeď - VPC Cihla {thickness*1000:g} mm")
          for thickness in sorted({FRONT_WALL_THICKNESS, BACK_WALL_THICKNESS,
                                   UPPER_FRONT_WALL_THICKNESS, UPPER_BACK_WALL_THICKNESS})
          if thickness != BWT],
        *[("ytong-klasik", f"Nosná zeď - Porfix P2-440 PDK {MID_WALL_THICKNESS*1000:g} mm")
          for _ in (0,) if MID_WALL_THICKNESS != GARDEN_ROOMS_WALL_THICKNESS],
        ("drywall-diagonal1", "Sádrokarton"),
        ("liapor-brick", "Zakládací řada - Liapor 125 mm"),
        ("ztracene-bedneni", "Ztracené bednění 300 mm"),
        ("base-plate", "Základová deska"),
        ("earth-section", "Rostlý terén"),
        ("gravel", "Zhutněná zemina"),
        ("thermal-impact-insulation", "Podlahová a stropní izolace"),
        ("rockwool-wave", "Minerální vata"),
        ("perimeter-polystyrene", "Perimetrická izolace"),
    ])
    drawing.add_line_legend([(waterproofing, "Hydroizolace")])
    drawing.add_symbol_legend([
        *([("heb", "Nosník HEB")] if name in ("bb", "cc") else []),
        ("ring_beam", "Železobetonový věnec"),
    ], line_width=0.10)
    for identifier in SECTION_CONSTRUCTION_ASSEMBLY_IDS[name]:
        if identifier in (5, 6):
            basement_wall = identifier == 6
            axis = 0 if name == "aa" else 1
            if name == "aa":
                walls = ((wall_basement_east, wall_basement_west) if basement_wall
                         else (wall_east_g, wall_west_g))
            else:
                walls = ((wall_basement_front, wall_basement_back) if basement_wall
                         else (wall_front_g, wall_back_g))
            # Select the page's right side, accounting for each cut's view direction.
            camera_x = np.cross((0, 0, 1), -np.asarray(drawing.direction))
            walls = (max(walls, key=lambda wall: float(wall_body_centreline_point(wall)@camera_x[:2])),)
            insulation = EXTERIOR_XPS_INSULATION_THICKNESS if basement_wall else FACADE_INSULATION_THICKNESS
            plaster = 0 if basement_wall else .01
            for wall in walls:
                tangent = (np.asarray(wall.end)-wall.start)/wall.length
                inward = np.array((-tangent[1], tangent[0]))
                outer_face = (np.asarray(wall.start)+inward*wall.body_offset)[axis]
                marker_coordinate = outer_face-inward[axis]*(insulation+FACADE_THICKNESS+.6)
                end_coordinate = outer_face+inward[axis]*(wall.thickness+plaster+.1)
                # Keep SK6 just below the lining, above BB's garage opening
                # and clear of the underground part of the facade.
                marker_z = (BASEMENT_FINISHED_CEILING_Z-.05 if basement_wall
                            else ground.elevation+(1.5 if name == "aa" else .95))
                center = ((marker_coordinate, drawing.y, marker_z) if axis == 0
                          else (drawing.x, marker_coordinate, marker_z))
                target = ((end_coordinate, drawing.y, marker_z) if axis == 0
                          else (drawing.x, end_coordinate, marker_z))
                delta = np.asarray(target)-center
                drawing.add_hexagon_marker(
                    center, f"SK{identifier}",
                    rotation=math.degrees(math.atan2(float(delta@camera_x), -delta[2])),
                    line_length=float(np.linalg.norm(delta)),
                    name=f"{name} Skladba {identifier} {wall.Name} marker",
                )
            continue
        if identifier in (4, 8, 9):
            if name == "aa":
                room_id = {4: "S.04", 8: "S.05", 9: "S.03"}[identifier]
                marker_coordinate = basement_rooms_by_id[room_id].centroid.x
            else:
                marker_coordinate = HOUSE_DEPTH-1.8 if identifier == 4 else 2.0
                room_id = "S.05" if identifier == 8 else "S.03" if identifier == 9 else "S.01"
            marker_z = BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS[room_id]+.6
            center = ((marker_coordinate, drawing.y, marker_z) if name == "aa"
                      else (drawing.x, marker_coordinate, marker_z))
            drawing.add_hexagon_marker(
                center, f"SK{identifier}",
                line_length=marker_z-BASEMENT_SLAB_BOTTOM_Z+.1,
                name=f"{name} Skladba {identifier} marker",
            )
            continue
        if identifier == 3:
            marker_z = ground.elevation+GROUND_FLOOR_THICKNESS+.6
            center = ((2.0, drawing.y, marker_z) if name == "aa"
                      else (drawing.x, HOUSE_DEPTH-1.8, marker_z))
            drawing.add_hexagon_marker(
                center, f"SK{identifier}",
                line_length=marker_z-BASEMENT_FINISHED_CEILING_Z+.1,
                name=f"{name} Skladba {identifier} marker",
            )
            continue
        if identifier == 2:
            marker_z = UPPER_FINISHED_FLOOR_HEIGHT+.6
            center = ((2.0, drawing.y, marker_z) if name == "aa"
                      else (drawing.x, HOUSE_DEPTH-1.8, marker_z))
            drawing.add_hexagon_marker(
                center, f"SK{identifier}",
                line_length=marker_z-(ceiling_storey.elevation-CEILING_PLASTER_THICKNESS)+.1,
                name=f"{name} Skladba {identifier} marker",
            )
            continue
        if identifier != 1:
            raise ValueError(f"No section marker position defined for Skladba {identifier}")
        if name == "aa":
            x, y = 1.0, drawing.y
            anchor_x = x
            marker_x = x-.35
        else:
            x, y = drawing.x, HOUSE_DEPTH-.1
            anchor_x = y
            marker_x = HOUSE_DEPTH+.5
        plane = roof_east if x <= roof_ridge_x else roof_west
        anchor_z = plane_height_at(
            *offset_plane(*plane.points, offset=ROOF_TILE_BOTTOM+ROOF_TILE_THICKNESS), x=x, y=y,
        )
        marker_z = anchor_z+.5
        center = ((marker_x, y, marker_z) if name == "aa"
                  else (x, marker_x, marker_z))
        target = ((anchor_x, y, anchor_z) if name == "aa"
                  else (x, anchor_x, anchor_z))
        delta = np.asarray(target)-center
        camera_x = np.cross((0, 0, 1), -np.asarray(drawing.direction))
        line_length = float(np.linalg.norm(delta))+.1
        if name == "aa":
            # Keep the marker and direction; extend through the model's full
            # stack, ending 100 mm past the plasterboard underside.
            ceiling_plane = offset_plane(*plane.points, offset=GYPSUM_PLASTERBOARD_BOTTOM)
            ceiling_at_center = plane_height_at(*ceiling_plane, x=center[0], y=center[1])
            ceiling_at_target = plane_height_at(*ceiling_plane, x=target[0], y=target[1])
            ratio = (center[2]-ceiling_at_center)/(ceiling_at_target-ceiling_at_center-delta[2])
            line_length = float(np.linalg.norm(delta))*ratio+.1
        drawing.add_hexagon_marker(
            center, f"SK{identifier}",
            rotation=math.degrees(math.atan2(float(delta@camera_x), -delta[2])),
            line_length=line_length,
            name=f"{name} Skladba {identifier} marker",
        )
    section_sheet = DrawingSheet(paper="A3", orientation="portrait")
    section_sheet.add(drawing, x=.5, y=.25, title=pdf.stem, crop=False)
    section_sheet.add_construction_assemblies(dict(sorted(CONSTRUCTION_ASSEMBLIES.items())), columns=7)
    section_sheet.render(WORK_DIR / f"{name}.svg", pdf=pdf)
    return drawing


if "found" in sys.argv or "foundation" in sys.argv:
    foundation_zz_top_z = BASEMENT_FINISHED_FLOOR_HEIGHT+.50
    foundation_zz_bottom_z = foundation_lowest_footing_bottom_z-SECTION_SOIL_DEPTH
    foundation_zz = zz_cut.add_drawing(
        house, "zz", z=(foundation_zz_bottom_z+foundation_zz_top_z)/2,
        radius=6.5, height=foundation_zz_top_z-foundation_zz_bottom_z,
        storeys=[foundation, basement], doors_closed=True,
        door_annotations=False, automatic_plan_annotations=False,
        section_outline_width=SECTION_OUTLINE_WIDTH,
    )
    add_section_ground(foundation_zz)
    add_perimeter_insulation(foundation_zz)
    exclude_buried_foundation_projections(foundation_zz, zz_cut)
    # ZZ looks west, so decreasing world Y moves toward the sheet's right.
    front_footing_properties = ifcopenshell.util.element.get_pset(front_footing, "BBIM_StripFooting")
    footer_front_y = strip_footing_footprint(front_footing).bounds[1]
    dimension_y = footer_front_y-.6
    for anchor_y, bottom_z, top_z, label in (
        (footer_front_y, front_footing_properties["MinimumBottomZ"], front_footing_top_z,
         "ZZ footing height"),
        (footer_front_y, front_footing_top_z, BASEMENT_SLAB_BOTTOM_Z,
         "ZZ footing step height"),
        (float(basement_plan_min[1]), BASEMENT_SLAB_BOTTOM_Z, BASEMENT_FLOOR_START,
         "ZZ base plate thickness"),
    ):
        foundation_zz.add_dimension(
            start=(anchor_y, bottom_z), end=(anchor_y, top_z),
            offset=anchor_y-dimension_y+0.5, name=label,
            center_label=label != "ZZ base plate thickness",
        )
    foundation_sheet = DrawingSheet(paper="A3", orientation="portrait")
    foundation_sheet.add(foundation_plan, x=.5, y=.25, title=PDF_FOUND.stem, crop=False)
    foundation_sheet.add(foundation_zz, x=.5, y=.57, title="Řez ZZ", tables=False)
    foundation_sheet.render(WORK_DIR / "found.svg", pdf=PDF_FOUND)


for name, cut, pdf in (("aa", aa_cut, PDF_AA), ("bb", bb_cut, PDF_BB), ("cc", cc_cut, PDF_CC)):
    if name in sys.argv:
        add_house_section(cut, name, pdf)


def terrain_edge_profile(length, start_elevation, end_elevation):
    """Slope between two house corners, with flat terrain beyond each end."""
    return (
        (-2.0, start_elevation), (0.0, start_elevation),
        (length, end_elevation), (length+2.0, end_elevation),
    )


# Profile coordinates: global Y for west/east, global X for street/garden.
# The camera handles each edge's orientation on the page. Adjacent profiles
# share their corner elevation, defined only by the four constants above.
TERRAIN_PROFILES = {
    "pohled_zapad": terrain_edge_profile(
        HOUSE_DEPTH, TERRAIN_STREET_WEST_ELEVATION, TERRAIN_GARDEN_WEST_ELEVATION,
    ),
    "pohled_ulice": terrain_edge_profile(
        HOUSE_WIDTH, TERRAIN_STREET_EAST_ELEVATION, TERRAIN_STREET_WEST_ELEVATION,
    ),
    "pohled_zahrada": terrain_edge_profile(
        HOUSE_WIDTH, TERRAIN_GARDEN_EAST_ELEVATION, TERRAIN_GARDEN_WEST_ELEVATION,
    ),
    "pohled_vychod": terrain_edge_profile(
        HOUSE_DEPTH, TERRAIN_STREET_EAST_ELEVATION, TERRAIN_GARDEN_EAST_ELEVATION,
    ),
}


def add_heat_pump_front_symbol(drawing):
    """Draw a fan on the street-facing heat-pump box, without changing the model."""
    placement = ifcopenshell.util.placement.get_local_placement(heat_pump.ObjectPlacement)
    center = np.array((placement[0, 3], placement[2, 3]+HEAT_PUMP_SIZE[2]/2))
    radius = min(HEAT_PUMP_SIZE[0], HEAT_PUMP_SIZE[2])*0.36
    drawing.add_circle(tuple(center), radius, color="#555555", name="Heat pump fan rim")
    drawing.add_circle(tuple(center), radius*0.16, color="#555555", name="Heat pump fan hub")

    def bezier(a, b, c, d):
        return [(1-t)**3*np.array(a)+3*(1-t)**2*t*np.array(b)
                +3*(1-t)*t*t*np.array(c)+t**3*np.array(d)
                for t in np.linspace(0, 1, 17)]

    blade = bezier((.20, -.08), (.40, -.65), (1.0, -.50), (.83, .05))
    blade += bezier((.83, .05), (.80, .30), (.42, .24), (.17, .12))[1:]
    blade.append(blade[0])
    for index in range(3):
        angle = index*2*math.pi/3
        rotation = np.array(((math.cos(angle), -math.sin(angle)),
                             (math.sin(angle), math.cos(angle))))
        drawing.add_poly_line(
            [tuple(center+radius*(rotation@point)) for point in blade],
            color="#555555", line_width=0.1, name=f"Heat pump fan blade {index+1}",
        )


def add_exterior_elevation_marks(drawing, name, terrain_profile):
    """Dimension exterior levels from the finished ground-floor datum."""
    datum_z = ground.elevation+GROUND_FLOOR_THICKNESS
    axis = 1 if drawing.direction[0] else 0
    screen_sign = -drawing.direction[0] if axis == 1 else drawing.direction[1]
    roof_limits = ((-ROOF_GABLE_OVERHANG, HOUSE_DEPTH+ROOF_GABLE_OVERHANG)
                   if axis == 1 else (east_eave_x, west_eave_x))
    roof_edge = roof_limits[0 if screen_sign > 0 else 1]
    column = roof_edge-screen_sign*.85

    def mark(horizontal, z, label, *, side="left", leader=None):
        drawing.add_elevation_dimension(
            horizontal-.30, horizontal+.30, datum_z, z, side=side,
            name=f"{name} {label}",
        )
        if leader is not None and abs(leader-horizontal) > .30:
            drawing.add_line(
                (horizontal, z), (leader, z), line_width=.1,
                name=f"{name} {label} extension",
            )

    for z, label, anchor in (
        (roof_tiles_top_z, "Roof ridge level", roof_ridge_x if axis == 0 else roof_edge),
        (roof_tiles_lowest_z, "Lowest roof tile level", roof_edge),
        (chimney.storey.elevation+chimney.end_height, "Chimney top level", CHIMNEY_CENTER[axis]),
    ):
        mark(column, z, label, leader=anchor)

    fillings = {
        "pohled_zapad": (entrance_door,),
        "pohled_ulice": (garage_front_door, basement_s05_front_door,
                          window_pokoj3, window_koupelna, window_living_room_front),
        "pohled_zahrada": (window_pokoj1, window_pokoj2, *windows_living_room_back),
    }.get(name, ())
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    for filling in fillings:
        # Dimension the construction opening, independently of frames and casings.
        opening = filling.FillsVoids[0].RelatingOpeningElement
        shape = ifcopenshell.geom.create_shape(settings, opening)
        vertices = np.asarray(shape.geometry.verts).reshape(-1, 3)
        lo, hi = vertices.min(axis=0), vertices.max(axis=0)
        if filling.is_a("IfcWindow"):
            # Put paired windows' labels on their outer sides, keeping the gap clear.
            outward = -1 if (lo[axis]+hi[axis])/2 < HOUSE_WIDTH/2 else 1
        else:
            outward = -screen_sign
        edge = lo[axis] if outward < 0 else hi[axis]
        side = "left" if outward*screen_sign < 0 else "right"
        for z, end in ((lo[2], "bottom"), (hi[2], "top")):
            horizontal, label_side = float(edge+outward*.45), side
            if filling.is_a("IfcWindow") and end == "top" and lo[2] >= UPPER_FINISHED_FLOOR_HEIGHT:
                # Keep head labels beneath the rising gable rather than over its roof slope.
                horizontal = float(edge-outward*.35)
                label_side = "right" if side == "left" else "left"
            mark(horizontal, float(z), f"{filling.Name} opening {end} level",
                 side=label_side, leader=float(edge))

    if name == "pohled_zapad":
        terrain_levels = ((0., TERRAIN_STREET_WEST_ELEVATION, "Street terrain"),
                          (HOUSE_DEPTH, TERRAIN_GARDEN_WEST_ELEVATION, "Garden terrain"),
                          (*terrain_profile[-1], "Uphill terrain"))
    elif name == "pohled_ulice":
        terrain_levels = ((0., TERRAIN_STREET_EAST_ELEVATION, "East terrain"),
                          (HOUSE_WIDTH, TERRAIN_STREET_WEST_ELEVATION, "West terrain"),
                          (*terrain_profile[0], "Uphill terrain"))
    else:
        terrain_levels = ()
    for horizontal, elevation, label in terrain_levels:
        side = "left" if horizontal < (HOUSE_DEPTH if axis == 1 else HOUSE_WIDTH)/2 else "right"
        mark(horizontal, earth_to_z(elevation), f"{label} level", side=side)


def add_exterior_view(name, camera, direction, *, drawing_name=None,
                      scale=POHLEDY_SCALE, street_uphill_endpoint=None, elevation_marks=False):
    """Create a complete elevation for the shared exterior-view sheet."""
    if name == "pohled_ulice":
        # The relocated outdoor unit projects beyond the old camera plane.
        # Keep the whole casing in front of the camera in both street views.
        pump_y = sewer_fixture_center(heat_pump)[1]
        camera = (camera[0], min(camera[1], pump_y-HEAT_PUMP_SIZE[1]/2-.5))
    view_top = max(roof_tiles_top_z, chimney.storey.elevation+chimney.end_height)
    terrain_profile = list(TERRAIN_PROFILES[name])
    radius = 6.5
    if name == "pohled_zapad":
        stone_wall_y0 = HOUSE_DEPTH+WEST_STONE_WALL_DISTANCE
        stone_wall_y1 = stone_wall_y0+WEST_STONE_WALL_WIDTH
        # Flat garden terrain to the far wall face, then a vertical rise and
        # the uphill ground behind the wall. Repeated Y marks the vertical face.
        uphill_end_y = stone_wall_y1+WEST_STONE_WALL_TERRAIN_LENGTH
        uphill_end_elevation = WEST_STONE_WALL_TOP_ELEVATION+math.tan(
            math.radians(WEST_STONE_WALL_TERRAIN_SLOPE_DEGREES)
        )*WEST_STONE_WALL_TERRAIN_LENGTH
        terrain_profile[-1:] = [
            (stone_wall_y1, TERRAIN_GARDEN_WEST_ELEVATION),
            (stone_wall_y1, WEST_STONE_WALL_TOP_ELEVATION),
            (uphill_end_y, uphill_end_elevation),
        ]
        y_min, y_max = terrain_profile[0][0], terrain_profile[-1][0]
        camera = (camera[0], (y_min+y_max)/2)
        radius = max(radius, (y_max-y_min)/2)
        view_top = max(view_top, earth_to_z(uphill_end_elevation))
    elif name == "pohled_zahrada":
        # East is X<0, on the right of this view. Read the raised terrain
        # from east to west so the vertical step retains the profile order.
        wall_east_x = -STONE_WALL_SIDE_OVERHANG
        uphill_end_x = wall_east_x-EAST_STONE_WALL_TERRAIN_LENGTH
        uphill_end_elevation = WEST_STONE_WALL_TOP_ELEVATION+math.tan(
            math.radians(EAST_STONE_WALL_TERRAIN_SLOPE_DEGREES)
        )*EAST_STONE_WALL_TERRAIN_LENGTH
        terrain_profile[:1] = [
            (uphill_end_x, uphill_end_elevation),
            (wall_east_x, WEST_STONE_WALL_TOP_ELEVATION),
            (wall_east_x, TERRAIN_GARDEN_EAST_ELEVATION),
        ]
        x_min, x_max = terrain_profile[0][0], terrain_profile[-1][0]
        radius = max(radius, (x_max-x_min)/2)
        view_top = max(view_top, earth_to_z(uphill_end_elevation))
        # Look toward the house from beyond the retaining wall.
        camera = ((x_min+x_max)/2, HOUSE_DEPTH+WEST_STONE_WALL_DISTANCE+WEST_STONE_WALL_WIDTH+1)
    elif name == "pohled_ulice":
        # The east wall is left of the house in the street elevation.
        street_wall_x1 = -STREET_STONE_WALL_DISTANCE
        street_wall_x0 = street_wall_x1-STREET_STONE_WALL_WIDTH
        uphill_end_x = street_wall_x0-STREET_STONE_WALL_TERRAIN_LENGTH
        uphill_end_elevation = STREET_STONE_WALL_TOP_ELEVATION+math.tan(
            math.radians(STREET_STONE_WALL_TERRAIN_SLOPE_DEGREES)
        )*STREET_STONE_WALL_TERRAIN_LENGTH
        if street_uphill_endpoint is not None:
            uphill_end_x, uphill_end_elevation = street_uphill_endpoint
        # Both access pockets follow the construction openings, including the
        # clearance around the pedestrian door's narrower leaf.
        street_access_ranges = []
        for label, opening, width in (
            ("Garage", garage_front_opening, garage_front_door.OverallWidth),
            ("S.05 entrance", basement_s05_front_door.FillsVoids[0].RelatingOpeningElement,
             BASEMENT_OPENING_WIDTH),
        ):
            matrix = ifcopenshell.util.placement.get_local_placement(opening.ObjectPlacement)
            ends = sorted(float((matrix @ np.array((x, 0, 0, 1)))[0]) for x in (0, width))
            street_access_ranges.append((label, *ends))
        street_access_ranges.sort(key=lambda item: item[1])

        def street_earth_at(x):
            return TERRAIN_STREET_EAST_ELEVATION+(x/HOUSE_WIDTH)*(
                TERRAIN_STREET_WEST_ELEVATION-TERRAIN_STREET_EAST_ELEVATION
            )

        terrain_profile = [
            (uphill_end_x, uphill_end_elevation),
            (street_wall_x0, STREET_STONE_WALL_TOP_ELEVATION),
            (street_wall_x0, TERRAIN_STREET_EAST_ELEVATION),
            (0.0, TERRAIN_STREET_EAST_ELEVATION),
        ]
        for access_label, x0, x1 in street_access_ranges:
            access_room = "S.03" if access_label == "Garage" else "S.04"
            access_floor_elevation = (GROUND_FINISHED_FLOOR_ELEVATION-GROUND_FLOOR_THICKNESS
                                      +BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS[access_room])
            terrain_profile.extend((
                (x0, street_earth_at(x0)),
                (x0, access_floor_elevation),
                (x1, access_floor_elevation),
                (x1, street_earth_at(x1)),
            ))
        terrain_profile.extend((
            (HOUSE_WIDTH, TERRAIN_STREET_WEST_ELEVATION),
            (HOUSE_WIDTH+2.0, TERRAIN_STREET_WEST_ELEVATION),
        ))
        x_min, x_max = terrain_profile[0][0], terrain_profile[-1][0]
        camera = ((x_min+x_max)/2, camera[1])
        radius = max(radius, (x_max-x_min)/2)
        view_top = max(view_top, earth_to_z(uphill_end_elevation))
    elif name == "pohled_vychod":
        # Looking along +X, garden (+Y) is left and street (-Y) is right.
        east_house_left_y = HOUSE_DEPTH+FACADE_INSULATION_THICKNESS+FACADE_THICKNESS
        east_house_right_y = -FACADE_INSULATION_THICKNESS-FACADE_THICKNESS
        east_wall_left_y = east_house_left_y+EAST_VIEW_STONE_WALL_OVERHANG
        east_wall_right_y = east_house_right_y-EAST_VIEW_STONE_WALL_OVERHANG
        east_wall_bottom_z = foundation_normal_footing_bottom_z-.1
        camera = (camera[0], (east_wall_left_y+east_wall_right_y)/2)
        radius = max(radius, (east_wall_left_y-east_wall_right_y)/2+.1)
        view_top = max(view_top, earth_to_z(EAST_VIEW_STONE_WALL_LEFT_ELEVATION),
                       earth_to_z(EAST_VIEW_STONE_WALL_RIGHT_ELEVATION))
    view_bottom = (east_wall_bottom_z if name == "pohled_vychod"
                   else min(earth_to_z(height) for _, height in terrain_profile)-.4)
    drawing = house.add_drawing(
        drawing_name or name, x=camera[0], y=camera[1], z=(view_bottom+view_top)/2,
        radius=max(radius, (view_top-view_bottom)/2+.5)+(1.6 if elevation_marks else 0),
        view="elevation", direction=direction,
        storeys=[foundation, basement, basement_ceiling_storey, ground, ceiling_storey, upper, facade_storey, rainwater_storey,
                 *roof_layer_storeys.values()],
        door_annotations=False, automatic_plan_annotations=False,
        doors_closed=True, surface_fills=True,
        scale=scale,
    )
    if name != "pohled_vychod":
        drawing.add_terrain(terrain_profile, earth_to_z=earth_to_z)
    if name == "pohled_zapad":
        garden_facade_y = HOUSE_DEPTH+FACADE_INSULATION_THICKNESS+FACADE_THICKNESS
        drawing.add_rectangle(
            (garden_facade_y+WEST_BACKGROUND_WALL_HOUSE_GAP, earth_to_z(TERRAIN_GARDEN_WEST_ELEVATION)),
            (stone_wall_y0, earth_to_z(WEST_STONE_WALL_TOP_ELEVATION)),
            pattern="stone-wall-background", color="#d0d0d0", background=True,
            name="West background connecting stone wall",
        )
        drawing.add_rectangle(
            (stone_wall_y0, earth_to_z(TERRAIN_GARDEN_WEST_ELEVATION)),
            (stone_wall_y1, earth_to_z(WEST_STONE_WALL_TOP_ELEVATION)),
            pattern="stone-wall", name="Garden stone wall",
        )
    elif name == "pohled_zahrada":
        drawing.add_rectangle(
            (-STONE_WALL_SIDE_OVERHANG, earth_to_z(TERRAIN_GARDEN_WEST_ELEVATION)),
            (HOUSE_WIDTH+STONE_WALL_SIDE_OVERHANG, earth_to_z(WEST_STONE_WALL_TOP_ELEVATION)),
            pattern="stone-wall", name="Garden stone wall front",
        )
    elif name == "pohled_ulice":
        add_heat_pump_front_symbol(drawing)
        if SHOW_STREET_BACKGROUND_STONE_WALL:
            background_ground_z = ground.elevation+entrance_stairs.start_height-STREET_BACKGROUND_TERRAIN_BELOW_STAIRS
            east_facade_x = -FACADE_INSULATION_THICKNESS-FACADE_THICKNESS-STREET_BACKGROUND_WALL_HOUSE_GAP
            drawing.add_polygon(
                (
                    (street_wall_x1, background_ground_z),
                    (east_facade_x, background_ground_z),
                    (east_facade_x, earth_to_z(WEST_STONE_WALL_TOP_ELEVATION)),
                    (street_wall_x1, earth_to_z(STREET_STONE_WALL_TOP_ELEVATION)),
                ),
                pattern="stone-wall-background", color="#d0d0d0", background=True,
                name="Street background connecting stone wall",
            )
            west_facade_x = HOUSE_WIDTH+FACADE_INSULATION_THICKNESS+FACADE_THICKNESS
            drawing.add_rectangle(
                (west_facade_x+STREET_BACKGROUND_WALL_HOUSE_GAP, background_ground_z),
                (west_facade_x+STREET_BACKGROUND_WALL_WEST_EXTENT, earth_to_z(WEST_STONE_WALL_TOP_ELEVATION)),
                pattern="stone-wall-background", color="#d0d0d0", background=True,
                name="Street background west stone wall",
            )
            for x0, x1 in (
                (street_wall_x1, east_facade_x),
                (west_facade_x+STREET_BACKGROUND_WALL_HOUSE_GAP,
                 west_facade_x+STREET_BACKGROUND_WALL_WEST_EXTENT),
            ):
                drawing.add_terrain(
                    ((x0, background_ground_z), (x1, background_ground_z)),
                    background=True, opacity=0.2, line_width=0.2,
                )
        drawing.add_rectangle(
            (street_wall_x0, earth_to_z(TERRAIN_STREET_EAST_ELEVATION)),
            (street_wall_x1, earth_to_z(STREET_STONE_WALL_TOP_ELEVATION)),
            pattern="stone-wall", name="Street east stone wall",
        )
        for label, opening_x0, opening_x1 in street_access_ranges:
            access_room = "S.03" if label == "Garage" else "S.04"
            access_floor_elevation = (GROUND_FINISHED_FLOOR_ELEVATION-GROUND_FLOOR_THICKNESS
                                      +BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS[access_room])
            for side, x0, x1 in (
                ("east", opening_x0-GARAGE_RETAINING_WALL_WIDTH, opening_x0),
                ("west", opening_x1, opening_x1+GARAGE_RETAINING_WALL_WIDTH),
            ):
                drawing.add_rectangle(
                    (x0, earth_to_z(access_floor_elevation)),
                    (x1, earth_to_z(GARAGE_RETAINING_WALL_TOP_ELEVATION)),
                    pattern="stone-wall", name=f"{label} retaining wall {side}",
                )
    elif name == "pohled_vychod":
        drawing.add_polygon(
            (
                (east_wall_left_y, earth_to_z(EAST_VIEW_STONE_WALL_LEFT_ELEVATION)),
                (east_house_left_y, earth_to_z(EAST_VIEW_STONE_WALL_LEFT_ELEVATION)),
                (east_wall_right_y, earth_to_z(EAST_VIEW_STONE_WALL_RIGHT_ELEVATION)),
                (east_wall_right_y, east_wall_bottom_z),
                (east_wall_left_y, east_wall_bottom_z),
            ),
            pattern="stone-wall", name="East stone wall",
        )
    if elevation_marks:
        add_exterior_elevation_marks(drawing, name, terrain_profile)
    return drawing


if "sousede" in sys.argv:
    from neighbour_comparison import render_comparison
    render_comparison(
        width=HOUSE_WIDTH,
        floor_z=ground.elevation+GROUND_FLOOR_THICKNESS,floor_bpv=GROUND_FINISHED_FLOOR_ELEVATION,
        top_z=max(roof_tiles_top_z,chimney.storey.elevation+chimney.end_height),
        street_terrain=TERRAIN_PROFILES["pohled_ulice"],
        create_view=lambda **options: add_exterior_view(
            "pohled_ulice",(HOUSE_WIDTH/2,-ROOF_GABLE_OVERHANG-1),(0,1,0),
            drawing_name="comparison_front",**options,
        ),
        output=WORK_DIR / "sousede.svg",pdf=PDF_SOUSEDI,
    )

if "pohledy" in sys.argv:
    pohledy_sheet = DrawingSheet(paper="A3", orientation="landscape")
    for name, title, camera, direction, x, y in (
        ("pohled_zapad", "Pohled - Západ", (west_eave_x+1, HOUSE_DEPTH/2), (-1, 0, 0), .30, .35),
        ("pohled_ulice", "Pohled - Ulice", (HOUSE_WIDTH/2, -ROOF_GABLE_OVERHANG-1), (0, 1, 0), .67, .35),
        ("pohled_zahrada", "Pohled - Zahrada", (HOUSE_WIDTH/2, HOUSE_DEPTH+ROOF_GABLE_OVERHANG+1), (0, -1, 0), .65, .75),
        ("pohled_vychod", "Pohled - Východ", (east_eave_x-1, HOUSE_DEPTH/2), (1, 0, 0), .30, .75),
    ):
        view = add_exterior_view(name, camera, direction, elevation_marks=True)
        pohledy_sheet.add(view, x=x, y=y, title=title, tables=False)
    pohledy_sheet.render(WORK_DIR / "pohledy.svg", pdf=PDF_POHLEDY)


# Schematic: horizontal layout is arbitrary; heights follow the model.
if "kanal" in sys.argv or "kanal_schematic" in sys.argv:
    sewer_schematic_datum = ground.elevation+GROUND_FLOOR_THICKNESS
    sewer_schematic_roof_height = roof_tiles_top_z-sewer_schematic_datum
    sewer_schematic_ground_ceiling = ceiling_storey.elevation-CEILING_PLASTER_THICKNESS-sewer_schematic_datum
    sewer_schematic_upper_floor = UPPER_FINISHED_FLOOR_HEIGHT-sewer_schematic_datum
    sewer_schematic_basement_floor = BASEMENT_FINISHED_FLOOR_HEIGHT-sewer_schematic_datum
    sewer_schematic_basement_ceiling = BASEMENT_FINISHED_CEILING_Z-sewer_schematic_datum
    sewer_schematic_levels = (
        ("Suterén - hotová podlaha", sewer_schematic_basement_floor),
        ("Suterén - hotový podhled", sewer_schematic_basement_ceiling),
        ("Přízemí - hotová podlaha", 0.0),
        ("Přízemí - hotový podhled", sewer_schematic_ground_ceiling),
        ("Podkroví - hotová podlaha", sewer_schematic_upper_floor),
        ("Podkroví - vodorovný podhled Fermacell", FLAT_GYPSUM_PLASTERBOARD_BOTTOM_Z-sewer_schematic_datum),
        ("Střecha - horní líc krytiny", sewer_schematic_roof_height),
    )
    sewer_schematic_line_start, sewer_schematic_line_end = -1.0, 12.0
    sewer_schematic_stack_x = (sewer_schematic_line_start+sewer_schematic_line_end)/2
    sewer_schematic_stack_bottom = sewer_schematic_basement_ceiling-0.10
    sewer_schematic_stack_top = sewer_schematic_roof_height+0.30
    # Spread the ground-floor symbols to the right for legibility. Their X
    # spacing is schematic; the collector's fall uses the actual plan run.
    sewer_schematic_ground_plan = sewer_plan_layout()
    sewer_schematic_ground_toilet_x = sewer_schematic_stack_x+.8
    sewer_schematic_shower_x = sewer_schematic_stack_x+1.9
    sewer_schematic_ground_basin_x = sewer_schematic_stack_x+3.1
    sewer_schematic_ground_kitchen_x = sewer_schematic_stack_x+4.5
    sewer_schematic_ground_branch_slope = 0.03
    sewer_schematic_ground_run = math.dist(
        sewer_schematic_ground_plan["upper_drop"], sewer_schematic_ground_plan["bathroom_drop"],
    )
    sewer_schematic_ground_wc_connection_z = (
        -.10-sewer_schematic_ground_run*sewer_schematic_ground_branch_slope
    )
    # Centre the 45-degree offset between the finished floors, then continue
    # vertically through the WC/greywater junctions and the basement ceiling.
    sewer_schematic_ground_offset_mid_z = sewer_schematic_upper_floor/2
    sewer_schematic_ground_offset_drop = sewer_schematic_ground_toilet_x-sewer_schematic_stack_x
    sewer_schematic_ground_branch_z = (
        sewer_schematic_ground_offset_mid_z+sewer_schematic_ground_offset_drop/2
    )
    sewer_schematic_ground_offset_end_z = (
        sewer_schematic_ground_offset_mid_z-sewer_schematic_ground_offset_drop/2
    )
    sewer_schematic_ground_toilet_symbol_x = sewer_schematic_ground_toilet_x-.35
    sewer_schematic_basement_slope = 0.03
    sewer_schematic_basement_run = math.dist(
        sewer_schematic_ground_plan["bathroom_drop"], sewer_schematic_ground_plan["outlet"],
    )
    sewer_schematic_merge_x = sewer_schematic_ground_toilet_x-sewer_schematic_basement_run
    sewer_schematic_merge_z = (sewer_schematic_stack_bottom
                               -sewer_schematic_basement_run*sewer_schematic_basement_slope)
    # Pipe axis below the lowered front footing, coordinated with IS01.
    sewer_schematic_outlet_z = (
        FOUNDATION_FOOTING_BOTTOM_Z-FOUNDATION_STREET_STEP_DROP
        -PIPE_CLEARANCE_BELOW_FOOTING-PIPE_OUTSIDE_DIAMETER/2-GROUND_FLOOR_THICKNESS
    )
    sewer_schematic_bottom = min(sewer_schematic_outlet_z, *(height for _, height in sewer_schematic_levels))
    sewer_schematic_top = sewer_schematic_stack_top+0.60
    sewer_schematic = house.add_drawing(
        "kanal_schematic",
        x=(sewer_schematic_line_start+sewer_schematic_line_end)/2,
        y=(sewer_schematic_bottom+sewer_schematic_top)/2,
        z=1.0,
        radius=max((sewer_schematic_line_end-sewer_schematic_line_start)/2+0.5,
                   (sewer_schematic_top-sewer_schematic_bottom)/2+0.7),
        storeys=[], door_annotations=False, automatic_plan_annotations=False,
    )
    for label, height in sewer_schematic_levels:
        sewer_schematic.add_line(
            (sewer_schematic_line_start, height), (sewer_schematic_line_end, height),
            color="black", line_width=0.1, name=label,
        )
    for label, height in (
        ("Suterén", sewer_schematic_basement_floor),
        ("Přízemí", 0.0),
        ("Podkroví", sewer_schematic_upper_floor),
        ("Střecha", sewer_schematic_roof_height),
    ):
        sewer_schematic.add_text(
            (sewer_schematic_line_start, height+0.2), f"{label} {round(height*1000)} mm",
            alignment="left", font_size=2.5, name=f"Schematic {label} height label",
        )
    sewer_schematic.add_line(
        (sewer_schematic_stack_x, sewer_schematic_ground_branch_z),
        (sewer_schematic_stack_x, sewer_schematic_stack_top),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Schematic DN100 stack",
    )
    sewer_schematic.add_roof_vent(
        x=sewer_schematic_stack_x, z=sewer_schematic_stack_top,
        identifier="Odvětrání", name="Schematic roof vent",
    )
    sewer_schematic.add_text(
        (sewer_schematic_stack_x-0.6, sewer_schematic_ground_branch_z+.20),
        "DN100", font_size=2.5, name="Schematic DN100 label",
    )
    sewer_schematic_branch_start_z = sewer_schematic_ground_ceiling-0.10
    sewer_schematic_branch_slope = 0.03
    sewer_schematic_branch_length = 4.0
    sewer_schematic_fixture_z = sewer_schematic_upper_floor+0.65
    sewer_schematic.add_line(
        (sewer_schematic_stack_x, sewer_schematic_branch_start_z),
        (sewer_schematic_stack_x+sewer_schematic_branch_length,
         sewer_schematic_branch_start_z+sewer_schematic_branch_length*sewer_schematic_branch_slope),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Schematic 3 percent branch",
    )
    sewer_schematic.add_washing_machine_connection(
        x=sewer_schematic_stack_x+3.0, z=sewer_schematic_fixture_z,
        name="Schematic washing machine connection",
    )
    sewer_schematic.add_basin(
        x=sewer_schematic_stack_x+4.0, z=sewer_schematic_fixture_z,
        outlet_length=0.10, name="Schematic basin",
    )
    for distance, outlet_z, name in (
        (3.0, sewer_schematic_fixture_z, "Washing machine branch connection"),
        (4.0, sewer_schematic_fixture_z-0.10, "Basin branch connection"),
    ):
        fixture_x = sewer_schematic_stack_x+distance
        sewer_schematic.add_line(
            (fixture_x, sewer_schematic_branch_start_z+distance*sewer_schematic_branch_slope),
            (fixture_x, outlet_z), color="orange", line_width=SEWER_LINE_WIDTH,
            name=name,
        )
    sewer_schematic_left_start_z = sewer_schematic_upper_floor-0.10
    sewer_schematic_left_slope = 0.03
    sewer_schematic_left_length = 1.7
    sewer_schematic.add_line(
        (sewer_schematic_stack_x, sewer_schematic_left_start_z),
        (sewer_schematic_stack_x-sewer_schematic_left_length,
         sewer_schematic_left_start_z+sewer_schematic_left_length*sewer_schematic_left_slope),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Schematic left 3 percent branch",
    )
    sewer_schematic.add_toilet(
        x=sewer_schematic_stack_x-0.5, z=sewer_schematic_upper_floor+0.20,
        name="Schematic toilet",
    )
    # Preserve the connection height even where the kitchen symbols overlap.
    sewer_schematic_dishwasher_distance = 1.0
    sewer_schematic_dishwasher_x = sewer_schematic_stack_x-sewer_schematic_dishwasher_distance
    sewer_schematic_dishwasher_z = sewer_schematic_upper_floor+0.65
    sewer_schematic_dishwasher = sewer_schematic.add_washing_machine_connection(
        x=sewer_schematic_dishwasher_x, z=sewer_schematic_dishwasher_z,
        identifier="Myčka", name="Schematic dishwasher connection",
    )
    sewer_schematic_sink_pipe_x = sewer_schematic_stack_x-1.7
    sewer_schematic_sink_z = sewer_schematic_upper_floor+0.65
    sewer_schematic_sink_symbol_shift = 0.25
    sewer_schematic.add_sink(
        x=sewer_schematic_sink_pipe_x-sewer_schematic_sink_symbol_shift,
        z=sewer_schematic_sink_z, outlet_length=0, name="Schematic sink",
    )
    # The pipe and outlet stay fixed, meeting the shifted symbol's flat bottom.
    sewer_schematic.add_line(
        (sewer_schematic_sink_pipe_x, sewer_schematic_sink_z-0.10),
        (sewer_schematic_sink_pipe_x, sewer_schematic_sink_z),
        color="black", name="Schematic sink fixed outlet",
    )
    # Place the dishwasher caption beside its connector, clear of the sink bowl.
    dishwasher_caption = house.model.by_guid(ifcopenshell.util.element.get_pset(
        sewer_schematic_dishwasher, "BBIM_SanitarySymbol", "IdentifierAnnotation",
    ))
    dishwasher_caption_point = (sewer_schematic_dishwasher_x+0.45, sewer_schematic_dishwasher_z+0.24+0.30)
    dishwasher_caption_matrix = ifcopenshell.util.placement.get_local_placement(dishwasher_caption.ObjectPlacement)
    dishwasher_caption_matrix[:2, 3] = dishwasher_caption_point
    ifcopenshell.api.geometry.edit_object_placement(
        house.model, product=dishwasher_caption, matrix=dishwasher_caption_matrix, is_si=True,
    )
    caption_appearance = ifcopenshell.util.element.get_pset(dishwasher_caption, "EPset_Annotation")
    ifcopenshell.api.pset.edit_pset(
        house.model, pset=house.model.by_id(caption_appearance["id"]),
        properties={"Classes": caption_appearance["Classes"].replace("drawing-text-size-2p5", "drawing-text-size-2p2")},
    )
    caption_data = ifcopenshell.util.element.get_pset(dishwasher_caption, "BBIM_DrawingText")
    ifcopenshell.api.pset.edit_pset(
        house.model, pset=house.model.by_id(caption_data["id"]),
        properties={"Point": json.dumps(dishwasher_caption_point), "FontSize": 2.2},
    )
    for distance, outlet_z, name in (
        (0.5, sewer_schematic_upper_floor+0.20, "Toilet branch connection"),
        (sewer_schematic_dishwasher_distance, sewer_schematic_dishwasher_z, "Dishwasher branch connection"),
        (1.7, sewer_schematic_sink_z-0.10, "Sink branch connection"),
    ):
        fixture_x = sewer_schematic_stack_x-distance
        sewer_schematic.add_line(
            (fixture_x, sewer_schematic_left_start_z+distance*sewer_schematic_left_slope),
            (fixture_x, outlet_z), color="orange", line_width=SEWER_LINE_WIDTH,
            name=name,
        )
    # All ground fixtures join the right-going collector in the floor
    # build-up; its only basement penetration is at the WC connection.
    sewer_schematic_ground_front_y = sewer_schematic_ground_plan["temporary_kitchen"][1]
    sewer_schematic_ground_greywater_run = (
        abs(sewer_schematic_ground_plan["bathroom_drop"][1]-sewer_schematic_ground_front_y)
        +abs(sewer_schematic_ground_plan["bathroom_drop"][0]
             -sewer_schematic_ground_plan["temporary_kitchen"][0])
    )
    def ground_schematic_connection_z(x):
        if x <= sewer_schematic_ground_toilet_x:
            return sewer_schematic_ground_wc_connection_z
        # Beyond the WC the shower/basin/kitchen drain back left to its drop.
        fraction = (x-sewer_schematic_ground_toilet_x)/(
            sewer_schematic_ground_kitchen_x-sewer_schematic_ground_toilet_x
        )
        return sewer_schematic_ground_wc_connection_z+fraction*(
            sewer_schematic_ground_greywater_run*sewer_schematic_ground_branch_slope
        )

    sewer_schematic.add_line(
        (sewer_schematic_stack_x, sewer_schematic_ground_branch_z),
        (sewer_schematic_ground_toilet_x, sewer_schematic_ground_offset_end_z),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Ground incoming 45 degree offset",
    )
    sewer_schematic.add_line(
        (sewer_schematic_ground_toilet_x, sewer_schematic_ground_offset_end_z),
        (sewer_schematic_ground_toilet_x, sewer_schematic_ground_wc_connection_z),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Ground incoming vertical to WC junction",
    )
    sewer_schematic.add_line(
        (sewer_schematic_ground_toilet_x, sewer_schematic_ground_wc_connection_z),
        (sewer_schematic_ground_kitchen_x,
         ground_schematic_connection_z(sewer_schematic_ground_kitchen_x)),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Ground greywater collector to WC drop",
    )
    sewer_schematic.add_toilet(
        x=sewer_schematic_ground_toilet_symbol_x, z=0.20, name="Schematic ground toilet",
    )
    # Draw the WC beside the stack so the continuing vertical does not pass
    # through its bowl. Its short branch falls towards the stack.
    sewer_schematic.add_line(
        (sewer_schematic_ground_toilet_symbol_x, .20),
        (sewer_schematic_ground_toilet_x,
         .20-(sewer_schematic_ground_toilet_x-sewer_schematic_ground_toilet_symbol_x)
         *sewer_schematic_ground_branch_slope),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Ground toilet branch to stack",
    )
    sewer_schematic.add_basin(
        x=sewer_schematic_ground_basin_x, z=0.65,
        outlet_length=0.10, name="Schematic ground basin",
    )
    for fixture_x, outlet_z, name in (
        (sewer_schematic_ground_basin_x, 0.65-0.10, "Ground basin"),
        (sewer_schematic_ground_kitchen_x, 0.65, "Ground temporary kitchen preparation"),
    ):
        sewer_schematic.add_line(
            (fixture_x, ground_schematic_connection_z(fixture_x)), (fixture_x, outlet_z),
            color="orange", line_width=SEWER_LINE_WIDTH, name=f"{name} vertical connection",
        )
    sewer_schematic.add_line(
        (sewer_schematic_ground_kitchen_x-.10, .65), (sewer_schematic_ground_kitchen_x+.10, .65),
        color="black", name="Ground temporary kitchen capped connection",
    )
    sewer_schematic.add_text(
        (sewer_schematic_ground_kitchen_x, 1.05), "Příprava\nkuchyně", font_size=2.0,
        name="Ground temporary kitchen preparation label",
    )
    sewer_schematic_shower_z = 0.03
    sewer_schematic_shower_width = 0.90
    # Centre the tray and its drain at the specified horizontal offset.
    sewer_schematic.add_shower(
        x=sewer_schematic_shower_x+sewer_schematic_shower_width/2,
        z=sewer_schematic_shower_z, width=sewer_schematic_shower_width,
        name="Schematic ground shower",
    )
    sewer_schematic.add_line(
        (sewer_schematic_shower_x, sewer_schematic_shower_z),
        (sewer_schematic_shower_x, ground_schematic_connection_z(sewer_schematic_shower_x)),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Ground shower to shared collector",
    )
    sewer_schematic.add_line(
        (sewer_schematic_ground_toilet_x, sewer_schematic_ground_wc_connection_z),
        (sewer_schematic_ground_toilet_x, sewer_schematic_stack_bottom),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Ground shared WC drop to basement",
    )
    sewer_schematic.add_line(
        (sewer_schematic_ground_toilet_x, sewer_schematic_stack_bottom),
        (sewer_schematic_merge_x, sewer_schematic_merge_z),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Shared basement collector",
    )
    sewer_schematic.add_line(
        (sewer_schematic_merge_x, sewer_schematic_merge_z),
        (sewer_schematic_merge_x, sewer_schematic_outlet_z),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Combined basement outlet",
    )
    for name, diameter, point in (
        ("Washing machine", 50, (sewer_schematic_stack_x+2.65, sewer_schematic_upper_floor+0.30)),
        ("Basin", 50, (sewer_schematic_stack_x+3.65, sewer_schematic_upper_floor+0.30)),
        ("Toilet", 100, (sewer_schematic_stack_x-0.5, sewer_schematic_left_start_z-0.45)),
        ("Dishwasher", 50, (sewer_schematic_dishwasher_x-0.25, sewer_schematic_upper_floor+0.05)),
        ("Sink", 50, (sewer_schematic_stack_x-2.05, sewer_schematic_upper_floor+0.30)),
        ("Ground toilet", 100,
         ((sewer_schematic_stack_x+sewer_schematic_ground_toilet_x)/2-.20, -0.30)),
        ("Ground basin", 50, (sewer_schematic_ground_basin_x+.35, 0.30)),
        ("Ground temporary kitchen", 50, (sewer_schematic_ground_kitchen_x+.35, 0.30)),
        ("Ground shower", 50, (sewer_schematic_shower_x-.35, -0.25)),
        ("Shared basement collector", 100,
         ((sewer_schematic_ground_toilet_x+sewer_schematic_merge_x)/2, sewer_schematic_merge_z-0.25)),
        ("Combined basement outlet", 160,
         (sewer_schematic_merge_x+0.45, (sewer_schematic_merge_z+sewer_schematic_outlet_z)/2)),
    ):
        label = sewer_schematic.add_text(
            point, f"DN{diameter}", font_size=2.2, name=f"Schematic {name} DN label",
        )
        appearance = ifcopenshell.util.element.get_pset(label, "EPset_Annotation")
        ifcopenshell.api.pset.edit_pset(
            house.model, pset=house.model.by_id(appearance["id"]),
            properties={"Classes": appearance["Classes"]+" fill-bg"},
        )
    sewer_schematic.render(WORK_DIR / "kanal.svg", pdf=PDF_KANAL)


if any(key in sys.argv for key in ("vetrani", "vetrani_basement", "vetrani_ground", "vetrani_upper")):
    import ventilation_schematic as vzt_schematic
    ventilation_scheme = vzt_schematic.layout(
        width=HOUSE_WIDTH, depth=HOUSE_DEPTH, garden_wall_y=GARDEN_ROOMS_WALL_Y,
        stair_wall_x=STAIRWAY_WALL_X, chimney_center=CHIMNEY_CENTER,
        chimney_size=CHIMNEY_SIZE, unit_center=basement_recuperation_center,
        unit_size=RECUPERATION_SIZE,
        upper_toilet_approach=((upper_technical_left_x+upper_technical_right_x)/2,
                               upper_toilet_end_back_y+.25),
    )


if "vetrani" in sys.argv or "vetrani_basement" in sys.argv:
    vetrani_basement = add_plumbing_plan(
        "vetrani_basement", basement, BASEMENT_FLOOR_THICKNESS+1.01, basement_room_floors,
    )
    add_basement_storage_vent_annotations(vetrani_basement)
    add_basement_garage_vent_annotation(vetrani_basement, callout=False)
    add_basement_transfer_vent_annotations(vetrani_basement)
    vetrani_basement.add_poly_line(
        tuple(basement_recuperation_service_region.exterior.coords),
        style="dashed", color="#ff8000", line_width=.20,
        foreground=True, name="Basement recuperation service space",
    )
    garage_vent = garage_ventilation_layout()
    fan_x, fan_y = garage_vent["fan"]
    inlet_x, inlet_y = garage_vent["inlet"]
    vetrani_basement.add_poly_line(
        ((fan_x+.30, fan_y), (fan_x-.85, fan_y)),
        color="red", line_width=.25, arrow_end=True, foreground=True,
        name="Garage V1 extract through east wall",
    )
    add_garage_fan_symbol(vetrani_basement)
    vetrani_basement.add_text((fan_x+.35, fan_y-.23),
                              f"{GARAGE_EXTRACT_FLOW_M3H:g} m³/h · Ø{GARAGE_EXTRACT_DIAMETER_M*1000:g}", font_size=2.5,
                              alignment="left", color="red", name="Garage extract flow")
    vetrani_basement.add_text(
        (fan_x+.35, fan_y-.44), f"osa +{round(garage_vent['height_above_floor']*1000, 3):.0f}",
        font_size=2.0, alignment="left", name="Garage extract center height",
    )
    vetrani_basement.add_poly_line(
        ((inlet_x-.25, inlet_y-.10), (inlet_x+.25, inlet_y-.10),
         (inlet_x+.25, inlet_y+.06), (inlet_x-.25, inlet_y+.06),
         (inlet_x-.25, inlet_y-.10)),
        color="blue", line_width=.20, foreground=True, name="Garage door inlet grille",
    )
    vetrani_basement.add_poly_line(
        ((inlet_x, inlet_y-.65), (inlet_x, inlet_y+.45)),
        color="blue", line_width=.25, arrow_end=True, foreground=True,
        name="Garage makeup air through door grille",
    )
    vzt_schematic.add_basement(vetrani_basement, ventilation_scheme)
    vzt_schematic.add_legend(vetrani_basement, basement=True)
    vetrani_basement.add_notes([
        "HERU 100 T EC-y2 v S.05; spodní hrana +800 mm, servis před čelem 800 mm.",
        "Schéma rozvodů, nikoli montážní trasy. S1 přívod / S2 odvod do 1.NP a 2.NP; DN200, 240/240 m³/h (boost 300/300).",
        "Sání a výfuk na zahradní straně, rozteč min. 3 m, sání min. 0,6 m nad terénem. Chladné trasy: izolace min. 50 mm s parotěsným povrchem.",
        "Suterén a garáž bez vyústek rekuperace. Přesné výšky, prostupy a tlumiče se koordinují při provádění.",
        f"V1: odtah garáže min. {GARAGE_EXTRACT_FLOW_M3H:g} m³/h, pod stropem zadní části východní stěny.",
        f"Trvalý přívod mřížkou dole ve vratech, volná plocha min. {GARAGE_INLET_FREE_AREA_M2*10000:g} cm².",
        f"V1 spínán světlem garáže; doběh {GARAGE_FAN_OVERRUN_MINUTES} min. Napájení FA17, 230 V.",
        "Dveře garáže do S.01 a S.04: samozavírač, obvodové i spodní těsnění, bez větrací mřížky.",
        "V1–V3: Ø125 mm, horní hrana 250 mm pod podhledem. V2/V3: 500 mm od líce stěny S.01–S.02, izolovaný těsný uzávěr, akustická vložka, kryt, spád ven.",
        "V4/V5: S.02–S.04 Ø125 mm; V4 ventilátor do S.04, V5 vratná mřížka. Samostatná cirkulace pro odvlhčování.",
    ])
    vetrani_basement.render(
        WORK_DIR / "vetrani_basement.svg", pdf=PDF_VETRANI_BASEMENT,
        stylesheet=equipment_plan_stylesheet(vetrani_basement, (basement_recuperation,)),
    )


if "vetrani" in sys.argv or "vetrani_ground" in sys.argv:
    vetrani_ground = add_plumbing_plan(
        "vetrani_ground", ground, 2.25, ground_room_floors,
        room_positions={chodba.room_id: (STAIRWAY_WALL_X+1., STAIR_UPPER_END_Y+.45)},
    )
    ground_ventilation_terminals = []
    for room in (pokoj1, pokoj2):
        x0, _, x1, garden_y = Polygon(room.outline).bounds
        west_of_center = (x0+x1)/2 < HOUSE_WIDTH/2
        position = (x1-.40 if west_of_center else x0+.40, garden_y-.40)
        ground_ventilation_terminals.append((room.room_id, position, 40))
        vetrani_ground.add_ventilation_symbol(
            position, "supply", name=f"Supply air {room.room_id}",
        )
        vetrani_ground.add_text(
            (position[0]+(-.38 if west_of_center else .38), position[1]), "+40",
            color="blue", font_size=2.5, alignment="right" if west_of_center else "left",
            name=f"Supply air {room.room_id} flow label",
        )
    room3_top_y = max(y for _, y in pokoj3.outline)
    room3_top_left_x = min(x for x, y in pokoj3.outline if abs(y-room3_top_y) < 1e-8)
    for room, position, flow, label, color, label_side in (
        (pokoj3, (room3_top_left_x+.40, room3_top_y-.40), "supply", "+40", "blue", 1),
        # Keep the extraction symbol clear of the console behind the door.
        (koupelna, (BATHROOM_LEFT_X+.55, BATHROOM_PARTITION_Y-.40), "extract", "-60", "red", 1),
    ):
        ground_ventilation_terminals.append((room.room_id, position, 40 if flow == "supply" else -60))
        vetrani_ground.add_ventilation_symbol(
            position, flow, name=f"{flow.title()} air {room.room_id}",
        )
        vetrani_ground.add_text(
            (position[0]+label_side*.38, position[1]), label,
            color=color, font_size=2.5, alignment="right" if label_side < 0 else "left",
            name=f"{flow.title()} air {room.room_id} flow label",
        )
    vzt_schematic.add_floor(vetrani_ground, ventilation_scheme, "ground", ground_ventilation_terminals)
    vetrani_ground.add_symbol_legend([
        ("ventilation_extract", "Odvod vzduchu"),
        ("ventilation_supply", "Přívod vzduchu"),
    ], line_width=.20)
    vzt_schematic.add_legend(vetrani_ground)
    vetrani_ground.add_notes([
        "Rekuperační jednotka je v 1.PP, místnost S.05; viz D.1.2.2-VZT-03.",
        "Schematické propojení, nikoli montážní trasy. Rozvody a rozdělovače pod stropem; výšky a prostupy při provádění.",
        "S1 přívod / S2 odvod DN200: z 1.PP 240/240, do 2.NP 120/180 m³/h.",
        "Prostupy S1/S2 do 2.NP přímo nad prostupy z 1.PP, bez vodorovného odskoku.",
        "R1-P: 3×Ø90; R1-O: 2×Ø90. K vyústce 40 m³/h 1×Ø90, k 60 m³/h 2×Ø90.",
    ])
    vetrani_ground.render(WORK_DIR / "vetrani_ground.svg", pdf=PDF_VETRANI_GROUND)


if "vetrani" in sys.argv or "vetrani_upper" in sys.argv:
    vetrani_upper = add_plumbing_plan(
        "vetrani_upper", upper, 1.20, upper_room_floors,
        room_positions={
            living_room.room_id: (3.5, 7),
            upper_toilet_room.room_id: ((upper_technical_left_x+upper_technical_right_x)/2,
                                        upper_toilet_end_front_y-.20),
            upper_hallway.room_id: (STAIR_LEFT_X+.45, STAIR_UPPER_END_Y+.30),
        },
    )
    upper_ventilation_terminals = []
    # Two extractions over the kitchen/front-wall area.
    for index, fraction in enumerate((1/3, 2/3), 1):
        position = (BWT+(STAIR_LEFT_X-BWT)*fraction, UPPER_FRONT_WALL_THICKNESS+.45)
        upper_ventilation_terminals.append((
            f"Front extraction {index}", position, -40, (position[0], position[1]+.38), "center",
        ))
    # Side supplies stay near the VPC; the middle supply sits by the garden wall.
    for index, fraction in enumerate((1/6, 1/2, 5/6), 1):
        supply_y = HOUSE_DEPTH-UPPER_BACK_WALL_THICKNESS-.40 if index == 2 else living_room_back_face_y+.40
        position = (BWT+(HOUSE_WIDTH-2*BWT)*fraction, supply_y)
        label_y = supply_y-.38 if index == 2 else supply_y+.38
        upper_ventilation_terminals.append((
            f"Garden living-room supply {index}", position, 40, (position[0], label_y), "center",
        ))
    washer = np.array(sewer_fixture_center(upper_washing_machine))
    # Above the washer in plan, offset left to clear the basin beside it.
    washer_extract = tuple(washer+(-.65, .60))
    bathroom_extract = (upper_toilet_outline.bounds[0]+.24, upper_toilet_outline.centroid.y)
    upper_ventilation_terminals.extend((
        ("Washing-machine extraction", washer_extract, -60,
         (washer_extract[0]-.38, washer_extract[1]), "right"),
        ("Bathroom extraction", bathroom_extract, -40,
         (upper_toilet_outline.bounds[2]-.08, bathroom_extract[1]), "right"),
    ))
    for name, position, airflow, label_position, alignment in upper_ventilation_terminals:
        flow = "supply" if airflow > 0 else "extract"
        color = "blue" if airflow > 0 else "red"
        vetrani_upper.add_ventilation_symbol(position, flow, name=name)
        vetrani_upper.add_text(
            label_position, f"{airflow:+d}", color=color, font_size=2.5,
            alignment=alignment, name=f"{name} flow label",
        )
    vzt_schematic.add_floor(
        vetrani_upper, ventilation_scheme, "upper",
        [(name, position, airflow) for name, position, airflow, _, _ in upper_ventilation_terminals],
    )
    vetrani_upper.add_symbol_legend([
        ("ventilation_extract", "Odvod vzduchu"),
        ("ventilation_supply", "Přívod vzduchu"),
    ], line_width=.20)
    vzt_schematic.add_legend(vetrani_upper)
    vetrani_upper.add_notes([
        "HERU v S.05; S1 přívod / S2 odvod DN200 přímo nad prostupy v 1.NP, 120/180 m³/h.",
        "Schematické propojení, nikoli montážní trasy. Rozdělovače v podhledu chodby; větve v instalačním prostoru podkroví.",
        "R2-P: 3×Ø90; R2-O: 5×Ø90. K vyústce 40 m³/h 1×Ø90, k 60 m³/h 2×Ø90.",
        "Přesné výšky, prostupy a tlumiče se koordinují při provádění.",
    ])
    vetrani_upper.render(WORK_DIR / "vetrani_upper.svg", pdf=PDF_VETRANI_UPPER)


if "vytapeni" in sys.argv or "vytapeni_basement" in sys.argv:
    vytapeni_basement = add_plumbing_plan(
        "vytapeni_basement", basement, BASEMENT_FLOOR_THICKNESS+1.01, basement_room_floors,
    )
    # The source is upstairs: show a projected outline and schematic connection.
    start = np.array(hydrobox_plan_point(-HYDROBOX_SIZE[0]/2-.05, 0.))
    vytapeni_basement.add_poly_line(
        hydrobox_plan_outline(), style="dashed", color="#ff8000", line_width=.25,
        foreground=True, name="Ground hydrobox projected on basement heating plan",
    )
    vytapeni_basement.add_text(
        tuple(start+(-.8, .25)), "Hydrobox (1.NP)", color="#ff8000", font_size=1.7,
        name="Ground hydrobox label on basement heating plan",
    )
    end = np.array(hallway_fan_coil_center)+(FAN_COIL_SIZE[1]/2, 0.)
    add_heating_connection_arrow(
        vytapeni_basement, start, start+(1.0, -.2), end+(.8, .3), end,
        name="Ground hydrobox connection to S.05 FCU",
    )
    vytapeni_basement.add_notes([
        "IVAR.SL DC600 pod horním ramenem suterénního schodiště.",
        "Jednotka vytápí S.05 a otevřené chodby 0.04 a 1.03.",
        "Návrhový průtok větve přibližně 215 l/h při spádu vody 5 K.",
        "Výpočtová potřeba otevřeného prostoru přibližně 1,25 kW při venkovní teplotě -15 °C.",
        "Kondenzát gravitačně přes stěnu do S.04 ke kanalizaci.",
    ])
    vytapeni_basement.render(
        WORK_DIR / "vytapeni_basement.svg", pdf=PDF_VYTAPENI_BASEMENT,
        stylesheet=equipment_plan_stylesheet(vytapeni_basement, (hallway_fan_coil,)),
    )


if "vytapeni" in sys.argv or "vytapeni_ground" in sys.argv:
    vytapeni_ground = add_plumbing_plan(
        "vytapeni_ground", ground, 2.0, ground_room_floors,
        room_positions={
            chodba.room_id: ((GROUND_STAIR_LEFT_X+HOUSE_WIDTH-BWT)/2-.30,
                            ENTRANCE_OPENING_AT+.23),
            koupelna.room_id: (BATHROOM_RIGHT_X-.65-.60,
                              BATHROOM_PARTITION_Y-BATHROOM_TOILET_SIDE_CLEARANCE-.55/2),
        },
    )
    vytapeni_ground.include_element(heat_pump)
    add_ground_heating_connections(vytapeni_ground)
    add_heating_buffer_projection(vytapeni_ground, color="#ff8000")
    heating_equipment = (*ground_fan_coils, bathroom_fan_coil, heat_pump,
                         bathroom_hydrobox, bathroom_water_heater, heating_buffer)
    vytapeni_ground.render(
        WORK_DIR / "vytapeni_ground.svg", pdf=PDF_VYTAPENI_GROUND,
        stylesheet=equipment_plan_stylesheet(vytapeni_ground, heating_equipment),
    )


if "vytapeni" in sys.argv or "vytapeni_upper" in sys.argv:
    vytapeni_upper = add_plumbing_plan(
        "vytapeni_upper", upper, 1.20, upper_room_floors,
        room_positions={
            living_room.room_id: (3.5, 7),
            upper_toilet_room.room_id: ((upper_technical_left_x+upper_technical_right_x)/2,
                                        upper_toilet_end_front_y-.20),
        },
    )
    # Dashed projection of the downstairs hydrobox, without another 3D unit.
    hydrobox = np.array(sewer_fixture_center(bathroom_hydrobox))
    hydrobox_outline = hydrobox_plan_outline()
    vytapeni_upper.add_poly_line(
        hydrobox_outline, style="dashed", color="#ff8000", line_width=.25,
        foreground=True, name="Ground hydrobox dashed projection on upper plan",
    )
    # Keep the projected downstairs label out of the upstairs WC symbol.
    hydrobox_projection_label = hydrobox+(-1.7, -1.2)
    vytapeni_upper.add_poly_line(
        (hydrobox_outline[0], tuple(hydrobox_projection_label+(.30, .25))),
        color="#ff8000", line_width=.10, foreground=True,
        name="Ground hydrobox projection label leader on upper plan",
    )
    vytapeni_upper.add_text(
        tuple(hydrobox_projection_label), "Hydrobox\n(1.NP)", font_size=1.7, color="#ff8000",
        name="Ground hydrobox projection label on upper plan",
    )
    start = np.array(hydrobox_plan_point(-HYDROBOX_SIZE[0]/2-.05, 0.))
    end = np.array(upper_fan_coil_center)-(0., LIVING_ROOM_FAN_COIL_SIZE[1]/2+.12)
    add_heating_connection_arrow(
        vytapeni_upper, start, start+(-1.2, .8), end+(.9, -.8), end,
        name="Ground hydrobox connection to upper FCU",
    )
    vytapeni_upper.render(
        WORK_DIR / "vytapeni_upper.svg", pdf=PDF_VYTAPENI_UPPER,
        stylesheet=equipment_plan_stylesheet(vytapeni_upper, upper_fan_coils),
    )


# `kanal` creates the schematic and all three plans; targets also run separately.
if {"kanal", "kanal_upper", "kanal_ground", "kanal_basement"}.intersection(sys.argv):
    sewer_layout = sewer_plan_layout()

if "kanal" in sys.argv or "kanal_upper" in sys.argv:
    kanal_upper = add_plumbing_plan(
        "kanal_upper", upper, 1.20, upper_room_floors,
        room_positions={
            living_room.room_id: (3.5, 7),
            upper_toilet_room.room_id: ((upper_technical_left_x+upper_technical_right_x)/2, upper_toilet_end_front_y-0.20),
        },
    )
    add_sewer_routes(kanal_upper, sewer_layout["upper_routes"])
    add_sewer_pipe_labels(kanal_upper, sewer_layout["upper_routes"], sewer_layout["upper_pipe_labels"], at_start=True)
    add_sewer_floor_change(kanal_upper, sewer_layout["upper_drop"], "to down", "Down to ground floor")
    add_sewer_floor_change(kanal_upper, sewer_layout["roof_vent"], "to up", "Roof vent up")
    kanal_upper.render(WORK_DIR / "kanal_upper.svg", pdf=PDF_KANAL_UPPER)

if "kanal" in sys.argv or "kanal_ground" in sys.argv:
    kanal_ground = add_plumbing_plan(
        "kanal_ground", ground, 2.25, ground_room_floors,
        room_positions={
            chodba.room_id: ((GROUND_STAIR_LEFT_X+HOUSE_WIDTH-BWT)/2-.30,
                            ENTRANCE_OPENING_AT+.23),
            koupelna.room_id: (BATHROOM_RIGHT_X-.65-.60,
                              BATHROOM_PARTITION_Y-BATHROOM_TOILET_SIDE_CLEARANCE-.55/2),
        },
    )
    add_sewer_routes(kanal_ground, sewer_layout["ground_routes"])
    add_sewer_pipe_labels(kanal_ground, sewer_layout["ground_routes"], sewer_layout["ground_pipe_labels"], at_start=True)
    # Riser arrows show continuation away from the circle, not water flow.
    add_sewer_floor_change(kanal_ground, sewer_layout["upper_drop"], "to up", "From upper floor")
    add_sewer_floor_change(kanal_ground, sewer_layout["bathroom_drop"], "to down", "Bathroom down to basement")
    kitchen_x, kitchen_y = sewer_layout["temporary_kitchen"]
    kanal_ground.add_poly_line(
        ((kitchen_x, kitchen_y-.06), (kitchen_x, kitchen_y+.06)),
        color="orange", line_width=SEWER_LINE_WIDTH, name="Temporary kitchen capped waste connection",
    )
    kanal_ground.add_text(
        (kitchen_x-.10, kitchen_y+.32), "Příprava kuchyně\nDN50", alignment="right", font_size=1.8,
        color="orange", name="Temporary kitchen waste preparation label",
    )
    kanal_ground.render(WORK_DIR / "kanal_ground.svg", pdf=PDF_KANAL_GROUND)

if "kanal" in sys.argv or "kanal_basement" in sys.argv:
    kanal_basement = add_plumbing_plan(
        "kanal_basement", basement, BASEMENT_FLOOR_THICKNESS+1.01, basement_room_floors,
    )
    add_sewer_routes(kanal_basement, sewer_layout["basement_routes"])
    add_sewer_pipe_labels(kanal_basement, sewer_layout["basement_routes"], sewer_layout["basement_pipe_labels"])
    add_sewer_floor_change(kanal_basement, sewer_layout["bathroom_drop"], "to up", "Bathroom from ground floor")
    add_sewer_floor_change(kanal_basement, sewer_layout["outlet"], "to down", "Drain down")
    outlet_x, outlet_y = sewer_layout["outlet"]
    kanal_basement.add_text(
        (outlet_x-0.6, outlet_y-0.2), "DN160", font_size=2.2,
        name="kanal_basement Drain down DN160",
    )
    kanal_basement.render(WORK_DIR / "kanal_basement.svg", pdf=PDF_KANAL_BASEMENT)


if "voda" in sys.argv or "voda_basement" in sys.argv:
    voda_basement = add_plumbing_plan(
        "voda_basement", basement, BASEMENT_FLOOR_THICKNESS+1.01, basement_room_floors,
    )
    voda_basement.add_line_legend([
        {"style": "solid", "color": "blue", "line_width": WATER_LINE_WIDTH,
         "description": "studená"},
    ])
    water_basement_entry, water_basement_riser = water_basement_layout()
    voda_basement.add_poly_line(
        [water_basement_entry, water_basement_riser],
        color="blue", line_width=WATER_LINE_WIDTH, name="Basement cold water route",
    )
    voda_basement.add_change_floor_symbol(
        *water_basement_entry, "from down", color="black", line_width=WATER_LINE_WIDTH,
        name="Basement water supply from below",
    )
    voda_basement.add_change_floor_symbol(
        *water_basement_riser, "to up", color="black", line_width=WATER_LINE_WIDTH,
        name="Basement water to ground floor",
    )
    voda_basement.render(WORK_DIR / "voda_basement.svg", pdf=PDF_VODA_BASEMENT)


if "voda" in sys.argv or "voda_ground" in sys.argv:
    voda_ground = add_plumbing_plan(
        "voda_ground", ground, 2.25, ground_room_floors,
        room_positions={
            chodba.room_id: ((GROUND_STAIR_LEFT_X+HOUSE_WIDTH-BWT)/2-.30,
                            ENTRANCE_OPENING_AT+.23),
            koupelna.room_id: (BATHROOM_RIGHT_X-.65-.60,
                              BATHROOM_PARTITION_Y-BATHROOM_TOILET_SIDE_CLEARANCE-.55/2),
        },
    )
    voda_ground.add_line_legend([
        {"style": "solid", "color": "red", "line_width": WATER_LINE_WIDTH,
         "description": "teplá"},
        {"style": "solid", "color": "blue", "line_width": WATER_LINE_WIDTH,
         "description": "studená"},
    ])
    water_temporary_kitchen_x = sewer_plan_layout()["temporary_kitchen"][0]
    water_bathroom_bottom_left = (water_temporary_kitchen_x, BWT+WATER_WALL_CLEARANCE)
    water_bathroom_bottom_right, water_ground_supply = water_basement_layout()
    water_bathroom_top_right, hot_water_top_right = water_riser_positions()
    voda_ground.add_poly_line(
        [water_bathroom_bottom_left, water_bathroom_bottom_right, water_bathroom_top_right],
        color="blue", line_width=WATER_LINE_WIDTH, foreground=True,
        name="Ground bathroom cold water route",
    )
    voda_ground.add_change_floor_symbol(
        *water_ground_supply, "from down", color="black", line_width=WATER_LINE_WIDTH,
        name="Ground water from basement",
    )
    voda_ground.add_change_floor_symbol(
        *water_bathroom_top_right, "to up", color="black", line_width=WATER_LINE_WIDTH,
        name="Ground water to upper floor",
    )
    hot_water_bottom_left = (water_temporary_kitchen_x,
                             water_bathroom_bottom_left[1]+WATER_HOT_ROUTE_OFFSET)
    hot_water_bottom_right = (water_bathroom_bottom_right[0]-WATER_HOT_ROUTE_OFFSET,
                              water_bathroom_bottom_right[1]+WATER_HOT_ROUTE_OFFSET)
    voda_ground.add_poly_line(
        [hot_water_bottom_left, hot_water_bottom_right, hot_water_top_right],
        color="red", line_width=WATER_LINE_WIDTH, foreground=True,
        name="Ground bathroom hot water route",
    )
    voda_ground.add_change_floor_symbol(
        *hot_water_top_right, "to up", color="black", line_width=WATER_LINE_WIDTH,
        name="Ground hot water to upper floor",
    )
    # Separate plan connections on the lower rim of the actual round tank.
    # This shows domestic cold supply / hot distribution, not its heating coil.
    water_tank_x, water_tank_y = sewer_fixture_center(bathroom_water_heater)
    water_tank_radius = DHW_TANK_SIZE[0]/2
    water_tank_connections = {}
    for kind, color, start, radial_x in (
        ("cold", "blue", water_bathroom_top_right, .65),
        ("hot", "red", hot_water_top_right, .15),
    ):
        end = (water_tank_x+water_tank_radius*radial_x,
               water_tank_y-water_tank_radius*math.sqrt(1-radial_x**2))
        water_tank_connections[kind] = end
        # Tee off the passing vertical run without doubling back from the riser.
        points = ((start[0], end[1]), end)
        voda_ground.add_poly_line(
            points, color=color, line_width=WATER_LINE_WIDTH, foreground=True,
            name=f"Ground {kind} water TUV connection",
        )
    for kind, color, point in (
        ("cold", "blue", water_bathroom_bottom_left),
        ("hot", "red", hot_water_bottom_left),
    ):
        voda_ground.add_poly_line(
            ((point[0], point[1]-.03), (point[0], point[1]+.03)),
            color=color, line_width=WATER_LINE_WIDTH, foreground=True,
            name=f"Temporary kitchen capped {kind} water connection",
        )
    voda_ground.add_text(
        (water_temporary_kitchen_x-.10, hot_water_bottom_left[1]+.40),
        "Příprava kuchyně\nSV + TV", alignment="right", font_size=1.8,
        name="Temporary kitchen water preparation label",
    )
    voda_ground.render(WORK_DIR / "voda_ground.svg", pdf=PDF_VODA_GROUND)


if "voda" in sys.argv or "voda_upper" in sys.argv:
    voda_upper = add_plumbing_plan(
        "voda_upper", upper, 1.20, upper_room_floors,
        room_positions={
            living_room.room_id: (3.5, 7),
            upper_toilet_room.room_id: ((upper_technical_left_x+upper_technical_right_x)/2, upper_toilet_end_front_y-0.20),
        },
    )
    voda_upper.add_line_legend([
        {"style": "solid", "color": "red", "line_width": WATER_LINE_WIDTH,
         "description": "teplá"},
        {"style": "solid", "color": "blue", "line_width": WATER_LINE_WIDTH,
         "description": "studená"},
    ])
    water_upper_cold_riser, water_upper_hot_riser = water_riser_positions()
    water_upper_basin = sewer_fixture_center(upper_hallway_basin)
    water_upper_sink = sewer_fixture_center(kitchen_sink)
    water_upper_dishwasher = dishwasher_plan_connection()
    water_upper_cold_kitchen_x = water_upper_sink[0]
    water_upper_hot_kitchen_x = water_upper_cold_kitchen_x+WATER_HOT_ROUTE_OFFSET
    water_upper_cold_basin_x = water_upper_basin[0]+WATER_HOT_ROUTE_OFFSET
    water_upper_hot_basin_x = water_upper_basin[0]
    water_upper_hot_branch_y = water_upper_hot_riser[1]+WATER_HOT_ROUTE_OFFSET
    water_upper_routes = (
        ("Cold water to basin", "blue", (
            water_upper_cold_riser,
            (water_upper_cold_basin_x, water_upper_cold_riser[1]),
            (water_upper_cold_basin_x, water_upper_basin[1]),
        )),
        ("Hot water to basin", "red", (
            water_upper_hot_riser,
            (water_upper_hot_riser[0], water_upper_hot_branch_y),
            (water_upper_hot_basin_x, water_upper_hot_branch_y),
            (water_upper_hot_basin_x, water_upper_basin[1]),
        )),
        ("Cold water to sink", "blue", (
            water_upper_cold_riser,
            (water_upper_cold_kitchen_x, water_upper_cold_riser[1]),
            (water_upper_cold_kitchen_x, water_upper_sink[1]),
        )),
        ("Hot water to sink", "red", (
            (water_upper_hot_riser[0], water_upper_hot_branch_y),
            (water_upper_hot_kitchen_x, water_upper_hot_branch_y),
            (water_upper_hot_kitchen_x, water_upper_sink[1]+WATER_HOT_ROUTE_OFFSET),
        )),
        ("Cold water to dishwasher", "blue", (
            (water_upper_dishwasher[0], water_upper_cold_riser[1]),
            water_upper_dishwasher,
        )),
    )
    for name, color, points in water_upper_routes:
        voda_upper.add_poly_line(
            points, color=color, line_width=WATER_LINE_WIDTH, foreground=True,
            name=f"Upper {name}",
        )
    for name, point in (("cold", water_upper_cold_riser), ("hot", water_upper_hot_riser)):
        voda_upper.add_change_floor_symbol(
            *point, "from down", color="black", line_width=WATER_LINE_WIDTH,
            name=f"Upper {name} water from ground floor",
        )
    voda_upper.render(WORK_DIR / "voda_upper.svg", pdf=PDF_VODA_UPPER)


if "rozvadec" in sys.argv or "elektro" in sys.argv:
    rozvadec_schematic = add_distribution_board(house, electrical_distribution_circuits())
    rozvadec_schematic.render(
        WORK_DIR / "rozvadec.svg", pdf=PDF_ROZVADEC, paper="A2", orientation="landscape",
    )


if "hromosvod" in sys.argv or "elektro" in sys.argv:
    lightning_earth_corners = (
        (float(wall_body_centreline_point(wall_basement_east)[0]),
         float(wall_body_centreline_point(wall_basement_front)[1])),
        (float(wall_body_centreline_point(wall_basement_west)[0]),
         float(wall_body_centreline_point(wall_basement_front)[1])),
        (float(wall_body_centreline_point(wall_basement_west)[0]),
         float(wall_body_centreline_point(wall_basement_back)[1])),
        (float(wall_body_centreline_point(wall_basement_east)[0]),
         float(wall_body_centreline_point(wall_basement_back)[1])),
    )
    lightning_layout = roof_layout(
        width=HOUSE_WIDTH, depth=HOUSE_DEPTH,
        roof_bounds=(east_eave_x, -ROOF_GABLE_OVERHANG, west_eave_x, HOUSE_DEPTH+ROOF_GABLE_OVERHANG),
        ridge_z=roof_tiles_top_z, slope=roof_slope_percent/100,
        chimney_center=CHIMNEY_CENTER, chimney_size=CHIMNEY_SIZE, chimney_top_z=chimney_top_z,
        earth_corners=lightning_earth_corners,
        earth_z=foundation_lowest_footing_bottom_z+.05,
        facade_offset=FACADE_INSULATION_THICKNESS+FACADE_THICKNESS,
        chimney_clearance=LIGHTNING_CHIMNEY_AIR_CLEARANCE,
        terminal_rise=LIGHTNING_CHIMNEY_TERMINAL_RISE,
        direct_earth_connection=lightning_side_earth_connection(),
    )
    lightning_plan = add_roof_plan(house, lightning_layout, camera_z=chimney_top_z+3,
                                   bathroom_lead=bathroom_grounding_layout()["footing_lead"])
    lightning_detail = add_chimney_detail(house, lightning_layout)
    lightning_sheet = DrawingSheet(paper="A3", orientation="portrait")
    lightning_sheet.add(lightning_plan, x=.5, y=.25, title=PDF_HROMOSVOD.stem, crop=False)
    lightning_sheet.add(lightning_detail, x=.5, y=.70, title="Detail J1 – ochrana komína", tables=False)
    lightning_sheet.render(WORK_DIR / "hromosvod.svg", pdf=PDF_HROMOSVOD)
    (WORK_DIR / "cache" / "hromosvod_geometry.json").write_text(
        json.dumps(lightning_layout, indent=2), encoding="utf-8")

if "elektro" in sys.argv or "elektro_basement" in sys.argv:
    elektro_basement = add_electrical_plan(
        "elektro_basement", basement, BASEMENT_FLOOR_THICKNESS+1.01, basement_room_floors,
        extra_symbols=(("socket", "Zásuvka"), ("d_socket", "Dvojitá zásuvka"), ("socket3f", "Zásuvka 380V, 3 fáze"),
                       ("switch", "Vypínač")),
    )
    add_electrical_trunk_legend(elektro_basement, extra_lines=(
        {"color": "blue", "line_width": ELECTRICAL_LINE_WIDTH, "description": "Zásuvkový okruh"},
        {"color": "red", "line_width": ELECTRICAL_LINE_WIDTH, "description": "3-fázový okruh"},
        {"color": ELECTRICAL_FAN_COIL_CIRCUIT_COLOR, "line_width": ELECTRICAL_LINE_WIDTH,
         "description": "Okruh Fancoily"},
        {"color": ELECTRICAL_LIGHT_CIRCUIT_COLOR, "line_width": ELECTRICAL_LINE_WIDTH,
         "description": "Světelný okruh"},
    ))
    elektro_basement.add_change_floor_symbol(
        *electrical_trunk_layout()["down"], "from up", color="black",
        line_width=ELECTRICAL_FLOOR_CHANGE_LINE_WIDTH, name="elektro_basement Cables from ground floor",
    )
    add_room_socket_routes(elektro_basement, "S.01-S.05", electrical_basement_socket_layout())
    transfer_fan = next(vent for vent in basement_transfer_vent_layouts() if vent["fan"])
    fan_x, fan_y = transfer_fan["fan_center"]
    fan_source = next(point for name, point, *_ in electrical_basement_socket_layout()["sockets"]
                      if name == "S.04 divider garden")
    fan_feed_y = min(fan_y, CHIMNEY_CENTER[1]-CHIMNEY_SIZE[1]/2-.15)
    elektro_basement.add_poly_line(
        (fan_source, (fan_source[0], fan_feed_y), (fan_x, fan_feed_y), (fan_x, fan_y)),
        color="blue", line_width=ELECTRICAL_LINE_WIDTH, foreground=True,
        name="elektro_basement V4 circulation fan from basement socket circuit",
    )
    add_circulation_fan_symbol(elektro_basement, (fan_x, fan_y), radius=.10, name="V4 circulation fan")
    elektro_basement.add_text((fan_x+.35, fan_y-.46),
                              f"V4 / {electrical_circuit_ids()['basement-sockets']}",
                              font_size=2.0, name="elektro_basement V4 circuit label")
    add_room_electrical_routes(elektro_basement, "S.03", electrical_basement_garage_light_layout())
    add_garage_fan_symbol(elektro_basement)
    add_room_electrical_routes(elektro_basement, "S.01", electrical_basement_s01_light_layout())
    add_room_electrical_routes(elektro_basement, "S.02", electrical_basement_s02_light_layout())
    add_room_electrical_routes(elektro_basement, "S.04", electrical_basement_s04_light_layout())
    add_room_electrical_routes(elektro_basement, "S.05", electrical_basement_s05_light_layout())
    garden_socket_layout = electrical_basement_garden_socket_layout()
    elektro_basement.add_poly_line(
        garden_socket_layout["route"], color="blue", line_width=ELECTRICAL_LINE_WIDTH,
        foreground=True, name="elektro_basement Garden outside socket feed",
    )
    elektro_basement.add_socket_symbol(
        garden_socket_layout["socket"], "up", line_width=ELECTRICAL_LINE_WIDTH,
        name="elektro_basement Garden outside single socket",
    )
    for name, route, socket, direction in electrical_basement_three_phase_layout():
        is_heat_pump = name == "Heat pump"
        if is_heat_pump:
            pump = sewer_fixture_center(heat_pump)
            add_electrical_equipment_feed(elektro_basement, dict(
                key="basement-Heat pump", kind="fixed", color="blue", route=route,
                label="TČ 230 V / L3", alignment="left",
                label_position=(pump[0]+HEAT_PUMP_SIZE[0]/2+.12, pump[1]),
            ))
            continue
        elektro_basement.add_poly_line(
            route, color="red", line_width=ELECTRICAL_LINE_WIDTH,
            foreground=True, name=f"elektro_basement {name} three-phase cable",
        )
        elektro_basement.add_socket_symbol(
            socket, direction, color="red", line_width=ELECTRICAL_LINE_WIDTH,
            name=f"elektro_basement {name} 380V socket",
        )
    add_electrical_equipment_feed(elektro_basement, electrical_basement_ventilation_layout())
    fcu_layout = electrical_basement_fan_coil_layout()
    elektro_basement.add_poly_line(
        fcu_layout["route"], color=ELECTRICAL_FAN_COIL_CIRCUIT_COLOR,
        line_width=ELECTRICAL_LINE_WIDTH, foreground=True,
        name="elektro_basement Shared FCU circuit to S.05",
    )
    elektro_basement.add_change_floor_symbol(
        *fcu_layout["riser"], "from up", color="black",
        line_width=ELECTRICAL_FLOOR_CHANGE_LINE_WIDTH,
        name="elektro_basement FCU circuit from ground floor",
    )
    equipment_circuits = electrical_circuit_ids()
    elektro_basement.add_notes([
        f"{equipment_circuits['basement-lighting']}: společný světelný obvod celého 1.PP, L3, B10, A/30 mA. Růžové trasy jsou větve tohoto obvodu.",
        f"V1: ventilátor garáže, rezerva {GARAGE_FAN_ALLOWANCE_VA:g} VA; z FA17, CYKY-J 5×1,5 (L, Ls, N, PE + rezerva), místní odpojení.",
        f"V1 ovládán světlem S.03, doběh {GARAGE_FAN_OVERRUN_MINUTES} min; trvalá fáze pro doběh ze stejného obvodu.",
        f"{equipment_circuits['ventilation']}: samostatná zásuvka 230 V pro HERU; elektrický dohřev jednotky deaktivován.",
        f"{equipment_circuits['basement-Heat pump']}: samostatný pevný přívod 230 V / L3 k venkovní jednotce TČ. Čtvereček označuje pevné připojení.",
    ])
    elektro_basement.render(WORK_DIR / "elektro_basement.svg", pdf=PDF_ELEKTRO_BASEMENT)

if "elektro" in sys.argv or "elektro_ground" in sys.argv:
    elektro_ground = add_electrical_plan(
        "elektro_ground", ground, 2.25, ground_room_floors,
        extra_symbols=(("d_socket", "Dvojitá zásuvka"), ("switch", "Vypínač")),
    )
    add_electrical_trunk_legend(elektro_ground, extra_lines=(
        {"color": ELECTRICAL_LIGHT_CIRCUIT_COLOR, "line_width": ELECTRICAL_LINE_WIDTH,
         "description": "Světelný okruh"},
        {"color": "blue", "line_width": ELECTRICAL_LINE_WIDTH, "description": "Zásuvkový okruh"},
        {"color": "red", "line_width": ELECTRICAL_LINE_WIDTH, "description": "Třífázový přívod hydroboxu"},
        {"color": ELECTRICAL_FAN_COIL_CIRCUIT_COLOR, "line_width": ELECTRICAL_LINE_WIDTH,
         "description": "Okruh Fancoily"},
        {"color": ELECTRICAL_BONDING_COLOR, "style": "dashed", "line_width": ELECTRICAL_LINE_WIDTH,
         "description": "Pospojování a uzemnění"},
    ))
    bathroom_grounding = bathroom_grounding_layout()
    elektro_ground.add_poly_line(
        bathroom_grounding["bonding_route"], style="dashed", color=ELECTRICAL_BONDING_COLOR,
        line_width=ELECTRICAL_LINE_WIDTH, foreground=True,
        name="elektro_ground Shower bonding to FeZn foundations",
    )
    elektro_ground.add_text(
        bathroom_grounding["bonding_label"], "Připojení\nk FeZn\nv základech",
        font_size=2, color=ELECTRICAL_BONDING_COLOR,
        name="elektro_ground Shower FeZn connection label",
    )
    elektro_ground.add_poly_line(
        bathroom_grounding["hep_route"], style="dashed", color=ELECTRICAL_BONDING_COLOR,
        line_width=ELECTRICAL_LINE_WIDTH, foreground=True,
        name="elektro_ground Existing foundation lead to HEP",
    )
    elektro_ground.add_poly_line(
        (bathroom_grounding["hep"], bathroom_grounding["hep_label"]),
        color="black", line_width=.10, foreground=True,
        name="elektro_ground HEP label leader",
    )
    elektro_ground.add_text(
        bathroom_grounding["hep_label"], "HEP\npod rozvaděčem", font_size=2,
        name="elektro_ground HEP below distribution board",
    )
    add_room_electrical_routes(elektro_ground, "0.01", electrical_room01_layout())
    add_room_electrical_routes(elektro_ground, "0.02", electrical_room02_layout())
    add_room_electrical_routes(elektro_ground, "0.03", electrical_room03_layout())
    add_room_electrical_routes(elektro_ground, "0.04", electrical_room04_layout())
    add_room_electrical_routes(elektro_ground, "0.05", electrical_room05_layout())
    for name, points in electrical_ground_fan_coil_layout()["routes"]:
        elektro_ground.add_poly_line(
            points, color=ELECTRICAL_FAN_COIL_CIRCUIT_COLOR, line_width=ELECTRICAL_LINE_WIDTH,
            foreground=True, name=f"elektro_ground Fan coil circuit {name}",
        )
    elektro_ground.add_change_floor_symbol(
        *electrical_ground_fan_coil_layout()["junction"], "to up",
        color="black", line_width=ELECTRICAL_FLOOR_CHANGE_LINE_WIDTH,
        name="elektro_ground Fan coil circuit to upper floor",
    )
    elektro_ground.add_change_floor_symbol(
        *electrical_ground_fan_coil_layout()["basement_riser"], "to down",
        color="black", line_width=ELECTRICAL_FLOOR_CHANGE_LINE_WIDTH,
        name="elektro_ground Fan coil circuit to basement",
    )
    electrical_trunks = electrical_trunk_layout()
    for direction, points in electrical_trunks["routes"]:
        elektro_ground.add_poly_line(
            points, color="black", line_width=ELECTRICAL_TRUNK_LINE_WIDTH,
            name=f"elektro_ground Bundled cables to {direction}",
        )
        elektro_ground.add_change_floor_symbol(
            *points[-1], f"to {direction}", color="black", line_width=ELECTRICAL_FLOOR_CHANGE_LINE_WIDTH,
            name=f"elektro_ground Cable riser {direction}",
        )
    elektro_ground.add_stair_annotation(lower_stairs)
    elektro_ground.add_stair_annotation(upper_stairs)
    elektro_ground.add_stair_landing_annotation(middle_stair_landing)
    stair_light_layout = electrical_stair_lighting_layout()
    add_ground_stair_lighting_routes(elektro_ground, stair_light_layout)
    elektro_ground.add_light_symbol(
        stair_light_layout["outside_light"],
        color="blue", line_width=ELECTRICAL_LINE_WIDTH,
        name="elektro_ground Outside entrance landing light",
    )
    for equipment_feed in electrical_ground_equipment_layouts():
        add_electrical_equipment_feed(elektro_ground, equipment_feed)
    equipment_circuits = electrical_circuit_ids()
    elektro_ground.add_notes([
        f"{equipment_circuits['ground-lighting']}: společný světelný obvod 1.NP včetně vstupu a schodiště s mezipodestou, L1, B10, A/30 mA. Růžové trasy jsou větve tohoto obvodu.",
        f"{equipment_circuits['hydrobox-backup']}: samostatný pevný přívod hydroboxu 230 V / L2, dohřev omezen na 3 kW. {equipment_circuits['dhw-booster']}: samostatný přívod patrony TV 230 V / 2,5 kW přes stykač v rozvaděči.",
        "Čtvereček označuje pevné připojení. Okolní zásuvky koupelny patří do obecného zásuvkového obvodu, nikoli do těchto přívodů.",
    ])
    elektro_ground.render(WORK_DIR / "elektro_ground.svg", pdf=PDF_ELEKTRO_GROUND)

if "elektro" in sys.argv or "elektro_upper" in sys.argv:
    elektro_upper = add_electrical_plan(
        "elektro_upper", upper, 1.20, upper_room_floors, skip_lights=(living_room.room_id,),
        extra_symbols=(("switch", "Vypínač"), ("d_socket", "Dvojitá zásuvka"),
                       ("socket", "Samostatná zásuvka spotřebiče")),
    )
    add_electrical_trunk_legend(elektro_upper, extra_lines=(
        {"color": ELECTRICAL_LIGHT_CIRCUIT_COLOR, "line_width": ELECTRICAL_LINE_WIDTH,
         "description": "Světelný okruh"},
        {"color": "blue", "line_width": ELECTRICAL_LINE_WIDTH, "description": "Zásuvkový okruh"},
        {"color": "red", "line_width": ELECTRICAL_LINE_WIDTH, "description": "Přívod varné desky L1/L2"},
        {"color": ELECTRICAL_FAN_COIL_CIRCUIT_COLOR, "line_width": ELECTRICAL_LINE_WIDTH,
         "description": "Okruh Fancoily"},
    ))
    upper_fan_coil_layout = electrical_upper_fan_coil_layout()
    elektro_upper.add_change_floor_symbol(
        *upper_fan_coil_layout["riser"], "from down", color="black",
        line_width=ELECTRICAL_FLOOR_CHANGE_LINE_WIDTH, name="elektro_upper Fan coil circuit from ground floor",
    )
    elektro_upper.add_poly_line(
        upper_fan_coil_layout["route"], color=ELECTRICAL_FAN_COIL_CIRCUIT_COLOR,
        line_width=ELECTRICAL_LINE_WIDTH, foreground=True,
        name="elektro_upper Fan coil circuit to street unit",
    )
    elektro_upper.add_change_floor_symbol(
        *electrical_trunk_layout()["up"], "from down", color="black",
        line_width=ELECTRICAL_FLOOR_CHANGE_LINE_WIDTH, name="elektro_upper Cables from ground floor",
    )
    add_room_electrical_routes(elektro_upper, upper_hallway.room_id, electrical_upper_hallway_layout())
    add_room_electrical_routes(elektro_upper, upper_toilet_room.room_id, electrical_upper_toilet_layout())
    living_light_layout = electrical_upper_living_light_layout()
    add_room_electrical_routes(elektro_upper, living_room.room_id, {
        **living_light_layout, **electrical_upper_living_garden_socket_layout(),
    })
    add_room_socket_routes(elektro_upper, f"{living_room.room_id} street-side", electrical_upper_living_street_socket_layout())
    add_electrical_equipment_feed(elektro_upper, electrical_upper_cooker_layout())
    add_electrical_equipment_feed(elektro_upper, electrical_upper_oven_layout())
    elektro_upper.add_notes([
        f"{electrical_circuit_ids()['upper-lighting']}: společný světelný obvod 2.NP, L2, B10, A/30 mA. Růžové trasy místností jsou větve tohoto obvodu.",
        f"Světlo schodišťové mezipodesty a jeho ovládání patří k obvodu {electrical_circuit_ids()['ground-lighting']} (1.NP, L1); jeho N se nespojuje s N obvodu 2.NP.",
        "Varná deska: samostatný CYKY-J 5×2,5 mm², L1/L2, N a PE; L3 rezerva. B16/3P+N, typ A/30 mA, dle montážního návodu desky.",
        "Trouba: samostatný CYKY-J 3×2,5 mm², L1, B16/1P+N, typ A/30 mA. Čtvereček označuje pevné připojení; zakončení dle spotřebiče.",
    ])
    appliance_circuit_ids = electrical_circuit_ids()
    for appliance in electrical_upper_appliance_layouts():
        elektro_upper.add_poly_line(
            appliance["route"], color="blue", line_width=ELECTRICAL_LINE_WIDTH,
            foreground=True, name=f"elektro_upper Dedicated {appliance['key']} circuit",
        )
        elektro_upper.add_socket_symbol(
            appliance["socket"], appliance["direction"], double=False, radius=.09,
            line_width=ELECTRICAL_LINE_WIDTH,
            name=f"elektro_upper Dedicated {appliance['key']} socket",
        )
        elektro_upper.add_text(
            (appliance["socket"][0]-.24, appliance["socket"][1]+.10),
            appliance_circuit_ids[appliance["key"]], font_size=1.8,
            name=f"elektro_upper Dedicated {appliance['key']} label",
        )
    for name, point in living_light_layout["lights"]:
        elektro_upper.add_light_symbol(
            point, color="blue", line_width=ELECTRICAL_LINE_WIDTH,
            name=f"elektro_upper Living room {name} light",
        )
    elektro_upper.include_element(stair_railing)
    elektro_upper.include_element(lower_stair_railing)
    elektro_upper.include_element(stair_landing_gap_railing)
    elektro_upper.add_stair_annotation(lower_stairs)
    elektro_upper.add_stair_annotation(upper_stairs)
    elektro_upper.add_stair_landing_annotation(middle_stair_landing)
    stair_light_layout = electrical_stair_lighting_layout()
    elektro_upper.add_change_floor_symbol(
        *stair_light_layout["riser"], "from down", color="black", line_width=ELECTRICAL_FLOOR_CHANGE_LINE_WIDTH,
        name="elektro_upper Stair light from ground floor",
    )
    elektro_upper.add_poly_line(
        stair_light_layout["upper_route"],
        color=ELECTRICAL_LIGHT_CIRCUIT_COLOR, line_width=ELECTRICAL_LINE_WIDTH, foreground=True,
        name="elektro_upper Stair landing light cable",
    )
    elektro_upper.add_switch_symbol(
        stair_light_layout["upper_switch"], "right", line_width=ELECTRICAL_LINE_WIDTH,
        name="elektro_upper Stair landing light switch",
    )
    elektro_upper.add_light_symbol(
        stair_light_layout["landing_light"],
        color="blue", line_width=ELECTRICAL_LINE_WIDTH,
        name="elektro_upper Middle stair landing light",
    )
    elektro_upper.render(WORK_DIR / "elektro_upper.svg", pdf=PDF_ELEKTRO_UPPER)
