"""Draw the IS01 longitudinal sewer profile: python cov_profile.py."""

from html import escape
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import cov_design as design
from cov_route import profile_data
from drawing_title_block import load_title_block, title_block_svg
from pdf_utils import save_drawing_svg
from project_documents import COV_FOLDER, PROJECT_DIR, WORK_DIR

ROOT = Path(__file__).resolve().parent
NAME = 'IS01-D.2-02. Podélný profil kanalizace'
PDF = ROOT/PROJECT_DIR/COV_FOLDER/f'{NAME}.pdf'
SVG = ROOT/WORK_DIR/'cov_profile.svg'


def render():
    data = profile_data()
    nodes, levels = data['nodes'], data['levels']
    # Physical scales in mm per metre: horizontal 1:100, vertical 1:50.
    x = lambda station: 70+station*10
    y = lambda height: 139-(height-411)*20
    number = lambda value, digits=3: f'{value:.{digits}f}'.replace('.', ',')
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">',
             '<defs><pattern id="concrete" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 4L4 0" stroke="#888" stroke-width=".15"/></pattern>',
             '<marker id="flow" markerWidth="4" markerHeight="4" refX="3" refY="2" orient="auto"><path d="M0 0L4 2L0 4Z" fill="#8b4513"/></marker>',
             '<clipPath id="route-inset"><rect x="12" y="227" width="115" height="62"/></clipPath></defs>',
             '<rect width="420" height="297" fill="white"/>',
             '<g font-family="DejaVu Sans,sans-serif" fill="black" stroke="black" stroke-width=".2">']

    def text(xx, yy, value, size=2.5, anchor='start', extra=''):
        parts.append(f'<text x="{xx:g}" y="{yy:g}" font-size="{size:g}" text-anchor="{anchor}" stroke="none" {extra}>{escape(value)}</text>')

    def line(x1, y1, x2, y2, extra=''):
        parts.append(f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" fill="none" {extra}/>')

    def rect(xx, yy, width, height, fill='white', extra=''):
        parts.append(f'<rect x="{xx:g}" y="{yy:g}" width="{width:g}" height="{height:g}" fill="{fill}" {extra}/>')

    def poly(points, extra=''):
        path = 'M'+'L'.join(f'{a:g},{b:g}' for a, b in points)
        parts.append(f'<path d="{path}" fill="none" {extra}/>')

    text(12, 14, 'PODÉLNÝ PROFIL KANALIZACE', 4.5, extra='font-weight="bold"')
    text(12, 21, 'SO01 → ČOV IS01 → odvodňovací systém', 2.8)
    text(247, 14, 'Délky 1:100 / výšky 1:50', 2.6)
    text(247, 21, 'Výšky v m Bpv, délky v m; ±0,000 = '+number(levels['datum']), 2.4)
    text(12, 34, 'VÝŠKOVÁ KONCEPCE', 2.8, extra='font-weight="bold"')
    text(12, 40, 'DN/OD 160 – gravitační přípojka', 2.4)

    # Current tank, access shaft and foundation at true vertical scale.
    entry, exit_ = nodes[1], nodes[2]
    tank_left, tank_right = x(entry['station_m']), x(exit_['station_m'])
    tank_mid = (tank_left+tank_right)/2
    rect(tank_left-2, y(levels['bottom']), tank_right-tank_left+4,
         design.BASE_THICKNESS*20, 'url(#concrete)', 'stroke-width=".3"')
    rect(tank_left, y(levels['top']), tank_right-tank_left, design.BODY_HEIGHT*20,
         'url(#concrete)', 'stroke-width=".4"')
    rect(tank_left+1.55, y(levels['top'])+3, tank_right-tank_left-3.1,
         design.BODY_HEIGHT*20-6.1)
    rect(tank_mid-4, y(levels['grade']), 8, levels['access_height']*20, 'url(#concrete)')
    rect(tank_mid-3, y(levels['grade']), 6, levels['access_height']*20+3)
    line(tank_mid-4.5, y(levels['grade']), tank_mid+4.5, y(levels['grade']), 'stroke-width=".7"')
    text(tank_mid, 33, 'ČOV IS01', 2.8, 'middle', 'font-weight="bold"')
    text(tank_mid, 38, design.VARIANT, 2.3, 'middle')
    text(tank_mid, 43, 'přístupová část '+number(levels['access_height']*1000, 0)+' mm', 2.2, 'middle')
    line(tank_mid, 45, tank_mid, y(levels['grade'])-2, 'stroke-width=".13"')

    # Ground reference and proposed pipes. Heights beyond the tank remain
    # expressly conditional on the receiving level, not surveyed as-built data.
    terrain_points = [(x(n['station_m']), y(n['ground_bpv_m'])) for n in nodes]
    poly(terrain_points, 'stroke="#666" stroke-width=".35" stroke-dasharray="2 1"')
    for segment, a, b in zip(data['segments'], nodes, nodes[1:]):
        if segment['kind'] == 'tank':
            continue
        for offset in (0, design.PIPE_OUTSIDE_DIAMETER):
            line(x(a['station_m']), y(a['invert_bpv_m']+offset),
                 x(b['station_m']), y(b['invert_bpv_m']+offset),
                 'stroke="#8b4513" stroke-width=".5"')
        t1, t2 = .42, .62
        axy = (x(a['station_m']), y(a['invert_bpv_m']+.08))
        bxy = (x(b['station_m']), y(b['invert_bpv_m']+.08))
        line(*(axy[i]+t1*(bxy[i]-axy[i]) for i in (0, 1)),
             *(axy[i]+t2*(bxy[i]-axy[i]) for i in (0, 1)),
             'stroke="#8b4513" stroke-width=".2" marker-end="url(#flow)"')

    # Generic inspection chambers, with sampling on the treated-water side.
    for n in nodes[3:5]:
        xx, top, bottom = x(n['station_m']), y(n['ground_bpv_m']), y(n['invert_bpv_m'])
        rect(xx-2, top, 4, bottom-top+1.5, '#fff')
        line(xx-2.7, top, xx+2.7, top, 'stroke-width=".5"')
        line(xx-2, bottom, xx+2, bottom, 'stroke="#8b4513" stroke-width=".5"')
    # Terminal outlet is represented at the reference receiving level.
    end = nodes[-1]
    line(x(end['station_m']), y(end['invert_bpv_m'])-4,
         x(end['station_m']), y(end['invert_bpv_m'])+4, 'stroke-width=".7"')
    for i, n in enumerate(nodes):
        xx = x(n['station_m'])
        if i not in (1, 2):
            label_x = xx if i < 4 else xx+(-7 if i == 4 else 23)
            label_y = 33 if i != 5 else 43
            names = ('Vývod SO01', '', '', 'RŠ1 – revize / vzorkování', 'RŠ2', 'Napojení do odvodnění')
            text(label_x, label_y, names[i], 2.35, 'middle')
            poly([(label_x, label_y+2), (xx, label_y+6),
                  (xx, y(n['ground_bpv_m'])-2)], 'stroke="#555" stroke-width=".13"')
        line(xx, y(n['invert_bpv_m'])+2, xx, 146, 'stroke="#aaa" stroke-width=".12"')
    text(365, 58, 'Kóta napojení', 2.4)
    text(365, 63, number(end['invert_bpv_m'])+' m Bpv', 2.8, extra='font-weight="bold"')
    text(365, 68, 'dle schváleného podkladu', 2.1)
    line(365, 70, x(end['station_m']), y(end['invert_bpv_m']), 'stroke-width=".13"')
    text(365, 90, 'Gravitační spád', 2.4)
    text(365, 95, number(data['downstream_slope']*100, 2)+' %', 3, extra='font-weight="bold"')
    text(365, 100, 'za ČOV k napojení', 2.1)
    text(365, 114, 'Celková délka', 2.4)
    text(365, 119, number(data['total_length_m'])+' m', 3, extra='font-weight="bold"')
    line(66, 139, x(end['station_m'])+2, 139, 'stroke-width=".3"')
    text(12, 140, 'Srovnávací rovina 411,000', 2.3)

    # Standard profile schedule; columns remain aligned with chainage above.
    table_left, table_right, table_top = 12, x(end['station_m'])+5, 147
    rows = [('Staničení [m]', 'station_m'), ('Úroveň terénu [m Bpv]', 'ground_bpv_m'),
            ('Dno / spodní obálka [m Bpv]', 'invert_bpv_m'),
            ('Krytí nad vrcholem [m]', 'cover_m'),
            ('Hloubka výkopu [m]', 'excavation_depth_m')]
    for i, (label, key) in enumerate(rows):
        yy = table_top+i*8
        line(table_left, yy, table_right, yy, 'stroke="#999" stroke-width=".15"')
        text(table_left+1, yy+5.3, label, 2.3)
        for n in nodes:
            text(x(n['station_m']), yy+5.3, number(n[key]), 2.3, 'middle')
    for row_index, label in enumerate(('Délka úseku [m]', 'Spád úseku', 'Materiál / světlost'), start=5):
        yy = table_top+row_index*8
        line(table_left, yy, table_right, yy, 'stroke="#999" stroke-width=".15"')
        text(table_left+1, yy+5.3, label, 2.3)
        for segment, a, b in zip(data['segments'], nodes, nodes[1:]):
            middle = (x(a['station_m'])+x(b['station_m']))/2
            if row_index == 5:
                value = number(segment['length_m'])
            elif row_index == 6:
                value = 'ČOV' if segment['kind'] == 'tank' else number(segment['slope']*100, 2)+' %'
            else:
                value = 'ČOV' if segment['kind'] == 'tank' else 'PVC-U DN/OD 160'
            text(middle, yy+5.3, value, 2.0 if row_index == 7 else 2.3, 'middle')
    line(table_left, table_top+64, table_right, table_top+64, 'stroke="#777" stroke-width=".2"')
    line(65, table_top, 65, table_top+64, 'stroke="#999" stroke-width=".15"')
    for n in nodes:
        line(x(n['station_m']), table_top, x(n['station_m']), table_top+40,
             'stroke="#ccc" stroke-width=".12"')

    # North-up route inset, clipped to its own frame. Cadastral parcel edges
    # provide context without claiming that the reference pipes are as-built.
    from cadastral_situation import NorthUpFrame, cadastral_parcel_area
    from pyproj import CRS
    from survey_points import read_survey_groups, named_survey_groups, SurveyAxes
    from site_plan_annotations import model_map_point
    from roof_frame_3d import HouseInputs
    frame = NorthUpFrame.at(-data['centre_survey_yx_m'][0], -data['centre_survey_yx_m'][1],
                           CRS.from_epsg(5514))
    route_local = [frame.to_local(-n['Y'], -n['X']) for n in nodes]
    house = HouseInputs(ROOT/'house2.py')
    groups = named_survey_groups(read_survey_groups(ROOT/'points.txt'))
    axes = SurveyAxes.from_polylines(groups['street'], groups['neighbour'])
    width, depth = house.get('HOUSE_WIDTH'), house.get('HOUSE_DEPTH')
    house_corners = [model_map_point(a, b, axes, frame, width, depth)
                     for a, b in ((0, 0), (width, 0), (width, depth), (0, depth), (0, 0))]
    xs, ys = zip(*(route_local+house_corners))
    min_x, max_x, min_y, max_y = min(xs)-2, max(xs)+2, min(ys)-2, max(ys)+2
    factor = min(105/(max_x-min_x), 54/(max_y-min_y))
    inset_x, inset_y = 17+(105-(max_x-min_x)*factor)/2, 232+(54-(max_y-min_y)*factor)/2
    paper = lambda point: (inset_x+(point[0]-min_x)*factor, inset_y+(max_y-point[1])*factor)
    text(12, 222, 'SCHÉMA TRASY – SEVER NAHOŘE', 2.5, extra='font-weight="bold"')
    parts.append('<g clip-path="url(#route-inset)">')
    rect(12, 227, 115, 62, '#fff', 'stroke="#aaa"')
    for parcel in ('105', '107', '343/146', '115/1'):
        polygon = cadastral_parcel_area(ROOT/'katastr/679453', (parcel,), frame)
        shapes = list(polygon.geoms) if polygon.geom_type == 'MultiPolygon' else [polygon]
        for shape in shapes:
            poly([paper(p) for p in shape.exterior.coords], 'stroke="#aaa" stroke-width=".15"')
    points = [paper(p) for p in house_corners]
    path = 'M'+'L'.join(f'{a:g},{b:g}' for a, b in points)+'Z'
    parts.append(f'<path d="{path}" fill="#f8d2d2" stroke="#d32222" stroke-width=".35"/>')
    for i in (0, 2, 3, 4):
        poly([paper(route_local[i]), paper(route_local[i+1])], 'stroke="#8b4513" stroke-width=".45"')
    xx, yy = paper((0, 0))
    parts.append(f'<circle cx="{xx:g}" cy="{yy:g}" r="{design.DIAMETER/2*factor:g}" fill="#fff3e8" stroke="#8b4513" stroke-width=".3"/>')
    text(xx+2, yy-2, 'ČOV', 2)
    for i in (3, 4, 5):
        xx, yy = paper(route_local[i])
        parts.append(f'<circle cx="{xx:g}" cy="{yy:g}" r=".65" fill="white" stroke="#8b4513"/>')
        if i == 4:
            text(xx-3, yy-4, 'RŠ2', 1.9, 'end')
            line(xx-2.5, yy-3, xx, yy-.8, 'stroke="#777" stroke-width=".1"')
        else:
            text(xx+1.5, yy+4 if i == 5 else yy-2,
                 'Napojení' if i == 5 else 'RŠ1', 1.9)
    parts.append('</g>')
    line(122, 240, 122, 231, 'stroke-width=".3"')
    parts.append('<path d="M122 231l-1.5 3h3Z" fill="black"/>')
    text(122, 230, 'S', 2.3, 'middle')
    text(12, 293, 'Půdorysné schéma bez měřítka.', 1.9)

    text(134, 222, 'POZNÁMKY', 2.5, extra='font-weight="bold"')
    notes = [
        '• Napojení 412,860 m Bpv a terén navazují na schválený',
        '  podklad přípojky. Trasa sleduje stávající koridor.',
        '• Spád za ČOV je navržen souvisle ke kótě napojení.',
        '• Potrubí pod základovým pasem v ochranné chráničce.',
        f'• Krytí u domu {number(levels["house_pipe_cover"],2)} m.',
        '• Základová deska ČOV ŽB 150 mm; pochozí poklop.',
        '• Odběr vzorků v RŠ1 před smísením s ostatními vodami.',
        '• Výkop u potrubí: spodní obálka + 150 mm lože;',
        '  u ČOV po spodní líc desky. Pažení dle podmínek.',
        '• Sítě při zemních pracích chránit před poškozením.',
        '• Směrové změny systémovými oblouky, revize přístupně.',
        '• Osazení ČOV navazuje na řez IS01-D.2-01.',
    ]
    for i, note in enumerate(notes):
        text(134, 228+4.7*i, note, 2.3)
    parts.append('</g>')
    settings = load_title_block(SVG)
    settings['responsible_designer'] = ''
    parts.append(title_block_svg(settings, filename=f'{NAME}.pdf',
                                scale='1:100 / 1:50', paper='A3', x=330, y=228))
    parts.append('<metadata>'+escape(json.dumps(data, ensure_ascii=False))+'</metadata></svg>')
    SVG.parent.mkdir(parents=True, exist_ok=True)
    SVG.write_text('\n'.join(parts), encoding='utf-8')
    PDF.parent.mkdir(parents=True, exist_ok=True)
    published = save_drawing_svg(SVG, PDF)
    with TemporaryDirectory(prefix='.cov-profile-', dir=PDF.parent) as temp:
        output = Path(temp)/PDF.name
        subprocess.run(['inkscape', str(published), f'--export-filename={output}',
                        '--export-type=pdf', '--export-area-page', '--batch-process'], check=True)
        output.replace(PDF)
    print(PDF)
    print('Total length:', data['total_length_m'], 'downstream slope:', data['downstream_slope'])


if __name__ == '__main__':
    render()
