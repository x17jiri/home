# D.1.2.1-VYT-05. Hydraulické a regulační řešení

**RD Lažánky – 10. 12. 2026**

Tato příloha stanovuje zapojení, výchozí seřízení a přejímací parametry dodávky. Výpočtové předpoklady nepředstavují naměřené parametry zařízení. Zimní a letní bilance vycházejí z VYT-03 a VYT-04.

## 1. Hydraulické zapojení

![Hydraulické schéma](<D.1.2.1-VYT-05. Hydraulické schéma.svg>)

Hydrobox, zásobník TV i buffer jsou v chodbě 0.04. Hydrobox je na zahradní straně krátké zesílené SDK stěny délky 900 mm, čelem k zahradě. Zásobník TV Ø710 mm je v metrové nice mezi touto stěnou a příčkou koupelny, u schodišťové stěny. Buffer Ø480 × 579 mm je zavěšen nad zásobníkem na opačné straně podpůrné stěny než hydrobox, spodní hranou 1800 mm nad hotovou podlahou, 100 mm nad zásobníkem. Společný nosný rám přenese zatížení obou zavěšených zařízení. Přístup ke spodní revizní přírubě zásobníku a armaturám zůstane volný.

Hydrobox → ESBE VZD162, **43080400**, G1, Kvs 6,0, 230 V SPST, IP40. V prostorovém režimu přívod k šestivětvovému rozdělovači, paralelní FCU, sběrač, sériový Regulus PS 50 ZC a společný návrat do hydroboxu. Caleffi 519500 propojuje prostorový přívod a sběrač před bufferem. Nabíjení TV vede přes spirálu zásobníku a vrací se přímo ke zdroji; nechladí zásobník TV a neohřívá 51l buffer při letním nabíjení.
Na obou vratných větvích se osadí nízkoodporové zpětné armatury proti nežádoucímu oběhu. Společný filtr a magnetický odlučovač zůstanou na společné zpátečce. Vestavěná expanze musí mít neuzavíratelné provozní spojení se zdrojem; uzávěry slouží pouze pro zajištěný servis. Další čerpadlo ani hydraulický oddělovač se neosazují.
Projektový průtok zdroje **22.0 l/min**, nastavení čerpadla až 100 %, konzervativní externí tlak **55 kPa**. Přepínací ventil přidává **4.84 kPa**. Kontrola zahrnuje 20 m společného potrubí a 30 m každé větve (vždy přívod + zpátečka), 50 % k potrubnímu odporu pro tvarovky, 10 kPa pro společné příslušenství včetně zpětných armatur a 10 kPa pro rozdělovač/vyvážení; vybraný přepínací ventil se přičítá zvlášť.

| FCU / místnost | Větev | Výchozí otevřený průtok [l/h] | Zimní spád při místní bilanci [K] | Letní spád při obálce místních maxim [K] | Kontrolní cesta [kPa] |
|---|---|---:|---:|---:|---:|
| 0.01 | 20 × 2 mm | 155 | 3.06 | 5.67 | 37.4 |
| 0.02 | 20 × 2 mm | 135 | 3.51 | 5.68 | 35.4 |
| 0.03 | 20 × 2 mm | 225 | 2.21 | 3.61 | 42.0 |
| 0.04 | 20 × 2 mm | 135 | 7.41 | 2.79 | 35.4 |
| 0.05 | 20 × 2 mm | 100 | 3.14 | 2.51 | 53.7 |
| 1.01 | 32 × 3 mm | 570 | 2.65 | 4.83 | 50.9 |

Součet otevřených větví **1320 l/h**. Nejvyšší kontrolní cesta **53.7 kPa** je pod 55 kPa. Průtoky jsou výchozí seřízení otevřených ventilů; termostaty řídí odběr podle potřeby. Bilanční zimní průtoky VYT-03 nejsou nastavením regulačních šroubení. Návrhových 40/35 a 7/12 °C je referenční teplotní pár; při menším zatížení může být skutečný spád menší.
Větev označená 0.04 má jednotku fyzicky v S.05 a obsluhuje také chodby 0.04 a 1.03. Výchozích 135 l/h se zachovává; skutečný zimní spád této větve je uveden v tabulce a nemusí být 5 K. Bilanční požadavek při 5 K ve VYT-03 není novým nastavením průtoku.
Při 135 l/h, vstupní vodě 40 °C a vzduchu 20 °C dává orientační model konstantního UA pro SL600 přibližně 1.44 kW středně a 1.81 kW na maximum. V chladných dnech jsou pro tuto společnou větev přípustné vyšší otáčky. Výpočet není výrobkovou výkonovou křivkou ani průkazem cirkulace tepla mezi podlažími.
Větev obývacího pokoje je zesílena na 32 × 3 mm pro letní průtok. Výchozí průtok koupelny 100 l/h zachovává rezervu proti minimálnímu bilančnímu průtoku. Odpor ventilové sady Reverso má přejímací mez 10 kPa při tomto průtoku, odpor výměníku je konzervativně rezervován dalšími 10 kPa. Pro rozdělovač se požaduje měření/vyvážení 1–10 l/min na každé větvi a provedení pro chlazení s parotěsnou izolací.
Obtok: výchozí otevírací tlak **35 kPa**; seřídit společně s čerpadlem tak, aby zůstaly dosaženy průtoky všech otevřených větví a při všech uzavřených FCU průtok zdroje 15–25 l/min přes 51l buffer. Hodnota na stupnici obtoku není tlak při libovolném průtoku. Při nesplnění se upraví seřízení podle charakteristiky; převzetí vyžaduje změřený provozní bod v obou krajních stavech.

Chladivové propojení R32 je **3/8 + 5/8 palce**, navržené přes suterén v jednosměrné délce **nejvýše 10 m**, v rozsahu tovární náplně **1,5 kg**. Potrubí, izolace, zkouška těsnosti a vakuování se provedou podle návodu LG. Náplň se nezvyšuje. Změna trasy či množství chladiva musí zachovat požadavky na bezpečnost R32 a větrání prostoru.

## 2. Místní regulace a rozhraní

Pět IVAR: ECA644II + V20139, ruční místní nastavení a automatické udržování teploty. Reverso BT400: IRC + V2AM a vodní sonda WATER, schéma REV2007B podle návodu výrobce. Sezóna se ručně nastaví shodně v LG a na místních ovladačích. Pokoje 0.01–0.03 mají cílově nízké otáčky; ostatní FCU mohou použít vyšší otáčky podle výkonu. Zimní teplota je 20 °C, koupelna 25 °C; letní 25 °C.
LG řídí teplotu vody. Výchozí topná křivka je 40 °C při −15 °C / 36 °C při +15 °C; minimum 36 °C zachovává spínací práh ventilátoru Reverso nad 35 °C. Alternativou je stálých 40 °C. Chlazení: přívod 7 °C, referenční zpátečka 12 °C. Místní ventily řídí odběr tepla; při uzavření všech ventilů zůstane průtok přes obtok a buffer. Výstupy Y1 FCU se nespojují. CN_EXT je vyhrazen pro proudové priority; místní pokojové termostaty neblokují ohřev TV ani ochrany zdroje.
Porucha kondenzátu vypne postiženou FCU a samostatným relé uzavře její vodní ventil. CP/CONTACT je pomocné blokování; opožděný vstup Reverso není jedinou ochranou proti přetečení. Ostatní jednotky mohou pokračovat.
Pro zásobník TV se použije **LG PHLTA s čidlem PHRSTA0** v dolní jímce H ve výšce 595 mm; horní jímka F 1135 mm slouží kontrolnímu měření. Výstup LG pro třícestný ventil řídí oddělovací relé a pohon **ESBE VZD162, G1, Kvs 6, 230 V SPST**; N a trvalé L pohonu se zapojí podle jeho návodu. Výstup tankového ohřívače sady PHLTA ovládá přes oddělovací relé a povolení proudové priority samostatný stykač dolní 2,5kW patrony. Patrona má provozní i nezávislý bezpečnostní termostat; její výkon se nepřipojuje přímo k řídicí desce. Čidla a nízkonapěťové signály se oddělí od silových obvodů.

## 3. Příprava TV a zabezpečení

Běžná teplota TV 55 °C, dohřev po poklesu o 5 K. Nabíjení kompresorem nejvýše 60 minut, potom nejméně 30 minut obnova prostorového provozu. Hygienický cyklus 65 °C jednou za 7 dní, výdrž 30 minut, nejvýše 5 hodin; výchozí začátek 01:00. Odložený nebo nedokončený cyklus se nesmí vykázat jako úspěšný; vyhlásí se porucha a cyklus se zopakuje. Směšování TV proti opaření na 45 °C.
Ohřev 400 l z 55 na 65 °C představuje 4.65 kWh, nejméně 1.86 h patronou 2,5 kW bez výdrže a ztrát. Patrona je jediná, v dolní přírubě M se závitovým adaptérem G6/4 určeným pro Q7-400-WWM, délka 405±10 mm; horní hrdlo N se zaslepí. Přístup ke spodní anodě a revizní přírubě se zachová. Cirkulace TV se nenavrhuje.
Požadavky dodávky primární větve: odpor spirály nejvýše 20 kPa při 1320 l/h, objem spirály nejvýše 30 l, aktivní objem větve nejméně 34 l, efektivní UA nejméně 0.5 kW/K. Při součtu přívodu a zpátečky nejvýše 10 m vychází cesta 38.7 kPa proti dostupným 55 kPa. Jde o projektové meze dodávky; časy VYT-03 jsou modelovým odhadem.
Topná expanze: 8 l vestavěná + 8 l přídavná, neuzavíratelně na společném návratu. Předtlak výchozí 1 bar, studený plnicí tlak 1,5 bar, nejvyšší pracovní 2,5 bar, pojistný ventil 3 bar. Samostatná pitná expanze 25 l, zpětná armatura, filtr a pojistná skupina na studeném přívodu TV; pojistný ventil nejvýše podle dovoleného tlaku zásobníku. Výtok z pojistných ventilů je bezpečný a viditelný.

## 4. Proudové priority – hlavní jistič 3×32 A

TČ HU071MR: L3, nejvýše 15,7 A plus 0,6 A rezerva vnitřní elektroniky/čerpadla. Dohřev HN091MR: L2, instalováno 6 kW, povoleno 3 kW (SW2 #6 ON / #7 OFF), 13,1 A. Samostatná dolní patrona TV: L1, 2,5 kW, 10,9 A. Elektrický dohřev HERU zůstává deaktivován. Běžná zařízení se neodpojují.
Proudové řízení měří True-RMS proud všech fází v rozsahu nejméně 0–50 A, s obnovou do 1 s. Při překročení **30 A po 1 s** na kterékoli fázi odloží patronu TV. Trvá-li po jejím odložení proud nad **31 A po 2 s**, odebere přes bezpotenciálové oddělovací relé povolení vstupu **LG CN_EXT**, nastaveného na **Simple operation: rozepnuto OFF, sepnuto ON**. Vstup je nízkonapěťový a nesmí na něj být přivedeno 230 V. Odstavuje se provoz zdroje, nikoli síťové napájení kompresoru či elektroniky. Ochranné funkce výrobce a doběhy zůstávají zachovány.

Zdroj se znovu povolí nejdříve po 10 minutách odstavení a 120 s stabilní rezervy: k proudům při odstaveném zdroji se přičte rezerva **L1: 0 A; L2: 13,1 A; L3: 16,3 A** a součet nesmí na žádné fázi překročit **28 A**. Patrona TV na L1 se připustí až po povolení zdroje a rezervě pro dalších **10,9 A na L1** do 28 A po dobu 120 s. Měřené proudy již běžících zařízení se neodečítají odhadem. Při povoleném zdroji je dostupný jeho omezený 3kW dohřev i pro odmrazování. Při poruše priorit se zablokuje patrona TV a vyhlásí porucha. Běžné zásuvky, osvětlení, ČOV a větrání se neodpojují. Řízení neřeší libovolný souběh všech domácích spotřebičů.

## 5. Kondenzát, izolace a akustika

Kondenzát všech FCU je gravitační s čistitelným napojením a ochranou proti zápachu. Hydrobox má doplňkovou vaničku LG PHDPC, odvod do koupelny 0.05 se spádem nejméně 1 %. Studené potrubí, armatury a vana mají souvislou parotěsnou izolaci, výchozí nejméně 19 mm v temperovaném prostoru a 25 mm v suterénu. Skutečná tloušťka zajistí povrch nad rosným bodem. Venkovní odmrazovací voda se odvádí bez namrzání přístupů.
Akustické posouzení pro běžný režim LG s katalogovým LWA 60 dB(A) je uvedeno v kapitole 4.3 hlavní technické zprávy VYT-01. Zahrnuje posouzenou polohu před východním uličním rohem, odrazy od okolních pevných ploch a stínění domem a kamennou opěrnou stěnou. U pravého sousedního RD se posuzuje skutečné obytné okno na přilehlé fasádě.

Uliční okna: Uw ≤1,2 W/(m²·K), Rw + Ctr ≥40 dB za celé okno. Vstupní dveře Ud ≤1,2 W/(m²·K). Venkovní stínění všech oken; konkrétní sklo a faktor stínění nejsou předepsány, letní odhad uvádí vlastní citlivosti. Hlukové hodnocení používá celé osazené okno a fasádu; Rw nelze přímo odečíst od venkovní hladiny dB(A). Jednotka se uloží antivibračně a pružně připojí.
## 6. Zprovoznění a návaznosti

Proplach, tlaková zkouška, odvzdušnění, seřízení expanze a měření průtoků se zapíší do protokolu. Ověří se stav všech FCU otevřených i uzavřených, větev TV, teploty a hygienický cyklus, funkce kondenzátních pojistek a proudových priorit včetně návratu po blokování. Ochrany výrobce se nevyřazují. Podrobné délky, uložení kabelů a zapojení svorek se provedou podle montážních návodů. Roční energetické hodnocení a podíl dohřevu navážou na PENB.
