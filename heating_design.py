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
    source_allowance = 8+3000/(3*230)
    rod = 2500/230
    # Existing currents are never subtracted using a guessed actual compressor load.
    # These are admission checks only for loads currently off.
    source_allowed = source_running or max(total_phase_a)+source_allowance <= 21
    projected_l3 = total_phase_a[2]
    if source_allowed and not source_running:
        projected_l3 += source_allowance
    rod_allowed = rod_running or projected_l3+rod <= 21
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
            manufacturer_max_verified=True,
            manufacturer_max_standard_db=HP_MAX_STANDARD_SOUND_POWER_DB,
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
        (20,85,170,100,['ERSF-YM9E','čerpadlo, 10l expanze','pojistný ventil 3 bar']),
        (260,85,160,75,['VZD162 / G1','přepínání TV / prostor']),
        (520,35,310,90,['QUANTUM 400 l','spirála TV, THW5B','jediná dolní patrona 2,5 kW']),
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
    lines=[f'# {TITLE}','','**RD Lažánky – 7. 12. 2026**','',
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
        f'Projektový průtok zdroje **{HP_FLOW_L_H/60:.1f} l/min**, nastavení čerpadla 5, '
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
        'Větev obývacího pokoje je zesílena na 32 × 3 mm pro letní průtok. '
        'Výchozí průtok koupelny 100 l/h zachovává rezervu proti minimálnímu '
        'bilančnímu průtoku. Odpor ventilové sady Reverso má přejímací mez '
        '10 kPa při tomto průtoku, odpor výměníku je konzervativně rezervován '
        'dalšími 10 kPa. Pro rozdělovač se požaduje měření/vyvážení 1–10 l/min '
        'na každé větvi a provedení pro chlazení s parotěsnou izolací.',
        'Obtok: výchozí otevírací tlak **35 kPa**; seřídit společně s čerpadlem '
        'tak, aby zůstaly dosaženy průtoky všech otevřených větví a při všech '
        'uzavřených FCU průtok zdroje 7,2–22,9 l/min přes 51l buffer. '
        'Hodnota na stupnici obtoku není tlak při libovolném průtoku. '
        'Při nesplnění se upraví seřízení podle charakteristiky; převzetí '
        'vyžaduje změřený provozní bod v obou krajních stavech.',
        f'[ESBE – technické údaje]({HP_DIVERTING_VALVE_SOURCE}), '
        '[Caleffi – řada 519](https://www.caleffi.com/sites/default/files/media/external-file/01007_en.pdf), '
        f'[Mitsubishi – B-123]({HP_SOURCE}).','',
        'Chladivové propojení je 1/4 +5/8 palce; navrhuje se krátká '
        'trasa přes suterén s jednosměrnou délkou **nejvýše 15 m** '
        'a celkovou náplní R32 **1,80 kg**, bez dodatečného plnění. '
        'Pro tuto reverzibilní sestavu je tovární náplň určena do 15 m. '
        'Při náplni pod 1,84 kg návod hydroboxu nepožaduje dodatečnou '
        'minimální podlahovou plochu z důvodu R32. Prodloužení '
        'vyžadující přidání chladiva musí znovu ověřit plochu '
        'místnosti a případné trvalé větrací otvory; nesmí se provést '
        'pouhým doplněním náplně bez tohoto posouzení. '
        f'[Mitsubishi – hydrobox B-98]({HP_SOURCE}), '
        '[Mitsubishi – montážní návod, kap. 4.6](https://climatizzazione.mitsubishielectric.it/sites/default/files/2024-03/Installation%20Manual%20-%20PUZ-SHWM%20-%20PUZ-SWM.pdf).','',
        '## 2. Místní regulace a rozhraní','',
        '- Pět IVAR: ECA644II + V20139; místní ruční volba teploty 20 °C zimní / '
        '25 °C letní, automatické udržování. Výstup Y1 napájí pouze vlastní '
        '230V hlavici. BO/C2 a CH/C1 jsou oddělené bezpotenciálové požadavky.',
        '- Pokoje 0.01–0.03: cílem jsou nízké otáčky; ostatní místnosti '
        'mohou využívat vyšší otáčky podle potřebného výkonu. Zimní kontrolu '
        'obsahuje VYT-03, letní omezení VYT-04. Nízké otáčky nejsou trvalým '
        'omezením společným pro všechny FCU.',
        '- Reverso BT400: místní zimní teplota **25 °C**, letní 25 °C; '
        '**IRC + V2AM**, dvoutrubkové provedení podle schématu '
        'REV2007B, str. 31 návodu MIU.REBATH.015.22. Hnědý/modrý vodič '
        'slouží pohonu, šedý/černý bezpotenciálovému mikrospínači požadavku. '
        'Výrobní sonda WATER zůstává v blízkosti vstupu do výměníku. '
        'Použije se kompletní výrobcem určená sestava včetně ventilových '
        'přechodů a izolace; ventil IVAR ji nenahrazuje.',
        '- Sezóna se ručně volí v FTC a shodně na místních ovladačích. '
        'Automatické přepínání v jednotlivých pokojích se nepoužije. '
        'Oddělovací relé povolí pouze požadavky aktuální sezóny. '
        'CP jednotek IVAR se vyhradí pro bezpečnostní blokování; '
        'vstupy CP jednotlivých jednotek se nepropojí paralelně.',
        '- Logický součet povolených požadavků všech šesti jednotek přes '
        'oddělovací relé uzavírá **IN1 / TBI.1 7–8**, **SW2-1 ON** '
        '(rozepnutí zastaví prostorový požadavek). Pro Reverso se '
        'mikrospínač zahrne do zvolené sezóny. Nenapájí se žádný vstup FTC '
        'napětím z výstupů FCU. Minimální interval spínání zdroje 10 minut, '
        'ochrany a doběhy FTC zůstávají aktivní. Zdroj proto může dokončit '
        'doběh obtokem i po uzavření posledního ventilu.',
        '- Topení: návrhový přívod 40 °C při −15 °C. Při snížení teploty '
        'za mírného počasí se dodrží nejméně **36 °C**, protože Reverso '
        'spouští ventilátor až nad 35 °C na vodní sondě. Vychází se '
        'z křivky 40 °C při −15 °C / 36 °C při +15 °C; po seřízení lze '
        'ponechat konstantních 40 °C. Chlazení: přívod 7 °C, referenční '
        'zpátečka 12 °C; žádný příslib současné regulace vlhkosti.',
        '- Porucha kondenzátu odstaví pouze postiženou FCU: vypne '
        'požadavek a zajistí uzavření jejího vodního ventilu samostatným '
        'relé; pomocný kontakt vypne jednotku přes CP/CONTACT. '
        'Samotný opožděný okenní vstup Reverso není jedinou ochranou '
        'před přetečením. Zbytek soustavy může pokračovat.',
        '- Přepínací ventil TV: **OUT4 / TBO.2 8–9 → oddělovací relé → '
        'řídicí vodič Y**; N a trvalé L podle návodu ESBE. I při '
        'katalogovém max. 15 VA je použito relé s cívkou do 2 VA pro '
        'oddělení pohonu a rozběhu od limitu OUT4 0,1 A.',
        '- Čidlo TV: PAC-TH011TK2-E / THW5B → CNW5, dolní jímka '
        'H ve výšce 595 mm; druhá jímka F ve výšce 1135 mm pro '
        'kontrolní měření. OUT9 je **230V řídicí výstup**, nikoli '
        'bezpotenciálový kontakt: napájí cívku oddělovacího relé, '
        'které ovládá samostatný stykač patrony přes povolení proudové '
        'priority a vlastní termostaty. Příkon patrony nejde přes desku FTC.',
        f'[Mitsubishi – elektrická rozhraní a LP]({HP_SOURCE}), '
        '[Reverso – IRC/V2AM](https://www.zymbo.eu/_files/ugd/660ecb_d6d39cb757d8438e97b718d7c6dbeb46.pdf).','',
        '## 3. Příprava TV a zabezpečení','',
        f'Normální nastavení **{d["normal_c"]} °C**, zahájení dohřevu po poklesu '
        f'o {d["restart_drop_k"]} K. Nabíjení kompresorem má nejvýše '
        f'{d["dhw_max_minutes"]} minut v jednom bloku, poté nejméně '
        f'{d["space_recovery_minutes"]} minut obnovy prostorového provozu. '
        'Patrona smí dokončit ohřev při vytápění/chlazení, pokud ji povolí '
        'proudové řízení. Za mrazu se uvažuje dokončení nad 50 °C patronou; '
        'zpráva nepřisuzuje TČ nedoložený bod A−15/W60.',
        f'Hygienický režim FTC: **65 °C jednou za 7 dní**, neděle 01:00, '
        f'výdrž **{d["lp_hold_min"]} minut** po dosažení teploty, '
        f'maximální čas {d["lp_max_hours"]} hodin. Provozní termostat '
        'dolní patrony nastaví montáž tak, aby dosažení této teploty '
        'umožnil; nezávislý bezpečnostní omezovač zůstane funkční. '
        'Odklad kvůli proudové prioritě nesmí vykázat cyklus jako '
        'dokončený: při nedokončení se zobrazí porucha a cyklus se zopakuje '
        'v nejbližším volném okně. Převzetí zahrnuje ověření prohřátí '
        'spodní části zásobníku; údaj jediného horního čidla nepostačuje.',
        f'Ohřev idealizovaných 400 l z 55 na 65 °C vyžaduje '
        f'**{d["heater55to65_kwh"]:.2f} kWh**, tedy nejméně '
        f'**{d["heater55to65_min_hours"]:.2f} h** při 2,5 kW před výdrží '
        'a dalšími ztrátami. Denní odběr včetně štítkové ztráty by '
        f'samotná patrona energeticky dodala nejméně za '
        f'**{d["daily_electric_only_min_hours"]:.2f} h**; je to záložní '
        'energetická kontrola, nikoli záruka využitelného objemu nebo '
        'prohřátí nádrže. Běžně se používá TČ. Roční spotřeba zahrne '
        'elektrické dokončení i hygienické cykly.',
        'Výstup TV se směšuje proti opaření na **45 °C**, pojistný '
        'ventil 6 bar podle štítku zásobníku, studený redukovaný tlak '
        '3 bar, průtočná expanze Refix DD 25 na studeném přívodu. '
        'Cirkulace TV se nenavrhuje; krátké větve tepelně izolovat.',
        f'Projektové požadavky na zásobník Quantum a primární větev TV: odpor spirály nejvýše '
        f'**{t["coil_drop_max_kpa"]} kPa při {HP_FLOW_L_H:.0f} l/h**, '
        'vodní objem nejvýše **30 l**, efektivní UA alespoň '
        '**0,5 kW/K** v podmínkách srovnávací kontroly VYT-03. '
        'Celkový aktivní objem větve TV se pro konzervativní návrh '
        'požaduje nejméně **34 l** včetně hydroboxu a primárního '
        'potrubí. Buffer prostorové větve ani 400 l pitné vody '
        'se do něj nezapočítávají. **Dodávka a instalace musí splnit '
        'všechny uvedené projektové meze současně.** Jde o specifikaci '
        'požadovaného provedení, nikoli o převzaté katalogové hodnoty.',
        f'Při mezním odporu spirály vychází kontrolní TV cesta '
        f'**{t["path_kpa_at_coil_limit"]:.1f} kPa**, pod '
        f'{HP_AVAILABLE_HEAD_KPA:.0f} kPa. Skutečná primární trasa '
        'musí dodržet rozpočtovanou délku i odpory. Primární větev má '
        'přístupné měření průtoku a možnost odvzdušnění a vypuštění. Při zprovoznění '
        'se nastaví 22 l/min a odzkouší samostatný režim nabíjení TV. '
        'Horní objemová mez spirály 30 l je zahrnuta do kontroly '
        'vestavěné 10l expanzní nádoby ve VYT-03.',
        '## 4. Proudové priority pro hlavní jistič 3×25 A','',
        'Měření True-RMS proudu všech tří fází, rozsah nejméně 0–50 A, '
        'obnova do 1 s. Proudové řízení s izolovanými reléovými výstupy '
        'je součástí rozvaděče; neslouží jako náhrada jističů. '
        'Dohřev BH2 je trvale vypnut SW2-3 ON, BH1 nejvýše 3 kW.',
        '1. Při překročení **23 A na kterékoli fázi po 1 s** se '
        'zablokuje stykač patrony TV. Opětovné povolení až po 120 s '
        'stabilní rezervy: měřený proud L3 + 10,9 A musí být ≤21 A. '
        'Patrona má nejnižší prioritu.',
        '2. Jestliže po odložení patrony zůstane některá fáze '
        '**nad 24 A po 2 s**, uzavře se **IN4 / TBI.1 1–2**, '
        'nastavení Demand control = Heat source OFF. Zastaví se '
        'tepelné zdroje řízeně, včetně kompresoru; napájení '
        'elektroniky se nevypíná. **IN4 není selektivní blokování '
        'pouze BH1**. IN5 nepoužívat: vyvolává režim samotného dohřevu.',
        '3. Návrat zdroje: nejméně 10 minut od posledního vypnutí '
        'a 120 s stabilní rezervy na všech fázích. Do každé fáze '
        'se předem rezervuje **8 + 4,35 = 12,35 A** pro kompresor '
        'a povolenou BH1; součet s aktuálním proudem při odstaveném '
        'zdroji musí být ≤21 A. Teprve poté se rozepne IN4. '
        'Patrona se povoluje zvlášť až po ustálení zdroje. '
        'Pouhý návrat měřeného proudu pod mez bez rezervace '
        'odpojeného příkonu by způsobil opakované spínání.',
        '4. Při poruše proudového řízení zůstane patrona blokována '
        'a vyhlásí se porucha; výkonový přívod kompresoru se nepřerušuje '
        'stykačem řízení zátěže. Ochrana před mrazem a chybové '
        'stavy FTC se zapojí podle výrobce. Běžné odložení topení '
        'během vaření není náhradou protimrazových funkcí.',
        'Provedení ELE: samostatné pevné přívody venkovní jednotky a '
        'dohřevu hydroboxu, výchozí 5×2,5 mm² / 3×16 A; patrona '
        '3×2,5 mm² / B16 A přes stykač nejméně 20 A AC-1, '
        'FCU společně 3×1,5 mm² / B10 A. Část ELE stanoví jištění TČ '
        'C16/3P, samostatný chránič typu B, 30 mA, a ochrany ostatních obvodů. '
        'Při provádění se ověří skutečné délky, uložení a podmínky sítě '
        'a doplní svorkové zapojení řízení. '
        'Přetížení z ostatních spotřebičů bez TČ tento regulátor '
        'neodstraní; nepředstavuje příslib neomezeného souběhu celého domu.',
        f'[Mitsubishi – IN1/IN4/IN5, OUT4/OUT9 a minimální cyklus]({HP_SOURCE}).','',
        '## 5. Výplně otvorů a stínění bez výběru výrobku','',
        '| Vlastnost | Požadavek |', '|---|---|',
        '| Celé okno v objednaném rozměru | Uw ≤1,20 W/(m²·K), včetně rámu |',
        '| Samotné zasklení | Bez číselného požadavku na solární faktor g |',
        '| Všechna okna | Venkovní stínění celé zasklené plochy, bez číselné přejímací meze gtot |',
        '| Uliční okna | Rw + Ctr ≥40 dB za celé zavřené okno včetně rámu |',
        '| Vstupní dveře | Ud ≤1,20 W/(m²·K), celé dveře včetně rámu |',
        '','Pro odhad VYT-04 se uvažuje **g =0,60**, podíl skla 75 % '
        'a činitel spuštěného venkovního stínění **0,35**; tyto hodnoty '
        'jsou výpočtové předpoklady, nikoli požadavky objednávky. '
        'Citlivosti zahrnují g 0,50–0,65 a stínění 0,25–0,50. '
        'Bez numerických přejímacích mezí jde o orientační posouzení '
        'pro popsané scénáře, nikoli záruku pro libovolný výrobek '
        'a polohu stínění. Tepelná izolace Uw a uliční akustika '
        'zůstávají samostatnými požadavky.',
        'Venkovní stínění všech oken pokryje veškerou zasklenou plochu a bude '
        'spuštěno před osluněním, včetně uliční a bočních fasád. Značka, typ boxu a pohonu zůstávají '
        'volitelné; detail musí zachovat souvislou tepelnou izolaci, '
        'vzduchotěsnost a akustickou ochranu. Box se nevyřezává do '
        'nosného překladu nebo věnce. Větší otvory '
        'nebo provoz se zatažením stínění kvůli větru vyžadují přehodnocení '
        'letního komfortu; okamžitých 25 °C se mimo návrhové podmínky '
        'nezaručuje.',
        '[WAREMA – účinek závisí na skle a poloze stínění](https://www.warema.com/en/external-venetian-blinds/external-venetian-blind-guide.html).','',
        '## 6. Akustická podmínka dodávky','',
        'Pro zvolenou polohu se předepisuje provozní akustický výkon '
        '**Lw ≤60 dB(A)** pro povolený topný, chladicí a TV provoz '
        'v noci. Pro sestavu **PUZ-SWM80YAA + ERSF-YM9E** výrobce uvádí '
        '**54 dB(A) ErP, 60 dB(A) maximum normálního provozu a '
        '54 dB(A) redukovaný režim**. Hodnota 60 dB(A) se používá '
        'v kontrolním výpočtu; není odvozena z tlaku v 1 m. '
        'Tichý režim se pro níže uvedený výsledek nevyžaduje.','',
        '| Kontrolní bod | Příspěvek při přejímací mezi Lw 60 dB(A) |', '|---|---:|']
    for n in r['sound_requirement']['neighbours']:
        lines.append(f'| Sousední RD, parcela {n["parcel"]} | {n["level_db"]:.1f} dB(A) |')
    lines += ['', 'Výpočet zachovává geometrii, 3dB odraz a kontrolní body VYT-01; '
        'rezerva k přísnějšímu nočnímu kritériu 35 dB(A) je přibližně 2 dB. '
        'Výpočet používá doložené výrobcem deklarované maximum normálního '
        'provozu. Záznam nerozepisuje jednotlivé zimní, chladicí a '
        'odmrazovací zkušební body; tyto křivky se z něj nevytvářejí. '
        'Nejde o měření hluku skutečné instalace a nezahrnuje '
        'přenos vibrací ani součet s jinými zdroji. '
        f'[BWP – výrobcem dodaná data]({HP_NOISE_SOURCE}), '
        f'[Mitsubishi – odkaz na tentýž kalkulátor]({HP_NOISE_MANUFACTURER_LINK}).','',
        '## 7. Přejímka a návaznosti','',
        '- Montáž: přípojky, délky a tlakové ztráty v uvedených obálkách; '
        'neporušit nosné konstrukce. Izolace chladu souvislá a parotěsná '
        'včetně armatur. Rozsah potrubí ani schéma není náhradou '
        'zaměření a vytyčení prostupů.',
        '- Zprovoznění: průtoky při všech otevřených i zavřených FCU, '
        'samostatně režim TV, chod obtoku a ochrany průtoku, místní '
        'regulace, kondenzát, hygienický cyklus a simulace proudových '
        'priorit s obnovením bez opakovaného spínání.',
        '- Dodávka zásobníku a TV větve splní všechny projektové meze '
        'kapitoly 3; součástí jsou dolní patrona, snímání teploty a '
        'funkční hygienický režim. Dodávka TČ musí odpovídat sestavě a doložené emisní '
        'hodnotě 60 dB(A); případnou odchylku posoudí návrh před realizací.',
        '- PENB: převzít roční potřebu a spotřebu energie včetně TV, '
        'hygienického dohřevu a chlazení; zvolený výrobek oken může '
        'být nahrazen doloženými návrhovými parametry. PENB sám '
        'nepředstavuje podrobný výpočet návrhové ztráty každé místnosti.','']
    return '\n'.join(lines)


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
