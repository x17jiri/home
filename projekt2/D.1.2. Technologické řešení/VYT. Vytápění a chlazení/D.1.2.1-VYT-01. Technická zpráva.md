# D.1.2.1-VYT-01. Vytápění a chlazení

## Technická zpráva

| Identifikační údaj | Hodnota |
|---|---|
| Stavba | RD Lažánky |
| Investor | Ing. Jiří Bobek |
| Autor návrhu | Ing. Jiří Bobek |
| Stupeň dokumentace | DSP – vytápění a chlazení |
| Datum | 29. 11. 2026 |
| Hl. ing. projektu | Ing. Josef Chovan |
| Zod. projektant | Ing. Josef Chovan |
| Katastrální území | Lažánky u Blanska, 679453 |
| Pozemky řešené stavební dokumentací | 105, 106/1, 103/2 |

Zpráva zachycuje zvolenou sestavu se šesti FCU, topnou vodou **40/35 °C** a požadavkem **20 °C, v koupelně 25 °C**. Zimní bilanci obsahuje VYT-02, aktualizované ověření zdroje, koncových jednotek a TV VYT-03 a orientační letní zátěž VYT-04. Investorem je zvolena třífázová sestava Mitsubishi Electric PUZ-SWM80YAA + ERSF-YM9E, výkonová třída 8 kW při A2/W35; ztráta budovy se výběrem zařízení nemění. Přijata je koncepce vytápění horní chodby od přízemní FCU přirozeným prouděním otevřeným schodištěm a temperování vnitřního WC z okolních místností. Letní návrh počítá s venkovním stíněním všech oken. Hydraulické a regulační řešení, proudové priority a funkční požadavky výplní otvorů a stínění stanovuje příloha VYT-05. Roční energie naváže na PENB. Zásobník Quantum a jeho primární větev jsou specifikovány výkonovými, tlakovými a objemovými požadavky této dokumentace. Akustická kontrola používá výrobcem deklarované maximum normálního provozu Mitsubishi 60 dB(A).

## 1. Úvod

Předmětem části D.1.2 – vytápění a chlazení je vytápění a letní chlazení rodinného domu tepelným čerpadlem vzduch–voda a šesti vodními ventilokonvektory. Součástí řešení je příprava teplé vody pro čtyři osoby v samostatném zásobníku o objemu 400 l.

Suterén nebude vytápěn. V obytných podlažích budou jedinými koncovými zařízeními ústřední otopné a chladicí soustavy fan-coily; podlahové vytápění ani další otopná tělesa nejsou součástí záměru. Kamna v obývacím pokoji budou sloužit k doplňkovému vytápění a nebudou hydraulicky propojena s tepelným čerpadlem.

## 2. Vstupní parametry a podklady

### 2.1. Popis objektu

Rodinný dům má suterén, přízemí a obytné podkroví. V přízemí jsou tři pokoje, koupelna a chodba se schodištěm. V podkroví se nachází obývací pokoj s kuchyňským koutem, chodba s umyvadlem a pračkou a samostatné WC. Suterén obsahuje skladovací a garážové prostory.

Pro tepelnětechnický výpočet se použijí aktuální skladby konstrukcí, rozměry, výplně otvorů a vazby k nevytápěnému suterénu ze stavební části. Větrání s rekuperací tepla řeší samostatná část D.1.2 VZT; její návrhové průtoky a účinnost se zohlední při výpočtu tepelných ztrát. Fan-coily zajišťují úpravu teploty vnitřního vzduchu, přívod čerstvého vzduchu zajišťuje větrací soustava.

### 2.2. Návrhové podmínky

| Veličina | Zadání pro tento návrh |
|---|---|
| Lokalita | Lažánky; přesné určení staveniště podle stavební části |
| Výpočtová venkovní teplota pro vytápění | −15 °C, shodně s částí VZT |
| Vnitřní teplota při vytápění | 20 °C, v koupelně 0.05 **25 °C** |
| Vnitřní teplota při chlazení | 25 °C podle požadavku investora |
| Letní venkovní podmínky a návrhová vlhkost | +32 °C; orientační výpočet při venkovní RH 40/50/60 %, vnitřní 25 °C / 50 % RH; nejde o ověřenou klimatickou návrhovou dvojici |
| Suterén | Bez aktivního vytápění a chlazení; hlavní technická kontrola při +5 °C, citlivost při 0 a −15 °C; skutečná teplota není výpočtem stanovena |
| Počet uživatelů pro přípravu TV | 4 osoby |

### 2.3. Podklady

- Aktuální stavební půdorysy, řezy a skladby konstrukcí části D.1.1 a konstrukční podklady části D.2.
- Koordinační podklady částí D.1.2 ELE – elektroinstalace, D.1.2 ZTI – zdravotně technické instalace a D.1.2 VZT – řízené větrání.
- Zadání investora: sestava Mitsubishi Electric, pět fan-coilů IVAR a jeden Reverso BT400, vytápění i chlazení, zásobník TV 400 l, nevytápěný suterén a doplňková kamna.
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
| Celé okno včetně rámu, pro objednaný rozměr | **Uw ≤1,20 W/(m²·K)** |
| Všechna okna domu | Venkovní stínění celé zasklené plochy |
| Celé zavřené uliční okno včetně rámu | **Rw +Ctr ≥40 dB** |
| Vstupní dveře | **Ud ≤1,50 W/(m²·K)** |

**Solární faktor zasklení g ani kombinace skla a stínění gtot nemají stanovenou číselnou přejímací mez.** Pro orientační chladicí výpočet se používá g =0,60, podíl skla 75 % otvoru a činitel spuštěného venkovního stínění 0,35. Jde o výpočtové předpoklady, nikoli závazek při objednávce oken. VYT-04 obsahuje citlivosti pro g 0,50–0,65 a účinnost stínění vyjádřenou činitelem 0,25–0,50. Tepelný parametr Uw ani akustický parametr Rw +Ctr nejsou solárním faktorem.

Venkovní stínění se navrhuje na všech oknech domu včetně uliční a bočních fasád, přes celou zasklenou plochu a spuštěné před osluněním do účinné polohy. Chladicí bilance zahrnuje obytná podlaží; suterén se aktivně nechladí. Značka, typ boxu a pohonu zůstávají volitelné. Montáž zachová souvislou tepelnou izolaci, vzduchotěsnost a akustickou ochranu a nezasáhne nosný překlad ani věnec. Výpočet bez číselných přejímacích mezí neposkytuje neomezenou záruku 25 °C pro libovolné sklo či polohu lamel; vytažení stínění kvůli větru je odlišný provozní stav.

## 3. Základní koncepční řešení

Venkovní jednotka tepelného čerpadla bude umístěna na uliční straně domu v návaznosti na suterénní průčelí. Vnitřní hydraulický modul a samostatný zásobník TV budou v koupelně 0.05 v přízemí. Jejich umístění vychází z výkresové části; osazovací a servisní prostory budou koordinovány s konkrétními výrobky.

Za hydraulickým modulem bude uzavřená dvoutrubková soustava s nuceným oběhem. Šest fan-coilů bude připojeno paralelně přes šestiokruhový rozdělovač se sběračem, vhodný pro topnou i chladicí vodu. Hydraulický návrh v kapitole 4.2 a příloze VYT-05 počítá s vestavěným čerpadlem, sériovou objemovou nádobou a diferenčním obtokem.

Soustava bude mít společný režim vytápění nebo chlazení. Jednotlivé místnosti budou regulovány samostatně, avšak dvoutrubkové zapojení neumožní současné vytápění jedné místnosti a chlazení jiné. Při požadavku na ohřev TV bude tepelné čerpadlo přepnuto do režimu nabíjení zásobníku; nastavení 55 °C, nabíjecí blok nejvýše 60 minut a následný prostorový interval nejméně 30 minut stanovuje VYT-05.

Chodba 0.04 má vlastní **IVAR.SL DC600 pod horním ramenem schodiště**. Tato jednotka podle přijaté koncepce vytápí také chodbu 1.03 přirozeným stoupáním a cirkulací teplého vzduchu v otevřeném schodišti. Její výkonový rozpočet zahrnuje obě chodby, při suterénu +5 °C asi **670 W**. Vnitřní WC 1.02 je obklopeno vytápěnými místnostmi a temperováno přestupem tepla z těchto prostorů; samostatné těleso se zde nenavrhuje. Jeho malá ztráta se bilančně přidává k obývacímu pokoji. Jde o zvolené návrhové předpoklady; výkonová bilance není samostatným výpočtem přirozeného proudění schodištěm.

## 4. Zdroj tepla a chladu

### 4.1. Potvrzené tepelné čerpadlo

Investorem je potvrzena sestava **Mitsubishi Electric Ecodan Power Inverter, venkovní jednotka PUZ-SWM80YAA a vnitřní hydrobox ERSF-YM9E**. Jde o reverzibilní R32 split s chladivovým propojením; voda zůstává uvnitř domu. Venkovní kompresor je třífázový 400 V. Výkonová třída **8 kW je vztažena k A2/W35**, referenční výkon při A7/W35 je 6 kW. Tyto body se nezaměňují s maximem v návrhovém mrazu.

Výrobní tabulka uvádí maximum **7,00 kW při A−15/W40** a **6,60 kW při A−15/W45**. Kontrola VYT-03 s návrhovými korekcemi λ dává ztrátu **4,53 kW** při suterénu +5 °C, 4,63 kW při 0 °C a **4,93 kW** při −15 °C. Při W40 zbývá asi **2,47 /2,37 /2,07 kW**. Tabulková maxima nejsou výkonem tichého režimu. Výrobce zahrnuje odmrazování do šedě vyznačených bodů tabulky; tento údaj se nezobecňuje na všechny buňky. Kamna se do automatické výkonové bilance nezapočítávají.

Hydrobox obsahuje čerpadlo, **10l expanzní nádobu**, 3bar pojistný ventil a elektrický dohřev **9 kW (3+6 kW), 3~400 V**. Pro hlavní jistič 3×25 A se navrhuje ponechat pouze 3kW banku BH1 prostřednictvím omezení **SW2-3**; banka BH2 se nepoužije. Minimum při A7/W35 je 2,4 kW, při A2/W35 3,1 kW. V mírném počasí může být potřeba domu menší a zdroj cykluje; 51l buffer zůstává součástí soustavy.

### 4.2. Hydraulické uspořádání

Chladivové propojení se navrhuje 1/4 +5/8 palce, krátkou trasou přes suterén, s jednosměrnou délkou **nejvýše 15 m** a tovární náplní R32 **1,80 kg bez doplnění**. Pro tuto reverzibilní sestavu pokrývá tato náplň uvedenou délku. Při náplni <1,84 kg návod hydroboxu nepožaduje dodatečnou minimální plochu místnosti z důvodu R32. Změna délky vyžadující doplnění chladiva musí znovu posoudit plochu koupelny a případné trvalé větrací otvory podle návodu; běžné otevírání dveří je nenahrazuje.

#### 4.2.1. Průtok a dostupný tlak

Dovolený vodní průtok PUZ-SWM80YAA je **7,2–22,9 l/min**. Projektové nastavení je **22,0 l/min =1,320 m³/h**; nejde o jmenovitý průtok výrobce. Z křivky ERSF při rychlosti 5 se konzervativně odečítá **55 kPa** dostupného externího tlaku. Samotná mez průtokového snímače 5 l/min nenahrazuje provozní rozsah. Pro chladnější klima se používá konzervativní minimální aktivní objem **34 l** (5 l vnitřní jednotka +29 l dodatečně).

#### 4.2.2. Objemová nádoba a příprava TV

**Regulus PS 50 ZC, kód 21717, 51 l**, je sériově ve vratné prostorové větvi. Nádoba má hrdla G1, parotěsnou izolaci a rozsah 5–95 °C /4 bar; vyhovuje 40/35 i 7/12 °C v soustavě jištěné na 3 bar. Dva návarky slouží sériovému zapojení, ostatní se zaslepí. Celý 51l objem zůstává v oběhu při uzavření všech FCU.

**Caleffi 519500, G3/4, rozsah 10–60 kPa**, propojí prostorový přívod a vratný sběrač **před nádobou**. Výchozí otevření 35 kPa se seřídí s čerpadlem tak, aby otevřené větve dosahovaly tabulkových průtoků VYT-05 a při zavřených FCU zůstal průtok zdroje v dovoleném rozsahu přes 51l nádobu. Stupnice obtoku není tlakem při libovolném průtoku. Druhé čerpadlo a hydraulický oddělovač se neosazují.

Nádoba Ø480 ×579 mm je na schodišťové straně koupelnové stěny pod horním ramenem, dno 200 mm nad podlahou. Mezi podpěrným sloupkem a FCU je 1120 mm; vystředění ponechává 320 mm po stranách. Nad nádobou je přibližně 789 mm ke schodům, před ní přibližně 580 mm k půdorysu druhého ramene. Kotvení se provede pro nejméně 89 kg naplněné nádoby a provozní zatížení.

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

Bilanční zimní průtok při přesném spádu 5 K je asi **780 l/h** a není nastavením otevřených ventilů. Při větších tabulkových průtocích jsou skutečné zimní spády menší. Referenční páry 40/35 a 7/12 °C neurčují neměnnou zpátečku za každého zatížení. Při 1320 l/h přenese 5K spád asi **7,67 kW**; souběh maxima kompresoru a 3kW dohřevu může vyžadovat větší spád, nikoli automaticky stejných 5 K. VYT-05 kontroluje letní i zimní obálku větví, uzavření všech ventilů se ověří při zprovoznění.

#### 4.2.4. Referenční příslušenství a kompatibilita

Jde o návrh příslušenství ke koordinaci a objednání, nikoli o tvrzení, že je již součástí dodávky hlavních zařízení.

| Položka | Množství a referenční řešení | Ověření / podmínka |
|---|---|---|
| Oběh a expanze topné vody | Vestavěné čerpadlo, 10l expanze a 3bar pojistný ventil Mitsubishi | Druhé čerpadlo ani další topnou expanzi nyní nepřidávat; ověřit konečný objem a statickou výšku podle kap. 9 |
| Objemová nádoba | 1× Regulus PS 50 ZC, 51 l | Vhodná pro topení i chlazení; sériově ve vratné prostorové větvi |
| Diferenční obtok | 1× Caleffi 519500 | Zajistit průtok v rozsahu 7,2–22,9 l/min i při uzavřených jednotkách; zaizolovat i armaturu |
| Rozdělovač se sběračem | 1×, šest větví, společná připojení přibližně DN25 | Pro chlazení, s možností měření/vyvážení malých průtoků a parotěsnou izolací; konkrétní výrobek podle rozsahu průtoků |
| Ventilové sady FCU | 5× **IVAR.139, V20139**, 2cestný ventil s 230V elektrotermickou hlavicí a regulačním šroubením | Výrobce určuje pro SL/SLI; včetně izolace. Sada IVAR.661 je pro SLS a nenahrazuje ji |
| Reverso BT400 – ventil a regulace | 1× **Reverso IRC + V2AM**, dvoutrubkové provedení, sonda WATER | IRC/V2AM podle REV2007B, str. 31 návodu; mikrospínač požadavku přes relé, VYT-05; IVAR sada se nepoužije |
| Místní regulace | 5× **IVAR.644, ECA644II**, pro dvoutrubkový systém | Řízení DC motoru a 230V výstup Y1 pro uvedenou hlavici; běžný termostat pro třírychlostní AC motor není náhradou |
| Podlahové podpěry | 5 sad **IVAR.LC 0605, LC0605II** | Podpěry jsou samostatné příslušenství; model počítá s 80mm prostorem pod skříní |
| Ohřev TV – přepínání | 1× **ESBE VZD162, 43080400**, G1, Kvs 6,0, 230 V SPST, IP40 | OUT4 přes oddělovací relé s cívkou ≤2 VA; výkonový přívod pohonu samostatně, podle VYT-05 |
| Ohřev TV – čidlo a řízení | 1× **Mitsubishi PAC-TH011TK2-E**, THW5B | Tankové čidlo do vhodné jímky QUANTUM, připojení CNW5; patrona přes samostatný stykač ovládaný OUT9 a vlastní bezpečnostní termostat |
| Chlazení hydroboxu | Vestavěný odvod kondenzátu **ERSF-YM9E**, potrubí VP20 | Spád alespoň 1 %, izolace a napojení v koupelně; samostatná doplňková vanička se neosazuje |
| Pomocný dohřev TV | **1× Dražice TJ 6/4" – 2,5 kW, 230 V**, provozní a bezpečnostní termostat; osazení v dolní přírubě | Příruba určená výrobcem QUANTUM pro Q7-400-WWM se závitem G6/4, včetně těsnění a spojovacího materiálu; střed M 320 mm nad základnou, pro těleso délky 405 ±10 mm. Horní hrdlo N 895 mm zaslepit. Druhá patrona se neosazuje. Silový přívod přes stykač, ovládání FTC7 OUT9; výkon patrony se nepřipojuje přímo k desce |
| Zabezpečení pitné vody | Redukce na předběžně 3 bar, zpětná armatura, pojistný ventil předběžně 6 bar, **pitná expanzní nádoba 25 l**, směšování TV proti opaření | Samostatný okruh pitné vody podle kap. 9; nespojovat s topnou 10l expanzí |
| Filtrace a servis | Magnetický odlučovač, předepsaný filtr, uzávěry, odvzdušnění, plnění a vypouštění | Dimenzovat na ≥1,320 m³/h a započítat skutečné odpory; záslepky, spojky a izolace podle montáže |
| Kondenzát | 6 odvodů FCU + odvod z vaničky hydroboxu | Gravitačně, případně čerpadla pouze podle skutečných výšek; kontrolovatelná ochrana proti zápachu a poruchové blokování chlazení |

### 4.3. Venkovní umístění

Jednotka Mitsubishi Electric PUZ-SWM80YAA je umístěna u východního uličního rohu, východně od garážového otvoru, s výfukem směrem do ulice. Garážový otvor začíná 700 mm od vnitřního líce východní suterénní stěny; mezi otvorem a jednotkou je 300 mm. Zadní strana jednotky je 300 mm před dokončenou fasádou a východní okraj přesahuje dokončený roh přibližně o 245 mm.

Jednotka bude osazena na únosnou konstrukci s omezením přenosu vibrací do domu. Osazení musí umožnit proudění vzduchu, servis a odvod vody z odmrazování. Umístění v blízkosti suterénních otvorů, garáže a přístupových tras bude koordinováno tak, aby voda nezpůsobovala namrzání používaných ploch.

Hluk u sousedních rodinných domů je výpočtově posouzen v kapitole 4.3.1 pro zvolené stanoviště a maximum normálního provozu; výpočet používá výrobcem deklarovaný maximální údaj 60 dB(A), viz VYT-05. Montáž zahrne antivibrační uložení a zamezení přenosu vibrací do stavebních konstrukcí.

#### 4.3.1. Výpočtové posouzení hluku u sousedních domů

Pro sestavu **Mitsubishi PUZ-SWM80YAA + ERSF-YM9E** výrobce deklaruje následující hladiny akustického výkonu:

| Veličina / režim | Akustický výkon Lw [dB(A)] |
|---|---:|
| ErP, referenční topný bod | 54 |
| **Maximum normálního provozu** | **60** |
| Redukovaný režim | 54 |

Nižší emise v redukovaném režimu mohou být spojeny s omezením výkonu. Pro níže uvedenou kontrolu se **tichý režim nevyžaduje**.

Výrobní Databook navíc uvádí tlaky 41 dB(A) při A7/W35 a 46 dB(A) při A35/W7 v měřicím bodě před jednotkou. Tyto tlaky se nezaměňují s akustickým výkonem ani se z nich neodvozuje maximum. Deklarované maximum nerozepisuje jednotlivé teplotní, chladicí a odmrazovací zkušební body; proto se z něj nevytváří samostatná křivka těchto provozů. Používá se výrobcem deklarované maximum pro normální provoz.

Vzdálenosti jsou přepočteny ze současné polohy jednotky k nejbližším lícům sousedních staveb; kontrolní body jsou 2 m před fasádou. Nepřipisuje se příznivý účinek převýšení nebo stínění. Výpočet používá směrový činitel Q =2 a přirážku **3 dB za odraz od vlastní fasády**:

**Lp(r) =60 −10 log10(2πr²) +3 dB.**

| Sousední dům | Vodorovně k fasádě | Kontrolní vzdálenost r | Maximum normálního provozu | Rezerva proti 35 dB(A) |
|---|---:|---:|---:|---:|
| Pravý RD, parcela 107 | 14,80 m | 12,80 m | **32,9 dB(A)** | **2,1 dB** |
| Levý RD, parcela 102 | 14,84 m | 12,84 m | **32,8 dB(A)** | **2,2 dB** |

Pro stacionární zdroj v chráněném venkovním prostoru obytných staveb se uvažují limity podle §12 a přílohy č.3 NV č.272/2011 Sb.:

| Provoz | Denní limit | Noční limit |
|---|---:|---:|
| Bez tónové složky | 50 dB(A) | 40 dB(A) |
| S tónovou složkou, korekce −5 dB | **45 dB(A)** | **35 dB(A)** |

NV č.272/2011 Sb. §12 a příloha 3.

**Příspěvek TČ při doloženém maximálním akustickém výkonu normálního provozu vychází u obou sousedů pod denním i nočním limitem včetně konzervativně uplatněné tónové korekce.** Geometrie dovoluje pro 35 dB(A) nejvýše asi Lw =62,1 dB(A), tedy více než doložených 60 dB(A). Výpočet je podmíněn popsaným umístěním a odrazovou situací; není měřením skutečné instalace ani součtem s ostatními zdroji. Dodávka zachová typ sestavy a akustické parametry, antivibrační uložení a volný výfuk.

#### 4.3.2. Vlastní pokoj 0.03 – zavřené akustické okno

Pro **všechna okna na uliční fasádě se předepisuje Rw + Ctr ≥ 40 dB za celé zavřené okno včetně rámu**, doložené pro objednané rozměry a způsob otevírání. Vyšší neprůzvučnost je přípustná. Pokoj 0.03 je větrán mechanickou soustavou s rekuperací; pro běžný provoz se předpokládá zavřené okno. Těsné osazení a řešení prostupů musí zachovat akustickou ochranu fasády. U dodávky se doloží úplný zápis Rw(C; Ctr); samotné Rw ≥ 40 dB ani stejná hodnota za samotné zasklení požadavek nenahrazují.

Požadavek je dosažitelný katalogovým akustickým provedením: výrobkový list plastového okna **Internorm KF 410** uvádí pro konfiguraci 3ND hodnotu **47(−1; −4) dB**, tedy Rw + Ctr = **43 dB**; český katalog systému **Reynaers SlimLine 38** uvádí **45(−1; −5) dB**, tedy **40 dB**. Jde o příklady dostupných systémů, nikoli výběr dodavatele; parametry konkrétních výplní doloží dodávka.

Ze současné geometrie je vzdálenost středu jednotky ke středu okna **3,63 m**, k nejbližší části výplně **2,61 m**. Při maximálním normálním Lw =60 dB(A) a stejném modelu šíření včetně 3dB odrazu vychází **43,8 dB(A)** u středu a **46,7 dB(A)** u nejbližší části okna. Referenční topný Lw =54 dB(A) by dával hodnoty o 6 dB nižší; pro kontrolu se používá maximum.

Účinný rozdíl venek–vnitř **25–30 dB** je samostatným citlivostním předpokladem přenosu celou fasádou, nikoli odpočtem Rw +Ctr či paušální montážní ztrátou. Předpokládá se, že neprůsvitné části, spáry a prostupy ochranu nesníží pod tento rozsah. Ctr představuje normalizované dopravní spektrum; nenahrazuje pásmové posouzení konkrétního TČ.

| Účinný rozdíl venek–vnitř | Příspěvek TČ uvnitř při maximu normálního provozu |
|---|---:|
| 25 dB | 21,7 dB(A) |
| 30 dB | 16,7 dB(A) |

**Podmíněný samostatný vzdušný příspěvek je asi 17–22 dB(A)**, pod nočním kritériem 30 dB(A) i 25 dB(A) při tónové korekci. Nejde o pásmový výpočet skutečné fasády ani součet s VZT, FCU a dopravou. NV č.272/2011 Sb. §11.

Okno v této koncepci není primárním větracím otvorem; potřebný čerstvý vzduch zajišťuje VZT při jeho zavření. Tento princip odpovídá vymezení významné části fasády v § 2 NV č. 272/2011 Sb. a postupu MZ pro obytné místnosti větrané jiným způsobem než exponovanými okny. Vnitřní akustická ochrana přitom musí zůstat zachována.

Při hypotetickém vnitřním hlukovém pozadí 30 dB(A) zvýší nejvyšší uvedený příspěvek TČ výslednou hladinu asi o **0,6 dB**. Skutečný hluk ulice zde není změřen, proto se jeho převaha nepoužívá jako důkaz splnění limitu. Přenos vibrací a hluku konstrukcemi se omezuje antivibračním uložením jednotky a pružným oddělením připojení; tato cesta není zahrnuta ve výše uvedeném vzdušném odhadu.

## 5. Otopné a chladicí plochy

Budou použity svisle osazené ventilokonvektory **IVAR.SL DC** s regulovatelnými ventilátory, v parapetním provedení vzhledově odpovídajícím radiátoru. Navržené řídicí moduly a připojovací sady jsou uvedeny v kapitolách 4.2 a 8.

### 5.1. Rozmístění a typy

| Označení | Místnost | Typ | Umístění |
|---|---|---|---|
| FCU-01 | 0.01 Pokoj 1 | IVAR.SL DC600 | U dělicí stěny pokojů, 750 mm od stěny zahradních pokojů |
| FCU-02 | 0.02 Pokoj 2 | IVAR.SL DC600 | Zrcadlově k FCU-01 |
| FCU-03 | 0.03 Pokoj 3 | IVAR.SL DC600 | Pod uličním oknem |
| FCU-04 | 0.05 Koupelna | Reverso BT400 | U stěny k pokoji 3, směrem ke sprše mimo otevřené dveře |
| FCU-05 | 1.01 Obývací pokoj + KK | IVAR.SL DC1000 | Uliční strana střední stěny, východně od velkého otvoru |
| FCU-06 | 0.04 Chodba | IVAR.SL DC600 | U schodišťové stěny pod horním ramenem schodiště |

Celkem **4× SL600, 1× SL1000, 1× Reverso BT400**. Koupelnová jednotka je zvolena v provedení dle návodu **MIU.REBATH.015.22**: skříň **565 × 1100 × 122 mm** (šířka × výška × hloubka), celková hloubka s držáky ručníků **156 mm**, krytí **IPX4 pro koupelnové použití**. Model zahrnuje celý tento obal. Jednotka visí u stěny k pokoji 3, spodní hrana je **200 mm nad hotovou podlahou**; boční prostor je nejméně 80 mm a odstup nad jednotkou nejméně 200 mm. Současná poloha ponechává ke sprchovému koutu přibližně 223 mm a je mimo obrys otevřených dveří. Pravostranné hydraulické přípojky jsou G 3/4, odvod kondenzátu 16 mm. Montážní přístupy k filtrům, armaturám a kondenzátu zůstanou volné.

### 5.2. Katalogové údaje a koordinace rozměrů

| Typ | Šířka × výška bez nožek × hloubka [mm] | Topný výkon [kW] | Celkový / citelný chladicí výkon [kW] |
|---|---|---:|---:|
| SL DC 600 | 1 135 × 579 × 129 | 3,02 | 2,81 / 2,11 |
| SL DC 1000 | 1 535 × 579 × 129 | 4,32 | 3,71 / 2,90 |
| Reverso BT400 | 565 × 1100 × 122; s držáky hloubka 156 | 0,72 / 1,10 / 1,45 nízko/středně/max. při vstupu 50 °C / místnosti 20 °C | 1,20 celkový / 0,89 citelný na standardním maximu při 7/12 °C a 27 °C / 47 % RH |

Hodnoty IVAR platí pro vodu 45/40 °C a vzduch 20 °C; chladicí pro vodu 7/12 °C a vzduch 27 °C suchého / 19 °C vlhkého teploměru. Pro požadovaných 25 °C v létě je nutný přepočet.

Katalogové výkony nejsou tepelnými ztrátami místností. **Nízké otáčky jsou provozním cílem v pokojích 0.01–0.03. Chodba, koupelna a obývací pokoj mohou využívat vyšší otáčky podle potřebného výkonu.** Při návrhu se doloží výkon při skutečných teplotách a průtoku vody pro takto stanovené provozní režimy. Součet katalogových výkonů jednotek neurčuje potřebný výkon tepelného čerpadla.

Příloha VYT-03 používá vodu **40/35 °C**, místnosti **20 °C** a koupelnu **25 °C**. Odhad LMTD pro IVAR při 20 °C dává maximum 2,34 kW pro SL600 a 3,35 kW pro SL1000; referenční nízká rychlost SL600 asi 0,931 kW a střední rychlost SL1000 asi 2,187 kW. Shoda dodávky IVAR s referenčními výběrovými údaji a skutečný průtok se ověří při objednání a vyvážení.

**Pokoje 0.01–0.03 při vytápění:** při −15 °C venku, 20 °C uvnitř a vodě 40/35 °C vychází nízká rychlost SL600 přibližně 931 W, po dodatečné 15% výkonové srážce **791 W**. Potřeby pokojů jsou při suterénu +5 °C přibližně **552 /552 /559 W**, při hypotetickém suterénu −15 °C **631 /631 /655 W**. Zimní kontrola nízké rychlosti tedy ve všech třech pokojích vychází s rezervou. Srážka je výpočtovou rezervou; shoda skutečné dodávky IVAR s referenčním nízkorychlostním bodem INNOVA a skutečný průtok zůstávají přejímacími podmínkami.

**Koupelna 0.05 při 25 °C potřebuje přibližně 0,47 kW při suterénu +5 °C a 0,51 kW při −15 °C.** Zahrnut je prostup obálkou, dohřev 60 m³/h přestupního vzduchu z 20 na 25 °C (102 W) a konzervativní přestup přibližně 186 W do sousedních 20°C prostor a horního podlaží. Tento vnitřní přestup se současně odečte jako tepelný zisk sousedních místností, takže se do ztráty celého domu nepřičítá podruhé. Dodatečné zpětné získání tepla z teplejšího koupelnového odtahu se nezapočítává.

Reverso BT400 při **40/35/25 °C** podle odhadu z vlastních referenčních dat poskytne **0,26–0,33 kW nízko, 0,40–0,51 kW středně a 0,53–0,67 kW na standardním maximu**, bez 150W elektrického panelu. Pro nejchladnější dny se proto počítá s vyššími otáčkami; nejnižší otáčky nejsou návrhovým režimem při požadavku 25 °C. Výchozí průtok 100 l/h zůstává. Jde o odhad LMTD s exponentem 1–1,3, nikoli o nově certifikovaný výrobkový bod. Hluk Reverso podle návodu je 19,1/26/34 dB(A) v 2 m nízko/středně/max. akustický tlak není hladinou v libovolném místě místnosti.

V obývacím pokoji je navržena jediná jednotka SL 1000 na uliční straně střední nosné stěny, východně od velkého otvoru. Na úseku dlouhém 1755 mm je skříň široká 1535 mm vystředěna s odstupem 110 mm na obou koncích. Jídelní stůl včetně židlí má od čela FCU odstup 450 mm. Mezi zahradními okny se další jednotka neumisťuje.

Pro nejchladnější dny investor připouští provoz obývacího pokoje s vyššími a hlučnějšími otáčkami ventilátoru nebo doplňkové vytápění kamny na kusové dřevo. Závazným zimním zadáním je +20 °C, v koupelně +25 °C. Dřívější porovnání +25 °C ve všech místnostech není návrhovým stavem. Kamna zůstávají ručně obsluhovaným doplňkovým zdrojem; toto provozní rozhodnutí nenahrazuje automatické řízení elektrického dohřevu tepelného čerpadla.

Hydrobox je zavěšen **spodní hranou 1360 mm nad hotovou podlahou**, horní hranou 2160 mm. Ke spodku nosného stropu zbývá **465 mm** proti požadovaným 200 mm. K zásobníku TV zbývá **200 mm** proti požadovaným 150 mm po stranách. Nad horní hranou umyvadla je **510 mm**, tedy více než 500 mm požadovaného prostoru pod hydroboxem; před jednotkou se ponechá alespoň 500 mm. Umyvadlo má bližší hranu 1000 mm od vnitřního líce chodbové stěny, WC zůstává. Chodbový FCU končí v rovině konce schodišťové stěny, buffer je pod horním ramenem.

### 5.3. Návrhové teploty vody

| Režim | Přívod / zpátečka | Podmínky |
|---|---|---|
| Vytápění | **40/35 °C** | Venku −15 °C, místnosti 20 °C, koupelna 25 °C |
| Chlazení | **7/12 °C** | Interiér 25 °C; venku +32 °C; orientační vlhkostní varianty podle VYT-04 |

Topná voda se řídí ekvitermně; 40/35 °C je návrhový stav, nikoli celoroční konstantní teplota. V mírnějším počasí přívod klesá při respektování blokace ventilátorů při nedostatečně teplém výměníku. Investorem je zvolen Mitsubishi Power Inverter výkonové třídy 8 kW; při A−15/W40 má tabulkové maximum 7,00 kW. Přesný výkon FCU, tichý provoz a přijatá koncepce temperování místností bez těles se zohledňují při zprovoznění.

Příprava TV používá vlastní vyšší teplotu podle nabíjení zásobníku, nikoli 40/35 °C. V létě se zdroj přepíná mezi chlazením a ohřevem TV. Chladicí výkon musí být porovnán s celkovou zátěží včetně vlhkosti, citelný výkon jednotlivých FCU s místní citelnou zátěží. Provoz 7/12 °C vyžaduje funkční odvodnění a parotěsnou izolaci všech studených částí.

## 6. Potrubní rozvody a kondenzát

### 6.1. Vodní okruh

Přívodní a vratné potrubí povede z hydroboxu k rozdělovači a jednotlivým jednotkám a stoupacím vedením do podkroví. Předběžné dimenze jsou v kapitole 4.2.3; přesné trasy, prostupy a vyvážení se doplní po stanovení zátěží a skutečných délek. Silné šipky ve stávajících výkresech vyjadřují propojení zařízení, nikoli skutečnou trasu potrubí.

Potrubní systém a armatury musí být vhodné pro střídavé vytápění a chlazení. U jednotek budou přístupné uzavírací a regulační prvky umožňující hydraulické vyvážení a samostatný servis. Uložení potrubí se navrhne s ohledem na dilataci, ochranu konstrukcí a omezení přenosu hluku.

### 6.2. Chladivové propojení

Mezi venkovní jednotkou a hydroboxem bude chladivové potrubí R32: kapalina 6,35 mm (1/4"), plyn pro vytápění/chlazení 15,88 mm (5/8"), podle instalačního návodu vybrané sestavy. Při dopracování se ověří délka, převýšení, izolace a případná úprava náplně. Prostup obvodovou konstrukcí bude utěsněn proti vodě a proudění vzduchu a koordinován s požárními a akustickými požadavky stavby.

### 6.3. Odvod kondenzátu z fan-coilů

Odvod kondenzátu je koncepčně navržen **gravitačně** od všech šesti jednotek těmito trasami:

| Jednotka / místnost | Navržená trasa |
|---|---|
| FCU-01 / 0.01 Pokoj 1 | Prostup stropem nad suterénem do 1.PP; dále suterénem do S.04 k napojení na vnitřní kanalizaci |
| FCU-02 / 0.02 Pokoj 2 | Prostup stropem nad suterénem do 1.PP; dále suterénem do S.04 k napojení na vnitřní kanalizaci |
| FCU-03 / 0.03 Pokoj 3 | Přes nejbližší stěnu do koupelny 0.05 a zde napojení na kanalizaci |
| FCU-04 / 0.05 Koupelna | Místní napojení na kanalizaci v blízkosti odvodu sprchy |
| FCU-05 / 1.01 Obývací pokoj + KK | Prostup stropem mezi obytnými podlažími do chodby 0.04; dále chodbou do koupelny 0.05 k napojení na kanalizaci |
| FCU-06 / 0.04 Chodba | Přes nejbližší stěnu do koupelny 0.05 a zde napojení na kanalizaci |

Jde o určení tras a míst napojení pro koordinaci profesí, nikoli zaměření každého kolena nebo potvrzení provedených prostupů. Čerpadla kondenzátu se v této koncepci nepředepisují. Vodorovné úseky se provedou se souvislým spádem; pro IVAR nejméně **3 %**, pro Reverso BT400 podle jeho montážních pokynů. Při dopracování se ověří výšky odtokových hrdel a přípojek, potřebný spád, dimenze a možnost čištění. Prostupy stropy se koordinují s nosnými prvky.

Napojení v koupelně a v S.04 bude chráněno proti pronikání zápachu z kanalizace i při sezónním provozu chlazení. Blízkost sprchy určuje oblast napojení, nikoli nechráněné připojení do odpadního potrubí. Průchodnost a odtok se při uvedení do provozu ověří zkouškou.

Vestavěné odvodnění kondenzátu **ERSF-YM9E, přípojka pro VP20**, bude odvodněno místně v koupelně 0.05 do stejné kanalizační soustavy s odpovídající ochranou proti zápachu. Trasy a návaznosti se převezmou do kanalizační části; detailní instalační rozměry se stanoví při dopracování. Voda z odmrazování venkovní jednotky bude řešena samostatně s ochranou před zamrzáním a bez namrzání přístupových ploch.

Větrací jednotka **HERU 100 T EC-y2 v S.04** má rotační výměník a standardní odvod kondenzátu se u ní nenavrhuje. Chladné venkovní potrubí a další větve vedené v odlišných teplotních podmínkách vyžadují parotěsnou izolaci, aby se na nich voda nesrážela. Blízkost kanalizace v S.04 je výhodná pro případný potřebný odvod, ale nenahrazuje šest odvodů od chladicích jednotek v obytných místnostech. VZT nemá samostatný vodní chladič vytvářející další kondenzát.

## 7. Příprava teplé vody

Pro čtyři uživatele je potvrzen samostatný nepřímotopný zásobník pitné teplé vody **QUANTUM Q7-400-WWM**, umístěný v koupelně přízemí. Zásobník má velkoplošný výměník pro ohřev tepelným čerpadlem; není akumulační nádobou pro vytápění místností.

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

**Hygienický cyklus: 65 °C jednou za 7 dní, výdrž 30 minut, maximální doba 5 hodin**, výchozí začátek 01:00. Na výstupu TV se osadí směšování proti opaření na 45 °C. Zprovoznění ověří prohřátí spodní části zásobníku, nastavení dolní patrony a čidel; odložený či nedokončený cyklus se nesmí vykázat jako úspěšný. Výchozí provozní termostat patrony musí umožnit dosažení 65 °C, nezávislý bezpečnostní omezovač zůstane aktivní. Při nedokončení se vyhlásí porucha a cyklus se zopakuje v nejbližším volném okně. Ohřev 400 l z 55 na 65 °C představuje **4,65 kWh**, nejméně **1,86 h** při 2,5 kW před výdrží a dalšími ztrátami. Nastavení je v rozsahu LP regulace Mitsubishi, nejde o potvrzení již změřené účinnosti hygienického cyklu.

**Cirkulace TV se nenavrhuje**; krátké větve budou tepelně izolované. Zabezpečení pitné vody a pojistné odvody navazují na část ZTI. Běžný ohřev zajišťuje především TČ; samostatná 2,5kW patrona by denních 12,05 kWh energeticky dodala nejméně za **4,82 h**, což je kontrola zálohy nezávislá na odhadované charakteristice spirály, nikoli garance okamžité dostupnosti a využitelného objemu TV. Roční energie zahrne dohřev i hygienické cykly.

Ohřev celých 400 l z 10 na 55 °C představuje přibližně **20,9 kWh**. Při hypoteticky stálém výkonu 7 kW by minimální čas byl asi 3,0 h; skutečný přenos spirálou ke konci klesá a při návrhovém mrazu není k dispozici celý jmenovitý výkon. Studený start není běžný denní odběr.

Investor potvrdil **300 l/den smíchaných na 40 °C** pro čtyři osoby, studenou vodu 10 °C. Odběr vyžaduje 10,47 kWh/den, se štítkovou ztrátou zásobníku **12,05 kWh/den** bez rozvodů. Ideálních 400 l při 55 °C odpovídá 600 l při 40 °C; skutečný využitelný objem závisí na stratifikaci, čidle a regulaci.

Při A−15/W55 má Mitsubishi maximum **5,70 kW**. Ideální dodání 12,05 kWh trvá nejméně **2,11 h/den** bez omezení výměníkem. Také při přerušení prostorového topení vychází idealizovaná denní bilance bez prostorového deficitu; přesné nabití závisí na teplotách, průtoku a spirále.

VYT-03 počítá konečný přestup do úplně promíchaných 400 l pro **dolní návrhovou mez UA =0,5 kW/K** a porovnává vyšší hodnoty až 1,5 kW/K. Jde o výpočtový model časové bilance. Za mírného počasí se používá tabulkový bod A7/W60, maximum **6,8 kW**; v návrhovém mrazu A−15/W55, **5,7 kW**, s nabitím na 50 °C. Dokončení celého idealizovaného objemu 50→55 °C představuje 2,33 kWh, tedy asi **0,93 h patronou 2,5 kW**. Bod A−15/W60 tabulka neuvádí a nepředpokládá se. Při 55 °C v celém zásobníku a stejně teplém přívodu je přenos nulový. Výsledné časy citlivosti jsou uvedeny ve VYT-03.

Jde o odhadový scénář: skutečné rozvrstvení, čidla, teplotní obálka Mitsubishi, tlakový odpor a UA mohou časy změnit. 150W elektrický panel Reverso BT400 s ohřevem TV nesouvisí. Výrobní podklad Quantum výslovně umožňuje TJ6/4 také v účelové přírubě se závitovým otvorem. Navrhuje se **pouze jedna 2,5kW patrona v dolní kontrolní přírubě M**, jejíž střed je **320 mm nad základnou zásobníku**. Dodá se příruba určená výrobcem QUANTUM pro Q7-400-WWM se závitem G6/4, odpovídajícím těsněním a spojovacím materiálem pro zvolenou TJ délky **405±10 mm**. **Horní hrdlo N ve výšce 895 mm se zaslepí; druhá patrona se neosazuje.** Tepelné čerpadlo zůstává hlavním zdrojem přes velkoplošný výměník. Dolní patrona zajišťuje pomocný ohřev a zálohu a umožňuje přirozeným prouděním ohřívat větší část nádrže. Zapojení a řízení se koordinují s FTC7, čidlem THW5B a oddělovacím stykačem patrony. Dolní poloha sama neprokazuje teplotu v nejnižší části zásobníku; čidla ve výškách 595 a 1135 mm a účinné prohřátí při hygienickém cyklu se nastaví a ověří při zprovoznění. Vestavěný 9kW třífázový dohřev hydroboxu a 2,5kW patrona pitné vody jsou různá zařízení.

Patrona může ohřívat TV v době, kdy kompresor opět vytápí dům. Provedou se časová omezení a přestávky nabíjení podle regulace FTC7.

## 8. Měření a regulace

Pět IVAR používá **ECA644II +V20139**, Reverso BT400 **IRC +V2AM** s vodní sondou WATER podle schématu REV2007B, str. 31 návodu MIU.REBATH.015.22. Místní nastavení teploty je ruční; udržování automatické. Zimní požadavek 20 °C, v koupelně 25 °C; letní 25 °C. Sezóna se ručně zvolí shodně v FTC a na místních ovladačích; individuální automatické přepínání topení/chlazení se nepoužije.

Výchozí ekvitermní křivka **40 °C při −15 °C /36 °C při +15 °C** zachovává spouštěcí teplotu ventilátoru Reverso nad 35 °C. Regulace nesmí snižováním přívodu nechtěně vyřadit koupelnové topení; alternativou je konstantních 40 °C. Chlazení pracuje s přívodem 7 °C, referenční zpátečkou 12 °C. FCU odvlhčují při kondenzaci, samostatná aktivní regulace vlhkosti se nepředepisuje.

Bezpotenciálové výstupy IVAR BO/C2 pro topení a CH/C1 pro chlazení se slučují odděleně přes relé, povoluje se pouze aktuální sezóna. Požadavek Reverso se převezme z mikrospínače V2AM a přiřadí k ručně zvolené sezóně. Logický součet šesti požadavků připojí bezpotenciálový kontakt na **FTC IN1 /TBI.1 7–8**, nastavení **SW2-1 ON** (rozepnutí zastaví prostorový požadavek). Minimální interval spínání 10 minut; ochrany, doběhy a odmrazování zdroje zůstávají aktivní a průtok při uzavřených FCU umožňuje obtok.

Napěťové výstupy Y1 se mezi jednotkami nepropojují a nepřivádějí se na vstupy FTC. Vstupy CP IVAR se vyhradí samostatným kontaktům poruchy kondenzátu, nikoli sezónnímu přepínání; jejich paralelní propojení se nepoužije. Porucha kondenzátu odstaví postiženou jednotku, odebere její požadavek a samostatným relé zajistí uzavření jejího vodního ventilu. U Reverso samotný opožděný CONTACT nestačí jako jediná ochrana. Činnost ostatních jednotek může pokračovat. VYT-05 stanovuje funkční propojení, rozhraní a přejímací zkoušky.

Čidlo TV **PAC-TH011TK2-E /THW5B** se připojí do CNW5, dolní jímka H ve výšce 595 mm; horní jímka F 1135 mm slouží kontrolnímu měření. Výstup OUT4 ovládá oddělovací relé přepínacího ventilu; cívka ≤2 VA zachová limit 0,1 A. **OUT9 je 230V řídicí výstup**, nikoli bezpotenciálový kontakt: přes oddělovací relé řídí stykač jediné 2,5kW patrony s vlastními provozními a bezpečnostními termostaty. Prioritu prostorového provozu, TV a elektrické zátěže stanovují VYT-05 a kapitola 11.2.

Doplňkovým zdrojem jsou navržena **HAAS+SOHN PISA RLU** na kusové dřevo, bez teplovodního výměníku, v poloze podle půdorysu 2.NP. Technický list uvádí jmenovitý výkon Pnom 5,0 kW, rozměry šířka × hloubka × výška 460 × 488 × 1441 mm, kouřovod Ø 150 mm a minimální tah 12 Pa. Minimální odstupy od hořlavých materiálů jsou 200 mm vzadu, 300 mm po stranách a 800 mm vpředu i ke stropu.

Spaliny bude odvádět **Schiedel ABSOLUT**; kamna budou mít těsný externí přívod spalovacího vzduchu. Konečný průměr a provedení komína, napojení kouřovodu a trasa přívodu vzduchu se ověří pro tuto sestavu. Ochrana podlahy a přesné osazení budou koordinovány s PBŘ, návody výrobců a větráním. Místní regulace umožní při provozu kamen omezit dodávku tepla příslušným fan-coilem, aniž by se zrušila potřeba vytápění ostatních místností.

## 9. Expanzní a pojistná zařízení

Topný/chladicí okruh využije vestavěnou **10l expanzní nádobu ERSF-YM9E**. Kontrola zahrnuje horní návrhový objem spirály TV 30 l a potrubní rezervy: celkem **159,6 l**. Při předtlaku 1 bar a nejvyšším pracovním přetlaku 2,5 bar je přijímaný objem asi **4,29 l**. Roztažnost 2,3 % pro 10→70 °C a 0,5l rezerva vyžadují **4,17 l**, tedy méně než dostupný objem. Další topná expanze se nepřidává; skutečný předtlak, statická výška, vodní objem a maximální teploty se nastaví podle návodu. Výška uzavřené soustavy se nepřičítá k odporu oběhového čerpadla.

Kontrolní rozvody VYT-03 mají asi 56,7 l vody; s 51l bufferem, všemi šesti FCU a 5,1 l v hydroboxu jde o 119,6 l. Po přičtení horního návrhového objemu spirály TV 30 l a 10l rezervy je celková kontrolní obálka 159,6 l. Instalace dodrží tuto objemovou a teplotní obálku. Buffer při 5K hysterezi uchová 0,297 kWh, asi 18 minut proti přebytku 1 kW nebo 6 minut proti 3 kW; počet startů z toho určit nelze.

**Zásobník pitné TV má samostatné zabezpečení.** Pro předběžný návrh se uvažuje redukovaný studený tlak 3 bar a pojistný ventil 6 bar. Mezi zpětnou armaturou a zásobníkem bude **průtočná pitná expanze 25 l**, referenčně **Reflex Refix DD 25, 7380400**, s průtočným připojením výrobce; případná servisní armatura Flowjet nesmí zrušit funkci zabezpečení. Tento typ se osazuje do **studeného přívodu**, nikoli do horkého výstupu nebo topné vody. Výchozí tovární předtlak 4 bar se upraví na hodnotu odpovídající redukovanému tlaku.

Pro 400 l vody ohřáté z 10 na 55 °C vychází dilatace přibližně 5,7 l, při ohřevu na 65 °C přibližně 7,8 l. Při předtlaku a studeném tlaku 3 bar a kontrolním horkém tlaku 5,5 bar poskytne 25l nádoba přibližně **25 × [1 − (3+1)/(5,5+1)] = 9,6 l** příjmového objemu, což pokrývá i přibližně 20% rezervu pro uvedený ohřev na 65 °C. Tento výsledek platí pro stanovené tlaky; při jiném tlaku vodovodu, hygienické teplotě nebo objemu rozvodu se velikost přepočte. Nastavení pojistného ventilu se ověří proti štítku skutečně dodaného zásobníku a všem armaturám. Pojistný odvod bude kontrolovatelný; na výstupu TV se navrhne termostatické směšování proti opaření.

Před uvedením do provozu budou stanoveny plnicí tlak, předtlak nádoby a nastavení ochranných funkcí. Odvod z pojistných prvků bude kontrolovatelný a bezpečně zaústěný. Zabezpečení pitné vody v zásobníku bude řešeno odděleně od uzavřeného topného okruhu.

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

Potvrzený hlavní jistič domu je **3×25 A**. Venkovní **PUZ-SWM80YAA má kompresor 3~400 V**, maximální proud **8 A na fázi** a doporučené jištění **3×16 A**. Hydrobox **ERSF-YM9E** má samostatný třífázový přívod pro 9kW záložní ohřívač (3+6 kW), při plném výkonu přibližně 13 A na fázi, doporučené jištění 3×16 A. Pomocná elektronika a čerpadlo hydroboxu jsou 230 V; při napájení přes venkovní jednotku se zapojí S1/S2/S3 podle návodu. Samostatné napájení elektroniky je přípustné jen v odpovídajícím zapojení.

| Spotřebič | Předběžné napájení | Koordinace |
|---|---|---|
| PUZ-SWM80YAA | 3~400/230 V, L1–L3, N, PE | Samostatný pevný přívod; výchozí 5×2,5 mm² a jištění 3×16 A podle výrobce; konečné provedení podle uložení a délky |
| ERSF-YM9E – záložní ohřívač | 3~400 V | Samostatný přívod, výchozí 5×2,5 mm² a 3×16 A; ponechat jen **3kW BH1**, omezení **SW2-3 ON**; banka BH2 6 kW se nepoužije |
| Jediná dolní patrona QUANTUM, TJ 6/4 – 2,5 kW | 230 V, předběžně L3 | Přibližně **10,9 A**; samostatný přívod přes stykač a bezpečnostní termostat; FTC7 OUT9 je pouze řídicí výstup |
| Šest FCU | 230 V | Společný okruh FCU; oddělit napájení od požadavkových kontaktů a sezónní volby |
| HERU 100 T EC-y2 | 230 V | Samostatný okruh podle části VZT |
| Regulus PS 50 ZC | Bez elektrického příkonu | Pasivní objemová nádoba |

Omezení dohřevu na **3 kW** rozděluje jeho příkon do tří fází, přibližně **4,3 A na fázi**. Zapojení BH1/BH2 a třípólových stykačů je v B-103, omezení druhé banky SW2-3 v návodu FTC7. Plných 9 kW samo o sobě nepřekračuje 25 A na fázi, ale zbytečně omezuje kapacitu pro ostatní spotřebiče; pro tento návrh se nepovoluje.

Kontrolní souběh venkovní jednotky na jejím maximu 8 A/fázi a omezeného dohřevu představuje přibližně **12,3 A/fázi**. Pokud současně běží patrona 2,5 kW na jedné fázi, může tato fáze dosáhnout přibližně **23,2 A** ještě před ostatními spotřebiči. Samotné třífázové napájení proto nenahrazuje celodomovní bilanci. Vaření, FCU, VZT a zásuvkové spotřebiče se zahrnou do konečného rozdělení a souběhů.

Proudové řízení měří True-RMS proud všech fází, rozsah nejméně 0–50 A, obnova do 1 s. Při překročení **23 A po 1 s** na kterékoli fázi odebere povolení stykače patrony TV. Při trvajícím překročení **24 A po 2 s** po odložení patrony uzavře **IN4 /TBI.1 1–2**, Demand control = Heat source OFF. **IN4 zastavuje všechny tepelné zdroje včetně kompresoru, nikoli pouze BH1.** IN5 se pro odlehčení nepoužije, protože vyvolává provoz samotného dohřevu.

Přívod kompresoru a elektroniky se proudovým řízením neodpojuje. Znovupovolení zdroje až po nejméně 10 minutách od posledního vypnutí a 120 s stabilní rezervy na všech fázích: při odstaveném zdroji musí měřený proud +rezervovaných **12,35 A na fázi** zůstat ≤21 A. Jde o maximum 8 A kompresoru +4,35 A BH1. Patrona se připojuje až po ustálení zdroje, pouze když na L3 zbývá pro jejích 10,9 A rezerva do 21 A po dobu 120 s. Bez přičtení příkonu opět připojovaného spotřebiče by vznikalo opakované vypínání. Při poruše proudového řízení se patrona zablokuje a vyhlásí porucha. Nedokončený hygienický cyklus se zopakuje; ochrany a bezpečnostní stavy FTC zůstávají podle výrobce. Funkční postup VYT-05 se přezkouší se skutečnými spotřebiči.

Pro externí zásobník se použije čidlo **PAC-TH011TK2-E / THW5B**, konektor CNW5. Třícestný ventil se připojí na **OUT4**; při překročení dovoleného proudu 0,1 A přes relé. 230V řídicí výstup **OUT9** ovládá oddělovací relé a stykač patrony. Výkon patrony se nepřipojí přímo k desce. IVAR BO/C2 a CH/C1 se slučují přes oddělovací relé, výstupy Y1 jednotlivých FCU se nespojují. Signály, čidla a komunikace se oddělí od silových přívodů.

Schéma rozvaděče obsahuje samostatné třífázové pevné přívody pro TČ a záložní ohřívač a jednofázový přívod patrony. Půdorysné trasy hydrobox/patrona/HERU zbývá dopracovat. Návrh ELE ověří uložení, délky, úbytky napětí, zkratové poměry, vypínací podmínky, selektivitu, ochrany kompatibilní s měničem, místní odpojení a zóny koupelny.

## 12. Technické údaje a tepelná bilance

| Parametr | Hodnota / stav |
|---|---|
| Koncové jednotky | 6: 4× IVAR.SL DC600, 1× IVAR.SL DC1000, 1× Reverso BT400 |
| Zdroj | Mitsubishi Electric PUZ-SWM80YAA + ERSF-YM9E, 3~400 V, třída 8 kW při A2/W35; 9kW dohřev omezen na 3 kW pro 3×25 A |
| Vnitřní teploty | V zimě 20 °C, koupelna 25 °C; v létě 25 °C |
| Voda prostorového okruhu | **40/35 °C topení; 7/12 °C chlazení** |
| Zásobník TV / uživatelé | QUANTUM Q7-400-WWM, 400 l / 4 osoby |
| Suterén | Nevytápěný; hlavní kontrola +5 °C, citlivost 0 a −15 °C |
| Zimní venkovní teplota | −15 °C |
| Návrhově korigovaná ztráta | **4,53 kW** při suterénu +5 °C; 4,63 kW při 0 °C; 4,93 kW při −15 °C |
| Výkon TČ A−15/W40 | **7,00 kW tabulkové maximum**; rezerva 2,47 /2,37 /2,07 kW pro uvedené suterénní varianty |
| Letní odhad +32 °C / RH 50 % | Stínění všech oken, nezávazný předpoklad g 0,60 /činitel 0,35: **4,31 +1,72 =6,03 kW** |
| Chladicí výkon TČ | Reference A35/W7 **7,10 kW**; proti odhadu 6,03 kW rezerva 1,07 kW. Interpolované maximum A32/W7 **8,30 kW** je podmíněno průtokem a spádem |
| Průtoky / tlaková cesta | Zdroj 1320 l/h; šest otevřených větví 1320 l/h; kontrolní cesta 53,7 kPa proti dostupným 55 kPa, VYT-05 |
| Vodní objem | FCU 6,84 l (IVAR 6,32 + Reverso 0,52); Regulus PS50ZC 51 l; horní kontrolní objem uzavřené soustavy 159,6 l; při nabíjení TV aktivní objem nejméně 34 l |
| TV | 55 °C, odběr 300 l/den při 40 °C, asi 12,05 kWh/den včetně štítkové ztráty; jediná dolní 2,5kW patrona jako pomoc při souběhu vytápění |
| Roční potřeba tepla a elektřiny | Navazuje na samostatný PENB; zde se roční energie neodhaduje z návrhového výkonu |

### 12.1. Zimní ověření

VYT-02 používá deklarované λ a teploty 20 °C, v koupelně 25 °C: asi **4,81 kW** při suterénu −15 °C a **4,43 kW** při +5 °C. VYT-03 používá návrhové korekce λ: **4,93 /4,53 kW** pro stejné suterény. Při suterénu +5 °C připadá na přízemí asi **2,52 kW** a podkroví **2,01 kW**. Vnitřní přestupy tepla z koupelny se mezi místnostmi bilančně vyrovnají. Prostorové vytápění zvolený zdroj pokrývá s rezervou; hodnoty nejsou garancí při jiné infiltraci, účinnosti větrání či tepelných mostech.

Každá přízemní místnost včetně chodby má vlastní FCU. Horní chodbu vytápí FCU přízemní chodby přirozeným prouděním otevřeným schodištěm; WC je temperováno okolními místnostmi. Denní ohřev TV spotřebuje ideálně asi 2,11 h při A−15/W55, avšak skutečný přenos spirálou a dokončení na 55 °C závisí na dodávce. Automatická pomoc zůstává dostupná pro souběhy; samotná vyhovující ustálená bilance nezaručuje celodenní chod bez dohřevu.

### 12.2. Letní odhad

VYT-04 vychází z aktuálních ploch a orientace, čtyř uživatelů, +32 °C venku a 25 °C uvnitř. Venkovní stínění je navrženo na všech oknech. **Solární vlastnosti skla nejsou předepsány**; pro hlavní orientační odhad se používá g =0,60 a činitel spuštěného stínění 0,35, podíl skla 75 %. Zahradní průčelí má azimut asi 147° a uliční asi 327°. Nezapočítává se stínění okolím, přesahy ani časový posun akumulace.

**Hlavní odhad při venkovní RH 50 % je 6,03 kW**, z toho přibližně 4,31 kW citelně a 1,72 kW latentně. Proti referenčním 7,10 kW Mitsubishi zbývá asi **1,07 kW**. Při venkovní RH 40–60 % vychází přibližně **5,31–6,76 kW**. Vlhkostní citlivost není normovým klimatickým intervalem. Při stejném účinnějším stínění 0,25 mění zvýšení g z 0,50 na 0,60 odhad pouze z 5,57 na 5,71 kW. Slabší stínění 0,50 s g =0,65 dává při RH 50 % asi 6,65 kW. Výsledky jsou citlivostmi, nikoli přejímacími mezemi výrobků nebo neomezenou zárukou vnitřní teploty.

**Nízká rychlost při chlazení pokojů 0.01–0.03:** referenční INNOVA SL600 uvádí citelně 830 W při 7/12 °C a vzduchu 27 °C; orientační přepočet LMTD na 25 °C dává asi **734 W**. Hlavní místní citelné špičky jsou přibližně **722 /647 /696 W**. Bez výkonové srážky je odhad těsně pokrývá, ale 15% srážka by dala jen 624 W. Trvale nejnižší rychlost při letních špičkách proto není prokázána; potřeba vyšších otáček závisí na skutečném skle, stínění, průtoku a provozních ziscích. Zimní rezerva sama letní nízkorychlostní provoz nepotvrzuje.

Místní citelná zátěž obývacího pokoje je v hlavním odhadu asi **2,23 kW** proti odhadu maxima SL1000 při 25 °C asi 2,56 kW. Prostorové dimenze a otevřené průtoky VYT-05 zůstávají. Zdrojové maximum A32/W7 asi 8,30 kW vyžaduje při 22 l/min spád asi 5,41 K; nejde o automaticky dostupný výkon při přesných 7/12 °C ani v tichém režimu. Vliv členění místností, polohy čidel a přerušení chlazení při TV se zohlední při provozu.

## 13. Závěr a podmínky realizace

Zvolená soustava obsahuje šest FCU, třífázový split Mitsubishi PUZ-SWM80YAA +ERSF-YM9E, 51l sériový buffer a samostatný 400l zásobník TV. Prostorové vytápění při referenční vodě 40/35 °C a požadavku 20 °C, v koupelně 25 °C, vychází v uvedené zimní bilanci. Letní odhad se stíněním všech oken podle funkčního zadání a výpočtových předpokladů v kapitole 2.4 při zkušební venkovní RH 50 % vychází pod referenčním výkonem zdroje. Místní výkony FCU při odlišných zkušebních podmínkách jsou výpočtovým odhadem, nikoli novou výrobní certifikací. Horní chodba je podle přijaté koncepce vytápěna prouděním ze spodní chodby; WC přestupem z okolních místností.

**VYT-05 uzavírá návrhovou koncepci hydrauliky, regulačního propojení, TV, proudových priorit a výplní otvorů.** Definuje otevřené průtoky, dimenze, přepínací ventil, Reverso IRC/V2AM, rozhraní FTC, 55 °C běžný ohřev a týdenní hygienický režim. Nevyžaduje výběr značky oken ani typu stínicího boxu, při zachování tepelnětechnických a akustických požadavků a venkovního stínění všech oken; solární faktor zasklení se nepředepisuje.

Zásobník Quantum a primární větev TV se provedou podle společně platných výkonových, objemových a tlakových požadavků kapitoly 4.2 a VYT-05. Tyto meze jsou zahrnuty do kontroly čerpadla, expanze a časové bilance. Příprava TV zahrnuje dolní elektrický dohřev a hygienický režim. Dodávka TČ zachová zvolenou sestavu a výrobcem deklarované maximum normálního provozu 60 dB(A). Koncové jednotky splní pracovní výkony při teplotách a režimech stanovených v kapitole 5.

Část ELE dokončí skutečné přívody, kabelové výpočty, ochrany a provedení rozvaděče podle definované funkční logiky. Při montáži se vytyčí potrubí a gravitační kondenzát v uvedených trasách a délkových/tlakových obálkách, ověří prostupy, podpory a servisní přístupy. Nejde o novou koncepční volbu investora.

Při zprovoznění se změří průtoky ve všech krajních stavech a režimu TV, vyváží šest větví, odzkouší kondenzát, proudové priority a opětovné povolení bez opakovaného spínání, nastavení čidel a prohřátí zásobníku při hygienickém cyklu. Budoucí zkoušky nejsou vydávány za již provedené.

Roční energie vytápění, chlazení a TV včetně elektrického dokončení a hygienických cyklů bude koordinována se samostatným PENB. PENB se nezaměňuje s podrobným výpočtem návrhové ztráty každé místnosti.
