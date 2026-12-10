"""Transparent summer screening, not a dynamic cooling-load simulation.

Uses current IFC envelope via heating_loss cache; no plan regeneration.
Run .venv-pdf/bin/python cooling_estimate.py --pdf.
"""
import argparse
import hashlib
import json
from dataclasses import dataclass, asdict
from math import sin, cos, radians, degrees, pi, exp, log
from pathlib import Path

from pyproj import Transformer, Geod

from heating_loss import Assumptions, u_values
from heating_equipment import (HP_COOLING_A32_W7_KW, HP_COOLING_NOMINAL_A35_W7_KW,
                              HP_FLOW_L_H, CP_WATER_WH_L_K)
from heating_checks import DesignInputs, HP_SOURCE, IVAR_SOURCE
from roof_frame_3d import HouseInputs
from project_documents import PROJECT_DIR, VYT, report_source_path, report_pdf_path
from survey_points import HOUSE_PLACEMENT, SurveyAxes, named_survey_groups, read_survey_groups

BATHROOM_SOURCE = 'https://www.zymbo.eu/_files/ugd/660ecb_d6d39cb757d8438e97b718d7c6dbeb46.pdf'
METHOD = 'https://handbook.ashrae.org/Handbooks/F21/SI/f21_ch17/F21_Ch17_si.aspx'
SOLAR = 'https://gml.noaa.gov/grad/solcalc/solareqns.PDF'
ROOMS = ('0.01', '0.02', '0.03', '0.04', '0.05', '1.01', '1.02', '1.03')
EQUIPMENT_W = dict(zip(ROOMS, (100, 100, 150, 30, 50, 600, 10, 50)))
OCCUPANCY = {'day': {'1.01': 4}, 'bedrooms': {'0.01': 2, '0.02': 1, '0.03': 1}}
SELECTED_SHADING_SCENARIO = 'external_shading_design'


@dataclass(frozen=True)
class Summer:
    indoor_c: float = 25
    outdoor_c: float = 32
    indoor_rh: float = .50
    outdoor_rh: float = .50
    pressure_pa: float = 96500  # Approximate pressure at 418 m; not measured weather.
    air_density_kg_m3: float = 1.15
    glass_fraction: float = .75
    glass_g: float = .50
    shade_factor: float = 1
    shaded_facades: tuple[str, ...] | None = None  # None means all windows in the comparison case.
    beam_normal_w_m2: float = 750
    diffuse_horizontal_w_m2: float = 120
    ground_albedo: float = .20
    sensible_recovery: float = .77
    infiltration_ach: float = .10
    lighting_w_m2: float = 3
    wall_sol_air_k: float = 10
    slope_sol_air_k: float = 20
    flat_sol_air_k: float = 15

    def __post_init__(self):
        if not 0 < self.indoor_rh <= 1 or not 0 < self.outdoor_rh <= 1:
            raise ValueError('Invalid relative humidity')
        if not 0 <= self.shade_factor <= 1 or not 0 < self.glass_fraction <= 1 or not 0 < self.glass_g <= 1:
            raise ValueError('Invalid glazing/shading factor')
        if self.outdoor_c < self.indoor_c:
            raise ValueError('This hot-weather screen requires outdoor >= indoor')


def humidity_ratio(temp_c, rh, pressure_pa=96500):
    if not 0 < rh <= 1 or pressure_pa <= 0:
        raise ValueError('Invalid psychrometric input')
    saturation = 610.94*exp(17.625*temp_c/(temp_c+243.04))
    pv = rh*saturation
    if pv >= pressure_pa:
        raise ValueError('Vapour pressure exceeds total pressure')
    return .62198*pv/(pressure_pa-pv)


def sun_vector(latitude_deg, day, solar_hour):
    """East/north/up unit vector using NOAA declination and local solar time."""
    gamma = 2*pi/365*(day-1+(solar_hour-12)/24)
    dec = (.006918-.399912*cos(gamma)+.070257*sin(gamma)-.006758*cos(2*gamma)
           +.000907*sin(2*gamma)-.002697*cos(3*gamma)+.00148*sin(3*gamma))
    lat, ha = radians(latitude_deg), radians(15*(solar_hour-12))
    return (-cos(dec)*sin(ha), cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(ha),
            sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(ha))


def irradiance_vertical(sun, bearing_deg, a):
    if sun[2] <= 0:
        return 0
    bearing = radians(bearing_deg)
    beam = a.beam_normal_w_m2*max(0, sun[0]*sin(bearing)+sun[1]*cos(bearing))
    global_horizontal = a.beam_normal_w_m2*sun[2]+a.diffuse_horizontal_w_m2
    return beam+.5*a.diffuse_horizontal_w_m2+.5*a.ground_albedo*global_horizontal


def solar_gain(area_m2, irradiance_w_m2, a, facade_name=None):
    shade = a.shade_factor if a.shaded_facades is None or facade_name in a.shaded_facades else 1
    return area_m2*a.glass_fraction*a.glass_g*shade*irradiance_w_m2


def site_orientation():
    groups = named_survey_groups(read_survey_groups(Path('points.txt')))
    axes = SurveyAxes.from_polylines(groups['street'], groups['neighbour'])
    angle = axes.frame.rotation_radians+radians(HOUSE_PLACEMENT.angle_degrees)
    y, x = axes.frame.origin_y, axes.frame.origin_x
    transform = Transformer.from_crs(5514, 4326, always_xy=True)
    lon, lat = transform.transform(-y, -x)
    def bearing(offset):
        theta = angle+radians(offset)
        lon2, lat2 = transform.transform(-y+10*cos(theta), -x+10*sin(theta))
        return Geod(ellps='WGS84').inv(lon, lat, lon2, lat2)[0] % 360
    return dict(latitude=lat, longitude=lon, facades_deg={
        'x+': bearing(0), 'garden': bearing(90), 'x-': bearing(180), 'street': bearing(270)})


def facade(opening, inputs):
    x, y = opening['center_xy']
    w, d = inputs.get('HOUSE_WIDTH'), inputs.get('HOUSE_DEPTH')
    return min({'x-': abs(x), 'x+': abs(w-x), 'street': abs(y), 'garden': abs(d-y)},
               key=lambda f: {'x-': abs(x), 'x+': abs(w-x), 'street': abs(y), 'garden': abs(d-y)}[f])


def sensible_base(geom, u, a, people):
    delta = a.outdoor_c-a.indoor_c
    components = {
        'wall': geom['wall_net_m2']*u['wall']*(delta+a.wall_sol_air_k),
        'roof_sloped': geom['roof_sloped_m2']*u['roof_sloped']*(delta+a.slope_sol_air_k),
        'roof_flat': geom['roof_flat_m2']*u['roof_flat']*(delta+a.flat_sol_air_k),
        'windows_doors': (geom['window_m2']*u['window']+geom['door_m2']*u['door'])*delta,
        'bridges': .05*sum(geom[k+'_m2'] for k in (
            'wall_gross','roof_sloped','roof_flat','floor_regular','floor_stair'))*delta,
        'infiltration': .34*a.infiltration_ach*geom['gross_volume_m3']*delta,
        'lighting': a.lighting_w_m2*geom['clear_floor_area_m2'],
        'people': people*75,
    }
    # No useful cooling credit for a cooler basement; no double counting basement walls.
    return components


def scenario(cache, inputs, orientation, a):
    u = u_values(DesignInputs(inputs), Assumptions())
    windows = [{**o, 'facade': facade(o, inputs)} for o in cache['openings'] if o['kind']=='window']
    samples, room_peaks = [], {}
    # Four seasonal days, simultaneous loads for the house; not a sum of room maxima.
    for day in (172, 202, 233, 258):
        for step in range(20, 85):  # 05:00..21:00, 15 min, LOCAL SOLAR time.
            hour = step/4
            sun = sun_vector(orientation['latitude'], day, hour)
            for profile, occupants in OCCUPANCY.items():
                values = {}
                for room in ROOMS:
                    geom = cache['geometry'][room]
                    components = sensible_base(geom, u, a, occupants.get(room, 0))
                    components['equipment'] = EQUIPMENT_W[room]
                    components['solar_windows'] = sum(solar_gain(o['area_m2'], irradiance_vertical(
                        sun, orientation['facades_deg'][o['facade']], a), a, o['facade'])
                        for o in windows if o['room']==room)
                    # Supply distribution. Transfer air at equal indoor temperature has no net sensible load.
                    supply = {'0.01':40,'0.02':40,'0.03':40,'1.01':120}.get(room, 0)
                    components['ventilation'] = .34*supply*(1-a.sensible_recovery)*(a.outdoor_c-a.indoor_c)
                    sensible = sum(components.values())
                    # No summer latent recovery credited to HERU without a performance selection.
                    dry_air_kg_s = a.air_density_kg_m3*(supply+a.infiltration_ach*geom['gross_volume_m3'])/3600
                    delta_w = max(0, humidity_ratio(a.outdoor_c, a.outdoor_rh,a.pressure_pa)
                                  -humidity_ratio(a.indoor_c,a.indoor_rh,a.pressure_pa))
                    latent = dry_air_kg_s*delta_w*2501000+55*occupants.get(room,0)
                    latent += {'0.05':150,'1.01':150}.get(room,0)  # Moderate residual moisture, not shower/cooking spikes.
                    values[room] = dict(sensible_w=sensible, latent_w=latent,
                        total_w=sensible+latent, components_w=components)
                    if room not in room_peaks or sensible > room_peaks[room]['sensible_w']:
                        room_peaks[room] = dict(**values[room],day=day,solar_hour=hour,occupancy=profile)
                samples.append(dict(day=day, solar_hour=hour, occupancy=profile, rooms=values,
                    sensible_w=sum(v['sensible_w'] for v in values.values()),
                    latent_w=sum(v['latent_w'] for v in values.values()),
                    total_w=sum(v['total_w'] for v in values.values())))
    peak = max(samples, key=lambda s:s['total_w'])
    return dict(assumptions=asdict(a), house_peak=peak, room_sensible_peaks=room_peaks)


def capacity_at25(reference_w):
    # Sensible-only LMTD scaling with 7/12 C water, fixed 27 C reference.
    return reference_w*((5/log(18/13))/(5/log(20/15)))


def run():
    cache = json.loads(Path('cache/heating_loss.json').read_text())
    for name in ('house2.py','house2.ifc'):
        if hashlib.sha256(Path(name).read_bytes()).hexdigest()!=cache['input_sha256'][name]:
            raise ValueError('Geometry stale: run heating_loss.py first')
    inputs, orientation = HouseInputs(Path('house2.py')), site_orientation()
    scenarios = {name:scenario(cache, inputs, orientation, Summer(shade_factor=shade, outdoor_rh=rh))
                 for name,shade,rh in (('unshaded',1,.5),('external_shading',.25,.5),
                     ('external_shading_dry',.25,.4),('external_shading_humid',.25,.6),
                     ('unshaded_dry',1,.4),('unshaded_humid',1,.6))}
    for name, rh in (('garden_shading', .5), ('garden_shading_dry', .4), ('garden_shading_humid', .6)):
        scenarios[name] = scenario(cache, inputs, orientation,
            Summer(shade_factor=.25, shaded_facades=('garden',), outdoor_rh=rh))
    for name,rh in (('external_shading_design',.5),('external_shading_design_dry',.4),
                    ('external_shading_design_humid',.6)):
        scenarios[name]=scenario(cache,inputs,orientation,Summer(glass_g=.60,shade_factor=.35,outdoor_rh=rh))
    for name,g,shade in (('glass_055_shade025',.55,.25),('glass_060_shade025',.60,.25),
                         ('glass_065_shade025',.65,.25),('glass_065_shade035',.65,.35),
                         ('glass_060_shade050',.60,.50),('glass_065_shade050',.65,.50)):
        scenarios[name]=scenario(cache,inputs,orientation,Summer(glass_g=g,shade_factor=shade))
    return dict(input_sha256={**cache['input_sha256'], 'points.txt':hashlib.sha256(Path('points.txt').read_bytes()).hexdigest()},
        orientation=orientation, scenarios=scenarios, selected_scenario=SELECTED_SHADING_SCENARIO,
        fcu_sensible_estimate_25_max_w={'SL600':capacity_at25(2110), 'SL1000':capacity_at25(2900)},
        hp_max_cooling_a32_w7_kw=HP_COOLING_A32_W7_KW,
        hp_reference_cooling_a35_w7_kw=HP_COOLING_NOMINAL_A35_W7_KW,
        design_source_flow_l_h=HP_FLOW_L_H,
        references=dict(method=METHOD, solar=SOLAR, heat_pump=HP_SOURCE, ivar=IVAR_SOURCE, bathroom=BATHROOM_SOURCE))


def report(r):
    un, sh = (r['scenarios'][n] for n in ('unshaded',r['selected_scenario']))
    lines = ['# D.1.2.1-VYT-04. Orientační odhad letní chladicí zátěže','',
        '**RD Lažánky – 10. 12. 2026**','',
        'FCU společných prostor je nyní v S.05. Tato bilance hodnotí obytná podlaží; '
        'S.05 se aktivně nechladí a pro chodby 0.04/1.03 se neslibuje dosažení 25 °C '
        'prouděním chladu od suterénní jednotky. Jejich orientační zisky zůstávají '
        'v celkové rezervě zdroje, předání chladu do chodeb je pasivní ze sousedních místností.','',
        'Jde o transparentní předběžný odhad z aktuální obálky domu, nikoli dynamický výpočet nebo '
        'potvrzení dosažení 25 °C. Hodnotí se současná zátěž zdroje a samostatná maxima místností. '
        'VYT-01 a VYT-05 předepisují venkovní stínění všech oken, nikoli číselný '
        'solární faktor skla nebo stínění. Následující hodnoty jsou výpočtové předpoklady '
        'a citlivosti, nikoli požadavky objednávky.','',
        '## 1. Předpoklady','',
        '- Venkovní vzduch +32 °C / 50 % relativní vlhkosti; interiér +25 °C / 50 %. Vlhkost je '
        'zvolená zkušební hodnota, nikoli ověřený klimatický návrhový údaj pro lokalitu. Vnitřní RH 50 % '
        'je výpočtová hypotéza, nikoli požadavek investora nebo příslib regulace vlhkosti.',
        '- Stejná geometrie a konzervativní U s návrhovými korekcemi izolací jako VYT-03. '
        'Podlaha nad chladnějším suterénem nemá připsaný chladicí zisk.',
        '- Okna: výpočtově podíl skla 75 % otvoru a **g =0,60**, citlivost 0,50–0,65. '
        'Zasklení nemá předepsanou maximální hodnotu g. Uw celého okna ≤1,20 W/(m²·K) '
        'zůstává tepelnětechnickým požadavkem; nejde o solární faktor.',
        '- Zvolené řešení: venkovní stínění všech oken, výpočtový činitel **0,35**, '
        'včetně uliční a bočních fasád. Pro srovnání se zachovává '
        'varianta bez stínění a různé solární vlastnosti skla a účinnost stínění. '
        'Stínění sousedními domy, stromy ani přesahy střechy není započteno. '
        'Činitel 0,35 odpovídá při g =0,60 společnému gtot =0,21. Čísla nejsou '
        'přejímacími mezemi; značka, sklo ani typ boxu se nepředepisují. '
        'Bez účinného spuštění stínění se tyto výsledky neuplatní.',
        '- Slunce: místní orientace průčelí a zeměpisná šířka z geodetického osazení; dny '
        '21. 6., 21. 7., 21. 8. a 15. 9., krok 15 minut v místním slunečním čase. '
        'Zkušební přímé záření 750 W/m² kolmo k paprskům, difuzní 120 W/m², albedo 0,20; '
        'nejde o změřenou meteorologickou řadu.',
        '- Ohřev neprůsvitných povrchů: ekvivalentní navýšení venkovní teploty o 10 K u stěn, '
        '20 K u šikmé střechy a 15 K u vodorovného stropu do půdy. Konstantní ustálený odhad '
        'nezohledňuje příznivý časový posun a akumulaci těžkých konstrukcí; maxima se mohou lišit.',
        '- Čtyři osoby: denní profil všechny v obývacím pokoji, druhý profil 2/1/1 v pokojích '
        '0.01/0.02/0.03; nikdy více než čtyři současně. Osoba 75 W citelně + 55 W latentně. '
        'Osvětlení 3 W/m²; další citelné zisky v pokojích 100/100/150 W, kuchyně a obývací pokoj '
        '600 W, koupelna 50 W, chodby 30/50 W a WC 10 W. Jde o provozní předpoklady.',
        '- Normální větrání 240 m³/h, citelné zpětné získávání 77 % při teplejším venkovním vzduchu; '
        'by-pass nesmí tento chladicí účinek zrušit. Dodatečná infiltrace 0,10 h⁻¹. '
        'Letní zpětné získávání vlhkosti se nezapočítává. Tlak 96,5 kPa, hustota vzduchu 1,15 kg/m³.',
        '- Mírné dodatečné vlhkostní zisky 150 W v koupelně a 150 W v kuchyni; krátké špičky '
        'sprchování, intenzivního vaření a otevřených oken nejsou pokryty. Elektrické zisky '
        'včetně fan-coilů jsou zahrnuty v uvedených příkonech spotřebičů.','',
        f"Zahradní průčelí má azimut přibližně **{r['orientation']['facades_deg']['garden']:.0f}°**, "
        f"uliční **{r['orientation']['facades_deg']['street']:.0f}°** (od zeměpisného severu).",'',
        '## 2. Metoda','',
        'Citelný prostup Q = A·U·ΔT, pro osluněné neprůsvitné plochy s výše uvedenou '
        'ekvivalentní teplotou. Solární zisk oknem Q = Aotvoru·0,75·g·Fstínění·Iprůčelí. '
        'Pro hlavní odhad g =0,60 a Fstínění =0,35. '
        'Na svislé průčelí dopadá přímá složka podle směru slunce a poloviny difuzní a odražené '
        'složky. Veškerý okamžitý solární zisk se konzervativně počítá do chladicí zátěže bez útlumu akumulací. '
        'Latentní zátěž vzduchu Q = ṁ·2501 kJ/kg·max(0, xvenku−xuvnitř); měrná vlhkost '
        'se počítá z teploty, relativní vlhkosti a tlaku. Součet větrání je pouze přívodní '
        'průtok, odtah se nepřičítá podruhé.','',
        '## 3. Současná zátěž celého domu','',
        '| Varianta | Citelná [kW] | Latentní [kW] | Celkem [kW] |', '|---|---:|---:|---:|']
    names={'unshaded':'Srovnání: bez stínění, g 0,50, RH 50 %','external_shading':'Srovnání: všechna okna, g 0,50 / F 0,25 / RH 50 %',
           'external_shading_dry':'Všechna okna stíněná, RH 40 %',
           'external_shading_humid':'Všechna okna stíněná, RH 60 %',
           'unshaded_dry':'Bez stínění, RH 40 %','unshaded_humid':'Bez stínění, RH 60 %',
           'garden_shading':'Srovnání: pouze zahradní strana, RH 50 %',
           'garden_shading_dry':'Stínění zahradní strany, RH 40 %',
           'garden_shading_humid':'Stínění zahradní strany, RH 60 %',
           'external_shading_design':'Hlavní odhad: g 0,60 / F 0,35 / RH 50 %',
           'external_shading_design_dry':'g 0,60 / F 0,35 / RH 40 %',
           'external_shading_design_humid':'g 0,60 / F 0,35 / RH 60 %',
           'glass_055_shade025':'g 0,55 / F 0,25 / RH 50 %',
           'glass_060_shade025':'g 0,60 / F 0,25 / RH 50 %',
           'glass_065_shade025':'g 0,65 / F 0,25 / RH 50 %',
           'glass_065_shade035':'g 0,65 / F 0,35 / RH 50 %',
           'glass_060_shade050':'g 0,60 / F 0,50 / RH 50 %',
           'glass_065_shade050':'g 0,65 / F 0,50 / RH 50 %'}
    for name, s in r['scenarios'].items():
        if name in {'external_shading_dry', 'external_shading_humid',
                    'unshaded_dry', 'unshaded_humid',
                    'garden_shading', 'garden_shading_dry', 'garden_shading_humid'}:
            continue
        p=s['house_peak']
        lines.append(f"| {names[name]} | {p['sensible_w']/1000:.2f} | {p['latent_w']/1000:.2f} | {p['total_w']/1000:.2f} |")
    lines += ['', 'Latentní výkon odvlhčuje vzduch; nelze jej zaměňovat s citelným výkonem, '
        'který snižuje teplotu. Součty místních maxim nejsou maximem celého domu.','',
        '## 4. Místnosti a koncové jednotky','',
        '| Místnost | Bez stínění, citelná [kW] | Všechna okna stíněná, citelná [kW] |', '|---|---:|---:|']
    for room in ROOMS:
        lines.append(f"| {room} | {un['room_sensible_peaks'][room]['sensible_w']/1000:.2f} | {sh['room_sensible_peaks'][room]['sensible_w']/1000:.2f} |")
    low_cooling=capacity_at25(830)
    lines += ['', '### Nízká rychlost v pokojích 0.01–0.03', '',
        'Referenční INNOVA SL600 má na nízké rychlosti citelný chladicí výkon '
        '0,83 kW při 7/12 °C a vzduchu 27 °C; poměr LMTD pro 25 °C dává '
        f'asi **{low_cooling/1000:.3f} kW**. Jde o odhad z referenční jednotky, '
        'nikoli garantovaný výběr dodávky IVAR. Zimní kontrola nízké rychlosti '
        'nenahrazuje tuto letní kontrolu.', '',
        '| Pokoj | Hlavní citelná letní zátěž [W] | Odhad SL600 nízko při 25 °C [W] |',
        '|---|---:|---:|']
    for room in ('0.01','0.02','0.03'):
        lines.append(f"| {room} | {sh['room_sensible_peaks'][room]['sensible_w']:.0f} | {low_cooling:.0f} |")
    lines += ['', 'Nízká rychlost je v hlavním odhadu těsně nad citelnou zátěží, '
        'ale bez dostatečné rezervy pro nejistotu skla, stínění, skutečného '
        'průtoku a přepočtu výkonu. Dodatečná 15% výkonová srážka by dala '
        f'asi {low_cooling*.85:.0f} W, méně než zátěž těchto pokojů. '
        'Trvale nejnižší rychlost proto není tímto odhadem pro letní špičky '
        'prokázána; vyšší otáčky mohou být potřebné. Cíl nízké rychlosti '
        'v ostatních místnostech se nestanovuje.']
    lines += ['',f"IVAR publikuje maximální citelné výkony 2,11 kW pro SL600 a 2,90 kW pro SL1000 "
        'při 7/12 °C a vzduchu 27 °C. První přiblížení pouze poměrem LMTD při 25 °C dává '
        f"**{r['fcu_sensible_estimate_25_max_w']['SL600']/1000:.2f} / {r['fcu_sensible_estimate_25_max_w']['SL1000']/1000:.2f} kW**. "
        'Nejde o garantované výkony při skutečném průtoku nebo nízkých otáčkách. Celkový a latentní výkon '
        'se tímto poměrem nepřepočítává; výběr musí zohlednit vlhkost a mokrý výměník.',
        'Reverso BT400 má podle návodu MIU.REBATH.015.22 celkový/citelný chladicí výkon '
        '0,60/0,45 kW nízko, 0,90/0,60 kW středně a 1,20/0,89 kW na standardním maximu '
        'při 7/12 °C a vzduchu 27 °C / 47 % RH. Citelný odhad při 25 °C je asi '
        '0,40/0,53/0,79 kW; latentní výkon tímto přepočtem určen není. Horní chodba a WC '
        'nemají vlastní FCU, místní ochlazování závisí na skutečném přenosu vzduchu.','',
        '## 5. Zdroj a závěr','',
        f"LG THERMA V HU071MR má při A35/W7 referenční celkový chladicí výkon "
        f"{r['hp_reference_cooling_a35_w7_kw']:.2f} kW a maximum 7,00 kW. Interpolace maxim "
        f"mezi A30 a A35 pro A32/W7 dává **{r['hp_max_cooling_a32_w7_kw']:.2f} kW**. "
        'Nejde o tichý režim ani záruku výkonu při libovolném průtoku. Proti referenčním '
        f"7,00 kW vychází se stíněním všech oken asi {r['hp_reference_cooling_a35_w7_kw']-sh['house_peak']['total_w']/1000:.2f} kW rezervy. "
        f"Maximum 7,14 kW vyžaduje při projektových {HP_FLOW_L_H/60:.1f} l/min spád asi "
        f"{HP_COOLING_A32_W7_KW*1000/(HP_FLOW_L_H*CP_WATER_WH_L_K):.2f} K; "
        'pro přesný spád 5 K odpovídá přibližně 20,5 l/min. '
        'Tabulkové maximum se proto nezaměňuje za garantovaný výkon při přesných 7/12 °C. '
        'Tepelný a chladicí výkon jsou odlišné provozní body. '
        'Příprava TV přerušuje chlazení; tabulka nezajišťuje její časovou rezervu.',
        f"Bez stínění vychází při RH 50 % celkem **{un['house_peak']['total_w']/1000:.2f} kW**, "
        f"tedy nad referenčním výkonem 7,00 kW; se stíněním všech oken "
        f"**{sh['house_peak']['total_w']/1000:.2f} kW**, pod referenčním výkonem s rezervou na straně zdroje. "
        f"Obývací pokoj bez stínění vychází citelně **{un['room_sensible_peaks']['1.01']['sensible_w']/1000:.2f} kW**, "
        f"se stíněním všech oken **{sh['room_sensible_peaks']['1.01']['sensible_w']/1000:.2f} kW**; odhad maxima SL1000 je asi 2,56 kW. "
        'Zvolená sestava proto tímto odhadem nezaručuje 25 °C bez dalších podmínek. '
        'Při nedostatečné rezervě má smysl nejprve prověřit '
        'venkovní stínění, skutečné g oken, vlhkost a provozní zisky. Silnější tepelné čerpadlo '
        'samo nezvyšuje výkon jediného obývacího fan-coilu nebo neřeší rozvod vzduchu za příčkami.',
        'V dokumentaci se předepisuje venkovní stínění všech oken bez závazného '
        'solárního faktoru zasklení či stínění. Volnější specifikace umožňuje uvedený '
        'odhad a citlivosti, nikoli neomezenou záruku 25 °C pro libovolnou kombinaci '
        'skla, rámu a polohy lamel. '
        'Další zpřesnění vyžaduje klimatické podmínky, skutečné vnitřní zisky '
        'a výběr jednotek při 25 °C včetně citelné a latentní složky. Zpráva nenahrazuje dynamické '
        'posouzení letní stability ani výpočet roční potřeby chladu.','', '## Podklady','']
    lines += [f'- [{name}]({url})' for name,url in r['references'].items()]
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf', action='store_true')
    args=parser.parse_args()
    r=run()
    Path('cache/cooling_estimate.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    output=report_source_path(PROJECT_DIR/VYT/'D.1.2.1-VYT-04. Orientační odhad letní chladicí zátěže.pdf')
    from report_sources import write_report
    write_report(output,report(r))
    if args.pdf:
        from pdf_utils import markdown_to_pdf
        markdown_to_pdf(output,report_pdf_path(output))
    for name,s in r['scenarios'].items():
        print(name,{k:round(s['house_peak'][k]/1000,3) for k in ('sensible_w','latent_w','total_w')})
    print('facades',r['orientation']['facades_deg'])
    print('room sensible peaks',{room:round(v['sensible_w']) for room,v in r['scenarios']['unshaded']['room_sensible_peaks'].items()})
