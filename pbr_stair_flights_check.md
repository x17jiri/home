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

### Zapracovaná varianta – 10. 12. 2026

Tato revize nahrazuje výše popsané přímé spodní suterénní rameno a dřevěné šikmé nosníky. Studie45° je zapracována do IFC: šest60mm kosých stupnic, sedmá výška na ponechanou levou podestu1100×1050mm,270mm tětivy a150mm úzké konce. Nová skříň má roznášecí základ18mm, dřevěné rámy a souvislý PROMATECT-H15mm na bocích, podstupnicích, pod stupnicemi a zespodu. Jde o geometrický návrh s požadavkemR15; tabulka jednotlivě chráněných prvků neklasifikuje automaticky celou skříň. Zatížení přes PIR80mm/suchou podlahu20mm a spoje jsou součástíK2/D.2.

Zbývající tři přímá ramena mají dvojiceIPE120S235 (osy100mm od kraje),60mm dřevěné stupnice, příčnéRHS50×50×5 u každého stupně a chráněná sedla. ČtyřstrannýPROMATECT-20015mm a5mm mezera dávají obálku160×104mm. IPE120: h120,b64,tw4,4,tf6,3,r7mm,A13,2cm²; obálkovýAp/V s mezerou přibližně310m⁻¹. Pro tento rozsah poskytuje systém245 R30 při450°C s15mm. Nejde o průkaz spojů, uložení či celé schodišťové sestavy.

ZahradníHEB180 pod horní podestou se posunul100mm k ulici (osaY1,085m místo1,185m); výška a200mm uložení se nemění. StropníHEB180S.05 zůstává na původním místě. Přímé paprsky proti novým IFC tělesům včetně oceli, obkladů, příčných vazeb a podlahových skříní dávají:

| Místo | Svisle | Kolmo k výstupní čáře |
|---|---:|---:|
| Dolní kosé stupně, výstupní čára |2755mm|2367mm|
| Horní suterénní rameno, vzorkovaná šířka |2482mm|2043mm|
| Horní suterénní rameno, přesná projekce rohuHEB |—|2041,1mm|
| Ponechaná podesta pod chráněnýmHEB |2545mm|—|

Vzorek po délce má rozteč přibližně3,2mm, proto je přesná projekce rohu o1,6mm nižší. VCC je nově kóta2041mm pro horní suterénní rameno; původní1915mm již nepatří nové geometrii. Srovnávací vztah750+1500cosα dává1999mm. U kosých stupňů je zatím prověřena výstupní čára, nikoli celý profil včetně zábradlí. Paprsky pro tento přepočet zahrnují stropní, schodišťová a ochranná tělesa, ne svislé stěny. Historická studie45° zahrnovala na výstupní čáře také stěny a vyšla stejně2367/2755mm.

Aktuální geometrie: `stair_components.py`, `house2.py`. Kontrola: `.venv-pdf/bin/python stair_headroom.py` → `build/house2/stair_headroom.json`. Starší skripty `pbr_stair_flights.py` a `pbr_stair_underbeams.py` popisují dřevěné varianty, nejsou výpočtem nových ocelových schodnic.

Zdroje pro novou variantu: [Promat245](https://www.promatpraha.cz/wp-content/uploads/dokumenty/Katalogovy_list_245.pdf), [Promat–dřevěné prvky](https://www.promatpraha.cz/wp-content/uploads/2018/07/6371.pdf), [ArcelorMittal–IPE](https://orangebook.arcelormittal.com/node/232).

### Oprava polohy výstupní čáry – zaoblený vnější okraj

Předchozí45° výstupní čára byla volena volně; stejných270mm na ní neprokazovalo její správnou polohu vůči vnějšímu okraji. Od vnějších zdí měla místy495–772mm. Tato varianta je nahrazena čtvrtkruhovým vnějším okrajem a vnějším zábradlím, které stavebník odsouhlasil. Levá podesta1100×1050mm a7+8 výšek se nemění.

Vnější poloměr dřevěných stupnic je1050mm, středX7,42/Y1,32m. Osa vnějšího zábradlí je30mm od kraje, jeho sloupky mají60mm; pro polohu čáry se používá vnitřní líc, nikoli osa zábradlí či vnější hrana dřeva. Minimální navržená průchodná šířka je980mm (v přímé části1100mm minus dvě60mm zóny zábradlí). Výstupní čára je327mm od vnitřního líce vnějšího zábradlí, tedy v1/3 této průchodné šířky; poloměr oblouku čáry663,33mm. V oblouku je přibližně387mm od dřevěného vnějšího okraje. Modelová aproximace zábradlí po5° se od ideálního odsazení liší nejvýše1,1mm.

Čára je určena jako první. Poté se po ní odzadu hledají průsečíky sousedních hran s přesnou270mm tětivou; nevyužívají se pouze270mm délky oblouků. Vyvážené přímé hrany dále zachovávají150mm na vnitřních koncích, šest stupnic se nepřekrývá a zaoblený vnější roh zůstává mimo nášlapy. Vnější madlo má vodorovné prodloužení150mm na obou koncích; prodloužení u nástupu je podepřeno na podlaze, nikoli ve výšce první stupnice.

Podklady k umístění a měření čáry: [ČVUT, str.13](https://kps.fsv.cvut.cz/upload/files/ps01-14-schodit1.pdf), [geometrická přesnost schodišť – měření tětiv](https://imaterialy.cz/rubriky/clanky/geometricka-presnost-schodist_42571-html/). Stručné internetové přehledy zaměňují některé varianty300/400mm a1/3 šířky; zde je výslovně použita1/3 navržené průchodné šířky.

Kontrola výstupní čáry dává svisle2755mm. U zakřiveného ramene se doplňková kolmá kontrola nyní počítá v rozvinutém svislém řezu sledujícím půdorysnou čáru: přibližně2516mm. Původní přímý3D paprsek kolmý k místní tečně opouští zakřivený průchod a zasahuje obvodový věnec uvnitř boční zdi; jeho1513mm je ponecháno vJSON jako diagnostika, nikoli označeno za kolmou výšku nad zakřiveným průchodem. Metoda rozvinutého řezu je doplňková geometrická kontrola, nikoli autorizované ověření úplného normového průchodného profilu. Horní přímé suterénní rameno a jeho kóta2041mm se nemění. Dřívější2367mm patří nahrazené45° čáře.

Regresní testy kontrolují umístění čáry vůči vnějšímu zábradlí, všech šest270mm tětiv,150mm úzké konce, nepřekrývání stupnic, ponechání levé podesty a nepronikání mimo místnost. Skutečné IFC podpory, ochranné desky a zábradlí jsou zahrnuty v modelových testech. Statické a požární návaznostiK2 se touto geometrickou opravou neuzavírají.

### Studie předotočené podesty – dva horní nášlapy, 10. 12. 2026

Stavebník upozornil na špičaté horní stupnice. Dosavadní150mm kontrolovalo vzdálenosti podél přímé vnitřní hranyX7,37m; nejkratší vzdálenosti konečných úseček sousedních nosů jsou postupně134/124/114/101/80/49mm. Jde o odlišné geometrické veličiny. Předchozí kontrola150mm nedokládala stejnou minimální šířku napříč ostrou špičkou. Ve veřejných podkladech je uváděno130mm v nejužším místě ([VUT, stupně](https://www.fce.vutbr.cz/PST/kacalek.p/BH003/prednaska/03%20uvod_schodiste_rozdeleni.pdf)); studie volí konzervativnější geometrický požadavek150mm jako nejkratší vzdálenost mezi samotnými nosy, bez tvrzení, že jde o samostatný normový průkaz.

`rounded_winder_layout(v, landing_steps=2, minimum_nose_distance=.15)` rozšíří vodorovnou podestu přes půdorysy dvou původních horních stupnic. Horní výška podesty, levá obdélníková část a horní přímé rameno se nemění. Dole přibudou dva nášlapy, takže rameno stále obsahuje šest nášlapů a sedm výšek po179,667mm. Po přestavení hran zůstávají všechny tětivy270mm, odsazení výstupní čáry327mm a průchodný pás980mm. Místo stejného150mm dělení vnitřní hrany se její uzly hledají tak, aby všech šest skutečných nejkratších mezer nosů bylo150mm; rozteče po vnitřní hraně vycházejí179/190/200/210/219/238mm.

| Veličina | Dosavadní model | Varianta dvou nášlapů |
|---|---:|---:|
| Plocha vodorovné podesty |1,155m²|1,666m²|
| Nejmenší geometrická vzdálenost nosů |49mm|150mm|
| Nástup výstupní čáryY |1,855m|2,395m|
| NejvětšíY stupnic |2,220m|2,856m|
| Svislá výška na výstupní čáře |2755mm|2672mm|
| Doplňková kolmá kontrola v rozvinutém řezu |2516mm|2218mm|
| Svislá výška ve vzorkovaných vnitřcích podesty |2545mm|2399mm|

Podesta přebírá přesně půdorysy původních dvou horních stupnic, včetně původních bodů aproximovaného oblouku. V ploše se nepřekrývá se šesti přebalancovanými stupnicemi. Chodící čára a nové celé plochy jsou porovnány se stávajícími nadzemními IFC konstrukcemi; původní spodní rameno a jeho podesty/podpory jsou z překážek vyjmuty. Doplněné vzorkování vnitřků ploch má25mm rastr a60mm odstup od jejich krajů; nenahrazuje průkaz úplného normového průchodného profilu, zábradlí, spojů neboR15. Svislé minimum ve vzorkovaných vnitřcích stupnic vychází2387mm. Horní přímé rameno a jeho2041mm podHEB se nemění.

**Studie není zapracována do oficiálního modelu ani zpráv.** Je připravena k přenesení: polygonální plocha vyšší podesty, její nosná skříň, vnitřní L zábradlí mezi rameny a navazující anotace se musí upravit společně. Výpočet a porovnání: `.venv-pdf/bin/python basement_landing_option.py` → `build/house2/basement_landing_option.json/.svg/.pdf/.png`. Sedm cílených testů pokrývá tětivy, nejkratší mezery, nezměněné výšky, zahrnutí obou horních půdorysů do podesty, odsazení od zábradlí a nepřekrývání.

### Vnitřní kout předotočené podesty – půdorysná studie

Stavebník upozornil na koutX7,37/Y1,32m mezi levou původní podestou a jejím pravým rozšířením. Jeho námitku150mm mezery mezi nosy neřeší: ty posuzují jednotlivé stupnice, ne pohodlný obrat a navázání zábradlí. Ilustrační krátká trasa, která u vnitřního okraje hned odbočí vlevo, má k ose ostrého L zábradlí jen118mm; nelze z ní odvozovat pohodlné míjení rohu.

V půdorysu je mezi koncem horního rameneX7,25m a dělicí hranouX7,37m mezera120mm. Ověřeno doplnění plochy podesty v tomto koutě se zaoblenímR100mm, při20mm odstupu od půdorysu horního ramene. Nejde o přesun nebo oříznutí horních stupňů ani o změnu vnějšího oblouku. Přidaná plocha je jen0,00215m². Osa navrženého madla30mm uvnitř okraje má v obloukuR130mm. Detail spoje a výškového napojení do stoupajícího madla horního ramene zatím není navržen.

Jako ilustrace je zobrazen600mm široký půdorysný koridor: nejprve se pokračuje na rovnou část podesty a pak se obrací vlevo. Jeho střed vede po půlelipse meziX7,74m aX6,76m, s krajnímiY1,00m a spodnímY0,70m. Koridor zůstává v půdorysu podesty a navazujících stupnic; odstup jeho obalu od30mm poloviny průřezu navrženého vnitřního zábradlí je přibližně171mm. Část obalu u konců je nad navazujícími stupnicemi, nikoli výhradně nad rovnou podestou.600mm je ilustrační šířka, nikoli doklad minimální normové průchodné šířky, úplný lidský pohybový model nebo průkaz všech tras těsně u vnitřního okraje. Zde se nedělala nová výšková ani požární kontrola drobného doplnění.

Studie podporuje zaoblení či sražení návratu zábradlí a využití rovné části pro otočení. **Neuzavírá celý přechod a není zapracována do oficiální dokumentace.** Před přijetím varianty řešit vnitřní madlo, návaznost na první horní stupeň a souvislý průchodný profil, ne pouze jednu ideální čáru. Výstupy: `build/house2/basement_landing_corner_option.pdf/.svg/.png/.json`; generuje `basement_landing_option.py`. Regresní test kontroluje přidanou plochu,20mm odstup, nezúžení původní podesty a umístění ilustračního koridoru.

### Pokus se třemi soustřednými elipsami – 10. 12. 2026

Na návrh stavebníka připraven samostatný parametrický půdorysný experiment `basement_ellipse_study.py`. Z celkových220cm poX je levému hornímu rameni ponecháno100cm a pravé polovině elipsy120cm. Vnější poloosy jsou120cm a150cm (druhá je ladicí), hlavní elipsa má obě poloosy o33cm menší a vnitřní o100cm menší. Jde přesně o odečítání poloos, nikoli náhradu za geometricky rovnoběžné křivky.

Ponecháno šest nášlapů a sedm výšek jako pracovní předpoklad. Poslední hlavní i vnitřní bod je ukotven na90° kvůli přímému napojení do levé podesty. Hlavní body se hledají odzadu tak, aby všech šest tětiv bylo290mm. Vnitřní polární úhly se volí optimalizací součtu čtverců odchylek od hlavních úhlů, při minimálních vnitřních rozměrech a zachování pořadí hran. Použity skutečné směrové úhly od společného středu, nikoli excentrický parametr elipsy; jejich číselné odchylky se liší. Tři deterministické startySLSQP snižují závislost na počátečním bodu, nejde o důkaz globálního minima.

Každý přímý nos vede z bodu na vnitřní elipse přes odpovídající hlavní bod až k průsečíku s vnější elipsou. Při korekci vnitřního úhlu se proto vnější průsečík přepočítá; hrany se nelámou v hlavním bodě. Použité vnitřní i vnější oblouky jsou souvislé, stupnice se plošně nepřekrývají a jejich půdorys zůstává meziX1,0 a2,2m v lokální soustavě. Šedé horní rameno a podesta jsou v grafu schematické, nejsou převzatým realizačním řešením.

Ověřeny dva rozdílné požadavky:

- **Varianta podle vnitřních tětiv:** při vnějšímr2=150cm mají všechny tětivy na vnitřní elipse nejméně130mm a hlavní tětivy290mm. Nejkratší vzdálenost samotných přímých nosů je přesto jen104,6mm. Rozlišení obou měr je stejné jako při předchozí kontrole špičatých stupnic.
- **Konzervativní varianta podle nejkratších vzdáleností nosů:** všech šest nejkratších mezer má nejméně130mm. Vyžaduje větší úhlovou korekci, zejména u nástupních stupňů; nelze zůstat jen u čtvrtiny vnitřní elipsy. Záporný úhel označuje protažení vnitřního vstupu k zahradě za úroveň středu elipsy.

| Vnějšír2 | Největší korekce skutečného vnitřního úhlu | Vnitřní počáteční úhel | Nejmenší mezera nosů | Nejkratší rozestup použitých elips | Poloměr křivosti vnitřního oblouku u podesty |
|---|---:|---:|---:|---:|---:|
|150cm|72,8°|−81,7°|130mm|976mm|80mm|
|165cm|57,9°|−58,4°|130mm|957mm|62mm|
|180cm|47,1°|−39,1°|130mm|938mm|50mm|

Vnitřní čtvrtina původní elipsy20×50cm má délku jen575mm, zatímco šest130mm tětiv vyžaduje nejméně780mm délky křivky. Proto původní radiální rozdělení čtvrtiny s těmito počty nemůže být bez korekce dostačující. Delšír2 dává vnitřní křivce větší délku a menší požadovanou korekci v nalezené variantě, ale současně zužuje normálovou vzdálenost mezi elipsami a zmenšuje poloměr křivosti vnitřního konce. Hlavní křivka je od vnější ve skutečné nejkratší vzdálenosti přibližně327–330mm /325–330mm /321–330mm pro uvedené varianty, nikoli všude přesně330mm.

Vnitřní elipsa se na konci dotýká vodorovné hrany podesty tečně: nevzniká původní ostrý L kout. To samo ale neověřuje průchod osoby těsně u vnitřního madla. Všechny výsledky jsou **geometrická studie**, bez odečtů pro zábradlí, bez kontroly výšek, napojení do skutečného horního ramene, požární ochrany a statiky. V oficiálním modelu ani výkresech nebyla tato varianta použita.

Výstupy: `build/house2/basement_ellipse_study.pdf` (porovnání definic130mm a laděnír2), `.svg`, `.png`, `_radius_sweep.svg/.png`, `.json` a tabulka úhlů a šířek `.csv`. Reprodukce: `.venv-pdf/bin/python basement_ellipse_study.py --r2 1.5 --compare-r2 1.65 1.8 --going .29`. Cílené testy: `.venv-pdf/bin/python -m unittest test_basement_ellipse_study` ověřují příslušnost bodů k elipsám, přímé hrany přes hlavní body, stejné290mm tětivy, rozlišení vnitřní tětivy a mezery nosů, nekolizní půdorysy a vliv laděnír2.

### Zkrácení nosů eliptických stupnic na1000mm z vnitřní strany

Na další návrh stavebníka připraven `basement_ellipse_clipping_study.py`. Vnější konce a hlavní výstupní čára zůstávají na místě; příliš dlouhé nosy se od vnitřního konce zkrátí na1000mm. Kratší nos by se touto operací neprodlužoval. Každá stupnice se protne s vnější polorovinou vymezenou novými vnitřními konci sousedních nosů. Jde výhradně o odebírání materiálu: průnik ponechá i části původního vnitřního oblouku tam, kde by pouhé spojení konců přímou tětivou přidalo plochu do původního otvoru.

Množiny bodů na jednotlivých nosech se při zkracování jen zmenšují. Nejkratší vzdálenost mezi nimi proto nemůže klesnout; zvětší se pouze tam, kde byly původní nejbližší body odstraněny. Zkrácení tedy nezaručuje ostré zlepšení každé mezery. Například u dřívější varianty s130mm nejkratšími mezerami zůstává celkové minimum130mm i po řezu.

Upřesnění úhlů: při stejném excentrickém parametru v souřadnicích(a cos t,b sin t) je vzdálenost odpovídajících bodů vnější a vnitřní elipsy skutečně1000mm. Při stejném skutečném polárním směru od středu, který používá poslední pokus, to neplatí: např. pro vnější poloosy120×150cm vychází při45° asi1063mm. Změna vnitřního úhlu může nos prodloužit i zkrátit podle směru; u existujících vypočtených variant jsou všechny nosy nejméně1000mm dlouhé.

| Vnějšír2 | Minimum nosů před řezem u varianty130mm vnitřních tětiv | Po samotném řezu | Po novém vyvážení se započtením řezu | Největší korekce vodicích úhlů bez řezu pro130mm mezeru | S řezem pro130mm mezeru |
|---|---:|---:|---:|---:|---:|
|150cm|104,6mm|114,3mm|130mm|72,8°|44,1°|
|165cm|101,7mm|112,4mm|130mm|57,9°|28,4°|
|180cm|84,6mm|113,6mm|130mm|47,1°|11,3°|

První tři sloupce šířek vycházejí z původní varianty podle vnitřních tětiv. Sloupce úhlů naproti tomu porovnávají dva návrhy se stejnou konečnou130mm nejkratší mezerou, bez řezu a s řezem; nejde o srovnání různých cílových mezer. Optimalizace nového návrhu používá130mm přímo na konečných zkrácených nosech, nikoli na později odstraňovaném vnitřním vedení. Vodicí body stále leží na původní vnitřní elipse; skutečné nové konce nosů už nikoli. Například u150cm je největší korekce vodicích úhlů44,1°, ale odchylka skutečného nového vnitřního bodu od hlavního směru38,9°.

Ve všech nově vyvážených variantách zůstává šest hlavních tětiv290mm a všech sedm nosů má1000mm. Polygony stupnic se nepřekrývají, po řezu zůstávají podmnožinami původních polygonů a celá vzorkovaná hlavní křivka je stále pokryta. **1000mm je délka přímého nosu, ne automaticky1000mm normové průchodné šířky kolmo k chůzi nebo mezi madly.** Nová vnitřní hranice je kombinací řezů a zachovaných částí oblouku; návaznost madel a skutečný průchodný profil se musí řešit podle ní.

Oficiální model ani výkresy nebyly změněny. [Porovnávací PDF](build/house2/basement_ellipse_clipping_study.pdf), `.svg/.png/.json`; reprodukce: `.venv-pdf/bin/python basement_ellipse_clipping_study.py --r2 1.5 --width 1.0`. Pět cílených testů v `test_basement_ellipse_clipping_study.py` ověřuje neprodlužování nosů, zachování vnějších a hlavních bodů, nezmenšení mezer, skutečné odebírání ploch, společné hrany a130mm omezení po novém vyvážení.

### Dodatečná varianta r2=160cm s ořezem

Na další požadavek stavebníka vygenerována varianta vnějších poloos120×160cm, znovu vyvážená s ořezem na1000mm. Zachovává šest290mm hlavních tětiv a nejkratší mezery nosů130mm; největší korekce vodicích úhlů je34,5°. Půdorysy jsou platné a bez plošných překryvů. Jde stále pouze o studii mimo oficiální model. [Samostatný zvětšený výkres](build/house2/basement_ellipse_clipping_r2_160_balanced.pdf); `.svg/.png/.json` mají stejný název. Celé porovnání a vstupní data: `build/house2/basement_ellipse_clipping_r2_160.pdf/.json`, generováno `basement_ellipse_clipping_study.py --r2 1.6 --output build/house2/basement_ellipse_clipping_r2_160`.

### Dodatečná varianta r2=170cm, nejkratší mezery140mm

Na další požadavek stavebníka připravena varianta vnějších poloos120×170cm, s ořezem nosů na1000mm a minimem140mm mezi hotovými nosy. Všech šest nejkratších mezer vychází140mm a šest hlavních tětiv290mm. Největší korekce vodicích úhlů je40,7°. Polygony jsou platné a bez plošných překryvů. [Samostatný výkres](build/house2/basement_ellipse_clipping_r2_170_gap_140_balanced.pdf), `.svg/.png/.json`; oficiální model nezměněn. Reprodukce: `.venv-pdf/bin/python basement_ellipse_clipping_study.py --r2 1.7 --min-gap .14 --single --output build/house2/basement_ellipse_clipping_r2_170_gap_140_balanced`. Generátor nyní podporuje samostatné nastavení nejkratší mezery a zvětšený výstup pouze vyvážené varianty.

### Dodatečná varianta r2=180cm, nejkratší mezery140mm

Varianta vnějších poloos120×180cm zachovává šest290mm hlavních tětiv a sedm1000mm nosů. Všech šest nejkratších mezer mezi hotovými nosy vychází140mm. Největší korekce vodicích úhlů klesla na27,8°. Polygony jsou platné a bez plošných překryvů. [Samostatný výkres](build/house2/basement_ellipse_clipping_r2_180_gap_140_balanced.pdf), `.svg/.png/.json`; oficiální model nezměněn. Reprodukce: `.venv-pdf/bin/python basement_ellipse_clipping_study.py --r2 1.8 --min-gap .14 --single --output build/house2/basement_ellipse_clipping_r2_180_gap_140_balanced`.

### Předtočení hlavní křivky o20° u podesty

Na žádost stavebníka připravena varianta r2=180cm s hlavním bodem u podesty předtočeným o20° směrem do pravého ramene. Vnitřní koncový bod zůstává(1,1)m, tj. místní nula u podesty; v původní soustavě polárních úhlů je vnitřní úhel90° a hlavní70°. Zbývající hlavní body jsou znovu odměřeny šesti290mm tětivami. Zelená podesta se rozšiřuje až k novému šikmému koncovému nosu. Ten má při zachování vnitřního bodu délku963,8mm; ostatních šest nosů má1000mm. Nejkratší mezery jsou140/140/140/140/140/272,1mm. Nejde tedy o zachování1000mm délky všech nosů. Studie neověřuje průchodnou šířku mezi madly ani výšku průchodu.

[Výkres s předtočením20°](build/house2/basement_ellipse_clipping_r2_180_gap_140_lead_20.pdf), `.svg/.png/.json`; oficiální model nezměněn. Reprodukce: `.venv-pdf/bin/python basement_ellipse_clipping_study.py --r2 1.8 --min-gap .14 --main-lead 20 --single --output build/house2/basement_ellipse_clipping_r2_180_gap_140_lead_20`. Kontrola ověřuje zachování vnitřního bodu,290mm tětivy, nejméně140mm mezi nosy, platné polygony bez překryvu a společnou hranu stupně s rozšířenou podestou.

### Oprava velké mezery u podesty po předtočení

Stavebník správně upozornil, že předchozí20° varianta má u podesty mezeru272,1mm, přestože ostatní měří140mm. Původní optimalizace hlídala jen minimum a současně požadovala všechny nosy kromě posledního alespoň1000mm. To spolu s pevným vnitřním bodem vyvolalo nevhodný skok úhlu. Opravená studie vynucuje všech šest mezer140mm a jako cílový úhlový posun používá i zadané20° předtočení. Povoluje výslovně kratší nosy s minimem940mm: skutečné délky jsou1000/1000/1000/986,9/959,4/941,1/963,8mm. Hlavní tětivy zůstávají290mm. Vnitřní vodicí úhly od podesty jsou90/82,09/75,99/68,53/57,81/40,71/13,00°, tedy bez původního rychlého předběhnutí hlavního úhlu hned u podesty.

[Opravená studie se stejnými140mm mezerami](build/house2/basement_ellipse_clipping_r2_180_gap_140_lead_20_even.pdf), `.svg/.png/.json`; oficiální model nezměněn. Reprodukce: `.venv-pdf/bin/python basement_ellipse_clipping_study.py --r2 1.8 --min-gap .14 --main-lead 20 --equal-gaps --minimum-nose-length .94 --single --output build/house2/basement_ellipse_clipping_r2_180_gap_140_lead_20_even`. Délky nosů nejsou dokladem normové průchodné šířky. Kontrola ověřuje i platnost polygonů, společné hrany a nepřekrývání stupňů s podestou.

### Zmenšení předtočení na5°

Další studie zachovává r2=180cm, ale zmenšuje předtočení hlavního bodu u podesty z20° na5° (hlavní polární úhel85°, vnitřní90°). Všech šest nejkratších mezer zůstává140mm a hlavní tětivy290mm. Prvních šest nosů má1000mm, koncový nos995,6mm. Polygony stupňů a rozšířené podesty jsou platné, bez plošných překryvů a mají společné hrany. [Studie s5° předtočením](build/house2/basement_ellipse_clipping_r2_180_gap_140_lead_05_even.pdf), `.svg/.png/.json`; oficiální model nezměněn. Reprodukce: `.venv-pdf/bin/python basement_ellipse_clipping_study.py --r2 1.8 --min-gap .14 --main-lead 5 --equal-gaps --minimum-nose-length .94 --single --output build/house2/basement_ellipse_clipping_r2_180_gap_140_lead_05_even`.

### Zapracování eliptické varianty do modelu

Na pokyn stavebníka je5° varianta zapracována do `house2.py` pomocí `ellipse_winder_layout` ve `stair_components.py`. Model počítá geometrii přímo z parametrů; nečte studijní JSON ani jiný soubor z `build`. Vnější poloosy1200/1800mm, hlavní870/1470mm a vnitřní200/800mm. Zůstává šest290mm tětiv, šest140mm mezer a nosy1000/1000/1000/1000/1000/1000/995,6mm. Souřadnice studie se posouvají k levému uličnímu vnitřnímu rohu S.05. Levá obdélníková část podesty má1000×1050mm, aby navazovala na nezměněné horní980mm rameno; rozšířená podesta má1,146m². Stupnice, nosné skříně, obklad, obě zábradlí i výstupní čára používají nové skutečné půdorysy. Křivky jsou pro IFC aproximovány do0,5mm při zachování každého konce nosu.

Původní vnitřní odsazení zábradlí30mm by po odečtení60mm profilů nechalo přibližně798mm mezi líci. Zábradlí jsou proto umístěna **vně nášlapné plochy s bočním kotvením**; kontrola os s odečtením šířek dává918,7mm. Samostatný test skutečných půdorysných IFC sítí sloupků i madel, včetně pokosů, ověřil odstup větší než900mm. Délka nosů ani tento odstup nejsou úplným normovým průkazem průchodného profilu a polohy výstupní čáry; konečné kotvení a přechod na horní rameno zůstávají v konstrukční koordinaci.

Kontrola výšky na nové výstupní čáře: nejméně2754,8mm svisle a2400,5mm v rozvinutém svislém řezu podél elipsy. Horní rameno se nepřesunulo: přesná kolmá projekce rohu chráněného HEB2041,1mm, vzorkování2042,7mm; svisle přes šířku2482,2mm. Výška ani poloha stropního HEB S.05 nebyla změněna. Upraveny související popisy B/PBŘ a půdorysné poznámky. Při ověřování exportu byla odstraněna numericky duplicitní souřadnice na špici podesty a její IFC profil je výslovně uzavřen; tím je odstraněn pád nativního SVG exportéru Bonsai.

### Nová studie: hlavní poloosy o40cm menší, nášlap280mm

Na další požadavek stavebníka připravena samostatná studie s vnějšími poloosami1200/1800mm, hlavními800/1400mm a vnitřními200/800mm. Zachováno5° předtočení a šest140mm nejkratších mezer; šest hlavních tětiv nyní měří280mm. Délky nosů jsou přibližně999,9/1000/1000/1000/1000/1000/995,0mm. Největší rozdíl vodicího vnitřního a hlavního úhlu je17,6°. Pouhé odečtení400mm od poloos nevytváří přesnou paralelní křivku: nejkratší vzdálenost hlavní čáry od vnější elipsy se na použitém úseku pohybuje389–400mm. Studie tedy nepředstavuje průkaz konstantního400mm odsazení od skutečného zábradlí.

[Nový experimentální PDF](build/house2/basement_ellipse_clipping_r2_180_offset_40_going_280_lead_05.pdf), `.svg/.png/.json`. Reprodukce: `.venv-pdf/bin/python basement_ellipse_clipping_study.py --r2 1.8 --main-offset .40 --going .28 --min-gap .14 --main-lead 5 --equal-gaps --minimum-nose-length .94 --single --output build/house2/basement_ellipse_clipping_r2_180_offset_40_going_280_lead_05`. **Tato varianta není zapracována do modelu.** Model dál používá33cm a290mm; nezměnění jeho bodů, zábradlí a souboru IFC bylo ověřeno.

### Dřívější model, nyní plán B:40cm zmenšení hlavních poloos,280mm nášlap,4° předtočení

Stavebník vybral40cm variantu a snížil předtočení z5° na4°. Do modelu jsou zapracovány hlavní poloosy800/1400mm při nezměněných vnějších1200/1800mm a vnitřních200/800mm. Šest hlavních tětiv měří280mm; šest nejkratších mezer nosů140mm. Prvních šest nosů má1000mm, koncový996,8mm. Podesta má1,131m². Výška všech stupňů i horní přímé rameno se nemění. Zábradlí zůstávají kotvena z boků vně stupnic; půdorysná kontrola os s odečtením šířek dává915,5mm a test skutečných IFC sítí potvrdil více než900mm. Dřívější33cm/290mm/5° a studijní40cm/280mm/5° varianty jsou tím nahrazeny; jejich historické záznamy výše nejsou popisem aktuálního modelu.

Kontrola nové výstupní čáry z aktuálních IFC těles dává2388,2mm v rozvinutém řezu a2754,8mm svisle. Přesná kolmá projekce rohu HEB nad nezměněným horním ramenem zůstává2041,1mm. Výsledek `build/house2/stair_headroom.json` je svázán kontrolními součty s aktuálními zdroji modelu.

[Aktuální geometrická studie](build/house2/basement_ellipse_clipping_r2_180_offset_40_going_280_lead_04.pdf), `.svg/.png/.json`. Reprodukce: `.venv-pdf/bin/python basement_ellipse_clipping_study.py --r2 1.8 --main-offset .40 --going .28 --min-gap .14 --main-lead 4 --equal-gaps --minimum-nose-length .99 --single --output build/house2/basement_ellipse_clipping_r2_180_offset_40_going_280_lead_04`. Model, poznámky, B/PBŘ a dotčené půdorysy/řezy používají tyto nové rozměry. Odečtení40cm od poloos stále není přesnou paralelní křivkou vůči hraně ani zábradlí; úplná kontrola výstupní čáry, průchodného profilu, spojů aR15 zůstává uvedena vTODO.

## Aktuální přímá varianta se stupněm v podestě – 12. 12. 2026

Suterénní schodiště má dvě přímá ramena a dvě vodorovné poloviny podesty, oddělené jednou výškou. Celkem 6 + 1 + 8 = 15 výšek po179,67mm, nášlap270mm. Horní ramena obou podlaží mají stupnice1000mm, shodné hrany X6,270–7,270m. Mezera mezi rameny je50mm; dolní začínají na X7,320m. Dolní rameno suterénu končí na X8,470m (1150mm), přízemí na X8,500m (1180mm); rozdíl je dán tenčí obvodovou stěnou. U společné300mm schodišťové stěny není mezera.

Suterénní podesty mají společnou hranu X7,295m a rozsah Y0,270–1,320m. Nižší povrch je Z−1,397m, vyšší Z−1,21733m (relativní souřadnice modelu). Přímé dolní stupně a obě podesty mají podlahové dřevěné skříně s obkladem PROMATECT-H15mm; horní rameno využívá dosavadní dvojici chráněných IPE120. HEB nebyly posunuty. Zatížení, spoje, roznášení do podlahy a požární klasifikace celé sestavy nadále patří do K2.

Aktualizovaná kontrola skutečných IFC sítí, 35 příčných ×601 podélných vzorků, bez20mm krajních pásů:

| Rameno | Minimum svisle přes šířku | Minimum kolmo přes šířku | Rozhodující překážka kolmo |
| --- | ---: | ---: | --- |
| Dolní suterénní | 2593mm | 2065mm | Stropní HEB S.05 |
| Horní suterénní | 2482mm | 2043mm | Obklad zahradního HEB přízemní podesty |

Přesná projekce rohu nad horním ramenem dává2041mm; použitý orientační vztah pro tento sklon dává1999mm. Kontrola se týká geometrické výšky nad rameny; není úplným průkazem všech normových požadavků na schodiště. Stupnice1000mm není totéž co čistá šířka mezi zábradlím a hotovými povrchy. Jediný vyrovnávací stupeň mezi podestami vyžaduje kontrolu specialistou.

**Plán B:** přepínač `BASEMENT_STAIR_LAYOUT = "elliptical"` v `house2.py` vrací předchozí vyvážené eliptické dolní rameno. Jeho stavba byla ověřena spuštěním modelu v paměti bez změny zdrojového souboru. Předchozí studie výše zůstávají historickými podklady a nepopisují současnou přímou variantu.

## Reprodukce a zdroje

- `.venv-pdf/bin/python pbr_stair_flights.py` → `build/house2/pbr_stair_flights.json`.
- `.venv-pdf/bin/python -m unittest test_pbr_stair_flights` ověřuje nezávislé ruční příklady, převod průřezu šikmé schodnice a citlivost na expozici/tloušťku.
- [EN1995-1-2, veřejná kopie, tab.3.1, čl.2.3/4.2.2/4.3.2](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1995.1.2.2004.pdf). Použití dosavadní generace odpovídá metodě použitých pracovních podkladů; aktuální národní návaznosti se ověří v konečném návrhu.
- [EN1995-1-1, čl.6.3.3, klopení](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1995.1.1.2004.pdf).
- [EN1991-1-1, tab.6.2, samostatné rovnoměrné a bodové zatížení](https://www.shining-solutions.com/wp-content/uploads/2024/10/BS-EN-1991-1-1-2002-Action-on-structure-1.pdf).
- [ČKAIT, česká národní příloha – schodiště3 kN/m²](https://www.ckait.cz/content/csn-en-1991-1-1).
