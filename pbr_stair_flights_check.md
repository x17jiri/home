# R15 – kontrola současných dřevěných schodišťových ramen

Interní výpočetní poznámka, **10. 12. 2026**. Stavebník zvolil smrk nebo jiné jehličnaté dřevo. Model, IFC a vydané výkresy nebyly touto kontrolou změněny.

## Výsledek

**Současné otevřené stupnice40 mm nelze potvrdit pro R15 při konzervativním požáru na všech přístupných stranách.** Nevyhovuje ohyb i při příznivém uvažování celé šířky nášlapu jako spolupracujícího průřezu a sníženého užitného zatížení. To není průkaz nesplnění při každém jiném legitimně stanoveném požárním scénáři. Při požáru jen zespodu bez působení na horní plochu vychází tento dílčí průřezový výpočet40mm stupnic příznivě; takové omezení nelze bez dalšího přiznat otevřenému schodišti.

Schodnice50×300 mm mají rezervu v samotném silnoosém ohybu a smyku, ale po redukci se zužují na15,5 mm. Bez mezilehlého bočního zajištění nevyhovuje konzervativní orientační kontrola klopení. Proto nelze automaticky prohlásit R15 schodnic jen z jejich ohybového průřezu.

## Vstupy a metoda

- Převzata aktuální geometrie čtyř vnitřních ramen spuštěním generátoru v paměti s vypnutým zápisem. Převzaté rozměry nejsou pouze předpoklad původního zadání. Venkovní schodiště se nehodnotí.
- Pro ilustraci a případný kladný výsledek požadováno alespoň pevnostně tříděné rostlé C22. Skutečný IFC materiál je pouze Wood, třída tam doložena není. Použito fm,k22 MPa, fv,k3,8 MPa, E0,05=6700 MPa, kfi1,25, γM,fi1,0; bez příznivých kh a systémových součinitelů. Stejná rychlost zuhelnatění je v tabulce EN1995-1-2 uvedena také pro buk; nejde o rychlost pro libovolné těžké listnaté dřevo.
- Metoda účinného zbytkového průřezu EN1995-1-2, tab.3.1 a čl.4.2.2: βn0,8 mm/min, t15 min, k0=15/20=0,75, d0=7 mm. Účinná ztráta na exponované straně **17,25 mm =12 mm zuhelnatění +5,25 mm vrstvy se zanedbanou pevností**. Neznamená to fyzické odhoření celé17,25mm tloušťky. Citlivost s plnými7 mm dává ztrátu19 mm a horší výsledek.
- Stupnice: exponováno nahoře, dole, přední a zadní hrana. Jejich vlákna musejí probíhat napříč šířkou ramene, rovnoběžně s rozpětím. Žádné ochranné obložení ani nátěr se nezapočítávají. U schodnic žádný kredit za pouhý dotyk se stěnou.
- Hlavní zatížení: qk4 kN/m² a samostatně Qk4 kN, požární kombinace G+0,3Q pro obytné použití. Jde o konzervativní kontrolní hodnoty z horního rozsahu kategorieA dle EN1991-1-1, nikoli nově potvrzenou volbu české národní přílohy. Samostatně vyzkoušeno qk3/Qk2 a nesnížené užitné zatížení. Ani při3/2 se současné40mm oboustranně exponované stupnice nepřibližují vyhovění.
- Stupnice má efektivní tloušťku **5,5 mm** a hloubku235,5 mm. Nosnost v ohybu MR,fi=fm,fi·b·h²/6. Kontrolují se rozpětí mezi vnitřními líci schodnic a konzervativně celá vnější šířka ramene. Nezapočítává se spojitost ani rozdělení na sousední stupně. Bodové břemeno je u stupnice uprostřed rozpětí; lokální otlačení, příčná distribuce na malém zatěžovacím půdorysu, uložení a spoje jsou samostatné.
- Schodnice: hloubka300 mm je v modelu SVISLÁ, nikoli kolmá k nakloněnému nosníku. V kontrole se převádí kosinem sklonu; u paty je navíc zahrnuto skutečné seříznutí ke spodní podlaze. Vlastní tíha vychází ze skutečného objemu IFC geometrie a5 kN/m³; navíc0,20 kN/m pro zábradlí a příslušenství. Rovnoměrné zatížení se dělí na dvě schodnice, bodové může celé působit vedle jedné schodnice. Kontrolují se momentové obálky pro polohu břemene podél ramene.
- Klopení: orientační EC5 kontrola obdélníku s fork uložením na koncích, účinná délka L+2h jako konzervativní horní zatěžovací úroveň. Porovnáno bez mezilehlých vazeb a s vazbou u každé stupnice. Druhá varianta je pouze podmíněná: samotné nevyhovující40mm stupnice a nezadané spoje nelze považovat za prokázané zajištění do15 minut. Zatím není uzavřena interakce se skutečnými osovými silami, podpory, seříznutí paty a spoje.

## Výsledky čtyř ramen

Hodnota využití≤1 vyhoví pouze uvedené dílčí kontrole; nevypovídá o celém schodišti. U stupnic je uvedeno rozpětí mezi vnitřními líci schodnic, tedy příznivější z kontrolovaných variant.

| Rameno | Vnější šířka [mm] | Volné rozpětí stupnice [mm] | Využití stupnice40 mm, všechny strany | Využití stupnice40 mm, horní plocha bez požáru | Schodnice, ohyb/smyk | Klopení bez mezilehlého zajištění |
|---|---:|---:|---:|---:|---:|---:|
| Suterén – spodní | 980 | 880 | 8.25 | 0.48 | 0.17 /0.31 | 1.56 |
| Suterén – horní | 980 | 880 | 8.25 | 0.48 | 0.21 /0.32 | 2.12 |
| Přízemí – spodní | 1150 | 1050 | 9.88 | 0.58 | 0.21 /0.31 | 2.16 |
| Přízemí – horní | 1000 | 900 | 8.44 | 0.49 | 0.21 /0.31 | 2.14 |

Nejširší rameno:40mm stupnice má MR,fi≈**0,0327 kNm**, zatímco bodové břemeno v požární kombinaci včetně vlastní tíhy žádá při volném rozpětí1050 mm asi**0,322 kNm**, přibližně9,9násobek. Při nižším Qk2 kN je využití stále přibližně5,05. Samotné rovnoměrné zatížení hlavního případu rovněž překračuje nosnost.

## Záložní průřez pro další krok

Pouhé zvětšení stupnic na **60 mm** (bez jeho zapracování do modelu) nechává účinných25,5 mm při stejném oboustranném působení. Ohybové využití je při volném rozpětí asi0,39–0,46; při konzervativním rozpětí přes celou šířku0,43–0,51. To je použitelný výchozí průřez, nikoli dokončené R15 schodiště. Schodnice, jejich boční zajištění a koncové spoje zůstávají samostatným návrhem. Lze také prověřit systémovou požární ochranu nebo odůvodnění jiného požárního scénáře. Úleva podle počtu osob se v tomto výpočtu neuplatňuje.

## Lehké varianty – předběžné porovnání 10. 12. 2026

Výpočet `.venv-pdf/bin/python pbr_stair_options.py` porovnává upravené průřezy v původním půdorysu. Nejde o zapracovanou změnu, konečnou volbu dřeva ani dokončený průkaz R15. Výsledek: `build/house2/stair_material_options.json`.

| Varianta | Hmotnost dvojice ramen podle podlaží, bez podesty [kg] | Nejvyšší využití stupnice / orientační klopení nezajištěné schodnice |
|---|---:|---:|
| C22: stupnice60, schodnice50×300 | 147–169 | 0,51 /2,24 – potřebuje další zajištění |
| C22: stupnice60, schodnice80×300 | 172–197 | 0,51 /0,10 |
| D30-level dub: stupnice40, schodnice50×300 | 162–185 | 1,39 /0,56 –40mm stupnice nestačí v hlavním případu |
| D30-level dub: stupnice50, schodnice50×300 | 184–211 | 0,45 /0,58 |
| Orientační ŽB: šikmá deska150 +plné stupně | 2322–2774 | Tato varianta není staticky ani požárně dimenzována |

Hmotnost zahrnuje pouze čtyři samostatně vypočtená ramena seskupená do dvojic, nikoli podesty, HEB, ochranu, zábradlí či povrchy. U betonu použita150mm tloušťka kolmo ke sklonu, plné trojúhelníkové stupně a2500 kg/m³; lehčí nebo tenčí betonová konstrukce by vyžadovala vlastní návrh. Vliv smykových otvorů, lokálních zubů, osových sil, podpor, skutečného zavětrování a spojů není tímto porovnáním uzavřen.

Pro dub použit příklad pevnostně tříděného rostlého dřeva min.D30, s konzervativními hodnotami fm,k30 MPa, fv,k3 MPa aE0,05=8 GPa (nepřisuzovat je libovolné truhlářské spárovce), charakteristická hustota nejméně450 kg/m³, váhový předpoklad7 kN/m³. βn0,55 mm/min pro odpovídající husté listnaté dřevo je převzato z tab.3.1 použité generace EN1995-1-2. **Buk je v této tabulce zařazen společně s jehličnatým dřevem, a nemá stejnou výhodu rychlosti zuhelnatění jako zde uvažovaný dub.** Počet/vlastnosti lepených spár a případné nastavování vyžadují odpovídající výrobkový doklad.

Prakticky zůstávají další možnosti: navržená systémová ochrana měkkého dřeva (včetně spodků stupnic, exponovaných hran a spojů; žádné automatické přiznání15 minut libovolné desce), anebo ocelové schodnice s vhodnými nášlapy. Ocel není automaticky R15: rozhodují teplota, štíhlost a zatížení, případně protipožární obklad/nátěr. Dřevěné nášlapy zůstávají vlastním požárním prvkem i na ocelovém rámu. Zvětšení schodnic z50 na80 mm zmenšuje mezi nimi prostor o60 mm a vyžaduje koordinaci použitelné šířky ramene a madel; nejde o bezkolizní záměnu v hotovém návrhu.

Zdroje: [JRC – workshop Eurocode5, tabulky rychlostí zuhelnatění](https://eurocodes.jrc.ec.europa.eu/sites/default/files/2022-06/08-FRANGI-EC-FireDesign-WS.pdf), [Promat – možnosti systémové ochrany oceli](https://www.promatpraha.cz/cad-detaily/ocelove-nosne-konstrukce/). Starší [tabulka vlastností D30, AHEC](https://www.ahec-europe.org/technical_guide/structural_applications/index.php/en/) slouží pouze jako konzervativní vlastnostní vstup této varianty, nikoli jako doklad konkrétní dodávky.

## Dva přímé nosníky pod stupnicemi – 10. 12. 2026

Další varianta ponechává oba nosníky pod stupnicemi v plném obdélníkovém průřezu, bez pilových zářezů a bez seříznutí nosné výšky u paty. Výška níže je měřena **kolmo ke sklonu nosníku**, na rozdíl od původní modelované schodnice. Vodorovné stupnice by ležely na samostatných sedlech; ta zatím nejsou navržena. Osy nosníků jsou 100 mm od obou konců stupnice: pro rameno 1150 mm vychází osové rozpětí 950 mm a oboustranný přesah 100 mm. Zatížení přesahu je zahrnuto včetně zesílení reakce do bližšího nosníku. Stupnice musí být přidržena i proti nadzvednutí na opačné podpoře.

| Cíl | Dvojice nosníků na rameno, šířka × výška | Stupnice, tloušťka | Nejvyšší požární využití nosníku / stupnice | Nejvyšší využití za běžné teploty, nosník / stupnice |
|---|---|---:|---:|---:|
| R15 | 2×100×200 mm | 60 mm | 0,118 / 0,425 | 0,408 / 0,658 |
| R30 | 2×120×200 mm | 90 mm | 0,205 / 0,408 | 0,343 / 0,294 |

Jde o praktické výchozí průřezy s rezervou, nikoli hledání nejmenšího možného průřezu. Předpokládá se rostlé jehličnaté dřevo nejméně C22, vlákna stupnic podél jejich rozpětí, nášlap 270 mm a současné délky ramen (šikmá délka nejvýše 2,285 m). U stupnic i nosníků se odečítají všechny čtyři strany; účinný úbytek je 17,25 mm po 15 minutách a 31 mm po 30 minutách. Stupnici 60 mm tedy zůstává účinných 25,5 mm pro R15, stupnici 90 mm účinných 28 mm pro R30. Žádné příznivé stínění horní plochy nebylo započteno.

Zatížení: samostatné qk=4 kN/m² a Qk=4 kN; požár G+0,3Q, normální mezní stav 1,35G+1,5Q. Vlastní tíha zahrnuje plné nezuhelnatělé nosníky, stupnice, orientační trojúhelníková sedla a přídavek 0,20 kN/m na celé rameno pro zábradlí/spoje. Nosníky jsou kontrolovány na ohyb, smyk a konzervativní součet využití při klopení a vzpěrném tlaku. Mezilehlé zavětrování se nezapočítává, na koncích je předpokládáno zajištění proti pootočení a bočnímu posunu. Orientační horní odhad průhybu včetně dotvarování vychází do 2,27 mm pro R15 variantu a do 1,96 mm pro R30 variantu, pod porovnávacím L/300. Nejde o výpočet vibrací schodiště.

**Výsledek dokládá použitelnost průřezů nosníků a stupnic v tomto schématu, nikoli hotovou klasifikaci celého schodiště.** Následuje návrh sedel, spojů a koncových podpor včetně zachování únosnosti za požáru. Při navrženém konzervativním zatížení je horní mez reakce na konci jednoho nosníku asi 7,44 kN za běžné teploty a 1,86 kN za požáru. Bez návrhu se nesmí předpokládat, že tuto funkci zajistí běžný exponovaný ocelový úhelník nebo několik vrutů. Nutná je i prostorová kontrola skutečného osazení nosníků pod stupnicemi a návaznosti na podesty, výšky stupňů a podchodné výšky. Model ani oficiální PBŘ touto variantou nejsou změněny.

Reprodukce bez IFC/exportů: `python pbr_stair_underbeams.py` → `build/house2/pbr_stair_underbeams.json`. Geometrie se načítá z předchozího výpočtu pouze při shodě SHA256 aktuálního `house2.py`. `python -m unittest test_pbr_stair_underbeams` ověřuje ruční příklady prostého nosníku a konzoly, zánik příliš tenké stupnice při R30, ruční R30 únosnost a všechny čtyři geometrie za požáru i za běžné teploty.

## Zapracovaná geometrická varianta – 10. 12. 2026

Na následný pokyn stavebníka jsou všechna čtyři ramena v modelu převedena na **dva nosníky120×200 mm pod plnošířkovými stupnicemi60 mm**, s osami100 mm od krajů. Dřívější texty „není v modelu“ výše popisují historii jednotlivých zkoušek. `INTERNAL_STAIR_TIMBER_SPEC` v `house2.py` nyní určuje společnou geometrii. Nosníky mají200 mm kolmo ke sklonu, rovnou horní hranu pod zadními spodními hranami stupnic, samostatná trojúhelníková sedla a paty geometricky seříznuté na podlahu. **Patní řezy, sedla a koncové spoje zůstávají mimo předchozí průřezový výpočet plných nosníků; jejich požární návrh není uzavřen.** Historický skript pro boční schodnice nyní tuto novou geometrii odmítne místo výpočtu nesprávného průřezu.

Kontrola `stair_headroom.py` protíná svislé paprsky ze spojité výstupní čáry s reálnými trojúhelníky IFC schodů, desek, nosníků a obkladů, včetně nosníků nad okraji ramene. Nezapočítává zábradlí/stěny jako překážky v profilu; nejde o posouzení všech ostatních požadavků na schodiště. Výsledky `build/house2/stair_headroom.json`:

| Suterénní rameno / podesta | Minimum svisle pod nosníky [mm] | Minimum ve středu ramene [mm] |
|---|---:|---:|
| Spodní rameno | 2379 | 2620 |
| Horní rameno | 2450 | 2691 |
| Střední podesta pod chráněným HEB | 2545 | 2545 |

Zachována výška podlah, podest i horních ploch stupňů. Pro vizuální kontrolu regenerován jen řezCC a IFC model. Ostatní výkresy se změní při své další regeneraci. Šest cílených testů geometrie schodů a devět kontrol aritmetiky/paprsků vyhovělo; samostatný již existující test očekávaného konzolového výpisu šířky schodu má nesoulad s původním výpisem funkce (nejde o změnu geometrie v této revizi).

### Následná kontrola výškového profilu podle podkladů k ČSN73 4130

**POZOR – níže uvedené dřívější minimum2077mm ve středu spodního ramene a1981mm pod jeho okrajovým nosníkem bylo nahrazeno opravou filtru překážek; viz následující odstavec „Oprava kontroly“. Tyto historické hodnoty nepoužívat jako celková minima.**

Svislá výška vyhovuje2100mm podle čl.6.7.4 citovaného v [ČKAIT TS01](https://profesis.ckait.cz/dokumenty-ckait/ts-01/). Doplňková kontrola kolmo ke sklonu se počítá přímo paprsky po otočení IFC geometrie do soustavy s osouZ kolmou k výstupní čáře, nikoli jen vynásobením svislé výšky kosinem. Sklon suterénních ramen33,641° dává podle vztahu H2=750+1500cosα přibližně1999mm. [Výukový podklad ČVUT, str.16](https://kps.fsv.cvut.cz/upload/files/ps01-14-schodit1.pdf) uvádí tento vztah i absolutní minimum1950mm; absolutní mez se nezaměňuje za automatické nahrazení vyššího výsledku vzorce. Úplné aktuální znění normy není tímto veřejným podkladem nahrazeno.

Přímá geometrická kontrola dává kolmo **1981mm nad spodním ramenem pod okrajovým nosníkem**; ve středu spodního ramene2077mm. Nad horním ramenem je rozhodující **spodní obklad zahradního HEB podesty, přibližně1987mm**, i ve středu ramene. Vše je nad1950mm, ale přísné porovnání se vztahem1999mm má nedostatek přibližně18/12mm. Proto nelze předchozí vyhovující svislé výšky označit za dokončený průkaz celého průchodného profilu. Pro další návrh získat raději30–50mm rezervy v kolmém směru; prověřit menší výšku nosníků ramen a posun zahradního HEB podesty k ulici. V této kontrole nebyla další geometrie změněna ani regenerovány výkresy.

**Virtuální posun zahradního HEB podesty k ulici o100mm:** přímý přepočet IFC trojúhelníků nosníku a všech jeho obkladů dává nad horním suterénním ramenem minimum2039mm přes šířku (nově rozhoduje dřevěný nosník ramene) a2043mm ve středu (HEB). Posun50mm zvyšuje vzdálenost samotného HEB přibližně na2015mm, posun100mm na2043mm; přírůstek je přibližně posun×sin33,641°. Rozteč podpor podesty se změní z840 na740mm,200mm uložení v obou stěnách zůstává stejné. Hrana podesty bude100mm za chráněným obrysem nosníku, tedy115mm za ocelovou pásnicí; zachovat to v návrhu podesty a spojů. Nosník zůstává pod podestou bez kolize s druhým HEB. Spodní suterénní rameno má nadále1981mm pod dřevěnými nosníky a potřebuje samostatnou úpravu. Zkouška `calculate(landing_girder_streetward_shift=.10)` v `stair_headroom.py` překládá pouze kopie trojúhelníků, nikoli model; posun zatím není zapracován do IFC/výkresů.

### Oprava kontroly – stropní HEB mimo půdorys ramene

Při ověření číslování stupňů byl nalezen chybný filtr: pro kolmou kontrolu byly ponechány jen překážky, jejichž půdorys protíná půdorys ramen. Šikmý paprsek však dosáhne i za jeho okraj. HEB180 stropu S.05 začínáY3,24, zatímco ramena končí nejvýšeY3,21; starý filtr tento nosník a část MIAKO vyřadil. Filtr nyní zahrnuje dosah šikmých paprsků poY a regresní test ověřuje zachování tohoto konkrétního HEB.

Po opravě je minimum nad spodním suterénním ramenem ve středu i přes šířku přibližně**1916mm ve vzorkovaném IFC výpočtu**. Nezávislá projekce spodní uliční hrany HEB, Y3,24/Z−0,195, na výstupní čáru dává**1914,8mm**, tedy prakticky**1915mm**. Kolmý průmět na výstupní čáru je přibližněY2,1792/Z−1,7891, kolem čtvrtého stupně odspodu. Předchozí celkové minimum2077mm a závěr, že stačí upravit šikmé nosníky, jsou nesprávné. Tento HEB patří do stropu S.05; není to HEB pod horní mezipodestou, který byl zkoušen posunout k ulici. Nad horním ramenem zůstává minimum1987mm pod HEB podesty. Svislé výšky se opravou nemění.

Ve středu druhého stupně odspodu (měřeno na hraně/nosingu X7,98/Y2,67/Z−2,1157) vychází kolmo2541mm. Nášlapné plochy jsou vodorovné; normová kontrola pracuje se spojnicí hran stupňů, nikoli libovolným místem nášlapu. Nutno vyřešit stropní HEB/otvor nad spodním ramenem i HEB podesty nad horním ramenem. Žádné takové geometrické změny nebyly při opravě provedeny; aktualizován výpočet a TODO.

### Varianta pro stropní HEB – zvednutí do podlahové skladby, pouze virtuálně

Podlaha1.NP má220mm nad horním lícem stropu (150mm izolace +70mm potěr/povrch). Současný horní líc HEB jeZ−0,015, dolní−0,195. Virtuální zvednutí HEB180 včetně betonové výplně o150mm dává horní líc+0,135 a dolní−0,045; nad ocelí zůstává85mm k dokončené podlaze+0,220. Je to geometricky použitelná možnost bez změny výšky podlah a profilu HEB, ale vyžaduje vyšší koncová uložení a místní úpravu podlahové izolace; původní plnou150mm izolaci nelze nad ocelí zachovat.

Přírůstek kolmé vzdálenosti je150cos33,641°≈124,9mm. Projekce kritického rohu vychází2039,7mm; kontrola všech dosahovaných IFC dílců dává ve středu spodního ramene2040,5mm (odchylka vzorkování). MIAKO ani spodní líc podlahové skladby se přitom nestávají nižší překážkou. Přes šířku stále rozhodují původní šikmé dřevěné nosníky s1981mm; nad horním ramenem zůstává HEB podesty1987mm. Tyto dvě úpravy jsou samostatné. Zvednutí stropního HEB je jen zkouška kopie trojúhelníků `calculate(ceiling_heb_upward_shift=.15)`, není zapracováno do modelu/výkresuCC ani jeho kóty1915mm. Podélný posun stropního HEB k zahradě by pro podobný zisk vyžadoval přibližně200–250mm a zasáhl by do koncového MIAKO pole, proto je zvednutí vhodnější první varianta k rozpracování.

### Alternativa stavebníka – dolní schody s kosými stupni na podlaze

Stavebník odmítl těsnou koordinaci výšky/posunu stropního HEB a navrhl ponechat levou polovinu suterénní podesty, pravou nahradit zakřivenými dolními schody. Upřesnil, že stupně mohou pokračovat i do původního pravého ramene. Provedeny pouze geometrické zkoušky, nikoli změna modelu/PBŘ.

`basement_winder_option.py` zkouší vyvážené kosé stupně s plynule zakřivenou výstupní čarou. Zachovává7 výšek po179,667mm (6 nášlapů a výstup na ponechanou podestu), 270mm tětivové šířky na výstupní čáře a150mm na úzkých koncích; levá podesta má1100×1050mm. Schody zabírají pravou polovinu od uliční stěnyY0,27 doY2,22 místo původního dolního ramene začínajícího ažY2,94. Ponechané horní rameno se nemění. Zkouška s45° obloukem výstupní čáry navazuje na původní příchozí osuX téměř bez stranového posunu; konečné otočení směru se dokončí na rovné levé podestě. Nejde o sedm radiálních výsečí s nulovými špičkami ani o úplné90° otočení výstupní čáry uvnitř čtverce.

Přímé paprsky do skutečných IFC konstrukcí, tentokrát včetně stěn a s různým směrem kolmice podél křivky, dávají pro45° variantu svisle nejméně2754,8mm pod horní podestou a kolmo2366,9mm u stropního HEB S.05. Kontrola je zatím jen na výstupní čáře, nikoli hotový průkaz celého průchodného profilu, zábradlí či konstrukce. Pro30° variantu vychází minimum kolmo2317,6mm. Úplná data a schémata: `build/house2/basement_winder_option.json`, `basement_winder_option_45.svg/.pdf/.png`. Vzájemné nepřekrývání stupňů, ponechání levé podesty, průchod výstupní čáry všemi hranami a270mm tětivy jsou ověřeny dvěma testy v `test_basement_winder_option.py` včetně nezávislého testu šikmého paprsku proti stěně.

Nezměněné horní suterénní rameno má stále1987mm pod HEB horní podesty; to je samostatný bod k řešení. Podlahové uložení nové schodišťové skříně musí zohlednit80mm PIR a20mm suchou sádrovláknitou podlahu v S.05: nejde o odkrytou železobetonovou desku, zatížení nelze bez detailu připsat libovolným bodovým nožkám. Výkres45° varianty je k diskusi, ne součást vydávané dokumentace.

Navrhovaný celoplošný požární obklad je vhodná návrhová cesta pro uzavřenou nosnou skříň. Stručný požadavek do PBŘ může znít: „Nosná konstrukce schodiště bude z požárně namáhaných stran chráněna souvislým systémovým obkladem pro dosažení nejméně R15, včetně spojů a podpor.“ Toto je požadavek, nikoli doložení hotové skladby. Pro definitivní řešení určit materiál a tloušťku/počet vrstev, návaznost na stupnice, spáry a upevnění; samotné označení „protipožární desky“ požární odolnost neprokazuje. Podklad: [Promat – ochrana dřevěných prvků](https://www.promatpraha.cz/wp-content/uploads/2018/07/6371.pdf); jeho tabulku jednotlivě obložených prvků automaticky nepřenášet na celou dutou schodišťovou skříň.

## Reprodukce a zdroje

- `.venv-pdf/bin/python pbr_stair_flights.py` → `build/house2/pbr_stair_flights.json`.
- `.venv-pdf/bin/python -m unittest test_pbr_stair_flights` ověřuje nezávislé ruční příklady, převod průřezu šikmé schodnice a citlivost na expozici/tloušťku.
- [EN1995-1-2, veřejná kopie, tab.3.1, čl.2.3/4.2.2/4.3.2](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1995.1.2.2004.pdf). Použití dosavadní generace odpovídá metodě použitých pracovních podkladů; aktuální národní návaznosti se ověří v konečném návrhu.
- [EN1995-1-1, čl.6.3.3, klopení](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1995.1.1.2004.pdf).
- [EN1991-1-1, tab.6.2, samostatné rovnoměrné a bodové zatížení](https://www.shining-solutions.com/wp-content/uploads/2024/10/BS-EN-1991-1-1-2002-Action-on-structure-1.pdf).
- [ČKAIT, česká národní příloha – schodiště3 kN/m²](https://www.ckait.cz/content/csn-en-1991-1-1).
