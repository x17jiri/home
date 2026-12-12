# PBŘ – podklady a předání specialistovi

Stav k **12. 12. 2026**. Interní poznámky, nejsou součástí vydávané technické zprávy.

## Platná návrhová větev – 11. 12. 2026

**Nehořlavý konstrukční systém, pᵥ = 40 kg/m² bez zvýšení.** Nosné stěny a stropy mezi podlažími jsou DP1; dřevěný krov a jeho podpory v posledním užitném NP se při zatřídění zohledňují podle výjimky v čl. 7.2.12 b) ČSN 73 0802. Pro střešní plášť se uplatňuje čl. **8.15.4 b)1)**: II. SPB, nulový požadavek na požární odolnost pláště a **40 ≤ 50 kg/m²**. Střešní plášť se proto do výpočtu nezadává jako požárně otevřená plocha; velké obálky celého otevřeného střešního průmětu se nepoužívají pro návrh. Požadavek R15 na nosný krov je samostatný a zůstává.

D.3-01/02/03 používají otvory při 40 kg/m² a od 12. 12. 2026 zahrnují také sálání odhalených okrajů a spodní obálky přesahů, viz [výpočet přesahů](pbr_overhangs.md). Opačný směr požáru, návaznost na únik a vliv plamenů zůstávají samostatné. Předchozí zmínky o návrhových 55 kg/m² v historii níže jsou překonány touto volbou. [Původní celostřešní srovnání](pbr_roof_sensitivity.md) a [jeho zpřesnění](pbr_roof_refined.md) zůstávají historickými citlivostními scénáři, nikoli návrhovým PNP.

Původní kontrola pouze otvorů při 40 kg/m²: uliční dosah **3,20 m**, zahradní **2,75 m**, vstupní **1,95 m**, včetně přídavku 0,10 m a zaokrouhlení nahoru na 0,05 m. Tyto hodnoty zůstávají kontrolními výsledky, nikoli aktuálním společným zákresem přesahů.

**Aktualizace 12. 12. 2026 – přesahy:** šest svislých profilů z IFC a plná spodní obálka přesahů pokrývají 29,36 m², bez úlev za dutiny a stínění. Tok 101,87 kW/m² je stejný jako u plně otevřeného otvoru při 40 kg/m²; dodatečně je ověřena varianta přesahů 150 kW/m². Společný zákres D.3-03 má dosahy od hotových fasád **východ 1,20 m, vstupní strana 2,30 m, ulice 3,60 m, zahrada 4,25 m**, s rezervou 0,20 m. Obě varianty mají nulový přesah mimo vlastní parcely a neprotínají sousední domy; návrhová mezera k parc. 107 je **3,30 m**, k parc. 102 **12,93 m**. Změna obálky při zjemnění je 0,085 m. D.3-01, D.3-02 kapitola 7 a D.3-03 jsou aktualizovány; 29 testů ověřuje integraci, ořez příjmových kosinů, geometrické pokrytí i opakované publikování bez ztráty ručních textů. B–B dostal výšky dvou vodorovných podhledů **3050 a 3310 mm** a byl jako jediný stavební řez regenerován.

Sklon přibližně 36° a vyložení 390/165 mm splňují uvedené podmínky výjimky pro odpadávání střešních plášťů do 45° a říms s hořlavým obkladem do 1 m: [ČVUT, kapitola 6, strana 5](https://kps.fsv.cvut.cz/upload/files/kp7a_5-.pdf#page=5). Pro zvolený výpočet sálání není nutné měnit dřevěné provedení; konečný PNP nadále vyžaduje samostatný opačný směr požáru a koordinaci plamenů a úniku.

**Kontrolní příloha a sešit – 12. 12. 2026:** D.3-02 kapitola 8 obsahuje očíslované zdroje O1–O10 / P1–P16, půdorys a čtyři fasády, plochy, souřadnicové rozsahy, rovnice a čtyři rozpisy příspěvků. [Editovatelný sešit](<official/SO01/D.3. Požárně bezpečnostní řešení/src/D.3-02. Kontrola sálání.xlsx>) má kompletní souřadnice vrcholů, normály a viditelné vzorce bez maker. Vstupy i přijímače jsou editovatelné. Zobrazuje kontrolu zadaných bodů, nikoli novou automatickou obálku. Používá všech 36 azimutů po 10° a horní mez max/cos(5°) u každého zdroje; rozdíl vůči přímému analytickému maximu je nejvýše +0,382 %. K1–K4 dávají **14,3297 / 16,4172 / 17,3032 / 17,4421 kW/m²**. Nový generátor `pbr_review.py` čte hotový výpočet a hledá výšku jen ve čtyřech XY; není potřeba regenerovat model ani celou síť. `pbr_overhangs.py` přílohu při budoucí regeneraci vytvoří automaticky.

**Původ 101,87:** hodnota se vypočítá z referenčního t = 40 min (pᵥ = 40 kg/m²), T = 884,74 °C a ε = 1: I₀ = 5,67 × 10⁻¹¹ × (T+273)⁴ = **101,86701 kW/m²**. Není to tabulková vlastnost prken; převzetí pro přesahy je samostatný návrhový předpoklad. Shodnou dvojici 40 / 101,87 uvádí například [zveřejněný PBŘ, strana 8](https://zakazky.krajbezkorupce.cz/document_53288/026985488b3c249ae418cbd3c9fa6e99-d1-01-03-001-00-tz-pdf#page=8) a [PBŘ Praha 8, strana 10](https://zakazky.praha8.cz/file/voQSoSONeiLuiCPGpa5yHg%3D%3D/POZARNE_BEZPECNOSTNI_RESENI.pdf#page=10). [ČKAIT TP 1.7, kapitola 13](https://profesis.ckait.cz/dokumenty-ckait/tp-1-7/) popisuje mezní tok; [pomocné výpočty F. Pelce](https://www.pelcfrantisek.cz/vypocty.htm) uvádějí polohové faktory i pro kolmé a úhlové plochy podle přílohy G. Webové odkazy zůstávají jen v těchto interních podkladech.

**Ověření sešitu:** 31 testů prošlo; nové kontroly porovnávají ořezané polygonové integrály s nezávislou plošnou kvadraturou a kontrolují úhlovou horní mez. LibreOffice navíc přepočítal všech **466 655 vzorců** po odstranění jejich uložených výsledků z ověřovací kopie; nulové chyby vzorců a shoda součtů i 104 dílčích příspěvků s odchylkou nejvýše 5,7 × 10⁻¹⁴ kW/m². Druhá kopie s tokem přesahů 150 kW/m² a posunem K1 o 1 m také prošla nuceným přepočtem. Pouhé otevření/uložení souboru může zachovat cache, proto bylo pro tento test nutné uložené výsledky odstranit. Kontrolní součty po změně nezaručují shodu původního situačního zákresu; pro změněný návrh je třeba obnovit celou obálku.

### Plan B – systémové požární opláštění podpor krovu

Pokud zpracovatel PBŘ neuplatní výjimku pro poslední užitné NP a bude požadovat zvýšení zatížení i při posouzení limitu pro střešní plášť, záložním řešením je **systémově opláštit odkryté dřevěné podpory vaznic nehořlavými požárními deskami**, včetně návazností na stávající ochranu krovu. Opláštění se specifikuje tak, aby příslušná **celá konstrukční sestava** splnila DP2 po požadovanou dobu, včetně spojů a kotvení; nejde o automatickou klasifikaci přidáním libovolné desky.

Při případném hodnocení systému jako hořlavého tvořeného **pouze DP2** je zvýšení pro odstupy +10 kg/m², tedy **40 + 10 = 50 kg/m²**, stále včetně limitu **pᵥ ≤ 50**. Smíšený systém by znamenal +5 a 45 kg/m². Tato větev je použitelná jen tehdy, nezůstane-li jiná rozhodující konstrukce DP3 mimo uplatněné výjimky; ochrana samotných sloupků bez posouzení ostatních rozhodujících prvků není automatickou zárukou DP2 celého systému. Nyní se nemění geometrie ani nepřidává nový obklad; jde o zálohu pro koordinaci se zpracovatelem PBŘ.

Podklady:

- [DEK 2026, tabulka 1.6.6–1, tištěná strana 74](https://atelier-dek.cz/file/vybrane-podklady-pro-projektovani-2026.pdf#page=20): DP1 stěny a stropy, dva a více NP, libovolný druh střechy → nehořlavý systém.
- [Výklad čl. 7.2.12](https://pelcfrantisek.cz/novel/CSN02satx7212.php): výjimka pro poslední užitné NP; zdroj uvádí znění z roku 2009, nejde o úplné aktuální znění normy.
- [ČVUT, §8.2, strany 2–3](https://fire.fsv.cvut.cz/vzdelavani/specialiste/2/2-8_Odstupove_vzdalenosti.pdf#page=3): výjimky z požárně otevřené plochy střechy; starší výukový podklad.
- [DEKPROJEKT, studie 2026, strana 23](https://zakazky.ceska-trebova.cz/document_7700/0bb6aa169530a55c0d88a9d86ffb4dec-studie-dek-pdf#page=23): použití čl. 8.15.4 pro I./II. SPB a pᵥ nejvýše 50 kg/m².
- [ČKAIT TP1.7, kapitola 13](https://profesis.ckait.cz/dokumenty-ckait/tp-1-7/): přídavky +5/+10/+15 podle konstrukčního systému.

## Výstupy

- [Pracovní zpráva PDF](<official/SO01/D.3. Požárně bezpečnostní řešení/D.3-01. Požárně bezpečnostní řešení.pdf>)
- [Editovatelný Markdown](<official/SO01/D.3. Požárně bezpečnostní řešení/src/D.3-01. Požárně bezpečnostní řešení.md>)
- **D.3-02** – předběžný výpočet sálání (PDF / Markdown v téže složce).
- **D.3-03** – situace s vypočtenou obálkou a odstupy sousedů (PDF / SVG v téže složce).

Jde o návrh pro nového zpracovatele, nikoli hotové/autorizované PBŘ. Byl doplněn podmíněný výpočet sálání a jeho zákres; konečný PNP včetně střechy, dopadu částí, opačného směru požáru a přípustnosti přesahů, klasifikace konstrukcí a SPB musí uzavřít specialista. Přehled P1–P8 na konci zprávy je zadání pro specialistu. Nevkládat podpis nebo autorizaci hlavního projektanta jako náhradu autorizace zpracovatele PBŘ.

## Původní vzor a co z něj nelze přenést

Složka: `/home/spock/Documents/PD_Zouhar/projekt/D1.3. POŽÁRNĚ BEZPEČNOSTNÍ ŘEŠENÍ/`.

- `PBŘ_texty.pdf`: osm stran A4, září 2021, zakázka F 2021 65; použitá struktura jedenácti kapitol.
- `PBŘ_situace.pdf`: jedna strana A3, situační výkres původního řešení.
- `DOC/RD Lažánky F 202165.doc`: původní editovatelný soubor; textový vzor byl čten z PDF.

Vzor je pro jiný dům: nepodsklepený, přibližně 7 × 13,5 m, samostatná garáž, zdivo Heluz, železobetonové schody a strop, jiný podhled, plynový kotel. Jeho II. SPB, tabulky REI/R, hodnoty odstupů a závěr „vyhovuje“ nejsou výsledky posouzení našeho domu. Naše garáž je vestavěná v 1.PP. Aktuální § 15 odst. 2 vyhlášky č. 23/2008 Sb. je podkladem pro výchozí variantu společného požárního úseku RD s jednotlivou garáží při ploše do 600 m². Specialista uzavře celou koncepci, nikoli jen tuto plošnou podmínku.

Ve vzoru je třeba rozlišovat historická tvrzení a současný stav:

- Vnější požární voda: zmiňuje hydrant u č. p. 173 ve vzdálenosti asi 850 m a plánované rozšíření vodovodu dokončované v roce 2022 s hydrantem přibližně 360 m od stavby. Dnešní existence a parametry tohoto hydrantu nebyly doloženy. Získat údaj od správce vodovodu; polohu a použitelnou vzdálenost posoudí PBŘ.
- Archivovaný text střídá objemy možné požární nádrže 14 a 22 m³. **Ověřeno a opraveno 12. 12. 2026:** pro rodinný dům se zastavěnou plochou do 200 m² odpovídá položce 1 tabulek ČSN 73 0873 rezerva **14 m³**, DN80 / 4 l/s a nádrž do 600 m. Hodnota 22 m³ patří další položce tabulky; nejde o rozdíl mezi novou a existující nádrží ani o snížení za umístění těsně u domu. [ÚÚR 2026, tabulky 1–2, strany 73–74](https://www.uur.cz/media/05vfh3pt/4-zdrave-zivotni-podminky-20260101.pdf#page=73). D.3-01 §9.2 a jeho PDF nyní používají 14 m³ využitelné požární zásoby v obou zmínkách. Nová nádrž se tím nenavrhuje; potvrzení použitelnosti veřejného hydrantu zůstává v K4. Naše dešťová nádrž 10 m³ není automaticky požární nádrží.
- Původní normové články a předpisy nejsou potvrzením aktuálního znění. Zpráva pro náš dům používá současný rámec, nikoli staré 268/2009 Sb. a zrušené předpisy.
- Označení starého komína T600 N1 D3 G100 není specifikací dnešního ABSOLUT. Bezpečné odstupy kamen se řídí konkrétním technickým listem/návodem, ne obecným seznamem starého PBŘ.

## Aktuální geometrie a koordinace

Zdroj: `house2.py` a již regenerovaný `house2.ifc`, skladby v `skladby.md`, `vrstvy.md` a souvisejících výkresech. Kontrolní výtah je v `cache/pbr_geometry.json`; cache není vydávaný dokument ani samostatný návrhový zdroj. Žádné překreslování nebo přestavba modelu nebyly pro tento návrh nutné.

- ±0,000 = 418,070 m Bpv; 1.PP 415,340; 2.NP 421,005.
- Aktuální hřeben 425,9951566 a vrchol komína 427,2451566 m Bpv. Zpráva je uvádí na tři desetinná místa.
- **Koordinační nesoulad B.3.5:** stále uvádí 425,987 / 427,237 m Bpv, rozdíl asi 8 mm. Před vydáním finálního balíku sladit s aktuální geometrií; v rámci této úlohy nebyla B přepisována.
- **Koordinační nesoulad ploch A/B:** jejich součet 184,65 m² neodpovídá aktuálním vlastnostem místností. Součet současných ploch je 62,900 + 61,166 + 60,490910 = **184,556910 m²**. Pracovní PBŘ uvádí 184,56 m², přízemí 61,17 m². Nejde o normovou plochu požárního úseku.
- **Perimetr:** aktuální konstanta `EXTERIOR_XPS_INSULATION_THICKNESS = 0.12` a SK6 mají 120 mm. B v popisu pláště dosud uvádí 100 mm. Zpráva PBŘ uvádí 120 mm podle výkresů; plošný/objemový přepočet B není součástí této úlohy.
- Okna a dveře byly ověřeny i přes skutečné `IfcOpeningElement`, nikoli pouze přes jmenovité šířky křídel. Vstupní stavební otvor má 1 125 × 2 175 mm, výrobek má jmenovitou šířku 900 mm. Garážový otvor má nyní 2 275 × 2 050 mm, nikoli historických 2 300 mm.
- Dvě zahradní okna 1.NP jsou aktuálně 1 250 × 2 075 mm. Nepřebírat starší uživatelské zadání „1,5 m“ jako současnou geometrii.
- 1.03 je nyní chodba s pračkou; aktuální model nemá další místnost 1.04. V textu je současné číslování.
- V chodbě 0.04 jsou hydrobox, QUANTUM 400 l a buffer 51 l. HERU je v zahradním levém rohu S.05, mimo schodišťová ramena a dveřní průchody. Nevracet přístroje do původní koupelny/části pod schody podle starších verzí.
- Šest dřevěných podpěr podesty 120 × 120 mm vede od základové desky, HEB180 jsou bez obetonování. Návrh ochrany nesmí opomenout podporující prvky.
- SK7 je 2,899 m², dřevo 50 mm + minerální vata 200 mm + SDK 12,5 mm a vzduchové mezery; není automaticky požárním stropem MIAKO. Propojení suterénu s přízemím zůstává odložené.
- Nová střecha k 9. 12.: MENTO 3000 / záklop 24 / vata 200+200 / INTELLO / **prázdná** mezera 30 / 3×10 mm Fermacell. Bez OSB, DHF a vaty na vnitřní straně membrány. Detail DIN 4109 je akustický, nikoli požární klasifikace.
- ČOV pro 5 EO není obsazenost domu. Pro dům nadále čtyři osoby.

## Ověřené právní zdroje

Otevřeno 9. 12. 2026; odkazy ponechány mimo vlastní zprávu.

- [Vyhláška 23/2008 Sb.](https://www.zakonyprolidi.cz/cs/2008-23), aktuální znění od 1. 1. 2026: § 15 odst. 2 (jednotlivá garáž, limit 600 m²), odst. 5 (detekce ve vícepodlažním bytě), příloha č. 4 (RD nejméně 34A, jednotlivá garáž 183B), příloha č. 5 (autonomní detekce).
- [Oficiální e-Sbírka – 23/2008 Sb.](https://e-sbirka.gov.cz/sb/2008/23).
- [Vyhláška 246/2001 Sb.](https://www.zakonyprolidi.cz/cs/2001-246), § 41 ve znění od 1. 1. 2026: obsah textové, výkresové a podle způsobu prokázání výpočtové části. Odst. 4 stanoví obsah pro povolení, odst. 6 výkresy.
- [Oficiální e-Sbírka – 246/2001 Sb.](https://e-sbirka.gov.cz/sb/2001/246).
- [Vyhláška 460/2021 Sb.](https://www.zakonyprolidi.cz/cs/2021-460), § 2 (podlaží vůči nejvyššímu terénu v pásmu 5 m a výška od podlah), § 5 (třídy využití), § 7 (kategorie I a vylučující podmínky). Nezaměnit limit výšky budovy pro kategorizaci za výšku hřebene/komína nad terénem.
- [Vyhláška 131/2024 Sb.](https://www.zakonyprolidi.cz/cs/2024-131), příloha č. 1: PBŘ je D.3 v dokumentaci pro povolení stavby. Číslování jiných příloh není důvodem použít D.4.
- [HZS – Požárně bezpečnostní řešení](https://hzscr.gov.cz/moravskoslezsky-kraj/pozarne-bezpecnostni-reseni).
- [ČAS – ČSN 73 0802 ed. 2, katalogový záznam](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=517952). Pro závěry použít plné platné znění souboru norem, ne pouze katalogové popisy a stará normová čísla článků. Plné znění norem zde nebylo získáno.

## Výrobkové zdroje a jejich meze

- [LG ČR – HN091MR NK5 + HU071MR U44](https://www.lg.com/cz/business/klimatizace/tepelna-cerpadla-awhp/split-r32/hn091mr-nk5-hu071mr-u44/), přesná vybraná sestava.
- [LG – přehled fluorovaných plynů](https://www.lg.com/es/gases-fluorados/index/), HU071MR U44: R32, 1,5 kg tovární náplň. Skutečná náplň závisí na potrubí a montážním předpisu; údaj není automatickým průkazem vhodnosti pro libovolnou chodbu.
- [LG – katalog R32 Split](https://www.lg.com/content/dam/channel/wcms/uk/business/download/airsolution/THERMA%20V%20%28AWHP%29%20R32%20Split%20and%20R410A%20Split%20leaflet_20240521_140316_.pdf). Lokálně též podklady v `manufacturer_data/lg/` a `manufacturer_data/lg_hu071mr_hn091mr_electrical.json`.
- [Schiedel ABSOLUT – aktuální výrobková stránka](https://www.schiedel.com/cz/produkty/kominy/keramicke-kominy/absolut), obsahuje technické a montážní listy, včetně řešení napojení fólií. Nutno určit skutečnou systémovou geometrii místo pracovní obálky 500 × 400 mm.
- [Schiedel ABSOLUT – technický list](https://www.schiedel.com/downloads/cs-CZ/Projek%C4%8Dn%C3%AD%20podklady/2023-05-technicky-list-absolut-2019%20.pdf), pro popsaná provedení T400 G50; podmínky platnosti rozlišují okolní konstrukci/prostup. Nejde o souhlas s 30 mm u dřeva a fólií.
- **Sjednocení §5.7, 11. 12. 2026:** aktuální česká výrobková stránka ABSOLUT uvádí **T400 N1 W 3 G50**; tím je nahrazeno historické T600 N1 D3 G100 v PBŘ. [Montážní návod CZ 09/2026](https://www.schiedel.com/downloads/cs-CZ/Mont%C3%A1%C5%BEn%C3%AD%20n%C3%A1vody/montazni-navod-absolut-tisk-a3-2026.pdf), §6.1–6.2: 50 mm od dřeva, 30 mm od nehořlavých konstrukcí, stropní mezera vyplněná nehořlavou izolací. [Systémové napojení střešních fólií](https://www.schiedel.com/downloads/cs-CZ/Mont%C3%A1%C5%BEn%C3%AD%20n%C3%A1vody/montazni-navod-Schiedel%20ABSOLUT-set-pro-napojeni-stresnich-folii.pdf) je samostatný výrobní detail. Na přání stavebníka se nyní nemění `chimney_roof_opening` ani jiné geometrické mezery; detail pro realizaci musí zahrnout odstupy od hořlavých vrstev, systémové utěsnění a oplechování. Samotné oplechování nenahrazuje požadovaný odstup. B již uvádí rozlišení 30/50 mm; tam není potřeba změna.
- [Fermacell – řešení pro dřevostavby](https://www.fermacell.com/cz-cs/reseni/drevostavby), reakce desky A2-s1,d0; potřebná je systémová klasifikace celku pro konkrétní požadavek.
- [INTELLO – technické údaje](https://www.proclima.com/products/internal-sealing/intello/technical-specs): B-s1,d0, přibližně 0,25 mm.
- [SOLITEX MENTO 3000 – technické údaje](https://int.proclima.com/products/external-sealing/solitex-mento-3000/technical-specs): E, přibližně 0,45 mm.
- Kamna HAAS+SOHN PISA RLU, 5 kW, hrdlo 150 mm: [technický list výrobku 291.12](https://www.nejenkrby.cz/materialy/0429112710000_TD.pdf) byl při rozšíření návrhu úspěšně stažen do `manufacturer_data/pbr/pisa-rlu.pdf`. Česká strana potvrzuje odstupy od hořlavin vzadu 200, bok 300, přední strana 800 a strop 800 mm. Údaje nově vloženy do D.3-01; použít i dodaný návod skutečné revize výrobku.

## Předání a reprodukce

### Předběžné odstupy – nově doplněný výpočet

Spuštění `.venv-pdf/bin/python pbr_distances.py` načte aktuální stavební otvory z `house2.ifc`, zkontroluje jeho aktuálnost vůči `house2.py` a vytvoří D.3-02 a D.3-03 bez regenerace IFC/Blenderu. Výsledky a geometrie jsou v `build/house2/pbr_odstupy.json`, pracovní SVG v `build/house2/pbr_odstupy.svg`. PDF jsou v hlavní složce D.3, zdroje v `src`. Výpočetní předpoklady jsou ve zprávě D.3-02, nejde o pouhý obrázek s ručně zadanými vzdálenostmi.

- Základní 40 kg/m² a korekce +5/+10/+15 podle systému: [ČKAIT TP 1.7](https://profesis.ckait.cz/dokumenty-ckait/tp-1-7/), kapitoly 9 a 13. Pomůcka je aktualizována v roce 2019, není náhradou plného platného znění norem. Kreslí se vyšší varianta **55 kg/m²**, ale neprohlašuje se tím naše stavba za hořlavý konstrukční systém. Konečné zatížení musí PBŘ potvrdit, zejména s ohledem na využití sklepních skladů.
- Kritický tok 18,5 kW/m², nutnost posoudit sálání a dopad částí i opačný směr požáru: [ČKAIT TP 1.6](https://profesis.ckait.cz/dokumenty-ckait/tp-1-6/) a TP 1.7. Kritérium není určeno k průchodu osob; nepřevádět výsledek na tvrzení o bezpečnosti evakuace v sálavé oblasti.
- Teplotní křivka, Stefanův–Boltzmannův zákon, geometrické polohové faktory: [odstupy.cz – popis metodiky](https://odstupy.cz/) a [pyroBIM – odstup na rovnoběžný přijímač](https://pyrobim.com/calculations/vypocet-odstupove-vzdalenosti/). Webové kalkulačky nebyly oslovovány s projektovými daty a jejich programový kód nebyl přebírán. Analytické integrály jsou implementovány samostatně, proti nezávislé plošné integraci je kontroluje `test_pbr_distances.py`.
- Součet maxim jednotlivých otvorů dovoluje každému otvoru vlastní nejnepříznivější natočení **svislé** příjmové plochy. Jde o konzervativní horní odhad pro takovou plochu, ne přesný společný optimální přijímač. Integrály paralelní i tečné složky se testují zvlášť. Pro horizontální úhlový rozsah přes 90° se použije faktor 1, aby se nesčítaly fyzikálně neplatné záporné kosiny příjmu.
- Všechna podlaží a fasády se sčítají současně. Výška příjmu se maximalizuje; tím se nebere úleva za skutečné výšky sousedních objektů. U sousedů se porovnávají **celé katastrální obrysy**, nikoli pouze okno z akustiky/stínění.
- Síť 0,10 m proti 0,05 m, po zjemnění síť výšek také 0,05 m; kontroluje se změna obálky. Zákres má navíc venkovní přídavek 0,10 m. Přídavek není plošnou zárukou pro neznámou požární odolnost fasády/střechy nebo pro jiné požární zatížení.
- Ostatní fasády a střecha se **předpokládají požárně uzavřené**. Není započten požár hořlavého záklopu či jiné části střechy. Normové vyhodnocení podhledu a pláště v P2/P3 je proto podmínkou použitelnosti zakreslené obálky.
- Přesah obálky na cizí pozemky se zobrazuje oranžově a počítá samostatně; není oříznut, ani automaticky označen za přípustný. Nejde o prohlášení „odstupy vyhovují“.
- Katastrální sousední stavby jsou pouze půdorysné obrysy. Přesahy střech a vzájemný požární vliv bude řešit odborné dokončení; historické fotografie/schémata sousedů neposkytují jejich úplné PBŘ.

Numerická kontrola na tabulce původního PBŘ: p = 45 kg/m², I = 108,20 kW/m², jednotlivý otvor 1,2 × 0,9 m, výsledek 1,281 m proti uvedeným 1,28 m. U jiných starých řádků nejsou uvedené délky/výšky přesně v souladu se sloupcem plochy, takže nelze požadovat přesnou shodu z jejich zaokrouhlených vstupů.

### Textová zpráva

Specialistovi předat tento pracovní PDF/Markdown, aktuální A/B/C, stavební půdorysy, všechny řezy a pohledy, D.2 a zprávy ELE/VYT/VZT. Nejprve uzavřít P1–P3, protože mohou ovlivnit ochranu dřevěných podpor a oceli i vzhled podhledu; následně koordinovat výsledné požární hranice a prostupy. Potvrdit správce a parametry vnějšího odběrního místa požární vody.

PDF se obnoví existujícím nástrojem:

```bash
.venv-pdf/bin/python pdf_utils.py 'official/SO01/D.3. Požárně bezpečnostní řešení/src/D.3-01. Požárně bezpečnostní řešení.md' 'official/SO01/D.3. Požárně bezpečnostní řešení/D.3-01. Požárně bezpečnostní řešení.pdf'
```

Tato zpráva je záměrně v `official` na přání stavebníka jako předávaný návrh. Je označena „Návrh ke kontrole a autorizaci“; před podáním žádosti nahradit konečnou autorizovanou zprávou a výkresy. Běžný ZIP celé složky ji bude obsahovat.

## Rozšíření návrhu pro kontrolu specialistou – 9. 12. 2026

Aktuální kapitola 11 používá **K1–K4**, nikoli původní obecné P1–P8. Starší odstavce tohoto interního souboru popisují historii prvního návrhu; rozhodující je nynější D.3-01.

### Podlažnost a upřesnění stavebníka – uzavření 9. 12. 2026

- Stavebník upřesnil, že zemina za opěrnou zdí dosahuje její horní hrany a dále stoupá. Proto lze nyní spojit zaměření horní hrany se skutečnou úrovní přilehlé zahrady; nejde o započtení samostatného vrcholu zdi bez zeminy.
- Podlaha suterénu 415,340 m Bpv; hranice pro požární PP je terén **výše než 416,840 m** v pásmu 3 m. Zaměřené body horní hrany **75: 418,34 m / 1,258 m od půdorysu**, **76: 418,46 m / 2,555 m od půdorysu**. Výšková rezerva nad rozhodující kótou je přibližně 1,5 m. Vzdálenosti spočteny v rovině pomocí `SurveyHouse.corners()` z aktuálního `HOUSE_PLACEMENT`; identifikátory bodů jsou pouze v tomto interním podkladu.
- Aktuální nejmenší vzdálenost půdorysu od zelené zaměřené polylinie je **0,263 m**, na úseku 64–63. Dřívější vzpomínaná hodnota 0,17 m není použita jako aktuální výsledek. Pro terénní podmínku postačuje vyšší zemina v pásmu 3 m; nerozhoduje přesná minimální mezera od stěny.
- Pro ČSN 73 0802 se rozlišuje 1,50 m / 3 m a pro vyhlášku 460/2021 Sb. 0,80 m / 5 m. Nižší pás 416,80 m mezi domem a zdí není nejvyšším přilehlým terénem. Odkrytá uliční fasáda sama o sobě nevyžaduje nahrazení jasného terénního kritéria volbou nejnižšího vstupu.
- Návrh sjednocen na **1.PP + 2 NP, h = 2,935 m, II. SPB** při konzervativně hořlavém systému. Alternativní tři požární NP / III. SPB již nejsou větví aktuální zprávy ani D.3-04. V K1 zůstává kontrola klasifikace systému a místních skladů, nikoli nezjištěná výška zahrady. Ostatní okruhy K2–K4 se touto změnou neuzavírají.
- Metodická opora terénního kritéria: [ČKAIT TP 1.8.9](https://profesis.ckait.cz/dokumenty-ckait/tp-1-8-9/), část Požární výška h. Požadavky OB1: [ČKAIT TP 1.7](https://profesis.ckait.cz/dokumenty-ckait/tp-1-7/). Konečnou normovou kontrolu a autorizaci provede zpracovatel PBŘ.

### Doložené výrobkové údaje a konkrétní požadavky

- [Wienerberger – strop Porotherm](https://www.wienerberger.cz/content/dam/wienerberger/czech-republic/marketing/documents-magazines/technical/technical-product-info-sheet/wall/CZ_POR_TEC_Pth_strop.pdf), verze 150126: REI120 DP1 bez omítky, tloušťky 210/250/290 mm. Model odpovídá rozměrovému typu 150mm vložka+60mm beton. Dokument používá výrobek jako referenční doložené řešení, ne jako certifikaci libovolného „MIAKO“.
- [Porfix – FIRES-CR-140-16-AUPS](https://www.porfix.cz/storage/Document_DocumentTranslation/1-2000/452_file_klasifikace-pozarni-odolnosti-nosna-stena-p2-440.pdf): REI-M240, P2-440 250 mm a větší, h≤3 m, zatížení≤50kN/m a podmínky omítek/malty. Není dovoleno použít výsledek na libovolné vyšší zatížení bez ověření.
- [Fermacell – aktuální požární a akustický katalog](https://www.fermacell.com/cz-cs/centrum-stahovani/dokumenty/ostatni/pozarni-a-akusticky-katalog-fermacell), lokálně `fermacell-fire-catalogue-current.pdf`. PDF strana 65, tištěné strany 94–95: **2HD22 (3×10) má Rw59, ale prázdné sloupce požární odolnosti a dokladu**. Vedlejší klasifikované detaily mají jinou skladbu/rošt. Nepřisuzovat naší střeše REI30 jen podle desek. Doložit přesnou sestavu či upravit detail; geometrii ani desky tento úkol nemění.
- HEB180: h=b=180, tw=8,5, tf=14, r=15 mm, plocha 6525 mm², obvod cca1037 mm, Aₘ/V=158,96 m⁻¹. **Nový návrhový požadavek ochrany R30**, konzervativní expozice ze čtyř stran a výběrové Aₘ/V170. Kritická teplota se určí z využití podle EN1993-1-2, tloušťka výlučně z ETA konkrétní ochrany. Nejde o hotové požárně statické posouzení nosníku ani o přidané obetonování.
- Dřevo: při βn=0,8 mm/min, d0=7 mm a k0=15/20 po 15 min redukce17,25 mm/strana, zbytek120→85,5 mm. Jen průřezový vstup, ne prohlášení R15. Sloupky120 mají L4,117m a vyžadují vzpěr a spoje. Použitelnost schodišťové výjimky R15 DP1–DP3 na sloupky vedené PP musí uzavřít K2; požadavek DP1 nelze splnit zakrytím dřeva. SK7 obdobně nemá automatické REI.
- LG: existující návrh VYT již omezuje potrubí na10m, tedy náplň1,5kg bez doplňování. [Montážní podklad HU071MR/HN091MR NK5](https://arbo.it/content/product_assets/9e/5b/9e5b38826271c1f9fab9d1639746e6c3/schede_tecniche/HU071MR.pdf), strana13: dodatečné minimum plochy od přibližně1,842kg. Při1,5kg se neuplatní; není tím odstraněna povinnost ostatních montážních podmínek R32.

Stažené podklady jsou v `manufacturer_data/pbr/`; `sources.json` uvádí původ, velikost a SHA256. Nejde o vydávanou součást oficiální dokumentace.

### Voda, technologie a nová výkresová část

- Stavebník výslovně schválil převzít **odběrní místo plánované na2022 jako již existující**, cca360m a6l/s, s označením „k potvrzení“. Novému hydrantu nelze přisoudit DN100 ze starého hydrantu u č.p173 (850m). V D.3-01 je proto DN100/.20MPa označeno jako požadavek, ne měřená skutečnost. Vzdálenost360m potřebuje prokázat použití jako výtokový stojan s dosahem600m; není automaticky limitem běžného hydrantu. ČSN730873 čl5.7: [technický přehled](https://www.pelcfrantisek.cz/csn730873.htm). Poloha odběrního místa nebyla vymyšlena ani zakreslena bez dat.
- **Nový návrh samostatného nuceného odtahu garáže**, přívod venku nízko a odtah vzadu vysoko vyvedený ven, bez HERU. Neprohlašuje se, že současný model má protilehlé přirozené větrací otvory. Navázat ve VZT, ELE a stavební části. Provozní dimenzování a poloha vyústění jsou návaznou koordinací, nikoli novými požárními úseky.
- [ČSN7360582011, veřejná zakázka](https://zakazky.krajbezkorupce.cz/document_185561/01f921d4e65ecb88fa79ce16aa3eaaf9-csn-73-6058_2011-pdf), přílohaA: přirozená nadzemní garáž vyžaduje příčné větrání; nepoužít tuto větev automaticky na zapuštěnou S03 s jedinou volnou fasádou. Před finálním dimenzováním ověřit aktuální vydání a příslušnou větev postupu.
- D.3-04 obsahuje tři půdorysy1:100 naA3, PHP-1/2, AD-1/2/3, QS a šipky. **Jde o návrhové značky, nikoli automatický výpočet průchodné šířky či certifikaci konstrukcí.** Generátor `pbr_plans.py` přebírá fyzickou SVG geometrii a dveře/schody, odstraňuje tabulky/kóty. Výstup ukládá hash každého zdrojového SVG. Po změně geometrie nejdřív obnovit příslušné stavební půdorysy, pak tento výkres. Nevyžaduje Blender.
- Únik ze S03 vede přes S04 přímo ven, nikoli přes S05. IFC název uličních dveří „Basement front door S.05“ je historický; jejich geometrie je v S04. Text a zákres vycházejí z geometrie.
- Přesný rozsah opačného PNP sousedů a vyšší terén nejsou zjištěny novými výpočty bez vstupů. Neprohlašovat, že stačí jen podpis bez případné úpravy konstrukčních detailů.

## Zjednodušení konstrukční části na přání stavebníka – 9. 12. 2026

Kapitola 5 D.3-01 nově používá stručný přehled požadavků a konstrukcí s návrhovou odolností a závěrem „vyhovuje“. Rozbor klasifikačních podmínek zůstává zde, mimo vydávanou zprávu. Předchozí znění je zálohováno v `archive/pbr/D.3-01-before-construction-simplification-2026-12-09.md`. Není v oficiálním balíku.

### Použité hodnoty bez příspěvku omítek

| Konstrukce | Hodnota v PBŘ | Podklad / výběr hodnoty |
|---|---|---|
| Ztracené bednění 300 mm s úplnou betonovou výplní | REI 180 DP1 | Posouzení BEST, 23. 2. 2012, tabulka pro tl. 300 mm: REI180 i při oboustranném ohřevu a μfi=0,70. Výplň podle podkladu nejméně C12/15; v návrhu předepsáno nejméně C16/20. |
| Plné VPC bloky 240 mm, objemové třídy 1,8 a 2,0 | REI 180 DP1 | Normové tabulky zveřejněné VAPIS: neomítnuté plné bloky, alternativní αfi≤0,70, pro REI180 tl. 240 mm. Tabulka Silka potvrzuje REI180/R180 pro příklady 240 mm v objemových třídách 1,8 i 2,0. |
| Původní Ytong Klasik 300 mm; po změně níže již nepoužit | REI 180 DP1 | Historický podklad: výrobková tabulka Xella pro Klasik PDK i HL 300 mm. |
| Porfix P2-440 PDK 300 mm, vnitřní nosná funkce | R 180 DP1 | Konzervativní snížení R240 z FIRES-CR-140-16-AUPS; nevyužívá se kritérium M a nepřiznává se automatická EI klasifikace neomítnutým suchým styčným spárám. |
| Porotherm POT + MIAKO 150/210 nebo rovnocenný | REI 120 DP1 | Technický list systému 150126 bez omítky, již archivovaný. |

**Ztracené bednění:** [posouzení stěn BEST](https://www.izomat.cz/out/media/best-pozarni-odolnost-sten-ze-ztb-2012.pdf), lokálně `manufacturer_data/pbr/best-lost-formwork-fire.pdf`. Důležité upřesnění proti prvnímu návrhu: tento konkrétní podklad výslovně připouští posoudit zcela vyplněnou tvarovku jako souvislou betonovou stěnu. Původní obecné varování před použitím celé tloušťky nebylo pro tento systém vhodné. Hodnota neplatí pro duté/nevyplněné tvárnice; zůstává předpoklad správně navržené a provedené nosné stěny.

**VPC:** [VAPIS – stavební fyzika, nosné prostor ohraničující stěny](https://vapis-sh.cz/index.php/cs/vapenopisek/planovani/stavebni-fyzika). HTML s původními colspan/rowspan je v `manufacturer_data/pbr/vapis-fire-tables.html`. Pozor na plochý textový výtah: alternativní řádek αfi≤0,70 má sloučené buňky pro REI30/60, pak REI90=150, REI120=175, **REI180=240 mm bez omítky**. αfi=NEd,fi/NRd; zveřejněný výklad vztahuje 0,70 k plnému využití za běžné teploty. Pro zprávu se proto výslovně předepisují **plné** bloky, ne libovolná dutá varianta bez tabulkového průkazu. To nemění pevnostní třídu 10 ani objemové třídy v modelu a neoznačuje všechny naše VPC za Silka 20. [Přehled Silka](https://img.pro-doma.cz/userfiles/product/14552/df880599bb09a0c1668d4aed609767d7.pdf), archiv `silka-masonry-data.pdf`, obsahuje podpůrné výrobkové příklady E240S (20-1,8) a KSRP240 (20-2,0); nejsou vydávány za přesný dosud neurčený výrobek našeho domu.

**Ytong:** [Xella – produktový katalog 2026](https://storefrontapi.commerce.xella.com/medias/PK-CZ-26-04-web.pdf?context=bWFzdGVyfHJvb3R8ODgzNjc2OXxhcHBsaWNhdGlvbi9wZGZ8YUdJeUwyaG1NeTh4TVRBNU5UY3dORGs1TXpneU1pOVFTMTlEV2w4eU5sOHdORjkzWldJdWNHUm18N2YxMjRiMjE2MWUxZjU4MWQ3ZDk1MWMyOThlZTk2NDdlMzM2MjFkZGM0NGM1ZTg0Y2Y4OTExNDRmMzVhNzYxMg), tabulka Klasik PDK/HL 300 mm, REI180. Tepelnětechnická a akustická poznámka k omítkám se nesmí zaměnit za zvýšení požární odolnosti. V PBŘ se žádný bonus za omítku nepřičítá.

**Porfix:** zkoušený vzorek 250 mm neměl plošnou omítku; lepidlem byly oboustranně překryty styky. Podklad dovoluje tloušťku zvětšit, výška je do 3 m, zatížení do 50 kN/m. Proto je použita nižší **R180** pro vnitřní nosnou funkci, nikoli libovolné REI-M240 bez vazby na provedení. Způsob zdění, spáry a běžný statický návrh nadále určují systémové předpisy. Další aktuální výrobkový odkaz: [Porfix P2-440 – produktový list](https://www.porfix.cz/storage/Document_DocumentTranslation/1-2000/657_file_pl-porfix-p2-440-tl-250-cz.1762953917.pdf).

### Co zůstává samostatným návrhem

Zkrácení textu není důvodem přiznat holému HEB180 R30 nebo nedoloženému podhledu požární klasifikaci. V kapitole 5 zůstává krátce uvedena navržená ochrana HEB a požadavek na dřevěné konstrukce/SK7/střechu; konkrétní zbylé kontroly jsou soustředěny v K2. Rozsáhlý popis ohořívání, zbytků průřezů, podmínek protokolů a akustického detailu 2HD22 byl odstraněn z hlavní konstrukční části, nikoli ze zdrojových poznámek.

## Zbývající Ytong nahrazen Porfixem; možnost betonové ochrany HEB – 9. 12. 2026

Na výslovný pokyn stavebníka byly poslední tři skutečné stěny Ytong Klasik změněny na **Porfix P2-440 PDK 300 mm**: dvě podélné stěny přízemí a horní stěna mezi kuchyní a schodištěm. Staré popisy v legendách již uváděly Porfix, ale při kontrole IFC se ukázalo, že tyto tři materiálové sestavy dosud obsahovaly Ytong. Nyní je sjednocen generátor, skutečné přiřazení v IFC, popisy, B a PBŘ. Geometrie, tloušťky, polohy a zakládací řada zůstaly zachovány; porovnány mezní souřadnice i objemy všech tří stěn před/po změně. Identifikátor hatch `ytong-klasik` zůstává společným grafickým vzorem Porfixu, ne materiálovým určením stěny.

### Beton pouze mezi pásnicemi pro R30 – ověřená alternativa k nátěru

- [EN 1994-1-2:2005, čl. 4.2.2(10) a tabulka 4.3](https://gaprojekt.com/wp-content/uploads/2021/11/Eurocode-4-Design-of-composite-steel-and-concrete-structures.pdf#page=170), PDF strana 169 / tištěná strana 47: při pouhé izolační funkci betonu je pro **R30 krytí c = 0 mm** a norma výslovně připouští beton pouze mezi pásnicemi ocelového profilu. Pro R60 tabulka uvádí 25 mm. **Spodní pásnice při R30 nemusí být zespodu zakryta betonem.** Nezaměnit za holý profil bez betonové výplně nebo za pouhou nadbetonávku nad profilem.
- Čl. 4.2.2(11) obsahuje pro R30 výjimku z obecné obvodové sítě podle 5.1(6); česká pomůcka [ČKAIT TP 1.6.1, kap. 4.2.2](https://profesis.ckait.cz/dokumenty-ckait/tp-1-6-1/) uvádí c=0 také, ale doprovodnou poznámku o síti ponechává obecně. Proto při detailu rozlišovat úplnou normu a stručnou pomůcku. Udržení výplně mezi pásnicemi a návaznost na strop zůstávají součástí konkrétního stavebního detailu; nepřisuzuje se jí zvýšení únosnosti spřažením bez jeho návrhu.
- Pro HEB180 má výplň mezi pásnicemi při zarovnání s jejich hranami plochu přibližně **0,025875 m²**, tj. **25,9 l/m a 62,1 kg/m** při 2400 kg/m³. Výpočet: obálka 180×180 mm minus skutečný ocelový průřez přibližně 6525 mm², včetně náběhů r=15 mm. To nezahrnuje dodatečnou výplň okolních mezer stropu.
- Současný profil je uprostřed stropu 210 mm, takže má 15 mm místa nad i pod pásnicemi. Varianta R30 s výplní pouze mezi pásnicemi nepotřebuje zvětšit podhled ani polohu nosníku. Výplň lze provést před osazením nebo ze stran do bednění; není nutné čerpat pod spodní pásnici.
- R je únosnost nosníku. E/I jsou celistvost a tepelná izolace případné dělicí konstrukce; označení celé stropní sestavy REI30 nelze automaticky odvodit jen z R30 tohoto nosníku. V současné koncepci společného požárního úseku je pro HEB rozhodující nosná funkce R.
- Stav vydání: [ČAS – ed. 2, kat. 524137](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=524137), vydána říjen 2026; [přechodné nahrazení původního vydání](https://csnonlinefirmy.agentura-cas.cz/html_nahledy/73/524137/524137_nahled.htm) od 31. 3. 2028. Výše citovaný konkrétní článek/tabulka patří k první generaci EN 1994-1-2:2005 převzaté v ČSN v roce 2006. Při finálním návrhu nepřekládat čísla článků bez kontroly do nového vydání.

Při původním dotazu na tloušťku nebyla ochrana ještě měněna. **Následně stavebník betonovou výplň výslovně zvolil; aktuální provedení uvádí následující odstavec.**

## Provedení betonové výplně HEB a kontrola podpěr podesty – 9. 12. 2026

### HEB – zvolená varianta je nyní provedena v návrhu

Všechny čtyři HEB mají v IFC samostatnou **betonovou výplň obou prostorů mezi pásnicemi**. Ocel zůstává ve své poloze, nemění se výška stropu, pod pásnicemi se beton nepřidává. `steel_profiles.add_heb_concrete_infill` odečítá skutečný ocelový profil včetně náběhů od jeho obálky; nevytváří překrývající se plný betonový kvádr. Výplň je označena jako nenosná izolační součást s vazbou na chráněný HEB a návrhovým R30. Protipožární nátěr je nahrazen touto metodou v B a D.3-01. `test_heb_infill.py` ověřuje oba směry nosníku, zachování oceli, přesný součet objemů a nepřítomnost betonu nad/pod pásnicemi. Výtěžnost skutečného betonu se upraví o místa vyplněná jinými betonovými částmi konstrukce; součet objemů modelových těles není automaticky objednací výkaz bez sjednocení.

### Dřevěné podpěry podesty – samostatná kategorie schodiště

Opětovně ověřena tabulka ČSN730802/730833 ve výrobkovém přehledu [Fermacell, Navrhování a provádění dřevostaveb, str.37](https://marketing.fermacell.cz/viewer/navrhovani-a-provadeni-drevostaveb/files/assets/basic-html/page37.html): konstrukce schodiště uvnitř PÚ mimo CHÚC má pro II. i III. SPB **R15 DP3**. Samostatná řádka pro nosné prvky nezajišťující stabilitu budovy má rovněž pro II. SPB R15. Požadavek DP1 pro hlavní nosné prvky v PP se nemá automaticky přenášet na tyto pomocné podpory. Návrhově jsou proto sloupky výslovně určeny **jen pro mezipodestu, nikoli pro MIAKO, SK7, stěny či krov**. Připojení SK7 ke sloupkům jako k nosné podpoře by bylo změnou této koncepce. Ověření aktuálního úplného znění normy je součástí autorizace PBŘ; původní obecná nejistota „dřevo začíná v PP, tedy možná musí být DP1“ již není samostatným návrhovým bodem.

**Výpočet:** `.venv-pdf/bin/python pbr_landing_posts.py` čte aktuální geometrii schodiště a sloupků z IFC, bez Blenderu. Výstup `build/house2/pbr_landing_posts.json`:

- 6 sloupků120×120mm, plná nepodepřená délka **4,1175m**; blízké stěny se nepovažují za opory proti vzpěru ani za ochranu před požárem.
- Navržené minimum **C22**, fc,0,k20MPa, E0,05=6700MPa, kfi1,25, γM,fi1,0. [EN338 – přehled Swedish Wood](https://www.svenskttra.se/siteassets/5-publikationer/pdfer/sw-design-of-timber-structures-vol2-2022.pdf#page=10).
- Čtyřstranná expozice, βn0,8mm/min, d0=7mm, k0=15/20: deff17,25mm, účinná strana **85,5mm**. [EN1995-1-2, redukovaný průřez §4.2.2](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1995.1.2.2004.pdf).
- Relativní štíhlost2,9013; redukce vzpěrem kc0,11108 při βc0,2; osová únosnost při požáru **20,30kN**. Použity pevnost i tuhost s odpovídajícím kfi; v poměru pro relativní štíhlost se jejich násobek ruší.
- Objem obou modelovaných ramen a podesty **0,61005m³**, uvažovaná tíha dřeva5,0kN/m³ a dalších1,0kN za zábradlí/spoje. Zatížený průmět všech tří částí6,405m²; konzervativní užitné zatížení4,0kN/m², ψ2=0,3 pro požární kombinaci. Připočtena celá vlastní tíha jednoho sloupku.
- **Celá svislá požární tíha schodiště a podesty je přisouzena jedinému sloupku**, bez dělení šesti a bez úlev za podpory ramen ve stěnách/podlahách: **12,033kN**, do zprávy zaokrouhleno nahoru na12,1kN. Osové využití0,593.
- Jde o **ověření osově zatíženého průřezu se vzpěrem**, nikoli o průkaz každého možného spoje, excentricity, bočního namáhání či celé soustavy schodiště. Vyhovující výsledná velikost sloupků neodstraňuje potřebu patního/hlavového spojení a bočního zajištění, které zachovají R15. Tyto konkrétní detaily zůstávají v K2. Geometrie ani poloha sloupků se nemění; do IFC přidán minimální požadavek C22 a R15.

`test_pbr_landing_posts.py` ověřuje nezávislou Eulerovu a materiálovou horní mez kapacity i pokles únosnosti při větší délce a delším požáru. Zkrácený výsledek je v D.3-01, nikoli rozsáhlý výpočtový rozbor ve vlastním textu PBŘ.
## Krov R15 – možnosti doložení, 9. 12. 2026

### Doplnění: kamenná vata, Double Tram a sloupky

Uživatel potvrdil **kamennou vatu**. Dotaz na Double Tram zatím není pokynem měnit geometrii nebo automaticky převzít celý systém do skladby.

[Systémový technický list Isover Double Tram](https://www.isover.cz/dokumenty/systemove-technicke-listy/stl-isover-double-tram-cz.pdf), str. 1, deklaruje pro variantu Tram MW třídu reakce na oheň **A1**. Ve zveřejněném třístránkovém listu není uvedena klasifikace R/REI celé střechy ani doba únosnosti připevnění při požáru. A1 nelze vydávat za REI15 ani za požární únosnost vrutů. Systém obsahuje konstrukční prkno nejméně 22 mm a podhled kotvený přes toto prkno do dlouhých vrutů DBT; retenci izolace a podhledu je nutné zahrnout do příslušného detailu. Pro zamýšlenou kamennou variantu se uvažuje **Tram MW**, nikoli EPS. Podklady výrobce připouštějí různé výplňové izolace; naše výplň bude podle uživatele kamenná. Nebyla nalezena veřejná požární klasifikace přesné kombinace Double Tram MW + INTELLO + prázdná dutina 30 mm + Fermacell 3×10 mm.

Nově přepočítány osové síly dvou sloupků v aktuálním `roof_frame_3d_house2.py`, s původní tuhostí rámu, rovnoměrným G=150 kg/m² skutečné střešní plochy bez experimentálního snížení na krajích, vlastní tíhou modelovaného dřeva, střešním sněhem 1,5 kN/m² a požární kombinací **G + 0,2 S**, symetrický i oba nesymetrické případy. Použity skutečné řídké spojky, bez přidaných diagonálních vzpěr. Každý sloupek má Nfi≈**10,98 kN**; dřívější průzkum s redukovanou tuhostí všech dřevěných prutů dal **12,56 kN**. Pro srovnání lze zaokrouhlit nahoru na **13 kN**; nejde o obecnou obálku všech možných poruch rámu.

Pro C22, sloupek 160×160 mm, délku 3,21956 m, kloubové konce a žádné mezilehlé boční podepření dává `pbr_landing_posts.axial_fire_resistance` při 15min čtyřstranném požáru účinný průřez **125,5×125,5 mm**, λrel≈1,546, kc≈0,360 a osovou únosnost se vzpěrem **141,75 kN**. Výpočet používá fc,0,k=20 MPa, E0,05=6700 MPa, kfi=1,25, γM,fi=1, βn=0,8 mm/min a d0·k0=5,25 mm. Pro 13 kN jde o přibližně **9,2 %** této únosnosti. Předpokládaná dřevina/třída je C22, bez otvorů a zeslabení v posuzovaném průřezu. **Zvětšování sloupků z důvodu čistě osové R15 podle této kontroly není potřebné.** Hlavové a patní spoje, excentricita, zachování podpory sedla/vaznice a prostorové stability zůstávají samostatným detailem; výsledná odolnost celé střechy z této jediné kontroly neplyne. Výstup uložen v `build/house2/pbr_roof_posts_loads.json`.

Prověřena současná skladba: 24 mm záklop, 200 + 200 mm minerální izolace, INTELLO, **prázdná instalační mezera 30 mm**, **3×10 mm běžný sádrovláknitý Fermacell**. Jde o průzkum dokladové cesty; skladba ani oficiální klasifikace se tímto zápisem nemění.

- [Aktuální požární a akustický katalog Fermacell](https://www.fermacell.com/cz-cs/centrum-stahovani/dokumenty/ostatni/pozarni-a-akusticky-katalog-fermacell), uložený `manufacturer_data/pbr/fermacell-fire-catalogue-current.pdf`: tištěné strany 94–95 (PDF str. 65) obsahují střešní systémy 2HD11/15/16 s REI20/REI30 podle PKO-19-122/AO204. **Řádek 2HD22 se 3×10 mm má akustické údaje, ale nemá vyplněnou požární klasifikaci.** Nelze mu ji přisoudit z tloušťky opláštění nebo z akustického DIN detailu. Odlišují se též izolace a rošt; varianta s izolací těsně za deskami není automaticky dokladem varianty s prázdnou instalační dutinou.
- Tentýž katalog, tištěná str. 97 (PDF str. 66), uvádí **K₂30 pro 2×10 mm** běžných sádrovláknitých desek, alternativně pro 18 mm. K₂ je ochranná účinnost opláštění vůči podkladu; není to samostatné R ani EI celé střechy. Jako návrhová cesta je vhodné využít klasifikované opláštění pro ochranu zakrytých krokví a samostatný výpočet nosné konstrukce. Je nutné převzít použitelný rozsah klasifikace pro rošt, kotvení a přesazení spár, sklon, dutinu, třetí vrstvu a její hmotnost, napojení a prostupy. Samotné tvrzení „máme více desek“ klasifikaci nenahrazuje.
- [Výrobce – James Hardie solutions for CLT](https://fermacellplaksnes.lv/wp-content/uploads/2025/01/James-Hardie-solutions-for-cross-laminated-timber-CLT.pdf), tištěné str. 30–32: rozlišuje ochranné opláštění, začátek zuhelnatění a odpadnutí desek; popisuje stropní zkoušku K podle EN14135. Je to podklad k metodě, nikoli klasifikace našeho krokvového systému.
- [VKF uznání 25832](https://services.vkg.ch/rest/public/georg/bs/antraege/025832/ausweise?sprache=de), vydané 15. 9. 2026, platnost do 31. 12. 2029: základní 18mm Fermacell K30; podklady zahrnují PCA10168, PB III/B-07-221 a GA-2021/031a-Mey. Výslovně připouští vodorovné, svislé a šikmé aplikace v rozsahu zkoušky a popisuje přenositelnost dutin a upevnění. **Tento konkrétní dvoustránkový výpis není přímým dokladem 2×10 ani 3×10 mm**; nelze z něj přebrat jen příznivou část rozsahu a nahradit desky libovolnou tloušťkou.

Odhalené vaznice 180×260, sedla a zejména sloupky 160×160 nemají automatickou ochranu podhledem. Pro R15 se posuzují zbytkové průřezy podle ČSN EN1995-1-2, požární kombinace zatížení, stabilita a spoje. Předběžná čtyřstranná redukce při βn=0,8 mm/min, d0=7 mm a k0=0,75 dává po 15 min **17,25 mm na stranu**, tedy sloupek **125,5×125,5 mm**, vaznici **145,5×225,5 mm**. Tyto rozměry jsou vstup do výpočtu, nikoli průkaz únosnosti nebo spojů.

Průzkumný běh `build/house2/pbr_roof_unprotected_probe.json` použil model `roof_frame_3d_house2.py`, G + 0,2 S, hmotnost 150 kg/m² po celé střeše a skutečné řídké spojky. Ukazuje rezervu hlavních vaznic, sloupků a sedel. **Není úplným normovým posudkem**: předpokládá čtyřstranné ohoření a plnou nezajištěnou délku každého prutu, nezahrnuje průkaz spojů, skutečného bočního zajištění ani ochranného opláštění. U krokví je tento model nepoužitelně konzervativní a nevyhovující; výsledek se nesmí vydávat ani za důkaz selhání skutečné skladby, ani za doklad R15. Pro konečný průkaz je potřeba započítat doložené opláštění a skutečné zajištění krokví, nikoli pouze opsat výsledek simulátoru.

**Závěr:** existuje konkrétní cesta k R15 bez předem požadované změny tlouštěk skladby: klasifikovaný detail ochranného podhledu + výpočet dřevěné nosné cesty včetně exponovaných prvků a spojů. Na základě samotného katalogu zatím nelze současné sestavě připsat hotovou klasifikaci R15/REI15. Požární uzavřenost EI15 využitá ve výpočtu odstupů zůstává samostatnou kontrolou.

### Následně zvolený rošt a kotvení – 9. 12. 2026

Na pokyn stavebníka doplněny **latě 40×60 mm**, hloubka 40 mm, osové vzdálenosti nejvýše 400 mm. Původní prázdná instalační mezera 30 mm se v aktuálním modelu a popisech mění na **40 mm**. Hřeben, vnější roviny střechy a podlahy se nemění; nejnižší podhled klesá z 1234,0 na přibližně **1221,7 mm** nad podlahou. Výše uvedené průzkumné odkazy na 30mm mezeru popisují stav před touto změnou.

Každá deska se navrhuje upevněná přímo do latí šrouby Fermacell Ø3,9 mm, délky pro jednotlivé vrstvy **30/40/55 mm**, rozteč nejvýše **200 mm**; počáteční zakotvení je **20/20/25 mm**, minimum 20 mm. Rošt bude mechanicky připojen do nosného krovu, u šikmin ke krokvím přes 200mm podkrokevní izolaci. Tím se nepředepisuje konkrétní neověřený vrut nebo závěs pro překlenutí izolace ani automatická požární klasifikace Double Tram.

[Fermacell – obecná tabulka kotvení stropů](https://marketing.fermacell.cz/viewer/pozarni-a-akusticky-katalog/files/assets/basic-html/page53.html) uvádí pro 1×10 mm na dřevu šroub Ø3,9×30 mm po 200 mm (20mm nominální zakotvení). Výše zvolené schéma tří vrstev je projektová specifikace; není vydáváno za přesně odzkoušené schéma PKO-19-122. Z aktuálního katalogu převzato **2 HD 11: REI20 DP3, PKO-19-122/AO204**, s 1×10 mm a latěmi 40×60. Starší webový katalog uvádí starší PKO-14-015; čísla nejsou zaměňována.

Srovnávací reference je uvedena stručně i v PBŘ. **Závěr „vyhovuje“ pro celou střechu nebyl odvozen jen z podobnosti:** zachovat únosnost těžšího roštu/připojení, mechanickou stabilitu opláštění a retenci izolace; současná prázdná dutina a odsazení roštu nejsou shodné se zkoušeným řezem. Zvětšení latí a počáteční zakotvení jsou konkrétní návrhové vstupy do K2. Samotné R15 dřevěného prutu se neztotožňuje s EI podhledu.

### K₂30 jako hlavní podklad ochranné funkce podhledu

Na následný dotaz stavebníka výslovně doplněno do kapitoly 5.5 PBŘ **K₂30 pro 2×10 mm běžného Fermacellu**. Je to věcně silnější podklad pro ochrannou funkci než pouhá podobnost s 2 HD 11, protože posuzuje ochranu podkladu před vznícením, zuhelnatěním a poškozením při zkoušce. Hodnota potvrzena v aktuálním uloženém katalogu, tištěná str.97 / PDF str.66, a v [dřívějším veřejném katalogu, str.68](https://marketing.fermacell.cz/viewer/pozarni-a-akusticky-katalog/files/assets/basic-html/page35.html). Nepředpokládá se zde lineární sčítání minut podle počtu vrstev ani automatický přenos certifikace na změněnou skladbu. Pro R15 zakrytých nosných prvků lze využít doloženou ochrannou funkci v rozsahu aplikace spolu s výpočtem únosnosti; tím není současně doloženo EI podhledu ani ochrana odhalených sloupků.

Konkrétní zbylé podmínky jsou rozsah klasifikace pro šikminy/vodorovný podhled, dutinu40mm, přidanou třetí vrstvu, spoje, skutečný rošt a jeho připojení přes izolaci. Z [veřejného výpisu VKF25832](https://services.vkg.ch/rest/public/georg/bs/antraege/025832/ausweise?sprache=de) nelze tyto podmínky pro 2×10 převzít jako hotové: výpis má jako základ 18mm desku. **2 HD 11 zůstává podpůrnou srovnávací referencí, K₂30 je nyní uvedeno jako hlavní podklad ochranné funkce**, nikoli jako automatické „REI30“ celé střechy.

### Početní kontrola roštu a doložení klasifikace

Navázáno skriptem `pbr_roof_lining.py`, testy `test_pbr_roof_lining.py` a podkladem [Kontrola podhledu střechy](pbr_roof_lining_check.md). Použito skutečné největší pole **1 005 mm**, nikoli nominálních 670 mm. Latě C22 **60×40 mm** po 400 mm, zatížení celého podhledu **0,60 kN/m²**: ohyb ULS využit 30,2 % (součet využití v obou osách), smyk 8,7 % (kcr = 0,67), konečný průhyb 1,79 mm proti L/300 = 3,35 mm. Pro podpory vyčíslena reakce až **0,407 kN v ULS**, v požární kombinaci 0,302 kN; pro samostatnou konzolu i moment od odsazení. **Je ověřen průřez latě a určeny účinky do podpory; není tím ověřena konkrétní konzola, vrutový spoj ani ochranná funkce celé sestavy.** Výsledek skriptu proto výslovně neoznačuje střechu jako R15.

Stavebník dodal [fermacell_vapor.pdf](https://www.mta.cz/site/assets/files/1607/fermacell_vapor.pdf). Dvě strany obsahují technické údaje běžných, greenline a Vapor desek a znovu potvrzují K₂30 pro 2×10 mm. **Neobsahují podmínky upevnění ani kompletní klasifikační protokol**; použití Vapor místo obyčejného Fermacellu se nenavrhuje. Soubor archivován v `manufacturer_data/pbr/fermacell-vapor.pdf`, původ a SHA256 v `sources.json`.

Ověřeno konkrétní označení dokumentace: **KB III/B-07-059, MFPA Leipzig**; historický výzkumný podklad uvádí též PB III/B-07-059 a datum 13. 8. 2007. Veřejné materiály s identifikací obsahují jen souhrn, nikoli celý protokol s montážními podmínkami. V technických údajích nesměšovat klasifikaci K₂ s nosností zavěšení nebo EI. Připraven [konkrétní dotaz na Fermacell](pbr_fermacell_dotaz.md) s celou skladbou, kotvením a vypočtenými reakcemi. **Nebyl odeslán.** Pokud výrobce dodá použitelný montážní detail a rozsah klasifikace, lze navázat přesným posouzením podpory; v této revizi se žádná nezvolená distanční konstrukce nedoplňuje do modelu.



### Návrh doložené varianty SK7 – Rigips PK 21, 9. 12. 2026

Jde o **návrh k výběru, nikoli změnu modelu nebo uzavřený posudek skutečného SK7**. Získán aktuální Požární katalog Rigips 03/2026, který podle výrobce nahrazuje starší vydání. Archiv `manufacturer_data/pbr/rigips-fire-catalogue-2026-03.pdf`; odkaz na [aktuální vydání a změny](https://www.rigips.cz/clanky/novinky-v-pozarnim-katalogu/).

- Str. 82: **PK 21 / 4.10.13, REI 30 DP3**, dřevěné trámy nejméně 40×120 mm, nosná deska z fošen 30 mm spojených na polodrážku nebo OSB 22 mm na pero a drážku, podhled 1× RF (DF) 12,5 mm na R-CD, montážní profily nejvýše po 500 mm. Minerální izolace přípustná bez minimálního požadavku. Katalogové minimum průřezu není statické dimenzování našeho rozpětí.
- Str. 83: pro 1×12,5 mm tabulka 1; při nosných profilech a závěsech po 600 mm připouští 20 kg/m² dodatečného přitížení pro závěs typu A. Minerální vata se započítává do dodatečného zatížení. Použít skutečné systémové závěsy, spojky, kotvení a obvodové detaily, nikoli jen nahradit libovolnou bílou desku růžovou.
- Str. 86: vzdálenost spodního líce nosné stropní desky od horního líce SDK nejméně **230 mm**; další podmínky včetně hořlavých doplňků/kabelů a rozsahu aplikace. Dřevěné trámy a deska jsou výslovně součástí dřevěné varianty na str. 82; obecný zákaz dalších hořlavých materiálů v dutině nepřevádět na zákaz předepsaných nosných trámů.
- Skutečný SK7 má půdorys **2,23×1,30 m = 2,899 m²**. Od spodního líce současné 50mm dřevěné vrstvy z = +0,170 m k hornímu líci SDK z = −0,2125 m zbývá **382,5 mm**. Výškově tedy systém lze navrhnout při zachování podlahy i spodního líce podhledu.
- Konkrétní doporučená koncepce: celkem 50 mm dřeva tvoří **20mm dřevěný nášlap nad 30mm nosnými fošnami na polodrážku** (aby nosná deska odpovídala katalogové variantě); samostatné trámy předběžně **C24 80×200 mm po nejvýše 400 mm**, vedené mezi zděnými bočními stěnami přes šířku cca 2,2 m; 200 mm kamenné vaty; zbývající dutina a systémový kovový rošt; **RF (DF) 12,5 mm** ve stávající výšce podhledu. Nosné trámy nepřenášejí další zařízení, zdivo ani schodišťovou podestu. Přesná rozteč/uložení se navrhne podle nosné cesty a průchodů stávajících sloupků.
- Šest sloupků podesty nesmí být bez nového výpočtu přidáno jako podpory podlahy R30. Dnes prochází oblastí SK7; lemování a ochrana kolem průchodů musí být součástí skutečného návrhu. Samotné jméno PK21 neřeší otvory, výměny, zatížení, uložení a napojení. **Předběžná velikost trámů výše není dokončeným výpočtem únosnosti nebo ověřením těchto detailů.**
- Před přijetím lze místo toho zvolit malou samostatnou železobetonovou desku, pokud bude výhodnější nehořlavá nosná konstrukce. Tato alternativa zde nebyla dimenzována a nebyla přidána do modelu.


### Zarovnání dveří suterénu – 10. 12. 2026

Otvor S.03–S.04 byl přesunut o 1950 mm k zahradě na stejný interval Y
3,220–4,220 m jako otvor S.04–S.05. Obálka komína je X 4,120–4,620 m,
Y 4,770–5,170 m. Podélný odstup od zahradního ostění je 550 mm;
nejmenší půdorysná vzdálenost zavřené zárubně včetně obložek vyšla
531,8 mm a čar stávajícího dveřního oblouku/křídla 608,3 mm.
Odstup tedy není problémem pro příslušné provedení Schiedel ABSOLUT T400
G50 podle výše uvedeného technického listu. Nejde o nový výpočet teplot
ani o ověření konkrétního nemodelovaného vybíracího otvoru; přístup k němu
musí zůstat volný. Podlaha v S.04 je betonová. Stejné změně odpovídají
nová trasa úniku v D.3-04 a poloha garážového vypínače, odvozená od dveří.
Nosné překlady nad zarovnanými otvory jsou návazností statického řešení.


Následná úprava 10. 12. 2026: dveře S.03–S.04 včetně zárubně byly
odstraněny; zachován je nevyplněný otvor 1000 mm ve stejném místě a překlad.
Výše uvedená měření zárubně/křídla popisují předchozí variantu. Dveře
S.04–S.05 zůstávají. Vodoměr v S.04 byl přesunut přibližně o 605 mm
k zahradě; jeho obálka je 150 mm za koncem půdorysného oblouku uličních
dveří a 50 mm od dokončené předstěny.

### Dřevěná schodišťová ramena – podklady k pokračování 10. 12. 2026

Dřevěné schodiště je možné: dosavadní návrhový požadavek R15 DP3 připouští hořlavé nosné dřevo. [ČKAIT TP1.7](https://profesis.ckait.cz/dokumenty-ckait/tp-1-7/) uvádí jak příklady masivního dřevěného schodiště R15, tak úlevu pro schodiště na únikové cestě sloužící méně než10 osobám. U počtu osob odkazuje na ČSN730818 (návrhový počet s koeficientem1,5 nebo plošné obsazení). Stejná pomůcka v jiné části obecně uvádí15 minut pro schodiště RD; aktualizace pomůcky je2019. Úlevu tedy nejprve ověřit v aktuálním úplném znění ČSN730802 čl.8.9 a v návaznosti na ČSN730833 a skutečný normový počet evakuovaných osob. Samotné zadání čtyř obyvatel ani čistá plocha místností automaticky není takovým průkazem. Dosavadní R15 z oficiálního návrhu zatím nevypouštět a ochranu HEB neměnit.

Při zachování R15 lze postupovat výpočtem únosnosti zbytkových průřezů, spojů a podpor podle ČSN EN1995-1-2, výrobkovým dokladem schodiště nebo navrženou požární ochranou. Opláštění spodku otevřených stupňů není automaticky úplným zakrytím jejich všech požárně exponovaných ploch. Model nyní přebírá výchozí stupnice40 mm a schodnice50×300 mm z `Storey.stair`; není to doložená R15 sestava. Podesty a připojení je nutné řešit jako součást nosné cesty. [ČKAIT TP1.6.1](https://profesis.ckait.cz/dokumenty-ckait/tp-1-6-1/) shrnuje možnosti průkazu odolnosti výpočtem a tabulkami.


### Výsledek kontroly ramen R15 – 10. 12. 2026

Na pokyn stavebníka prověřena nejprve skutečná geometrie bez využití možné úlevy pro počet osob. Zvoleno smrk/jiné jehličnaté dřevo; pro kladný průřezový výsledek předpoklad min.C22. Shrnutí a zdroje: [pbr_stair_flights_check.md](pbr_stair_flights_check.md).40mm otevřené stupnice nevyhovují konzervativnímu požáru ze všech přístupných stran. Schodnice50×300 podmíněně vyhovují ohybu/smyku, nikoli neprokázanému bočnímu zajištění. Model ani oficiální výkresy se nemění.


### Tabulkový přehled odstupů v hlavní zprávě – 11. 12. 2026

Do kapitoly 7 D.3-01 a výpočtu D.3-02 doplněny společné tabulky po fasádách. Každý řádek výslovně vyjmenovává otvory O1–O10 shodné se situací D.3-03. Rozměry l/hᵤ a Sₚ jsou nejmenší obdélníkovou obálkou všech otvorů dané fasády; Sₚₒ je součet skutečných ploch otvorů. Toto je přehled geometrie, nikoli nová homogenizovaná náhrada výpočtu. Sloupec d přebírá maximum původního součtu sálání všech otvorů, pᵥ=55 kg/m², s přídavkem 0,10 m a zaokrouhlením nahoru na 0,05 m. Koeficienty k₂/k₃ ze vzoru se nepřebírají: jsou uvažovány plně otevřené stavební otvory a ostatní plochy jsou podmíněně uzavřené.

ČKAIT [TP 1.7, kapitola 13](https://profesis.ckait.cz/dokumenty-ckait/tp-1-7/) a [TP 1.6](https://profesis.ckait.cz/dokumenty-ckait/tp-1-6/) rozlišují celou stěnu od jednotlivých otvorů / skupin a připouštějí přesnější výpočet sálání. Z přehledového pₒ pod 40 % se proto neodvozuje odstup rovnoměrně otevřené stěny. Nejde o nové normové potvrzení celého PNP; podmínky stávající studie zůstávají uvedeny v navazujícím textu.

Obálka přepočtena z aktuálního IFC: garážová vrata mají stavební výšku 2,045 m a běžný suterénní vstup 2,035 m. Zaokrouhlené společné dosahy se nezměnily: uliční 3,60 m, zahradní 3,25 m, vstupní 2,15 m. Generátor obnovuje pouze vyznačený blok tabulek v hlavní zprávě; ruční úpravy ostatního textu zachovává.


### Jednotné požární zatížení pro odstupy – 11. 12. 2026 (historická větev, nahrazena návrhem 40 kg/m² výše)

Na základě volby konstrukčního systému s odkrytými dřevěnými podporami krovu se pro návrh používá hořlavý systém zahrnující DP3. Základní hodnota pro RD zůstává pᵥ=40 kg/m²; **pouze pro odstupové vzdálenosti** se podle čl.10.4.4 ČSN730802 zvyšuje o15kg/m² na55kg/m². Tento přídavek se již neoznačuje jako neurčená rezerva. V hlavní zprávě odstraněno rozporné označení „konstrukce smíšené“.

Podklad: [ČKAIT TP1.7, kapitola9 – základní40 a kapitola13 – přídavky5/10/15](https://profesis.ckait.cz/dokumenty-ckait/tp-1-7/). Článek7.2.8 uvedený ve starém vzoru odkazuje na klasifikaci systému; jeho pododstavec b) pro smíšené konstrukce se pro naši zvolenou větev nekopíruje. Pro oficiální výpočet D.3-02 a zákres D.3-03 platí55; historická numerická kontrola na45 a porovnání40/45 zůstávají jen v interních podkladech/testech. Výpočtová obálka se nemění, protože již byla stanovena na55. Základní40 se nenahrazuje globálně55 při jiných požárních výpočtech.


### Větrání garáže – vývod ve východní stěně – 11. 12. 2026

V kapitole8.4 nahrazen nesprávný předpoklad jediné odkryté uliční fasády. Zachován přívod mřížkou ve spodní části vrat; odvod umístěn pod strop ve východní stěně u zadní/zahradní části garáže. Podle aktuálních hodnot modelu je hotový strop417,625mBpv a terén ve vzdálenosti y=5m od ulice416,356mBpv, takže u horního vývodu je přibližně1,27m výškový prostor nad terénem.

Otvory jsou v sousedních stěnách. Jednoduchá preskriptivní varianta přirozeného větrání z ČSN736058:2011 přílohaA.1.1 požaduje protilehlé stěny; nelze ji na tuto dispozici automaticky převzít. Proto zůstává dříve navržený odtahový ventilátor, nově v popsaném východním vývodu. Změna se týká textu PBŘ, nikoli nových modelovaných prostupů nebo výkresu VZT.

Podklad: [ČSN736058:2011, přílohaA, veřejná projektová příloha](https://zakazky.krajbezkorupce.cz/document_185561/01f921d4e65ecb88fa79ce16aa3eaaf9-csn-73-6058_2011-pdf); [odborný článek VVI2014/3 o větrání garáží](https://www.stpcr.cz/?download=articles%2Fvvi-2014-03_s132.pdf).

### Koordinace ventilátoru garáže do VZT/ELE – 11. 12. 2026

V1 zakreslen do půdorysů VZT a ELE v 1.PP; rozvaděč jej uvádí u stávajícího FA17. Geometrie S.03: 17,0775 m² × 2,28 m = 38,9367 m³. Zvolený skutečný průtok nejméně 60 m³/h dává 1,541 h⁻¹; čistá vstupní plocha 0,025 m² znamená 0,667 m/s. Průtok musí být dosažen včetně odporů zakončení. Podklad pro objemové kritérium a rychlost: [ČSN 73 6058:2011, příloha A.2](https://zakazky.krajbezkorupce.cz/document_185561/01f921d4e65ecb88fa79ce16aa3eaaf9-csn-73-6058_2011-pdf#page=32). V dispozici s přívodem vpředu a odvodem u zadního konce sousední východní stěny se zajišťuje nucené provětrání celé délky; nejde o převzetí přirozené varianty s protilehlými otvory z A.1.

Napájení 230 V z FA17/L3, B10, A/30 mA, bilanční rezerva 20 VA nad rámec 100 VA na osvětlení podlaží. Trvalé L a ovládací Ls ze stejného obvodu, N a PE; běžný CYKY-J 5×1,5 poskytuje modrý N, zelenožlutý PE a rezervní žílu. V1 běží se světlem po celou dobu pobytu, doběh 10 minut. Místní odpojení zahrnuje i trvalé a ovládací napájení; PE se nepřerušuje. Rekuperace HERU a její bilance se nemění. V1 je výkresový návrh vysokého vývodu; skutečný otvor v nosném zdivu se zatím do 3D modelu neodečítá.


### Hlásiče – minimum a doporučené doplnění – 12. 12. 2026

Podle [§15 odst. 5 vyhlášky č. 23/2008 Sb., aktuální znění](https://www.zakonyprolidi.cz/cs/2008-23#p15-5) se základní hlásič umisťuje v části vedoucí k východu; pro vícepodlažní byt, mezonet nebo byt nad 150 m² je požadován další v jiné vhodné části. Pro náš jeden vícepodlažní byt je proto minimem AD-1 v 0.04 a AD-2 v 1.03. Ustanovení o dalším hlásiči v nejvyšším místě společné chodby patří k rodinným domům s více byty a na náš dům se nepřenáší. Třetí AD-3 v S.04 a vzájemné propojení zůstávají doporučeným doplněním, nikoli nově stanoveným povinným vybavením. §9.4, souhrn kapitoly 11 a legenda D.3-04 sjednoceny; webový zdroj zůstává v interních poznámkách.


### Úprava požární dispozice – 12. 12. 2026

PHP-1 přesunut ve výkresu pod značku AD-1, mimo nástup ke schodišti; text §9.3 upřesňuje osazení na stěně u AD-1 bez omezení průchodu. AD-1 zůstává na původní pozici. Dvojice souběžných vodorovných šipek v 1.01 je spojena v jedinou souvislou trasu k hornímu schodišti. Na pokyn stavebníka je AD-3 odstraněn z D.3-01/04 i legendy; případný další hlásič v suterénu a jeho poloha se nyní neurčují. Vzájemné propojení AD-1/AD-2 zůstává pouze doporučením. Tato změna nahrazuje předchozí návrh volitelného AD-3 v S.04.
