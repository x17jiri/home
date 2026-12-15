# Vaznice bez sloupků – požární situace

Interní početní podklad, přepočteno 14. 12. 2026 pro aktuální polohy krokví. **Průřezy obou chráněných vaznic vyhovují při výpočtovém odstranění všech sloupků a nosného působení sedel.** Výsledek platí při zachování ochrany vaznic a jejich stávajících zděných podpor. Nejde o samostatný průkaz R15 celé střechy, podhledu ani překladu pod podporou.

Výpočet: `.venv-roof3d/bin/python pbr_purlin_post_loss.py`. Podrobná data, reakce, kombinace a otisk zdroje jsou v `build/house2/pbr_purlin_post_loss.json`. Běžný model, IFC ani výkresy tento skript nemění. Kontroly: `.venv-roof3d/bin/python -m unittest test_pbr_purlin_post_loss`.

## Konstrukce a odstraněné podpory

- Dvě vaznice **180 × 260 mm, C22**, z jednoho kusu, délka včetně přesahů 9,39 m. Žádné kloubové nastavování nad sloupky ani nad vnitřní stěnou.
- Zachovaná uložení v osách Y = **0,120 / 5,370 / 8,870 m**: přední štít, vnitřní příčná nosná stěna a zadní štít. Rozpětí jsou **5,25 a 3,50 m**.
- Odstraněny všechny sloupky, sedla, vzpěry, jejich vazby, kontaktní pružiny a základové podpory. Odstraněné sloupky nejsou ani pomocnými referencemi pro průhyb.
- Ponechána tíha obou sedel jako zavěšené zatížení vaznic v původní poloze. Jejich tuhost ani podpůrná funkce se nezapočítává.
- Krokve, kleštiny a příčné spojovací trámy podle skutečného modelu domu. Experimentální příčný trám při každé krokvi není použit.

## Zatížení a materiál

Stálá plošná hmotnost střešních vrstev je převzata z nastavení simulátoru: **150 kg/m² skutečné šikmé plochy**. Použita je po celé střeše, bez experimentálního zmenšení na 1/3 nad vaznicemi a za pozednicemi. Vlastní tíha modelovaného dřeva je přidána zvlášť, při 450 kg/m³ a g = 10 m/s². Hmotnost vrstev musí zahrnovat skutečné krytiny, izolace, podhled, rošt a příslušenství.

Pro tuto kontrolu se uvažuje **G + 0,20 S**, kde charakteristické střešní zatížení sněhem činí **1,50 kN/m² vodorovného průmětu**. Součinitel 0,20 představuje záměrně ponechanou častou hodnotu sněhu; kontrola tedy nespoléhá na nulový kvazistálý sníh v nízké nadmořské výšce. Nejde o trvalou kombinaci 1,35G + 1,50S. Střecha je rozdělena na čtyři sněhové oblasti (uliční/zahradní × východní/západní) a vyšetřeno všech 16 stavů jejich zatížení nebo odlehčení. Navíc jsou vyčísleny samostatné citlivostní případy G + plný sníh, včetně nesouměrností.

Vaznice jsou **po celých 15 minut účinně chráněné**: průřez se neodečítá o zuhelnatění. Pro C22 je použito fm,k = 22 MPa, fv,k = 3,8 MPa, fc,0,k = 20 MPa a E0,05 = 6 700 MPa. Postup požární kontroly: kfi = 1,25, γM,fi = 1,0, kmod,fi = 1,0, tedy **fm,d,fi = 27,5 MPa** a **Efi = 8 375 MPa**. Gfi = 1,25 × (2/3) Gmean = 525 MPa. Nepoužívá se příznivější Emean = 10 000 MPa ani dotvarování za dobu požáru.

## Kontroly a výsledky

Přepočet je proveden dvakrát: s příčně posuvnými uloženími krokví na pozednicích a s jejich příčným pevným zajištěním. Z obou se pro závěr použije méně příznivý výsledek; nespoléhá se tedy na příznivé rámové působení pevně držených krokví.

| Kontrola, obálka obou vaznic a sněhových stavů | Posuvné pozednice | Pevné pozednice |
|---|---:|---:|
| Ohyb kolem hlavní osy | 18,278 kNm | 3,859 kNm |
| Ohyb kolem vedlejší osy | 1,471 kNm | 0,949 kNm |
| Využití při kombinaci ohybů a osové síly, včetně stability | **36,58 %** | **9,38 %** |
| Využití při kombinaci smyku a kroucení | **32,98 %** | **14,28 %** |
| Největší průhyb vzhledem ke spojnici skutečných podpor | **16,54 mm** | **1,59 mm** |
| Největší svislá reakce na vnitřní nosné stěně, pro jednu vaznici | **39,23 kN** | **13,98 kN** |
| Největší svislá reakce na jednom štítovém uložení | **18,83 kN** | **9,36 kN** |

Samotná únosnost plného průřezu při ohybu kolem hlavní osy je **55,77 kNm**. Nejde o porovnání pouze této jediné osy: v uvedeném využití jsou současně zahrnuty oba ohyby a konzervativní osová tlaková síla. Součinitel km je záměrně 1,0. Klopení je kontrolováno bez příznivého mezilehlého zajištění, na celé délce 9,39 m, s přídavkem 2h pro zatížení na horním okraji; vychází kcrit = 1,0. Osový vzpěr je obdobně kontrolován na celé délce a v obou osách; osová síla je zde zanedbatelná.

Smyk je posouzen s kcr = 0,67. Konzervativně se lineárně sčítají obálky obou smyků a kroucení, i když jejich extrémy nemusí nastat současně. Pro kroucení je použit dolní odhad průřezového modulu 0,20b²h, bez příznivého součinitele kshape. Využití je tedy přísnější než izolovaná kontrola samotné svislé posouvající síly.

Průhyb 16,54 mm nastává při sněhu na uliční polovině a odlehčené zahradní části. Pro rozpětí 5,25 m je L/300 = 17,50 mm, ale tato provozní mez sama o sobě není kritériem R15. Při dodatečné citlivostní kombinaci G + plný sníh dosahuje využití chráněných průřezů nejvýše **55,0 %** a průhyb až **26,08 mm** (s požární tuhostí). To není posouzení možnosti odstranit sloupky za běžného provozu: zde nebyla použita běžná ULS kombinace, její pevnostní součinitele ani dlouhodobý průhyb.

Relativní odchylka globální rovnováhy sil a momentů je nejvýše **3,6 × 10⁻¹⁰**. Samostatný test porovnává solver, orientaci průřezu, reakce, ohyb a průhyb se známým analytickým řešením dvoupolového spojitého nosníku.

## Rozsah závěru a podpora nad otvorem

**Početně je doložena únosnost chráněných průřezů obou vaznic bez sloupků.** Podmínkou je zachování tří zděných uložení a jejich zajištění proti pootočení. Není započten přínos sloupků, sedel ani dodatečných příčných trámů oproti domu.

Východní vaznice P1 v X = 3,10 m přitom předává reakci do zdiva **nad velkým otvorem mezi kuchyní a obývacím pokojem**, který má X = 1,995 až 4,620 m. Uložení druhé vaznice P2 je blízko ostění dalšího otvoru. Tento model považuje stěnu za tuhou podporu; **neprokazuje únosnost překladu, zdiva nad otvorem, ostění ani jejich kotvení**. Pro jejich kontrolu je potřeba převzít obálku reakcí uvedenou výše, společně s ostatními zatíženími, nikoli zaměnit podporovou reakci za únosnost překladu.

Samostatně zůstávají montáž a nosné připojení podhledu, použitelnost jeho ochranné klasifikace, těsné napojení kolem sloupků, konkrétní spoje a uložení, případné zářezy a celková stabilita ostatních prvků krovu. Ztráta podpory je uvažována kvazistaticky, bez rázu. Závěr není automatickým schválením všech těchto detailů ani potvrzením celé věty „nosná funkce krovu nebude narušena“.

## Zdroje postupu

- EN 1995-1-2:2004, zejména §2.3 a §4.2 (požární vlastnosti a účinný průřez): https://www.phd.eng.br/wp-content/uploads/2015/12/en.1995.1.2.2004.pdf
- Swedish Wood, *Design of timber structures*, vol. 2, 2022, tab. 3.3 a kapitoly o ohybu, stabilitě a smyku: https://www.swedishwood.com/siteassets/5-publikationer/pdfer/sw-design-of-timber-structures-vol2-2022.pdf
- FIN EC, popis kontroly klopení podle EN 1995-1-1: https://www.geo5software.com/help/finec/en/lateral-torsional-buckling-01/

Jde o podklad pro statika/PBŘ. Konečné normové posouzení musí použít příslušné vydání ČSN a jeho národní přílohu; tato kontrola nemění samostatně normový základ projektu.
