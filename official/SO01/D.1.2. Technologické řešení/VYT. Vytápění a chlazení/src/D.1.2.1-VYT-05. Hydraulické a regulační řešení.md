# D.1.2.1-VYT-05. Hydraulické a regulační řešení

**RD Lažánky – 7. 12. 2026**

Tato příloha stanovuje zapojení, výchozí seřízení a přejímací parametry dodávky. Výpočtové předpoklady nepředstavují naměřené parametry zařízení. Zimní a letní bilance vycházejí z VYT-03 a VYT-04.

## 1. Hydraulické zapojení

![Hydraulické schéma](<D.1.2.1-VYT-05. Hydraulické schéma.svg>)

Hydrobox, zásobník TV i buffer jsou v chodbě 0.04. Hydrobox je na zahradní straně krátké zesílené SDK stěny délky 900 mm, čelem k zahradě. Zásobník TV Ø710 mm je v metrové nice mezi touto stěnou a příčkou koupelny, u schodišťové stěny. Buffer Ø480 × 579 mm je zavěšen nad zásobníkem na opačné straně podpůrné stěny než hydrobox, spodní hranou 1800 mm nad hotovou podlahou, 100 mm nad zásobníkem. Společný nosný rám přenese zatížení obou zavěšených zařízení. Přístup ke spodní revizní přírubě zásobníku a armaturám zůstane volný.

Hydrobox → ESBE VZD162, **43080400**, G1, Kvs 6,0, 230 V SPST, IP40. V prostorovém režimu přívod k šestivětvovému rozdělovači, paralelní FCU, sběrač, sériový Regulus PS 50 ZC a společný návrat do hydroboxu. Caleffi 519500 propojuje prostorový přívod a sběrač před bufferem. Nabíjení TV vede přes spirálu zásobníku a vrací se přímo ke zdroji; nechladí zásobník TV a neohřívá 51l buffer při letním nabíjení.
Na obou vratných větvích se osadí nízkoodporové zpětné armatury proti nežádoucímu oběhu. Společný filtr a magnetický odlučovač zůstanou na společné zpátečce. Vestavěná expanze musí mít neuzavíratelné provozní spojení se zdrojem; uzávěry slouží pouze pro zajištěný servis. Další čerpadlo ani hydraulický oddělovač se neosazují.
Projektový průtok zdroje **22.0 l/min**, nastavení čerpadla 5, konzervativní externí tlak **55 kPa**. Přepínací ventil přidává **4.84 kPa**. Kontrola zahrnuje 20 m společného potrubí a 30 m každé větve (vždy přívod + zpátečka), 50 % k potrubnímu odporu pro tvarovky, 10 kPa pro společné příslušenství včetně zpětných armatur a 10 kPa pro rozdělovač/vyvážení; vybraný přepínací ventil se přičítá zvlášť.

| FCU / místnost | Větev | Výchozí otevřený průtok [l/h] | Zimní spád při místní bilanci [K] | Letní spád při obálce místních maxim [K] | Kontrolní cesta [kPa] |
|---|---|---:|---:|---:|---:|
| 0.01 | 20 × 2 mm | 155 | 3.06 | 5.67 | 37.4 |
| 0.02 | 20 × 2 mm | 135 | 3.51 | 5.68 | 35.4 |
| 0.03 | 20 × 2 mm | 225 | 2.21 | 3.61 | 42.0 |
| 0.04 | 20 × 2 mm | 135 | 4.43 | 2.89 | 35.4 |
| 0.05 | 20 × 2 mm | 100 | 3.15 | 2.51 | 53.7 |
| 1.01 | 32 × 3 mm | 570 | 2.65 | 4.83 | 50.9 |

Součet otevřených větví **1320 l/h**. Nejvyšší kontrolní cesta **53.7 kPa** je pod 55 kPa. Průtoky jsou výchozí seřízení otevřených ventilů; termostaty řídí odběr podle potřeby. Bilanční zimní průtoky VYT-03 nejsou nastavením regulačních šroubení. Návrhových 40/35 a 7/12 °C je referenční teplotní pár; při menším zatížení může být skutečný spád menší.
Větev obývacího pokoje je zesílena na 32 × 3 mm pro letní průtok. Výchozí průtok koupelny 100 l/h zachovává rezervu proti minimálnímu bilančnímu průtoku. Odpor ventilové sady Reverso má přejímací mez 10 kPa při tomto průtoku, odpor výměníku je konzervativně rezervován dalšími 10 kPa. Pro rozdělovač se požaduje měření/vyvážení 1–10 l/min na každé větvi a provedení pro chlazení s parotěsnou izolací.
Obtok: výchozí otevírací tlak **35 kPa**; seřídit společně s čerpadlem tak, aby zůstaly dosaženy průtoky všech otevřených větví a při všech uzavřených FCU průtok zdroje 7,2–22,9 l/min přes 51l buffer. Hodnota na stupnici obtoku není tlak při libovolném průtoku. Při nesplnění se upraví seřízení podle charakteristiky; převzetí vyžaduje změřený provozní bod v obou krajních stavech.

Chladivové propojení je 1/4 +5/8 palce; navrhuje se krátká trasa přes suterén s jednosměrnou délkou **nejvýše 15 m** a celkovou náplní R32 **1,80 kg**, bez dodatečného plnění. Pro tuto reverzibilní sestavu je tovární náplň určena do 15 m. Při náplni pod 1,84 kg návod hydroboxu nepožaduje dodatečnou minimální podlahovou plochu z důvodu R32. Prodloužení vyžadující přidání chladiva musí znovu ověřit plochu místnosti a případné trvalé větrací otvory; nesmí se provést pouhým doplněním náplně bez tohoto posouzení.

## 2. Místní regulace a rozhraní

- Pět IVAR: ECA644II + V20139; místní ruční volba teploty 20 °C zimní / 25 °C letní, automatické udržování. Výstup Y1 napájí pouze vlastní 230V hlavici. BO/C2 a CH/C1 jsou oddělené bezpotenciálové požadavky.
- Pokoje 0.01–0.03: cílem jsou nízké otáčky; ostatní místnosti mohou využívat vyšší otáčky podle potřebného výkonu. Zimní kontrolu obsahuje VYT-03, letní omezení VYT-04. Nízké otáčky nejsou trvalým omezením společným pro všechny FCU.
- Reverso BT400: místní zimní teplota **25 °C**, letní 25 °C; **IRC + V2AM**, dvoutrubkové provedení podle schématu REV2007B, str. 31 návodu MIU.REBATH.015.22. Hnědý/modrý vodič slouží pohonu, šedý/černý bezpotenciálovému mikrospínači požadavku. Výrobní sonda WATER zůstává v blízkosti vstupu do výměníku. Použije se kompletní výrobcem určená sestava včetně ventilových přechodů a izolace; ventil IVAR ji nenahrazuje.
- Sezóna se ručně volí v FTC a shodně na místních ovladačích. Automatické přepínání v jednotlivých pokojích se nepoužije. Oddělovací relé povolí pouze požadavky aktuální sezóny. CP jednotek IVAR se vyhradí pro bezpečnostní blokování; vstupy CP jednotlivých jednotek se nepropojí paralelně.
- Logický součet povolených požadavků všech šesti jednotek přes oddělovací relé uzavírá **IN1 / TBI.1 7–8**, **SW2-1 ON** (rozepnutí zastaví prostorový požadavek). Pro Reverso se mikrospínač zahrne do zvolené sezóny. Nenapájí se žádný vstup FTC napětím z výstupů FCU. Minimální interval spínání zdroje 10 minut, ochrany a doběhy FTC zůstávají aktivní. Zdroj proto může dokončit doběh obtokem i po uzavření posledního ventilu.
- Topení: návrhový přívod 40 °C při −15 °C. Při snížení teploty za mírného počasí se dodrží nejméně **36 °C**, protože Reverso spouští ventilátor až nad 35 °C na vodní sondě. Vychází se z křivky 40 °C při −15 °C / 36 °C při +15 °C; po seřízení lze ponechat konstantních 40 °C. Chlazení: přívod 7 °C, referenční zpátečka 12 °C; žádný příslib současné regulace vlhkosti.
- Porucha kondenzátu odstaví pouze postiženou FCU: vypne požadavek a zajistí uzavření jejího vodního ventilu samostatným relé; pomocný kontakt vypne jednotku přes CP/CONTACT. Samotný opožděný okenní vstup Reverso není jedinou ochranou před přetečením. Zbytek soustavy může pokračovat.
- Přepínací ventil TV: **OUT4 / TBO.2 8–9 → oddělovací relé → řídicí vodič Y**; N a trvalé L podle návodu ESBE. I při katalogovém max. 15 VA je použito relé s cívkou do 2 VA pro oddělení pohonu a rozběhu od limitu OUT4 0,1 A.
- Čidlo TV: PAC-TH011TK2-E / THW5B → CNW5, dolní jímka H ve výšce 595 mm; druhá jímka F ve výšce 1135 mm pro kontrolní měření. OUT9 je **230V řídicí výstup**, nikoli bezpotenciálový kontakt: napájí cívku oddělovacího relé, které ovládá samostatný stykač patrony přes povolení proudové priority a vlastní termostaty. Příkon patrony nejde přes desku FTC.

## 3. Příprava TV a zabezpečení

Normální nastavení **55 °C**, zahájení dohřevu po poklesu o 5 K. Nabíjení kompresorem má nejvýše 60 minut v jednom bloku, poté nejméně 30 minut obnovy prostorového provozu. Patrona smí dokončit ohřev při vytápění/chlazení, pokud ji povolí proudové řízení. Za mrazu se uvažuje dokončení nad 50 °C patronou; zpráva nepřisuzuje TČ nedoložený bod A−15/W60.
Hygienický režim FTC: **65 °C jednou za 7 dní**, neděle 01:00, výdrž **30 minut** po dosažení teploty, maximální čas 5 hodin. Provozní termostat dolní patrony nastaví montáž tak, aby dosažení této teploty umožnil; nezávislý bezpečnostní omezovač zůstane funkční. Odklad kvůli proudové prioritě nesmí vykázat cyklus jako dokončený: při nedokončení se zobrazí porucha a cyklus se zopakuje v nejbližším volném okně. Převzetí zahrnuje ověření prohřátí spodní části zásobníku; údaj jediného horního čidla nepostačuje.
Ohřev idealizovaných 400 l z 55 na 65 °C vyžaduje **4.65 kWh**, tedy nejméně **1.86 h** při 2,5 kW před výdrží a dalšími ztrátami. Denní odběr včetně štítkové ztráty by samotná patrona energeticky dodala nejméně za **4.82 h**; je to záložní energetická kontrola, nikoli záruka využitelného objemu nebo prohřátí nádrže. Běžně se používá TČ. Roční spotřeba zahrne elektrické dokončení i hygienické cykly.
Výstup TV se směšuje proti opaření na **45 °C**, pojistný ventil 6 bar podle štítku zásobníku, studený redukovaný tlak 3 bar, průtočná expanze Refix DD 25 na studeném přívodu. Cirkulace TV se nenavrhuje; krátké větve tepelně izolovat.
Projektové požadavky na zásobník Quantum a primární větev TV: odpor spirály nejvýše **20 kPa při 1320 l/h**, vodní objem nejvýše **30 l**, efektivní UA alespoň **0,5 kW/K** v podmínkách srovnávací kontroly VYT-03. Celkový aktivní objem větve TV se pro konzervativní návrh požaduje nejméně **34 l** včetně hydroboxu a primárního potrubí. Buffer prostorové větve ani 400 l pitné vody se do něj nezapočítávají. **Dodávka a instalace musí splnit všechny uvedené projektové meze současně.** Jde o specifikaci požadovaného provedení, nikoli o převzaté katalogové hodnoty.
Při mezním odporu spirály vychází kontrolní TV cesta **38.7 kPa**, pod 55 kPa. Skutečná primární trasa musí dodržet rozpočtovanou délku i odpory. Primární větev má přístupné měření průtoku a možnost odvzdušnění a vypuštění. Při zprovoznění se nastaví 22 l/min a odzkouší samostatný režim nabíjení TV. Horní objemová mez spirály 30 l je zahrnuta do kontroly vestavěné 10l expanzní nádoby ve VYT-03.
## 4. Proudové priority pro hlavní jistič 3×25 A

Měření True-RMS proudu všech tří fází, rozsah nejméně 0–50 A, obnova do 1 s. Proudové řízení s izolovanými reléovými výstupy je součástí rozvaděče; neslouží jako náhrada jističů. Dohřev BH2 je trvale vypnut SW2-3 ON, BH1 nejvýše 3 kW.
1. Při překročení **23 A na kterékoli fázi po 1 s** se zablokuje stykač patrony TV. Opětovné povolení až po 120 s stabilní rezervy: měřený proud L3 + 10,9 A musí být ≤21 A. Patrona má nejnižší prioritu.
2. Jestliže po odložení patrony zůstane některá fáze **nad 24 A po 2 s**, uzavře se **IN4 / TBI.1 1–2**, nastavení Demand control = Heat source OFF. Zastaví se tepelné zdroje řízeně, včetně kompresoru; napájení elektroniky se nevypíná. **IN4 není selektivní blokování pouze BH1**. IN5 nepoužívat: vyvolává režim samotného dohřevu.
3. Návrat zdroje: nejméně 10 minut od posledního vypnutí a 120 s stabilní rezervy na všech fázích. Do každé fáze se předem rezervuje **8 + 4,35 = 12,35 A** pro kompresor a povolenou BH1; součet s aktuálním proudem při odstaveném zdroji musí být ≤21 A. Teprve poté se rozepne IN4. Patrona se povoluje zvlášť až po ustálení zdroje. Pouhý návrat měřeného proudu pod mez bez rezervace odpojeného příkonu by způsobil opakované spínání.
4. Při poruše proudového řízení zůstane patrona blokována a vyhlásí se porucha; výkonový přívod kompresoru se nepřerušuje stykačem řízení zátěže. Ochrana před mrazem a chybové stavy FTC se zapojí podle výrobce. Běžné odložení topení během vaření není náhradou protimrazových funkcí.
Provedení ELE: samostatné pevné přívody venkovní jednotky a dohřevu hydroboxu, výchozí 5×2,5 mm² / 3×16 A; patrona 3×2,5 mm² / B16 A přes stykač nejméně 20 A AC-1, FCU společně 3×1,5 mm² / B10 A. Část ELE stanoví jištění TČ C16/3P, samostatný chránič typu B, 30 mA, a ochrany ostatních obvodů. Při provádění se ověří skutečné délky, uložení a podmínky sítě a doplní svorkové zapojení řízení. Přetížení z ostatních spotřebičů bez TČ tento regulátor neodstraní; nepředstavuje příslib neomezeného souběhu celého domu.

## 5. Výplně otvorů a stínění bez výběru výrobku

| Vlastnost | Požadavek |
|---|---|
| Celé okno v objednaném rozměru | Uw ≤1,20 W/(m²·K), včetně rámu |
| Samotné zasklení | Bez číselného požadavku na solární faktor g |
| Všechna okna | Venkovní stínění celé zasklené plochy, bez číselné přejímací meze gtot |
| Uliční okna | Rw + Ctr ≥40 dB za celé zavřené okno včetně rámu |
| Vstupní dveře | Ud ≤1,20 W/(m²·K), celé dveře včetně rámu |

Pro odhad VYT-04 se uvažuje **g =0,60**, podíl skla 75 % a činitel spuštěného venkovního stínění **0,35**; tyto hodnoty jsou výpočtové předpoklady, nikoli požadavky objednávky. Citlivosti zahrnují g 0,50–0,65 a stínění 0,25–0,50. Bez numerických přejímacích mezí jde o orientační posouzení pro popsané scénáře, nikoli záruku pro libovolný výrobek a polohu stínění. Tepelná izolace Uw a uliční akustika zůstávají samostatnými požadavky.
Venkovní stínění všech oken pokryje veškerou zasklenou plochu a bude spuštěno před osluněním, včetně uliční a bočních fasád. Značka, typ boxu a pohonu zůstávají volitelné; detail musí zachovat souvislou tepelnou izolaci, vzduchotěsnost a akustickou ochranu. Box se nevyřezává do nosného překladu nebo věnce. Větší otvory nebo provoz se zatažením stínění kvůli větru vyžadují přehodnocení letního komfortu; okamžitých 25 °C se mimo návrhové podmínky nezaručuje.

## 6. Akustická podmínka dodávky

Pro zvolenou polohu se předepisuje provozní akustický výkon **Lw ≤60 dB(A)** pro povolený topný, chladicí a TV provoz v noci. Pro sestavu **PUZ-SWM80YAA + ERSF-YM9E** výrobce uvádí **54 dB(A) ErP, 60 dB(A) maximum normálního provozu a 54 dB(A) redukovaný režim**. Hodnota 60 dB(A) se používá v kontrolním výpočtu; není odvozena z tlaku v 1 m. Tichý režim se pro níže uvedený výsledek nevyžaduje.

| Kontrolní bod | Příspěvek při přejímací mezi Lw 60 dB(A) |
|---|---:|
| Sousední RD, parcela 107 | 32.9 dB(A) |
| Sousední RD, parcela 102 | 32.8 dB(A) |

Výpočet zachovává geometrii, 3dB odraz a kontrolní body VYT-01; rezerva k přísnějšímu nočnímu kritériu 35 dB(A) je přibližně 2 dB. Výpočet používá doložené výrobcem deklarované maximum normálního provozu. Záznam nerozepisuje jednotlivé zimní, chladicí a odmrazovací zkušební body; tyto křivky se z něj nevytvářejí. Nejde o měření hluku skutečné instalace a nezahrnuje přenos vibrací ani součet s jinými zdroji.

## 7. Přejímka a návaznosti

- Montáž: přípojky, délky a tlakové ztráty v uvedených obálkách; neporušit nosné konstrukce. Izolace chladu souvislá a parotěsná včetně armatur. Rozsah potrubí ani schéma není náhradou zaměření a vytyčení prostupů.
- Zprovoznění: průtoky při všech otevřených i zavřených FCU, samostatně režim TV, chod obtoku a ochrany průtoku, místní regulace, kondenzát, hygienický cyklus a simulace proudových priorit s obnovením bez opakovaného spínání.
- Dodávka zásobníku a TV větve splní všechny projektové meze kapitoly 3; součástí jsou dolní patrona, snímání teploty a funkční hygienický režim. Dodávka TČ musí odpovídat sestavě a doložené emisní hodnotě 60 dB(A); případnou odchylku posoudí návrh před realizací.
- PENB: převzít roční potřebu a spotřebu energie včetně TV, hygienického dohřevu a chlazení; zvolený výrobek oken může být nahrazen doloženými návrhovými parametry. PENB sám nepředstavuje podrobný výpočet návrhové ztráty každé místnosti.
