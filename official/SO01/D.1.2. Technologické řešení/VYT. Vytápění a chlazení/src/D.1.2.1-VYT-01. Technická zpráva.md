# D.1.2.1-VYT-01. Vytápění a chlazení

## Technická zpráva

| Identifikační údaj | Hodnota |
|---|---|
| Stavba | RD Lažánky |
| Investor | Ing. Jiří Bobek |
| Autor návrhu | Ing. Jiří Bobek |
| Stupeň dokumentace | DSP – vytápění a chlazení |
| Datum | 7. 12. 2026 |
| Hl. ing. projektu | Ing. Josef Chovan |
| Zod. projektant | Ing. Josef Chovan |
| Katastrální území | Lažánky u Blanska, 679453 |
| Pozemky řešené stavební dokumentací | 105, 106/1, 103/2 |

Zpráva zachycuje zvolenou sestavu se šesti FCU, topnou vodou se spádem **40/35 °C** a požadavkem **20 °C ve vytápěných prostorech kromě koupelny, 25 °C v koupelně**. Zimní bilanci obsahuje VYT-02, aktualizované ověření zdroje, koncových jednotek a TV VYT-03 a orientační letní zátěž VYT-04. Investorem je zvolena jednofázová sestava LG THERMA V HU071MR U44 + HN091MR NK5, výkonová třída 7 kW při A7/W35; ztráta budovy se výběrem zařízení nemění. Přijata je koncepce vytápění horní chodby od přízemní FCU přirozeným prouděním otevřeným schodištěm a temperování vnitřního WC z okolních místností. Letní návrh počítá s venkovním stíněním všech oken. Hydraulické a regulační řešení, proudové priority a funkční požadavky výplní otvorů a stínění stanovuje příloha VYT-05. Roční energie naváže na PENB. Zásobník Quantum a jeho primární větev jsou specifikovány výkonovými, tlakovými a objemovými požadavky této dokumentace. Akustická kontrola používá běžný režim s katalogovým LWA 60 dB(A); prostorový výpočet pro posouzenou polohu jednotky dává 30,5 dB(A) u levého sousedního RD a 18,7 dB(A) před oknem pravého sousedního RD.

## 1. Úvod

Předmětem části D.1.2 – vytápění a chlazení je vytápění a letní chlazení rodinného domu tepelným čerpadlem vzduch–voda a šesti vodními ventilokonvektory. Součástí řešení je příprava teplé vody pro čtyři osoby v samostatném zásobníku o objemu 400 l.

Suterén nebude vytápěn. V obytných podlažích budou jedinými koncovými zařízeními ústřední otopné a chladicí soustavy fan-coily; podlahové vytápění ani další otopná tělesa nejsou součástí záměru. Kamna v obývacím pokoji budou sloužit k doplňkovému vytápění a nebudou hydraulicky propojena s tepelným čerpadlem.

## 2. Vstupní parametry a podklady

### 2.1. Popis objektu

Rodinný dům má suterén, přízemí a obytné podkroví. V přízemí jsou tři pokoje, koupelna a chodba se schodištěm. V podkroví se nachází obývací pokoj s kuchyňským koutem, chodba s umyvadlem a pračkou a samostatné WC. Suterén obsahuje skladovací a garážové prostory; S.05 je vytápěná a propojená s chodbami obytných podlaží otevřeným schodištěm.

Pro tepelnětechnický výpočet se použijí aktuální skladby konstrukcí, rozměry, výplně otvorů a vazby k nevytápěným místnostem S.01–S.04; S.05 je součástí vytápěného schodiště ze stavební části. Větrání s rekuperací tepla řeší samostatná část D.1.2 VZT; její návrhové průtoky a účinnost se zohlední při výpočtu tepelných ztrát. Fan-coily zajišťují úpravu teploty vnitřního vzduchu, přívod čerstvého vzduchu zajišťuje větrací soustava.

### 2.2. Návrhové podmínky

| Veličina | Zadání pro tento návrh |
|---|---|
| Lokalita | Lažánky; přesné určení staveniště podle stavební části |
| Výpočtová venkovní teplota pro vytápění | −15 °C, shodně s částí VZT |
| Vnitřní teplota při vytápění | 20 °C všude kromě koupelny, 25 °C v koupelně (místnost 0.05) |
| Vnitřní teplota při chlazení | 25 °C podle požadavku investora |
| Letní venkovní podmínky a návrhová vlhkost | +32 °C; orientační výpočet při venkovní RH 40/50/60 %, vnitřní 25 °C / 50 % RH; nejde o ověřenou klimatickou návrhovou dvojici |
| Suterén | Bez aktivního vytápění a chlazení; hlavní technická kontrola při +5 °C, citlivost při 0 a −15 °C; skutečná teplota není výpočtem stanovena |
| Počet uživatelů pro přípravu TV | 4 osoby |

### 2.3. Podklady

- Aktuální stavební půdorysy, řezy a skladby konstrukcí části D.1.1 a konstrukční podklady části D.2.
- Koordinační podklady částí D.1.2 ELE – elektroinstalace, D.1.2 ZTI – zdravotně technické instalace a D.1.2 VZT – řízené větrání.
- Zadání investora: sestava LG THERMA V, pět fan-coilů IVAR a jeden Reverso BT400, vytápění i chlazení, zásobník TV 400 l, vytápěná S.05 se schodištěm, studené místnosti S.01–S.04 a doplňková kamna.
- Výrobní podklady uvedené u příslušných zařízení níže.

Výstupy této profesní části tvoří tato technická zpráva a související výkresy:

- **D.1.2.1-VYT-02 – Zjednodušený výpočet tepelné ztráty.**
- **D.1.2.1-VYT-03 – Technické ověření vytápění a přípravy TV.**
- **D.1.2.1-VYT-04 – Orientační odhad letní chladicí zátěže.**
- **D.1.2.1-VYT-05 – Hydraulické a regulační řešení.**
- **D.1.2.2-VYT-01 – Vytápění a chlazení, půdorys 1.NP.**
- **D.1.2.2-VYT-02 – Vytápění a chlazení, půdorys 2.NP.**

Pro dopracování jsou základními normovými podklady [ČSN EN 12831-1 – výpočet tepelného výkonu pro vytápění](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=505721) a [ČSN EN 12828+A1 – navrhování teplovodních otopných soustav](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=96137). Navazující požadavky, použitelné změny a rozsah dalších norem se upřesní podle konečného provedení zařízení.

### 2.4. Výplně otvorů a venkovní stínění

Konkrétní výrobce oken ani stínicích boxů se nepředepisuje. Zachovávají se tyto funkční požadavky:

| Vlastnost | Požadavek |
|---|---|
| Celé okno včetně rámu, pro objednaný rozměr | **Uw ≤ 1,20 W/(m²·K)** |
| Všechna okna domu | Venkovní stínění celé zasklené plochy |
| Celé zavřené uliční okno včetně rámu | **Rw + Ctr ≥ 40 dB** |
| Vstupní dveře z vytápěného prostoru ven | **Ud ≤ 1,20 W/(m²·K)**, celé dveře včetně rámu |

**Solární faktor zasklení g ani kombinace skla a stínění gtot nemají stanovenou číselnou přejímací mez.** Pro orientační chladicí výpočet se používá g =0,60, podíl skla 75 % otvoru a činitel spuštěného venkovního stínění 0,35. Jde o výpočtové předpoklady, nikoli závazek při objednávce oken. VYT-04 obsahuje citlivosti pro g 0,50–0,65 a účinnost stínění vyjádřenou činitelem 0,25–0,50. Tepelný parametr Uw ani akustický parametr Rw +Ctr nejsou solárním faktorem.

Venkovní stínění se navrhuje na všech oknech domu. Chladicí bilance zahrnuje obytná podlaží; S.05 ani ostatní suterén se aktivně nechladí. Chodby 0.04 a 1.03 nemají po přesunu FCU vlastní těleso; pasivní předávání chladu ze sousedních místností není zárukou dosažení 25 °C v chodbách. Značka, typ boxu a pohonu zůstávají volitelné. Montáž zachová souvislou tepelnou izolaci, vzduchotěsnost a akustickou ochranu a nezasáhne nosný překlad ani věnec. Výpočet bez číselných přejímacích mezí neposkytuje neomezenou záruku 25 °C pro libovolné sklo či polohu lamel.

## 3. Základní koncepční řešení

Venkovní jednotka tepelného čerpadla bude umístěna na uliční straně domu v návaznosti na suterénní průčelí. Vnitřní hydraulický modul, samostatný zásobník TV i 51l vyrovnávací nádoba budou v chodbě 0.04 v přízemí. Hydrobox bude na zahradní straně krátké zesílené SDK stěny, čelem k zahradě; zásobník TV v nice mezi touto stěnou a příčkou koupelny, buffer nad zásobníkem na opačné straně podpůrné stěny.

Za hydraulickým modulem bude uzavřená dvoutrubková soustava s nuceným oběhem. Šest fan-coilů bude připojeno paralelně přes šestiokruhový rozdělovač se sběračem, vhodný pro topnou i chladicí vodu. Hydraulický návrh v kapitole 4.2 a příloze VYT-05 počítá s vestavěným čerpadlem, sériovou objemovou nádobou a diferenčním obtokem.

Soustava bude mít společný režim vytápění nebo chlazení. Jednotlivé místnosti budou regulovány samostatně, avšak dvoutrubkové zapojení neumožní současné vytápění jedné místnosti a chlazení jiné. Při požadavku na ohřev TV bude tepelné čerpadlo přepnuto do režimu nabíjení zásobníku; nastavení 55 °C, nabíjecí blok nejvýše 60 minut a následný prostorový interval nejméně 30 minut stanovuje VYT-05.

Společné prostory vytápí **IVAR.SL DC600 v S.05 pod horním ramenem suterénního schodiště**. Jednotka podle přijaté koncepce vytápí S.05 a chodby 0.04 a 1.03 přirozeným stoupáním a cirkulací teplého vzduchu v otevřeném schodišti. Místní bilanční kontrola při +20 °C uvnitř, −15 °C venku, +5 °C v nevytápěných suterénních místnostech a 0 °C v podloží vychází přibližně **1,16 kW** (se započtením vnitřního přestupu z teplejší koupelny; kontrola bez tohoto zisku asi 1,25 kW). Při vodě 40/35 °C má jednotka odhadovaný výkon 1,68 kW na střední rychlost; po dodatečné 15% výkonové srážce 1,42 kW. Zvolené seřízení a řízení zachová cirkulaci mezi podlažími; bilanční kontrola sama neurčuje rozložení teplot. Vnitřní WC 1.02 je obklopeno vytápěnými místnostmi a temperováno přestupem tepla z těchto prostorů; samostatné těleso se zde nenavrhuje. Jeho malá ztráta se bilančně přidává k obývacímu pokoji. Jde o zvolené návrhové předpoklady.

## 4. Zdroj tepla a chladu

### 4.1. Potvrzené tepelné čerpadlo

Investorem je potvrzena sestava **LG THERMA V Split 7 kW, venkovní HU071MR U44 + vnitřní hydrobox HN091MR NK5**. Jde o reverzibilní R32 split s chladivovým propojením; voda zůstává uvnitř domu. Venkovní jednotka je jednofázová 230 V. Jmenovitý výkon při A7/W35 je 7 kW; pro návrhový mráz se používá tabulkové maximum **5,83 kW při A−15/W40**, COP 2,06.

Hydrobox obsahuje čerpadlo, **8l expanzní nádobu** a elektrický dohřev **6 kW (2×3 kW), 1~230 V**. Pro hlavní jistič **3×32 A** je dohřev omezen na **3 kW**, přepínače SW2 **#6 ON / #7 OFF**. Druhý stupeň není povolen. Na společnou zpátečku se doplní **8l topná expanze**, celkem 16 l, s neuzavíratelným provozním spojením se zdrojem. Soustava má pojistný ventil 3 bar.

### 4.2. Hydraulické uspořádání

Chladivové propojení R32 je **3/8 + 5/8 palce**, navržené přes suterén v jednosměrné délce **nejvýše 10 m**, v rozsahu tovární náplně **1,5 kg**. Potrubí, izolace, zkouška těsnosti a vakuování se provedou podle návodu LG. Náplň se nezvyšuje. Změna trasy či množství chladiva musí zachovat požadavky na bezpečnost R32 a větrání prostoru.

#### 4.2.1. Průtok a dostupný tlak

Projektový průtok je **22,0 l/min = 1,320 m³/h**; při prostorovém provozu se zajistí nejméně **15 l/min**. Projektová horní provozní mez je 25 l/min, nikoli výrobcem uváděná absolutní mez. Z křivky čerpadla HN091MR při 100% nastavení se při 22 l/min konzervativně uvažuje **55 kPa externího tlaku**. Po vyvážení se zachová potřebný průtok a tlak.

LG požaduje nejméně **20 l aktivní vody s dostupným elektrickým dohřevem**, bez dohřevu 80 l. **51l buffer** a obtok zůstávají průtočné i při uzavření všech FCU. Proudové odlehčení proto neblokuje samostatně dohřev za běžícího kompresoru: odstaví celý zdroj; při povoleném zdroji je 3kW dohřev dostupný. Primární větev TV má samostatný konzervativní požadavek **34 l**, protože prostorový buffer obchází.

#### 4.2.2. Objemová nádoba a příprava TV

**Regulus PS 50 ZC, kód 21717, 51 l**, je sériově ve vratné prostorové větvi. Nádoba má hrdla G1, parotěsnou izolaci a rozsah 5–95 °C /4 bar; vyhovuje 40/35 i 7/12 °C v soustavě jištěné na 3 bar. Dva návarky slouží sériovému zapojení, ostatní se zaslepí. Celý 51l objem zůstává v oběhu při uzavření všech FCU.

**Caleffi 519500, G3/4, rozsah 10–60 kPa**, propojí prostorový přívod a vratný sběrač **před nádobou**. Výchozí otevření 35 kPa se seřídí s čerpadlem tak, aby otevřené větve dosahovaly tabulkových průtoků VYT-05 a při zavřených FCU zůstal průtok zdroje v dovoleném rozsahu přes 51l nádobu. Stupnice obtoku není tlakem při libovolném průtoku. Druhé čerpadlo a hydraulický oddělovač se neosazují.

Nádoba Ø480 ×579 mm je zavěšena v chodbě 0.04 nad zásobníkem TV, na straně krátké podpůrné SDK stěny obrácené k nice. Levá hrana nádoby je zarovnána s koncem 900mm stěny. Spodní / horní hrana je **1800 /2379 mm nad podlahou**, svislá mezera nad zásobníkem **100 mm**. Zesílený nosný rám stěny přenese zatížení hydroboxu i nejméně 89 kg naplněného bufferu a provozní zatížení. Montážní a servisní přístupy k armaturám zůstanou volné.

Přepínací ventil **ESBE VZD162, 43080400, G1, Kvs 6,0, 230 V SPST, IP40** vede buď do prostorové větve, nebo do spirály Quantum. Obě větve se vracejí do společné zpátečky až za prostorovou nádobou. Vratné větve mají nízkoodporové zpětné armatury proti nežádoucímu oběhu. Tím se při chlazení neochlazuje zásobník TV ani se při letním nabíjení TV neohřívá celý 51l buffer. Filtr a magnetický odlučovač zůstávají na společné zpátečce. VYT-05 obsahuje schéma včetně obtoku a oddělení TV.

Pro přípravu TV je navržen **QUANTUM Q7-400-WWM, 400 l, spirála 4,7 m²**, s projektovým průtokem primáru **1320 l/h**. Dodávka zásobníku a primární větve splní současně:

- tlakový odpor spirály **nejvýše 20 kPa při 1320 l/h**;
- vodní objem spirály **nejvýše 30 l** pro kontrolu expanze;
- efektivní přestup **UA nejméně 0,5 kW/K** v podmínkách výpočtového modelu VYT-03;
- aktivní vodní objem při samostatném nabíjení TV **nejméně 34 l**, včetně hydroboxu a primárního potrubí;
- primární trasu nejvýše **10 m celkem**, přívod + zpátečka, světlost **26 mm**.

Jde o **projektové požadavky na dodávku a instalaci**, nikoli o citaci katalogových měření. Při horní mezi odporu spirály, přepínacím ventilu a rezervě pro armatury vychází kontrolní cesta **38,7 kPa proti dostupným 55 kPa**. Horní objemová mez je zahrnuta do kontroly expanze v kapitole 9. Pitná voda 400 l ani odpojený prostorový buffer se nezapočítávají do aktivního primáru při nabíjení TV. Při zprovoznění se změří průtok a odzkouší samostatné nabíjení zásobníku.

#### 4.2.3. Potrubí a vyvážení šesti větví

Společné potrubí i větev SL1000 jsou vícevrstvé **32 ×3 mm**, světlost 26 mm; čtyři větve SL600 a Reverso jsou **20 ×2 mm**, světlost 16 mm, s kyslíkovou bariérou a přechody podle přípojek jednotek. Zesílení obývací větve vychází z letního průtoku. Konkrétní rozdělovač zůstává volitelný: šest větví, připojení DN25, provedení pro chlazení, měření/vyvažování 1–10 l/min na každé větvi a parotěsná izolace.

| Místnost | Výchozí otevřený průtok [l/h] | Kontrolní cesta [kPa] |
|---|---:|---:|
| 0.01 | 155 | 37.4 |
| 0.02 | 135 | 35.4 |
| 0.03 | 225 | 42.0 |
| 0.04 | 135 | 35.4 |
| 0.05 | 100 | 53.7 |
| 1.01 | 570 | 50.9 |

Součet nastavení **1320 l/h** odpovídá zdroji 22 l/min. Nejvyšší kontrolní cesta **53.7 kPa** je pod 55 kPa. Výpočet používá 20 m společných a 30 m každé větve (součty přívodu a zpátečky), 50 % potrubních odporů navíc na tvarovky, 10 kPa společného příslušenství, 10 kPa rozdělovače/vyvážení a zvlášť **4,84 kPa přepínacího ventilu**. U Reverso se konzervativně rezervuje 10 kPa výměník +10 kPa ventil při 100 l/h. Jde o dimenzační obálku; kratší skutečné trasy se vyváží regulačními šroubeními.

Bilanční zimní průtok při přesném spádu 5 K je asi **774 l/h** a není nastavením otevřených ventilů. Při větších tabulkových průtocích jsou skutečné zimní spády menší. Referenční páry 40/35 a 7/12 °C neurčují neměnnou zpátečku za každého zatížení. Při 1320 l/h přenese 5K spád asi **7,67 kW**; souběh maxima kompresoru a 3kW dohřevu může vyžadovat větší spád, nikoli automaticky stejných 5 K. VYT-05 kontroluje letní i zimní obálku větví, uzavření všech ventilů se ověří při zprovoznění.

#### 4.2.4. Referenční příslušenství a kompatibilita

Jde o návrh příslušenství ke koordinaci a objednání, nikoli o tvrzení, že je již součástí dodávky hlavních zařízení.

| Položka | Množství a referenční řešení | Ověření / podmínka |
|---|---|---|
| Oběh a expanze topné vody | Čerpadlo LG, expanze 8 l vestavěná + 8 l přídavná, pojistný ventil 3 bar | Bez dalšího čerpadla, společný neuzavíratelný návrat |
| Objemová nádoba | 1× Regulus PS 50 ZC, 51 l | Vhodná pro topení i chlazení; sériově ve vratné prostorové větvi |
| Diferenční obtok | 1× Caleffi 519500 | Zajistit průtok v projektovém rozsahu 15–25 l/min i při uzavřených jednotkách; zaizolovat i armaturu |
| Rozdělovač se sběračem | 1×, šest větví, společná připojení přibližně DN25 | Pro chlazení, s možností měření/vyvážení malých průtoků a parotěsnou izolací; konkrétní výrobek podle rozsahu průtoků |
| Ventilové sady FCU | 5× **IVAR.139, V20139**, 2cestný ventil s 230V elektrotermickou hlavicí a regulačním šroubením | Výrobce určuje pro SL/SLI; včetně izolace. Sada IVAR.661 je pro SLS a nenahrazuje ji |
| Reverso BT400 – ventil a regulace | 1× **Reverso IRC + V2AM**, dvoutrubkové provedení, sonda WATER | IRC/V2AM podle REV2007B, str. 31 návodu; mikrospínač požadavku přes relé, VYT-05; IVAR sada se nepoužije |
| Místní regulace | 5× **IVAR.644, ECA644II**, pro dvoutrubkový systém | Řízení DC motoru a 230V výstup Y1 pro uvedenou hlavici; běžný termostat pro třírychlostní AC motor není náhradou |
| Podlahové podpěry | 5 sad **IVAR.LC 0605, LC0605II** | Podpěry jsou samostatné příslušenství; model počítá s 80mm prostorem pod skříní |
| Ohřev TV – přepínání | ESBE VZD162, 43080400, G1, Kvs 6, 230 V SPST | Výstup LG pro třícestný ventil přes oddělovací relé, trvalé L a N podle ESBE |
| Ohřev TV – čidlo a řízení | LG PHLTA, čidlo PHRSTA0 | Jímka H 595 mm, patrona přes oddělovací relé, samostatný stykač a bezpečnostní termostat |
| Chlazení hydroboxu | Doplňková vanička LG PHDPC | Izolovaný gravitační odvod se spádem nejméně 1 % do koupelny |
| Pomocný dohřev TV | **1× Dražice TJ 6/4" – 2,5 kW, 230 V**, provozní a bezpečnostní termostat; osazení v dolní přírubě | Příruba určená výrobcem QUANTUM pro Q7-400-WWM se závitem G6/4, včetně těsnění a spojovacího materiálu; střed M 320 mm nad základnou, pro těleso délky 405 ±10 mm. Horní hrdlo N 895 mm zaslepit. Druhá patrona se neosazuje. Silový přívod přes stykač, ovládání výstup sady LG PHLTA pro tankový ohřívač; výkon patrony se nepřipojuje přímo k desce |
| Zabezpečení pitné vody | Redukce na předběžně 3 bar, zpětná armatura, pojistný ventil předběžně 6 bar, **pitná expanzní nádoba 25 l**, směšování TV proti opaření | Samostatný okruh pitné vody podle kap. 9; nespojovat s topnou expanzí 8 +8 l |
| Filtrace a servis | Magnetický odlučovač, předepsaný filtr, uzávěry, odvzdušnění, plnění a vypouštění | Dimenzovat na ≥1,320 m³/h a započítat skutečné odpory; záslepky, spojky a izolace podle montáže |
| Kondenzát | 6 odvodů FCU + odvod z vaničky hydroboxu | Gravitačně, případně čerpadla pouze podle skutečných výšek; kontrolovatelná ochrana proti zápachu a poruchové blokování chlazení |

### 4.3. Venkovní umístění

Jednotka LG THERMA V HU071MR U44 se uvažuje před východním uličním rohem domu, s výfukem směrem do ulice. Posouzená poloha středu jednotky je 1,00 m východně a 1,35 m před vnějším rohem nosného zdiva; spodní hrana je 100 mm nad místním terénem. Zadní hrana skříně je přibližně 1 m před dokončenou uliční fasádou.

Jednotka bude osazena na únosnou konstrukci s omezením přenosu vibrací do domu. Osazení musí umožnit proudění vzduchu, servis a odvod vody z odmrazování. Voda nebude odváděna na používané přístupové plochy. Montáž zahrne antivibrační uložení a pružné připojení.

#### 4.3.1. Výpočtové posouzení hluku u sousedních domů

Pro běžný provozní režim se používá katalogová hladina akustického výkonu **LWA = 60 dB(A)**. Jednoduchý odhad podle vzdálenosti při šíření do poloprostoru, **Lp(r) = LWA − 10 log10(2πr²)**, dává u obou sousedních domů přibližně **29 dB(A)**.

Podrobnější prostorový výpočet zahrnuje skutečné délky přenosových cest v uvažované geometrii, stínění domem a kamennou opěrnou stěnou a energetický součet přímého zvuku a odrazů od okolních pevných ploch. V běžném režimu vychází:

| Kontrolní místo | Odhad podle vzdálenosti [dB(A)] | Prostorový výpočet se stíněním a odrazy [dB(A)] |
|---|---:|---:|
| Levý sousední RD, parcela 102 – maximum kontrolních bodů před fasádou | přibližně 29 | **30,5** |
| Pravý sousední RD, parcela 107 – před jediným obytným oknem na přilehlé fasádě | přibližně 29 | **18,7** |

Kontrolní body jsou 2 m před fasádou. U pravého sousedního RD se posuzuje okno použité také pro posouzení stínění; plné části přilehlé fasády bez dalších otvorů do obytných místností se neuvažují jako samostatná chráněná místa. Zůstávají však součástí výpočtu odrazů a stínění. Zemní odraz je zahrnut již poloprostorovým šířením; k vypočteným odrazům se nepřidává další paušální 3dB přirážka.

Pro stacionární zdroj se podle § 12 a přílohy č. 3 NV č. 272/2011 Sb. uvažuje denní/noční limit 50/40 dB(A), při tónové korekci **45/35 dB(A)**. Vypočtený příspěvek v běžném režimu je u obou posuzovaných sousedních domů pod těmito limity i s tónovou korekcí.

#### 4.3.2. Vlastní pokoj 0.03 – zavřené akustické okno

Uliční okna mají **Rw + Ctr ≥ 40 dB za celé zavřené okno včetně rámu** v objednaném rozměru a provedení. Pokoj 0.03 je větrán mechanicky, proto může být při běžném provozu okno zavřené. Osazení, spáry a prostupy zachovají akustickou ochranu fasády.

Pro posouzenou polohu jednotky a běžný režim podle kapitoly 4.3.1 vychází nejvyšší venkovní příspěvek po ploše okna přibližně **41,0 dB(A)**. Při výpočtově uvažovaném účinném rozdílu venek–vnitř 40 dB za celou osazenou fasádu je vnitřní příspěvek přibližně **1 dB(A)**, pod kritériem 30 dB(A) i přísnějším 25 dB(A) s tónovou korekcí.

## 5. Otopné a chladicí plochy

Budou použity svisle osazené ventilokonvektory **IVAR.SL DC** s regulovatelnými ventilátory, v parapetním provedení vzhledově odpovídajícím radiátoru. Navržené řídicí moduly a připojovací sady jsou uvedeny v kapitolách 4.2 a 8.

### 5.1. Rozmístění a typy

| Označení | Místnost | Typ | Umístění |
|---|---|---|---|
| FCU-01 | 0.01 Pokoj 1 | IVAR.SL DC600 | U dělicí stěny pokojů, 750 mm od stěny zahradních pokojů |
| FCU-02 | 0.02 Pokoj 2 | IVAR.SL DC600 | Zrcadlově k FCU-01 |
| FCU-03 | 0.03 Pokoj 3 | IVAR.SL DC600 | Pod uličním oknem |
| FCU-04 | 0.05 Koupelna | Reverso BT400 | U stěny k pokoji 3, 80 mm od příčky s dveřmi |
| FCU-05 | 1.01 Obývací pokoj + KK | IVAR.SL DC1000 | Uliční strana střední stěny, východně od velkého otvoru |
| FCU-06 | S.05 Schodiště | IVAR.SL DC600 | U stěny k S.04 pod horním ramenem suterénního schodiště; slouží také chodbám 0.04 a 1.03 |

Celkem **4× SL600, 1× SL1000, 1× Reverso BT400**. Koupelnová jednotka je zvolena v provedení dle návodu **MIU.REBATH.015.22**: skříň **565 × 1100 × 122 mm** (šířka × výška × hloubka), celková hloubka s držáky ručníků **156 mm**, krytí **IPX4 pro koupelnové použití**. Model zahrnuje celý tento obal. Jednotka visí u stěny k pokoji 3, spodní hrana je **200 mm nad hotovou podlahou**; boční prostor je nejméně 80 mm a odstup nad jednotkou nejméně 200 mm. Jednotka je u dveřní příčky s odstupem 80 mm; dveře koupelny se otevírají ven do chodby. Pravostranné hydraulické přípojky jsou G 3/4, odvod kondenzátu 16 mm. Montážní přístupy k filtrům, armaturám a kondenzátu zůstanou volné.

### 5.2. Katalogové údaje a koordinace rozměrů

| Typ | Šířka × výška bez nožek × hloubka [mm] | Topný výkon [kW] | Celkový / citelný chladicí výkon [kW] |
|---|---|---:|---:|
| SL DC 600 | 1 135 × 579 × 129 | 3,02 | 2,81 / 2,11 |
| SL DC 1000 | 1 535 × 579 × 129 | 4,32 | 3,71 / 2,90 |
| Reverso BT400 | 565 × 1100 × 122; s držáky hloubka 156 | 0,72 / 1,10 / 1,45 nízko/středně/max. při vstupu 50 °C / místnosti 20 °C | 1,20 celkový / 0,89 citelný na standardním maximu při 7/12 °C a 27 °C / 47 % RH |

Hodnoty IVAR platí pro vodu 45/40 °C a vzduch 20 °C; chladicí pro vodu 7/12 °C a vzduch 27 °C suchého / 19 °C vlhkého teploměru. Pro požadovaných 25 °C v létě je nutný přepočet.

Katalogové výkony nejsou tepelnými ztrátami místností. **Nízké otáčky jsou provozním cílem v pokojích 0.01–0.03. Chodba, koupelna a obývací pokoj mohou využívat vyšší otáčky podle potřebného výkonu.** Při návrhu se doloží výkon při skutečných teplotách a průtoku vody pro takto stanovené provozní režimy. Součet katalogových výkonů jednotek neurčuje potřebný výkon tepelného čerpadla.

Příloha VYT-03 používá vodu **40/35 °C**, místnosti **20 °C** a koupelnu **25 °C**. Odhad LMTD pro IVAR při 20 °C dává maximum 2,34 kW pro SL600 a 3,35 kW pro SL1000; referenční nízká rychlost SL600 asi 0,931 kW a střední rychlost SL1000 asi 2,187 kW. Shoda dodávky IVAR s referenčními výběrovými údaji a skutečný průtok se ověří při objednání a vyvážení.

**Pokoje 0.01–0.03 při vytápění:** při −15 °C venku, 20 °C uvnitř a vodě 40/35 °C vychází nízká rychlost SL600 přibližně 931 W, po dodatečné 15% výkonové srážce **791 W**. Potřeby pokojů jsou při suterénu +5 °C přibližně **552 /552 /578 W**, při hypotetickém suterénu −15 °C **631 /631 /674 W**. Zimní kontrola nízké rychlosti tedy ve všech třech pokojích vychází s rezervou. Srážka je výpočtovou rezervou; shoda skutečné dodávky IVAR s referenčním nízkorychlostním bodem INNOVA a skutečný průtok zůstávají přejímacími podmínkami.

**Koupelna 0.05 má čistou plochu 3,41 m² a při 25 °C potřebuje přibližně 0,37 kW při suterénu +5 °C a 0,39 kW při −15 °C.** Zahrnut je prostup obálkou, dohřev 60 m³/h přestupního vzduchu z 20 na 25 °C (102 W) a konzervativní přestup přibližně 130 W do sousedních 20°C prostor a horního podlaží. Tento vnitřní přestup se současně odečte jako tepelný zisk sousedních místností, takže se do ztráty celého domu nepřičítá podruhé. Dodatečné zpětné získání tepla z teplejšího koupelnového odtahu se nezapočítává.

Reverso BT400 při **40/35/25 °C** podle odhadu z vlastních referenčních dat poskytne **0,26–0,33 kW nízko, 0,40–0,51 kW středně a 0,53–0,67 kW na standardním maximu**, bez 150W elektrického panelu. Pro nejchladnější dny se proto počítá s vyššími otáčkami; nejnižší otáčky nejsou návrhovým režimem při požadavku 25 °C. Výchozí průtok 100 l/h zůstává. Jde o odhad LMTD s exponentem 1–1,3, nikoli o nově certifikovaný výrobkový bod. Hluk Reverso podle návodu je 19,1/26/34 dB(A) v 2 m nízko/středně/max. akustický tlak není hladinou v libovolném místě místnosti.

V obývacím pokoji je navržena jediná jednotka SL 1000 na uliční straně střední nosné stěny, východně od velkého otvoru. Na úseku dlouhém 1755 mm je skříň široká 1535 mm vystředěna s odstupem 110 mm na obou koncích. Jídelní stůl včetně židlí má od čela FCU odstup 450 mm. Mezi zahradními okny se další jednotka neumisťuje.

Pro nejchladnější dny investor připouští provoz obývacího pokoje s vyššími a hlučnějšími otáčkami ventilátoru nebo doplňkové vytápění kamny na kusové dřevo. Závazným zimním zadáním je +20 °C, v koupelně +25 °C. Dřívější porovnání +25 °C ve všech místnostech není návrhovým stavem. Kamna zůstávají ručně obsluhovaným doplňkovým zdrojem; toto provozní rozhodnutí nenahrazuje automatické řízení elektrického dohřevu tepelného čerpadla.

Hydrobox je na zahradní straně krátké zesílené SDK stěny délky **900 mm v chodbě 0.04**, čelem k zahradě. Spodní / horní hrana je **1360 /2210 mm nad hotovou podlahou**; ke spodku nosného stropu zbývá **415 mm**; nad jednotkou se zachová nejméně 300 mm. Před jednotkou se vyhradí servisní prostor alespoň 600 mm a přístup ke spodním přípojkám. Kruhový zásobník TV Ø710 mm je na opačné straně této stěny, v **1000mm nice** u schodišťové stěny; umyvadlo je v koupelně, mimo půdorys hydroboxu. Buffer je nad zásobníkem podle kapitoly 4.2. Zásobník používá spodní anodu v revizní přírubě; horní druhá anoda je podle návodu volitelná a neosazuje se. Přístup ke spodní přírubě se zachová i při osazení dolní topné patrony. FCU společných prostor je pod horním ramenem suterénního schodiště v S.05.

### 5.3. Návrhové teploty vody

| Režim | Přívod / zpátečka | Podmínky |
|---|---|---|
| Vytápění | **40/35 °C** | Venku −15 °C, místnosti 20 °C, koupelna 25 °C |
| Chlazení | **7/12 °C** | Interiér 25 °C; venku +32 °C; orientační vlhkostní varianty podle VYT-04 |

Topná voda se řídí ekvitermně; 40/35 °C je návrhový stav, nikoli celoroční konstantní teplota. V mírnějším počasí přívod klesá při respektování blokace ventilátorů při nedostatečně teplém výměníku. Investorem je zvolen LG THERMA V výkonové třídy 7 kW; při A−15/W40 má tabulkové maximum 5,83 kW. Přesný výkon FCU, tichý provoz a přijatá koncepce temperování místností bez těles se zohledňují při zprovoznění.

Příprava TV používá vlastní vyšší teplotu podle nabíjení zásobníku, nikoli 40/35 °C. V létě se zdroj přepíná mezi chlazením a ohřevem TV. Chladicí výkon musí být porovnán s celkovou zátěží včetně vlhkosti, citelný výkon jednotlivých FCU s místní citelnou zátěží. Provoz 7/12 °C vyžaduje funkční odvodnění a parotěsnou izolaci všech studených částí.

## 6. Potrubní rozvody a kondenzát

### 6.1. Vodní okruh

Přívodní a vratné potrubí povede z hydroboxu k rozdělovači a jednotlivým jednotkám a stoupacím vedením do podkroví. Předběžné dimenze jsou v kapitole 4.2.3; přesné trasy, prostupy a vyvážení se doplní po stanovení zátěží a skutečných délek. Silné šipky ve stávajících výkresech vyjadřují propojení zařízení, nikoli skutečnou trasu potrubí.

Potrubní systém a armatury musí být vhodné pro střídavé vytápění a chlazení. U jednotek budou přístupné uzavírací a regulační prvky umožňující hydraulické vyvážení a samostatný servis. Uložení potrubí se navrhne s ohledem na dilataci, ochranu konstrukcí a omezení přenosu hluku.

### 6.2. Chladivové propojení

Chladivové propojení R32 je **3/8 + 5/8 palce**, navržené přes suterén v jednosměrné délce **nejvýše 10 m**, v rozsahu tovární náplně **1,5 kg**. Potrubí, izolace, zkouška těsnosti a vakuování se provedou podle návodu LG. Náplň se nezvyšuje. Změna trasy či množství chladiva musí zachovat požadavky na bezpečnost R32 a větrání prostoru.

### 6.3. Odvod kondenzátu z fan-coilů

Odvod kondenzátu je koncepčně navržen **gravitačně** od všech šesti jednotek těmito trasami:

| Jednotka / místnost | Navržená trasa |
|---|---|
| FCU-01 / 0.01 Pokoj 1 | Prostup stropem nad suterénem do 1.PP; dále suterénem do S.04 k napojení na vnitřní kanalizaci |
| FCU-02 / 0.02 Pokoj 2 | Prostup stropem nad suterénem do 1.PP; dále suterénem do S.04 k napojení na vnitřní kanalizaci |
| FCU-03 / 0.03 Pokoj 3 | Přes nejbližší stěnu do koupelny 0.05 a zde napojení na kanalizaci |
| FCU-04 / 0.05 Koupelna | Místní napojení na kanalizaci v blízkosti odvodu sprchy |
| FCU-05 / 1.01 Obývací pokoj + KK | Prostup stropem mezi obytnými podlažími do chodby 0.04; dále chodbou do koupelny 0.05 k napojení na kanalizaci |
| FCU-06 / S.05 Schodiště | Prostup stěnou do S.04 a gravitačně ke kanalizaci; napojení s ochranou proti zápachu |

Jde o určení tras a míst napojení pro koordinaci profesí, nikoli zaměření každého kolena nebo potvrzení provedených prostupů. Čerpadla kondenzátu se v této koncepci nepředepisují. Vodorovné úseky se provedou se souvislým spádem; pro IVAR nejméně **3 %**, pro Reverso BT400 podle jeho montážních pokynů. Při dopracování se ověří výšky odtokových hrdel a přípojek, potřebný spád, dimenze a možnost čištění. Prostupy stropy se koordinují s nosnými prvky.

Napojení v koupelně a v S.04 bude chráněno proti pronikání zápachu z kanalizace i při sezónním provozu chlazení. Blízkost sprchy určuje oblast napojení, nikoli nechráněné připojení do odpadního potrubí. Průchodnost a odtok se při uvedení do provozu ověří zkouškou.

Odvod kondenzátu z doplňkové vaničky **LG PHDPC**, povede od hydroboxu v chodbě 0.04 k napojení na kanalizaci v koupelně 0.05, s odpovídající ochranou proti zápachu. Trasa zachová gravitační spád a přístup pro čištění. Trasy a návaznosti se převezmou do kanalizační části; detailní instalační rozměry se stanoví při dopracování. Voda z odmrazování venkovní jednotky bude řešena samostatně s ochranou před zamrzáním a bez namrzání přístupových ploch.

Větrací jednotka **HERU 100 T EC-y2 v S.05** má rotační výměník a standardní odvod kondenzátu se u ní nenavrhuje. Chladné venkovní potrubí a další větve vedené v odlišných teplotních podmínkách vyžadují parotěsnou izolaci, aby se na nich voda nesrážela. Kanalizace v sousední S.04 je využitelná pro případný potřebný odvod, ale nenahrazuje šest odvodů od chladicích jednotek v obytných místnostech. VZT nemá samostatný vodní chladič vytvářející další kondenzát.

## 7. Příprava teplé vody

Pro čtyři uživatele je potvrzen samostatný nepřímotopný zásobník pitné teplé vody **QUANTUM Q7-400-WWM**, umístěný v chodbě 0.04 v přízemí v nice mezi koupelnovou a krátkou podpůrnou příčkou. Zásobník má velkoplošný výměník pro ohřev tepelným čerpadlem; není akumulační nádobou pro vytápění místností.

| Parametr zásobníku | Hodnota |
|---|---|
| Typ / kód výrobce | QUANTUM Q7-400-WWM / 860061 |
| Objem vody podle výrobkového listu | 400 l |
| Průměr včetně izolace / výška | 710 / 1 670 mm |
| Plocha výměníku | 4,7 m² |
| Statická tepelná ztráta podle energetického štítku | 66 W, tj. 1,584 kWh za 24 h ve zkušebních podmínkách |
| Energetická třída | B |
| Hmotnost prázdného zásobníku | 150 kg |
| Povrch ve styku s pitnou vodou | Smalt; ochrana hořčíkovou anodou |
| Izolace | Pevná PUR izolace 50 mm, vnější PVC plášť |
| Pomocný elektrický ohřev | Jediná TJ 6/4" 2,5 kW v dolní přírubě M (320 mm), přes přírubu QUANTUM se závitovým otvorem; horní hrdlo N (895 mm) zaslepeno |

Statická ztráta je katalogový údaj pro energetický výpočet, nikoli předpověď skutečné celoroční spotřeby. Osazení vychází z výkresové části; pro připojení, čištění a výměnu anody se ověří servisní prostor podle návodu výrobce.

Přepínání mezi ohřevem zásobníku a prostorovou soustavou zajišťuje ESBE VZD162 podle hydraulického schématu. Časová a výkonová bilance je zpracována ve VYT-03 pro níže uvedený odběr a projektové parametry výměníku; příprava TV zahrnuje dokončení ohřevu dolní elektrickou patronou.

Navržené normální nastavení zásobníku TV je **55 °C**, obnovení ohřevu při poklesu o 5 K. Nabíjecí blok kompresorem nejvýše 60 minut, po něm nejméně 30 minut prostorového provozu. Dolní patrona může dokončovat ohřev při topení/chlazení, pokud jej povolí proudová priorita. Za mrazu se v technické bilanci počítá s dokončením 50→55 °C patronou.

**Hygienický cyklus: 65 °C jednou za 7 dní, výdrž 30 minut, maximální doba 5 hodin**, výchozí začátek 01:00. Na výstupu TV se osadí směšování proti opaření na 45 °C. Zprovoznění ověří prohřátí spodní části zásobníku, nastavení dolní patrony a čidel; odložený či nedokončený cyklus se nesmí vykázat jako úspěšný. Výchozí provozní termostat patrony musí umožnit dosažení 65 °C, nezávislý bezpečnostní omezovač zůstane aktivní. Při nedokončení se vyhlásí porucha a cyklus se zopakuje v nejbližším volném okně. Ohřev 400 l z 55 na 65 °C představuje **4,65 kWh**, nejméně **1,86 h** při 2,5 kW před výdrží a dalšími ztrátami. Nastavení se provede v regulaci LG, nejde o potvrzení již změřené účinnosti hygienického cyklu.

**Cirkulace TV se nenavrhuje**; krátké větve budou tepelně izolované. Zabezpečení pitné vody a pojistné odvody navazují na část ZTI. Běžný ohřev zajišťuje především TČ; samostatná 2,5kW patrona by denních 12,05 kWh energeticky dodala nejméně za **4,82 h**, což je kontrola zálohy nezávislá na odhadované charakteristice spirály, nikoli garance okamžité dostupnosti a využitelného objemu TV. Roční energie zahrne dohřev i hygienické cykly.

Ohřev celých 400 l z 10 na 55 °C představuje přibližně **20,9 kWh**. Při hypoteticky stálém výkonu 7 kW by minimální čas byl asi 3,0 h; skutečný přenos spirálou ke konci klesá a při návrhovém mrazu není k dispozici celý jmenovitý výkon. Studený start není běžný denní odběr.

Investor potvrdil **300 l/den smíchaných na 40 °C** pro čtyři osoby, studenou vodu 10 °C. Odběr vyžaduje 10,47 kWh/den, se štítkovou ztrátou zásobníku **12,05 kWh/den** bez rozvodů. Ideálních 400 l při 55 °C odpovídá 600 l při 40 °C; skutečný využitelný objem závisí na stratifikaci, čidle a regulaci.

Při A−15/W55 má LG maximum **5,32 kW**. Ideální dodání 12,05 kWh trvá nejméně **2,26 h/den** bez omezení výměníkem. Také při přerušení prostorového topení vychází idealizovaná denní bilance bez prostorového deficitu; přesné nabití závisí na teplotách, průtoku a spirále.

VYT-03 počítá konečný přestup do úplně promíchaných 400 l pro **dolní návrhovou mez UA =0,5 kW/K** a porovnává vyšší hodnoty až 1,5 kW/K. Jde o výpočtový model časové bilance. Za mírného počasí se používá tabulkový bod A7/W60, maximum **7,0 kW**; v návrhovém mrazu A−15/W55, **5,32 kW**, s nabitím na 50 °C. Dokončení celého idealizovaného objemu 50→55 °C představuje 2,33 kWh, tedy asi **0,93 h patronou 2,5 kW**. Bod A−15/W60 tabulka neuvádí a nepředpokládá se. Při 55 °C v celém zásobníku a stejně teplém přívodu je přenos nulový. Výsledné časy citlivosti jsou uvedeny ve VYT-03.

Jde o odhadový scénář: skutečné rozvrstvení, čidla, teplotní obálka LG, tlakový odpor a UA mohou časy změnit. 150W elektrický panel Reverso BT400 s ohřevem TV nesouvisí. Výrobní podklad Quantum výslovně umožňuje TJ6/4 také v účelové přírubě se závitovým otvorem. Navrhuje se **pouze jedna 2,5kW patrona v dolní kontrolní přírubě M**, jejíž střed je **320 mm nad základnou zásobníku**. Dodá se příruba určená výrobcem QUANTUM pro Q7-400-WWM se závitem G6/4, odpovídajícím těsněním a spojovacím materiálem pro zvolenou TJ délky **405±10 mm**. **Horní hrdlo N ve výšce 895 mm se zaslepí; druhá patrona se neosazuje.** Tepelné čerpadlo zůstává hlavním zdrojem přes velkoplošný výměník. Dolní patrona zajišťuje pomocný ohřev a zálohu a umožňuje přirozeným prouděním ohřívat větší část nádrže. Zapojení a řízení se koordinují s LG PHLTA, čidlem PHRSTA0 a oddělovacím stykačem patrony. Dolní poloha sama neprokazuje teplotu v nejnižší části zásobníku; čidla ve výškách 595 a 1135 mm a účinné prohřátí při hygienickém cyklu se nastaví a ověří při zprovoznění. Vestavěný 6kW jednofázový dohřev hydroboxu a 2,5kW patrona pitné vody jsou různá zařízení.

Patrona může ohřívat TV v době, kdy kompresor opět vytápí dům. Provedou se časová omezení a přestávky nabíjení podle regulace LG.

## 8. Měření a regulace

Pět IVAR používá **ECA644II +V20139**, Reverso BT400 **IRC +V2AM** s vodní sondou WATER podle schématu REV2007B, str. 31 návodu MIU.REBATH.015.22. Místní nastavení teploty je ruční; udržování automatické. Zimní požadavek 20 °C, v koupelně 25 °C; letní 25 °C. Sezóna se ručně zvolí shodně v regulátoru LG a na místních ovladačích; individuální automatické přepínání topení/chlazení se nepoužije.

Výchozí ekvitermní křivka **40 °C při −15 °C /36 °C při +15 °C** zachovává spouštěcí teplotu ventilátoru Reverso nad 35 °C. Regulace nesmí snižováním přívodu nechtěně vyřadit koupelnové topení; alternativou je konstantních 40 °C. Chlazení pracuje s přívodem 7 °C, referenční zpátečkou 12 °C. FCU odvlhčují při kondenzaci, samostatná aktivní regulace vlhkosti se nepředepisuje.

LG řídí teplotu vody; místní ovladače otevírají vlastní ventily FCU. Při uzavření všech FCU zůstává průtok obtokem přes 51l buffer. CN_EXT se vyhradí pro proudové priority, takže pokojové termostaty neblokují přípravu TV a ochranné funkce. Napěťové výstupy FCU se vzájemně nespojují ani nepřivádějí na vstupy LG.

Napěťové výstupy Y1 se mezi jednotkami nepropojují a nepřivádějí se na vstupy LG. Vstupy CP IVAR se vyhradí samostatným kontaktům poruchy kondenzátu, nikoli sezónnímu přepínání; jejich paralelní propojení se nepoužije. Porucha kondenzátu odstaví postiženou jednotku, odebere její požadavek a samostatným relé zajistí uzavření jejího vodního ventilu. U Reverso samotný opožděný CONTACT nestačí jako jediná ochrana. Činnost ostatních jednotek může pokračovat. VYT-05 stanovuje funkční propojení, rozhraní a přejímací zkoušky.

Pro zásobník TV se použije **LG PHLTA s čidlem PHRSTA0** v dolní jímce H ve výšce 595 mm; horní jímka F 1135 mm slouží kontrolnímu měření. Výstup LG pro třícestný ventil řídí oddělovací relé a pohon **ESBE VZD162, G1, Kvs 6, 230 V SPST**; N a trvalé L pohonu se zapojí podle jeho návodu. Výstup tankového ohřívače sady PHLTA ovládá přes oddělovací relé a povolení proudové priority samostatný stykač dolní 2,5kW patrony. Patrona má provozní i nezávislý bezpečnostní termostat; její výkon se nepřipojuje přímo k řídicí desce. Čidla a nízkonapěťové signály se oddělí od silových obvodů.

Doplňkovým zdrojem jsou navržena **HAAS+SOHN PISA RLU** na kusové dřevo, bez teplovodního výměníku, v poloze podle půdorysu 2.NP. Technický list uvádí jmenovitý výkon Pnom 5,0 kW, rozměry šířka × hloubka × výška 460 × 488 × 1441 mm, kouřovod Ø 150 mm a minimální tah 12 Pa. Minimální odstupy od hořlavých materiálů jsou 200 mm vzadu, 300 mm po stranách a 800 mm vpředu i ke stropu.

Spaliny bude odvádět **Schiedel ABSOLUT**; kamna budou mít těsný externí přívod spalovacího vzduchu. Konečný průměr a provedení komína, napojení kouřovodu a trasa přívodu vzduchu se ověří pro tuto sestavu. Ochrana podlahy a přesné osazení budou koordinovány s PBŘ, návody výrobců a větráním. Místní regulace umožní při provozu kamen omezit dodávku tepla příslušným fan-coilem, aniž by se zrušila potřeba vytápění ostatních místností.

## 9. Expanzní a pojistná zařízení

Topný/chladicí okruh má **8l vestavěnou a 8l přídavnou expanzní nádobu**, celkem **16 l**. Přídavná nádoba je na společném návratu, s neuzavíratelným provozním spojením se zdrojem. Předtlak výchozí 1 bar, plnicí přetlak 1,5 bar, nejvyšší pracovní přetlak 2,5 bar; přijímaný objem při těchto podmínkách je **6,86 l**. Kontrola zahrnuje horní projektový objem spirály TV 30 l a 10l rezervu včetně nezapočteného objemu hydroboxu; aktuální výpočet obsahuje VYT-03. Pojistný ventil topného okruhu je 3 bar. Výška uzavřeného okruhu se nepřičítá k odporu čerpadla.

Na studeném přívodu zásobníku TV je samostatná **25l pitná expanze**, zpětná armatura a pojistná skupina. Výtok pojistných ventilů se odvede bezpečně a viditelně; uzávěry nesmějí odpojit pojistné zařízení od chráněného objemu.

## 10. Izolace, voda v soustavě a provozní údržba

Vodní rozvody používané pro chlazení budou souvisle izolovány proti kondenzaci včetně armatur, spojů a detailů závěsů. Izolace musí mít uzavřenou parotěsnou vrstvu; v obytných prostorech se použije výchozí tloušťka nejméně 19 mm, v nevytápěném suterénu nejméně 25 mm, uzavřená buněčná struktura, λ ≤0,036 W/(m·K). Skutečné provedení musí při 7 °C vodě zachovat povrch nad rosným bodem v prostředí vedení; zvýšená vlhkost může vyžadovat silnější izolaci. Izolují se rovněž přívody k jednotkám podle montážních pokynů.

Před napuštěním se okruh vyčistí a propláchne. Kvalita plnicí vody a případné přísady budou odpovídat požadavkům všech připojených zařízení. Druh a dávkování chemických přípravků se neurčuje bez ověření jejich slučitelnosti.

Po instalaci se provedou předepsané zkoušky těsnosti, odvzdušnění, hydraulické vyvážení a funkční zkoušky vytápění, chlazení, odvodu kondenzátu a přípravy TV. Nastavení a skutečné průtoky budou zaznamenány. Provozní údržba zahrne filtry, výměníky, drenáže, armatury a kontrolu tlakových poměrů.

## 11. Požadavky na související profese

### 11.1. Stavební část

- Koordinovat podpory venkovní jednotky, kotvení hydroboxu a únosnost podlahy pod naplněným zásobníkem TV.
- Připravit a utěsnit prostupy, vedení do podkroví a přístupné servisní prostory.
- Aktualizovat skutečné rozměry zařízení a ověřit odstupy od oken, nábytku, dveří a sanitárních předmětů.
- Vyřešit samostatné osazení kamen, spalinovou cestu a přívod spalovacího vzduchu v příslušné části dokumentace.

### 11.2. Elektrická koordinace

Navržený hlavní jistič je **3×32 A**. Venkovní jednotka LG je **230 V na L3**, nejvýše **15,7 A**, doporučené jištění **20 A**, přívod 3×4 mm². Vnitřní elektronika a čerpadlo mají rezervu **0,6 A na L3**; propojení jednotek je podle návodu LG. Záložní ohřívač má samostatný přívod **230 V na L2**, povoleno pouze **3 kW**, asi **13,1 A**, B16, CYKY-J 3×4 mm². Plných 6 kW se nepovoluje. Jediná dolní patrona TV **2,5 kW na L1**, asi **10,9 A**, má vlastní přívod a stykač. Oddělené přívody a ochrany stanoví ELE.

Proudové řízení měří True-RMS proud všech fází v rozsahu nejméně 0–50 A, s obnovou do 1 s. Při překročení **30 A po 1 s** na kterékoli fázi odloží patronu TV. Trvá-li po jejím odložení proud nad **31 A po 2 s**, odebere přes bezpotenciálové oddělovací relé povolení vstupu **LG CN_EXT**, nastaveného na **Simple operation: rozepnuto OFF, sepnuto ON**. Vstup je nízkonapěťový a nesmí na něj být přivedeno 230 V. Odstavuje se provoz zdroje, nikoli síťové napájení kompresoru či elektroniky. Ochranné funkce výrobce a doběhy zůstávají zachovány.

Zdroj se znovu povolí nejdříve po 10 minutách odstavení a 120 s stabilní rezervy: k proudům při odstaveném zdroji se přičte rezerva **L1: 0 A; L2: 13,1 A; L3: 16,3 A** a součet nesmí na žádné fázi překročit **28 A**. Patrona TV na L1 se připustí až po povolení zdroje a rezervě pro dalších **10,9 A na L1** do 28 A po dobu 120 s. Měřené proudy již běžících zařízení se neodečítají odhadem. Při povoleném zdroji je dostupný jeho omezený 3kW dohřev i pro odmrazování. Při poruše priorit se zablokuje patrona TV a vyhlásí porucha. Běžné zásuvky, osvětlení, ČOV a větrání se neodpojují. Řízení neřeší libovolný souběh všech domácích spotřebičů.

Pro zásobník TV se použije **LG PHLTA s čidlem PHRSTA0** v dolní jímce H ve výšce 595 mm; horní jímka F 1135 mm slouží kontrolnímu měření. Výstup LG pro třícestný ventil řídí oddělovací relé a pohon **ESBE VZD162, G1, Kvs 6, 230 V SPST**; N a trvalé L pohonu se zapojí podle jeho návodu. Výstup tankového ohřívače sady PHLTA ovládá přes oddělovací relé a povolení proudové priority samostatný stykač dolní 2,5kW patrony. Patrona má provozní i nezávislý bezpečnostní termostat; její výkon se nepřipojuje přímo k řídicí desce. Čidla a nízkonapěťové signály se oddělí od silových obvodů.

## 12. Technické údaje a tepelná bilance

| Parametr | Hodnota / stav |
|---|---|
| Koncové jednotky | 6: 4× IVAR.SL DC600, 1× IVAR.SL DC1000, 1× Reverso BT400 |
| Zdroj | LG THERMA V HU071MR U44 + HN091MR NK5, 7 kW při A7/W35; 1~230 V, 6kW dohřev omezen na 3 kW; přívod domu 3×32 A |
| Vnitřní teploty | V zimě 20 °C, koupelna 25 °C; v létě 25 °C |
| Voda prostorového okruhu | **40/35 °C topení; 7/12 °C chlazení** |
| Zásobník TV / uživatelé | QUANTUM Q7-400-WWM, 400 l / 4 osoby |
| Suterén | S.05 vytápěná, ostatní místnosti nevytápěné; referenčně +5 °C, citlivost 0 a −15 °C |
| Zimní venkovní teplota | −15 °C |
| Návrhově korigovaná ztráta | **4,96 kW** při studeném suterénu +5 °C; 5,09 kW při 0 °C; 5,49 kW při −15 °C |
| Výkon TČ A−15/W40 | **5,83 kW tabulkové maximum**; rezerva **0,87 kW** při suterénu +5 °C |
| Letní odhad +32 °C / RH 50 % | Stínění všech oken, nezávazný předpoklad g 0,60 /činitel 0,35: **4,28 +1,72 =6,00 kW** |
| Chladicí výkon TČ | Reference A35/W7 **7,00 kW**; proti odhadu 6,00 kW rezerva 1,00 kW. Interpolované maximum A32/W7 **7,14 kW**, podmíněno pracovním bodem |
| Průtoky / tlaková cesta | Zdroj 1320 l/h; šest otevřených větví 1320 l/h; kontrolní cesta 53,7 kPa proti dostupným 55 kPa, VYT-05 |
| Vodní objem | FCU 6,84 l (IVAR 6,32 + Reverso 0,52); Regulus PS50ZC 51 l; horní kontrolní objem uzavřené soustavy 154,5 l; při nabíjení TV aktivní objem nejméně 34 l |
| TV | 55 °C, odběr 300 l/den při 40 °C, asi 12,05 kWh/den včetně štítkové ztráty; jediná dolní 2,5kW patrona jako pomoc při souběhu vytápění |
| Roční potřeba tepla a elektřiny | Navazuje na samostatný PENB; zde se roční energie neodhaduje z návrhového výkonu |

### 12.1. Zimní ověření

VYT-02 používá deklarované λ a teploty 20 °C, v koupelně 25 °C: asi **5,37 kW** při studeném suterénu −15 °C a **4,86 kW** při +5 °C. VYT-03 s návrhovými korekcemi λ dává **5,49 /4,96 kW** pro stejné teploty studené části. S.05 je v obou případech vytápěná na 20 °C. Při studené části +5 °C připadá na S.05 **0,54 kW**, přízemí **2,39 kW** a podkroví **2,03 kW**. Vnitřní přestupy z koupelny se v součtu vyrovnají. Výsledky nejsou garancí při jiné infiltraci, účinnosti větrání či tepelných mostech.

Pokoje a koupelna mají vlastní FCU. Společný SL600 v S.05 vytápí S.05 a obě chodby přirozeným prouděním otevřeným schodištěm; WC je temperováno okolními místnostmi. Denní ohřev TV spotřebuje ideálně asi 2,11 h při A−15/W55, avšak skutečný přenos spirálou a dokončení na 55 °C závisí na dodávce. Automatická pomoc zůstává dostupná pro souběhy; samotná vyhovující ustálená bilance nezaručuje celodenní chod bez dohřevu.

### 12.2. Letní odhad

VYT-04 vychází z aktuálních ploch a orientace, čtyř uživatelů, +32 °C venku a 25 °C uvnitř. Venkovní stínění je navrženo na všech oknech. **Solární vlastnosti skla nejsou předepsány**; pro hlavní orientační odhad se používá g =0,60 a činitel spuštěného stínění 0,35, podíl skla 75 %. Zahradní průčelí má azimut asi 147° a uliční asi 327°. Nezapočítává se stínění okolím, přesahy ani časový posun akumulace.

**Hlavní odhad při venkovní RH 50 % je 6,00 kW**, z toho přibližně 4,28 kW citelně a 1,72 kW latentně. Proti referenčním 7,00 kW LG zbývá asi **1,00 kW**. Při venkovní RH 40–60 % vychází přibližně **5,28–6,73 kW**. Vlhkostní citlivost není normovým klimatickým intervalem. Při stejném účinnějším stínění 0,25 mění zvýšení g z 0,50 na 0,60 odhad pouze z 5,55 na 5,68 kW. Slabší stínění 0,50 s g =0,65 dává při RH 50 % asi 6,62 kW. Výsledky jsou citlivostmi, nikoli přejímacími mezemi výrobků nebo neomezenou zárukou vnitřní teploty.

**Nízká rychlost při chlazení pokojů 0.01–0.03:** referenční INNOVA SL600 uvádí citelně 830 W při 7/12 °C a vzduchu 27 °C; orientační přepočet LMTD na 25 °C dává asi **734 W**. Hlavní místní citelné špičky jsou přibližně **722 /647 /696 W**. Bez výkonové srážky je odhad těsně pokrývá, ale 15% srážka by dala jen 624 W. Trvale nejnižší rychlost při letních špičkách proto není prokázána; potřeba vyšších otáček závisí na skutečném skle, stínění, průtoku a provozních ziscích. Zimní rezerva sama letní nízkorychlostní provoz nepotvrzuje.

Místní citelná zátěž obývacího pokoje je v hlavním odhadu asi **2,23 kW** proti odhadu maxima SL1000 při 25 °C asi 2,56 kW. Prostorové dimenze a otevřené průtoky VYT-05 zůstávají. Zdrojové maximum A32/W7 asi 7,14 kW vyžaduje při 22 l/min spád asi 4,65 K; nejde o automaticky dostupný výkon při přesných 7/12 °C ani v tichém režimu. Vliv členění místností, polohy čidel a přerušení chlazení při TV se zohlední při provozu.

## 13. Závěr a podmínky realizace

Zvolená soustava obsahuje šest FCU, jednofázový split LG HU071MR U44 + HN091MR NK5, 51l sériový buffer a samostatný 400l zásobník TV. Prostorové vytápění při referenční vodě 40/35 °C a požadavku 20 °C, v koupelně 25 °C, vychází v uvedené zimní bilanci. Letní odhad se stíněním všech oken podle funkčního zadání a výpočtových předpokladů v kapitole 2.4 při zkušební venkovní RH 50 % vychází pod referenčním výkonem zdroje. Místní výkony FCU při odlišných zkušebních podmínkách jsou výpočtovým odhadem, nikoli výrobní certifikací. Obě chodby jsou podle přijaté koncepce vytápěny prouděním od FCU v S.05; WC přestupem z okolních místností.

**VYT-05 uzavírá návrhovou koncepci hydrauliky, regulačního propojení, TV, proudových priorit a výplní otvorů.** Definuje otevřené průtoky, dimenze, přepínací ventil, Reverso IRC/V2AM, rozhraní LG, 55 °C běžný ohřev a týdenní hygienický režim. Nevyžaduje výběr značky oken ani typu stínicího boxu, při zachování tepelnětechnických a akustických požadavků a venkovního stínění všech oken; solární faktor zasklení se nepředepisuje.

Zásobník Quantum a primární větev TV se provedou podle společně platných výkonových, objemových a tlakových požadavků kapitoly 4.2 a VYT-05. Tyto meze jsou zahrnuty do kontroly čerpadla, expanze a časové bilance. Příprava TV zahrnuje dolní elektrický dohřev a hygienický režim. Dodávka a seřízení TČ zachovají zvolenou sestavu, posouzenou polohu a akustické požadavky kapitoly 4.3. Koncové jednotky splní pracovní výkony při teplotách a režimech stanovených v kapitole 5.

Přívody, ochrany a koncepci rozvaděče stanoví část ELE podle definované funkční logiky. Při provádění se doplní kabelové výpočty podle skutečných délek a uložení a svorkové zapojení řízení. Při montáži se vytyčí potrubí a gravitační kondenzát v uvedených trasách a délkových/tlakových obálkách, ověří prostupy, podpory a servisní přístupy. Nejde o novou koncepční volbu investora.

Při zprovoznění se změří průtoky ve všech krajních stavech a režimu TV, vyváží šest větví, odzkouší kondenzát, proudové priority a opětovné povolení bez opakovaného spínání, nastavení čidel a prohřátí zásobníku při hygienickém cyklu. Budoucí zkoušky nejsou vydávány za již provedené.

Roční energie vytápění, chlazení a TV včetně elektrického dokončení a hygienických cyklů bude koordinována se samostatným PENB. PENB se nezaměňuje s podrobným výpočtem návrhové ztráty každé místnosti.


### Koordinace tepelné obálky – 10. 12. 2026

VYT-02 a VYT-03 zahrnují vytápěnou S.05 a odečítají podlahu nad ní z prostupu do studeného suterénu. Při −15 °C venku a +5 °C v S.01–S.04 vychází návrhová zjednodušená ztráta **4,96 kW**, proti tabulkovému výkonu LG A−15/W40 5,83 kW. Nejde o výsledek PENB. Větev S.05 má zachované výchozí seřízení 135 l/h; spád a dostupný výkon při skutečném průtoku řeší VYT-05. Stavební tepelnětechnická kontrola paty stěn je oddělena od výkonové rezervy zdroje.
