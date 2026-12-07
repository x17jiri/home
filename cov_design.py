"""Shared preliminary ČOV placement and manufacturer casing dimensions (metres)."""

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
PRELIMINARY_HOUSE_PIPE_INVERT_BELOW_BASEMENT_FLOOR = .580
INLET_SLOPE = .020
BASE_THICKNESS = .150
WORKING_CLEARANCE = .600


def model_position(width, facade_offset):
    return (width + facade_offset - CENTRE_FROM_WEST_FACADE,
            -facade_offset - CENTRE_FROM_STREET_FACADE)
