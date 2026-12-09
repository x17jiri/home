# Elektro – pracovní podklady a rozhodnutí

## Aktivní návrh – 8. 12. 2026: LG a 3×32 A

Na pokyn stavebníka nahrazujeme Mitsubishi sestavou LG HU071MR U44 + HN091MR NK5 z cenových důvodů. Původní důvod přechodu na třífázový Mitsubishi (omezení zátěže jedné fáze) zůstává historickou poznámkou; nově je přijat jednofázový LG a hlavní jistič 3×32 A. Předchozí výpočty a zdroje níže nejsou aktuálním výběrem.

LG databook 2022 MFL66101127: PDF s.5 vnitřní rozměry / 8 l / 2×3 kW / přívod 4 mm²; s.8 kompatibilita PHLTA, PHRSTA0 a PHDPC; s.14 charakteristika čerpadla; s.35 maximum při −15/W40 5,83 kW, COP 2,06, při −15/W55 5,32 kW; chladicí tabulka HU071MR A30/W7 7,23 a A35/W7 7,00 kW. Nezapočtený vnitřní objem hydroboxu je pokryt 10l rezervou expanze. Přídavná topná expanze 8 l, celkem16 l. Pitná expanze zůstává DD25.

Akustika: katalog61 dB(A), tichý58, nikoli certifikovaná maxima všech režimů. Návrhová nejistota +3 dB dává denní64/noční61. Noc22–06 tichý režim, dodávka musí dodržet emisní obálku; nejistota není výrobní garance výkonu v tichém režimu. Propagace zahrnuje i další3 dB pro odrazy, oddělené od zdrojové nejistoty. Noční výkony výrobce nejsou doloženy samostatnou tabulkou; omezený3kW dohřev zůstává dostupný.

Přijaté řízení: LG SW2 #6 ON / #7 OFF (poloviční3kW dohřev). CN_EXT Simple operation, rozepnuto OFF. Vstup5–12 V DC pouze bezpotenciálovým kontaktem, nezavádět230 V, kabel max10 m dle návodu. Priorita nejprve odloží2,5kW patronuL1, potom celý zdroj; při povoleném zdroji je dohřev dostupný. Objem51 l splňuje20 l požadovaných s elektrickým dohřevem, nesmí se zaměnit za80 l pro zdroj bez dohřevu.

Výrobní podklady a kontrolní součty jsou v manufacturer_data/lg/sources.json. Technické přílohy přepočítány z aktuálního IFC; návrhové domácí rezervy (trouba3,5kW, myčka/pračka/kuchyň2,3kW) se nepřevádějí bez podkladů na nižší proudy z orientační tabulky stavebníka. Libovolný souběh všech maxim se32 A negarantuje.


Tento soubor není součástí vydávané technické zprávy. Aktualizace 7. 12. 2026.

## Koordinace půdorysných přívodů – 4. 12. 2026

- Přívod venkovního Mitsubishi přesunut k aktuální poloze jednotky u východního uličního rohu. Trasa sleduje východní stěnu suterénu a končí na zadní hraně skříně; poloha se odvozuje ze skutečného obalu jednotky.
- Přízemí: vlastní pevné přívody hydroboxu BH1 (400 V) a jediné dolní patrony TV (230 V, 2,5 kW). Obecný koupelnový okruh následně zjednodušen na dvojzásuvku u umyvadla a u dveří; čtyři dřívější zásuvky u zařízení a na schodišťové straně byly odstraněny. Hydrobox má výkonový přívod BH1 a napájení elektroniky/čerpadla přes venkovní jednotku S1/S2/S3; patrona TV vlastní přívod a FCU společný okruh. Pasivní buffer přívod nepotřebuje. Čísla FA jsou společná s rozvaděčem.
- Suterén: vlastní přístupná zásuvka HERU u skříně v S.04, mimo obecný suterénní zásuvkový obvod. [Östberg – HERU 100 T EC](https://fsp.ostberg.com/products/4984/heru-100-t-ec/?lang=en) výslovně uvádí dodání s vidlicí; schéma rozvaděče proto tento okruh zobrazuje jako zásuvkový. Deaktivace elektrického dohřevu a bilanční hodnoty se nemění.
- Inventář zůstává 35 obvodů: všechny tři doplněné půdorysné přívody již měly vlastní řádky rozvaděče. Nejde o nové duplicitní okruhy.
- Řídicí vazby lze popsat samostatným zapojovacím schématem a označit jejich trasy a koncové body v půdorysech. Měření proudů, řízení priorit, oddělovací relé a stykače patří do schématu rozvaděče; vazby na FTC a ostatní koncová zařízení musí být dohledatelné i mimo rozvaděč. Funkční zadání je v ELE a VYT-05; konkrétní zapojení není touto úpravou výkonových tras doplněno.

**Odložení detailů řízení – pokyn investora 4. 12. 2026:** podrobná schémata, volba přístrojů a rozkreslení řídicích kabelů včetně proudových priorit se dopracují ve fázi provádění. Pro povolení se zachovává popis funkce a energetické předpoklady v ELE/VYT, zejména omezení BH1 na 3 kW a odkládání zátěží při hlavním jističi 3×25 A; systém se ze záměru nevypouští. Jde o výklad rozsahu přílohy č. 1, D.1.2 [vyhlášky 131/2024 Sb.](https://www.zakonyprolidi.cz/cs/2024-131), která požaduje základní technologický popis a schematické rozmístění zařízení. Podrobná prováděcí dokumentace rodinného domu je oddělena v § 7 odst. 2 / příloze č. 9. Výkresy svorek, relé a jednotlivých signálových vodičů zde nepovažujeme za samostatný nedostatek povolovacího stupně.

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

Nesoudobý součet návrhových zatížení včetně 0,10 kVA pro ČOV je **31,51 kVA**; kapacita přívodu 3×25 A přibližně 17,32 kVA. U provozní bilance VZT je předpokladem deaktivovaný dohřev. Tyto hodnoty se nevykládají jako trvalý odběr.

Proudové hodnoty kompresoru 8 A a záložního ohřívače 4,33 A na fázi jsou maxima, nikoli odhad běžného provozu. Orientační ztráta domu 4,51–4,90 kW při −15 °C a katalogový COP 2,29 odpovídají asi 1,97–2,14 kW elektrického příkonu, tj. při účiníku blízkém 1 asi 2,84–3,09 A na fázi před pomocnými odběry. Jde pouze o odhad s COP převzatým z jiného zatížení, nikoli změřenou part-load křivku; nelze jím nahradit maximální proud při dimenzování kabelů. Ustálené prostorové vytápění podle této bilance nevyžaduje při −15 °C záložní odporový ohřev; jeho skutečné spínání závisí na nastavení a dalších režimech.

Investor přijal 3×25 A s tímto rozdělením, běžnou soudobostí a automatickým odkládáním patrony TV/tepelného zdroje. Domácí spotřebiče se neodpojují ani automaticky neřadí do fronty. Návrh neslibuje neomezený souběh všech maxim. Při opakovaných provozních výpadcích investor zvažuje žádost o zvýšení na 3×32 A; změna vyžaduje souhlas distributora a ověření instalace. Podrobné provozní příklady jsou ponechány zde, nikoli jako dlouhá diskuse v oficiální zprávě.

| Kontrolní stav | L1 [A] | L2 [A] | L3 [A] |
|---|---:|---:|---:|
| Součet všech maxim v navrženém nastavení | 43,35 | 40,88 | 52,62 |
| Maximum TČ + BH1, bez patrony a vaření | 16,54 | 14,07 | 14,94 |
| Maximum TČ + patrona, bez BH1 a vaření | 12,21 | 9,74 | 21,48 |
| Deska + trouba; tepelný zdroj a patrona odloženy | 19,43 | 16,96 | 17,83 |
| Předchozí stav + myčka | 19,43 | 26,96 | 17,83 |
| Všechny odsouhlasené domácí špičky; zdroj a patrona odloženy | 29,43 | 26,96 | 27,83 |

Kromě řádku se všemi maximy příklady obsahují společně osvětlení 0,30 kVA, FCU 0,30 kVA, lednici 0,30 kVA, HERU 1,6 A, rezervu ČOV 0,10 kVA na L2 a ostatní běžný odběr celkem 0,60 kVA rovnoměrně mezi fázemi. Nejde o normové součinitele soudobosti. Ani odložení vytápění nemůže zaručit všechny maximální domácí odběry současně.

## Půdorysy a rozvaděč

Samostatné obvody trouby, myčky, lednice a pračky navazují na společnou kabelovou stoupačku, nikoli na obecné zásuvkové smyčky. Obecné zásuvky myčky, lednice a pračky byly nahrazeny samostatnými vývody. Předpokládané výkonové přívody TČ, hydroboxu a patrony byly ve schématu již dříve; přesné jištění, ochrany, kabely a řídicí zapojení jsou stále k dopracování podle TODO ELE-2/ELE-3.

Hydrobox má půdorys X 5,560–5,920 m, Y 1,195–1,725 m. Původní obecná zásuvková trasa na X 5,890 m procházela jeho půdorysem. Nová trasa obchází jednotku z pokojové strany s odstupem 80 mm, servisní zásuvka je na této obchozí trase. Také odbočka na druhou stranu schodišťové stěny jednotku obchází. Je to kontrola koordinace kresby; nenahrazuje určení koupelnových zón a montážních výšek.

## Koupelna – podklady k bezpečnostní kontrole, 4. 12. 2026

Potvrzeno investorem: pevné panely a zavírací dveře sprchového koutu. Zbývá výška panelů a dveří, poloha a výška pevných výtoků/hlavice a případná ruční hadice. Půdorysné odstupy obalů z IFC jsou FCU–sprcha přibližně 223 mm, zásobník–sprcha 145 mm a hydrobox–sprcha 540 mm; **nejde o normové bezpečné vzdálenosti ani průkaz vyhovění**. Výškový obal hydroboxu je 1,36–2,16 m nad hotovou podlahou. Výšky zásuvek dosud nejsou stanoveny jednotlivě; obecná věta o zásuvkách 400 mm ve zprávě neurčuje vhodné osazení u umyvadla.

**Aktualizace 6. 12. 2026:** V koupelně zůstává jediná dvojzásuvka u umyvadla; investor potvrdil spodní hranu 1200 mm nad hotovou podlahou, mimo umývací prostor. Hydrobox, TUV a buffer byly přemístěny do chodby; staré odstupy z 4. 12. výše se na současný půdorys nevztahují. Výška panelů/dveří a poloha výtoků či ruční hadice sprchy dosud nejsou stanoveny.

- [ČAS – náhled ČSN 33 2000-7-701 ed. 3:2025](https://csnonlinefirmy.agentura-cas.cz/html_nahledy/33/521575/521575_nahled.htm): české převzetí HD 60364-7-701:2024, souběh s edicí 2 do 6. 12. 2027; ověřit úplné znění, opravy a národní podmínky.
- [IEC 60364-7-701:2019 – veřejný náhled SIST](https://preview.sist.si/sist-preview/23637/b686a82d669541109302676be8ecd23b/IEC-60364-7-701-2019.pdf): 701.3.4 zahrnuje integrované dveře do pevné přepážky, při posuzování se uvažují zavřené. Podle 701.30.101 může být nutné posoudit dosah za přepážkou v půdorysu i výškově, pokud je nižší než příslušná zóna; pouhý údaj „uzavřený kout“ neuzavírá kontrolu. 701.415.1.101 řeší doplňkovou ochranu RCD ≤30 mA, 701.531.2.101 její kompatibilitu se zatížením. Podklad IEC není samostatným průkazem splnění českých dodatků.
- [ČAS / TNK 22 – ruční sprchová hadice, 16. 7. 2026](https://dap.agenturacas.gov.cz/PPV/Detail?guid=114f6642-a260-44b6-9500-95b8dc7e8da2): pro aktuální edici 3/Opr.1 musí být důsledky používání odnímatelné hadice vyhodnoceny v protokolu vnějších vlivů. Nestačí automaticky převzít půdorysný kruh od ilustračního symbolu.
- [Reverso Bath – výrobní montážní návod MIU.REBATH.013.21](https://www.zymbo.eu/_files/ugd/660ecb_13dda927951c44368263ff006b3bb4d6.pdf): potvrzuje IPX4; před konečným posouzením osazení použít návod skutečně dodávané verze (návrh odkazuje na MIU.REBATH.015.22). Samotné IPX4 není obecné povolení k instalaci v libovolné zóně.

**Dohledané krytí zařízení – 4. 12. 2026:**

- Reverso Bath BT400: **IPX4**, doloženo výše uvedeným výrobním návodem. Hodnota sama nepotvrzuje libovolnou polohu v koupelně.
- Dražice TJ 6/4" – 2,5 kW v zásobníku Quantum: **IP44**, výslovně v tabulce 1 na str. 6 [aktuálně odkazovaného návodu výrobce](https://lang.dzd.cz/en/component/phocadownload/category/140-en-140-topna-jednotka-tj-6-4?download=1437:manual-tj-6-4-screw-mounted-heating-unit). Krytí se vztahuje na sestavenou elektrickou topnou jednotku s krytem a přívodem; nejde o krytí celého pasivního zásobníku. Návod požaduje správné uzavření krytu a orientaci kabelové průchodky dolů. Starší podklady s IP45 se nepoužívají pro zvýšení deklarovaného krytí současně zvolené verze.
- ERSF-YM9E: **IPX0 uvádějí produktové katalogy, výrobní potvrzení pro přesnou evropskou variantu se nepodařilo dohledat**. [Cebeo – produktová data pro EAN 5051467014647](https://www.cebeo.be/catalog/nl-be/products/mitsubishi-electric-warmtepomp-ecodan-hydro-box-split-ersf-ym9e-bh%3D9-expansievat-omkeerbaar-7812010) výslovně uvádí IPX0; stejný údaj je v katalozích Sonepar a Clim+. Jde o předběžnou katalogovou informaci, nikoli nově potvrzený výrobní údaj. Prověřený servisní návod Mitsubishi OCH815C a výrobní produktový list pro PUZ-SWM80YAA / ERSF-YM9E hodnotu IP neuvádějí v dostupném textu. Nezaměňovat údaje jiného provedení ERSF-NM6E za potvrzení ERSF-YM9E. Hydrobox nelze ve zprávě označit IPX4.
- Pro světlo, vypínač a obě zásuvky není vybrán konkrétní výrobek, proto jejich skutečné krytí zatím nelze potvrdit. Výběr naváže na zóny a konkrétní expozici vodě.

**Další koordinační údaj z návodu Dražice:** verze 2 a 2,5 kW jsou podle str. 5 dodávány s 2,5m kabelem a vidlicí. Samostatný obvod FA14 a řízení stykačem zůstávají potřebné; konečné zakončení přizpůsobit dodanému přívodu (např. samostatná řízená zásuvka, pokud je přípustná v daném místě). Z nynějšího schématického čtverečku nelze dovozovat povolení k odstranění vidlice nebo změně výrobku. Zásuvka by náležela FA14, nikoli obecnému koupelnovému okruhu.

Při kontrole zahrnout také umývací prostor podle ČSN 33 2130, výšky přístrojů a ochranné pospojování podle skutečných cizích vodivých částí. Zatím nebyla změněna dispozice ani prohlášena za bezpečnostně ověřenou.

Rozvaděč je výslovně doplněn do TODO jako ELE-9: kontrola základního přívodu, hlavního vypínače, ochranných vodičů/PEN, SPD a koncepce nadproudových/proudových ochran. Podrobné schéma relé a proudových priorit zůstává prováděcím detailem odloženým dle ELE-2.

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

**Aktuální koncepce od 6. 12. 2026:** přednostní uchycení J1 na komín s prostorovou rezervou pro standardní izolační podpěry délky 1030 mm. Výkres vymezuje referenční odstup přibližně 1000 mm a převýšení 1800 mm nad dokončenou hlavicí; nejde o předepsanou hodnotu s ani konečnou kotevní sestavu. Zachován přímý S5 na již připravený východní vývod zemniče a čtyři rohové svody. Záložní varianta používá systémově izolovaný jímač a svod HVI odpovídající třídy. Konečný výpočet a volba sestavy jsou prováděcí koordinací; příprava kotvení se určí před provedením komína. Podrobnosti a podklady jsou v oddílu z 6. 12. 2026 níže. Starší rozměry 500/1300 mm jsou historií.

**Historie – původní návrh do 4. 12. 2026:** obvodové a hřebenové vedení AlMgSi Ø 8 mm, obtok komína a čtyři rohové svody. J1 byl samostatný oddálený jímač, 2 m nad korunou, 1,2 m od pláště, asi 4,30 m od krytiny. Následující hodnoty 1,894 / 1,712 m a 1,054 m patří tomuto původnímu návrhu; aktuální rozměry a výsledky jsou v závěru tohoto dokumentu a v regenerovaném geometrickém souboru.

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

## Varianta přímého svodu od J1 a uchycení na komín – 4. 12. 2026

Stavebník zvolil doplnění vedení z uzlu u paty J1 přímo po bližší (východní) střešní rovině k okapu a dále po fasádě na společný základový FeZn zemnič. Stávající střešní propojení zůstává. Zvolený východní boční vývod je v ose stěny zahradních pokojů, přibližně 0,40 m podélně od průmětu osy komína; tento posun se provede pod terénem. Varianta je zapracována do zdrojů výkresů hromosvodu a základů a do technické zprávy ELE.

`lightning_chimney_options.py` vytváří `cache/lightning_chimney_options_20261204.json`. Používá geometrii posledního výkresu LPS, včetně snímku a hashe vstupu. Nový samostatný přímý svod má od výšky koruny k nejnižšímu zemniči trasu asi 16,0 m; samostatný plnoproudový vzduchový odhad je tedy asi 0,64 m.

Pro předběžné porovnání propojených sítí skript navíc řeší **odporovou síť s odpory úměrnými délkám vodičů**, společnou ideální úrovní zemniče a proudem vloženým u paty J1. Společný úsek tyče po korunu nese plný proud. Pro boční mezeru 0,40–0,50 m vychází orientační vzduchová hodnota u koruny přibližně 0,33–0,34 m se čtyřmi svody a 0,24–0,25 m s přímým pátým svodem. Tyto hodnoty jsou **citlivostní srovnání, nikoliv doložená požadovaná vzdálenost podle ČSN EN 62305**. Výpočet neobsahuje vzájemné indukčnosti, přechodové děje, rozdíly potenciálů zemniče ani skutečnou polohu a pospojování oceli v komínu. Konzervativní původní kontrola se tím nenahrazuje. Zkontrolována bilance proudu, uzlové rovnice a energetická bilance odporové sítě.

Stávající místní geometrická metoda s koulí R = 45 m dává pro tyč 0,40 / 0,50 m od pláště minimum vrcholu 0,943 / 1,047 m nad modelovanou korunou. S hypotetickým přesahem krycí desky 100 mm na každou stranu vychází 1,072 / 1,175 m; výška desky zde není přidána. Jde o geometrická minima bez montážní rezervy, s dosavadní společnou nízkou referenční rovinou. Prostor pro konečné kovové ukončení a nejvyšší bod komína bude nutné převzít ze skutečné sestavy.

Mechanické upevnění na komín je možné řešit systémovými izolačními vzpěrami, s ověřením kotev a zatížení větrem. **Vzduchová hodnota s se nerovná délce vzpěry.** DEHNiso používá km = 0,7: pro s = 0,40 / 0,50 m je potřeba alespoň 0,571 / 0,714 m účinné izolační délky, navíc s ohledem na koncové kovové díly a skutečné vzdálenosti. Například nominální 530mm držák má izolační délku 445 mm, tj. ekvivalent asi 0,312 m vzduchu. Výšku vrcholu přepočítat podle skutečně zvoleného bočního odsazení, přesahů a ukončení komína.

Zdroje: [DEHN – princip uzlové analýzy](https://blitzplaner.dehn.de/en-EN/calculation-separation-distance-using-nodal-analysis), [DEHNiso – km, celkové a účinné izolační délky](https://www.dehn-international.com/cs-CZ/store/f/295531/distan-n-dr-ky-dehniso-7f114bc6). Výztuž komína, kovové ukončení, oplechování a trasu svodu je nutné řešit jako jednu sestavu; výpočtové zmenšení odstupu není souhlas s vypuštěním výztuže.

### Historie zapracovaného provedení – 4. 12. 2026 (nahrazeno koncepcí z 6. 12.)

- Odstup J1 od pláště 0,500 m; vrchol nejméně 1,300 m nad nejvyšší částí dokončené hlavice. V aktuálním modelu je délka od krytiny 3,094 m. Při vyšším ukončení komína musí růst i vrchol jímače.
- J1 je uchycen ke komínu dvěma výškově oddělenými izolačními konzolami. Jejich zakreslení je dispoziční schéma, nikoli výběr konkrétního výrobku, prokázání izolace nebo statické posouzení.
- Nový S5 vede přímo od paty J1 k východnímu okapu, kde se připojí k obvodovému vedení, a po fasádě na společný zemnič. Použije stávající východní boční vývod v ose stěny zahradních pokojů; podélný posun 0,400 m je pod terénem vně stěny. Poloha vývodu je společná pro půdorys základů a výkres LPS.
- R45: dosah ve výšce koruny 1,257 m, potřebný dosah k nejvzdálenějšímu rohu tělesa 1,020 m. Vyhoví i půdorysný přesah hlavice 100 mm na každou stranu (potřeba 1,140 m), bez přidané výšky hlavice. Nejde o kompletní prostorovou kontrolu všech prvků.
- Původní celotrasový plnoproudový screening ukládá s = 0,978 m a **pro 500 mm nevyhovuje**. Nová přímá trasa od vrcholu k zemniči včetně přizpůsobení bočnímu vývodu má plnoproudový odhad 0,706 m. Ani ten nepotvrzuje 500 mm. Geometrický výstup proto výslovně ukládá `network_calculation_required`; citlivostní odporová studie se nepoužívá k udělení vyhovujícího normového výsledku.
- Zpráva a poznámky výkresu požadují dimenzování izolačních podpěr podle výpočtu s pro skutečnou síť a koordinaci kovových částí komína/střechy. K realizaci zbývá tento výpočet a výběr odpovídající kotevní sestavy. Úprava z 1,20 m na 0,50 m tento úkol neuzavírá.

Regenerovány pouze výkresy `hromosvod`, `found` (včetně zdrojových SVG u PDF) a zpráva ELE. Jednotkové kontroly zahrnují R45, trasu pátého svodu, napojení na správný vývod a zachování nevyhovujícího plnoproudového screeningu.

## Stručné zadání koupelny pro DSP – 6. 12. 2026

Na přání investora je zpráva stručná: obsahuje spodní hranu jediné dvojzásuvky 1200 mm nad hotovou podlahou, umístění mimo umývací prostor a zakázané zóny, vhodné krytí zařízení, RCD ≤30 mA a odkaz na pospojování. Podrobnosti skutečné zástěny a výtoků zůstávají koordinačním údajem pro provádění. Zpráva netvrdí, že proběhlo úplné zónové ověření. Hydrobox, TUV a buffer jsou uvedeny v chodbě. Aktualizovány odkazy na koupelnovou normu ed. 3 včetně změn/oprav a ČSN 33 2130 ed. 4; nejde o úplný audit ostatních převzatých norem a předpisů.

## Návrhové osazení rozvaděče – 6. 12. 2026

Na pokyn investora doplněny všechny vývody místo prázdných polí. Zůstává 35 obvodů a dosavadní číslování FA/WL. Hydrobox FA13 i patrona TV FA14 jsou v 0.04. Přívod CYKY-J 4×16 mm², hlavní jistič před elektroměrem 3×25 A charakteristiky B, hlavní vypínač QM01 63 A/3P. Všechny obvody mají explicitní fáze; dříve dohodnuté fáze velkých spotřebičů jsou zachovány. Vedení a ochrany jsou návrhovým zadáním pro DSP, nikoli výpočtem skutečných instalovaných délek.

- Světla: B10, CYKY-J 3×1,5, vlastní RCBO typu A/30 mA pro každý obvod.
- Běžné zásuvky včetně trouby/myčky/pračky/patrony: B16, CYKY-J 3×2,5. Lednice B10. Dlouhá společná suterénní trasa B16 a 3×4 mm².
- FCU: B10 a 3×1,5; HERU: B10 a 3×2,5, dimenzováno i pro katalogový přívod při ponechaném zákazu elektrického dohřevu. Pro FCU, HERU a pračku zvolen RCBO typu F/30 mA s ohledem na jednofázovou elektroniku/měniče. Je to návrhová volba, nikoli tvrzení, že každý z výrobců vyžaduje právě typ F.
- Varná deska, garážová třífázová zásuvka a dohřev hydroboxu: B16, CYKY-J 5×2,5, RCBO typu A/30 mA, spínaný N. Varná deska podle dohodnuté bilance využívá L1/L2; L3 je pro její přívod rezervní. Dohřev je nadále omezen na BH1 3 kW.
- Venkovní TČ: C16/3P, CYKY-J 5×2,5 a samostatný FI35 40 A/4P typu B/30 mA. Typ B je konzervativní projektová volba pro třífázový měnič; nevyvozuje se z pouhého označení jističe „B“. Před tímto vývodem není společný chránič typu A/AC. Výrobcem doložené 16 A je proud jištění, charakteristika C je návrhová volba.
- Jističe a RCBO: Icn nejméně 10 kA. Konečné zkratové poměry, úbytky, uložení/seskupení kabelů, tepelná zatížitelnost a vypínací podmínky se ověří podle skutečného provedení; neprohlašuje se selektivita všech stupňů jištění. Ponechána prostorová rezerva rozvaděče nejméně 25 %; přesný výrobek rozvodnice a detail ovládacích stykačů/relé zůstávají prováděcí koordinací.
- Schéma nyní rozlišuje přívodní PEN, rozdělení na N/PE, vstupní N před ochrannými přístroji a samostatné N každého vývodu za jeho ochranou. N se nevede z kabelu přímo na společnou přípojnici za chrániči. PE se nespíná. Jde o jednopólové schéma: spojení žil na osu vývodní čáry představuje kabelový svazek, nikoli fyzické spojení L, N a PE.

Podklady pro volbu ochrany:

- [OEZ – světelné obvody a samostatné 30mA ochrany podle ČSN 33 2130 ed. 4](https://www.oez.cz/files/editor_source/PDF-ke-stazeni/Aktuality-clanky/2026/Prakticke-rady-pro-rozvodnice-v-domovnich-instalacich_Svetelne-obvody.pdf).
- [Eaton – typy proudových chráničů](https://www.eaton.com/cz/cs-cz/markets/residential/typy-proudovych-chranicu.html): rozlišení A/F/B, typ B pro aplikace s třífázovými měniči.
- [Eaton – aplikační příručka, kapitola 3.10](https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/circuit-breakers/xpole-rccb/cz/eaton-RCD-proudove-chranice-prirucka-2017-cs-cz.pdf): volba F pro jednofázové měniče a B pro třífázové, koordinace svodových proudů.
- Jištění Mitsubishi 16 A a příkonové meze z dříve uvedeného Data Book Ecodan v6.0; výběr ochrany se při dodávce zkoordinuje s aktuálním návodem přesně dodaného provedení.

Regenerován pouze `rozvadec` a PDF zprávy ELE. Podrobné schéma řízení a proudových priorit nebylo rozšířeno; zůstává odloženo na provádění podle dohody investora.

## Prostorová rezerva a záložní řešení J1 – 6. 12. 2026

Stavebník požaduje obecné zadání pro povolení, přednostní montáž na komín a proveditelnou zálohu bez přesunu komína. Podrobné dimenzování ponechat provádění. Před vyzděním komína však určit přípravu kotvení a případného zpevnění podle výrobce komína; nevhodné kotvení lze nahradit podepřením ze střešní nosné konstrukce. Dlouhé konzoly a přibližně čtyřmetrový jímač nelze považovat za staticky ověřené jen podle obrázku. Izolační podpěry pro holý jímač a kompletní sestava HVI jsou dvě odlišné varianty.

- **Standardní podpěry:** v dohledaném hotovém sortimentu DEHNiso s držákem tyče a upevňovací deskou je nejdelší varianta **106123, DIDH 16 1030 BP V2A GFK**. Celková délka 1030 mm, účinná izolační délka 945 mm, km = 0,7; ekvivalentní vzduchová vzdálenost je proto **0,6615 m**, nikoli 1,03 m. Český distributor EMAS ji nabízí na objednávku. Nejde o tvrzení, že jde o absolutně nejdelší držák na trhu nebo kompletní schválenou sestavu pro náš komín.
- **Referenční geometrie:** odstup 1,000 m, vrchol 1,800 m nad dokončenou hlavicí, délka od modelované krytiny **3,957 m**. Místní R45 dosah na koruně **1,715 m**, potřeba k rohu tělesa **1,513 m**, při hypotetickém přesahu hlavice 100 mm potřeba **1,628 m**. Výškový přesah se vždy vztahuje k nejvyšší části skutečné hlavice. Nejde o úplnou prostorovou kontrolu střechy a okolí.
- **Výpočet s zůstává prováděcí úlohou:** původní plnoproudový screening celé dlouhé trasy dává 1,032 m; samostatná přímá trasa dává **0,716 m**. Ani tato hodnota sama nepotvrzuje podpěru s ekvivalentem 0,662 m. Dělení proudu skutečnou sítí může požadavek snížit, ale není zde doloženo normovým výpočtem. Stav modelu zůstává `network_calculation_required`; původní odporová studie se nepoužívá jako důkaz splnění.
- **Záloha HVI:** například HVI power long má podle výběrového listu ekvivalentní vzduchovou vzdálenost do **0,90 m**, pro základní uspořádání LPS III/IV s jedním svodem maximální délku **22,5 m**, oblast koncovky **1,8 m** a minimální poloměr ohybu **270 mm**. Náš konzervativní součet od vrcholu jímače po základový vývod je **17,892 m**, tedy menší než 22,5 m. To je prostorová/délková rezerva pro věrohodnou záložní variantu, **nikoli potvrzení kompletní sestavy HVI**. Zvolit celý systém včetně podpůrné trubky, koncovky, vyrovnání potenciálů, izolovaných podpěr a návaznosti na ostatní střešní vedení. Koncovku nesmí přemostit holé propojení k hřebeni; vedení musí zůstat v ochranném prostoru jímačů. Detail současné holé soustavy tedy nelze pouze doplnit kusem izolovaného kabelu.
- **Další oddělená cesta:** při potřebě lze vést další přímou větev po protější střešní rovině na již zakreslený západní boční vývod FeZn ve stejné ose. Západní vývod je v základech připraven; šestý svod zatím není předepsán ani započten jako stejný díl proudu. Nová trasa vyžaduje přepočet s a koordinaci střechy/fasády.
- **Silnější vodič není spolehlivá záloha pro s:** sníží stejnosměrný odpor, avšak u bleskového impulzu rozhoduje také indukčnost a geometrie celé sítě. Dva vodiče vedle sebe nelze automaticky považovat za dvě nezávislé cesty nebo jimi prostě půlit s. Preferovat prostorově oddělenou krátkou trasu nebo systémově izolovaný svod.

Podklady (interně, nevkládat webové odkazy do vydávané zprávy):

- [DEHN – standardní držáky, rozměry a materiálový faktor](https://www.dehn.de/de-DE/store/f/295531/dehniso-distanzhalter).
- [EMAS – česká nabídka 106123, na objednávku](https://www.emas.cz/drzak-izol-na-stenu-1030mm-rd16).
- [DEHN – výběr vodičů HVI a mezní délky](https://www.dehn.cz/sites/default/files/media/files/letak_snadny_vyber_vodicu_hvi_2023.pdf).
- [DEHN – kontrolní seznam instalace HVI](https://www.dehn-international.com/sites/default/files/media/files/checklist-for-hvi-installation-fb2848_0.pdf).
- [DEHN – vedení svodů a paralelní proudové cesty](https://blitzplaner.dehn.de/en-EN/installation-down-conductors), [uzlová analýza](https://blitzplaner.dehn.de/en-EN/calculation-separation-distance-using-nodal-analysis).

Regenerován pouze výkres `hromosvod` (včetně zdrojového SVG u PDF) a zpráva ELE. Jedenáct jednotkových kontrol prošlo; nový případ ověřuje místní ochranu koruny i s půdorysným přesahem 100 mm a zachování neuzavřeného síťového výpočtu. Výkres byl vizuálně zkontrolován.


## Vyčištění předpisů a převzatých pasáží zprávy – 6. 12. 2026

Aktualizována pouze zpráva ELE a její PDF. Odstraněny zrušené předpisy a nepříslušné odkazy na zdravotnické prostory, průmyslové provozy a nouzové osvětlení. Identifikace vodičů odkazuje na 60445 ed. 6, rozvodnice na 61439-1 ed. 3 a 61439-3 ed. 2, nadproudy na 4-43 ed. 3, uzemnění na 5-54 ed. 3. Ponechána skutečně platná starší vydání (např. 4-42 ed. 2); čísla edic se nepřepisovala plošně. Právní předpisy jsou citovány ve znění pozdějších předpisů. U norem platí společný požadavek na platné změny a opravy včetně 5-52/Z4 a oprav koupelnové normy a 5-53.

Zrušena duplicitní tabulka vnějších vlivů se starými čísly článků 33 2000-3 a plošným CA1 pro dům s dřevěnými částmi krovu. Pro povolovací stupeň ji nahrazuje stručné zadání podle skutečných prostředí; podrobné určení zůstává prováděcí koordinací. Venkovní zásuvky/krabice/přístroje vystavené stříkající vodě mají návrhové minimum IP44 (původně rozporné IP43). Tím se neuděluje obecné povolení k umístění přístroje do libovolné koupelnové zóny. Výchozí revize, odborné práce, značení a předání popsány stručně; zachovány odborné kontroly a návaznost na PBŘ. Podrobné normové texty nejsou tímto redakčním úkonem plně technicky přezkoušeny.

Ponechána bilance a její fáze, 3×25 A, vybavení rozvaděče, proudové priority, umístění zařízení a koncepce LPS z předchozího kroku. Úhel k vrcholu jímače se podle pokynu investora nevkládá do dokumentace. Webové zdroje zůstávají pouze zde:

- [PSP – zákon 250/2021 Sb., zrušení vyhlášky 50/1978 Sb.](https://www.psp.cz/sqw/sbirka.sqw/sbirka.sqw?cz=250&r=2021).
- [e-Sbírka – NV 190/2022 Sb.](https://e-sbirka.gov.cz/sb/2022/190), [NV 194/2022 Sb.](https://e-sbirka.gov.cz/sb/2022/194), [odpady 541/2020 Sb.](https://e-sbirka.gov.cz/sb/2020/541).
- [MMR – aktuální požadavky na výstavbu, novela účinná 1. 7. 2026](https://mmr.gov.cz/cs/ministerstvo/stavebni-pravo/pravo-a-legislativa/novy-stavebni-zakon/vyhlasky/novela-vyhlasky-c-146-2024-sb-%2C-o-pozadavcich-na-v).
- [ČAS – 4-43 ed. 3](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=519213), [ukončení ed. 2 dne 23. 8. 2026](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=86830), [stále platná 4-42 ed. 2](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=89952).
- [ČAS – konsolidovaná 5-51 ed. 3+Z1+Z2](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=513609), [5-52 ed. 2/Z4:2026](https://csnonline.agentura-cas.cz/DetailZmeny.aspx?k=523843).
- [ÚNMZ – 5-54 ed. 3/Z2 ve Věstníku 5/2023](https://unmz.gov.cz/wp-content/uploads/Vestnik-5-23.pdf).
- [ČAS – 61439-1 ed. 3](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=514341), [61439-3 ed. 2](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=522032), [60445 ed. 6](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=514840).
- [ČAS – 33 2000-1 ed. 2](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=83182), [33 2000-7-713](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=504249), [7-701 ed. 3 se změnou a opravou](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=521575).
- [ČAS – 5-53 ed. 3/Opr. 1:2026](https://seznamcsn.agentura-cas.cz/soubory/opravy/33/515910/Zmeny/522254.pdf), [vyjádření k revizím 33 2000-6 ed. 2](https://dap.agenturacas.gov.cz/PPV/Detail?guid=af5af293-0f91-43f5-8f88-6761ade4e798).

Starší zápisy o nedoplněných hodnotách vývodů a fází v tomto pracovním souboru popisují tehdejší stav: od doplnění rozvaděče 6. 12. 2026 má všech 35 vývodů fáze, jištění, kabely a ochrany. K dopracování zůstávají uvedené detaily provádění.

Ověření exportu: PDF je A4, 11 stran; text zkontrolován na odstraněné citace a nové odkazy, stránkování a tabulky vizuálně zkontrolovány. Porovnáním s výchozím zdrojem ověřeno zachování celé bilance/ochran, funkční koordinace vytápění a koncepce jímače. Kontrola rozdílů nehlásí chyby formátování.


## Jediný společný přívod sporáku – 6. 12. 2026

Investor upřesnil původní záměr: jeden pětivodičový přívod do prostoru sporáku pro varnou desku i troubu. Předchozí samostatný vývod trouby byl dodatečným předpokladem návrhu, nikoli požadavkem investora. Aktuální řešení nahrazuje starší zápisy o 35 vývodech a rezervní L3 u desky.

- Jeden pevný připojovací bod, CYKY-J 5×2,5 mm², L1–L3 + N + PE, společný jističochránič B16/3P+N, A/30 mA. V horním půdorysu černý čtvereček a červená přívodní trasa; samostatná zásuvka a modrá trasa trouby odstraněny.
- Přednostní záměr je kombinovaný sporák. Konkrétní zakončení nebo rozdělení v připojovací krabici zkoordinovat se zvolenými spotřebiči a jejich návody. Jeden společný vícefázový obvod se společným N se nezaměňuje za nezávislé obvody se samostatnými chrániči. Podrobné svorkové zapojení není požadováno pro tento stupeň.
- `cooker` má nyní v rozvaděči druh pevného třífázového přívodu a fáze L1–L3; samostatný obvod `oven` odstraněn. Inventář má **34 aktivních vývodů**. Následující číslování FA/WL/FI se posunulo; proto byly regenerovány horní i suterénní elektrické půdorysy a rozvaděč. Dřívější napájecí vývody v přízemí mají stejná čísla, jejich půdorys se neregeneroval.
- Výkonová rezerva **10,5 kW** se nemění: výpočet nadále rozlišuje složky `hob` 7 kW na L1/L2 a `oven` 3,5 kW na L3, aby nezmizel výkon trouby ani nedošlo k jeho dvojímu započtení. Jsou to složky téhož přívodu, nikoli dva okruhy. Skutečné vnitřní rozdělení podle konkrétního výrobku. Nesoudobý součet zůstává **31,41 kVA** a proudové priority se nemění.
- Zpráva ELE uvádí jeden společný vývod a společnou výkonovou položku; opraveno označení chrániče TČ na FI34. Ponechána ostatní zařízení a jejich ochrany.

Příklad systémového příslušenství pro případ samostatných přístrojů: [BACHMANN – kitchen connection box](https://www.bachmann.com/ocs/en-global/bm/kitchen-connection-box-2556-p/), [Schneider/Merten – krabice se dvěma výstupy pro desku a troubu](https://www.se.com/de/de/product/MEG1010-9019/herdanschluss-und-geräteanschlussdose-up-mit-2-ausgängen-und-steckklemmen-polarweiß/). Existence výrobku není sama o sobě ověřením konečné instalace a pokynů vybraných spotřebičů.

Ověření: 14 jednotkových testů prošlo, včetně jediné pevné přípojky, absence samostatného vývodu trouby, kompletní mapy fází a zachování třífázové výkonové bilance. Regenerovány pouze dotčené půdorysy, schéma a zpráva ELE.

Výstupy byly zkontrolovány i ve výsledných PDF: 34 vývodů FA01–FA34, chránič TČ FI34, přípojka sporáku FA21 a odstraněný samostatný kabel trouby. Půdorysný popis přípojky je zkrácen na FA21, specifikace je v poznámkách. Bilance zprávy má společnou položku 10,50 kW a součet 31,41 kVA; SVG mají platnou XML strukturu.


## Společné světelné obvody podlaží – 7. 12. 2026

Investor navrhl spojit osvětlení buď pro celý dům, nebo podle podlaží. Zvolena varianta po podlažích: při poruše se neodstaví veškeré osvětlení domu. Dřívější jeden obvod na místnost/větev byl důsledkem převodu kreslených větví na samostatné vývody, nikoli nezbytností kvůli příkonu LED.

| Klíč / obvod | Rozsah | Fáze |
|---|---|---|
| ground-lighting / FA01 | 1.NP, vstupní podesta, schodiště a jeho mezipodesta | L1 |
| upper-lighting / FA09 | Místnosti 2.NP, bez světla schodišťové mezipodesty | L2 |
| basement-lighting / FA17 | S.01 až S.05 | L3 |

Každý obvod má vlastní jističochránič B10/1P+N typu A/30 mA a vedení CYKY-J 3×1,5 mm². V půdorysech zůstávají dosavadní růžové trasy a ovládání; nová poznámka je výslovně označuje jako větve společného podlažního obvodu, nikoli samostatné jištěné okruhy. Rozdělení do krabic a podrobnosti provedení se dopracují při montážní koordinaci. U schodišťových vypínačů se nemíchají N jeho obvodu s N osvětlení horních místností.

Počet světelných obvodů klesl z 15 na 3; celkový počet aktivních vývodů z 34 na **22**. Spotřebičové vývody zachovány včetně jediného společného přívodu sporáku. Nová čísla: hydrobox FA07, patrona FA08, sporák FA13, HERU FA20 a venkovní TČ FA22/FI22. Zpráva, rozvaděč a všechny tři elektro půdorysy používají stejné číslování. Zdroje fázových přiřazení jsou opět přesně množinou aktivních vývodů.

Bilanční rezerva osvětlení se nemění: 0,30 kVA, po 0,10 kVA na každé fázi. Jde o konzervativní rezervu, nikoli výběr konkrétních 10W světel nebo světelnětechnický výpočet. Při provádění se zohlední zapínací proudy LED zdrojů a zatížitelnost spínacích prvků. Nesoudobý součet 31,41 kVA, ostatní fázová přiřazení a proudové priority zůstávají stejné.

Podklady k ochranám: [OEZ – světelné obvody v domovních instalacích, 2026](https://www.oez.cz/files/editor_source/PDF-ke-stazeni/Aktuality-clanky/2026/Prakticke-rady-pro-rozvodnice-v-domovnich-instalacich_Svetelne-obvody.pdf), zejména samostatná 30mA ochrana každého světelného obvodu a typ A, nikoli povinnost samostatného obvodu každého svítidla. [ČAS – vyjádření k 5.2.9](https://dap.agenturacas.gov.cz/PPV/Detail?guid=03a7c8be-7d56-4723-9118-7bcf6628580a) potvrzuje doplňkovou ochranu všech koncových světelných obvodů. Webové odkazy zůstávají interní; do oficiální zprávy nevkládány.

Ověření aktualizace 7. 12.: prošlo 15 cílených testů. Výsledné PDF rozvaděče obsahuje FA01–FA22 a FI22; všechny tři půdorysy obsahují správná čísla světelných i spotřebičových obvodů. PDF byly vizuálně zkontrolovány, zdrojové SVG mají platnou XML strukturu a kontrola rozdílů nehlásí chyby formátování. Regenerovány pouze čtyři výkresy ELE a technická zpráva.


## Rezerva pro budoucí hlavní jistič 3×32 A – 7. 12. 2026

Investor požaduje zachovat nynější 3×25 A a připravit instalaci tak, aby případné 3×32 A nevyžadovalo nové sekání a výměnu navrženého přívodu RE–RD. Stav připojení ani současné řízení se touto přípravou nemění. Do ELE 2.3.1 doplněna výslovná návrhová rezerva; poznámka je i v rozvaděči.

- Již navržený CYKY-J 4×16 mm² a hlavní vypínač 63 A mají předpoklad použitelnosti i pro 32 A. Při provádění se vedení ověří po korekcích podle skutečného uložení, délky, úbytku a vypínacích podmínek. PEN Cu 16 mm² se nemění. Přesná délka přívodu dosud není doložena; 50 m je návrhový horní předpoklad.
- Nově výslovně předepsána ověřená sestava rozvodnice RD InA ≥40 A, hlavní proudové přípojnice/rozvodné bloky ≥63 A a vnitřní propoje/svorky odpovídající 32 A při oteplení celé sestavy. Samotný vypínač 63 A by nedokládal takovou zatížitelnost sestavy.
- FI22 40 A zůstává s jištěním větve TČ C16; příkon TČ ani jištění jednotlivých vývodů se nezvětšují. F001 zůstává v mezích výrobce (maximální předjištění 160 A gL/gG, předpokládaná HDS 3×50 A). Není tím prokázána selektivita celé soustavy ani skutečný stav přípojky.
- Před současnou montáží ověřit kapacitu stávajícího HDV, vnitřních propojů, svorek, vypínače a měřicího uspořádání RE. Tuto existující část nelze potvrdit jen z našich výkresů; návrh požaduje její připravenost, nikoli nepravdivé prohlášení již provedené fyzické kontroly. Budoucí navýšení je smluvní změna schvalovaná distributorem a vyžaduje příslušné ověření změny instalace.
- Měření proudů je již zadáno 0–50 A. Nastavitelné meze zachovávají rezervy vůči jmenovitému proudu: odložení patrony In−2 A (23/30), odložení zdroje In−1 A (24/31), návratová mez In−4 A (21/28). Časy 1 s, další 2 s, 120 s stabilní rezervy a minimálně 10 minut odstavení zdroje a přičítání 12,35 A/fázi + oddělené rezervy patrony 10,9 A na L3 se nemění. Hodnoty 32 A jsou návrhovým nastavením po schválené změně, nikoli nynějším provozním nastavením nebo zárukou nevypnutí jističe při libovolném souběhu.
- VYT nadále popisuje aktuálních 3×25 A. Při skutečném přechodu aktualizovat jeho nastavení společně s ELE; BH1 3 kW, zablokovaná BH2 a zákaz elektrického dohřevu HERU se automaticky neruší.

Orientační kontrola kabelu (nikoli normový výpočet skutečné instalace): výrobní tabulka SKB/KONEKA pro CYKY 4×16 uvádí R20 =1,175 Ω/km, katalogovou zatížitelnost 80 A na vzduchu /105 A v zemi pro příslušné referenční podmínky. Tyto proudy nelze bez korekcí přenést na chráničku v konkrétní trase. Při konzervativní teplotě vodiče 70 °C a αCu =0,00393/K vychází R70 =1,4058875 Ω/km. Pro 50 m a 32 A je odporový úbytek symetrické třífázové soustavy √3·I·R·L =3,896 V, asi 0,974 % ze 400 V. Při jednofázovém zatížení a návratu přes stejně velký PEN je 2·I·R·L =4,499 V, asi 1,956 % z 230 V. Nezapočtena reaktance, svorky ani část před RE; požadavek do 2 % se musí ověřit pro skutečnou délku. Malá rezerva v krajním 50m jednofázovém případu není důvodem slibovat neomezenou délku.

3×32 A poskytuje přibližně 22,17 kVA proti 17,32 kVA při 3×25 A (+28 %). Stávající výpočet souběhu všech dohodnutých domácích špiček při odloženém tepelném zdroji a patroně dává 29,43/26,52/27,83 A, tedy pod 32 A; součet všech maxim včetně tepelného zdroje a patrony 43,35/40,45/52,62 A nad 32 A zůstává. Změna proto zlepšuje provozní rezervu, ale není důkazem libovolné soudobosti.

Podklady uložené pouze v pracovních poznámkách:

- [SKB/KONEKA – CYKY, tabulka 4×16 a teplotní rozsah](https://koneka.cz/cz/products/cyky-4).
- [SALTEK – FLP-12,5 V/3 S, maximální předjištění](https://www.saltek.eu/cs/product/print/98).
- [EG.D – připojovací podmínky NN od 1. 1. 2026](https://www.egd.cz/sites/default/files/2026-01/egd_pripojovaci_podminky_nn_01_01_2026_0.pdf), zejména kap. 11, 19.1 a přehled činností na konci dokumentu. Zvýšení bez změny typu měření připouští ponechání některých částí stávajícího uspořádání, ale vyžaduje odpovídající technické provedení a výpis z revizní zprávy. Není zárukou schválení každého stávajícího pilíře.

Regenerována pouze zpráva ELE a schéma rozvaděče; ostatní půdorysy, vývody a fáze se neměnily.

Ověření rezervy 32 A: dva cílené testy schématu prošly, včetně zachování současného označení 3×25 A a viditelnosti poznámky rezervy v hranicích stránky. Zkontrolován text a vzhled výsledného schématu a stran 4–5 zprávy; příprava na 32 A, InA ≥40 A, přípojnice ≥63 A a budoucí meze 30/31/28 A jsou ve výsledných PDF. Kontrola rozdílů bez chyb.


## ČOV – samostatný obvod, 8. 12. 2026

Doplněn FA23/WL23, L2, B10/1P+N, typ A, 30 mA, CYKY-J 3×2,5 mm². Vývod je přidán na konec seznamu, aby se neměnily značky stávajících obvodů ani FI22 tepelného čerpadla. Dmychadlo je součástí dodávky ČOV; umístění zůstává obecné jako v původním projektu (ochranný box poblíž ČOV, případně na fasádě), bez zakreslení pevné polohy nebo nové půdorysné trasy. Rezerva 0,10 kVA je v bilanci i ve všech provozních stavech, ČOV se neodkládá proudovými prioritami vytápění. Nový nesoudobý součet 31,51 kVA nahrazuje starší hodnoty 31,41 kVA v historii níže/uvedené dříve. Regeneruje se pouze rozvaděč a zprávy ELE a IS01.


## Návrat k LG a samostatná trouba — 8. 12. 2026

Stavebník z cenových důvodů vybral návrat k **LG HU071MR U44 + HN091MR NK5**, případně s hlavním jističem 3×32 A. Předložená tabulka fází je návrhem k posouzení, nikoli výčtem všech spotřebičů. Vydané části VYT a základní výpočet zatím popisují Mitsubishi; převod všech profesí je samostatnou koordinovanou revizí, nikoli pouhou záměnou názvu.

LG Engineering Product Data Book 2019 pro HU071MR uvádí maximum 15,7 A a Peak Control 14 A. Novější LG databook2021 opakuje Peak Control 14 A, jmenovité proudy 6,3/6,9 A a jistič 20 A; 13 A ve stejné tabulce patří velikosti 5 kW. Do předběžné kontroly použito konzervativně15,7 A; nevykládat údaj Peak Control jako ověřený libovolně nastavitelný limit 13 A. Hydrobox má samostatný jednofázový dohřev 3+3 kW, katalogově 25 A, který není obsažen v proudu venkovní jednotky. Při ponechání jen 3 kW by šlo přibližně o 13 A; způsob a funkční podmínky omezení se musí přenavázat z Mitsubishi na LG. Samostatná patrona TV 2,5 kW přidá přibližně10,9 A. Základní dokumentace zatím není přepnuta na 32 A ani na nové LG kontakty.

Při ostatních hodnotách z tabulky stavebníka a HERU 1,6 A namísto 1 A vyjdou mezisoučty **29,0 /26,3 /34,0 A**, bez běžných zásuvek, osvětlení, FCU, ČOV a elektrických ohřívačů. Ani tyto hodnoty nepředstavují běžný trvalý provoz. Nová tabulka neslibuje neomezený souběh na 3×32 A. Výkon trouby 13 A je předpoklad stavebníka; dosavadní 3,5kW návrhová rezerva znamená přibližně 15,2 A a zůstává, dokud nebude výkon spotřebiče nebo návrhové omezení změněno.

**Schválená samostatná změna nyní provedena:** původní společný přívod sporáku rozdělen. FA13/WL13 varná deska, L1/L2, CYKY-J 5×2,5, B16/3P+N, A/30 mA, L3 rezervní. Nový FA24/WL24 trouba, L1, CYKY-J 3×2,5, B16/1P+N, A/30 mA. Každý vlastní N za chráničem. Ostatní čísla včetně FA22/FI22 pro současné TČ a FA23 pro ČOV zachována. Horní elektro, rozvaděč a zpráva ELE aktualizovány; celkem 24 obvodů. Při dosavadních návrhových příkonech se nemění součet 31,51 kVA, pouze fáze trouby a samostatné jištění. Předchozí pokyn ke společnému sporáku je touto změnou nahrazen.

Primární/manufakturní podklady a číselné zadání: `manufacturer_data/lg_hu071mr_hn091mr_electrical.json`. LG oficiální leták uvádí pro −15 °C/W40 tabulkový výkon 5,83 kW včetně odmrazování, proti současné orientační ztrátě 4,50 kW. To není nové ověření všech režimů, hydrauliky a akustiky. Je třeba přenavázat napájení, řízení priorit, příslušenství, expanzi, chladivové vedení, montážní rozměry a hluk; změnu předat PENB/PBŘ.
