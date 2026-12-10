"""Coordinated hydraulic/control requirements, independent of product ordering.

Run after heating_checks.py and cooling_estimate.py; no Blender regeneration.
Requirements are distinguished from verified manufacturer specifications.
"""
import argparse
import hashlib
import json
from pathlib import Path
from xml.sax.saxutils import escape

from heating_checks import CP_WATER, FCU_DATA, pipe_loss, water_energy
from math import exp, log
from heating_equipment import (HP_FLOW_L_H, HP_AVAILABLE_HEAD_KPA,
    HP_MIN_FLOW_L_MIN, HP_MAX_FLOW_L_MIN, HP_DIVERTING_VALVE_KVS,
    HP_DIVERTING_VALVE_SOURCE, HP_DESIGN_SOUND_POWER_LIMIT_DB, HP_SOURCE,
    HP_MAX_STANDARD_SOUND_POWER_DB, HP_REDUCED_SOUND_POWER_DB, HP_NOISE_SOURCE,
    HP_NOISE_MANUFACTURER_LINK, TANK_DESIGN)
from heating_noise import outdoor_level
from project_documents import PROJECT_DIR, VYT, report_source_path, report_pdf_path

TITLE = 'D.1.2.1-VYT-05. Hydraulické a regulační řešení'
SVG_NAME = 'D.1.2.1-VYT-05. Hydraulické schéma.svg'
WINDOW_LIMITS = dict(uw_max_w_m2k=1.2, entrance_door_ud_max_w_m2k=1.2,
    street_window_rw_plus_ctr_min_db=40,
    external_shading_all_windows=True, solar_glass_factor_specified=False,
    numeric_shading_factor_specified=False)
# Initial commissioning targets, not manufacturer-rated FCU flow selections.
BRANCH_FLOWS = {'0.01':155, '0.02':135, '0.03':225,
                '0.04':135, '0.05':100, '1.01':570}


def admission(total_phase_a, source_running=False, rod_running=False):
    """Steady-current admission screen, NOT executable equipment firmware.

    Reserve maximum ratings before restoring loads; simply waiting until the
    measured current falls would cause repeated reconnect/disconnect cycles.
    Hysteresis, time delays and safety functions are specified in the report.
    """
    if len(total_phase_a) != 3 or min(total_phase_a) < 0:
        raise ValueError('Three nonnegative phase currents required')
    # L1 DHW; L2 backup 3 kW; L3 outdoor 15.7 A + auxiliaries .6 A.
    source_allowance = (0., 3000/230, 16.3)
    rod = 2500/230
    projected = list(total_phase_a)
    source_allowed = source_running or all(i+r <= 28 for i,r in zip(projected,source_allowance))
    if source_allowed and not source_running:
        projected = [i+r for i,r in zip(projected,source_allowance)]
    # Never restore the low-priority rod while the source is awaiting admission.
    rod_allowed = rod_running or (source_allowed and projected[0]+rod <= 28)
    return dict(source_allowed=source_allowed, rod_allowed=rod_allowed,
                source_reservation_a=source_allowance, rod_reservation_a=rod)



def hydraulic_design(winter, summer):
    common = pipe_loss(HP_FLOW_L_H, .026, 20)
    diverting = 100*(HP_FLOW_L_H/1000/HP_DIVERTING_VALVE_KVS)**2
    branches = {}
    for room, flow in BRANCH_FLOWS.items():
        ids = {'0.04':('0.04','1.03'), '1.01':('1.01','1.02')}.get(room,(room,))
        # Independent room maxima deliberately over-size the branch check.
        cool_w = sum(summer['room_sensible_peaks'][i]['total_w'] for i in ids)
        heat_w = winter['budgets'][room]['budget_w']
        data = FCU_DATA.get(winter['budgets'][room]['model'])
        diameter = .026 if room == '1.01' else .016
        pipe = pipe_loss(flow, diameter, 30)
        coil = data['rated_drop_kpa']*(flow/data['rated_water_l_h'])**2 if data else 10
        valve = 100*(flow/1000/3.6)**2 if data else 10
        total = 1.5*(common['drop_kpa']+pipe['drop_kpa'])+coil+valve+20+diverting
        branches[room] = dict(flow_l_h=flow, inner_diameter_mm=diameter*1000,
            heating_load_w=heat_w, cooling_branch_envelope_w=cool_w,
            heating_delta_k=heat_w/(CP_WATER*flow), cooling_delta_k=cool_w/(CP_WATER*flow),
            coil_kpa=coil, valve_kpa=valve, velocity_m_s=pipe['velocity_m_s'],
            path_kpa=total, head_margin_kpa=HP_AVAILABLE_HEAD_KPA-total)
        if room == '0.04':
            # Constant-UA screen with finite water flow; not an IVAR selection.
            ref_lmtd=5/log(25/20)
            water_capacity=CP_WATER*flow
            branches[room]['physical_room']='S.05'
            branches[room]['estimated_output_at_40C_20C_w']={
                speed:water_capacity*20*(1-exp(-(reference/ref_lmtd)/water_capacity))
                for speed,reference in (('low',1200),('medium',2160),('maximum',3020))}
    return dict(branches=branches, sum_branch_l_h=sum(BRANCH_FLOWS.values()),
        source_flow_l_h=HP_FLOW_L_H, available_head_kpa=HP_AVAILABLE_HEAD_KPA,
        diverting_valve_kpa=diverting,
        maximum_path_kpa=max(r['path_kpa'] for r in branches.values()),
        sensible_peaks_are_not_simultaneous=True)


def run():
    w = json.loads(Path('cache/heating_checks.json').read_text())
    c = json.loads(Path('cache/cooling_estimate.json').read_text())
    for name, digest in w['source_hashes'].items():
        if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
            raise ValueError('Stale heating geometry')
        if c['input_sha256'].get(name) != digest:
            raise ValueError('Cooling and heating geometry differ')
    if w['equipment']['flow_l_h'] != HP_FLOW_L_H:
        raise ValueError('Run heating_checks.py after changing the design flow')
    solar=c['scenarios'][c['selected_scenario']]['assumptions']
    if solar['shaded_facades'] is not None:
        raise ValueError('Selected design must include shading on every facade')
    hydraulic = hydraulic_design(w,c['scenarios'][c['selected_scenario']])
    if hydraulic['maximum_path_kpa'] > HP_AVAILABLE_HEAD_KPA:
        raise ValueError('Coordinated branch flow exceeds pump-head allowance')
    if not HP_MIN_FLOW_L_MIN <= hydraulic['sum_branch_l_h']/60 <= HP_MAX_FLOW_L_MIN:
        raise ValueError('Open-branch total outside source flow range')
    dhw_common = pipe_loss(HP_FLOW_L_H,.026,TANK_DESIGN['primary_round_trip_max_m'])
    # Explicit procurement envelope; these are NOT Quantum catalogue ratings.
    coil_drop_limit = TANK_DESIGN['coil_drop_max_kpa']
    dhw_head = 1.5*dhw_common['drop_kpa']+diverting_loss()+10+coil_drop_limit
    return dict(input_sha256=w['source_hashes'], window_limits=WINDOW_LIMITS,
        nonbinding_solar_assumptions=dict(glass_g=solar['glass_g'],
            shade_factor=solar['shade_factor'],glass_fraction=solar['glass_fraction']),
        hydraulics=hydraulic,
        tank_acceptance=dict(coil_drop_max_kpa=coil_drop_limit, at_flow_l_h=HP_FLOW_L_H,
            assumed_ua_min_kw_k=TANK_DESIGN['coil_ua_min_kw_k'],
            coil_volume_max_l=TANK_DESIGN['coil_volume_max_l'],
            dhw_loop_water_min_l=TANK_DESIGN['active_primary_min_l'],
            primary_route_round_trip_m=TANK_DESIGN['primary_round_trip_max_m'],
            path_kpa_at_coil_limit=dhw_head,
            confirmed_by_quantum=False),
        dhw_settings=dict(normal_c=55, restart_drop_k=5, lp_c=65,
            lp_frequency_days=7, lp_hold_min=30, lp_max_hours=5,
            dhw_max_minutes=60, space_recovery_minutes=30,
            heater55to65_kwh=water_energy(400,55,65),
            heater55to65_min_hours=water_energy(400,55,65)/2.5,
            daily_electric_only_min_hours=w['dhw']['daily_kwh']/2.5),
        sound_requirement=dict(sound_power_max_db=HP_DESIGN_SOUND_POWER_LIMIT_DB,
            manufacturer_max_verified=False,
            manufacturer_max_standard_db=None,
            design_day_sound_power_db=HP_MAX_STANDARD_SOUND_POWER_DB,
            manufacturer_reduced_db=HP_REDUCED_SOUND_POWER_DB,
            source=HP_NOISE_SOURCE, individual_mode_conditions_documented=False,
            neighbours=[dict(parcel=n['parcel'],
                level_db=outdoor_level(n['assessment_distance_m'],HP_DESIGN_SOUND_POWER_LIMIT_DB))
                for n in w['noise']['neighbours']]),
        source_data=dict(winter='VYT-03',summer='VYT-04',summer_scenario=c['selected_scenario']))


def diverting_loss():
    return 100*(HP_FLOW_L_H/1000/HP_DIVERTING_VALVE_KVS)**2


def diagram():
    """Editable vector schematic: spatial branch bypass excludes the DHW coil."""
    nodes = [
        (20,85,170,100,['LG HN091MR','expanze 8 + 8 l','pojistný ventil 3 bar']),
        (260,85,160,75,['VZD162 / G1','přepínání TV / prostor']),
        (520,35,310,90,['QUANTUM 400 l','spirála TV, PHRSTA0','jediná dolní patrona 2,5 kW']),
        (520,230,310,70,['Šestivětvový rozdělovač','5× IVAR + 1× Reverso']),
        (520,390,310,65,['Vratný sběrač','vyvažování a uzávěry']),
        (270,390,160,65,['PS 50 ZC / 51 l','sériově na zpátečce']),
        (875,300,175,75,['519500 – obtok','před 51l nádobou']),
    ]
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="270mm" height="145mm" viewBox="0 0 1080 580">',
        '<defs><marker id="a" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="context-stroke"/></marker></defs>',
        '<rect width="1080" height="580" fill="white"/>',
        '<style>text{font:14px DejaVu Sans,sans-serif;fill:#111} .pipe{fill:none;stroke-width:3;stroke-linejoin:round;marker-end:url(#a)}</style>',
        '<text x="20" y="23" style="font-weight:bold;font-size:21px">Hydraulické zapojení – jeden společný vodní okruh zdroje</text>',
        '<path class="pipe" stroke="#ba3030" d="M190 110 H260"/>',
        '<path class="pipe" stroke="#ba3030" d="M420 110 H470 V75 H520"/>',
        '<path class="pipe" stroke="#ba3030" d="M340 160 V265 H520"/>',
        '<path class="pipe" stroke="#ba3030" d="M830 265 H960 V300"/>',
        '<path class="pipe" stroke="#356aaf" d="M960 375 V425 H830"/>',
        '<path class="pipe" stroke="#356aaf" d="M520 425 H430"/>',
        '<path class="pipe" stroke="#356aaf" d="M270 425 H100 V185"/>',
        '<path class="pipe" stroke="#356aaf" d="M830 75 H1060 V510 H60 V220 H100 V185"/>',
        '<circle cx="100" cy="220" r="4" fill="#356aaf"/>',
        '<text x="485" y="210">32 × 3 mm</text>',
        '<text x="330" y="505">TV se vrací až za 51l nádobu; prostorová větev je odpojena.</text>',
        '<text x="20" y="548">Přes uzavřené FCU zůstává: zdroj → obtok → 51 l → zdroj.</text>',
        '<text x="20" y="575">Červená: přívod. Modrá: zpátečka. V chlazení je přívod studený. Bez prostorového měřítka.</text>']
    for x in (550,600,650,700,750,800):
        parts.append(f'<path class="pipe" stroke="#555" d="M{x} 300 V390"/>')
        parts.append(f'<rect x="{x-13}" y="330" width="26" height="35" fill="white" stroke="#555"/>')
        parts.append(f'<text x="{x}" y="353" text-anchor="middle">{(x-550)//50+1}</text>')
    for x,y,width,height,lines in nodes:
        parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="5" fill="white" stroke="#222" stroke-width="2"/>')
        for i,line in enumerate(lines):
            parts.append(f'<text x="{x+width/2}" y="{y+25+22*i}" text-anchor="middle">{escape(line)}</text>')
    return '\n'.join(parts+['</svg>'])


def report(r):
    h=r['hydraulics']; t=r['tank_acceptance']; d=r['dhw_settings']
    lines=[f'# {TITLE}','','**RD Lažánky – 10. 12. 2026**','',
        'Tato příloha stanovuje zapojení, výchozí seřízení a přejímací parametry dodávky. '
        'Výpočtové předpoklady nepředstavují naměřené parametry zařízení. Zimní a letní '
        'bilance vycházejí z VYT-03 a VYT-04.','',
        '## 1. Hydraulické zapojení','',f'![Hydraulické schéma](<{SVG_NAME}>)','',
        'Hydrobox, zásobník TV i buffer jsou v chodbě 0.04. Hydrobox je '
        'na zahradní straně krátké zesílené SDK stěny délky 900 mm, čelem '
        'k zahradě. Zásobník TV Ø710 mm je v metrové nice mezi touto stěnou '
        'a příčkou koupelny, u schodišťové stěny. Buffer Ø480 × 579 mm je '
        'zavěšen nad zásobníkem na opačné straně podpůrné stěny než hydrobox, '
        'spodní hranou 1800 mm nad hotovou podlahou, 100 mm nad zásobníkem. '
        'Společný nosný rám přenese zatížení obou zavěšených zařízení. '
        'Přístup ke spodní revizní přírubě zásobníku a armaturám zůstane volný.','',
        'Hydrobox → ESBE VZD162, **43080400**, G1, Kvs 6,0, 230 V SPST, IP40. '
        'V prostorovém režimu přívod k šestivětvovému rozdělovači, paralelní FCU, '
        'sběrač, sériový Regulus PS 50 ZC a společný návrat do hydroboxu. '
        'Caleffi 519500 propojuje prostorový přívod a sběrač před bufferem. '
        'Nabíjení TV vede přes spirálu zásobníku a vrací se přímo ke zdroji; nechladí '
        'zásobník TV a neohřívá 51l buffer při letním nabíjení.',
        'Na obou vratných větvích se osadí nízkoodporové zpětné armatury proti '
        'nežádoucímu oběhu. Společný filtr a magnetický odlučovač zůstanou na společné '
        'zpátečce. Vestavěná expanze musí mít neuzavíratelné provozní spojení se '
        'zdrojem; uzávěry slouží pouze pro zajištěný servis. Další čerpadlo ani '
        'hydraulický oddělovač se neosazují.',
        f'Projektový průtok zdroje **{HP_FLOW_L_H/60:.1f} l/min**, nastavení čerpadla až 100 %, '
        f'konzervativní externí tlak **{HP_AVAILABLE_HEAD_KPA:.0f} kPa**. '
        f'Přepínací ventil přidává **{h["diverting_valve_kpa"]:.2f} kPa**. '
        'Kontrola zahrnuje 20 m společného potrubí a 30 m každé větve '
        '(vždy přívod + zpátečka), 50 % k potrubnímu odporu pro tvarovky, '
        '10 kPa pro společné příslušenství včetně zpětných armatur a 10 kPa '
        'pro rozdělovač/vyvážení; vybraný přepínací ventil se přičítá zvlášť.','',
        '| FCU / místnost | Větev | Výchozí otevřený průtok [l/h] | Zimní spád při místní bilanci [K] | Letní spád při obálce místních maxim [K] | Kontrolní cesta [kPa] |',
        '|---|---|---:|---:|---:|---:|']
    for room,b in h['branches'].items():
        size='32 × 3 mm' if room=='1.01' else '20 × 2 mm'
        lines.append(f'| {room} | {size} | {b["flow_l_h"]} | {b["heating_delta_k"]:.2f} | {b["cooling_delta_k"]:.2f} | {b["path_kpa"]:.1f} |')
    lines += ['',f'Součet otevřených větví **{h["sum_branch_l_h"]} l/h**. '
        f'Nejvyšší kontrolní cesta **{h["maximum_path_kpa"]:.1f} kPa** je pod '
        f'{HP_AVAILABLE_HEAD_KPA:.0f} kPa. Průtoky jsou výchozí seřízení otevřených ventilů; '
        'termostaty řídí odběr podle potřeby. Bilanční zimní průtoky VYT-03 nejsou '
        'nastavením regulačních šroubení. Návrhových 40/35 a 7/12 °C je referenční '
        'teplotní pár; při menším zatížení může být skutečný spád menší.',
        'Větev označená 0.04 má jednotku fyzicky v S.05 a obsluhuje také chodby 0.04 a 1.03. '
        'Výchozích 135 l/h se zachovává; skutečný zimní spád této větve je uveden v tabulce '
        'a nemusí být 5 K. Bilanční požadavek při 5 K ve VYT-03 není novým nastavením průtoku.',
        f"Při 135 l/h, vstupní vodě 40 °C a vzduchu 20 °C dává orientační model konstantního UA "
        f"pro SL600 přibližně {h['branches']['0.04']['estimated_output_at_40C_20C_w']['medium']/1000:.2f} kW středně "
        f"a {h['branches']['0.04']['estimated_output_at_40C_20C_w']['maximum']/1000:.2f} kW na maximum. "
        'V chladných dnech jsou pro tuto společnou větev přípustné vyšší otáčky. '
        'Výpočet není výrobkovou výkonovou křivkou ani průkazem cirkulace tepla mezi podlažími.',
        'Větev obývacího pokoje je zesílena na 32 × 3 mm pro letní průtok. '
        'Výchozí průtok koupelny 100 l/h zachovává rezervu proti minimálnímu '
        'bilančnímu průtoku. Odpor ventilové sady Reverso má přejímací mez '
        '10 kPa při tomto průtoku, odpor výměníku je konzervativně rezervován '
        'dalšími 10 kPa. Pro rozdělovač se požaduje měření/vyvážení 1–10 l/min '
        'na každé větvi a provedení pro chlazení s parotěsnou izolací.',
        'Obtok: výchozí otevírací tlak **35 kPa**; seřídit společně s čerpadlem '
        'tak, aby zůstaly dosaženy průtoky všech otevřených větví a při všech '
        'uzavřených FCU průtok zdroje 15–25 l/min přes 51l buffer. '
        'Hodnota na stupnici obtoku není tlak při libovolném průtoku. '
        'Při nesplnění se upraví seřízení podle charakteristiky; převzetí '
        'vyžaduje změřený provozní bod v obou krajních stavech.',
        f'[ESBE – technické údaje]({HP_DIVERTING_VALVE_SOURCE}), '
        '[Caleffi – řada 519](https://www.caleffi.com/sites/default/files/media/external-file/01007_en.pdf), '
        f'[LG – charakteristika čerpadla]({HP_SOURCE}).','',
'Chladivové propojení R32 je **3/8 + 5/8 palce**, navržené přes suterén v jednosměrné délce **nejvýše 10 m**, v rozsahu tovární náplně **1,5 kg**. Potrubí, izolace, zkouška těsnosti a vakuování se provedou podle návodu LG. Náplň se nezvyšuje. Změna trasy či množství chladiva musí zachovat požadavky na bezpečnost R32 a větrání prostoru.','',
        '## 2. Místní regulace a rozhraní','',
        'Pět IVAR: ECA644II + V20139, ruční místní nastavení a automatické udržování teploty. '
        'Reverso BT400: IRC + V2AM a vodní sonda WATER, schéma REV2007B podle návodu výrobce. '
        'Sezóna se ručně nastaví shodně v LG a na místních ovladačích. Pokoje 0.01–0.03 mají '
        'cílově nízké otáčky; ostatní FCU mohou použít vyšší otáčky podle výkonu. '
        'Zimní teplota je 20 °C, koupelna 25 °C; letní 25 °C.',
        'LG řídí teplotu vody. Výchozí topná křivka je 40 °C při −15 °C / 36 °C při +15 °C; '
        'minimum 36 °C zachovává spínací práh ventilátoru Reverso nad 35 °C. Alternativou je '
        'stálých 40 °C. Chlazení: přívod 7 °C, referenční zpátečka 12 °C. Místní ventily řídí '
        'odběr tepla; při uzavření všech ventilů zůstane průtok přes obtok a buffer. '
        'Výstupy Y1 FCU se nespojují. CN_EXT je vyhrazen pro proudové priority; místní '
        'pokojové termostaty neblokují ohřev TV ani ochrany zdroje.',
        'Porucha kondenzátu vypne postiženou FCU a samostatným relé uzavře její vodní ventil. '
        'CP/CONTACT je pomocné blokování; opožděný vstup Reverso není jedinou ochranou '
        'proti přetečení. Ostatní jednotky mohou pokračovat.',
        'Pro zásobník TV se použije **LG PHLTA s čidlem PHRSTA0** v dolní jímce H ve výšce 595 mm; horní jímka F 1135 mm slouží kontrolnímu měření. Výstup LG pro třícestný ventil řídí oddělovací relé a pohon **ESBE VZD162, G1, Kvs 6, 230 V SPST**; N a trvalé L pohonu se zapojí podle jeho návodu. Výstup tankového ohřívače sady PHLTA ovládá přes oddělovací relé a povolení proudové priority samostatný stykač dolní 2,5kW patrony. Patrona má provozní i nezávislý bezpečnostní termostat; její výkon se nepřipojuje přímo k řídicí desce. Čidla a nízkonapěťové signály se oddělí od silových obvodů.','',
        '## 3. Příprava TV a zabezpečení','',
        'Běžná teplota TV 55 °C, dohřev po poklesu o 5 K. Nabíjení kompresorem nejvýše '
        '60 minut, potom nejméně 30 minut obnova prostorového provozu. Hygienický cyklus '
        '65 °C jednou za 7 dní, výdrž 30 minut, nejvýše 5 hodin; výchozí začátek 01:00. '
        'Odložený nebo nedokončený cyklus se nesmí vykázat jako úspěšný; vyhlásí se porucha '
        'a cyklus se zopakuje. Směšování TV proti opaření na 45 °C.',
        f'Ohřev 400 l z 55 na 65 °C představuje {d["heater55to65_kwh"]:.2f} kWh, '
        f'nejméně {d["heater55to65_min_hours"]:.2f} h patronou 2,5 kW bez výdrže a ztrát. '
        'Patrona je jediná, v dolní přírubě M se závitovým adaptérem G6/4 určeným pro '
        'Q7-400-WWM, délka 405±10 mm; horní hrdlo N se zaslepí. Přístup ke spodní anodě '
        'a revizní přírubě se zachová. Cirkulace TV se nenavrhuje.',
        f'Požadavky dodávky primární větve: odpor spirály nejvýše {t["coil_drop_max_kpa"]:.0f} kPa '
        f'při {HP_FLOW_L_H:.0f} l/h, objem spirály nejvýše {t["coil_volume_max_l"]:.0f} l, '
        f'aktivní objem větve nejméně {t["dhw_loop_water_min_l"]:.0f} l, '
        f'efektivní UA nejméně {t["assumed_ua_min_kw_k"]:.1f} kW/K. '
        f'Při součtu přívodu a zpátečky nejvýše 10 m vychází cesta '
        f'{t["path_kpa_at_coil_limit"]:.1f} kPa proti dostupným 55 kPa. '
        'Jde o projektové meze dodávky; časy VYT-03 jsou modelovým odhadem.',
        'Topná expanze: 8 l vestavěná + 8 l přídavná, neuzavíratelně na společném návratu. '
        'Předtlak výchozí 1 bar, studený plnicí tlak 1,5 bar, nejvyšší pracovní 2,5 bar, '
        'pojistný ventil 3 bar. Samostatná pitná expanze 25 l, zpětná armatura, filtr a '
        'pojistná skupina na studeném přívodu TV; pojistný ventil nejvýše podle dovoleného '
        'tlaku zásobníku. Výtok z pojistných ventilů je bezpečný a viditelný.','',
        '## 4. Proudové priority – hlavní jistič 3×32 A','',
        'TČ HU071MR: L3, nejvýše 15,7 A plus 0,6 A rezerva vnitřní elektroniky/čerpadla. '
        'Dohřev HN091MR: L2, instalováno 6 kW, povoleno 3 kW (SW2 #6 ON / #7 OFF), '
        '13,1 A. Samostatná dolní patrona TV: L1, 2,5 kW, 10,9 A. '
        'Elektrický dohřev HERU zůstává deaktivován. Běžná zařízení se neodpojují.',
        'Proudové řízení měří True-RMS proud všech fází v rozsahu nejméně 0–50 A, s obnovou do 1 s. Při překročení **30 A po 1 s** na kterékoli fázi odloží patronu TV. Trvá-li po jejím odložení proud nad **31 A po 2 s**, odebere přes bezpotenciálové oddělovací relé povolení vstupu **LG CN_EXT**, nastaveného na **Simple operation: rozepnuto OFF, sepnuto ON**. Vstup je nízkonapěťový a nesmí na něj být přivedeno 230 V. Odstavuje se provoz zdroje, nikoli síťové napájení kompresoru či elektroniky. Ochranné funkce výrobce a doběhy zůstávají zachovány.\n\nZdroj se znovu povolí nejdříve po 10 minutách odstavení a 120 s stabilní rezervy: k proudům při odstaveném zdroji se přičte rezerva **L1: 0 A; L2: 13,1 A; L3: 16,3 A** a součet nesmí na žádné fázi překročit **28 A**. Patrona TV na L1 se připustí až po povolení zdroje a rezervě pro dalších **10,9 A na L1** do 28 A po dobu 120 s. Měřené proudy již běžících zařízení se neodečítají odhadem. Při povoleném zdroji je dostupný jeho omezený 3kW dohřev i pro odmrazování. Při poruše priorit se zablokuje patrona TV a vyhlásí porucha. Běžné zásuvky, osvětlení, ČOV a větrání se neodpojují. Řízení neřeší libovolný souběh všech domácích spotřebičů.','',
        '## 5. Kondenzát, izolace a akustika','',
        'Kondenzát všech FCU je gravitační s čistitelným napojením a ochranou proti zápachu. '
        'Hydrobox má doplňkovou vaničku LG PHDPC, odvod do koupelny 0.05 se spádem nejméně 1 %. '
        'Studené potrubí, armatury a vana mají souvislou parotěsnou izolaci, výchozí nejméně '
        '19 mm v temperovaném prostoru a 25 mm v suterénu. Skutečná tloušťka zajistí '
        'povrch nad rosným bodem. Venkovní odmrazovací voda se odvádí bez namrzání přístupů.',
        'Akustické posouzení pro běžný režim LG s katalogovým LWA 60 dB(A) je '
        'uvedeno v kapitole 4.3 hlavní technické zprávy VYT-01. Zahrnuje posouzenou '
        'polohu před východním uličním rohem, odrazy od okolních pevných ploch a '
        'stínění domem a kamennou opěrnou stěnou. U pravého sousedního RD se '
        'posuzuje skutečné obytné okno na přilehlé fasádě.']
    lines += ['', 'Uliční okna: Uw ≤1,2 W/(m²·K), Rw + Ctr ≥40 dB za celé okno. '
        'Vstupní dveře Ud ≤1,2 W/(m²·K). Venkovní stínění všech oken; konkrétní sklo '
        'a faktor stínění nejsou předepsány, letní odhad uvádí vlastní citlivosti. '
        'Hlukové hodnocení používá celé osazené okno a fasádu; Rw nelze přímo odečíst '
        'od venkovní hladiny dB(A). Jednotka se uloží antivibračně a pružně připojí.',
        '## 6. Zprovoznění a návaznosti','',
        'Proplach, tlaková zkouška, odvzdušnění, seřízení expanze a měření průtoků se '
        'zapíší do protokolu. Ověří se stav všech FCU otevřených i uzavřených, větev TV, '
        'teploty a hygienický cyklus, funkce kondenzátních pojistek a proudových priorit '
        'včetně návratu po blokování. Ochrany výrobce se nevyřazují. Podrobné délky, '
        'uložení kabelů a zapojení svorek se provedou podle montážních návodů. '
        'Roční energetické hodnocení a podíl dohřevu navážou na PENB.']
    return '\n'.join(lines)+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf',action='store_true')
    args=parser.parse_args()
    result=run()
    Path('cache/heating_design.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    folder=PROJECT_DIR/VYT
    (folder/'src').mkdir(exist_ok=True,parents=True)
    (folder/'src'/SVG_NAME).write_text(diagram())
    md=report_source_path(folder/(TITLE+'.pdf'))
    from report_sources import write_report
    write_report(md,report(result))
    if args.pdf:
        from pdf_utils import markdown_to_pdf
        markdown_to_pdf(md,report_pdf_path(md))
    print(md)


if __name__=='__main__':
    main()
