# D.1.2.1-VYT-01. Vytápění a chlazení

## Technická zpráva – pracovní návrh

| Identifikační údaj | Hodnota |
|---|---|
| Stavba | RD Lažánky |
| Investor | Ing. Jiří Bobek |
| Autor návrhu | Ing. Jiří Bobek |
| Stupeň dokumentace | DSP – pracovní návrh profesní části |
| Datum | 29. 11. 2026 |
| Hl. ing. projektu | Ing. Josef Chovan |
| Zod. projektant | Ing. Josef Chovan |
| Katastrální území | Lažánky u Blanska, 679453 |
| Pozemky řešené stavební dokumentací | 105, 106/1, 103/2 |

Zpráva zachycuje zvolenou sestavu se šesti FCU, topnou vodou **40/35 °C** a požadavkem **20 °C ve všech vytápěných prostorech**. Zimní bilanci obsahuje VYT-02, aktualizované ověření zdroje, koncových jednotek a TV VYT-03 a orientační letní zátěž VYT-04. Investorem je zvolen 7kW LG pro větší výkonovou rezervu; ztráta budovy se touto změnou nemění. Přijata je koncepce vytápění horní chodby od přízemní FCU přirozeným prouděním otevřeným schodištěm a temperování vnitřního WC z okolních místností. Letní návrh počítá s venkovním stíněním zahradních oken. TODO zůstává u regulace a přípravy TV, elektrické koordinace a roční energie, která se převezme z PENB.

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
| Vnitřní teplota při vytápění | 20 °C podle požadavku investora, včetně koupelny |
| Vnitřní teplota při chlazení | 25 °C podle požadavku investora |
| Letní venkovní podmínky a návrhová vlhkost | +32 °C; orientační výpočet při venkovní RH 40/50/60 %, vnitřní 25 °C / 50 % RH; nejde o ověřenou klimatickou návrhovou dvojici |
| Suterén | Bez aktivního vytápění a chlazení; hlavní technická kontrola při +5 °C, citlivost při 0 a −15 °C; skutečná teplota není výpočtem stanovena |
| Počet uživatelů pro přípravu TV | 4 osoby |

### 2.3. Podklady

- Aktuální stavební půdorysy, řezy a skladby konstrukcí části D.1.1 a konstrukční podklady části D.2.
- Koordinační podklady částí D.1.2 ELE – elektroinstalace, D.1.2 ZTI – zdravotně technické instalace a D.1.2 VZT – řízené větrání.
- Zadání investora: sestava LG, pět fan-coilů IVAR a jeden Thermann, vytápění i chlazení, zásobník TV 400 l, nevytápěný suterén a doplňková kamna.
- Výrobní podklady uvedené u příslušných zařízení níže.

Výstupy této profesní části tvoří tato technická zpráva a související výkresy:

- **D.1.2.1-VYT-02 – Zjednodušený výpočet tepelné ztráty.**
- **D.1.2.1-VYT-03 – Technické ověření vytápění a přípravy TV.**
- **D.1.2.1-VYT-04 – Orientační odhad letní chladicí zátěže.**
- **D.1.2.2-VYT-01 – Vytápění a chlazení, půdorys 1.NP.**
- **D.1.2.2-VYT-02 – Vytápění a chlazení, půdorys 2.NP.**

Pro dopracování jsou základními normovými podklady [ČSN EN 12831-1 – výpočet tepelného výkonu pro vytápění](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=505721) a [ČSN EN 12828+A1 – navrhování teplovodních otopných soustav](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=96137). Navazující požadavky, použitelné změny a rozsah dalších norem se upřesní podle konečného provedení zařízení.

## 3. Základní koncepční řešení

Venkovní jednotka tepelného čerpadla bude umístěna na uliční straně domu v návaznosti na suterénní průčelí. Vnitřní hydraulický modul a samostatný zásobník TV budou v koupelně 0.05 v přízemí. Jejich umístění vychází z výkresové části; osazovací a servisní prostory budou koordinovány s konkrétními výrobky.

Za hydraulickým modulem bude uzavřená dvoutrubková soustava s nuceným oběhem. Šest fan-coilů bude připojeno paralelně přes šestiokruhový rozdělovač se sběračem, vhodný pro topnou i chladicí vodu. Předběžný hydraulický návrh v kapitole 4.2 počítá s vestavěným čerpadlem, sériovou objemovou nádobou a diferenčním obtokem.

Soustava bude mít společný režim vytápění nebo chlazení. Jednotlivé místnosti budou regulovány samostatně, avšak dvoutrubkové zapojení neumožní současné vytápění jedné místnosti a chlazení jiné. Při požadavku na ohřev TV bude tepelné čerpadlo přepnuto do režimu nabíjení zásobníku; konkrétní priority a časová omezení se nastaví při uvedení do provozu.

Chodba 0.04 má vlastní **IVAR.SL DC600 pod horním ramenem schodiště**. Tato jednotka podle přijaté koncepce vytápí také chodbu 1.03 přirozeným stoupáním a cirkulací teplého vzduchu v otevřeném schodišti. Její výkonový rozpočet zahrnuje obě chodby, při suterénu +5 °C asi **776 W**. Vnitřní WC 1.02 je obklopeno vytápěnými místnostmi a temperováno přestupem tepla z těchto prostorů; samostatné těleso se zde nenavrhuje. Jeho malá ztráta se bilančně přidává k obývacímu pokoji. Jde o zvolené návrhové předpoklady; výkonová bilance není samostatným výpočtem přirozeného proudění schodištěm.

## 4. Zdroj tepla a chladu

### 4.1. Potvrzené tepelné čerpadlo

Investorem je potvrzena sestava **LG THERMA V, venkovní jednotka HU071MR.U44 a vnitřní hydrobox HN091MR.NK5**. Jde o splitovou sestavu s chladivem R32 a chladivovým propojením mezi jednotkami. Výrobce uvádí jmenovitý topný výkon **7,00 kW při A7/W35**. Tato hodnota charakterizuje katalogový provozní bod, nikoli ověřený výkon při návrhové zimní teplotě konkrétní stavby. [Podklad LG – R32 Split Hydro Box, specifikace sestavy](https://www.lg.com/gr/business/download/airsolution/Therma_V_R32_Split_Leaflet%5B20220621_225825898%5D.pdf)

Výrobní tabulka uvádí pro tuto sestavu maximální výkon **5,83 kW při A−15/W40** a **5,66 kW při A−15/W45**, včetně vlivu odmrazování. Kontrola VYT-03 s návrhovými korekcemi λ dává ztrátu **4,80 kW** při suterénu −15 °C a **4,40 kW** při suterénu +5 °C. Při W40 tedy zbývá asi 1,43 kW při suterénu +5 °C a asi 1,03 kW v konzervativním případě −15 °C. Nejde o automatickou rezervu pro ohřev TV nebo zátop ani o výkon v tichém režimu. Ponechává se automatický elektrický dohřev, v zimní bilanci se nepředpokládá obsluha kamen. Minimální modulace a počet startů nejsou z těchto maximálních výkonů určitelné. [LG – tabulka maximálních výkonů R32 Split, strana 2](https://www.lg.com/content/dam/channel/wcms/hu/business/download/airsolution/2021_THERMA_V_%28AWHP%29_R32_Split_R410A_Split_leaflet_0302_FIN_20211102_223018918_.pdf).

Hydrobox obsahuje hydraulické a zabezpečovací prvky; pro tuto variantu katalog uvádí elektrický dohřev 6 kW ve dvou stupních, expanzní nádobu 8 l a pojistný ventil 3 bar. Předběžná kontrola expanze a prostorového bodu bivalence je v příloze VYT-03; neznamená zákaz dohřevu nad tímto bodem. Souběhy, režim TV a definitivní nastavení se ověří podle skutečného zapojení. [Technické údaje LG](https://www.lg.com/gr/business/download/airsolution/Therma_V_R32_Split_Leaflet%5B20220621_225825898%5D.pdf)

### 4.2. Hydraulické uspořádání

#### 4.2.1. Průtok a dostupný objem vody

Pro sestavu 7 kW uvádí LG jmenovitý průtok **20,1 l/min = 1,206 m³/h**, doporučené minimum **15 l/min** a disponibilní dopravní výšku **7,0 m vodního sloupce** při jmenovitém průtoku. Hodnota 7 l/min, uváděná pro vybavení průtokovým snímačem, není návrhovým průtokem soustavy. Instalační návod pro provedení s vestavěným záložním ohřívačem požaduje nejméně **20 l** vody. [LG – Engineering Product Data Book, MFL66101114, kapitola Hydraulic Performance](https://cms.intermetal.bg/storage/uploads/2022/07/20/62d7c8195b938PDB-R32-heatpump-KR_ThermaV_SplitR32_50Hz_HP_EU_MFL66101114_5BPU0-03DNov.2021_compressed.pdf), [LG – instalační návod, objem a expanze](https://www.manualslib.com/manual/3447006/Lg-Therma-V-Hn091mr.html?page=99).

Pět výměníků IVAR obsahuje **6,32 l** vody (4 × 1,13 + 1,80 l); vodní objem šestého výměníku Thermann není doložen. Při uzavření jejich ventilů navíc tento objem přestává být průtočně dostupný. Pitná voda v zásobníku TV o objemu 400 l se do tohoto požadavku vůbec nezapočítává.

Navrhuje se proto **objemová nádoba přibližně 50 l v sérii ve vratné větvi prostorového topení/chlazení**. Referenční výrobek **Regulus PS 50 ZC, kód 21717**, má skutečný objem 51 l, hrdla G 1", parotěsnou izolaci a rozsah 5–95 °C / nejvýše 4 bar. Vyhovuje vodě 7/12 i 40/35 °C a soustavě jištěné na 3 bar. Nejde o nádrž pitné vody. Dva návarky se využijí pro sériové zapojení, ostatní se zaslepí podle návodu. Rozměry s izolací Ø480 × 579 mm; pro zavěšení uvažovat hmotnost naplněné nádoby přibližně 90 kg a přístup k odvzdušnění. Nádoba je osazena na schodišťové straně koupelnové stěny v 1.NP, pod horním ramenem schodiště, mimo střední podestu. Dno je 200 mm nad hotovou podlahou; připojení vratné větve projde koupelnovou stěnou. Podrobné potrubí a armatury se koordinují při instalaci. [Regulus – PS 50 ZC](https://www.regulus.cz/cz/akumulacni-nadrz-ps-50-zc.21717).

Mezi přívodem k rozdělovači a vratným sběračem **před objemovou nádobou** bude diferenční obtok. Referenčně **Caleffi 519500, G 3/4", nastavitelný 10–60 kPa**, nikoli vysokotlaká varianta 519504. Obtok i nádoba musí zůstat dostupné při uzavření všech šesti místních ventilů. Nastavení obtoku a čerpadla musí při této zkoušce zajistit nejméně 15 l/min přes hydrobox a nádobu; samotné osazení obtoku průtok nezaručuje. Za výchozí bod se uvažuje otevření přibližně 20 kPa, konečná hodnota se určí z charakteristiky ventilu a měřením. [Caleffi – řada 519, charakteristiky a seřízení](https://raccoltar.caleffi.it/prodotti/prod519/01007_it.pdf).

Pro aktuální 7kW zdroj se **ponechává 51l nádoba**. Samotný stále průtočný buffer překračuje minimum LG 20 l; součet vody v otevřené prostorové větvi podle kontrolních délek je asi 107,5 l plus Thermann. Změna výkonu TČ sama nevyžaduje zvětšení nádoby. Těleso s izolací zabírá **480 × 579 × 480 mm (šířka × výška × hloubka)**; s montážní rezervou se počítá s vyložením 500 mm od stěny. Obdélníkový obal samotného tělesa má půdorys 0,23 m². Mezi podpěrným sloupkem podesty a FCU je 1120 mm, nádoba je vystředěna s 320 mm na každé straně pro připojení. Nad horní hranou nádoby zbývá nejméně přibližně 789 mm k současné konstrukci schodů; před nádobou je přibližně 580 mm k půdorysu druhého ramene. Kotvení se navrhne do zdiva pro naplněnou nádobu. Prázdná nádoba má přibližně 38 kg, s vodou nejméně 89 kg. [Regulus – technický list PS50ZC](https://www.regulus.cz/download/_/p.21717/tl_cz_technicky-list_ps-50-zc.21717.380947.20260713162236223000.pdf).

Při využitelném rozdílu 5 K je kapacita 51 l asi 0,297 kWh: ilustračně 8,9 min proti přebytku 2 kW. Větší 97l provedení by uchovalo asi 0,564 kWh, tedy 16,9 min při stejném přebytku; jde o srovnání objemů, nikoli předpověď startů. Zvětšení má smysl při doloženém nadměrném cyklování. Objem 51 l nepotvrzuje konkrétní minimální dobu běhu kompresoru. Ta závisí na jeho modulaci, hysterezi a okamžité zátěži; při uvádění do provozu se ověří četnost startů a odmrazování.

#### 4.2.2. Zapojení

Hydrobox s vestavěným čerpadlem → **třícestný přepínací ventil TV** → buď šest paralelních fan-coilů, nebo výměník zásobníku QUANTUM. Vratná voda z fan-coilů a z jejich obtoku prochází sériovou 51l nádobou; vratná voda z výměníku TV se připojí až za ní. Společná vratná větev vede přes magnetický odlučovač nečistot a předepsaný filtr do hydroboxu. Doplní se uzávěry, plnění, vypouštění a odvzdušnění přístupných nejvyšších míst. Mezi pojistným zařízením a chráněnou částí nesmí běžná poloha servisních uzávěrů zrušit jejich propojení.

Toto zapojení neohřívá celý chladicí buffer při každém letním nabíjení TV. Pro samostatnou větev TV však musí být před objednáním ověřen i její dostupný vodní objem a odpor. QUANTUM ve zveřejněném listu neuvádí objem vody výměníku ani jeho tlakovou charakteristiku. List Hu.Ray pro stejně označený Q7 400 WWM se shodnou plochou 4,7 m² a rozměry uvádí **25 l** a ztrátu **186 kPa při 5,6 m³/h**; kvadratický přepočet na nový průtok 1,206 m³/h vychází přibližně 8,6 kPa. Jde pouze o podpůrný údaj pro předběžný návrh, **nikoli o potvrzení parametrů dodávky QUANTUM**. Nově dohledaný Hu.Ray uvádí také 42 kW při průtočné zkoušce 50/30–45/10 °C a 30,2 kPa při 1,81 m³/h, což po přepočtu dává 13,4 kPa. Rozpětí 8,6–13,4 kPa je odhad ze srovnávacích listů, nikoli potvrzení Quantum. Dodavatel má potvrdit objem a skutečnou charakteristiku výměníku. Součet dostupné vody ve výměníku, příslušném potrubí a hydroboxu musí i v režimu TV splnit nejméně 20 l; výměník sám nemusí mít 20 l, pokud vyhovuje součet. Pokud by dostupný objem nedosáhl minima LG, doplní se objem do této větve samostatně. [Hu.Ray – Q7 WWM, srovnávací výrobní podklad](https://huray.hu/ckfinder/userfiles/files/Huray%20T%C3%A1rol%C3%B3k/WWM/HRQ7WWM02.pdf).

Hydraulický oddělovač ani druhé oběhové čerpadlo se v základní variantě **nepřidávají**. Dvoutrubkový sériový buffer je objemová nádoba, nikoli čtyřhrdlové hydraulické oddělení se samostatným sekundárním čerpadlem.

#### 4.2.3. Předběžné dimenze a tlaková kontrola

Pro vodu a krátké domovní trasy se předběžně volí vícevrstvé potrubí s kyslíkovou bariérou: společná vedení **32 × 3 mm, světlost 26 mm**; samostatné větve k SL 600 **20 × 2 mm, světlost 16 mm**; větev k SL 1000 **26 × 3 mm, světlost 20 mm**. Dodržují se tím minima IVAR 16 / 20 mm pro modely 600 / 1000. Průměr závitu připojení G 3/4" Eurokonus není světlostí celé větve. Příslušné Eurokonus přechody musí odpovídat vybranému potrubnímu systému. Větev Thermann se předběžně uvažuje 20 × 2 mm, připojení a tlakový odpor se potvrdí podle dodávky.

| Kontrolní vedení | Průtok pro kontrolu | Součet délky přívodu a zpátečky | Rychlost | Ztráta přímého potrubí |
|---|---:|---:|---:|---:|
| Společné vedení, světlost 26 mm | 1,206 m³/h | 20 m | 0.63 m/s | 4.4 kPa |
| Větev k SL 600, světlost 16 mm | 0,300 m³/h | 20 m | 0,41 m/s | 4,1 kPa |
| Větev k SL 1000, světlost 20 mm | 0,450 m³/h | 20 m | 0,40 m/s | 2,9 kPa |

Tabulka je **výpočet předběžného rozsahu, nikoli zaměření tras nebo nastavení průtoků místností**. Použita voda při přibližně 10 °C, Darcy–Weisbach, hladké potrubí a součinitel tření podle Blasia; místní odpory nejsou zahrnuty. K těmto hodnotám je pro kontrolu rezervováno dalších 50 % na místní odpory potrubí, 10 kPa na společné armatury/nádobu/filtr, 10 kPa na rozdělovač a vyvážení a přibližně 6,5 kPa na výměník SL 1000 při 0,450 m³/h. Plně otevřený ventil IVAR.139 má Kvs 3,60; při tomto průtoku přidá přibližně 1,6 kPa. Kontrolní nejnepříznivější cesta tak vychází přibližně **40 kPa**, oproti katalogově dostupným přibližně **69 kPa**. Pro zvolené předpoklady je vestavěné čerpadlo dostatečným výchozím řešením; katalogový údaj čerpadla i rezervu je nutné ověřit pro skutečné nastavení a konečné trasy.

Průtok místnosti se určí z její skutečné ztráty/zátěže, přibližně **q [l/h] = 860 × P [kW] / ΔT [K]**. Není správné současně nastavit katalogové maximální průtoky všech fan-coilů: součet jmenovitých průtoků pěti IVAR při 45/40 °C je 2,890 m³/h ještě bez Thermann a odpovídá vyššímu tepelnému výkonu než tato sestava TČ. Při menším součtu průtoků větví doplní potřebný průtok hydroboxu obtok. Konečné vyvážení po místnostech zůstává navázané na výpočet zátěží.

Hodnota 1,206 m³/h při spádu 5 K odpovídá přenosu přibližně 7,0 kW. Při návrhu souběhu kompresoru a elektrického dohřevu se ověří také celkový přenášený výkon, průtok a přípustný spád; uvedená tlaková kontrola sama nepotvrzuje přenos součtu 7,0 + 3 kW při stejném spádu a průtoku; dohřev je pro přívod 3×25 A navržen s omezením na 3 kW podle kapitoly 11.2.

Kontrola VYT-03 používá šest větví, návrhově korigované ztráty při 20/−15 °C, suterén +5 °C a delší 30m větve (součet přívodu a zpátečky). Součet bilančních průtoků vychází **758 l/h**, nejnepříznivější kontrolní cesta asi **46,9 kPa** proti dostupným 68,7 kPa. U Thermann se pouze rezervuje 10 kPa pro výměník a 10 kPa pro ventil, nejde o potvrzené odpory. Zdroj 1206 l/h doplňuje obtok asi 448 l/h; smíšená zpátečka vychází asi 36,9 °C. Horní chodba je přiřazena FCU přízemní chodby, vnitřní WC bilančně obývacímu pokoji. Rozsah měřidel musí pokrýt zhruba 6 l/min horní větve i malé koupelnové průtoky; skutečné trasy a průtok při zavřených ventilech se ověří.

#### 4.2.4. Referenční příslušenství a kompatibilita

Jde o návrh příslušenství ke koordinaci a objednání, nikoli o tvrzení, že je již součástí dodávky hlavních zařízení.

| Položka | Množství a referenční řešení | Ověření / podmínka |
|---|---|---|
| Oběh a expanze topné vody | Vestavěné čerpadlo, 8l expanze a 3bar pojistný ventil LG | Druhé čerpadlo ani další topnou expanzi nyní nepřidávat; ověřit konečný objem a statickou výšku podle kap. 9 |
| Objemová nádoba | 1× Regulus PS 50 ZC, 51 l | Vhodná pro topení i chlazení; sériově ve vratné prostorové větvi |
| Diferenční obtok | 1× Caleffi 519500 | Zajistit změřených ≥15 l/min při uzavřených jednotkách; zaizolovat i armaturu |
| Rozdělovač se sběračem | 1×, šest větví, společná připojení přibližně DN25 | Pro chlazení, s možností měření/vyvážení malých průtoků a parotěsnou izolací; konkrétní výrobek podle rozsahu průtoků |
| Ventilové sady FCU | 5× **IVAR.139, V20139**, 2cestný ventil s 230V elektrotermickou hlavicí a regulačním šroubením | Výrobce určuje pro SL/SLI; včetně izolace. Sada IVAR.661 je pro SLS a nenahrazuje ji |
| Thermann – ventil a regulace | 1× kompatibilní ventil a místní řízení výrobce; referenčně THE-RT Wi-Fi/Modbus | Ověřit zapojení ventilu a centrální režim topení/chlazení; při THE-RT výrobce uvádí zrušení IR ovládání. IVAR sada se na Thermann nepoužije |
| Místní regulace | 5× **IVAR.644, ECA644II**, pro dvoutrubkový systém | Řízení DC motoru a 230V výstup Y1 pro uvedenou hlavici; běžný termostat pro třírychlostní AC motor není náhradou |
| Podlahové podpěry | 5 sad **IVAR.LC 0605, LC0605II** | Podpěry jsou samostatné příslušenství; model počítá s 80mm prostorem pod skříní |
| Ohřev TV – přepínání | 1× **LG OSHA-3V** | LG uvádí pro tuto řadu; přepínací ventil, nikoli směšovací ventil. Ověřit G1" přechody, orientaci a 230V SPDT zapojení podle dodávky |
| Ohřev TV – čidlo a řízení | 1× **LG PHLTA** | Včetně tankového čidla **PHRSTA0** a prvků pro spínání dohřevu; stejné čidlo nekupovat podruhé. Čidlo LG osadit do vhodné jímky QUANTUM |
| Chlazení hydroboxu | 1× **LG PHDPC**, s odvodem kondenzátu | Pro HN091MR.NK5; **PHDPB není správnou variantou pro tento hydrobox** |
| Pomocný dohřev TV | Předběžně **Dražice TJ 6/4" – 2,5 kW, 230 V**, se samostatným bezpečnostním termostatem | Elektricky pod limitem PHLTA 3 kW, závit odpovídá možnosti TJ uvedené QUANTUM. Pro návrh se předpokládá, že zástavbová délka 405 ±10 mm vyhovuje zásobníku a nekoliduje s výměníkem. Běžné těleso 3,3 kW nelze prostě nahradit za 2,5 kW |
| Zabezpečení pitné vody | Redukce na předběžně 3 bar, zpětná armatura, pojistný ventil předběžně 6 bar, **pitná expanzní nádoba 25 l**, směšování TV proti opaření | Samostatný okruh pitné vody podle kap. 9; nespojovat s topnou 8l expanzí |
| Filtrace a servis | Magnetický odlučovač, předepsaný filtr, uzávěry, odvzdušnění, plnění a vypouštění | Dimenzovat na ≥1,206 m³/h a započítat skutečné odpory; záslepky, spojky a izolace podle montáže |
| Kondenzát | 6 odvodů FCU + odvod z vaničky hydroboxu | Gravitačně, případně čerpadla pouze podle skutečných výšek; kontrolovatelná ochrana proti zápachu a poruchové blokování chlazení |

Podklady pro kompatibilitu: [IVAR – ventilové sady, zejména str. 2–5](https://www.ivarcs.cz/www/storage/Folder_File/82001-84000/6992b5c5-1a6f-4872-8005-f4f477171877_file_csnavod-ivar-661-361-662-205-ventily.pdf), [IVAR – regulace, zejména str. 57–62](https://www.ivarcs.cz/storage/Folder_File/78001-80000/fc078428-b5f0-420e-8603-603d0b21f574_file_csnavod-instalace-regulace-fancoily-ivar-749-649-644-647-b3v-08-2024.pdf), [IVAR – podstavce LC0605II](https://www.ivarcs.cz/katalog/tepelna-technika/nosne-podstavce-p142556/), [LG – katalog příslušenství](https://www.intechna.cz/fotky81432/katalog/LG-ThermaV-Split-5-9%20kW-2022.pdf), [LG – návod PHLTA, limit dohřevu 3 kW](https://manuals.plus/m/c05fefe7fcedae3f6336e85b7820f6eef804f83637456fff6d2d24be7f8f5fa5), [Dražice – TJ 6/4"](https://www.dzd.cz/prislusenstvi/pro-ohrev-vody/elektricka-topna-jednotka-tj-6-4).

### 4.3. Venkovní umístění

Jednotka LG HU071MR.U44 je umístěna u východního uličního rohu, východně od garážového otvoru, s výfukem směrem do ulice. Garážový otvor začíná 700 mm od vnitřního líce východní suterénní stěny; mezi otvorem a jednotkou je 300 mm. Zadní strana jednotky je 300 mm před dokončenou fasádou a východní okraj přesahuje dokončený roh přibližně o 150 mm.

Jednotka bude osazena na únosnou konstrukci s omezením přenosu vibrací do domu. Osazení musí umožnit proudění vzduchu, servis a odvod vody z odmrazování. Umístění v blízkosti suterénních otvorů, garáže a přístupových tras bude koordinováno tak, aby voda nezpůsobovala namrzání používaných ploch.

Hluk u sousedních rodinných domů je výpočtově posouzen v kapitole 4.3.1 pro zvolené stanoviště a katalogový běžný provoz. Montáž zahrne antivibrační uložení a zamezení přenosu vibrací do stavebních konstrukcí.

#### 4.3.1. Výpočtové posouzení hluku u sousedních domů

Výrobce LG uvádí pro **HU071MR.U44 hladinu akustického tlaku 38 dB(A) ve vzdálenosti 5 m v běžném režimu**, v tichém režimu 36 dB(A). Odpovídající hladiny akustického výkonu jsou 60 / 58 dB(A). Referenční tlakové údaje platí pro volné pole se směrovým činitelem Q = 2. [LG – technické údaje a výpočtové podmínky, str. 6](https://www.lg.com/bg/business/download/airsolution/THERMA%20V%20%28AWHP%29%20Split%20series%20leaflet%5B20240322_195422398%5D.pdf).

Sousední rodinné domy jsou od středu venkovní jednotky vzdáleny vodorovně **14,74 m a 14,87 m k nejbližšímu líci fasády**. Pro kontrolu chráněného venkovního prostoru staveb se vzdálenosti zkracují o 2 m. Výpočet nepřipisuje žádný příznivý účinek převýšení sousedního domu ani stínění překážkami. Zahrnuje geometrický útlum a **přirážku 3 dB za odraz od vlastní fasády za jednotkou**:

**Lp(r) = 38 − 20 log10(r / 5) + 3 dB.**

Běžný katalogový provoz se uvažuje po celou hodnoticí dobu, tedy i po celou nejhlučnější noční hodinu. Výsledek proto není založen na zkrácené době běhu nebo na zapnutí tichého režimu.

| Sousední dům | Vodorovně k fasádě | Kontrolní vzdálenost r | Běžný režim | Tichý režim | Rezerva proti nočnímu limitu s tónovou složkou 35 dB(A) |
|---|---:|---:|---:|---:|---:|
| Pravý RD na parcele 107 | 14,74 m | 12,74 m | **32,9 dB(A)** | 30,9 dB(A) | **2,1 dB** |
| Levý RD na parcele 102 | 14,87 m | 12,87 m | **32,8 dB(A)** | 30,8 dB(A) | **2,2 dB** |

Pro hluk stacionárního zdroje v chráněném venkovním prostoru obytných staveb se použijí následující hygienické limity podle § 12 a přílohy č. 3 NV č. 272/2011 Sb.:

| Posuzovaný provoz | Denní limit | Noční limit |
|---|---:|---:|
| Bez tónové složky | 50 dB(A) | 40 dB(A) |
| S tónovou složkou, včetně korekce −5 dB | **45 dB(A)** | **35 dB(A)** |

[NV č. 272/2011 Sb., § 12 a příloha 3](https://www.zakonyprolidi.cz/cs/2011-272#p12).

**Výsledek výpočtu:** Příspěvek tepelného čerpadla u obou posuzovaných sousedních rodinných domů nepřesahuje **32,9 dB(A)**. **Při uvedeném katalogovém provozu je hygienický limit u obou sousedních domů výpočtově splněn ve dne i v noci, a to i při uplatnění korekce na tónovou složku.** Proti nejpřísnějšímu posuzovanému limitu 35 dB(A) zbývá nejméně 2,1 dB. Splnění v tomto výpočtu nevyžaduje tichý režim; ten hladinu dále snižuje o 2 dB. Výpočtovým vstupem pro tento závěr je deklarovaný běžný režim 38 dB(A) v 5 m a výše uvedené podmínky šíření.

#### 4.3.2. Vlastní pokoj 0.03 – zavřené akustické okno

Pro **všechna okna na uliční fasádě se předepisuje Rw + Ctr ≥ 40 dB za celé zavřené okno včetně rámu**, doložené pro objednané rozměry a způsob otevírání. Vyšší neprůzvučnost je přípustná. Pokoj 0.03 je větrán mechanickou soustavou s rekuperací; pro běžný provoz se předpokládá zavřené okno. Těsné osazení a řešení prostupů musí zachovat akustickou ochranu fasády. U dodávky se doloží úplný zápis Rw(C; Ctr); samotné Rw ≥ 40 dB ani stejná hodnota za samotné zasklení požadavek nenahrazují.

Požadavek je dosažitelný katalogovým akustickým provedením: výrobkový list plastového okna **Internorm KF 410** uvádí pro konfiguraci 3ND hodnotu **47(−1; −4) dB**, tedy Rw + Ctr = **43 dB**; český katalog systému **Reynaers SlimLine 38** uvádí **45(−1; −5) dB**, tedy **40 dB**. Jde o příklady dostupných systémů, nikoli výběr dodavatele; parametry konkrétních výplní doloží dodávka. [Internorm – výrobkový list KF 410, 08/2024, str. 3](https://wohnvision.eu/wp-content/uploads/2024/10/KF-410_Kunststoff_home-pure_23-09-2024.pdf), [Reynaers – SlimLine 38](https://www.reynaersathome.cz/wp-content/uploads/2023/11/SlimLine-38_ENG.pdf).

Ze současné geometrie vychází vzdálenost středu venkovní jednotky ke středu okna **3.67 m**, k nejbližší části výplně **2.65 m**. Stejným geometrickým přepočtem jako u sousedů, včetně přirážky 3 dB za vlastní fasádu, činí příspěvek běžného katalogového režimu přibližně **43.7 dB(A)** u středu a konzervativně **46.5 dB(A)** u nejbližší části okna. V tichém režimu jsou hodnoty o 2 dB nižší.

Pro předběžné vnitřní hodnocení se nadále uvažuje **účinný rozdíl venek–vnitř 25–30 dB**. Jde o samostatný citlivostní předpoklad pro přenos celou fasádou, nikoli o převod Rw + Ctr nebo paušální montážní ztrátu 10–15 dB. Silnější požadavek na okna se zde nepoužívá k automatickému snížení původního odhadu. Předpokládá se, že neprůsvitné části, spáry a prostupy výslednou ochranu nesníží pod tento rozsah. Ctr zohledňuje normalizované dopravní spektrum; nenahrazuje pásmové posouzení konkrétního TČ. [Saint-Gobain – Rw a korekce C/Ctr](https://www.saint-gobain-glass.com/STADIP-SILENCE).

| Účinný rozdíl venek–vnitř | Příspěvek TČ uvnitř, běžný režim | Tichý režim |
|---|---:|---:|
| 25 dB | 21.5 dB(A) | 19.5 dB(A) |
| 30 dB | 16.5 dB(A) | 14.5 dB(A) |

**Za těchto podmínek vychází samostatný vzduchem přenášený příspěvek TČ uvnitř asi 17–22 dB(A)**, tedy pod nočním limitem 30 dB(A) a také pod 25 dB(A) při použití tónové korekce podle § 11 a přílohy č. 2 NV č. 272/2011 Sb. Nejde o pásmový výpočet skutečné fasády nebo součet s VZT a dopravou. [NV č. 272/2011 Sb., § 11](https://www.zakonyprolidi.cz/cs/2011-272#p11).

Okno v této koncepci není primárním větracím otvorem; potřebný čerstvý vzduch zajišťuje VZT při jeho zavření. Tento princip odpovídá vymezení významné části fasády v § 2 NV č. 272/2011 Sb. a postupu MZ pro obytné místnosti větrané jiným způsobem než exponovanými okny. Vnitřní akustická ochrana přitom musí zůstat zachována. [MZ – větrání obytných místností a hluk, MZDR 31307/2021-1/OVZ](https://hluk.nrl.cz/Content/files/Metodicke-navody/mn-k-vetrani-obytnych-mistnosti.pdf).

Při hypotetickém vnitřním hlukovém pozadí 30 dB(A) zvýší nejvyšší uvedený příspěvek TČ výslednou hladinu pouze asi o **0,6 dB**. Skutečný hluk ulice zde není změřen, proto se jeho převaha nepoužívá jako důkaz splnění limitu. Přenos vibrací a hluku konstrukcemi se omezuje antivibračním uložením jednotky a pružným oddělením připojení; tato cesta není zahrnuta ve výše uvedeném vzdušném odhadu.

## 5. Otopné a chladicí plochy

Budou použity svisle osazené ventilokonvektory **IVAR.SL DC** s regulovatelnými ventilátory, v parapetním provedení vzhledově odpovídajícím radiátoru. Navržené řídicí moduly a připojovací sady jsou uvedeny v kapitolách 4.2 a 8. [IVAR – provedení a příslušenství řady SL DC](https://www.ivarcs.cz/katalog/tepelna-technika/fancoil-ivar-sl-p142555/)

### 5.1. Rozmístění a typy

| Označení | Místnost | Typ | Umístění |
|---|---|---|---|
| FCU-01 | 0.01 Pokoj 1 | IVAR.SL DC600 | U dělicí stěny pokojů, 750 mm od stěny zahradních pokojů |
| FCU-02 | 0.02 Pokoj 2 | IVAR.SL DC600 | Zrcadlově k FCU-01 |
| FCU-03 | 0.03 Pokoj 3 | IVAR.SL DC600 | Pod uličním oknem |
| FCU-04 | 0.05 Koupelna | Thermann Pro THE-BT400 | U stěny k pokoji 3, směrem ke sprše mimo otevřené dveře |
| FCU-05 | 1.01 Obývací pokoj + KK | IVAR.SL DC1000 | Uliční strana střední stěny, východně od velkého otvoru |
| FCU-06 | 0.04 Chodba | IVAR.SL DC600 | U schodišťové stěny pod horním ramenem schodiště |

Celkem **4× SL600, 1× SL1000, 1× THE-BT400**. Montážní přístupy k filtrům, armaturám a kondenzátu musí zůstat volné. Rozměry a připojení Thermann nejsou dosud doloženy; půdorysný obrys koupelnové jednotky zůstává schematický a nepřebírá rozměry zrušeného SL400 jako ověřenou dodávku.

### 5.2. Katalogové údaje a koordinace rozměrů

| Typ | Šířka × výška bez nožek × hloubka [mm] | Topný výkon [kW] | Celkový / citelný chladicí výkon [kW] |
|---|---|---:|---:|
| SL DC 600 | 1 135 × 579 × 129 | 3,02 | 2,81 / 2,11 |
| SL DC 1000 | 1 535 × 579 × 129 | 4,32 | 3,71 / 2,90 |
| Thermann THE-BT400 | Potvrdit výrobním nákresem | 1,45 při vstupu 50 °C / místnosti 20 °C | 1,20 celkový při 7/12 °C a 27 °C / 47 % RH; citelný nedoložen |

Hodnoty IVAR platí pro vodu 45/40 °C a vzduch 20 °C; chladicí pro vodu 7/12 °C a vzduch 27 °C suchého / 19 °C vlhkého teploměru. Pro požadovaných 25 °C v létě je nutný přepočet. [IVAR – technický list SL DC, 03/2026, str. 2–3](https://www.ivarcs.cz/storage/Folder_File/82001-84000/360054f7-d649-40dc-bfc5-9bfc64f13a35_file_cstl-ivar-sl-fancoil.pdf)

Katalogové výkony nejsou tepelnými ztrátami místností. Při návrhu se doloží výkon každé jednotky při skutečných teplotách vody a přijatelných otáčkách ventilátoru, zejména v pokojích určených ke spaní. Součet katalogových výkonů jednotek neurčuje potřebný výkon tepelného čerpadla.

Příloha VYT-03 používá zvolených **40/35/20 °C**. První odhad LMTD dává maximálně 2,34 kW pro SL600 a 3,35 kW pro SL1000. Referenční nízký SL600 vychází asi 0,931 kW, střední SL1000 asi 2,187 kW; proti rozpočtu obývacího pokoje a vnitřního WC asi 1.774 kW má střední rychlost odhadovanou rezervu. Horní chodbu nově nese FCU přízemní chodby podle koncepce uvedené v kapitole 3. Shodu referenčního INNOVA AirLeaf se skutečnou dodávkou IVAR a výkon při návrhovém průtoku je třeba potvrdit. Pro Thermann obsahuje VYT-03 transparentní odhad z analogického Thermics Zefiro Bath400: při 40/35/20 asi 0,41–0,47 kW nízko a 0,82–0,94 kW při standardním maximu, bez 150W elektrického panelu. Jeho shodné katalogové body nepotvrzují totožnost dodávky; jde o odhad, nikoli garantovaný výběr. Předběžná ztráta koupelny 0,15–0,19 kW je nižší. Akustický tlak SL600 26/34 dB(A) a SL1000 28/38 dB(A) nízko/středně v 1 m není hlukem u lůžka nebo sedačky. [Eurovent – referenční SL600](https://www.eurovent-certification.com/en/catalog/program/certificate/participant/model/show/200275034), [referenční SL1000](https://www.eurovent-certification.com/en/catalog/program/certificate/participant/model/show/200275046), [Thermann – BT400](https://www.thermannpro.cz/sortiment/fancoily/koupelnove-fancoily/).

Pro prostorovou koordinaci IVAR se používají rozměry skříní z tabulky a **80mm podlahové podpěry**, tedy celková výška 659 mm. Hydrobox má rozměry šířka × výška × hloubka **490 × 850 × 315 mm**; šířka vede podél schodišťové stěny, hloubka do koupelny. Venkovní jednotka má **950 × 834 × 330 mm** a zadní stranu 300 mm od dokončené fasády kvůli sání vzduchu. Zásobník TV má rozměry Ø710 × 1670 mm.

Rozměry kamen PISA RLU jsou 460 × 488 × 1441 mm. Předepsané požární odstupy a ochrana podlahy se koordinují samostatně podle kapitoly 8 a PBŘ.

V obývacím pokoji je navržena jediná jednotka SL 1000 na uliční straně střední nosné stěny, východně od velkého otvoru. Na úseku dlouhém 1755 mm je skříň široká 1535 mm vystředěna s odstupem 110 mm na obou koncích. Jídelní stůl včetně židlí má od čela FCU odstup 450 mm. Mezi zahradními okny se další jednotka neumisťuje.

Pro nejchladnější dny investor připouští provoz obývacího pokoje s vyššími a hlučnějšími otáčkami ventilátoru nebo doplňkové vytápění kamny na kusové dřevo. Závazným zadáním tohoto odhadu je +20 °C, předchozí varianty s +25 °C sloužily pouze k porovnání a nejsou návrhovým stavem této zprávy. Kamna zůstávají ručně obsluhovaným doplňkovým zdrojem; toto provozní rozhodnutí nenahrazuje automatické řízení elektrického dohřevu tepelného čerpadla.

Hydrobox je zavěšen **spodní hranou 1300 mm nad hotovou podlahou**, horní hranou 2150 mm. Ke spodku nosného stropu zbývá 475 mm, takže je splněn požadavek 250 mm nad jednotkou. Návod dále požaduje 200 mm po stranách. **Směrem k zásobníku TV je nově 220 mm**, tedy více než požadovaných 200 mm. Umyvadlo je posunuto k chodbě: jeho bližší hrana je 1000 mm od vnitřního líce chodbové stěny; mezi obrysy umyvadla a WC zbývá 225 mm. FCU chodby končí v rovině konce schodišťové stěny u otvoru do chodby, což uvolňuje místo pro buffer pod horním ramenem. [LG – instalační návod HN091MR.NK5, str. 61](https://www.lgklimaat.nl/media/reofgoez/installatie-handleiding-hn091mrnk5.pdf).

### 5.3. Návrhové teploty vody

| Režim | Přívod / zpátečka | Podmínky |
|---|---|---|
| Vytápění | **40/35 °C** | Venku −15 °C, všechny vytápěné místnosti 20 °C |
| Chlazení | **7/12 °C** | Interiér 25 °C; venku +32 °C; orientační vlhkostní varianty podle VYT-04 |

Topná voda se řídí ekvitermně; 40/35 °C je návrhový stav, nikoli celoroční konstantní teplota. V mírnějším počasí přívod klesá při respektování blokace ventilátorů při nedostatečně teplém výměníku. Investorem je zvolen 7kW zdroj; při A−15/W40 má výkon 5,83 kW. Přesný výkon FCU, tichý provoz a přijatá koncepce temperování místností bez těles se zohledňují při zprovoznění.

Příprava TV používá vlastní vyšší teplotu podle nabíjení zásobníku, nikoli 40/35 °C. V létě se zdroj přepíná mezi chlazením a ohřevem TV. Chladicí výkon musí být porovnán s celkovou zátěží včetně vlhkosti, citelný výkon jednotlivých FCU s místní citelnou zátěží. Provoz 7/12 °C vyžaduje funkční odvodnění a parotěsnou izolaci všech studených částí.

## 6. Potrubní rozvody a kondenzát

### 6.1. Vodní okruh

Přívodní a vratné potrubí povede z hydroboxu k rozdělovači a jednotlivým jednotkám a stoupacím vedením do podkroví. Předběžné dimenze jsou v kapitole 4.2.3; přesné trasy, prostupy a vyvážení se doplní po stanovení zátěží a skutečných délek. Silné šipky ve stávajících výkresech vyjadřují propojení zařízení, nikoli skutečnou trasu potrubí.

Potrubní systém a armatury musí být vhodné pro střídavé vytápění a chlazení. U jednotek budou přístupné uzavírací a regulační prvky umožňující hydraulické vyvážení a samostatný servis. Uložení potrubí se navrhne s ohledem na dilataci, ochranu konstrukcí a omezení přenosu hluku.

### 6.2. Chladivové propojení

Mezi venkovní jednotkou a hydroboxem bude chladivové potrubí dle instalačního návodu vybrané sestavy. Při dopracování se ověří délka, převýšení, izolace a případná úprava náplně. Prostup obvodovou konstrukcí bude utěsněn proti vodě a proudění vzduchu a koordinován s požárními a akustickými požadavky stavby.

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

Jde o určení tras a míst napojení pro koordinaci profesí, nikoli zaměření každého kolena nebo potvrzení provedených prostupů. Čerpadla kondenzátu se v této koncepci nepředepisují. Vodorovné úseky se provedou se souvislým spádem; pro IVAR nejméně **3 %**, pro Thermann podle jeho montážních pokynů. Při dopracování se ověří výšky odtokových hrdel a přípojek, potřebný spád, dimenze a možnost čištění. Prostupy stropy se koordinují s nosnými prvky. [IVAR – instalační návod, odvod kondenzátu](https://www.ivarcs.cz/storage/Folder_File/78001-80000/517b0f93-54f0-435a-9763-4f5305bea669_file_csnavod-instalace-fancoily-ivar-slc-rs-sls-nastenne.pdf)

Napojení v koupelně a v S.04 bude chráněno proti pronikání zápachu z kanalizace i při sezónním provozu chlazení. Blízkost sprchy určuje oblast napojení, nikoli nechráněné připojení do odpadního potrubí. Průchodnost a odtok se při uvedení do provozu ověří zkouškou.

Vanička **LG PHDPC pod hydroboxem** bude odvodněna místně v koupelně 0.05 do stejné kanalizační soustavy s odpovídající ochranou proti zápachu. Trasy a návaznosti se převezmou do kanalizační části; detailní instalační rozměry se stanoví při dopracování. Voda z odmrazování venkovní jednotky bude řešena samostatně s ochranou před zamrzáním a bez namrzání přístupových ploch.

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
| Pomocný elektrický ohřev | Možnost doplnění; konkrétní těleso a jeho výkon se zkoordinují s LG |

[QUANTUM – výrobkový list řady Q7-WWM, včetně energetických štítků](https://quantumas.cz/files/2024/06/quantum_produktove-listy_q7-wwm-2.pdf). Statická ztráta je katalogový údaj pro energetický výpočet, nikoli předpověď skutečné celoroční spotřeby. Osazení vychází z výkresové části; pro připojení, čištění a výměnu anody se ověří servisní prostor podle návodu výrobce.

Přepínání mezi ohřevem zásobníku a prostorovou soustavou zajistí řízená armatura podle hydraulického schématu. Návrh ověří přenosový výkon výměníku při dostupné teplotě vody z TČ, dobu dohřevu a očekávaný odběrový profil domácnosti. Z objemu zásobníku samotného nelze určit dostatečnost zdroje ani dobu ohřevu.

Pro předběžné energetické hodnocení se uvažuje teplota zásobníku TV **55 °C**. Konečné nastavení, hygienický ohřev a jeho elektrický dohřev se určí podle zvolené sestavy a návodů výrobce; elektrický dohřev musí být zahrnut do energetické bilance. V základní variantě se **předběžně neuvažuje cirkulace TV**. Potvrdí se po ověření skutečných délek, vnitřních průměrů a objemů větví a čekací doby u nejvzdálenějšího odběru. Cirkulace TV je vratný rozvod pitné teplé vody a nesouvisí s oběhovým čerpadlem otopné soustavy. Připojení studené a teplé vody, zabezpečení zásobníku na straně pitné vody a odvod z pojistných armatur řeší část D.1.2 ZTI.

Ohřev celých 400 l z 10 na 55 °C představuje přibližně **20,9 kWh**. Při hypoteticky stálém výkonu 7 kW by minimální čas byl asi 3,0 h; skutečný přenos spirálou ke konci klesá a při návrhovém mrazu není k dispozici celý jmenovitý výkon. Studený start není běžný denní odběr.

Investor potvrdil **300 l/den smíchaných na 40 °C** pro čtyři osoby, studenou vodu 10 °C. Odběr vyžaduje 10,47 kWh/den, se štítkovou ztrátou zásobníku **12,05 kWh/den** bez rozvodů. Ideálních 400 l při 55 °C odpovídá 600 l při 40 °C; skutečný využitelný objem závisí na stratifikaci, čidle a regulaci.

Při A−15/W55 má nové LG maximum **5,32 kW**. Ideální obnova 12,05 kWh tedy potřebuje nejméně **2,26 h/den**, bez omezení výměníkem. Během této přestávky a následného dohřátí prostoru vychází idealizovaná denní bilance 7kW modelu bez prostorového deficitu i při suterénu −15 °C; nejde o garanci skutečného nabití.

VYT-03 nově odhaduje čas s konečným přestupem spirály. Pro úplně promíchaných 400 l se zkouší **UA = 0,5–1,5 kW/K**, což jsou předpoklady citlivosti, nikoli výrobní data Quantum. Při průtoku LG 1206 l/h dává přívod 60 °C a dostupný výkon 7 kW za mírného počasí denní obnovu asi **1,8–2,3 h**; celý studený start 10→55 °C asi **3,0–3,5 h**. Při venku −15 °C se zkouší přívod 55 °C / výkon 5,32 kW: denní obnova do 50 °C vychází asi **1,8–2,2 h kompresoru**, následné zvýšení celého idealizovaného objemu 50→55 °C představuje 2,33 kWh nebo asi **0,93 h patronou 2,5 kW**. Při 55 °C v celém zásobníku a stejně teplém přívodu je přenos nulový; kompresor sám tento konečný stav při přívodu 55 °C nedosáhne.

Jde o odhadový scénář: skutečné rozvrstvení, čidla, teplotní obálka LG, tlakový odpor a UA mohou časy změnit. 150W elektrický panel Thermann s ohřevem TV nesouvisí. Výrobní podklad Quantum potvrzuje rodinu TJ6/4 a hrdlo ve výšce 895 mm; mechanická zástavba 2,5kW tělesa délky **405±10 mm** včetně vůle vůči spirále se pro návrh předpokládá vyhovující. Zapojení a řízení se koordinují s LG/PHLTA. Patronou osazenou vysoko nelze slíbit rovnoměrné prohřátí celého zásobníku; čidla ve výškách 595 a 1135 mm, využitelnou dodávku a hygienický režim je nutné koordinovat. Vestavěný 6kW dohřev hydroboxu a 2,5kW patrona pitné vody jsou různá zařízení.

Patrona může ohřívat TV v době, kdy kompresor opět vytápí dům. Provedou se časová omezení a přestávky nabíjení podle regulace LG/PHLTA. [Quantum – produktový list](https://quantumas.cz/files/2024/06/quantum_produktove-listy_q7-wwm-2.pdf), [Quantum – návod](https://quantumas.cz/files/2024/06/quantum_manualy_q7-wwm-1.pdf), [LG – priority TV/topení](https://www.lgklimaat.nl/media/reofgoez/installatie-handleiding-hn091mrnk5.pdf).

## 8. Měření a regulace

Pracovní koncepce počítá s regulací teploty topné vody podle venkovních podmínek. Pět jednotek IVAR používá místní ovladače **IVAR.644 ECA644II** a ventily **IVAR.139 V20139**. V zimě bude požadováno 20 °C, v létě 25 °C. Ovladače řídí DC ventilátor a 230V hlavici Y1. Čidla vody T2 zůstanou osazena; automatické blokování ventilátoru při nevhodné teplotě vody je součástí řízení. Při nastavení ekvitermní křivky je nutné zohlednit výchozí topný práh 30 °C pro spouštění ventilátoru, aby jednotky při nižší teplotě přívodu nepřestaly nechtěně topit.

Požadavky na vytápění BO/C2 a chlazení CH/C1 jsou **bezpotenciálové kontakty nejvýše 1 A**, nikoli napájení zdroje. Pro návrh propojení se počítá s jejich logickým součtem zvlášť pro topení a chlazení přes oddělovací relé na podporovaný termostatový vstup LG. Napěťové výstupy Y1 jednotlivých jednotek se nespojují mezi sebou. Elektro doplní konkrétní svorkové schéma, napěťovou hladinu a relé včetně blokování protichůdných požadavků. Nejde o přímé propojení sběrnice IVAR se sběrnicí LG.

Provozní režim léto/zima musí být společný. IVAR umožňuje využít vstup CP v režimu CO/CC pro sezónní přepnutí; při centrálním zapojení mají být jednotlivé vstupy odděleny vlastními kontakty, **nelze prostě propojit vstupy CP všech jednotek paralelně**. Pokud se tento vstup využije pro sezónu, porucha odvodu kondenzátu musí jednotku zablokovat jiným samostatným obvodem s bezpečným uzavřením vodního ventilu. Součástí funkční zkoušky bude režim TV, přepínání léto/zima a porucha kondenzátu.

Thermann má vlastní kompatibilní regulaci a ventil podle výrobce; sezónní režim a požadavek zdroje se zapojí odděleně. IVAR vstupy a napěťové výstupy se na něj bez ověření nepřenášejí.

Regulace musí koordinovat činnost zdroje a místních ventilů, doběhy čerpadel, odmrazování, ohřev TV a přechod mezi topením a chlazením. Nebude připouštět provoz zdroje bez potřebného průtoku. Pro ložnicové pokoje se nastaví vhodný noční režim ventilátorů.

Při chlazení se zohlední vnitřní vlhkost a rosný bod. Kondenzace na výměníku je odváděna vaničkou a drenáží; rozvody a armatury mimo tento prostor musí být chráněny proti povrchové kondenzaci. Případná porucha odvodu kondenzátu musí mít stanovenou reakci regulace.

Doplňkovým zdrojem jsou navržena **HAAS+SOHN PISA RLU** na kusové dřevo, bez teplovodního výměníku, v poloze podle půdorysu 2.NP. Technický list uvádí jmenovitý výkon Pnom 5,0 kW, rozměry šířka × hloubka × výška 460 × 488 × 1441 mm, kouřovod Ø 150 mm a minimální tah 12 Pa. Minimální odstupy od hořlavých materiálů jsou 200 mm vzadu, 300 mm po stranách a 800 mm vpředu i ke stropu. [HAAS+SOHN – technický list PISA RLU, typ 291.12](https://www.nejenkrby.cz/materialy/0429112710000_TD.pdf)

Spaliny bude odvádět **Schiedel ABSOLUT**; kamna budou mít těsný externí přívod spalovacího vzduchu. Konečný průměr a provedení komína, napojení kouřovodu a trasa přívodu vzduchu se ověří pro tuto sestavu. Ochrana podlahy a přesné osazení budou koordinovány s PBŘ, návody výrobců a větráním. Místní regulace umožní při provozu kamen omezit dodávku tepla příslušným fan-coilem, aniž by se zrušila potřeba vytápění ostatních místností.

## 9. Expanzní a pojistná zařízení

Topný/chladicí okruh využije vestavěnou expanzní nádobu LG 8 l. Výrobce při výchozím předtlaku 1 bar uvádí celkový objem soustavy do 230 l a statickou výšku pod 7 m jako základní případ bez úpravy předtlaku. Předběžný součet 51 l buffer + 6,32 l IVAR + dosud neznámý objem Thermann + přibližně 20–35 l potrubí + výměník TV a vnitřní objem hydroboxu bude pravděpodobně výrazně pod tímto objemem. Další topná expanze se tedy nyní nepředepisuje; konečný součet, skutečná statická výška, maximální teplota i nastavení se ověří podle grafu LG. Rozdíl výšek v uzavřené soustavě určuje tlakové poměry expanze, nepřičítá se přímo k tlakové ztrátě oběhového čerpadla.

Delší kontrolní rozvody VYT-03 mají asi 50.2 l vody; s 51l bufferem a známými IVAR jde o 107.5 l plus Thermann. Se srovnávacím 25l výměníkem TV a 10l rezervou je součet asi 142.5 l plus Thermann. Nejde o změřený stav, objem skutečného Quantum není potvrzen. Buffer při 5K hysterezi uchová 0,297 kWh, asi 18 minut proti přebytku 1 kW nebo 6 minut proti 3 kW; počet startů z toho určit nelze.

**Zásobník pitné TV má samostatné zabezpečení.** Pro předběžný návrh se uvažuje redukovaný studený tlak 3 bar a pojistný ventil 6 bar. Mezi zpětnou armaturou a zásobníkem bude **průtočná pitná expanze 25 l**, referenčně **Reflex Refix DD 25, 7380400**, s průtočným připojením výrobce; případná servisní armatura Flowjet nesmí zrušit funkci zabezpečení. Tento typ se osazuje do **studeného přívodu**, nikoli do horkého výstupu nebo topné vody. Výchozí tovární předtlak 4 bar se upraví na hodnotu odpovídající redukovanému tlaku. [Reflex – Refix DD 25, 7380400](https://reflex-winkelmann.com/nl/producten/7380400).

Pro 400 l vody ohřáté z 10 na 55 °C vychází dilatace přibližně 5,7 l, při ohřevu na 65 °C přibližně 7,8 l. Při předtlaku a studeném tlaku 3 bar a kontrolním horkém tlaku 5,5 bar poskytne 25l nádoba přibližně **25 × [1 − (3+1)/(5,5+1)] = 9,6 l** příjmového objemu, což pokrývá i přibližně 20% rezervu pro uvedený ohřev na 65 °C. Tento výsledek platí pro stanovené tlaky; při jiném tlaku vodovodu, hygienické teplotě nebo objemu rozvodu se velikost přepočte. Nastavení pojistného ventilu se ověří proti štítku skutečně dodaného zásobníku a všem armaturám. Pojistný odvod bude kontrolovatelný; na výstupu TV se navrhne termostatické směšování proti opaření.

Před uvedením do provozu budou stanoveny plnicí tlak, předtlak nádoby a nastavení ochranných funkcí. Odvod z pojistných prvků bude kontrolovatelný a bezpečně zaústěný. Zabezpečení pitné vody v zásobníku bude řešeno odděleně od uzavřeného topného okruhu.

## 10. Izolace, voda v soustavě a provozní údržba

Vodní rozvody používané pro chlazení budou souvisle izolovány proti kondenzaci včetně armatur, spojů a detailů závěsů. Izolace musí mít uzavřenou parotěsnou vrstvu; její tloušťka se stanoví podle teplot, vlhkosti, průměru potrubí a prostředí vedení. Izolují se rovněž přívody k jednotkám podle montážních pokynů. [IVAR – instalační návod, hydraulické připojení a izolace](https://www.ivarcs.cz/storage/Folder_File/78001-80000/517b0f93-54f0-435a-9763-4f5305bea669_file_csnavod-instalace-fancoily-ivar-slc-rs-sls-nastenne.pdf)

Před napuštěním se okruh vyčistí a propláchne. Kvalita plnicí vody a případné přísady budou odpovídat požadavkům všech připojených zařízení. Druh a dávkování chemických přípravků se neurčuje bez ověření jejich slučitelnosti.

Po instalaci se provedou předepsané zkoušky těsnosti, odvzdušnění, hydraulické vyvážení a funkční zkoušky vytápění, chlazení, odvodu kondenzátu a přípravy TV. Nastavení a skutečné průtoky budou zaznamenány. Provozní údržba zahrne filtry, výměníky, drenáže, armatury a kontrolu tlakových poměrů.

## 11. Požadavky na související profese

### 11.1. Stavební část

- Koordinovat podpory venkovní jednotky, kotvení hydroboxu a únosnost podlahy pod naplněným zásobníkem TV.
- Připravit a utěsnit prostupy, vedení do podkroví a přístupné servisní prostory.
- Aktualizovat skutečné rozměry zařízení a ověřit odstupy od oken, nábytku, dveří a sanitárních předmětů.
- Vyřešit samostatné osazení kamen, spalinovou cestu a přívod spalovacího vzduchu v příslušné části dokumentace.

### 11.2. Elektro

Investorem je potvrzen hlavní jistič **3×25 A**. Dům má třífázový přívod, avšak vybraná sestava LG HU071MR.U44 + HN091MR.NK5 používá **samostatné jednofázové přívody** pro venkovní jednotku a elektrický dohřev hydroboxu. Garážová třífázová zásuvka zůstává samostatným okruhem. Příkon kompresoru se nezaměňuje se 7kW tepelným výkonem.

#### 11.2.1. Přívody a rozdělení fází

| Zařízení | Výchozí rozdělení | Elektrický požadavek |
|---|---|---|
| LG HU071MR.U44, venkovní jednotka | L1, 230 V | Samostatný pevný přívod. LG uvádí jištění 20 A a kabel H07RN-F 3×4 mm²; konečný kabel a ochrany ověří ELE podle uložení a délky |
| HN091MR.NK5, vestavěný záložní ohřívač | L2, 230 V | Vestavěno 3+3 kW; pro 3×25 A se navrhuje omezení na **3 kW**, přibližně **13,0 A při 230 V**, režim polovičního výkonu podle LG |
| Patrona QUANTUM, TJ 6/4 – 2,5 kW | L3, 230 V | Samostatný přívod, přibližně **10,9 A**, ovládání LG/PHLTA a vlastní bezpečnostní termostat; ne běžný koupelnový zásuvkový okruh |
| Pět IVAR + koupelnový Thermann | Společný okruh FCU 230 V | Ventilátory, elektronika, ventily a případně 150W panel Thermann; nejde o elektrický příkon odpovídající jejich vodnímu topnému výkonu |
| HERU 100 T EC-y2 v S.04 | Samostatný okruh 230 V | Katalogově 1,41 kW včetně 1,2kW dohřevu, přibližně 6,1 A; fázi určit v celodomovní bilanci |
| Regulus PS 50 ZC, 51 l | Bez napájení | Pasivní nádoba, bez vlastního topného tělesa nebo dalšího čerpadla |

Rozdělení L1/L2/L3 je návrhová koordinace pro uvedené spotřebiče, nikoli potvrzení celkové bilance domu. FCU, VZT, vaření, zásuvky a ostatní spotřebiče se rozloží podle konečných okruhů. V rozvaděčovém schématu jsou odděleny venkovní jednotka, dohřev hydroboxu, patrona TV, FCU a VZT. Trasy samostatných přívodů k hydroboxu, patroně a HERU je ještě nutné doplnit do půdorysů; dosavadní běžné zásuvky u těchto zařízení samostatné přívody nenahrazují.

Podklady: [LG – elektrické údaje, tabulka R32 Split na straně 2](https://www.lg.com/content/dam/channel/wcms/uk/business/download/airsolution/THERMA%20V%20%28AWHP%29%20R32%20Split%20and%20R410A%20Split%20leaflet_20240521_140316_.pdf), [LG – instalační návod, str. 74 a volba výkonu ohřívače, str. 237](https://www.lgklimaat.nl/media/reofgoez/installatie-handleiding-hn091mrnk5.pdf).

#### 11.2.2. Omezení příkonu a souběhy

Plný 6kW jednofázový dohřev by při 230 V odebíral **26,1 A**, tedy více než potvrzený 25A hlavní jistič jedné fáze. Nelze jej posuzovat pouze proti celkovým přibližně 17,25 kVA třífázového přívodu. LG uvádí pro neomezený záložní ohřívač ochranu 40 A; tento údaj se nesmí automaticky převzít jako návrh pro přívod domu 3×25 A. Pro tuto stavbu se navrhuje výrobcem podporovaný režim polovičního výkonu **3 kW**; nastavení, přívod a odpovídající ochrany se potvrdí v konečném návrhu ELE a při uvedení do provozu. V zařízení zůstává fyzicky osazen 6kW ohřívač, ale 6kW provoz není pro současný přívod navržen.

Při A−15/W40 vychází příkon kompresorové sestavy podle COP 1,82 přibližně 3,20 kW. Se 3kW zálohou a 2,5kW patronou činí kontrolní souběh **8,7 kW před ostatními spotřebiči**. Bez omezení by to bylo 11,7 kW. Nejde o maxima všech stavů ani o součet celého domu. Samostatná návrhová tepelná ztráta 4,40–4,80 kW zůstává menší než výkon kompresoru 5,83 kW při A−15/W40; návrh v tomto bodě nevyžaduje plný 6kW dohřev.

Navrhuje se sledování proudu **každé fáze** a prioritní odlehčení pomocných ohřevů při souběhu s ostatními spotřebiči. Přednostně se časově odloží patrona TV nebo omezí elektrický dohřev prostřednictvím podporovaného řízení, při zachování bezpečnostních a protimrazových funkcí. Kompresor se neodpojuje opakovaným vypínáním silového přívodu. Omezení ohřevu nesmí trvale znemožnit hygienický cyklus TV; regulace zajistí pozdější dokončení. Konkrétní měření proudu, řídicí relé a vazba na LG/PHLTA se doplní ve svorkovém schématu.

#### 11.2.3. Ochrany a ovládací vedení

Konečný návrh ELE ověří délky a uložení kabelů, zatížitelnost, úbytek napětí, zkratové poměry, vypínací podmínky, selektivitu a proudové chrániče kompatibilní s měničem LG. Proudová citlivost a typ chráničů, charakteristiky jističů, místní odpojování a zóny koupelny se určí pro skutečné provedení; katalogový průřez sám tento návrh nenahrazuje. Jištění omezeného 3kW dohřevu musí odpovídat dovolenému nastavení a kabelu, nikoli automaticky neomezenému 6kW režimu.

Propojení vnitřní a venkovní jednotky se provede podle svorek LG; katalog uvádí kombinovaný napájecí/komunikační kabel 4×0,75 mm². Nezaměňuje se za samostatný přívod elektrického dohřevu. PHLTA obsluhuje patronu a čidlo TV, přepínací ventil směr prostorové vytápění/TV se připojí podle LG. Signály IVAR BO/C2 a CH/C1 se slučují přes oddělovací relé podle kapitoly 8; 230V výstupy Y1 se mezi jednotkami nespojují. Oddělit silové přívody, komunikaci a čidla podle návodů. Samostatná čerpadla kondenzátu nejsou v přijaté gravitační koncepci navržena.

### 11.3. Zdravotnětechnické instalace a větrání

- Připojit zásobník TV, řešit jeho zabezpečení, případnou cirkulaci a napouštění otopné soustavy.
- Doplnit odvod kondenzátu od šesti fan-coilů a řešení vody z venkovní jednotky.
- Koordinovat odvod z pojistných armatur.
- Převzít návrhové údaje větrání z části D.1.2 VZT pro tepelnou a chladicí bilanci a ověřit provoz při používání kamen.

## 12. Technické údaje a tepelná bilance

| Parametr | Hodnota / stav |
|---|---|
| Koncové jednotky | 6: 4× IVAR.SL DC600, 1× IVAR.SL DC1000, 1× Thermann THE-BT400 |
| Zdroj | LG HU071MR.U44 + HN091MR.NK5; zvolen 7kW model; vestavěný dohřev 6 kW navržen s omezením na 3 kW pro 3×25 A |
| Vnitřní teploty | 20 °C ve všech vytápěných místnostech v zimě / 25 °C v létě |
| Voda prostorového okruhu | **40/35 °C topení; 7/12 °C chlazení** |
| Zásobník TV / uživatelé | QUANTUM Q7-400-WWM, 400 l / 4 osoby |
| Suterén | Nevytápěný; hlavní kontrola +5 °C, citlivost 0 a −15 °C |
| Zimní venkovní teplota | −15 °C |
| Návrhově korigovaná ztráta | **4,40 kW** při suterénu +5 °C; 4,50 kW při 0 °C; 4,80 kW při −15 °C |
| Výkon LG A−15/W40 | **5,83 kW včetně odmrazování**; rezerva 1,43 / 1,33 / 1,03 kW pro uvedené suterénní varianty |
| Letní odhad +32 °C / RH 50 % | Zvolené stínění zahradní strany: **4.62 kW citelně + 1.72 kW latentně = 6.35 kW celkem**; srovnávací varianta bez stínění 7,60 kW |
| Výkon LG A32/W7 | Interpolované maximum **7,14 kW**; odhad bez stínění při RH 50 % nepokrývá, se zvoleným zahradním stíněním zbývá asi 0.79 kW na straně zdroje |
| Průtoky / tlaková cesta | Zdroj 1206 l/h, větve asi 758 l/h, cesta 46,9 kPa; rezerva Thermann není ověřenou tlakovou charakteristikou |
| Vodní objem | Známé IVAR 6,32 l + Thermann; Regulus PS50ZC 51 l; konečný objem potrubí a výměníku Quantum potvrdit |
| TV | 55 °C, odběr 300 l/den při 40 °C, asi 12,05 kWh/den včetně štítkové ztráty; 2,5kW patrona jako pomoc při souběhu vytápění |
| Roční potřeba tepla a elektřiny | **TODO – převzít z PENB po jeho zpracování** |

### 12.1. Zimní ověření

VYT-02 zachovává konzervativní variantu s deklarovanými λ a suterénem −15 °C: asi 4,68 kW; při +5 °C asi 4,30 kW. VYT-03 používá návrhové korekce λ a zvolených 20 °C: 4,80 / 4,40 kW pro stejné suterény. Hodnoty se nesměšují. Při suterénu +5 °C připadá na přízemí asi 2,36 kW a podkroví 2,05 kW. Prostorové vytápění 7kW zdroj pokrývá v uvedených podmínkách; rezervy nejsou garancí při jiné infiltraci, účinnosti VZT nebo tepelných mostech.

Každá přízemní FCU nese svou místní ztrátu včetně nové chodby. Horní chodbu podle přijaté koncepce vytápí FCU přízemní chodby přirozeným prouděním otevřeným schodištěm; vnitřní WC je temperováno z okolních prostorů. Denní ohřev TV spotřebuje ideálně asi 2,26 h při A−15/W55, avšak skutečný přenos a dokončení zásobníku na 55 °C se musí potvrdit. Automatická pomoc zůstává dostupná i pro provozní souběhy; samotná vyhovující ustálená ztráta nezaručuje celodenní chod bez dohřevu.

### 12.2. Letní odhad

VYT-04 počítá z aktuálních ploch, orientace z geodetického osazení, citelných a vlhkostních zisků pro čtyři osoby. Zvolená varianta obsahuje účinné venkovní stínění zahradních oken, činitel 0,25; uliční okna zůstávají nestíněná. Zahradní průčelí má azimut asi 147° (jihovýchod), uliční asi 327° (severozápad), a proto se u něj nepomíjí odpolední letní slunce. Používá zkušební g = 0,50, podíl skla 75 % otvoru, činitel stínění 1 nebo 0,25 a ustálené ohřátí neprůsvitných konstrukcí. Nezapočítává příznivé stínění okolím, přesahy ani časový posun akumulace; nejde o dynamický výpočet nebo zaručenou horní mez.

Bez venkovního stínění vychází při venkovní RH 40–60 % celková současná zátěž asi 6,87–8,33 kW. **Při zvoleném stínění pouze zahradní strany** vychází při RH 50 % **6.35 kW**, tedy pod maximem LG 7,14 kW s rezervou asi **0.79 kW na straně zdroje**. Citlivost při venkovní RH 40–60 % dává přibližně 5,62–7,08 kW. Tato vlhkostní citlivost není normovým klimatickým intervalem.

SL1000 má první odhad maximálního citelného výkonu při 25 °C asi 2,56 kW; místní obývací zátěž se zvoleným zahradním stíněním vychází asi **2.35 kW**. Tento předběžný screen tedy při vyšší rychlosti vychází. Definitivní výběr při 25 °C a skutečné vlhkosti není nahrazen lineárním odhadem; vliv rozložení proudění v členitém obývacím pokoji, čidla a přerušení při TV se zohlední při provozu. Skutečné g zasklení a vlastnosti zvoleného stínění se doplní s výběrem výplní.

## 13. Závěr a dopracování

Zvolená soustava obsahuje šest FCU, 7kW split LG a samostatný 400l zásobník TV. Prostorové vytápění při vodě 40/35 °C a požadavku 20 °C vychází v uvedené zimní bilanci; automatický dohřev zůstává součástí návrhu. Letní odhad se zvoleným stíněním zahradní strany při zkušební RH 50 % vychází pod výkonem zdroje; výběrové údaje jednotek a skutečné zasklení/stínění se při objednání koordinují. Zkušební vnitřní RH 50 % není novým požadavkem investora ani příslibem aktivní regulace vlhkosti.

Zbývá dopracovat:

1. Potvrdit výkon a příslušenství Thermann při 40/35/20 °C, rozměry, vodní objem a tlakový odpor; zachovat přijatou koncepci otevřeného schodiště a temperování WC. Potvrdit skutečný pracovní bod a hluk IVAR.
2. Zahrnout vybrané zasklení a účinné venkovní stínění zahradní strany; ověřit dodávané místní výkony a akustické parametry. **TODO: roční potřebu energie převzít z PENB po jeho zpracování.**
3. **TODO – regulace a provoz TV:** Quantum: potvrdit nabíjecí charakteristiku, objem/odpor výměníku, čidlo LG a řízení 2,5kW patrony; její mechanická zástavba se předpokládá vyhovující. Nastavit priority TV/topení, hygienický režim a dohřev.
4. Dopracovat konkrétní hydraulické schéma, trasy a dimenze šesti vodních větví a regulaci; výšky, spády a prostupy gravitačního kondenzátu koordinovat podle zvolených tras v kapitole 6.3; hydrobox má nově 220 mm k zásobníku a 51l buffer je osazen pod horním ramenem; umístit expanzi TV. **Elektro:** potvrzeno 3×25 A; navrženy samostatné fáze a omezení dohřevu na 3 kW. Doplnit trasy přívodů, konečné ochrany a řízení proudových priorit podle kap. 11.2. Akustické podmínky dodávky, okna a antivibračního osazení zachovat podle kap. 4.3.

Při zprovoznění se změří průtok při otevřených i zavřených jednotkách a v režimu TV, provedou funkční a těsnostní zkoušky, vyvážení, kontrola kondenzátu a nastavení regulace. Tyto budoucí zkoušky nejsou nyní vydávány za provedené ověření.
