# Okna, dveře a dřevěné přesahy – kontrola sálání

**12. 12. 2026. Výpočtový podklad pro PBŘ.** Střešní plášť se podle přijaté výjimky nezadává jako celá požárně otevřená plocha. Posuzují se otvory a odhalené části přesahů. Jde o výpočet sálání pro níže vymezené zdroje, nikoli samostatné úplné nebo autorizované PBŘ.

## Geometrie a návrhový požár

- Přesah za hotovou fasádu: okap 390 mm, štít 165 mm.
- Deset otvorů je převzato z aktuálního IFC. Jejich zatížení je pᵥ = 40 kg/m².
- Šest svislých okrajových profilů vychází z geometrie 22 modelovaných prken a lemovacích prvků. Profily jednotlivých stran a střešních sklonů jsou nahrazeny jejich konvexními obálkami. Červené lemování je také zahrnuto jako hořlavé; jeho případná nehořlavost se nevyužívá.
- Spodní povrch pokrývá celý půdorys přesahů mimo hotové fasády. Je veden po dolní obálce objemu střechy, odvozené od roviny vnitřního podhledu a vodorovného okapového řezu. Nejde o tvrzení, že zde v modelu či stavbě existuje Fermacell. Jde o náhradní plně sálající spodní uzavření; mezery mezi krokvemi ani dutiny nepřinášejí snížení.
- Celková plocha okrajových a spodních zdrojů je **29,36 m²**. Její skutečné prostorové polohy a normály jsou zachovány; celé štítové trojúhelníky ani svislé plochy od okapu po hřeben se jako zdroje nepřidávají.
- Návrhový tok všech zdrojů je **101,87 kW/m²**, stejný jako u plně otevřeného otvoru při pᵥ = 40 kg/m². Nejde o naměřenou vlastnost konkrétního dřeva nebo o výpočet doby prohoření prken.
- Dodatečná zátěžová varianta zvyšuje pouze tok přesahů na **150,00 kW/m²**. Nejde o novou normovou klasifikaci.
- Všechny zdroje se uvažují současně při jedné společné výšce příjmu. Sčítají se jednotlivé horní meze přes natočení svislé přijímací plochy. Není uplatněno stínění domem, krytinou, terénem ani opěrnou zdí nebo omezení na výšku konkrétního sousedního okna.

## Půdorysná obálka při 18,5 kW/m²

Vzdálenosti od hotových fasád zahrnují vnější numerický přídavek **0,20 m**. Pro porovnání se stejnou sítí a přídavkem je uveden také výpočet samotných otvorů; není to změna vstupních rozměrů oken.

| Směr od domu | Pouze otvory | Otvory + přesahy | Zátěžová varianta |
|---|---:|---:|---:|
| Východ | 0,00 m | **1,17 m** | 1,54 m |
| Západ / vstup | 2,02 m | **2,29 m** | 2,47 m |
| Ulice | 3,27 m | **3,58 m** | 4,35 m |
| Zahrada | 2,81 m | **4,23 m** | 4,93 m |

## Vztah k okolí

| Varianta | Přesah mimo vlastní parcely | Průnik do sousedních budov |
|---|---:|---|
| Návrhová | 0,00 m² | Žádný |
| Zátěžová | 0,00 m² | Žádný |

| Sousední dům | Mezera k návrhové obálce | Mezera k zátěžové obálce |
|---|---:|---:|
| Parcela 102 | 12,93 m | 12,56 m |
| Parcela 107 | 3,30 m | 3,12 m |

**Výsledek:** obě posuzované obálky se vejdou na vlastní parcely a neprotínají katastrální obrysy sousedních domů. Pro tento výpočet sálání není nutná změna dřevěných přesahů.

## Odpadávání a rozsah závěru

Střecha má sklon přibližně 36° a vyložení okrajů je menší než 1 m. Publikovaná pomůcka uvádí výjimku z posuzování odpadávání pro střešní pláště do 45° a římsy s hořlavým obkladem s vyložením nejvýše 1 m. To je samostatný důvod, nikoli výsledek radiační integrace. [ČVUT, kapitola 6, strana 5](https://kps.fsv.cvut.cz/upload/files/kp7a_5-.pdf#page=5).

Zůstává samostatné působení požáru sousedních staveb směrem k domu, požadavky na únik a požární odolnost nosné konstrukce. Výpočet neurčuje tvar plamenů ani nedokládá klasifikaci výrobku či sestavy. Katastrální obrysy sousedů neobsahují nezaměřené přesahy jejich střech.

## Numerická kontrola

Polohové faktory polygonů jsou integrovány analyticky pomocí sférické hranice. Záporné kosiny příjmu se ořezávají v geometrii zdroje. Pokud nelze přímo použít výsledný vektor, vzorkování natočení po 10° má dodatečnou horní mez 1/cos(5°), nejvýše +0,382 %. Samostatné zdroje mohou mít různá nejhorší natočení; jejich součet je horním odhadem jediné společné svislé přijímací plochy.

Hrubá síť XY/Z = 0,20/0,10 m; jemnější 0,10/0,05 m. Rozsah přijímacích výšek je odvozen i z horní meze součtu výkonů zdrojů, aby se nevynechalo maximum pod spodním povrchem. Výpočetní zkrácení používá horní meze plocha/vzdálenost a oba kosiny; přeskočí jen příspěvky, které nemohou překonat již dosaženou mez.

Hausdorffova změna obálek při zjemnění: windows 0.082 m, roof 0.085 m, combined 0.085 m, stress 0.041 m. Numerický přídavek nekryje chyby fyzikálních vstupů.

```bash
MPLCONFIGDIR=/tmp/pbr-roof-matplotlib OPENBLAS_NUM_THREADS=1 .venv-pdf/bin/python pbr_overhangs.py
.venv-pdf/bin/python -m unittest test_pbr_review test_pbr_overhangs test_pbr_distances test_pbr_roof_refined test_pbr_roof_sensitivity
```

[Porovnávací mapa PDF](build/house2/pbr_overhangs.pdf) · [Editovatelná mapa SVG](build/house2/pbr_overhangs.svg). Podrobné zdroje, otisky vstupů a kontury: `build/house2/pbr_overhangs.json`; pole a výšky maxim: `build/house2/pbr_overhangs.npz`.

## Kontrolní příloha pro specialistu

D.3-02 kapitola 8 obsahuje očíslované zdroje, geometrii, původ 101,87 kW/m² a rozpis příspěvků ve čtyřech kontrolních bodech. Vedle zdrojového Markdownu je `D.3-02. Kontrola sálání.xlsx`, bez maker a externích dat, s editovatelnými vstupy a viditelnými vzorci. Sešit po změně vstupů přepočítá zadané body; nepřekreslí celou obálku. Používá 36 azimutů a horní mez max/cos(5°) u všech ploch, takže vůči přímému analytickému maximu může přidat nejvýše 0,382 %.

Přílohu lze obnovit z hotového výpočtu bez regenerace IFC a celé sítě:

```bash
MPLCONFIGDIR=/tmp/pbr-roof-matplotlib OPENBLAS_NUM_THREADS=1 .venv-pdf/bin/python pbr_review.py
# Ověření součtů po nezávislém přepočtení souboru v Excelu/LibreOffice:
.venv-pdf/bin/python pbr_review.py --verify /cesta/k/prepoctenemu-sesitu.xlsx
```
