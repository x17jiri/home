# Elektro – pracovní podklady a rozhodnutí

Tento soubor není součástí vydávané technické zprávy. Aktualizace 1. 12. 2026.

## Proudová bilance

Výpočet bez regenerace IFC: `.venv-pdf/bin/python electrical_loads.py`.
Výstup rozlišuje činné a zdánlivé výkony, zachovává štítkové proudy a kontroluje každou fázi samostatně. Hodnoty domácích spotřebičů bez vybraného typu jsou návrhové rezervy. Podle odsouhlaseného rozdělení se pro desku uvažuje 2×3,5 kW na L1/L2; nejde o potvrzení konkrétního výrobku ani o automatické omezení desky. Trouba je pro vedení půdorysné větve předpokládána pod varnou deskou. Při vyšším příkonu desky nebo jiném rozložení fází bilanci změnit.

- [Mitsubishi Electric – Data Book Ecodan v6.0](https://www.nukumi.cz/data/files/12/databook-pro-tepelna-cerpadla-vzduch-voda-ecodan-v6-0-1757075566.pdf?v=cf854bb1), výrobní podklad uložený u distributora, tabulka PUZ-SWM80YAA: maximální proud 8 A/fázi, jištění 16 A. Zapojení dohřevu a priority viz VYT-01 kap. 11.2 a VYT-05.
- [Östberg – HERU 100 T EC-y2, výrobní údaje](https://fsp.ostberg.com/products/4984/heru-100-t-ec/?lang=en): celkem 1410 W, ventilátory 198 W, ohřívač 1200 W, štítkový proud 6,9 A. Elektrický dohřev je podle přání investora deaktivován. Pro provozní bilanci se použije katalogový proud ventilátorů do 1,6 A na L1, tj. 0,368 kVA; příslušenství je v ostatní rezervě. Přívod a ochrany zůstávají dimenzované podle katalogového provedení, bez fyzického odpojování bezpečnostních funkcí.
- Šest FCU: bilanční rezerva 300 VA včetně koupelnového elektrického panelu; pasivní buffer bez přívodu.

## Odsouhlasené rozdělení fází

Ponechán hlavní jistič 3×25 A. TČ a 3kW záložní ohřívač používají všechny tři fáze. Velké jednofázové odběry:

| L1 | L2 | L3 |
|---|---|---|
| HERU bez elektrického dohřevu | Myčka, rezerva 10 A | Trouba 3,5 kW |
| První část desky 3,5 kW | Druhá část desky 3,5 kW | Pračka, rezerva 10 A |
| Obecné kuchyňské zásuvky, rezerva 10 A | | Patrona TV 2,5 kW, automaticky odložitelná |
| FCU | | Lednice |

Původní obecná rezerva 4 kVA se rozdělila na kuchyňské zásuvky 2,3 kVA na L1 a zbývající ostatní zásuvky/žaluzie/příslušenství 1,7 kVA rozdělené mezi fáze. Nejde o nový odběr navíc. Zbývající koncové obvody nemají touto tabulkou všechny určenu fázi; tato část rozvaděče zůstává k dopracování. Rozdělení velkých obvodů sdílí zpráva, výpočet a schéma rozvaděče přes `CIRCUIT_PHASES`.

## Podrobná kontrola souběhů – pouze pracovní podklad

Nesoudobý součet návrhových zatížení je **31,41 kVA**; kapacita přívodu 3×25 A přibližně 17,32 kVA. U provozní bilance VZT je předpokladem deaktivovaný dohřev. Tyto hodnoty se nevykládají jako trvalý odběr.

Proudové hodnoty kompresoru 8 A a záložního ohřívače 4,33 A na fázi jsou maxima, nikoli odhad běžného provozu. Orientační ztráta domu 4,51–4,90 kW při −15 °C a katalogový COP 2,29 odpovídají asi 1,97–2,14 kW elektrického příkonu, tj. při účiníku blízkém 1 asi 2,84–3,09 A na fázi před pomocnými odběry. Jde pouze o odhad s COP převzatým z jiného zatížení, nikoli změřenou part-load křivku; nelze jím nahradit maximální proud při dimenzování kabelů. Ustálené prostorové vytápění podle této bilance nevyžaduje při −15 °C záložní odporový ohřev; jeho skutečné spínání závisí na nastavení a dalších režimech.

Investor přijal 3×25 A s tímto rozdělením, běžnou soudobostí a automatickým odkládáním patrony TV/tepelného zdroje. Domácí spotřebiče se neodpojují ani automaticky neřadí do fronty. Návrh neslibuje neomezený souběh všech maxim. Při opakovaných provozních výpadcích investor zvažuje žádost o zvýšení na 3×32 A; změna vyžaduje souhlas distributora a ověření instalace. Podrobné provozní příklady jsou ponechány zde, nikoli jako dlouhá diskuse v oficiální zprávě.

| Kontrolní stav | L1 [A] | L2 [A] | L3 [A] |
|---|---:|---:|---:|
| Součet všech maxim v navrženém nastavení | 43,35 | 40,45 | 52,62 |
| Maximum TČ + BH1, bez patrony a vaření | 16,54 | 13,63 | 14,94 |
| Maximum TČ + patrona, bez BH1 a vaření | 12,21 | 9,30 | 21,48 |
| Deska + trouba; tepelný zdroj a patrona odloženy | 19,43 | 16,52 | 17,83 |
| Předchozí stav + myčka | 19,43 | 26,52 | 17,83 |
| Všechny odsouhlasené domácí špičky; zdroj a patrona odloženy | 29,43 | 26,52 | 27,83 |

Kromě řádku se všemi maximy příklady obsahují společně osvětlení 0,30 kVA, FCU 0,30 kVA, lednici 0,30 kVA, HERU 1,6 A a ostatní běžný odběr celkem 0,60 kVA rovnoměrně mezi fázemi. Nejde o normové součinitele soudobosti. Ani odložení vytápění nemůže zaručit všechny maximální domácí odběry současně.

## Půdorysy a rozvaděč

Samostatné obvody trouby, myčky, lednice a pračky navazují na společnou kabelovou stoupačku, nikoli na obecné zásuvkové smyčky. Obecné zásuvky myčky, lednice a pračky byly nahrazeny samostatnými vývody. Předpokládané výkonové přívody TČ, hydroboxu a patrony byly ve schématu již dříve; přesné jištění, ochrany, kabely a řídicí zapojení jsou stále k dopracování podle TODO ELE-2/ELE-3.

Hydrobox má půdorys X 5,560–5,920 m, Y 1,195–1,725 m. Původní obecná zásuvková trasa na X 5,890 m procházela jeho půdorysem. Nová trasa obchází jednotku z pokojové strany s odstupem 80 mm, servisní zásuvka je na této obchozí trase. Také odbočka na druhou stranu schodišťové stěny jednotku obchází. Je to kontrola koordinace kresby; nenahrazuje určení koupelnových zón a montážních výšek.

## Doporučení k uzemnění a LPS

- Sjednotit zprávu s půdorysem základů: uzavřený základový zemnič, skutečné vývody a návaznost na HEP, svody a venkovní TČ. Celkovou délku odvodit z kresby včetně vývodů; dosavadních 80 m není doložený výkaz.
- Vyřešeno: investor potvrdil FeZn 30×4 mm; sjednocena legenda základů, schéma rozvaděče a technická zpráva.
- Vyřešeno značení: investor ponechává požadované meze Rz ≤ 10 Ω pro svody a Rz ≤ 5 Ω pro společný zemnič. Opraveno W na Ω a společný limit označen ≤. Rezistivita 200 Ωm zůstává výpočtovým předpokladem, délka 80 m předpokládaným množstvím, nikoli naměřenou hodnotou ani limitem odporu.
- Konkrétní polohy jímačů, svodů a dostatečné vzdálenosti u komína, kovových prvků střechy a instalací podložit návrhem LPS; samotné uvedení třídy III a čtyř svodů není takovým návrhem.
- Přepěťové ochrany označit T1/T2 a koordinovat s přívodem, rozdělením PEN a LPS; HEP je nově pod rozvaděčem v 0.04, s využitím dosavadního koupelnového vývodu. Nepřebírat plošně pokyn k pospojování každé kovové baterie na plastovém potrubí bez posouzení cizích vodivých částí.

Sjednocen pásek a odporové meze; rozložení základového zemniče a jeho vývodů zachováno. Po nabídce investora využít koupelnový vývod byla HEP umístěna pod rozvaděč na chodbové straně koupelnové stěny v 0.04. Přidána její trasa do půdorysu, označení vývodu HEP do základů, střešní výkres LPS a specifikace F001. Měření/ověření půdy a plný návrhový průkaz LPS tím nejsou nahrazeny.


## Podklady k HEP a svodiči přepětí

- [DEHN – připojení T1 k PE a hlavní uzemňovací přípojnici](https://www.dehn.cz/cs/dehnventil-m2): připojení k PE i HEP; krátké přívody SPD je nutné koordinovat s rozmístěním přípojnic a vstupem kabelu.
- [SALTEK – FLP-12,5 V/3 S](https://www.saltek.eu/produkty/flp-125-v3-s): příklad T1,T2 pro LPS III/IV, 12,5 kA (10/350 µs) na pól, Up 1,5 kV. Zvolen jako projektová specifikace pro TN-C před rozdělením PEN v RD. Předřazené pojistky 3×50 A jsou pod katalogovým maximem 160 A gL/gG; skutečné zkratové poměry a provedení návazných ochran zůstávají součástí koordinace ELE. Připojovací vodiče Cu 16 mm², krátké podle montážního návodu.
- [SALTEK – příručka napájecí sítě NN 2025](https://www.saltek.eu/files/document/68/SALTEK-Prirucka-Napajeci-site-NN-CZ-2025_WEB.pdf): koordinace hlavního a navazujících SPD a zapojení podle sítě.


## Střešní výkres LPS a kontrola komína

Regenerace: `.venv-pdf/bin/python house2.py hromosvod`. Výstup D.1.2.2-ELE-05, A3 na výšku, střecha 1:100 a detail komína 1:50. Podkladové rozměry a výšky bere z modelu; obsahuje pouze nový dům. Referenční projekt z ledna 2022 měl dům a garáž a obsahuje současně starší ČSN 34 1390 a ČSN EN 62305-3. Z něj byla převzata jen konvence barev/označení, nikoli pevný úhel 77° nebo mezery 190/380 mm.

Nová soustava má obvodové a hřebenové vedení AlMgSi Ø 8 mm, obtok komína a čtyři svody k existujícím rohovým vývodům. J1 je samostatný oddálený jímač mimo komínové těleso, vrchol 2 m nad korunou. Plánová mezera od pláště komína je 1,2 m; při této poloze potřebuje jímač asi 4,30 m od střešní krytiny. **Není to prostá 2m tyč položená na střeše.** Uchycení/stožár musí být určeny pro skutečnou délku a vítr; žádný konkrétní kotevní systém zde zatím není ověřen.

LPS III je převzatá návrhová třída. Geometrie střechy používá oka menší než 15×15 m. Místní kontrola koruny používá R = 45 m a společnou referenční rovinu z = −3,68 m (výška zemniče v nejnižším základu). **Oprava 1. 12. 2026:** původní dosah 13,27 m chybně považoval rovinu koruny komína za souvislou plochu, o kterou se koule zastaví. Pro samostatný jímač je dosah ve výšce koruny `sqrt(2 R H − H²) − sqrt(2 R h − h²)`, kde H i h jsou nad společnou nízkou rovinou. Aktuální H = 15,075 m a h = 13,075 m dávají **1,894 m**, nejvzdálenější roh koruny je asi **1,712 m**, takže stávající návrh lokální kontrolou projde i po opravě. Neuvažuje se příznivé stínění domem; předpokládá se, že okolní terén v oblasti dosažitelné koulí neklesá pod referenční rovinu. Nejde o úplnou 3D kontrolu terénu a střechy.

Výpočet `lightning_protection.roof_layout()` dále ukládá konzervativní lokální kontrolu vzduchové mezery: ki = 0,04, kc = 1 bez započítání dělení proudu, km = 1, délka podle celé vodivé trasy k nejnižšímu základu. Pro aktuální model s asi 1,054 m je navržená vzduchová mezera 1,2 m větší. Jde pouze o kontrolu oddálení u komína, **nikoli kompletní posouzení všech částí stavby**. Použití pláště jako mezní plochy je konzervativní zjednodušení; keramika sama není kovová část vyžadující odstup s.

Zbývá analýza rizika pro potvrzení LPS III, ověření dostatečných vzdáleností u skrytých kovových prvků střechy, klempířských prvků, vedení a venkovního TČ a volba/ověření kotev J1. Mřížová geometrie ani místní kontrola koruny tato ověření nenahrazují. Požadované odporové meze 5/10 Ω, předpoklad ρ ≤ 200 Ωm a množství 80 m byly podle pokynu investora zachovány.

### Prověření kratšího J1 – 1. 12. 2026

Délky níže jsou od místní střešní krytiny k vrcholu jímače, mezera je vodorovně od pláště komína. Parametry střechy a komína převzaty z modelu; referenční rovina z = −3,68 m jako výše. Výška nad korunou se dopočítá z délky a sklonu střechy 0,725589.

| Délka J1 | Mezera od pláště | Převýšení nad korunou | Dosah / potřebný dosah na koruně | Konzervativní s ve vzduchu | Výsledek místních kontrol |
|---|---|---|---|---|---|
| 4,302 m (stávající) | 1,20 m | 2,000 m | 1,894 / 1,712 m | 1,054 m | obě vyhovují |
| 4,000 m | 1,10 m | 1,770 m | 1,688 / 1,612 m | 1,038 m | obě vyhovují |
| 3,000 m | 0,50 m | 1,206 m | 1,169 / 1,020 m | 0,974 m | pokrytí vyhovuje; mezera nevyhovuje tomuto konzervativnímu modelu |
| 2,500 m | 0,20 m | 0,923 m | 0,903 / 0,728 m | 0,942 m | pokrytí vyhovuje; mezera nevyhovuje tomuto konzervativnímu modelu |

Pouhé zkrácení na 4,0 m při zachování původní mezery 1,2 m neprojde: dosah 1,622 m je menší než 1,712 m. Varianta 4,0 m / 1,1 m má kladnou geometrickou rezervu asi 75 mm a rezervu vzduchové mezery asi 62 mm; nezahrnuje tolerance montáže ani ověření kotvení. **Je ověřenou kandidátní variantou v rozsahu těchto místních výpočtů, nikoli nově zvoleným provedením.** Výkres zachovává původní polohu a délku, opravena je pouze ochranná křivka.

Schiedel ABSOLUT má keramickou vložku a lehčenobetonový plášť. DEHN připouští přímé uchycení jímače na zděný/tvárnicový komín, avšak pro vodivé části je nutné řešit jejich skutečnou polohu a oddálení. Menší mezery tedy nejsou automaticky vyloučeny; pro konečný návrh 2,5–3 m chybí zejména provedení výztuže, kovového ukončení a kotvení komína a návaznost na kovové části střechy. Prosté dělení proudu čtyřmi svody není použitelné pro společnou část jímače před prvním rozvětvením.

- [Schiedel – ABSOLUT, materiály a příslušenství](https://www.schiedel.com/cz/produkty/kominy/keramicke-kominy/absolut).
- [DEHN – Lightning Protection Guide, kap. 5.1.2, str. 73–74](https://www.dehn.cz/sites/default/files/media/files/lpg-2015-e-complete.pdf#page=75): ochrana celé nadstřešní části, uchycení na zděný komín a oddálení od kovové vložky.
- [DEHN – oddálené jímací soustavy, geometrie a s](https://www.dehn.cz/sites/default/files/media/files/ds151e_eb_solutions_air-termination_system.pdf).

Podklady:

- [DEHN – referenční tabulka LPS III/IV, oka 15 m a koule 45 m](https://www.dehn.cz/sites/default/files/media/files/Referen%C4%8Dn%C3%AD%20list%20LAC%20%C5%BDidlochovice.pdf).
- [DEHN – projektování jímací soustavy a dostatečných vzdáleností](https://www.dehn.cz/cs/prehled-softwarovych-modulu).
- [DEHN – základový zemnič, krytí a materiálové přechody](https://www.dehn.cz/sites/default/files/media/files/DS162-zakladovy-zemnic-CZ.pdf).
- [SALTEK – montážní návod C14111](https://www.saltek.eu/files/repository/C14111.PDF), schéma TN-C, připojovací délky a předjištění.
