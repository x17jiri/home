"""Generic rainwater storage layout; coordinates follow the house's X/Y axes."""

import cov_design

USABLE_VOLUME_M3 = 7.0
TANK_LENGTH_M = 2.700  # Along the street facade.
TANK_WIDTH_M = 2.150
TANK_HEIGHT_M = 2.350
EAST_OF_COV_M = 4.050  # Left when facing the house from the street.
TRAFFIC_LIMIT_T = 3.5


def layout(house):
    width = house.get('HOUSE_WIDTH')
    outside = house.get('FACADE_INSULATION_THICKNESS')+house.get('FACADE_THICKNESS')
    cov_x, cov_y = cov_design.model_position(width, outside)
    x, y = cov_x-EAST_OF_COV_M, cov_y
    half_length, half_width = TANK_LENGTH_M/2, TANK_WIDTH_M/2
    corners = [(x+dx, y+dy) for dx, dy in
               ((-half_length,-half_width),(half_length,-half_width),
                (half_length,half_width),(-half_length,half_width))]
    # Separate inlet and overflow on the short face toward the WWTP.
    inlet, overflow = (x+half_length,y+.230), (x+half_length,y-.230)
    row_y = -outside-.800
    join_x = inlet[0]+.300
    downpipes = [(-outside-.050,-outside-.050),
                 (width+outside+.050,-outside-.050)]
    branches = [[point,(point[0],row_y),(join_x,row_y)] for point in downpipes]
    inlet_route = [(join_x,row_y),(join_x,inlet[1]),inlet]
    overflow_route = [overflow,(overflow[0]+.750,overflow[1]),
                      (overflow[0]+.750,y-half_width+.035)]
    surface_inlet = (width/3,-outside-.400)
    return dict(usable_volume_m3=USABLE_VOLUME_M3, centre_model_m=(x,y),
                size_m=(TANK_LENGTH_M,TANK_WIDTH_M,TANK_HEIGHT_M),
                corners_model_m=corners, inlet_model_m=inlet, overflow_model_m=overflow,
                downpipes_model_m=downpipes,
                surface_inlet_model_m=surface_inlet,
                collection_routes_model_m=[*branches,inlet_route,
                    [surface_inlet,(surface_inlet[0],row_y)]],
                overflow_route_model_m=overflow_route, traffic_limit_t=TRAFFIC_LIMIT_T)
