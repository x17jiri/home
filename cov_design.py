"""Shared ČOV design placement and manufacturer casing dimensions (metres)."""

from math import hypot

VARIANT = "AS-VARIOcomp 5K/PB"
DIAMETER = 1.510
BODY_HEIGHT = 1.670
INLET_HEIGHT = 1.350
OUTLET_HEIGHT = 1.270
# Preserve the accepted centre when changing casing variants.
CENTRE_FROM_STREET_FACADE = 3.800
CENTRE_FROM_WEST_FACADE = .600
STREET_CLEARANCE = CENTRE_FROM_STREET_FACADE - DIAMETER / 2
PRELIMINARY_GRADE = 415.300
PIPE_CLEARANCE_BELOW_FOOTING = .100  # Footing underside to the DN160 crown.
PIPE_OUTSIDE_DIAMETER = .160
FOOTING_SLEEVE_DIAMETER = .250  # Protective sleeved crossing below the footing.
INLET_SLOPE = .040
BASE_THICKNESS = .150
WORKING_CLEARANCE = .600


def model_position(width, facade_offset):
    return (width + facade_offset - CENTRE_FROM_WEST_FACADE,
            -facade_offset - CENTRE_FROM_STREET_FACADE)


def connection_geometry(house):
    """Use the front-footing sewer marker at S.04's centre plus 200 mm.

    Basement middle walls are equally thick and centred on the ground-floor
    walls, so the clear-room midpoint is also their centreline midpoint.
    """
    offset = house.get('FACADE_INSULATION_THICKNESS')+house.get('FACADE_THICKNESS')
    centre = model_position(house.get('HOUSE_WIDTH'), offset)
    connection = ((house.get('THIRD_ROOM_WALL_CENTER_X')+
                   house.get('STAIRWAY_WALL_CENTER_X'))/2+.20, -offset)
    length = hypot(centre[0]-connection[0], centre[1]-connection[1])
    direction = tuple((centre[i]-connection[i])/length for i in (0, 1))
    inlet = tuple(centre[i]-DIAMETER/2*direction[i] for i in (0, 1))
    outlet = tuple(centre[i]+DIAMETER/2*direction[i] for i in (0, 1))
    return dict(house=connection, centre=centre, inlet=inlet, outlet=outlet,
                inlet_length=length-DIAMETER/2)
