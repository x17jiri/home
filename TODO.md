# RD Lažánky – zbývající práce

Aktualizováno a seřazeno: **18. 12. 2026**.

Interní seznam; nepatří do vydávaného balíku `official`. Otevřené body jsou nahoře, seřazené podle dopadu na dokončení návrhu a předání specialistům, poté podle návaznosti na vydání, provádění a údržbu. Detaily výslovně odložené do provádění se tím nevracejí do rozsahu projektu pro povolení.

PBŘ a PENB dokončují externí specialisté. „Nenalezeno v balíku“ neznamená, že podklad neexistuje jinde. Hotový dílčí výpočet neuzavírá všechny kontroly celé konstrukce.

Úplný předchozí seznam, podrobné výsledky a historie jsou v [archivu z 18. 12. 2026](archive/todo/TODO-before-cleanup-2026-12-18.md); starší historie v [archivu z 8. 12. 2026](archive/todo/TODO-before-consolidation-2026-12-08.md). Archivy nejsou další aktivní seznamy. Obecné náležitosti podání sleduje [checklist.md](checklist.md).


## 1. Nejvyšší priorita – návrh a podklady pro specialisty

- [ ] **PBŘ – dokončit a předat návrh ke kontrole a autorizaci.** Předat aktuální D.3-01 až 04, výpočetní sešit a Word kopie zpráv; zahrnout současnou střechu, vytápěnou S.05, schodiště a podporu podesty. Zbývají čtyři okruhy:

  - **K1 – konstrukční systém a místní sklady:** převzít zatřídění a II. SPB. Podlažnost 1.PP + 2 NP je pro návrh již doložena terénem; původní varianta tří požárních NP není aktuální.
  - **K2 – střecha a nosná cesta:** doložit R15 skutečné sestavy včetně podhledu, roštu 40 × 60 mm, zavěšení přes izolaci, kotvení tří vrstev a spojů. K₂30 samotné není dokončeným průkazem celé střechy. Dílčí kontrola průběžných vaznic při ztrátě sloupků vyhověla; zbývá návaznost na podpory, zdivo a překlady a koordinace schodiště/podest. [Podhled](pbr_roof_lining_check.md), [ztráta sloupků](pbr_purlin_post_loss.md), [dotaz Fermacell](pbr_fermacell_dotaz.md).
  - **K3 – konečný PNP a sousedé:** dokončit působení požáru sousedních staveb směrem k domu včetně přesahů, druhého souseda, plamenů a únikových cest. [Předběžná kontrola pěti oken souseda na parcele 107](pbr_neighbour_windows.md) není uzavřením celého bodu. Vlastní výpočet sálání otvorů/přesahů je zpracován; zpracovatel převezme jeho předpoklady a konečný PNP.
  - **K4 – požární voda:** potvrdit existenci a polohu odběrního místa přibližně 360 m od domu, průtok 6 l/s, síť/tlak a použitelnost jako výtokového stojanu. Údaje jsou na pokyn stavebníka převzaty „k potvrzení“. Požadavek případné náhradní zásoby 14 m³ není návrhem další nádrže ani potvrzením hydrantu.

  Podklady a plán B pro opláštění podpor vaznic při jiném zatřídění: [pbr_zdroje.md](pbr_zdroje.md).

- [ ] **D.2.2 – dokončit základní statické posouzení a návaznosti.** Propojit dílčí zprávy s ověřením rozhodujících nosných cest: založení, MIAKO, HEB, krovu, věnců, otvorů a podpor. Zbývají zejména kratší HEB, uložení do zdiva/roznášecích podkladů, koncepční ověření větru, podpor a kritických spojů, MSP a návaznosti překladů. Zkoordinovat s D.2.3. Zachovat dohodnutý rozsah: hlavní prvky a prostorově proveditelná koncepce s rezervou nyní, úplné spojovací a montážní detaily později; bez nízkých táhel přes obytný prostor. [Rozsah kontrol](roof_permit_checks.md), [koncepce ztužení](roof_stability_concept.md).

- [ ] **Geotechnické podklady a podzemní voda.** Dohledat podklady pro založení domu a předat je statikovi. Starý projekt ČOV neuvádí hladinu podzemní vody; návrh K/PB zachovává podmínku osazení bez vztlaku, nikoli prokázanou nepřítomnost vody. Koordinovat vhodnost provedení se skutečnými podmínkami, zvláště pokud dostupné podklady nebo výkop ukážou vodu.

- [ ] **Tepelná a vlhkostní obálka S.05.** Ponechat současnou izolaci podle rozhodnutí stavebníka; Multipor ani silnější XPS nyní nepřidávat. U vnější stěny dává 120 mm XPS při λ = 0,040 přibližně U = 0,302; dořešit návrhovou λ nebo případnou silnější izolaci. Plošné U předstěny a podlahy mají rezervu, ale pata betonové stěny má v předběžné 2D kontrole chladný kout. Ověřit ostění, prahy, stropní/prostorové kouty, kotvy a prostupy. Ani 60 mm vnitřního Multiporu zatím není hygrotermicky prokázaný plán B. [Výsledky, podmínky a varianty](s05_tepelna_obalka.md).

- [ ] **PENB – předat aktuální vstupy a převzít výsledky.** Zkoordinovat skutečnou obálku a skladbu střechy, okna a dveře, stínění všech oken, tepelné mosty, vytápěnou S.05, těsné dveře a nové podlahy oproti studeným S.01–S.04. Technologie: LG THERMA V Split 7 kW, QUANTUM a HERU. VYT-02/03 zůstávají zjednodušenými technickými kontrolami; případný normový výpočet tepelných ztrát po místnostech dohodnout zvlášť. Odkazy na chybějící PENB byly z oficiálních zpráv odstraněny, tento interní úkol zůstává.

- [ ] **Kamna a komín – uzavřít prostorovou a požární koncepci.** Zvoleny HAAS+SOHN PISA RLU na dřevo a Schiedel ABSOLUT. Model komína **500 × 400 mm, průduch Ø200 mm** je zatím pracovní obálka, nikoli potvrzená geometrie systémové sestavy. Podle dimenzování spalinové cesty a přívodu spalovacího vzduchu sjednotit rozměry tělesa, základ, prostupy, polohu vůči stropním nosníkům a požární odstupy s PBŘ. Výběr rozměrově odlišné varianty musí navázat i na hromosvod. Zdroje a původní porovnání rozměrů jsou v archivovaném TODO.

- [ ] **ELE-6 – doložit analýzu rizika ochrany před bleskem.** LPS III je dosud přijatý předpoklad, nikoli třída doložená nalezeným výpočtem. Doplnit analýzu, místní blesková data a vstupující sítě a navázat výsledek na návrh. Výkres i zpráva již obsahují pět svodů a zálohu HVI; montážní a separační kontrola J1 je samostatně v oddílu 3.

- [ ] **Dešťové hospodářství – hydrologické dopracování.** Návrh již obsahuje **nádrž na dešťovou vodu 7 m³** před domem směrem ke garáži od ČOV, dva uliční svody, sběr a samostatný přepad do RŠ1 za ČOV. Předčištění a osazení pro osobní vozidla do 3,5 t jsou popsány v ZTI; výrobek není předepsán. Zbývá návrhový dešťový průtok, dovolený odtok a případná potřebná volná retence; 7 m³ není prokázané minimum. Objem je sjednocen v A/B/D.1.1.1/ZTI/IS01, roční bilance v B se nemění. [Podklady a prostorová kontrola](rainwater_sources.md).

- [ ] **Vodoměr a nevytápěný suterén – doložit ochranu před zamrznutím.** Garáž a studené sklady nejsou připojeny k rekuperaci; způsob jejich větrání už je navržen, včetně V1 a propojení skladů. Uzavřít skutečný teplotní režim a konkrétní princip ochrany vodoměru/vodovodu v S.04; ověřit soulad stavební části, VZT a PBŘ. Hotový návrh garážového ventilátoru není nutné navrhovat znovu.

- [ ] **Vlhkost aktuální střechy.** Navázat posouzení na skutečně přijatou skladbu v modelu a zprávách. Starší simulace jiných variant samy aktuální skladbu neověřují. Při předání specialistům nepoužívat staré rozměry a skladby z historie; [planovane_zmeny.md](planovane_zmeny.md) obsahuje i překonané varianty.


## 2. Další priorita – opravy a doklady před vydáním

- [ ] **PBŘ – drobné opravy a synchronizace zprávy.** Zkontrolovat datum revize, odkaz na terénní vyhodnocení v kapitole 3, překlep „horní chodny“ a soulad kapitoly 11 se zkráceným textem o R32 a vypnutí energií. Ověřit, zda PDF odpovídá posledním úpravám Markdownu. Po dalších úpravách obnovit také Word kopie pro zpracovatele.

- [ ] **Dotčené výstupy po přesunech zařízení.** Ověřit aktuálnost `vetrani_ground` a řezů `aa`, `bb`, `cc` včetně nové podpůrné příčky, zařízení a popisků. Před regenerací porovnat zdroj a vydané SVG/PDF; seznam starých požadavků v archivu není důkazem, že je každý výkres stále neaktuální. Hlavní půdorys, VYT, dotčené půdorysy vody/kanalizace a elektro byly v požadovaném rozsahu obnoveny; kanalizační schéma bylo navíc prohloubeno podle ČOV.

- [ ] **Přípojka 3×32 A a územní/přípojkové doklady.** Zkoordinovat rezervovaný příkon s distributorem, skutečné RE/HDV, přívod a HDS. Doložit dostupná vyjádření k sítím, přístupům a dotčeným pozemkům, návaznost CHKO a blízkosti lesa. C.3 uvádí lesní parcelu 806/16 přibližně 11,70 m od domu; kóta nenahrazuje příslušný podklad. Nejprve dohledat existující dokumenty. Návrh již používá 3×32 A, omezený 3kW dohřev LG a vypnutý elektrický dohřev HERU.

- [ ] **ČOV – dokladové návaznosti.** Shromáždit použitelné schválené podklady a příslušné doklady pro využití navazujícího městského systému, odvádění vyčištěných vod a dotčené pozemky podle skutečného rozsahu záměru. Technické hodnoty původního schváleného projektu byly převzaty na výslovný pokyn stavebníka; to není samo o sobě seznamem doložených oprávnění k novým pracím. Zpráva, řez, profil, kapacitní výpočet, C.3 a elektrický vývod již nejsou otevřeným návrhovým úkolem.

- [ ] **Radonový protokol.** B uvádí provedené měření a střední index; dohledat stávající protokol a návaznost návrhu ochrany. Absence v balíku neznamená nutnost nového měření.

- [ ] **Zpracovatelé, závěrečná kontrola a podání.** Doplnit dosud neobsazená jména/oprávnění specialistů a zeměměřiče v A a vodohospodářského zpracovatele IS01; nepřebírat jména z cizího projektu. Zkontrolovat společné polohy, výšky, plochy, konstrukce, skladby, přípojky, názvy a čísla dokumentů A–D/IS01. Odstranit neaktuální převzaté pasáže a nevhodné interní odkazy; porovnat PDF i editovatelné zdroje, zajistit autorizace. Před podáním projít [checklist.md](checklist.md) podle skutečného data podání, včetně potřebných souhlasů a formy vydání. Regenerovat jen změněné dokumenty.


## 3. Prováděcí návaznosti – před příslušnou konstrukcí nebo montáží

Tyto body zůstávají otevřené, ale nejsou automaticky chybějícími výkresy pro povolení. Uvedené dílčí kontroly nenahrazují dokončení konkrétních detailů.

- [ ] **Překlady D.2.2-05 – dokončit detaily.** Dílčí MSÚ a prostorová kontrola jsou zpracovány pro garáž ŽB 200 × 460 mm, překlad pod vaznicí 200 × 500 mm a oba přízemní otvory 1675 mm s překladem 200 × 250 mm. Dokončit MSP, kotvení, uložení, tlak do zdiva, příčný přenos, zahradní podporový styk a požární odolnost; zachovat 300mm betonovou podporu MIAKO u přízemních překladů. Vybraný ŽB nezaměňovat za dřívější systémový Ytong, který na pokojové straně nevyhověl předběžně na smyk. [Zpráva](<official/SO01/D.2. Základní stavebně konstrukční řešení/D.2.2-05. Překlady.pdf>), [podklady](lintel_report_sources.md), [přízemí](ground_rc_lintel_check.md), [pod vaznicí](purlin_rc_lintel_check.md).

- [ ] **Schodiště, podesty a otvor S.05 – konstrukční návaznosti.** Zachovat současná dvě přímá ramena s rozdělením 6 + 1 + 8 výšek po 179,67 mm, nášlapem 270 mm, horními stupnicemi 1000 mm a mezerou 50 mm; dolní šířky jsou 1150 mm v suterénu a 1180 mm v přízemí. Dokončit spoje, uložení IPE120, boční ztužení, kotvení zábradlí, ochranu sedel/skříně a roznášení zatížení přes PIR/suchou podlahu. Ověřit úplný průchodný profil a přijetí jediného stupně mezi polovinami podesty; eliptická varianta zůstává plánem B (`BASEMENT_STAIR_LAYOUT = "elliptical"`). Zkoordinovat překlady nad otvory S.03–S.04 a S.04–S.05, zvláště pod levým uložením stropního HEB, a připojení schodů v mezerách 30/60 mm. HEB má uliční hranu Y = 3,240 m; uliční MIAKO v S.05 je odstraněno. Podklady: [kontroly schodů](pbr_stair_flights_check.md), [studie podesty](basement_split_landing_experiment.md), `stair_components.py`, `build/house2/stair_headroom.json`. Požadavek požární ochrany převzít z konečného PBŘ, nepovažovat dílčí kontroly za průkaz celé sestavy.

- [ ] **ELE-6 – J1, svody, uzemnění a SPD.** Před provedením komína/střechy dokončit výpočet oddálení a ochranného prostoru skutečné hlavice, vodivých částí, držáků, kotvení a větru. Aktuální referenční řešení má přibližně 1,0 m od pláště, vrchol 1,8 m nad hlavicí a délku od krytiny přibližně 4 m; délka podpěry 1030 mm není sama účinnou izolační vzdáleností. Zachovat přímou cestu S5 a systémovou zálohu HVI; konkrétní systém ještě není montážním detailem. Ověřit skutečný přívod/RE, PEN, HDO, pojistky, SPD a zemnič. FeZn 30 × 4 mm a vývody jsou zakresleny; před betonáží zkontrolovat spojitost/krytí, při dokončení provést měření a revizi. Předpoklady půdy a odporu nejsou měřením.

- [ ] **ELE-2 – konkrétní řízení a proudové priority.** Podrobná schémata měření, relé, stykačů, kontaktů a tras řízení včetně boostu VZT jsou na přání stavebníka odložena do provádění. Zachovat funkční zadání VYT-05/ELE pro 3×32 A: odkládání patrony a zdroje, minimální odstavení a bezpečný návrat. Kompresor neodpojovat silovým stykačem; ČOV a základní větrání proudovou prioritou nevypínat.

- [ ] **ELE-3 – ověření skutečných kabelů a ochran.** Podle délek, uložení a seskupení ověřit zatížitelnost, úbytky, zkratové a vypínací podmínky, koordinaci a příslušné proudové ochrany; při zprovoznění funkčně přezkoušet. Návrhové průřezy, jištění, fáze a 30mA ochrany jsou již ve schématu a zprávě.

- [ ] **ELE-5 – konečné koupelnové zóny a vnější vlivy.** Jediná dvojzásuvka u umyvadla má spodní hranu 1200 mm a bude mimo umývací prostor a zakázané zóny; hydrobox, TUV a buffer jsou v chodbě. Doplnit skutečnou výšku/průběh pevných panelů a dveří sprchy, polohu hlavice/výtoků, případnou ruční sprchu a hadici; ověřit umístění, krytí, RCD a pospojování skutečné instalace. Výběr konkrétní zástěny nyní není podmínkou dokončení DSP. Určení vlivů přizpůsobit také suterénu, garáži a venkovním zařízením.

- [ ] **VZT – konečný návrh a vyregulování.** Po uzavření tras ověřit tlakové ztráty, pracovní body 240/300 m³/h, tlumiče, přeslechy a příspěvek celé soustavy nejvýše 25 dB(A) v pokojích 0.01–0.03 při normálním průtoku. Zkontrolovat izolaci chladných tras nejméně 50 mm včetně parotěsnosti, kondenzaci, přestup vzduchu a servis. Použít skutečný vnitřní průměr Ø90 větví; ke 60 m³/h jsou navrženy dvě trubky. Bez standardního kondenzátního odvodu samotné rotační jednotky; případné odvodnění tras podle výsledného řešení.

- [ ] **VYT/ZTI – kotvení, servis a přejímka.** Dimenzovat nosnou podporu hydroboxu a plného bufferu, ověřit přístup k armaturám, dolní přírubě/anodě zásobníku a vztah hydroboxu k rozvaděči. Stavebník přijal aktuální uspořádání a skrytí servisní obálky; staré vzdálenosti z původní koupelny nepřebírat jako aktuální. Zkoordinovat přípojky, expanze, čidla, elektrický dohřev, místní regulaci, kondenzát FCU, hygienický cyklus a funkční zkoušky podle VYT-05. Zabezpečení pitné vody je oddělené od topné expanze. Při dodávce dodržet navržené parametry QUANTUM; nejde o další nevyřešený výběr zásobníku.

- [ ] **Hluk a dodávka zařízení.** Zachovat navržené parametry oken a výkonové zadání, umístění a antivibrační uložení TČ, FCU, HERU i dmychadla. Porovnat skutečnou odrazovou situaci a součet zdrojů s použitým výpočtem; jednotlivý výrobkový údaj není automaticky hladinou v chráněném prostoru.

- [ ] **ČOV – stavební a montážní podrobnosti.** Upřesnit pažení, případné odvodnění, výztuž a ochranu potrubí pod pasem s přenosem zatížení mimo potrubí, osazení K/PB a montáž podle výrobce. Přesnou polohu dmychadla v ochranném boxu a vzduchové propojení ponechat do provádění. Zachovat pochozí poklop bez pojezdu, servis a přístup pro odkalování. Tato podrobnost nemění dohodnutou obecnou formulaci ve zprávě pro povolení.


## 4. Nižší priorita – odložené podklady a údržba

- [ ] **Obsazenost pro případnou schodišťovou výjimku.** Původní bod PBŘ byl výslovně přeskočen, ne výpočtově uzavřen. Pokud konečné PBŘ použije výjimku pro méně než deset osob, zaznamenat příslušný výpočet a odkaz; koordinovat s §5.6 a ostatními požadavky na schodiště.

- [ ] **Testy suterénních stropů.** Ověřit a aktualizovat stará očekávání v `test_house2_basement_finish`: druhá úzká vložka S.01/S.02, délka S.03 3,50 vs. 3,75 m, aktuální zahradní odstup S.05 35 mm ; SK7 již není aktivní skladba. Neohýbat model podle starých testů bez ověření aktuálního záměru. Jde o údržbu reprodukovatelnosti, nikoli chybějící dokument pro povolení.

- [ ] **Údržba pracovních podkladů a exportů.** Při dalších změnách rozlišovat aktuální zadání a historii v `planovane_zmeny.md`; obsahuje starší rozdělení schodů a rozměry. Před dalším předáním aktualizovat podle změn PDF, SVG/DWG a Word kopie PBŘ; Word soubory z 17. 12. 2026 jsou editovatelné kopie tehdejšího Markdownu.


## 5. Dokončeno v uvedeném rozsahu

Zaškrtnutí potvrzuje jen popsaný návrh, opravu nebo dílčí kontrolu. Zbývající návaznosti jsou soustředěny výše; dokončené podklady se nenavrhují znovu. Podrobné výsledky a omezení zůstávají v archivu a odkazovaných výpočtech.

- [x] **Struktura dokumentace a zprávy.** A vytvořena; B/ELE/ZTI převedeny do Markdownu, zastaralé DOC/DOCX archivovány. D.1.1.1 a D.2.1 vytvořeny 15. 12. 2026. Společné A–C a objekty SO01/IS01 jsou oddělené; PDF jsou mimo `src`, editovatelné zdroje uvnitř. Nové DOCX kopie obou zpráv PBŘ byly vytvořeny 17. 12. 2026 s formátováním a vloženými diagramy.

- [x] **Suterén a dispozice.** Vytápěná S.05, studené S.01–S.04, nové podlahy, přesun HERU/FCU a zrušení SK7 a původních dřevěných podpěr jsou promítnuty v dohodnutém rozsahu do A/B, PBŘ a profesí. Horní podestu podporují dva chráněné HEB180. Současné schody mají 6 + 1 + 8 výšek; eliptická a starší podestové varianty zůstávají jen historickými podklady/plánem B.

- [x] **Geometrie a bilance domu.** Sjednocen obrys 9,16 × 9,41 m, zastavěná plocha 86,20 m², čisté místnostní plochy 179,13 m² a obestavěný prostor 816,1 m³. Místnostní plochy nejsou automaticky energeticky vztažnou plochou.

- [x] **Dílčí konstrukční posudky.** Zpracovány základové zatížení, posouzení krokví/vaznic a delšího HEB160, vodorovný ohyb a smyk horního věnce 320 × 330 mm a tři druhy překladů. D.2.2-01/D.2.3-01 obsahují základní výztuž pasů C20/25, B500B, dole Ø12/150 příčně a 3Ø12 podélně, krytí proti zemině 75 mm. Koncepce ztužení je prostorově proveditelná bez nízkých táhel; úplný vítr, styčníky a zbývající kontroly jsou otevřené. [Krov](roof_report_sources.md), [věnec](ring_beam_report_sources.md), [překlady](lintel_report_sources.md).

- [x] **MIAKO nad 0.03.** Nosníky 3750 mm při světlosti 3480 mm mají uložení 135 mm na každém konci; koupelna 0.05 zůstává 2250/1950 mm s uložením 150 mm. Opraveny příslušné půdorysy a výkazy; konce se přes prostřední stěny nepřekrývají.

- [x] **VYT a rozmístění zařízení.** LG HU071MR U44 + HN091MR NK5, šest FCU včetně Reverso BT400, QUANTUM 400 l a buffer 51 l; technika v chodbě 0.04, HERU a společný FCU v S.05. VYT-01 až 05 zahrnují dohodnuté přesuny, hydrauliku a regulaci. Zjednodušené tepelné kontroly nenahrazují PENB ani normový výpočet po místnostech. [Zdroje](topeni_zdroje.md).

- [x] **ELE – obvody, bilance a přívod.** Návrh používá 3×32 A, 24 obvodů, tři světelné okruhy podle podlaží, oddělený přívod desky a trouby, samostatné technické přívody a FA23 pro ČOV. HERU: FA20/L2, C10, F/30 mA, elektrický dohřev deaktivován. HEP, FeZn 30 × 4 mm, SPD a koncepce hromosvodu s HVI jsou zapracovány; analýza rizika a prováděcí ověření zůstávají otevřené. [Zdroje](elektro_zdroje.md).

- [x] **VZT – schematické rozvody.** Tři půdorysy obsahují HERU, svisle sladěné stoupačky S1/S2, rozdělovače R1-P/O a R2-P/O, větve ke všem 11 vyústkám a oddělené zahradní sání/výfuk. R2-O je pod R2-P; sání u S.01, výfuk u S.02. DN200, 1×Ø90 pro 40 a 2×Ø90 pro 60 m³/h, celkem 13 trubek. Trasy jsou schematické, bez fyzických potrubí a otvorů v IFC; montážní koordinace je otevřená výše.

- [x] **Garážové větrání a požární vybavení.** V1: samostatný odtah nejméně 60 m³/h, dolní mřížka ve vratech nejméně 250 cm², řízení světlem s doběhem 10 minut z FA17/L3. Zaneseno do VZT/ELE/PBŘ. D.3-04 obsahuje AD-1 a AD-2, jejich propojení je doporučené; AD-3 byl na pokyn stavebníka odstraněn. PHP přemístěn pod AD-1, únikové trasy a legendy opraveny. Další suterénní hlásič zůstává dobrovolně odložený.

- [x] **PBŘ – hotové podklady.** Podlažnost 1.PP + 2 NP je doložena. Označení komína a odstupy 50 mm k hořlavým a 30 mm k nehořlavým konstrukcím sjednoceny. Vlastní sálání otvorů a přesahů při pᵥ = 40 kg/m², D.3-03 a kontrolní sešit s 26 zdroji a čtyřmi kontrolními body jsou zpracovány. Dřívější velké obálky celé střechy nejsou použity. Opraven rozpor 14/22 m³ požární zásoby na 14 m³ pro uvedený náhradní požadavek; konečný PNP, střecha a hydrant zůstávají otevřené v oddílu 1. [Podklady](pbr_overhangs.md), [poznámky](pbr_zdroje.md).

- [x] **ČOV IS01.** Zpráva, řez, podélný profil, kapacitní výpočet, C.3 a elektrický vývod zpracovány. 5K/PB, ŽB deska 150 mm, pochozí poklop, gravitační potrubí pod sníženým pasem; A/B obecně uvádějí ČOV pro 5 EO. Doklady, zpracovatel a montážní podrobnosti jsou uvedeny výše. [Zdroje](cov_zdroje.md).

- [x] **Dešťová voda – základní koncepce.** Nádrž 7 m³, sběr svodů a přepad do městské dešťové kanalizace doplněny, objem sjednocen v dotčených zprávách. Roční bilance B 101,03 m³/rok zůstává převzatým výsledkem; návrhový průtok a případná retenční část zůstávají otevřené. V C.3 je od 17. 12. 2026 popis „nádrž na dešťovou vodu“.

- [x] **Vydané výkresy a CAD export.** Doplněny C.1–C.2/C.3, odstupy k sousedovi a lesu a dohodnuté odstranění interních názvů. DWG jsou publikovány vedle SVG; opraveny průhlednosti, zbytečná bílá pozadí včetně vnořených listů, vykreslení střech aut a adaptivní barva neutrálního textu. Závěrečná koordinace celé sady po dalších změnách zůstává otevřená.

- [x] **ZTI – tabulky a bilance opraveny 18. 12. 2026.** Odstraněna vana, doplněny pračka, myčka a rezerva dočasného dřezu v 0.03. Čtyři osoby: 300 l/den směsi při 40 °C = 200 l/den ze zásobníku při 55 °C +100 l/den směšovací SV. Při zachované studené složce 300 l/den je celkem 500 l/den, 182,50 m³/rok; teplo pro odběr a zásobník 12,05 kWh/den shodně s VYT. Průtok vodovodu 0,520 l/s, souhrnné kanalizační zadání 2,1 l/s včetně technické rezervy. ČOV nadále ověřena na 600 l/den; opravena návazná tabulka IS01-D.1. Obnoveny oba PDF reporty. [Předpoklady, výpočet a zdroje](zti_zdroje.md). Prováděcí dimenzování tras, ochrana vodoměru a další samostatné úkoly zůstávají otevřené výše.

- [x] **Materiály a legendy sjednoceny 18. 12. 2026.** Zkontrolovány přiřazené materiály IFC, definice modelu, vydané legendy a zprávy B/D.1.1.1/D.2.1: VPC 240 mm (1.NP 10-2,0; 2.NP 10-1,8), vnitřní nosné Porfix P2-440 PDK 300 mm, SDK 100 mm a ztracené bednění 300 mm. V B opraveny stropní HEB160, horní věnce 330 mm (boční průřez 320 × 330 mm) a popis monolitických překladů podle D.2.2-05. Dva podestové HEB180 zůstávají. V legendách AA/BB/CC doplněna třída přízemního VPC a nesprávný Ytong Start nahrazen skutečnou zakládací řadou Liapor 125 mm na 20 mm maltě. Opraven i generátor legend; obnoveny B.pdf a tři řezy v SVG/PDF/DWG. Kontrola se týká shody předepsaných materiálů; konzervativní objemové tíhy v posudcích zůstávají zachovány.
