# Podklady a regenerace zprávy D.2.2-03

Interní podklad, 14. 12. 2026; nepatří do vydávaného balíku.

## Generování

```bash
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/foundation-matplotlib .venv-roof3d/bin/python roof_report_calculations.py
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/foundation-matplotlib .venv-roof3d/bin/python roof_heb_check.py
.venv-pdf/bin/python roof_report.py
```

První příkaz vyžaduje aktuální obálku vaznic v
`build/house2/purlin_check/results.json`. Pokud neodpovídají kontrolní součty,
nejprve spustit `.venv-roof3d/bin/python purlin_check.py`. Publikace kontroluje
aktuálnost geometrie, výpočtových zdrojů a použité obálky; neregeneruje IFC.

Oficiální PDF a editovatelný Markdown/SVG jsou v D.2. SO01. Podrobný JSON
včetně všech reakcí je v `build/house2/roof_report/results.json`. Model domu
ani volby simulátoru se těmito příkazy nemění.

## Zatížení krokve 135 kg/m²

Na pokyn stavebníka se prosté pole krokve posuzuje pro 135 kg/m² a výpočtovou
šířku 1,00 m. Tato kombinace je pro aktuální rozteče obhajitelná: největší
skutečná zatěžovací šířka je 0,95 m. Konzervativní lokální součet plné šikmé
skladby je 141,73 kg/m² při hypotetické rozteči 1 m, ale pro skutečný nejvíce
zatížený pruh vychází **134,7245 kg/m** včetně jedné kontralatě. Limit
135 kg/m je tedy těsně dodržen. Vlastní tíha krokve je přičtena zvlášť.

Tento závěr nesmí být zaměněn za obecný součet vrstev ≤135 kg/m² při skutečné
rozteči 1,00 m. Výpočtový příkaz tuto situaci hlídá a při překročení limitu
skončí chybou. Snížení tíhy není další samostatnou rezervou pro FVE.

Použity stejné horní pracovní předpoklady jako v `roof_loads.py`: krytina
60 kg/m², kamenná vata 60 kg/m³, Fermacell 1200 kg/m³, dřevo 450 kg/m³,
doplňky 3 kg/m²; plných 400 mm vaty bez odpočtu objemu krokví a plné šikmé
opláštění. U vodorovného podhledu je jeho tíha na jednotku šikmé plochy
nižší. Zdroje hmotností jsou v [roof_loads_sources.md](roof_loads_sources.md).

## Vaznice a otlačení

Pro vaznice a obálku skutečných reakcí se ponechává 150 kg/m². Použity
obě varianty příčného uložení krokví a 64 nezávislých sněhových vzorů.
Otlačení krokví není založeno pouze na reakci 6,82 kN z izolovaného pole:
prostorový rám dává u pozednice reakci až přibližně 21,19 kN.

Posouzení otlačení používá skutečný nebo výslovně požadovaný minimální
kontakt a účinnou délku podle EN 1995-1-1 6.1.5. Pro šikmo zatíženou krokev
se uplatní vztah 6.2.2 pro tlak pod úhlem ke vláknům, kc,90 = 1,5 pro
diskrétní podporu. U současných rozpětí a přesahů je splněna podmínka 2h;
podél krokve se nezvětšuje kontaktní plocha. U pozednice na souvislé podpoře
kc,90 = 1,25; u vnějších přesahů se tento součinitel neuplatní. Na pozednici
a vaznici pod krokví je po směru vláken účinná délka 80+30+30 mm. Vnější
krokve jsou od konců pozednice vzdáleny dost pro toto zvětšení.

Při samotné tíze se i v otlačení vyhledává rozhodující využití s nižším
kmod = 0,6. U vaznic se na podporách používá kc,90 = 1,0. U sedla nad
sloupkem je skutečný kontakt 160×160 mm, účinná plocha v sedle 160×220 mm.
Požadavek na souvislý kontakt vaznice–sedlo délky 300 mm je konstrukční
podmínkou; kapacita nepočítá s roznosem na celou délku sedla 1500 mm.

Otlačení dřeva nepředstavuje posouzení místně zatíženého Porfixu/VPC ani
překladů pod vaznicemi. Vyšší obálkové reakce jsou výslovně uvedeny pro
navazující kontrolu svislých konstrukcí.

## Rozsah a zdroje

Zpráva shrnuje dílčí kontrolu krokve v poli a průřezů vaznic při tíze a sněhu.
Není důkazem celkového zavětrování, všech zářezů, spojů nebo kotev při větru.
Nezávazné varianty dalších příčných trámů či zděné rozpěry nebyly do modelu
ani do zprávy přidány jako již zvolené provedení.

- [Swedish Wood – Design of timber structures, Volume 2 (2022)](https://www.svenskttra.se/siteassets/5-publikationer/pdfer/sw-design-of-timber-structures-vol2-2022.pdf): tabulka 3.3, EN 338 C22; kapitoly 3, 5.2, 6, 7.1 a 9 – součinitele, otlačení, úhel síly a průhyby.
- [InfoGraph – Timber checks EN 1995-1-1](https://download.infograph.de/man_en/en1995_timber_checks.pdf): doplňková interakce smyku a kroucení podle DIN/OENORM. Použita bez příznivého kshape, viz [purlin_check.md](purlin_check.md).
- [roof_permit_checks.md](roof_permit_checks.md): dohodnutý rozsah povolovacího stupně a návaznosti.

Testy: `.venv-roof3d/bin/python -m unittest test_roof_report -q`.
Obsahují nezávislý dvouuzlový MKP výpočet krokve, hlídání skutečné zatěžovací
šířky, možnost rozhodujícího samotného stálého zatížení a nepoužití
součinitele souvislé podpory na přesahu pozednice.

## Původní kontrola HEB180 – archiv čísel před změnou 14. 12. 2026

`roof_heb_check.py` používá delší HEB180 v 0.03: světlost 3,480 m,
uložení 100 mm, výpočtové rozpětí 3,580 m mezi středy uložení,
celková délka 3,680 m. Sloupek POST1.1 je vzdálen 2,910 / 0,670 m
od podpor. Souřadnice se odvozují z aktuálních konstant domu; nepouští IFC.

MSÚ reakce se přebírá z ověřené obálky `roof_report/results.json`:
43,8986 kN při ULS_110110, posuvné příčné uložení krokví. MSP se řeší
znovu pro 64 vzorů a obě varianty, protože jednostranné kontakty sedel
nedovolují spolehlivě zpětně rozložit MSÚ reakci na G a S superpozicí.
MSP maximum je 30,9330 kN při SLS_110110. Celá tíha sloupku a sedla
je už součástí reakce. Výsledky i všechny MSP reakce jsou v
`build/house2/roof_report/heb_results.json`, včetně kontrolních součtů.
Po změně pouze průřezové kontroly lze použít `roof_heb_check.py --reuse-service`;
kontroluje shodu geometrie i zdrojů rámového výpočtu.

Navíc ocel 51,2 kg/m, betonová výplň (180×180 mm minus 65,25 cm² oceli)
při 25 kN/m³ a konzervativní celý stropní pás 280 mm: 3,28 kN/m² MIAKO,
15 mm omítky při 18 kN/m³, 60 mm potěru a 10 mm povrchu při 22 kN/m³,
30 mm kročejové vlny při 0,6 kN/m³. Užitné zatížení 3,0 kN/m².
Pás obsahuje šířku HEB a obě 50mm mezery k MIAKO; koncové reakce MIAKO
na HEB nepůsobí, protože trámy běží rovnoběžně. Koncové přesahy 50 mm
za osami podpor jsou tíhově konzervativně rozpočteny do rozpětí.
Beton není spolupůsobící, nezvyšuje I, W ani únosnost. Žádné odpočty
souběhu sněhu a užitného zatížení. gk = 2,6112 kN/m, qk = 0,840 kN/m.

S235, E=210 GPa, γM0=γM1=1,0; tabulkové Iy=3831 cm⁴, Wel,y=425,6 cm³,
Iz=1362 cm⁴, It=42,16 cm⁴, **Iw=93,75×10⁹ mm⁶ = 9,375×10⁻⁸ m⁶**,
Av,z=20,24 cm². Ohyb pružně, žádná plastická rezerva. HEB bez dodatečných
vzpěr ve volném poli; koncové vidlice jsou požadovaným detailem. Pro
klopení konzervativní obálka C1=1, C2=2, zg=90 mm (horní pásnice),
kz=kw=1, křivka b s αLT=0,34, použit elastický W také v λLT a Mb,Rd.
Tím se nepřisuzuje žádná neověřená příčná tuhost stropu.
Mcr=118,88 kNm, χLT=0,6501, Mb,Rd=65,02 kNm, využití 44,0 %.

Stojina: ČSN EN 1993-1-5, kap. 6, hw=152 mm, tw=8,5 mm,
tf=14 mm. Konzervativně kF=2 pro vnitřní i koncové zatížení; skutečné
kF jsou větší. Pro vnitřní kontakt ss=160 mm, m2 zapnuto při λF>0,5.
Na konci ss=100 mm, c=0, minimum tří mechanismů; v prvním členu se
bere ss=0, tedy i případ omezeného kontaktu při rotaci. FRd=496,97 /
313,31 kN. ηF+0,8ηM=0,3705≤1,40; ηF≤1. Smyk je pod polovinou
Vpl,Rd, ohyb se jím nesnižuje. Štíhlost stojiny nevyžaduje smykové
boulení. Nezapočítán příznivý účinek zálivky a kořenových náběhů.

Nosník: MEd=28,63 kNm (28,6 % pružné únosnosti), VEd=44,35 kN
(16,1 %). Přesný průhyb z integrace Macaulayovy funkce s nalezením
nulových sklonů po obou stranách břemene, přičtena horní mez smykového
průhybu (součet oddělených maxim). MSP = 3,0596 mm proti L/300=11,9333 mm;
bez dotvarování oceli i konečný pružný průhyb 3,0596 mm. Bez sedání zdiva.
Patní dřevo sloupku 160×160 mm, tlak rovnoběžně s vlákny 1,715 MPa proti
12,308 MPa. Sloupek musí přenášet sílu pevnou podložkou přímo do pásnice,
nikoli přes plovoucí podlahu.

Reakce 16,88 / 44,35 kN; průměrný tlak pod menší úložnou plochou
180×100 mm je 2,46 MPa. **Únosnost Porfixu/VPC a roznášecích podkladů
není touto ocelovou kontrolou doložena**; tlak a reakce jsou vstupem
pro následující kontrolu zdiva. Požární stav řeší PBŘ samostatně.
Kratší HEB se na pokyn stavebníka zatím neposuzuje.

Podklady (odkazy zůstávají mimo oficiální zprávu):

- [ArcelorMittal – profily 2023/4, HE B](https://sections.arcelormittal.com/repository2/Sections/Sections_MB_ArcelorMittal_FR_EN_DE_V2023-5.pdf).
- [Stahlwerk Thüringen – HE, rozměry a statické charakteristiky](https://www.stahlwerk-thueringen.de/wp-content/uploads/2025/06/SWT-HE-Details.pdf).
- [JRC – Commentary and worked examples to EN 1993-1-5](https://eurocodes.jrc.ec.europa.eu/sites/default/files/2021-12/EUR22898EN.pdf), kapitola 6: místní příčné zatížení stojiny.
- [SCIA – Lateral torsional buckling](https://help.scia.net/19.1/cs/pvt/steelcodechecktb/en/lateral_torsional_buckling.htm), tvar výrazu Mcr s bodem působení zatížení.

Doplněné testy: nezávislý dvouuzlový MKP nosník s mimostředným břemenem,
středový limit, zrcadlová symetrie a započtení součinitele místního boulení.


## Aktuální volba – čtyři stropní HEB160, 14. 12. 2026

Stavebník zvolil HEB160 pro oba nosníky pod sloupky a oba okrajové nosníky
schodišťových otvorů (strop nad 1.PP a nad 1.NP). Dva samostatné HEB180
pod mezipodestou zůstávají HEB180; nejde o tyto čtyři stropní nosníky.

Delší HEB160: S235, Iy=2492 cm⁴, Wel,y=311,5 cm³, Av,z=17,59 cm²,
Iz=889,2 cm⁴, It=31,24 cm⁴, Iw=47,94×10⁹ mm⁶. gk=2,4181 kN/m,
MEd=28,318 kNm (38,7 %), VEd=43,782 kN (18,3 %), Mb,Rd=47,519 kNm
(59,6 %). MSP i konečný pružný průhyb 4,5535 mm. Uložení je stále
100 mm; reakce 16,314 / 43,782 kN, tlak pod pásnicí 160×100 mm 2,736 MPa.
Zdivo a roznášecí bloky nejsou tímto průřezovým výpočtem doloženy.
Kratší průvlak a dva okrajové nosníky nyní mají HEB160 v modelu, ale
jejich volba není samostatným prohlášením o provedeném statickém výpočtu.

Sdílené vlastnosti HEB100 až180 jsou nyní ve `steel_profiles.py`;
`roof_heb_check.py` odvozuje profil, tíhu, tuhosti a místní tlak podle
zvoleného rozměru. `roof_heb160_check.py` zůstává reprodukovatelným
srovnáním všech pěti velikostí a ověřuje shodu vybrané velikosti s vydanou
zprávou. Platí generovací příkazy z úvodu souboru.

MIAKO polohy jsou zachovány: kolem průvlaků pod sloupky vzrostly mezery
50→60 mm; na zahradní straně obou schodišťových HEB 50→70 mm. Přední
hrany schodišťových HEB a délky jejich uložení jsou zachovány; osy pod
sloupky i středy průřezů ve výšce stropu zůstávají na místě.

Úprava mění jen ocelové části mimo model krovu. Opakování všech rámových
výpočtů nebylo nutné: úplná geometrie rámu (všechny prvky, průřezy, kontakty,
podpory a zatěžovací šířky) byla porovnána před/po a je identická. Vstupy
krokve, audit tíhy vrstev i všechny kontroly dřevěného otlačení jsou také
identické, zdroje rámových výpočtů beze změny. Doloženo v
`build/house2/roof_report/heb160_roof_cache_reuse_proof.json`, původní data
jsou vedle jako `*_before_heb160.json` a původní zdroj domu jako
`house2_before_heb160.py`. U navazujících změn domu tato výjimka neplatí;
kontrolní součty opět vyžadují nový výpočet nebo stejně doloženou shodu.
