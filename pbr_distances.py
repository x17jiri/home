"""Preliminary fire-radiation calculation and north-up PBŘ situation.

Run with .venv-pdf/bin/python pbr_distances.py. Reads the existing IFC;
does not execute house2.py or regenerate building drawings. This is a
conditional radiation study, not a complete normative PNP assessment.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from html import escape
import json
from math import ceil, log10, pi
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from textwrap import wrap

import contourpy
import numpy as np
from scipy.optimize import brentq
from shapely.geometry import Point, Polygon, box, shape
from shapely.ops import nearest_points, transform, unary_union

from pdf_utils import markdown_to_pdf, save_drawing_svg
from project_documents import WORK_DIR
from roof_frame_3d import HouseInputs

ROOT = Path(__file__).resolve().parent
FOLDER = ROOT / 'official/SO01/D.3. Požárně bezpečnostní řešení'
CALC_TITLE = 'D.3-02. Odstupové vzdálenosti – předběžný výpočet'
DRAWING_TITLE = 'D.3-03. Odstupové vzdálenosti – situace'
CRITICAL_FLUX = 18.5  # kW/m², radiation to building materials, not escape routes.
BASE_FIRE_LOAD = 40.
SEPARATION_FIRE_LOAD_INCREMENT = 0.  # DP1 main structure; top-storey roof exception.
DESIGN_FIRE_LOAD = BASE_FIRE_LOAD+SEPARATION_FIRE_LOAD_INCREMENT
SENSITIVITY_FIRE_LOADS = (40., 45., 50., 55.)  # Only DESIGN_FIRE_LOAD selects the issued envelope.
ROOF_EXEMPTION_TEXT = (
    'Střešní plášť se podle čl. 8.15.4 b)1) ČSN 73 0802 nepovažuje za požárně '
    'otevřenou plochu: požární úsek je ve II. SPB, požadavek na požární odolnost '
    'střešního pláště je nulový a pᵥ = 40 kg/m² ≤ 50 kg/m². '
    'Požadavek R 15 na nosnou konstrukci střechy tím není dotčen.'
)
STEFAN_BOLTZMANN = 5.67e-11  # kW/(m² K⁴); matches historical reference rounding.
LABELS = {'street': 'Uliční fasáda', 'garden': 'Zahradní fasáda', 'entry': 'Boční vstupní fasáda'}
OPENING_LABELS = {
    'Garage sectional door': 'Garážová vrata',
    'Basement front door S.05': 'Vstup do suterénu',
    'Pokoj 3 window': 'Okno pokoje 0.03',
    'Koupelna window': 'Okno koupelny 0.05',
    'Living room front window': 'Uliční okno 2.NP',
    'Pokoj 1 window': 'Zahradní okno 0.01',
    'Pokoj 2 window': 'Zahradní okno 0.02',
    'Living room back window 1': 'Zahradní okno 2.NP – 1',
    'Living room back window 2': 'Zahradní okno 2.NP – 2',
    'Entrance door': 'Vstupní dveře 1.NP',
}


@dataclass(frozen=True)
class Opening:
    name: str
    facade: str
    u0: float
    u1: float
    z0: float
    z1: float
    plane: float

    @property
    def width(self):
        return self.u1-self.u0

    @property
    def height(self):
        return self.z1-self.z0

    @property
    def midpoint(self):
        return (self.u0+self.u1)/2


def emitted_flux(fire_load):
    if not np.isfinite(fire_load) or fire_load <= 0:
        raise ValueError('Fire load must be positive and finite')
    temperature = 20+345*log10(8*fire_load+1)
    return STEFAN_BOLTZMANN*(temperature+273)**4


def corner_factor(x, z, distance):
    a, b = np.sqrt(x*x+distance*distance), np.sqrt(z*z+distance*distance)
    return (x/a*np.arctan(z/a)+z/b*np.arctan(x/b))/(2*pi)


def rectangle_factors(x0, x1, z0, z1, distance):
    """Analytic parallel and horizontal-tangent irradiance-vector components.

    Coordinates are emitter minus receiver. Integrands are respectively
    d²/(πr⁴) and dx/(πr⁴), with d positive on the outward side of the wall.
    """
    parallel = (corner_factor(x1, z1, distance)-corner_factor(x0, z1, distance)
                -corner_factor(x1, z0, distance)+corner_factor(x0, z0, distance))

    def edge(x):
        a = np.sqrt(distance*distance+x*x)
        return (np.arctan(z1/a)-np.arctan(z0/a))/a

    tangent = distance/(2*pi)*(edge(x0)-edge(x1))
    return np.maximum(parallel, 0), tangent


def rectangle_vertical_bound(x0, x1, z0, z1, distance):
    """Upper bound over vertical receiver orientations for one rectangle.

    For a horizontal angular span <= 90° all ray dot products with the
    integrated vector's optimal normal are nonnegative: hypot is exact.
    For the wider near-field cone use the general physical upper bound 1,
    avoiding the invalid integration of negative receiver cosines.
    """
    parallel, tangent = rectangle_factors(x0, x1, z0, z1, distance)
    span = np.arctan2(x1, distance)-np.arctan2(x0, distance)
    return np.where(span > pi/2, 1., np.minimum(1., np.hypot(parallel, tangent)))


def centred_distance(width, height, fire_load, fraction=1.):
    if min(width, height, fraction) <= 0 or fraction > 1:
        raise ValueError('Positive dimensions and a fraction in (0, 1] are required')
    flux = emitted_flux(fire_load)*fraction
    if flux <= CRITICAL_FLUX:
        return 0.
    return brentq(lambda d: 4*corner_factor(width/2, height/2, d)*flux-CRITICAL_FLUX,
                  1e-8, max(width, height)*100)


def read_openings(ifc_path=ROOT/'house2.ifc', source=ROOT/'house2.py'):
    import ifcopenshell
    import ifcopenshell.geom
    if ifc_path.stat().st_mtime < source.stat().st_mtime:
        raise ValueError('house2.ifc predates house2.py; update the IFC before calculating fire distances')
    g = HouseInputs(source).get
    width, depth = g('HOUSE_WIDTH'), g('HOUSE_DEPTH')
    facade = g('FACADE_INSULATION_THICKNESS')+g('FACADE_THICKNESS')
    model = ifcopenshell.open(str(ifc_path))
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    openings = []
    for product in model.by_type('IfcWindow')+model.by_type('IfcDoor'):
        if product.Name not in OPENING_LABELS:
            continue
        fills = product.FillsVoids
        if len(fills) != 1:
            raise ValueError(f'Expected one construction opening for {product.Name}')
        geometry = ifcopenshell.geom.create_shape(settings, fills[0].RelatingOpeningElement)
        vertices = np.asarray(geometry.geometry.verts).reshape(-1, 3)
        lo, hi = vertices.min(axis=0), vertices.max(axis=0)
        # Fail rather than silently classify a relocated window to the wrong wall.
        if lo[1] < .05 and hi[1] < .5:
            face, axis, plane = 'street', 0, -facade
        elif lo[1] > depth-.5 and hi[1] > depth-.05:
            face, axis, plane = 'garden', 0, depth+facade
        elif lo[0] > width-.5 and hi[0] > width-.05:
            face, axis, plane = 'entry', 1, width+facade
        else:
            raise ValueError(f'Unexpected exterior opening position: {product.Name}')
        openings.append(Opening(OPENING_LABELS[product.Name], face, float(lo[axis]),
                                float(hi[axis]), float(lo[2]), float(hi[2]), plane))
    if len(openings) != len(OPENING_LABELS):
        raise ValueError('The exterior opening inventory changed; update the PBŘ mapping')
    order = {'street': 0, 'garden': 1, 'entry': 2}
    openings.sort(key=lambda o: (order[o.facade], round(o.z0, 3), o.u0))
    return openings, width, depth


def projected_field(openings, x, y, *, z_step=.10):
    """Maximise a conservative sum over heights and receiver orientations.

    All openings radiate simultaneously, including different floors/facades.
    Each opening is allowed its own optimal vertical receiver orientation;
    summing these maxima bounds a single common receiver's irradiance.
    No credit for terrain, walls, external screening or low view height.
    """
    xx, yy = np.meshgrid(x, y)
    bottom, top = min(o.z0 for o in openings), max(o.z1 for o in openings)
    zs = np.unique(np.r_[np.arange(bottom, top, z_step), top,
                         [(o.z0+o.z1)/2 for o in openings]])
    result = np.zeros_like(xx)
    entries = []
    for o in openings:
        u = yy if o.facade == 'entry' else xx
        distance = {'street': o.plane-yy, 'garden': yy-o.plane,
                    'entry': xx-o.plane}[o.facade]
        forward = distance > 1e-8
        entries.append((o, o.u0-u, o.u1-u, np.maximum(distance, 1e-6), forward))
    for z in zs:
        total = np.zeros_like(xx)
        for o, x0, x1, d, forward in entries:
            factor = rectangle_vertical_bound(x0, x1, o.z0-z, o.z1-z, d)
            total += np.where(forward, factor, 0.)
        result = np.maximum(result, total)
    return result


def contour_polygon(x, y, field, threshold):
    generator = contourpy.contour_generator(x=x, y=y, z=field, fill_type='OuterOffset')
    points, offsets = generator.filled(threshold, float(field.max())+1)
    polygons = []
    for vertices, breaks in zip(points, offsets):
        rings = [vertices[a:b] for a, b in zip(breaks, breaks[1:])]
        polygon = Polygon(rings[0], rings[1:])
        if not polygon.is_valid:
            polygon = polygon.buffer(0)
        polygons.append(polygon)
    return unary_union(polygons)


def calculate(openings, width, depth, *, step=.10, z_step=.10):
    x = np.arange(-8., width+8.+step/2, step)
    y = np.arange(-8., depth+8.+step/2, step)
    factor = projected_field(openings, x, y, z_step=z_step)
    # Entire computed boundary must be inside the grid, not clipped to its edge.
    edge = np.r_[factor[0], factor[-1], factor[:, 0], factor[:, -1]]
    if np.max(edge)*emitted_flux(max(SENSITIVITY_FIRE_LOADS)) >= CRITICAL_FLUX:
        raise ValueError('Radiation field reaches the calculation boundary')
    polygons = {pv: contour_polygon(x, y, factor, CRITICAL_FLUX/emitted_flux(pv))
                for pv in SENSITIVITY_FIRE_LOADS}
    return polygons


def facade_extents(polygon, width, depth, facade):
    """Farthest normal projection from each outer façade (global envelope)."""
    x0, y0, x1, y1 = polygon.bounds
    return {'street': max(0., -facade-y0), 'garden': max(0., y1-depth-facade),
            'entry': max(0., x1-width-facade)}


def fmt(value, digits=2):
    return f'{value:.{digits}f}'.replace('.', ',')


def rounded_up(value):
    return ceil(value*20-1e-9)/20


def prepare_site(width, depth):
    from cadastral_situation import DEFAULT_CADASTRE, NorthUpFrame, cadastral_parcel_area, layer_features
    from pyproj import CRS
    from site_plan_annotations import SITE_PARCELS, model_map_point
    from survey_points import HOUSE_PLACEMENT, SurveyAxes, named_survey_groups, read_survey_groups
    groups = named_survey_groups(read_survey_groups(ROOT/'points.txt'))
    axes = SurveyAxes.from_polylines(groups['street'], groups['neighbour'])
    survey_center = axes.frame.to_survey(*axes.to_local(*HOUSE_PLACEMENT.center))
    frame = NorthUpFrame.at(-survey_center[0], -survey_center[1],
                           CRS.from_wkt((DEFAULT_CADASTRE/'PARCELY_KN_P.prj').read_text()))

    def placed(x, y):
        return model_map_point(x, y, axes, frame, width, depth)

    site = cadastral_parcel_area(DEFAULT_CADASTRE, SITE_PARCELS, frame)
    buildings, demolition = [], []
    # Only nearby features; local frame is centred on the proposed house.
    corners = [frame.to_grid(x, y) for x in (-40, 40) for y in (-40, 40)]
    bbox = (min(p[0] for p in corners), min(p[1] for p in corners),
            max(p[0] for p in corners), max(p[1] for p in corners))
    for record, feature in layer_features(DEFAULT_CADASTRE, 'BUDOVY_P', bbox):
        geometry = transform(frame.to_local, shape(feature.__geo_interface__))
        if geometry.intersection(site).area > geometry.area*.5:
            demolition.append(geometry)
        else:
            buildings.append((record, geometry))
    parcels = {}
    for number in ('102', '107'):
        parcel = cadastral_parcel_area(DEFAULT_CADASTRE, (number,), frame)
        candidates = [b for _, b in buildings if b.intersection(parcel).area > b.area*.5]
        if not candidates:
            raise ValueError(f'No neighbouring house found on parcel {number}')
        parcels[number] = min(candidates, key=lambda b: b.distance(Point(0, 0)))
    return dict(frame=frame, placed=placed, site=site, buildings=buildings, parcels=parcels,
                demolition=demolition, cadastre=DEFAULT_CADASTRE, bbox=bbox)


def transformed_geometry(geometry, placed):
    # Shapely first tries vector arguments; pointwise adapter also supports them.
    def mapping(x, y, z=None):
        if np.isscalar(x):
            return placed(x, y)
        p = [placed(a, b) for a, b in zip(x, y)]
        return tuple(zip(*p))
    return transform(mapping, geometry)


def facade_summary(result, openings):
    """Report bounding geometry without replacing the positional radiation sum."""
    rows = []
    for face, label in LABELS.items():
        members = [(i, o) for i, o in enumerate(openings, 1) if o.facade == face]
        if not members:
            continue
        length = max(o.u1 for _, o in members)-min(o.u0 for _, o in members)
        height = max(o.z1 for _, o in members)-min(o.z0 for _, o in members)
        area = length*height
        open_area = sum(o.width*o.height for _, o in members)
        rows.append(dict(facade=face, label=label, ids=[f'O{i}' for i, _ in members],
                         length=length, height=height, area=area, open_area=open_area,
                         percentage=100*open_area/area,
                         distance=rounded_up(result['facade_distances_m'][face])))
    return rows


def fire_load_statement(result):
    """Keep the chosen load and its explanation consistent in both reports."""
    load = result['selected_fire_load_kg_m2']
    increment = load-BASE_FIRE_LOAD
    basis = ('Pro nehořlavý konstrukční systém se pro odstupové vzdálenosti '
             'neuplatňuje zvýšení podle čl. 10.4.4 ČSN 73 0802.' if increment == 0 else
             f'Pro odstupové vzdálenosti je použito návrhové zvýšení '
             f'o {fmt(increment, 0)} kg/m² podle čl. 10.4.4 ČSN 73 0802.')
    return (f'Základní výpočtové požární zatížení rodinného domu je '
            f'**pᵥ = {fmt(BASE_FIRE_LOAD, 0)} kg/m²**. {basis} '
            f'Použije se **pᵥ = {fmt(load, 0)} kg/m²**, emitovaný tepelný tok '
            f'**I₀ = {fmt(emitted_flux(load))} kW/m²** a mezní přijímaný tok '
            f'**{fmt(result["critical_flux_kw_m2"], 1)} kW/m²**.')


def facade_summary_markdown(result, openings):
    lines = [
        'Otvory jsou pro přehled seskupeny podle fasád. Každá skupina zahrnuje '
        'všechny uvedené otvory dané fasády včetně různých podlaží. '
        'Označení O1–O10 odpovídá výpočtu D.3-02 a situaci D.3-03.', '',
        fire_load_statement(result), '',
        '| Fasáda / skupina | l [m] | hᵤ [m] | Sₚ [m²] | Sₚₒ [m²] | pₒ [%] | d [m] |',
        '|---|---:|---:|---:|---:|---:|---:|',
    ]
    for row in facade_summary(result, openings):
        ids = ', '.join(row['ids'])
        lines.append(f'| {row["label"]} ({ids}) | {fmt(row["length"], 3)} | '
                     f'{fmt(row["height"], 3)} | {fmt(row["area"], 3)} | '
                     f'{fmt(row["open_area"], 3)} | {fmt(row["percentage"], 1)} | '
                     f'**{fmt(row["distance"])}** |')
    lines += [
        '', '**Význam veličin:** l a hᵤ jsou šířka a výška nejmenšího obdélníku '
        'obsahujícího otvory skupiny; Sₚ = l × hᵤ; Sₚₒ je součet ploch stavebních '
        'otvorů; pₒ = 100 × Sₚₒ / Sₚ. Všechny uvedené otvory se uvažují jako '
        'zcela požárně otevřené.', '',
        '**Vzdálenost d** je největší kolmý dosah společné obálky sálání od '
        'vnějšího líce příslušné fasády, včetně numerického přídavku '
        f'{fmt(result["outward_numerical_allowance_m"])} m, zaokrouhlený nahoru '
        'na 0,05 m. Zahrnuje současné sálání všech otvorů domu; nejde o odstup '
        'samostatného okna. Obdélníky a procenta v tabulce slouží k přehledu '
        'geometrie, nikoli k rovnoměrnému rozdělení sálání po celé fasádě. '
        'Skutečné polohy otvorů a jejich vzájemné působení zůstávají ve výpočtu '
        'zachovány i tam, kde pₒ nedosahuje 40 %. Podmínky platnosti obálky '
        'jsou uvedeny v navazujícím textu a ve výpočtu D.3-02.', '',
    ]
    return '\n'.join(lines)


def main_report_tables(result, openings):
    lines = [facade_summary_markdown(result, openings),
             '**Rozpis otvorů zahrnutých do jednotlivých skupin:**', '',
             '| Č. | Fasáda | Otvor | Šířka × výška [m] | Plocha [m²] |',
             '|---|---|---|---|---:|']
    short_labels = {'street': 'Uliční', 'garden': 'Zahradní', 'entry': 'Vstupní'}
    for i, o in enumerate(openings, 1):
        lines.append(f'| O{i} | {short_labels[o.facade]} | {o.name} | '
                     f'{fmt(o.width, 3)} × {fmt(o.height, 3)} | '
                     f'{fmt(o.width*o.height, 3)} |')
    return '\n'.join(lines)+'\n'


def update_main_report(result, openings):
    """Refresh only the generated tables, preserving hand-edited PBŘ prose."""
    source = FOLDER/'src'/'D.3-01. Požárně bezpečnostní řešení.md'
    document = source.read_text(encoding='utf-8')
    start = '[pbr-opening-tables-start]: #'
    end = '[pbr-opening-tables-end]: #'
    block = start+'\n\n'+main_report_tables(result, openings)+'\n'+end
    if start in document:
        if document.count(start) != 1 or document.count(end) != 1:
            raise ValueError('Expected exactly one generated PBŘ opening table block')
        document = re.sub(re.escape(start)+r'.*?'+re.escape(end),
                          lambda _: block, document, count=1, flags=re.S)
    else:
        old = r'Následující přehled poskytuje rozměry stavebních otvorů.*?(?=Při sklonu střechy)'
        document, count = re.subn(old, lambda _: block+'\n\n', document, count=1, flags=re.S)
        if count != 1:
            raise ValueError('Cannot locate the existing PBŘ opening inventory')
    document = document.replace(
        'Odstupové vzdálenosti jsou stanoveny podle přílohy F ČSN 73 0802.',
        'Odstupové vzdálenosti od požárně otevřených ploch jsou posouzeny '
        'výpočtem sálání v návaznosti na ČSN 73 0802 a ČSN 73 0833.')
    source.write_text(document, encoding='utf-8')
    markdown_to_pdf(source, FOLDER/'D.3-01. Požárně bezpečnostní řešení.pdf')


def write_report(result, openings):
    lines = [f'# {CALC_TITLE}', '', '**SO 01 – RD Lažánky; pracovní podklad pro zpracovatele PBŘ**',
             '', f'Datum: {date.today().day}. {date.today().month}. {date.today().year}', '',
             '## 1. Rozsah a návrhové předpoklady', '',
             'Výpočet určuje předběžnou půdorysnou obálku tepelného sálání z aktuálních oken, '
             'dveří a garážových vrat. Navazuje na kapitolu 7 zprávy D.3-01 a výkres D.3-03. '
             'Hodnotí společný požární úsek domu včetně suterénní garáže; všechny otvory '
             'se uvažují současně, i v různých podlažích. Vnější terén, opěrné stěny, '
             'výškový rozdíl sousedů ani jiné překážky nesnižují vypočtený dosah.', '',
             '| Vstup | Pracovní hodnota |', '|---|---|',
             f'| Základní výpočtové požární zatížení OB1 | {fmt(BASE_FIRE_LOAD, 0)} kg/m² |',
             '| Konstrukční systém | Nehořlavý; nosné stěny a stropy DP1, výjimka pro poslední užitné NP podle čl. 7.2.12 b) ČSN 73 0802 |',
             '| Zvýšení pro odstupové vzdálenosti podle čl. 10.4.4 ČSN 73 0802 | Neuplatňuje se, 0 kg/m² |',
             f'| Výpočtová hodnota pro odstupy otvorů a zákres | **{fmt(DESIGN_FIRE_LOAD, 0)} kg/m²** |',
             '| Emisivita | 1,0 |',
             '| Kritický tepelný tok | 18,5 kW/m² pro přenos mezi stavbami |',
             '| Požární otevřenost výplní | 100 % každého stavebního otvoru |',
             '| Ostatní plochy fasád | Nehořlavé zděné konstrukce; bez dalších požárně otevřených ploch |',
             '| Střešní plášť | Nepovažuje se za požárně otevřenou plochu podle čl. 8.15.4 b)1) ČSN 73 0802 |',
             '| Okraje a přesahy střechy | Samostatné navazující posouzení; nejsou zahrnuty do obálky otvorů |',
             '| Numerický přídavek k obálce | 0,10 m směrem ven |', '',
             ROOF_EXEMPTION_TEXT, '',
             '**Rozsah výsledku:** plocha střešního pláště se jako sálavý zdroj nepřidává; '
             'velké odstupy ze scénáře celé požárně otevřené střechy se pro návrh nepoužívají. '
             'Samostatně navazuje posouzení odhalených dřevěných okrajů a přesahů, '
             'případného dopadu hořících částí, vlivu plamenů, požáru sousedních staveb '
             'a požadavků na únik osob. '
             'Hodnota 18,5 kW/m² není kritériem bezpečného průchodu osob. Zobrazená oblast '
             'je obálkou uvedeného výpočtu sálání, **není konečnou hranicí PNP**.', '',
             '## 2. Výpočtový postup', '',
             'Z návrhové hodnoty požárního zatížení p pro odstupy se určí teplota podle normové teplotní '
             'křivky a emitovaný tepelný tok. Jde o výpočetní náhradu pro odstupy, nikoli '
             'předpověď skutečné doby požáru:', '',
             '```text\nT = 20 + 345 × log10(8 × p + 1)                 [°C]\n'
             'I₀ = ε × 5,67 × 10⁻¹¹ × (T + 273)⁴           [kW/m²]\n```', '',
             f'Pro {fmt(DESIGN_FIRE_LOAD, 0)} kg/m² vychází I₀ = '
             f'{fmt(emitted_flux(DESIGN_FIRE_LOAD))} kW/m².', '',
             'Polohové faktory obdélníkových otvorů jsou integrovány analyticky. '
             'Pro otvor s relativními souřadnicemi u, v a kolmým odstupem d je integrand '
             'rovnoběžné přijímací plochy d²/(πr⁴), kde r² = u² + v² + d². '
             'Vodorovná tečná složka má integrand du/(πr⁴). Jejich velikost '
             'poskytuje maximum přes natočení svislé přijímací plochy, pokud horizontální '
             'úhlový rozsah otvoru nepřekračuje 90°. V širší blízké oblasti se použije '
             'konzervativní horní mez polohového faktoru 1.', '',
             'Příspěvky jednotlivých otvorů se **sčítají** a součet se maximalizuje přes '
             'výšku příjmu. Každému otvoru je přiznáno samostatné optimální natočení '
             'příjmové plochy: součet je proto horním odhadem příjmu jedinou svislou plochou '
             'pro dané vstupy. Nedochází k ředění otvorů rovnoměrným rozdělením po celé fasádě '
             'ani k vynechání jejich společného sálání.', '',
             'Průzkum výšek pokrývá rozsah od nejnižšího parapetu po nejvyšší nadpraží; '
             'mimo tento interval nemůže maximum pro svislou přijímací plochu narůstat. '
             'Krok vodorovné a výškové sítě je 0,05 m, doplněny jsou středy otvorů. '
             f'Změna obálky proti síti 0,10 m činí nejvýše {fmt(result["mesh_change_m"], 3)} m '
             '(Hausdorffova vzdálenost). Přídavek 0,10 m je numerická rezerva; '
             'nekryje chybějící zdroje sálání.', '',
             '## 3. Jednotlivé otvory – kontrolní odstupy', '',
             f'Hodnoty d pro {fmt(DESIGN_FIRE_LOAD, 0)} kg/m² jsou odstupy proti středu samostatného otvoru na rovnoběžnou '
             'příjmovou plochu, bez příspěvku ostatních otvorů a bez přídavku 0,10 m. '
             'Jsou kontrolními výsledky, **nikoli hodnotami pro zakreslení společné obálky**. '
             'Rozměry jsou stavební otvory, nikoli jmenovité šířky dveřních křídel.', '',
             '| Otvor | Umístění | Šířka × výška [m] | d [m] |',
             '|---|---|---|---:|']
    for i, o in enumerate(openings, 1):
        lines.append(f'| O{i} | {o.name} | {fmt(o.width,3)} × {fmt(o.height,3)} | '
                     f'{fmt(centred_distance(o.width,o.height,DESIGN_FIRE_LOAD))} |')
    lines += ['', '## 4. Společná obálka – rozhodující vzdálenosti', '',
              facade_summary_markdown(result, openings), '',
              'Následující hodnoty udávají největší kolmý dosah společné obálky od vnějšího '
              'líce dané fasády. Suterénní uliční otvory jsou konzervativně vysunuty do '
              'roviny uliční fasády obytných podlaží. Půdorysný tvar není tvořen rovnoměrným '
              'odsazením celého domu; je vypočten podle poloh otvorů.', '',
              '| Fasáda | Dosah bez numerického přídavku [m] | Zakresleno s přídavkem 0,10 m [m] |',
              '|---|---:|---:|']
    for face, label in LABELS.items():
        distance = result['sensitivity_distances_m'][DESIGN_FIRE_LOAD][face]
        lines.append(f'| {label} | {fmt(distance)}'+
                     f' | **{fmt(rounded_up(result["facade_distances_m"][face]))} m** |')
    lines += ['', 'Poslední sloupec se zaokrouhluje nahoru na 0,05 m. Na boční fasádě bez '
              'otvorů není samostatný sálavý zdroj; případný dosah kolem nároží vychází '
              'z oken sousedních fasád. Střešní plášť je vyňat na základě výše uvedené '
              'výjimky; odhalené okraje a přesahy se hodnotí samostatně.', '',
              '## 5. Vztah k okolní zástavbě a pozemkům', '',
              'Půdorysné odstupy jsou měřeny mezi vnějším obrysem navrženého domu a '
              'katastrálním obrysem sousední budovy. Nezahrnují nezaměřené přesahy střech '
              'a nejsou přesností prováděcího zaměření. Uvedená rezerva k obálce není '
              'normovým posouzením sousedního domu.', '',
              '| Sousední budova | Odstup obrysů | Nejkratší vzdálenost k zakreslené obálce |',
              '|---|---:|---:|']
    for row in result['neighbours']:
        lines.append(f'| Na parc. č. {row["parcel"]} | {fmt(row["house_distance_m"])} m | '
                     f'{fmt(row["radiation_gap_m"])} m |')
    affected = [r['parcel'] for r in result['neighbours'] if r['intersects_radiation']]
    lines += ['', ('Zakreslená obálka protíná obrys budovy na parcele '+', '.join(affected)+'.'
                   if affected else 'Zakreslená obálka sálání neprotíná katastrální obrys žádné ze dvou uvedených sousedních budov.'), '',
              f'Část obálky mimo souhrn pozemků stavebníka 105, 106/1 a 103/2 má '
              f'půdorysnou plochu **{fmt(result["outside_site_area_m2"])} m²**. '
              'Přesah není oříznut hranicí pozemků ani zaměněn za automaticky přípustný '
              'zásah. Případné využití veřejného prostranství a vztah ke konkrétním '
              'parcelám vyhodnotí konečné PBŘ podle platných pravidel.', '',
              '## 6. Návaznost na konečné PBŘ', '',
              'Výkres D.3-03 ukazuje navrhovaný dům, otvory, vypočtenou obálku, '
              'hranice pozemků a půdorysné odstupy sousedních budov. Je podkladem pro '
              'dokončení okruhu K3 zprávy D.3-01. Pro odstupy je použita hodnota '
              f'pᵥ = {fmt(DESIGN_FIRE_LOAD, 0)} kg/m². Konečný zpracovatel ověří '
              'převzetí nehořlavého konstrukčního systému a uvedené výjimky pro střešní plášť, '
              'odhalené okraje a přesahy, případné další zdroje a dopad hořících částí, '
              'přípustnost přesahů obálky a působení '
              'sousedních staveb směrem k domu. Poté stanoví konečný PNP a výkres autorizuje.', '',
              'Metodické podklady: ČSN EN 1991-1-2, příloha G (polohové faktory), '
              'ČSN 73 0802 a ČSN 73 0833; odborné pomůcky ČKAIT TP 1.6 a TP 1.7. '
              'Použitý analytický součet je předběžnou výpočtovou pomůckou a není '
              'předstírán jako ověření všech ustanovení plného platného znění norem.', '']
    source = FOLDER/'src'/f'{CALC_TITLE}.md'
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text('\n'.join(lines), encoding='utf-8')
    markdown_to_pdf(source, FOLDER/f'{CALC_TITLE}.pdf')


def render_drawing(result, site, house, envelope, openings):
    from cadastral_situation import layer_features, parcel_arrow_paths
    from drawing_title_block import load_title_block, title_block_svg
    from site_plan_annotations import dimension_svg
    import shapefile
    inkscape = shutil.which('inkscape')
    if not inkscape:
        raise FileNotFoundError('Inkscape is needed to export the drawing PDF')
    has_edges = bool(result.get('overhangs'))
    reach_labels = ({'east':'Východní fasáda', 'entry':'Boční vstupní fasáda',
                     'street':'Uliční fasáda', 'garden':'Zahradní fasáda'} if has_edges else LABELS)
    scale, mm_per_m = 200, 5
    mx, my, mw, mh = 10, 26, 290, 230
    cx, cy = house.centroid.coords[0]
    bounds = (cx-mw/mm_per_m/2, cy-mh/mm_per_m/2,
              cx+mw/mm_per_m/2, cy+mh/mm_per_m/2)
    frame = site['frame']

    def paper(x,y):
        return mx+(x-bounds[0])*mm_per_m, my+(bounds[3]-y)*mm_per_m

    def vertices_path(vertices, close=False):
        return 'M'+' L'.join(f'{x:.3f},{y:.3f}' for x,y in (paper(*p) for p in vertices))+(' Z' if close else '')

    def polygon_path(geometry):
        polygons = geometry.geoms if geometry.geom_type=='MultiPolygon' else (geometry,)
        return ' '.join(vertices_path(ring.coords, True) for polygon in polygons
                        if not polygon.is_empty for ring in (polygon.exterior,*polygon.interiors))

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">',
           '<rect width="420" height="297" fill="white"/>',
           '<style>text{font-family:DejaVu Sans,sans-serif;fill:#222;stroke:none}'
           '.halo{paint-order:stroke;stroke:white;stroke-width:.8;stroke-linejoin:round}'
           'path{stroke-linejoin:round;stroke-linecap:round}</style>',
           f'<defs><clipPath id="map-clip"><rect x="{mx}" y="{my}" width="{mw}" height="{mh}"/></clipPath></defs>']

    def text(x,y,value,size=2.4,*,bold=False,anchor='start',attrs=''):
        svg.append(f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" font-weight="{"bold" if bold else "normal"}" '
                   f'text-anchor="{anchor}" {attrs}>{escape(str(value))}</text>')

    def wrapped(x,y,value,*,width=49,size=2.35,step=4.2):
        lines = wrap(value,width)
        for i,line in enumerate(lines): text(x,y+i*step,line,size)
        return y+len(lines)*step

    text(210,14,f'{DRAWING_TITLE}  1:{scale}',4.2,bold=True,anchor='middle',attrs='class="drawing-title"')
    text(210,21,'PRACOVNÍ NÁVRH – obálka sálání, nikoli konečný PNP',3,bold=True,anchor='middle')
    svg.append('<g id="fire-situation-map" clip-path="url(#map-clip)">')
    for _,building in site['buildings']:
        svg.append(f'<path d="{polygon_path(building)}" fill="#e8e8e8" stroke="#555" stroke-width=".22" fill-rule="evenodd"/>')
    for building in site['demolition']:
        svg.append(f'<path d="{polygon_path(building)}" fill="none" stroke="#aaa" stroke-width=".15" stroke-dasharray="1,.8"/>')
    svg.append(f'<path id="radiation-envelope" d="{polygon_path(envelope)}" fill="#ffb3bb" fill-opacity=".55" '
               'fill-rule="evenodd" stroke="#b00030" stroke-width=".5"/>')
    outside = envelope.difference(site['site'])
    if not outside.is_empty:
        svg.append(f'<path id="radiation-outside-site" d="{polygon_path(outside)}" fill="#ffb66c" fill-opacity=".6" '
                   'fill-rule="evenodd" stroke="#b46b00" stroke-width=".3" stroke-dasharray="1,.5"/>')
    for name,color,line_width in (('PARCELY_KN_P','#666',.17),('DALSI_PRVKY_MAPY_L','#aaa',.12)):
        for _,feature in layer_features(site['cadastre'],name,site['bbox']):
            if not feature.points: continue
            coords=[frame.to_local(*p) for p in feature.points]
            indices=[*feature.parts,len(coords)]
            d=' '.join(vertices_path(coords[a:b],feature.shapeType==shapefile.POLYGON) for a,b in zip(indices,indices[1:]))
            svg.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{line_width}"/>')
    svg.append(f'<path id="site-boundary" d="{polygon_path(site["site"])}" fill="none" '
               'stroke="#40508c" stroke-width=".4" stroke-dasharray="2,.8"/>')
    # Parcel label leaders are part of the cadastral data, not guessed arrows.
    for record,feature in layer_features(site['cadastre'],'PARCELY_KN_L',site['bbox']):
        if str(record['TYPPPD_KOD'])=='1032':
            coords=[frame.to_local(*p) for p in feature.points]
            svg.append(f'<path d="{vertices_path(coords)}" fill="none" stroke="#777" stroke-width=".12"/>')
    for record,feature in layer_features(site['cadastre'],'PARCELY_KN_B',site['bbox']):
        if str(record['TYPPPD_KOD'])=='1033' and feature.points:
            shaft,head=parcel_arrow_paths(feature.points[0],float(record['ROTACE'] or 0),float(record['MERITKO'] or 1))
            d=' '.join(vertices_path([frame.to_local(*p) for p in vertices]) for vertices in (shaft,head))
            svg.append(f'<path d="{d}" fill="none" stroke="#777" stroke-width=".12"/>')
    for record,feature in layer_features(site['cadastre'],'PARCELY_KN_T',site['bbox']):
        if not feature.points: continue
        x,y=paper(*frame.to_local(*feature.points[0]))
        if mx+2<x<mx+mw-2 and my+2<y<my+mh-2:
            text(x,y,record['TEXT_KM'],2.1,anchor='middle',attrs='class="halo"')
    svg.append(f'<path id="proposed-house" d="{polygon_path(house)}" fill="#fbe3e3" stroke="black" stroke-width=".75"/>')
    hx,hy=paper(cx,cy)
    text(hx,hy,'SO 01 – RD',3,bold=True,anchor='middle')
    text(hx,hy+4,'9,16 × 9,41 m',2.4,anchor='middle')
    for i,o in enumerate(openings,1):
        coords = ([(o.plane,o.u0),(o.plane,o.u1)] if o.facade=='entry' else
                  [(o.u0,o.plane),(o.u1,o.plane)])
        coords = [site['placed'](*p) for p in coords]
        svg.append(f'<path id="opening-O{i}" d="{vertices_path(coords)}" fill="none" stroke="#006790" stroke-width=".7"/>')
    # Group overlapping plan projections of upper/lower windows into readable IDs.
    groups=[]
    for i,o in enumerate(openings,1):
        candidate=next((items for items in groups if items[0][1].facade==o.facade
                        and abs(np.mean([a.midpoint for _,a in items])-o.midpoint)<.55),None)
        if candidate is None:groups.append([(i,o)])
        else:candidate.append((i,o))
    for items in groups:
        _,o=items[0]
        midpoint=float(np.mean([a.midpoint for _,a in items]))
        c=(o.plane,midpoint) if o.facade=='entry' else (midpoint,o.plane)
        n={'street':(0,-1),'garden':(0,1),'entry':(1,0)}[o.facade]
        x,y=paper(*site['placed'](c[0]-n[0]*.55,c[1]-n[1]*.55))
        text(x,y,'/'.join(f'O{i}' for i,_ in items),1.9,anchor='middle',attrs='class="halo"')
    # Maximum normal reaches: dimension the actual outermost contour vertex.
    model_zone=shape(result['geometry_model_m'])
    polygons=model_zone.geoms if model_zone.geom_type=='MultiPolygon' else (model_zone,)
    vertices=[p for polygon in polygons for p in polygon.exterior.coords]
    for face in reach_labels:
        endpoint = {'street':min(vertices,key=lambda p:p[1]),
                    'garden':max(vertices,key=lambda p:p[1]),
                    'east':min(vertices,key=lambda p:p[0]),
                    'entry':max(vertices,key=lambda p:p[0])}[face]
        plane=(result['facade_planes_m'][face] if has_edges else
               next(o.plane for o in openings if o.facade==face))
        start=(plane,endpoint[1]) if face in ('entry','east') else (endpoint[0],plane)
        a,b=[paper(*site['placed'](*p)) for p in (start,endpoint)]
        label=fmt(rounded_up(result['facade_distances_m'][face]))+' m'
        svg.append(dimension_svg(a,b,label,identifier=f'radiation-reach-{face}',offset=0,color='#a00028'))
    for row in result['neighbours']:
        a,b=[paper(*p) for p in row['endpoints']]
        svg.append(dimension_svg(a,b,fmt(row['house_distance_m'])+' m',
                                  identifier=f'neighbour-distance-{row["parcel"]}',offset=0,color='#333'))
    for number,building in site['parcels'].items():
        x,y=paper(*building.representative_point().coords[0])
        text(x,y,'Sousední RD',2.5,anchor='middle',attrs='class="halo"')
        text(x,y+3.8,f'p.č. {number}',2.3,anchor='middle',attrs='class="halo"')
    text(mx+mw-9,my+9,'S',3,bold=True,anchor='middle',attrs='class="halo"')
    svg.append(f'<path d="M{mx+mw-9},{my+26}v-12l-2,4l2,-2l2,2" fill="none" stroke="black" stroke-width=".35"/>')
    # Physical scale bar, 0--10 m, in the map's own mm coordinates.
    svg.append(f'<path d="M18,246h50 M18,244v4 M43,244v4 M68,244v4" fill="none" stroke="black" stroke-width=".35"/>')
    for x,label in ((18,'0'),(43,'5'),(68,'10 m')): text(x,253,label,2.2,anchor='middle')
    svg.append('</g>')
    svg.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" fill="none" stroke="#333" stroke-width=".25"/>')
    text(310,31,'LEGENDA',3,bold=True)
    for y,fill,color,label in ((40,'#fbe3e3','black','Navrhovaný rodinný dům'),
                               (49,'#ffb3bb','#b00030','Obálka otvorů a přesahů' if has_edges else 'Předběžná obálka sálání'),
                               (58,'#ffb66c','#b46b00','Případný přesah mimo vlastní pozemky')):
        svg.append(f'<rect x="310" y="{y-3}" width="7" height="4" fill="{fill}" stroke="{color}" stroke-width=".3"/>')
        text(320,y,label,2.2)
    svg.append('<path d="M310,66h7" stroke="#40508c" stroke-width=".4" stroke-dasharray="2,.8"/>')
    text(320,67,'Hranice pozemků stavebníka',2.2)
    svg.append('<path d="M310,75h7" stroke="#006790" stroke-width=".7"/>')
    text(320,76,'O1–O10: stavební otvory',2.2)
    text(310,89,'DOSAH OD LÍCE FASÁDY',2.9,bold=True)
    for y,(face,label) in zip((94,101,108,115) if has_edges else (97,104,111),reach_labels.items()):
        text(310,y,label,2.4)
        text(410,y,fmt(rounded_up(result['facade_distances_m'][face]))+' m',2.6,bold=True,anchor='end')
    if result['outside_site_area_m2'] < .005:
        text(310,123 if has_edges else 119,'Zakreslená obálka je ve vlastních pozemcích.',2.2,bold=True)
    allowance=result['outward_numerical_allowance_m']
    y=wrapped(310,132 if has_edges else 128,f'pᵥ = {fmt(DESIGN_FIRE_LOAD, 0)} kg/m²; nehořlavý konstrukční systém, bez zvýšení. '
              'ε = 1,0; Icrit = 18,5 kW/m². '
              f'Vzdálenosti zahrnují numerický přídavek {fmt(allowance)} m.',width=49)
    y=wrapped(310,y+4,('Sčítáno sálání otvorů, okrajových prken a plné spodní obálky přesahů. Maximální příjem přes výšku a horní odhad natočení.' if has_edges else 'Sčítáno sálání všech otvorů včetně různých podlaží. Maximální příjem přes výšku a horní odhad přes natočení svislé plochy.'),width=49)
    y=wrapped(310,y+4,'Střešní plášť není požárně otevřenou plochou: čl. 8.15.4 b)1) ČSN 73 0802; II. SPB, pᵥ ≤ 50 kg/m².',width=49)
    y=wrapped(310,y+4,('Přesahy jsou zahrnuty do sálání; sklon do 45° a vyložení do 1 m. Opačný směr požáru: K3 v D.3-01.' if has_edges else 'Odhalené okraje a přesahy střechy a opačný směr požáru se posuzují samostatně: K3 v D.3-01.'),width=49)
    wrapped(310,y+4,'Viz výpočet D.3-02. Odborné dokončení a autorizace: zpracovatel PBŘ.',width=49)
    text(10,265,'Červeně: výpočet sálání pro pracovní vstupy. Nejde o konečný normový PNP.',2.6,bold=True)
    text(10,272,'Katastrální obrysy sousedů: ověřit přesahy střech a detaily při dokončení PBŘ.',2.4)
    text(10,279,'Orientace: geografický sever nahoře. Rozměry a odstupy jsou v metrech.',2.3)
    output=ROOT/WORK_DIR/'pbr_odstupy.svg'
    pdf=FOLDER/f'{DRAWING_TITLE}.pdf'
    settings=load_title_block(output)
    if settings:
        # This is an unsigned study, not a PBŘ signed by the chief engineer.
        settings={**settings,'responsible_designer':'','stage':'DSP – NÁVRH'}
        svg.append(title_block_svg(settings,filename=pdf.name,scale='1:200',paper='A3',x=330,y=228))
    svg.append('<metadata id="fire-radiation-data">'+escape(json.dumps(result,ensure_ascii=False))+'</metadata></svg>')
    output.parent.mkdir(parents=True,exist_ok=True)
    pdf.parent.mkdir(parents=True,exist_ok=True)
    output.write_text('\n'.join(svg)+'\n',encoding='utf-8')
    sheet=save_drawing_svg(output,pdf)
    with TemporaryDirectory(prefix='.pbr-',dir=pdf.parent) as directory:
        target=Path(directory)/pdf.name
        subprocess.run([inkscape,str(sheet),f'--export-filename={target}','--export-type=pdf',
                        '--export-area-page','--batch-process'],check=True)
        if not target.is_file() or target.stat().st_size==0:
            raise RuntimeError('Inkscape did not create the PBŘ drawing')
        target.replace(pdf)
    print('Drawing:',pdf)


def main(*, write_reports=True):
    openings, width, depth = read_openings()
    print('Calculating simultaneous radiation from', len(openings), 'openings', flush=True)
    coarse = calculate(openings, width, depth, step=.10, z_step=.10)
    fine = calculate(openings, width, depth, step=.05, z_step=.05)
    # .10 m outward numerical allowance, recorded explicitly in the drawing/report.
    # It also bounds the measured coarse/fine differences checked below.
    difference = coarse[DESIGN_FIRE_LOAD].hausdorff_distance(fine[DESIGN_FIRE_LOAD])
    if difference > .05:
        raise ValueError(f'Mesh refinement changed the envelope by {difference:.3f} m')
    g = HouseInputs(ROOT/'house2.py').get
    facade = g('FACADE_INSULATION_THICKNESS')+g('FACADE_THICKNESS')
    house = box(-facade, -facade, width+facade, depth+facade)
    envelope = fine[DESIGN_FIRE_LOAD].buffer(.10).difference(house)
    site = prepare_site(width, depth)
    local_house = transformed_geometry(house, site['placed'])
    local_envelope = transformed_geometry(envelope, site['placed'])
    neighbours = []
    for number, building in site['parcels'].items():
        a, b = nearest_points(local_house, building)
        neighbours.append(dict(parcel=number, house_distance_m=a.distance(b),
                               radiation_gap_m=local_envelope.distance(building),
                               intersects_radiation=local_envelope.intersects(building),
                               endpoints=[list(a.coords[0]), list(b.coords[0])]))
    result = dict(status='preliminary radiation only, conditional inputs',
                  base_fire_load_kg_m2=BASE_FIRE_LOAD,
                  separation_fire_load_increment_kg_m2=SEPARATION_FIRE_LOAD_INCREMENT,
                  structural_system='noncombustible; DP1 main structure, top-storey exception',
                  roof_fire_open=False, roof_exemption='CSN 73 0802, 8.15.4 b)1); II SPB; pv=40 <=50',
                  roof_edges_assessment='deferred, outside this opening-radiation calculation',
                  fire_loads_kg_m2=list(SENSITIVITY_FIRE_LOADS), selected_fire_load_kg_m2=DESIGN_FIRE_LOAD,
                  critical_flux_kw_m2=CRITICAL_FLUX, emissivity=1,
                  emitted_flux_kw_m2={pv: emitted_flux(pv) for pv in SENSITIVITY_FIRE_LOADS},
                  grid_xy_m=.05, grid_z_m=.05, mesh_change_m=difference,
                  outward_numerical_allowance_m=.10, openings=[asdict(o) for o in openings],
                  facade_distances_m=facade_extents(envelope, width, depth, facade),
                  sensitivity_distances_m={pv: facade_extents(p, width, depth, facade) for pv,p in fine.items()},
                  neighbours=neighbours,
                  outside_site_area_m2=local_envelope.difference(site['site']).area,
                  source_files=['house2.py', 'house2.ifc'],
                  geometry_model_m=envelope.__geo_interface__, geometry_local_m=local_envelope.__geo_interface__)
    work = ROOT/WORK_DIR
    work.mkdir(parents=True, exist_ok=True)
    (work/'pbr_odstupy.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    if write_reports:
        write_report(result, openings)
        update_main_report(result, openings)
        render_drawing(result, site, local_house, local_envelope, openings)
    for face, distance in result['facade_distances_m'].items():
        print(LABELS[face]+': '+fmt(rounded_up(distance))+' m (including 0.10 m allowance)')
    print('Neighbours:', neighbours)
    # Complete the situation with exposed timber rather than leaving a later
    # run of this entry point to overwrite the combined envelope with windows.
    from pbr_overhangs import main as overhang_main
    overhang_main(write_reports=write_reports)


if __name__ == '__main__':
    main()
