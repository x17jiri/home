"""Editable roof lightning layout and local chimney geometry checks.

LPS III is the project's adopted class, not the result of a risk assessment.
The local rolling-sphere check does not certify the complete LPS or separation
from every concealed conductive part of the building.
"""

from math import hypot, sqrt


CONDUCTOR_COLOR = "#009eaa"
EARTH_COLOR = "#249447"
LABEL_COLOR = "#c92020"
SPD_MODEL = "SALTEK FLP-12,5 V/3 S"


def chimney_protection_radius(height, radius=45., *, protected_height=0.):
    """Single-rod rolling-sphere reach at an elevated horizontal section.

    Both heights are above the same continuous reference plane, which must
    be at or below the surrounding terrain. The chimney crown itself is not
    such a plane: using only the tip's rise above it overstates protection.
    Ignoring shielding by the building gives a conservative geometric check
    provided the assumed terrain lower bound holds.
    """
    if not 0 <= protected_height < height < radius:
        raise ValueError("Require 0 <= protected height < terminal height < sphere radius")
    return (sqrt(2*radius*height-height*height)
            -sqrt(2*radius*protected_height-protected_height*protected_height))


def roof_layout(*, width, depth, roof_bounds, ridge_z, slope, chimney_center,
                chimney_size, chimney_top_z, earth_corners, earth_z,
                facade_offset=.205, chimney_clearance=1.2, terminal_rise=2.,
                direct_earth_connection=None):
    x0, y0, x1, y1 = roof_bounds
    cx, cy = chimney_center
    hx, hy = (v/2 for v in chimney_size)
    ridge = width/2
    if min(width, depth, slope, chimney_clearance, terminal_rise) <= 0:
        raise ValueError("Positive building and terminal dimensions required")
    if not x0 < ridge < x1 or not y0 < cy-hy-chimney_clearance < cy+hy+chimney_clearance < y1:
        raise ValueError("Chimney bypass must fit within the roof")
    # Bypass the chimney rather than drawing a ridge conductor through it.
    bypass_x = cx-hx-chimney_clearance
    if bypass_x <= x0:
        raise ValueError("Chimney bypass must remain on the roof")
    lower, upper = cy-hy-chimney_clearance, cy+hy+chimney_clearance
    ridge_route = ((ridge,y0), (ridge,lower), (bypass_x,lower),
                   (bypass_x,upper), (ridge,upper), (ridge,y1))
    terminal = (bypass_x, cy)
    roof_z = lambda x: ridge_z-slope*abs(x-ridge)
    tip_z = chimney_top_z+terminal_rise
    terminal_length = tip_z-roof_z(bypass_x)
    corners = ((x0,y0),(x1,y0),(x1,y1),(x0,y1))
    outside = facade_offset+.08
    test_points = ((-outside,-outside), (width+outside,-outside),
                   (width+outside,depth+outside), (-outside,depth+outside))
    # Bound one complete path, without claiming equal division between svods.
    # ki=0.04, kc=1, km=1 gives a conservative local air separation screen.
    path_lengths = []
    for (x,y), test, ground in zip(corners, test_points, earth_corners):
        is_front = y == y0
        bypass_y = lower if is_front else upper
        along_ridge = abs(cy-bypass_y)+abs(bypass_x-ridge)+abs(bypass_y-y)
        down_slope = abs(x-ridge)*sqrt(1+slope*slope)
        facade_path = roof_z(x)-earth_z+hypot(x-test[0],y-test[1])+hypot(test[0]-ground[0],test[1]-ground[1])
        path_lengths.append(terminal_length+along_ridge+down_slope+facade_path)
    air_separation_bound = .04*max(path_lengths)
    # Optional fifth down conductor. Use an existing side foundation exit;
    # its short longitudinal offset is taken up below grade, not on the roof.
    direct_route = None
    direct_path_length = None
    if direct_earth_connection is not None:
        gx, gy = direct_earth_connection
        if not (abs(gx-earth_corners[0][0]) < 1e-8
                and earth_corners[0][1] <= gy <= earth_corners[3][1]):
            raise ValueError("Direct down conductor requires an east-side foundation exit")
        eave = (x0, cy)
        test = (-outside, cy)
        direct_route = dict(roof=(terminal, eave), facade=(eave, test),
                            test_point=test, earth=(gx, gy),
                            earth_route=(test, (test[0], gy), (gx, gy)))
        direct_path_length = (terminal_length
                              +abs(bypass_x-x0)*sqrt(1+slope*slope)
                              +roof_z(x0)-earth_z
                              +abs(x0-test[0])+abs(test[0]-gx)+abs(cy-gy))
    # Use an underground reference plane, not an imaginary plane at the crown.
    # This is a sufficient local check assuming terrain nowhere falls below it.
    radius = chimney_protection_radius(tip_z-earth_z,
                                      protected_height=chimney_top_z-earth_z)
    chimney_corners = ((cx-hx,cy-hy),(cx+hx,cy-hy),(cx+hx,cy+hy),(cx-hx,cy+hy))
    furthest_chimney = max(hypot(x-terminal[0],y-terminal[1]) for x,y in chimney_corners)
    if furthest_chimney > radius:
        raise ValueError("Terminal does not cover the chimney crown")
    return dict(width=width, depth=depth, roof_bounds=roof_bounds, ridge_z=ridge_z,
                slope=slope, chimney_center=chimney_center, chimney_size=chimney_size,
                chimney_top_z=chimney_top_z, terminal=terminal, terminal_tip_z=tip_z,
                terminal_length=terminal_length, chimney_clearance=chimney_clearance,
                terminal_rise=terminal_rise, ridge_route=ridge_route, roof_corners=corners,
                test_points=test_points, earth_corners=earth_corners,
                earth_z=earth_z, coverage_reference_z=earth_z,
                protection_radius=radius, furthest_chimney=furthest_chimney,
                air_separation_bound=air_separation_bound,
                local_chimney_air_gap_pass=chimney_clearance >= air_separation_bound,
                # This old full-current screen deliberately remains conservative.
                # The resistor sensitivity study is NOT a compliance calculation.
                separation_check_status=('network_calculation_required' if direct_route
                                         else 'conservative_full_current_screen'),
                direct_downconductor=direct_route,
                direct_full_current_air_separation_bound=(.04*direct_path_length
                    if direct_path_length is not None else None),
                downconductor_count=5 if direct_route else 4,
                mounting='chimney_insulating_supports' if direct_route else 'independent',
                max_mesh_width=max(bypass_x-x0,x1-bypass_x)*sqrt(1+slope*slope),
                max_mesh_length=y1-y0)


def add_roof_plan(house, layout, *, camera_z, bathroom_lead):
    w, d = layout['width'], layout['depth']
    x0,y0,x1,y1 = layout['roof_bounds']
    drawing=house.add_drawing('hromosvod', x=w/2, y=d/2, z=camera_z,
        radius=6.9, height=13.8, storeys=[], door_annotations=False,
        automatic_plan_annotations=False, right_panel_width=78, scale=100)
    drawing.add_rectangle((0,0),(w,d), color='#999999',
                          name='Lightning facade reference')
    drawing.add_rectangle((x0,y0),(x1,y1), color='#555555',
                          name='Lightning roof outline')
    for x in (x0,x1):
        drawing.add_line((x,y0),(x,y1),color=CONDUCTOR_COLOR,line_width=.30,
                         name='Lightning eave conductor')
    for y in (y0,y1):
        drawing.add_line((x0,y),(x1,y),color=CONDUCTOR_COLOR,line_width=.30,
                         name='Lightning gable conductor')
    drawing.add_poly_line(layout['ridge_route'],color=CONDUCTOR_COLOR,line_width=.30,
                          name='Lightning ridge with chimney bypass')
    cx,cy=layout['chimney_center']; hx,hy=(v/2 for v in layout['chimney_size'])
    drawing.add_rectangle((cx-hx,cy-hy),(cx+hx,cy+hy),
                          name='Lightning chimney outline')
    drawing.add_text((cx,cy),'Komín',font_size=2,name='Lightning chimney label')
    tx,ty=layout['terminal']
    drawing.add_circle((tx,ty),.12,color=CONDUCTOR_COLOR,name='Lightning J1 terminal')
    drawing.add_line((tx-.17,ty),(tx+.17,ty),color=CONDUCTOR_COLOR,line_width=.2)
    drawing.add_line((tx,ty-.17),(tx,ty+.17),color=CONDUCTOR_COLOR,line_width=.2)
    drawing.add_text((tx-.30,ty+.40),'J1',font_size=2.5,color=LABEL_COLOR)
    direct=layout['direct_downconductor']
    if direct:
        drawing.add_poly_line((*direct['roof'], direct['test_point']),
            color=CONDUCTOR_COLOR,line_width=.30,name='Lightning direct down conductor S5')
        drawing.add_poly_line(direct['earth_route'],style='dash-dot',
            color=EARTH_COLOR,line_width=.18,name='Lightning existing side earth connection SZ5')
        for radius in (.11,.065):
            drawing.add_circle(direct['test_point'],radius,color=CONDUCTOR_COLOR,
                               name='Lightning test joint SZ5')
        drawing.add_text((x0-.45,cy+.35),'S5 / SZ5',font_size=2,color=LABEL_COLOR)
        drawing.add_text(((tx+x0)/2,cy-.30),'Přímá trasa od J1',font_size=2,color=LABEL_COLOR)
        # Two schematic insulating brackets, the same mounting as the detail.
        for y in (cy-.10,cy+.10):
            drawing.add_line((tx,y),(cx-hx,y),color='#777777',line_width=.16,
                             name='Lightning chimney insulating support plan')
    # Leaders show the material without placing text on the conductor.
    drawing.add_poly_line(((w/2,y1-.7),(w/2+.5,y1-1.25),(w/2+1.8,y1-1.25)),
                          color=LABEL_COLOR,line_width=.12)
    drawing.add_text((w/2+2.,y1-1.55),'AlMgSi Ø 8 mm',font_size=2.1,color=LABEL_COLOR)
    earth=layout['earth_corners']
    drawing.add_poly_line((*earth,earth[0]),style='dash-dot',color=EARTH_COLOR,line_width=.18,
                          name='Lightning foundation electrode projection')
    for i,(roof,test,ground) in enumerate(zip(layout['roof_corners'],layout['test_points'],earth),1):
        drawing.add_poly_line((roof,test),color=CONDUCTOR_COLOR,line_width=.30,
                              name=f'Lightning down conductor S{i}')
        drawing.add_line(ground,test,style='dash-dot',color=EARTH_COLOR,line_width=.18,
                         name=f'Lightning earth connection SZ{i}')
        drawing.add_circle(test,.11,color=CONDUCTOR_COLOR,
                           name=f'Lightning test joint SZ{i}')
        drawing.add_circle(test,.065,color=CONDUCTOR_COLOR)
        # Labels beyond the eaves; avoid the two dimension chains.
        left=i in (1,4); bottom=i in (1,2)
        position=(x0-.4 if left else x1+.4, y0-.35 if bottom else y1+.35)
        drawing.add_text(position,f'S{i} / SZ{i}',font_size=2,color=LABEL_COLOR)
    drawing.add_poly_line(bathroom_lead,style='dash-dot',color=EARTH_COLOR,line_width=.18,
                          name='Lightning existing HEP foundation lead')
    drawing.add_text((bathroom_lead[-1][0],bathroom_lead[-1][1]-.35),
                     'Vývod k HEP',font_size=2,color=LABEL_COLOR)
    drawing.add_text((w/2,y1+.8),'ZAHRADA',font_size=2.1)
    drawing.add_text((w*.75,y0-1.05),'ULICE',font_size=2.1)
    drawing.add_dimension((x0,y0),(x1,y0),offset=-.75,name='Lightning roof width')
    drawing.add_dimension((x0,y0),(x0,y1),offset=.8,name='Lightning roof depth')
    drawing.add_line_legend([
        dict(color=CONDUCTOR_COLOR,line_width=.30,description='Jímací vedení a svody, AlMgSi Ø 8 mm'),
        dict(color=EARTH_COLOR,style='dash-dot',line_width=.18,description='Zemnič FeZn 30×4 mm (průmět)'),
        dict(color='#555555',line_width=.20,description='Obrys střechy'),
    ])
    chimney_note = (f'J1: přednostně uchycení na komín; referenční odstup cca {layout["chimney_clearance"]*1000:g} mm. '
                    f'Vrchol referenčně {layout["terminal_rise"]*1000:g} mm nad hlavicí; konečné rozměry dle zvoleného systému. Detail dole.'
                    if direct else f'J1: samostatný oddálený jímač; vrchol min. {layout["terminal_rise"]*1000:g} mm nad korunou komína. Detail dole.')
    down_notes = ([
        'S1–S5: pět svodů; SZ1–SZ5: přístupné označené zkušební svorky.',
        'S5 přímo od J1 po východní střešní rovině a fasádě na boční vývod FeZn v ose stěny zahradních pokojů; podélný posun pod terénem.',
        'S1–S4 na rohové vývody téhož základového zemniče; provedení dle výkresu základů.',
        'Referenčně izolační podpěry třídy délky 1030 mm (např. DEHNiso); kóty nejsou stanovenou hodnotou s. Účinná izolace a kotvení dle systému výrobce.',
        'Pro provedení zkoordinovat výpočet s, kovové části a kotvení; přípravu komína nebo záložního střešního uchycení určit před provedením komína.',
        'Záložní řešení: oddálený J1 se systémovým izolovaným svodem HVI odpovídající třídy na společný zemnič; dodržet oblast koncovky a systémové podpěry.',
    ] if direct else [
        'S1–S4: čtyři svody po fasádě. SZ1–SZ4: přístupné označené zkušební svorky.',
        'Připojení na rohové vývody společného základového zemniče; provedení dle výkresu základů.',
    ])
    drawing.add_notes([
        'LPS III; střešní soustava po obvodu a hřebeni, obtok komína. Největší oka jsou menší než 15×15 m.',
        chimney_note,
        *down_notes,
        'HEP pod rozvaděčem v 0.04; využit vývod dosud označený pro koupelnu.',
        'Vodivé části střechy a instalace řešit při dodržení dostatečné vzdálenosti s; izolované uchycení J1 nesmí být přemostěno.',
        'Zachovat odstup svodů od vedení a venkovní jednotky TČ. Spoje a přechody materiálů chránit proti korozi.',
    ])
    return drawing


def add_chimney_detail(house, layout):
    cx,cy=layout['chimney_center']; hx,hy=(v/2 for v in layout['chimney_size'])
    tx,ty=layout['terminal']; top=layout['chimney_top_z']; tip=layout['terminal_tip_z']
    roof_z=lambda x:layout['ridge_z']-layout['slope']*abs(x-layout['width']/2)
    xmin,xmax=tx-.5,cx+1.
    low=min(roof_z(xmin),roof_z(xmax))-.35
    drawing=house.add_drawing('hromosvod_komin', x=(xmin+xmax)/2,
        y=(low+tip+.6)/2,z=1,radius=3.3,height=tip-low+1.2,storeys=[],
        door_annotations=False,automatic_plan_annotations=False,scale=50)
    drawing.add_poly_line(((xmin,roof_z(xmin)),(cx,roof_z(cx)),(xmax,roof_z(xmax))),
                          color='#555555',line_width=.2,name='Lightning detail roof')
    drawing.add_rectangle((cx-hx,roof_z(cx-hx)),(cx+hx,top),
                          name='Lightning detail chimney')
    drawing.add_line((tx,roof_z(tx)),(tx,tip),color=CONDUCTOR_COLOR,line_width=.35,
                     name='Lightning detail J1 mast')
    drawing.add_circle((tx,tip),.045,color=CONDUCTOR_COLOR)
    drawing.add_text((tx-.2,tip+.25),'J1',font_size=2.2,color=LABEL_COLOR)
    drawing.add_text((cx,top-.25),'Komín',font_size=2)
    if layout['direct_downconductor']:
        # Schematic elevations; exact bracket spacing follows the mounting system.
        for z in (top-.15,top-.85):
            drawing.add_line((tx,z),(cx-hx,z),color='#777777',line_width=.45,
                             name='Lightning chimney insulating bracket')
            drawing.add_line((cx-hx,z-.08),(cx-hx,z+.08),line_width=.30,
                             name='Lightning chimney bracket anchorage')
        drawing.add_poly_line(((tx,top-.65),(tx-.4,top-.85),(xmin,top-.85)),
                             color=LABEL_COLOR,line_width=.12)
        drawing.add_text((tx-.15,top-1.15),'Izolační podpěry',font_size=1.8,color=LABEL_COLOR)
        drawing.add_line((tx,roof_z(tx)),(xmin,roof_z(xmin)),
                         color=CONDUCTOR_COLOR,line_width=.35,name='Lightning detail direct route S5')
        drawing.add_text((xmin+.15,roof_z(xmin)+.25),'S5',font_size=1.9,color=LABEL_COLOR)
    drawing.add_dimension((cx+hx,top),(cx+hx,tip),offset=-.65,name='J1 rise above chimney')
    drawing.add_dimension((tx,roof_z(tx)),(cx-hx,roof_z(tx)),offset=-.35,
                          name='J1 air clearance from chimney')
    drawing.add_dimension((tx,roof_z(tx)),(tx,tip),offset=.35,name='J1 mast height from roof')
    # Envelope from the same low reference plane used by the coverage check.
    r=45.; reference=layout['coverage_reference_z']
    tip_height=tip-reference
    reach=sqrt(2*r*tip_height-tip_height*tip_height)
    curve=[]
    for i in range(41):
        x=tx+(xmax-tx)*i/40
        z=reference+r-sqrt(r*r-(reach-(x-tx))**2)
        curve.append((x,z))
    drawing.add_poly_line(curve,style='dashed',color='#777777',line_width=.12,
                          name='Lightning chimney local rolling sphere envelope')
    drawing.add_text((cx+.80,tip-.5),'R = 45 m',font_size=1.9,color='#555555')
    drawing.add_text((cx,low-.18),'Referenční detail u komína; kóty v mm, konečná sestava dle provedení',font_size=1.8)
    return drawing
