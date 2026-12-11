# Kontrola podhledu střechy a podklady pro R15

Interní technický podklad, 9. 12. 2026. **Nejde o hotový průkaz R15 celé střechy.** Model a vydané výkresy se tímto podkladem nemění. Výpočet: `.venv-pdf/bin/python pbr_roof_lining.py`; výstup `build/house2/pbr_roof_lining.json`.

## Co je početně uzavřeno

Latě 60 mm široké a 40 mm vysoké, C22, po 400 mm. Největší skutečná vzdálenost podpor podle `RAFTER_Y_POSITIONS` je **1 005 mm**; nelze počítat jen s nominální roztečí krokví 670 mm. Předpokládá se mechanická podpora při každém křížení latě s krokví a odpovídající podpora vodorovného podhledu. Konce, přerušení a spoje latí musí mít podporu; nesmějí vytvářet delší volné pole. Pokud se podpory umístí jinak, tato kontrola se na takové pole nepřenáší.

Uvažuje se stálé zatížení podhledu **0,60 kN/m²**, včetně všech tří desek, roštu, podkrokevní izolace a příslušenství. Rozpočet: Fermacell 34,5 kg/m², podkrokevní vata 200 mm při hustotě nejvýše 60 kg/m³ = 12 kg/m², latě při 500 kg/m³ = 3 kg/m², příslušenství do 10 kg/m²; součet 59,5 kg/m². Použito konzervativní g = 10 m/s². Těžší izolace, podvěšené rozvody, svítidla nebo koncentrovaná břemena nad tento rozpočet vyžadují samostatnou podporu či nový výpočet. Nejde o zatížení osobami.

Pro ohyb se posuzují obě složky tíhy, kolmá i tečná ke sklonu střechy. Jejich využití v obou osách se konzervativně sčítá se součinitelem km = 1. Pro průhyb je veškerá tíha uvažována kolem slabší osy; jde o horní mez výsledného průhybu samotné latě, bez poddajnosti kotev. Prostý nosník, bez příznivého součinitele systémové pevnosti a bez započtení desek jako spolupůsobícího průřezu. C22: fm,k = 22 MPa, fv,k = 3,8 MPa, Emean = 10 000 MPa; kmod = 0,60 pro stálé zatížení, γM = 1,30. Pro smyk je konzervativně použita účinná šířka s kcr = 0,67. Pro konečný průhyb kdef = 0,80 (třída provozu 2).

| Kontrola | Výsledek | Mez | Závěr pro průřez latě |
|---|---:|---:|---|
| Ohyb při ULS 1,35 G | 3,07 MPa (součet obou os) | 10,15 MPa | Vyhovuje, využití 30,2 % |
| Smyk při ULS | 0,152 MPa | 1,754 MPa | Vyhovuje, využití 8,7 % |
| Okamžitý průhyb | 1,00 mm | — | — |
| Konečný průhyb včetně dotvarování | 1,79 mm | L/300=3,35 mm | Vyhovuje |
| Ohyb při požární kombinaci G, **pokud je lať účinně chráněna** | využití 8,3 % | 100 % | Podmíněný výsledek; neprokazuje ochranu |

## Konkrétní zatížení pro návrh podpory

Na každé křížení je konzervativně přisouzena reakce **1,25qL** (zahrnuje vyšší střední reakci dvoupolové spojité latě). ULS hodnoty jsou při 1,35 G; svislá tíha je rozložena do složek normálové a tečné ke střeše sklonu 35,96°.

| Účinek na jednu podporu | ULS | Požární kombinace G |
|---|---:|---:|
| Celková svislá síla | **0,407 kN** | **0,302 kN** |
| Normálová síla ke sklonu | **0,329 kN** | 0,244 kN |
| Tečná síla po sklonu | **0,239 kN** | 0,177 kN |
| Konzervativní moment od odsazení 270 mm | **0,0645 kNm** | **0,0478 kNm** |

Moment je zadáním pro lokální samostatnou konzolu. U souvislého rámu může být přenesen dvojicí sil do více kotev, musí to však vyplývat ze skutečného návrhu. Nelze ho zaměnit za další volnou svislou sílu ani automaticky pokrýt tahovou únosností jednoho vrutu.

**Nynější požadavek „mechanicky připojit ke krokvím“ není dokončeným spojem.** Pro uzavření je třeba zvolit podporu a její spojovací prostředky, ověřit tah, smyk, kombinaci a excentricitu, vzdálenosti od krajů/konců, ohyb případných konzol a stabilitu. Volný dlouhý kolmý vrut přes měkkou izolaci nelze bez dalšího považovat za hotové řešení. Například při představě jediného volného HBS Ø6 mm, který by nesl celou tečnou sílu jako konzola přes 200 mm, vychází moment 47,8 Nm v ULS, zatímco výrobce uvádí charakteristický plastický moment 9,5 Nm. Tato konkrétní zjednodušená varianta tedy nevyhovuje již při běžné teplotě. Souvislé systémové podpory, distanční prvky, prostorově uspořádané vruty nebo závěsy mají jiný přenos sil a musí být posouzeny podle svého skutečného působení.

Výrobkové tabulky Rothoblaas HBS a VGZ byly získány jako podklad pro výběr spojů; žádný jejich výrobek nebyl touto kontrolou předepsán jako vyhovující hotové zavěšení. Únosnost vrutu v přímém dřevěném spoji nelze opsat na 200mm volné odsazení.

### Prověřená systémová možnost: Isover Double Tram MW

[Úplný aktuální systémový list](https://www.isover.cz/dokumenty/systemove-technicke-listy/stl-isover-double-tram-cz.pdf), str. 3, obsahuje statickou tabulku pro zatížení SDK konstrukce do **35 kg/m²**. Pro Tram MW 200 mm a sklon 45° uvádí vrut 280 mm a rozteč 0,75 m; pro 30° uvádí 0,90 m. To je konkrétní podklad k montáži, ale nejde o průkaz pro náš zvolený rozpočet 60 kg/m². Samotné tři desky již mají 34,5 kg/m²; další vrstvy a rošt nelze automaticky vynechat ze zatížení. Menší rozteč vrutů je možná návrhová cesta, vyžaduje však ověření ostatních částí a podmínek této tabulky. Plošnou zatížitelnost nelze jen prohlásit za vyšší přidáním vrutů.

List požaduje konstrukční prkno nejméně 22 mm. Sériový 200mm Tram s prknem dává přibližně 220–222 mm odsazení, zatímco náš model má podkrokevní zónu 200 mm. Převzetí tohoto řešení by tedy vyžadovalo i přesný výškový detail. **Double Tram MW nebyl v této revizi přijat jako ověřený spoj a do modelu nebyla přidána nová konstrukce.** Jde o konkrétní alternativu pro dimenzování výrobcem, nikoli neznámou obecnou „nutnost vše ověřit“.

## Co dokládá předaný Fermacell PDF

[Fermacell – technické údaje desek](https://www.mta.cz/site/assets/files/1607/fermacell_vapor.pdf), dvě strany, tištěné str. 6–7:

- 10mm běžný Fermacell má plošnou hmotnost 11,5 kg/m².
- Tabulka na druhé straně uvádí **K₂30 pro 18 mm nebo 2×10 mm**.
- Dokument pokrývá obyčejné desky, greenline a Vapor. Nepředepisuje pro náš návrh použití Vapor; INTELLO se zachovává.
- **Neobsahuje zkoušenou skladbu, podmínky upevnění, rošt, dutinu ani rozsah přímé/rozšířené aplikace. Není úplným klasifikačním protokolem.**

Výrobkové katalogy dohledatelně odkazují na **KB III/B-07-059, MFPA Leipzig**; ve výzkumném dokumentu se vyskytuje též označení PB III/B-07-059, datum 13. 8. 2007. Druhá cesta je **PCA10168, DBI**; ta může odpovídat jiné variantě tloušťky, proto nelze zaměnit její rozsah s 2×10. Veřejný švýcarský výpis VKF 25832 má jako základ 18mm desku. Samotné doplnění názvu protokolu nenahrazuje jeho podmínky.

Pro získání chybějících údajů je připraven konkrétní text dotazu v `pbr_fermacell_dotaz.md`. Nebyl nikomu odeslán.

## Závěr

**Průřez latí 40×60 mm vyhovuje** pro uvedené zatížení, podpory a maximální rozpětí. Potřebná únosnost podpory je nyní vyčíslena. **Únosnost konkrétního spojení roštu a skutečná použitelnost klasifikace K₂30 zatím nejsou uzavřeny.** Bez nich se nesmí změnit závěr celé střechy na „R15 vyhovuje“. Ochranná účinnost K₂ se neztotožňuje s EI podhledu. Výpočet exponovaných sloupků zůstává samostatný; jejich osová kontrola nenahrazuje spoje a celkovou stabilitu krovu.

## Spojitost vaznic pro posouzení ztráty sloupků – 11. 12. 2026

Stavebník potvrdil návrhový předpoklad vaznic z jednoho kusu. Vaznice se proto uvažují jako průběžné přes všechny podpory, bez kloubových nastavovaných spojů nad sloupky. Tento předpoklad je nově výchozí také v `roof_frame_3d_house2.py`; běžný provozní model podpory zachovává.

Tím je odstraněna předchozí překážka kloubových spojů v uvažovaném scénáři ztráty sloupků. Následná [početní kontrola](pbr_purlin_post_loss.md) doložila únosnost chráněných průřezů vaznic bez sloupků: využití při ohybu a stabilitě nejvýše 38,64 %, při smyku a kroucení 34,07 %, průhyb 17,23 mm. Zachování zděných podpor je podmínkou; reakce na vnitřní stěnu dosahuje 40,41 kN na jednu vaznici a musí být přenesena také přes zdivo/překlad nad otvorem. Běžný limit L/300 nelze zaměňovat za mez únosnosti za požáru. Samotná únosnost vaznic neuzavírá ochranu podhledu, jeho montáž, ostatní spoje ani celý průkaz R15.

## Podhled pod vaznicemi a sedly – 11. 12. 2026

Podhled Fermacell je výškově rozdělen v ose stěny nad příčnou stěnou zahradních pokojů. V uliční/kuchyňské části je spodní líc ve výšce **3 049,6 mm nad hotovou podlahou 2.NP**: pod sedly zůstává 40 mm pro rošt a 3×10 mm desek. V zahradní části je spodní líc **3 309,6 mm**, pod vaznicemi opět s místem pro rošt 40 mm a tři vrstvy desek. Oproti původnímu vodorovnému podhledu je zadní část nižší jen o 52,6 mm. Nízké okraje šikmin zůstávají beze změny.

Šikmé desky končí v průsečíku s příslušnou vodorovnou částí. Výškový odskok 260 mm leží uvnitř příčné zděné nosné stěny, jejíž plná část nad otvory pokračuje přibližně 70 mm nad vyšší podhled. Samostatná sádrovláknitá čelní plocha proto není potřeba a byla z modelu odstraněna; oba podhledy těsně navazují na zdivo. Izolace a INTELLO zachovávají původní polohu; nad sníženými deskami je proto větší dutina. V deskách již nejsou výřezy pro sedla. Sloupky nadále procházejí podhledem a mají těsné geometrické výřezy; ochranný detail těchto prostupů a nosné připojení sníženého roštu dosud nejsou doloženy. Tato změna řeší geometrii zakrytí, nikoli sama o sobě celý průkaz R15 nebo použitelnost K₂30.

## Zdroje

- [Fermacell – technické údaje dodané stavebníkem](https://www.mta.cz/site/assets/files/1607/fermacell_vapor.pdf).
- [Rothoblaas HBS – aktuální technická data podle Eurocode 5](https://www.rothoblaas.com/attachments/300574-product-241/23-hbs-technical-data-sheet-en-europe.pdf), tabulka geometrie a mechanických parametrů, PDF str. 3.
- [Rothoblaas VGZ – technická data](https://www.rothoblaas.com/attachments/300588-product-271/23-vgz-technical-data-sheet-en-europe.pdf).
- [Isover Double Tram – systémový list](https://www.isover.cz/dokumenty/systemove-technicke-listy/stl-isover-double-tram-cz.pdf), zejména statické tabulky a konstrukční prkno na str. 1 a 3.
- [Výzkumný podklad s identifikací původního protokolu MFPA](https://informationsdienst-holz.de/fileadmin/forschung_wissenschaft/0217600491.pdf), tištěná str. P02-38. Neověřené doporučené tabulky ve výzkumné příloze nejsou použity jako hotová klasifikace.
- C22 podle EN 338, hodnoty shodné s projektovým registrem `materials.py`. Obecné postupy EN 1995-1-1 a požární kombinace EN 1990/EN 1991-1-2; u konečného posudku použít příslušnou platnou národní přílohu.
