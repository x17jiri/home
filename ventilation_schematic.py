"""Drawing-only VZT connectivity; coordinates are model metres, not shop routes.

S1/S2 are vertically aligned supply/extract risers on all three floors.
R1/R2 denote the floor's separate
distribution boxes. No physical ducts or structural penetrations are created.
"""

from math import hypot


COLORS = {"supply": "blue", "extract": "red"}


def layout(*, width, depth, garden_wall_y, stair_wall_x, chimney_center,
           chimney_size, unit_center, unit_size, upper_toilet_approach):
    """Use one vertical riser pair and separate distribution boxes per floor."""
    header_y = chimney_center[1]-chimney_size[1]/2-.30
    riser_y = garden_wall_y-.55
    risers = {"supply": (stair_wall_x+.38, riser_y),
              "extract": (stair_wall_x+.83, riser_y)}
    # Keep both upper penetrations directly over the basement/ground pair.
    tx, ty = upper_toilet_approach
    upper_risers = dict(risers)
    ground = {"supply": (stair_wall_x-.95, header_y+.10),
              "extract": (stair_wall_x-.95, header_y-.48)}
    upper = {"supply": (tx-.22, header_y+.33),
             "extract": (tx-.22, header_y-.25)}
    # Four schematic top connections, shown separately on the unit footprint.
    ux, uy = unit_center
    ports = {"intake": (ux-.16, uy+unit_size[0]/2),
             "exhaust": (ux+.16, uy+unit_size[0]/2),
             "supply": (ux-.16, uy-unit_size[0]/2),
             "extract": (ux+.16, uy-unit_size[0]/2)}
    outside_y = depth+.50
    intake = (.85, outside_y)
    exhaust = (width-.85, outside_y)
    # Gardenward transit avoids the chimney rather than going through it.
    transit_y = garden_wall_y+1.05
    outdoor = {
        "intake": (ports["intake"], (ports["intake"][0], transit_y),
                   (intake[0], transit_y), intake),
        "exhaust": (ports["exhaust"], (ports["exhaust"][0], transit_y+.35),
                    (exhaust[0], transit_y+.35), exhaust),
    }
    return dict(risers=risers, upper_risers=upper_risers,
                ground=ground, upper=upper, ports=ports,
                outdoor=outdoor, header_y=header_y)


def rounded_path(points, radius=.16):
    """Round diagram corners with sampled quadratic curves, retaining endpoints."""
    points = [tuple(p) for p in points]
    points = [p for i, p in enumerate(points) if i == 0 or p != points[i-1]]
    result = [points[0]]
    for before, corner, after in zip(points, points[1:], points[2:]):
        a = hypot(corner[0]-before[0], corner[1]-before[1])
        b = hypot(after[0]-corner[0], after[1]-corner[1])
        offset = min(radius, a/3, b/3)
        start = tuple(corner[i]+(before[i]-corner[i])*offset/a for i in (0, 1))
        end = tuple(corner[i]+(after[i]-corner[i])*offset/b for i in (0, 1))
        result.append(start)
        for j in range(1, 9):
            t = j/8
            result.append(tuple((1-t)**2*start[i]+2*(1-t)*t*corner[i]+t*t*end[i]
                                for i in (0, 1)))
    result.append(points[-1])
    return result


def route(drawing, points, *, kind, name, outdoor=False, reverse=False, main=False):
    points = rounded_path(points)
    if reverse:
        points.reverse()
    return drawing.add_poly_line(
        points, color=COLORS[kind], style="dashed" if outdoor else "solid",
        line_width=.25 if main else .18, foreground=True, name=name,
    )


def distributor(drawing, center, *, kind, label, label_offset=.27):
    x, y = center
    drawing.add_poly_line(
        ((x-.34, y-.11), (x+.34, y-.11), (x+.34, y+.11),
         (x-.34, y+.11), (x-.34, y-.11)),
        color=COLORS[kind], line_width=.30, foreground=True,
        name=f"VZT {label} distributor",
    )
    drawing.add_text((x, y+label_offset), label, font_size=2.0, color=COLORS[kind],
                     name=f"VZT {label} label")


def add_floor(drawing, scheme, level, terminals):
    """Connect actual terminal coordinates without duplicating their positions."""
    boxes = scheme[level]
    number = "1" if level == "ground" else "2"
    for kind in ("supply", "extract"):
        riser = scheme["risers" if level == "ground" else "upper_risers"][kind]
        center = boxes[kind]
        if level == "upper":
            main_points = (riser, center)
        else:
            main_row_y = riser[1]-(.28 if kind == "extract" else 0.)
            main_points = (riser, (riser[0], main_row_y),
                           (center[0]+.48, main_row_y),
                           (center[0]+.48, center[1]), center)
        route(drawing, main_points,
              kind=kind, main=True, name=f"VZT R{number} {kind} main DN200")
        distributor(drawing, center, kind=kind,
                    label=f"R{number}-{'P' if kind == 'supply' else 'O'}",
                    label_offset=.27)
        code = "S1" if kind == "supply" else "S2"
        # Each pair of adjacent floors shares its own penetration coordinates.
        drawing.add_change_floor_symbol(*riser, "from down", size=.30,
                                        color="black", line_width=.20,
                                        name=f"VZT {code} from lower floor")
        if level == "ground":
            next_riser = scheme["upper_risers"][kind]
            if next_riser != riser:
                route(drawing, (riser, next_riser),
                      kind=kind, main=True, name=f"VZT {code} offset to upper floor DN200")
                drawing.add_text((next_riser[0]+(-.70 if kind == "supply" else .25), next_riser[1]),
                                 code, font_size=2.0, name=f"VZT {code} upper penetration label")
            drawing.add_change_floor_symbol(*next_riser, "to up", size=.30,
                                            color="black", line_width=.20,
                                            name=f"VZT {code} to upper floor")
        label_y = riser[1]+.40 if level == "upper" else riser[1]-.40
        label_x = riser[0]
        drawing.add_text((label_x, label_y), code, font_size=2.0,
                         name=f"VZT {code} riser label")
    for index, (name, end, airflow) in enumerate(terminals):
        kind = "supply" if airflow > 0 else "extract"
        start = boxes[kind]
        if level == "ground":
            if kind == "extract":
                waypoints = (start, (start[0]+.42, start[1]),
                             (start[0]+.42, end[1]+.65), (end[0], end[1]+.65), end)
            elif end[1] > scheme["header_y"]+1:
                # Room 2 can go directly gardenward; room 1 clears the
                # chimney on the east side before continuing into the room.
                if end[0] >= start[0]-1:
                    waypoints = (start, end)
                else:
                    x = end[0]-.75
                    waypoints = (start, (x, scheme["header_y"]-.12),
                                 (x, end[1]-.70), end)
            else:
                waypoints = (start, (end[0]+.50, scheme["header_y"]-.35),
                             (end[0], scheme["header_y"]-.35), end)
        elif kind == "supply":
            row_y = end[1]-.50 if end[1] > start[1]+1 else end[1]+.50
            waypoints = (start, (start[0]-.45, start[1]+.40),
                         (end[0]+.50, row_y), (end[0]+.50, end[1]), end)
        elif end[1] < 1.5:
            # Keep kitchen connections out of the stair headroom. The two
            # radial branches are drawn separately, crossing the hallway
            # gardenward of the WC before descending into the living room.
            row_y = start[1]-.06-.16*index
            waypoints = (start, (start[0]-.95, row_y),
                         (end[0], row_y), end)
        elif end[1] < start[1]-.55:
            # The WC connection drops directly from the nearby distributor.
            waypoints = (start, (end[0], start[1]-.25), end)
        else:
            waypoints = (start, (end[0]-.35, start[1]+.15), end)
        route(drawing, waypoints, kind=kind,
              name=f"VZT {name}: {'2x' if abs(airflow) == 60 else '1x'} D90")


def add_basement(drawing, scheme):
    for kind in ("supply", "extract"):
        start, end = scheme["ports"][kind], scheme["risers"][kind]
        route(drawing, (start, (start[0], end[1]-.22),
                        (end[0], end[1]-.22), end), kind=kind, main=True,
              name=f"VZT HERU {kind} to riser DN200")
        code = "S1" if kind == "supply" else "S2"
        drawing.add_change_floor_symbol(*end, "to up", size=.30,
                                        color="black", line_width=.20,
                                        name=f"VZT {code} to ground floor")
        drawing.add_text((end[0], end[1]-.45), code, font_size=2.0,
                         name=f"VZT {code} riser label")
    for key, kind, label in (("intake", "supply", "Sání DN200"),
                             ("exhaust", "extract", "Výfuk DN200")):
        points = scheme["outdoor"][key]
        route(drawing, points, kind=kind, outdoor=True, main=True,
              reverse=key == "intake", name=f"VZT {key} garden DN200")
        # An arrow on the exterior end makes the outdoor air direction explicit.
        b = points[-1]
        drawing.add_poly_line((b, (b[0], b[1]-.35)) if key == "intake" else
                              ((b[0], b[1]-.35), b),
                              color=COLORS[kind], line_width=.25, arrow_end=True,
                              foreground=True, name=f"VZT outdoor {key} arrow")
        drawing.add_text((b[0], b[1]+.20), label, font_size=2.2,
                         color=COLORS[kind], name=f"VZT outdoor {key} label")


def add_legend(drawing, *, basement=False):
    entries = [dict(style="solid", color=COLORS[kind], line_width=.18,
                    description=description) for kind, description in
               (("supply", "Přívod – schematicky"), ("extract", "Odvod – schematicky"))]
    if basement:
        entries += [dict(style="dashed", color=COLORS[kind], line_width=.25,
                         description=description) for kind, description in
                    (("supply", "Venkovní vzduch – sání"),
                     ("extract", "Odpadní vzduch – výfuk"))]
    drawing.add_line_legend(entries)
