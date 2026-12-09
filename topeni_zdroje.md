# Vytápění a chlazení – pracovní zdroje


## Aktuální akustické posouzení – 8. 12. 2026

VYT-01 nyní používá pouze běžný režim LG, LWA = 60 dB(A). Posouzená poloha je x = −1 m, y = −1,35 m; spodní hrana 100 mm nad odhadnutým terénem. Poloha z akustické varianty je nyní převzata také do modelu, půdorysů a pohledů; souřadnice určuje HEAT_PUMP_CENTER a osazení 100 mm nad východním uličním terénem HEAT_PUMP_GROUND_CLEARANCE v house2.py. Prostý odhad vzdáleností dává přibližně 29 dB(A) u obou sousedů. Prostorový výpočet dává 30,5 dB(A) pro levý RD (maximum sítě) a 18,7 dB(A) před skutečným oknem pravého RD; u vlastního okna 0.03 asi 41,0 dB(A). Samostatná +3dB rezerva zdroje není v těchto hodnotách. Starší zdrojové obálky, noční tichý režim a paušální +3 dB za odrazy v následujících historických záznamech nejsou aktuálním zněním vydané zprávy.

Podklady výpočtu: `heating_noise_paths.py`, varianta `cache/heating_noise_paths_x-1_y-1p35.json`. Referenční okno je sdílené s výpočtem stínění (`survey_points.neighbour_window_point`), nikoli blízký zaměřený parapet bodu 60, který je půdorysně přibližně o 0,57 m vedle. Katastrální obrys a 1,5m výškový rozsah okna jsou geometrickým přiblížením; výška kamenné stěny 418,0 m Bpv je scénář odvozený z pohledů. Výpočet zahrnuje konečné zrcadlové odrazy do čtvrtého řádu a vybrané difrakční cesty, nikoli úplnou implementaci ISO 9613-2. Směrovost konkrétního LG nebyla doložena a nezapočítává se.

- [MZ – chráněný venkovní prostor a chráněný venkovní prostor staveb, zejména s. 3](<https://hluk.nrl.cz/Content/files/Metodicke-navody/mn-chvp-a-chvps.pdf>)
- [NV 272/2011 Sb., § 2 písm. r), § 12 a příloha č. 3](<https://www.zakonyprolidi.cz/cs/2011-272>)
- [IEA HPT – směrovost hluku ventilátoru](<https://heatpumpingtechnologies.org/publications/impact-of-heat-pump-installation-on-the-sound-perceived-by-theowner/>)


## Oprava akustického vstupu – 8. 12. 2026

Aktuální [specifikace LG HU071MR](<https://www.lg.com/uk/business/hvac/residential-solutions/air-to-water-heat-pump/split/hn091mr-nk5-hu071mr-u44/>) uvádí **akustický výkon60/58 dB(A)** (jmenovitě/tichý) a odvozený **akustický tlak38/36 dB(A) v5 m**. Nadpis překladu „tlak60/58“ je chybný; anglické LG uvádí Sound Power Level. Novější údaj60 nahrazuje61 z dosavadního výpočtu. Samostatná nejistota+3 dB dává denní zdrojovou obálku63, noční zůstává58+3=61. Poloprostorový přepočet2πr² již zahrnuje odraz od země; další+3 dB je projektový příspěvek odrazů od okolních pevných ploch, nikoli druhé započtení samotné země. Není to detailní model kamenné stěny a fasád. Při nominálu bez zdrojové nejistoty vychází obě sousední místa32,9/32,8 dB(A); s nejistotou35,9/35,8. Tichý režim s nejistotou33,9/33,8. Výrobce neuvádí touto dvojicí garantované maximum všech provozních stavů. Dřívější číselné záznamy níže jsou historií.


## Aktivní návrh – 8. 12. 2026: LG a 3×32 A

Na pokyn stavebníka nahrazujeme Mitsubishi sestavou LG HU071MR U44 + HN091MR NK5 z cenových důvodů. Původní důvod přechodu na třífázový Mitsubishi (omezení zátěže jedné fáze) zůstává historickou poznámkou; nově je přijat jednofázový LG a hlavní jistič 3×32 A. Předchozí výpočty a zdroje níže nejsou aktuálním výběrem.

LG databook 2022 MFL66101127: PDF s.5 vnitřní rozměry / 8 l / 2×3 kW / přívod 4 mm²; s.8 kompatibilita PHLTA, PHRSTA0 a PHDPC; s.14 charakteristika čerpadla; s.35 maximum při −15/W40 5,83 kW, COP 2,06, při −15/W55 5,32 kW; chladicí tabulka HU071MR A30/W7 7,23 a A35/W7 7,00 kW. Nezapočtený vnitřní objem hydroboxu je pokryt 10l rezervou expanze. Přídavná topná expanze 8 l, celkem16 l. Pitná expanze zůstává DD25.

Akustika: katalog61 dB(A), tichý58, nikoli certifikovaná maxima všech režimů. Návrhová nejistota +3 dB dává denní64/noční61. Noc22–06 tichý režim, dodávka musí dodržet emisní obálku; nejistota není výrobní garance výkonu v tichém režimu. Propagace zahrnuje i další3 dB pro odrazy, oddělené od zdrojové nejistoty. Noční výkony výrobce nejsou doloženy samostatnou tabulkou; omezený3kW dohřev zůstává dostupný.

Přijaté řízení: LG SW2 #6 ON / #7 OFF (poloviční3kW dohřev). CN_EXT Simple operation, rozepnuto OFF. Vstup5–12 V DC pouze bezpotenciálovým kontaktem, nezavádět230 V, kabel max10 m dle návodu. Priorita nejprve odloží2,5kW patronuL1, potom celý zdroj; při povoleném zdroji je dohřev dostupný. Objem51 l splňuje20 l požadovaných s elektrickým dohřevem, nesmí se zaměnit za80 l pro zdroj bez dohřevu.

Výrobní podklady a kontrolní součty jsou v manufacturer_data/lg/sources.json. Technické přílohy přepočítány z aktuálního IFC; návrhové domácí rezervy (trouba3,5kW, myčka/pračka/kuchyň2,3kW) se nepřevádějí bez podkladů na nižší proudy z orientační tabulky stavebníka. Libovolný souběh všech maxim se32 A negarantuje.


## Nová volba zdroje — 8. 12. 2026

Stavebník vybral z cenových důvodů návrat k **LG THERMA V Split 7 kW HU071MR U44 + HN091MR NK5**, s ochotou navýšit hlavní jistič na 3×32 A. Historický důvod přechodu na třífázové Mitsubishi níže je překonán touto novou volbou. Zatím jde o vybranou náhradu: model, tepelná ověření a vydaná dokumentace se musí převést jako koordinovaná revize. Střešní experimenty zůstávají oddělené a nepřepisují skladby předané specialistům.

Předběžná kontrola oficiální LG tabulky: při −15°C a výstupní vodě 40 °C **5,83 kW** včetně vlivu odmrazování, proti současné zjednodušené ztrátě přibližně 4,50 kW. Elektrické maximum/Peak Control a samostatné jednofázové dohřevy jsou rozlišeny v `manufacturer_data/lg_hu071mr_hn091mr_electrical.json` a v novém zápisu `elektro_zdroje.md`. Návrhová tabulka 13 A není doloženým maximem 7kW LG. Při převodu nepřebírat specifikaci kontaktů FTC7, objem expanze ani akustické maximum Mitsubishi jako vlastnost LG.


Interní seznam podkladů a internetových odkazů. Není součástí vydávané technické zprávy ani jejích příloh. Zachovává i dřívější podklady pro pozdější dohledání; jejich uvedení neznamená potvrzení aktuálního návrhu.

## Důvod změny tepelného čerpadla – 29. 11. 2026

Přechod z jednofázové LG THERMA V na třífázovou sestavu Mitsubishi Electric PUZ-SWM80YAA + ERSF-YM9E byl motivován zejména snahou vyhnout se vysokému odběru na jediné fázi při hlavním jističi 3×25 A. Jednofázový kompresor a původní jednofázový elektrický dohřev by omezovaly dostupnou rezervu dané fáze pro sporák a ostatní spotřebiče. Mitsubishi rozděluje příkon kompresoru i dohřevu mezi tři fáze. Cílem změny je příznivější rozložení proudů; nejde o tvrzení, že třífázové napájení samo snižuje spotřebu energie. Dohřev je omezen na 3 kW a proudové priority zůstávají potřebné, zejména kvůli samostatné jednofázové 2,5kW patroně TV. Zůstává požadavek na chladivový split, aby voda nebyla vedena venkem a nehrozilo její zamrznutí při výpadku elektřiny.

## VYT-01 – dosavadní podklady

- [AGC – hodnoty nízkoemisivních trojskel](<https://www.agc-yourglass.com/sites/default/files/2024-10/Pocket_Value_Coatings-10-2024_EN_FIN.pdf>)
- [WAREMA – účinek stínění a podmínky použití](<https://www.warema.com/en/external-venetian-blinds/external-venetian-blind-guide.html>)
- [Mitsubishi Electric – Databook, A-14, A-94, B-14, B-103 a nastavení SW2-3](<https://www.nukumi.cz/data/files/12/databook-pro-tepelna-cerpadla-vzduch-voda-ecodan-v6-0-1757075566.pdf?v=cf854bb1>)
- [Mitsubishi – montážní návod, kap. 4.6](<https://climatizzazione.mitsubishielectric.it/sites/default/files/2024-03/Installation%20Manual%20-%20PUZ-SHWM%20-%20PUZ-SWM.pdf>)
- [Caleffi – charakteristiky a seřízení](<https://www.caleffi.com/sites/default/files/media/external-file/01007_en.pdf>)
- [Regulus – PS50ZC](<https://www.regulus.cz/download/_/p.21717/tl_cz_technicky-list_ps-50-zc.21717.380947.20260713162236223000.pdf>)
- [ESBE – VZC/VZD](<https://esbe.eu/group/products/diverting-valves/vzc-vzd>)
- [IVAR – ventilové sady, zejména str. 2–5](<https://www.ivarcs.cz/www/storage/Folder_File/82001-84000/6992b5c5-1a6f-4872-8005-f4f477171877_file_csnavod-ivar-661-361-662-205-ventily.pdf>)
- [IVAR – regulace, zejména str. 57–62](<https://www.ivarcs.cz/storage/Folder_File/78001-80000/fc078428-b5f0-420e-8603-603d0b21f574_file_csnavod-instalace-regulace-fancoily-ivar-749-649-644-647-b3v-08-2024.pdf>)
- [IVAR – podstavce LC0605II](<https://www.ivarcs.cz/katalog/tepelna-technika/nosne-podstavce-p142556/>)
- [Dražice – TJ 6/4"](<https://www.dzd.cz/prislusenstvi/pro-ohrev-vody/elektricka-topna-jednotka-tj-6-4>)
- [BWP – kalkulátor, výrobce Mitsubishi Electric, model PUZ-SWM80YAA + ERSF-YM9E](<https://www.waermepumpe.de/werkzeuge/schallrechner/>)
- [Mitsubishi – odkaz na tento kalkulátor](<https://www.mitsubishi-les.com/de-de/wissen/waermepumpen-schallrechner-9280.html>)
- [NV č.272/2011 Sb., §12 a příloha 3](<https://www.zakonyprolidi.cz/cs/2011-272#p12>)
- [Internorm – výrobkový list KF 410, 08/2024, str. 3](<https://wohnvision.eu/wp-content/uploads/2024/10/KF-410_Kunststoff_home-pure_23-09-2024.pdf>)
- [Reynaers – SlimLine 38](<https://www.reynaersathome.cz/wp-content/uploads/2023/11/SlimLine-38_ENG.pdf>)
- [Saint-Gobain – Rw a korekce C/Ctr](<https://www.saint-gobain-glass.com/STADIP-SILENCE>)
- [NV č.272/2011 Sb., §11](<https://www.zakonyprolidi.cz/cs/2011-272#p11>)
- [MZ – větrání obytných místností a hluk, MZDR 31307/2021-1/OVZ](<https://hluk.nrl.cz/Content/files/Metodicke-navody/mn-k-vetrani-obytnych-mistnosti.pdf>)
- [IVAR – provedení a příslušenství řady SL DC](<https://www.ivarcs.cz/katalog/tepelna-technika/fancoil-ivar-sl-p142555/>)
- [Reverso BT – návod](<https://www.zymbo.eu/_files/ugd/660ecb_d6d39cb757d8438e97b718d7c6dbeb46.pdf>)
- [český dodavatel CTT](<https://www.cttcz.cz/reverso-bt-koupelna.html>)
- [IVAR – technický list SL DC, 03/2026, str. 2–3](<https://www.ivarcs.cz/storage/Folder_File/82001-84000/360054f7-d649-40dc-bfc5-9bfc64f13a35_file_cstl-ivar-sl-fancoil.pdf>)
- [Eurovent – referenční SL600](<https://www.eurovent-certification.com/en/catalog/program/certificate/participant/model/show/200275034>)
- [referenční SL1000](<https://www.eurovent-certification.com/en/catalog/program/certificate/participant/model/show/200275046>)
- [IVAR – instalační návod, odvod kondenzátu](<https://www.ivarcs.cz/storage/Folder_File/78001-80000/517b0f93-54f0-435a-9763-4f5305bea669_file_csnavod-instalace-fancoily-ivar-slc-rs-sls-nastenne.pdf>)
- [QUANTUM – výrobkový list řady Q7-WWM, včetně energetických štítků](<https://quantumas.cz/files/2024/06/quantum_produktove-listy_q7-wwm-2.pdf>)
- [Quantum – návod](<https://quantumas.cz/files/2024/06/quantum_manualy_q7-wwm-1.pdf>)
- [HAAS+SOHN – technický list PISA RLU, typ 291.12](<https://www.nejenkrby.cz/materialy/0429112710000_TD.pdf>)
- [Reflex – Refix DD 25, 7380400](<https://reflex-winkelmann.com/nl/producten/7380400>)

## D.1.2.1-VYT-02. Zjednodušený výpočet tepelné ztráty

- [ASHRAE – princip ustálené zimní bilance a nevytápěné sousední prostory](<https://handbook.ashrae.org/Handbooks/F21/SI/f21_ch17/F21_Ch17_si.aspx>)

## D.1.2.1-VYT-03. Technické ověření vytápění a přípravy TV

- [Hu.Ray – srovnávací Q7 WWM](<https://huray.hu/hu/termek/hmv-tarolo-hoszivattyukhoz-300-500-liter>)

## D.1.2.1-VYT-04. Orientační odhad letní chladicí zátěže

- [solar](<https://gml.noaa.gov/grad/solcalc/solareqns.PDF>)

## Citlivost skla a venkovního stínění

- [WAREMA – vztah gtot, g a činitele stínění](<https://architects.warema.com/en/services-tools/building-physics.html>)

## Doplnění kontroly Quantum a nízkých otáček – 29. 11. 2026

- Znovu ověřen aktuálně odkazovaný český produktový list a návod Q7-WWM: plocha 4,7 m² a rozměry potvrzeny, vodní objem spirály, tlaková křivka a nabíjecí charakteristika v podkladech nenalezeny. To neprokazuje jejich nedostupnost na dotaz technické podpoře.
- Hu.Ray používá stejné označení Q7 400 WWM. Web uvádí 25 l spirály, 302 mbar při 1,81 m³/h a 42 kW za uvedených zkušebních podmínek; starší/přiložený prospekt 1860 mbar při 5,6 m³/h a 130 kW při 80/60–45/10 °C. Kvadratický odhad pro 1,32 m³/h asi 16,1 /10,3 kPa. Jde o podpůrné údaje, ne doložení současného českého Quantum: web Hu.Ray uvádí 8 bar, český Quantum 10 bar; shoda provedení není potvrzena. V reportu zůstává přejímací obálka.
- Eurovent SL600 záznam 200275034 opět stažen: nízký regulační signál 3,3 V, Ph Low 1,20 kW, Ps Low 0,83 kW, Pc Low 1,15 kW, Lw Low 37 dB(A). INNOVA je referenční výrobek; toto není doložení identity každé dodávky IVAR. Ohřev 40/35/20 a chlazení 7/12/25 se odhadují poměrem LMTD.

## Doplněné podklady pro dohledání

- [Quantum – současná produktová stránka](<https://quantumas.cz/cs/ohrivac-vody-s-velkoplosnym-tepelnym-vymenikem>)
- [Hu.Ray – podrobný prospekt HRQ7WWM02](<https://huray.hu/ckfinder/userfiles/files/Huray%20T%C3%A1rol%C3%B3k/WWM/HRQ7WWM02.pdf>)

## Uzavření projektové specifikace Quantum – 29. 11. 2026

Oficiální zpráva nyní stanovuje funkční požadavky na dodávku a běžné přejímací zkoušky, bez otevřeného úkolu získat katalogové potvrzení. Výběr Quantum je ponechán. Nejde o nové potvrzení parametrů výrobcem: tlaková mez 20 kPa, UA nejméně 0,5 kW/K, spirála nejvýše 30 l a aktivní primár nejméně 34 l jsou smluvní projektové požadavky. Hu.Ray zůstává podpůrným podkladem. Hydraulická kontrola používá horní odpor 20 kPa a kontrola expanze nově přímo horní objem 30 l místo srovnávacích 25 l. Dodávka, která meze nesplní, neodpovídá specifikovanému návrhu; samotná úprava textu není důkazem, že každý kus Quantum limity splňuje.

Původní pracovní odůvodnění před úpravou formulace:

QUANTUM zveřejňuje 400 l a spirálu 4,7 m², ne však její vodní objem, tlakovou a nabíjecí charakteristiku. **Přejímací požadavky** jsou odpor spirály ≤20 kPa při 1320 l/h, její vodní objem ≤30 l, efektivní UA ≥0,5 kW/K v podmínkách kontroly VYT-03 a aktivní objem celé primární TV větve ≥34 l včetně hydroboxu a potrubí. Při 10m primární trase (přívod +zpátečka), světlosti 26 mm, přepínacím ventilu a rezervě pro armatury je mezní kontrolní odpor asi **38.7 kPa**. Tyto meze jsou zadáním dodávky, **nepotvrzují skutečné parametry Quantum**. Srovnávací Hu.Ray je podpůrným odhadem, nikoli průkazem dodávky. Před objednáním se doloží skutečné údaje; odchylka se přepočte. Pitná voda 400 l nenahrazuje aktivní objem primáru a buffer prostorové větve se do TV větve nezapočítává.

Topný/chladicí okruh využije vestavěnou **10l expanzní nádobu ERSF-YM9E**. Kontrolní objem přibližně 154,6 l včetně potrubních rezerv a srovnávací spirály TV se ověří podle skutečné dodávky. Při předtlaku 1 bar a nejvyšším pracovním přetlaku 2,5 bar je přijímaný objem asi 4,29 l. Odhad roztažnosti 2,3 % pro 10→70 °C a 0,5l rezervy potřebuje asi 4,06 l, tedy méně. Při přejímací horní mezi 30 l pro spirálu TV je součet s rezervou asi 159,6 l a požadavek asi 4,17 l, stále pod 4,29 l. Další topná expanze se nepřidává; skutečný předtlak, statická výška, vodní objem a maximální teploty se nastaví podle návodu. Výška uzavřené soustavy se nepřičítá k odporu oběhového čerpadla.

Delší kontrolní rozvody VYT-03 mají asi 56,7 l vody; s 51l bufferem, všemi šesti FCU a 5,1 l v hydroboxu jde o 119,6 l. Se srovnávacím 25l výměníkem TV a 10l rezervou je součet asi 154,6 l. Nejde o změřený stav, objem skutečného Quantum není potvrzen. Buffer při 5K hysterezi uchová 0,297 kWh, asi 18 minut proti přebytku 1 kW nebo 6 minut proti 3 kW; počet startů z toho určit nelze.

Před objednáním se doloží **skutečné parametry spirály Quantum** vůči přejímací obálce včetně provedení hygienického prohřátí. Tyto údaje Quantum veřejné podklady nedokládají a projekt je nevydává za ověřené. Maximum normálního provozu Mitsubishi 60 dB(A) je doloženo výrobcem deklarovanými údaji; individuální provozní křivky z něj nejsou odvozovány. Výkonové údaje objednaných FCU se doloží pro uvedené pracovní podmínky; výpočtová rezerva nenahrazuje přejímku dodávky. Odchylka od přejímacích mezí vyvolá přepočet dotčené části před realizací.

## Zjednodušení posouzení vlastního pokoje 0.03 – 29. 11. 2026

Zkrácen oficiální text, výpočet ponechán v heating_noise.py a cache/heating_noise.json. Rw +Ctr ≥40 dB se přímo neodečítá od vnějšího dB(A): laboratorní hodnota prvku není rozdílem hladin venek–vnitř celé fasády. Ten závisí také na spektru, ploše a osazení prvků, přenosových cestách a podmínkách přijímací místnosti. Výpočtově uvažovaný účinný útlum celé instalované fasády 25–30 dB je samostatným předpokladem, nikoli důsledkem samotného Rw +Ctr ≥40.

Při Lw 60 dB(A), nejbližší vzdálenosti 2,61018 m a přirážce 3 dB za odraz je venku 46,6848 dB(A), uvnitř podmíněně 16,6848–21,6848 dB(A). Opravena textová hodnota 43,7 dB(A), která nezahrnovala přirážku za odraz a nesouhlasila s tabulkou. Původní podrobný text před zkrácením:

#### 4.3.2. Vlastní pokoj 0.03 – zavřené akustické okno

Pro **všechna okna na uliční fasádě se předepisuje Rw + Ctr ≥ 40 dB za celé zavřené okno včetně rámu**, doložené pro objednané rozměry a způsob otevírání. Vyšší neprůzvučnost je přípustná. Pokoj 0.03 je větrán mechanickou soustavou s rekuperací; pro běžný provoz se předpokládá zavřené okno. Těsné osazení a řešení prostupů musí zachovat akustickou ochranu fasády. U dodávky se doloží úplný zápis Rw(C; Ctr); samotné Rw ≥ 40 dB ani stejná hodnota za samotné zasklení požadavek nenahrazují.

Ze současné geometrie je vzdálenost středu jednotky ke středu okna **3,63 m**, k nejbližší části výplně **2,61 m**. Při maximálním normálním Lw = 60 dB(A) a stejném modelu šíření vychází **43,7 dB(A)** u nejbližší části okna.

Účinný rozdíl venek–vnitř **25–30 dB** je samostatným citlivostním předpokladem přenosu celou fasádou, nikoli odpočtem Rw +Ctr či paušální montážní ztrátou. Předpokládá se, že neprůsvitné části, spáry a prostupy ochranu nesníží pod tento rozsah. Ctr představuje normalizované dopravní spektrum; nenahrazuje pásmové posouzení konkrétního TČ.

| Účinný rozdíl venek–vnitř | Příspěvek TČ uvnitř při maximu normálního provozu |
|---|---:|
| 25 dB | 21,7 dB(A) |
| 30 dB | 16,7 dB(A) |

**Podmíněný samostatný vzdušný příspěvek je asi 17–22 dB(A)**, pod nočním kritériem 30 dB(A) i 25 dB(A) při tónové korekci. Nejde o pásmový výpočet skutečné fasády ani součet s VZT, FCU a dopravou. NV č.272/2011 Sb. §11.

Okno v této koncepci není primárním větracím otvorem; potřebný čerstvý vzduch zajišťuje VZT při jeho zavření. Tento princip odpovídá vymezení významné části fasády v § 2 NV č. 272/2011 Sb. a postupu MZ pro obytné místnosti větrané jiným způsobem než exponovanými okny. Vnitřní akustická ochrana přitom musí zůstat zachována.

Při hypotetickém vnitřním hlukovém pozadí 30 dB(A) zvýší nejvyšší uvedený příspěvek TČ výslednou hladinu asi o **0,6 dB**. Skutečný hluk ulice zde není změřen, proto se jeho převaha nepoužívá jako důkaz splnění limitu. Přenos vibrací a hluku konstrukcemi se omezuje antivibračním uložením jednotky a pružným oddělením připojení; tato cesta není zahrnuta ve výše uvedeném vzdušném odhadu.

## Akustické veličiny při zjednodušení kapitoly 4.3.2

- [Saint-Gobain – laboratorní Rw a rozdíl hladin ve stavbě](<https://www.saint-gobain-glass.nl/en/documents/solution-guides/building-acoustics-principles-solutions-guide.pdf>)
- [FHWA – vliv ploch a pohltivosti místnosti na útlum fasády](<https://www.fhwa.dot.gov/ENVironment/noise/noise_barriers/abatement/insulation/high03.cfm>)

## Tepelný parametr vstupních dveří – 29. 11. 2026

Vstupní dveře z vytápěného prostoru do venkovního prostředí jsou zadány Ud ≤1,20 W/(m²·K) za celé dveře včetně rámu, stejně jako doporučená hodnota pro okna Uw. Dřívější Ud 1,50 byla konzervativní výpočtová hypotéza, nikoli doporučená hodnota normy; byla chybně přenesena do specifikace. ČSN 73 0540-2 rozlišuje pro dveře požadovanou 1,70 a doporučenou 1,20, pro svislá okna 1,50 a 1,20. Pro nevytápěný suterén nelze toto zadání automaticky ztotožnit s vytápěnou obálkou.

Plocha vnějších dveří vytápěné části v modelu 2,446875 m²; snížení Ud o 0,30 při ΔT 35 K snižuje bilanci o 25,692 W. Návrhově korigovaná ztráta při suterénu +5 °C je 4,508 kW, při 0 °C 4,607 kW a při −15 °C 4,902 kW. Volba zdroje a FCU zůstává. Letní hlavní odhad klesá o 5,14 W na 6,024 kW. Historické starší údaje v pracovních poznámkách zůstávají jako podklady předchozích variant.

## Doporučené hodnoty oken a vnějších dveří

- [Atelier DEK – Vybrané podklady pro projektování 2026, tabulka 3.8.4–1, strana 172](<https://atelier-dek.cz/file/vybrane-podklady-pro-projektovani-2026.pdf>)
- [ČKAIT – normové požadované a doporučené hodnoty, tabulka 3.12](<https://profesis.ckait.cz/dokumenty-ckait/tp-1-8-2/>)

## Referenční a maximální výkony Mitsubishi – 29. 11. 2026

Ověřeno v Mitsubishi Electric Ecodan Databook V6.0, A-14 (PDF strana 18) a A-94 (PDF strana 98). Pro PUZ-SWM80YAA: referenční A2/W35 8,00 kW, příkon 2,16 kW, COP 3,70, zkušební průtok 22,9 l/min; referenční A7/W35 6,00 kW, příkon 1,20 kW, COP 5,02, zkušební průtok 17,2 l/min. V podrobné výkonové tabulce jde o body řádku Part load 1. Maximální tabulka při W35: A2 9,3 kW /COP 3,38, A7 8,9 kW /COP 4,66. Rozdíl referenčních 8/6 kW tedy není rozdílem maximální dosažitelné kapacity. Ani skutečná maximální křivka není mezi +2 a +7 přesně monotónní; tabulka sama neudává konkrétní regulační nebo provozní omezení, které způsobuje tento menší pokles. Nelze tvrdit, že maximum při +7 je 6 kW nebo že jednotka při +7 nedokáže dodat 8 kW.

## D.1.2.1-VYT-02. Zjednodušený výpočet tepelné ztráty

- [LG – Engineering Product Data Book 2022, maximální výkony](<https://www.intechna.cz/fotky81432/katalog/LG-ThermaV-Split-5-9%20kW-2022.pdf>)

## B. Souhrnná technická zpráva

- [Schiedel – technický list ABSOLUT](<https://www.schiedel.com/downloads/cs-CZ/Projek%C4%8Dn%C3%AD%20podklady/2023-05-technicky-list-absolut-2019%20.pdf>)
- [montážní návod ABSOLUT, 09/2026](<https://www.schiedel.com/downloads/cs-CZ/Mont%C3%A1%C5%BEn%C3%AD%20n%C3%A1vody/montazni-navod-absolut-tisk-a3-2026.pdf>)

## D.1.2.1-VZT-01. Technická zpráva

- [Östberg – popis jednotky HERU 100 T EC-y2](<https://fsp.ostberg.com/products/4984/heru-100-t-ec/?lang=en>)
- [výrobkové materiálové prohlášení HERU 100–200 T EC-y2](<https://ivl-ebvd.azurewebsites.net/BMI/Document/Export/3657/0/Pdf/en-GB>)

## Revize střešní skladby – 9. 12. 2026

Zvoleny: SOLITEX MENTO 3000 0,45 mm, dřevěný záklop 24 mm, vata 200 +200 mm, INTELLO 0,25 mm, prázdná instalační mezera 30 mm, 3×10 mm Fermacell. Geometrie podpěr je snížena při zachování vnějšího střešního profilu; nejnižší podhled cca 1234 mm. Žádné automatické převzetí vlhkostních nebo požárních výsledků odlišné skladby.

- [SOLITEX MENTO 3000 – tloušťka 0,45 mm, sd 0,05 m](https://int.proclima.com/products/external-sealing/solitex-mento-3000/technical-specs)
- [INTELLO – tloušťka 0,25 mm, vlhkostně proměnný sd](https://www.proclima.com/products/internal-sealing/intello/technical-specs)
- [Fermacell – použití a požární vlastnosti systémů](https://www.fermacell.com/cz-cs/reseni/drevostavby)
