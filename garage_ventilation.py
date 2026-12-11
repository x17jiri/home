"""Shared design requirements for the independent single-car garage extract."""

GARAGE_EXTRACT_FLOW_M3H = 60.
GARAGE_EXTRACT_DIAMETER_M = .125
GARAGE_INLET_FREE_AREA_M2 = .025
GARAGE_FAN_ALLOWANCE_VA = 20.
GARAGE_FAN_OVERRUN_MINUTES = 10


def garage_ventilation_check(area_m2, clear_height_m):
    """Check the 1/h volume criterion and 0.7 m/s makeup-air velocity."""
    if area_m2 <= 0 or clear_height_m <= 0:
        raise ValueError("Garage area and clear height must be positive")
    volume = area_m2*clear_height_m
    velocity = GARAGE_EXTRACT_FLOW_M3H/3600/GARAGE_INLET_FREE_AREA_M2
    return dict(volume_m3=volume, required_flow_m3h=volume,
                extract_flow_m3h=GARAGE_EXTRACT_FLOW_M3H,
                air_changes_per_hour=GARAGE_EXTRACT_FLOW_M3H/volume,
                inlet_velocity_ms=velocity,
                passes=GARAGE_EXTRACT_FLOW_M3H >= volume and velocity <= .7)
