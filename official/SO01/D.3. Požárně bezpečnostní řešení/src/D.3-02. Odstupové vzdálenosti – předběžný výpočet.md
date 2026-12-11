# D.3-02. Odstupové vzdálenosti – předběžný výpočet

**SO 01 – RD Lažánky; pracovní podklad pro zpracovatele PBŘ**

Datum: 11. 12. 2026

## 1. Rozsah a návrhové předpoklady

Výpočet určuje předběžnou půdorysnou obálku tepelného sálání z aktuálních oken, dveří a garážových vrat. Navazuje na kapitolu 7 zprávy D.3-01 a výkres D.3-03. Hodnotí společný požární úsek domu včetně suterénní garáže; všechny otvory se uvažují současně, i v různých podlažích. Vnější terén, opěrné stěny, výškový rozdíl sousedů ani jiné překážky nesnižují vypočtený dosah.

| Vstup | Pracovní hodnota |
|---|---|
| Základní výpočtové požární zatížení OB1 | 40 kg/m² |
| Konstrukční systém | Nehořlavý; nosné stěny a stropy DP1, výjimka pro poslední užitné NP podle čl. 7.2.12 b) ČSN 73 0802 |
| Zvýšení pro odstupové vzdálenosti podle čl. 10.4.4 ČSN 73 0802 | Neuplatňuje se, 0 kg/m² |
| Výpočtová hodnota pro odstupy otvorů a zákres | **40 kg/m²** |
| Emisivita | 1,0 |
| Kritický tepelný tok | 18,5 kW/m² pro přenos mezi stavbami |
| Požární otevřenost výplní | 100 % každého stavebního otvoru |
| Ostatní plochy fasád | Nehořlavé zděné konstrukce; bez dalších požárně otevřených ploch |
| Střešní plášť | Nepovažuje se za požárně otevřenou plochu podle čl. 8.15.4 b)1) ČSN 73 0802 |
| Okraje a přesahy střechy | Samostatné navazující posouzení; nejsou zahrnuty do obálky otvorů |
| Numerický přídavek k obálce | 0,10 m směrem ven |

Střešní plášť se podle čl. 8.15.4 b)1) ČSN 73 0802 nepovažuje za požárně otevřenou plochu: požární úsek je ve II. SPB, požadavek na požární odolnost střešního pláště je nulový a pᵥ = 40 kg/m² ≤ 50 kg/m². Požadavek R 15 na nosnou konstrukci střechy tím není dotčen.

**Rozsah výsledku:** plocha střešního pláště se jako sálavý zdroj nepřidává; velké odstupy ze scénáře celé požárně otevřené střechy se pro návrh nepoužívají. Samostatně navazuje posouzení odhalených dřevěných okrajů a přesahů, případného dopadu hořících částí, vlivu plamenů, požáru sousedních staveb a požadavků na únik osob. Hodnota 18,5 kW/m² není kritériem bezpečného průchodu osob. Zobrazená oblast je obálkou uvedeného výpočtu sálání, **není konečnou hranicí PNP**.

## 2. Výpočtový postup

Z návrhové hodnoty požárního zatížení p pro odstupy se určí teplota podle normové teplotní křivky a emitovaný tepelný tok. Jde o výpočetní náhradu pro odstupy, nikoli předpověď skutečné doby požáru:

```text
T = 20 + 345 × log10(8 × p + 1)                 [°C]
I₀ = ε × 5,67 × 10⁻¹¹ × (T + 273)⁴           [kW/m²]
```

Pro 40 kg/m² vychází I₀ = 101,87 kW/m².

Polohové faktory obdélníkových otvorů jsou integrovány analyticky. Pro otvor s relativními souřadnicemi u, v a kolmým odstupem d je integrand rovnoběžné přijímací plochy d²/(πr⁴), kde r² = u² + v² + d². Vodorovná tečná složka má integrand du/(πr⁴). Jejich velikost poskytuje maximum přes natočení svislé přijímací plochy, pokud horizontální úhlový rozsah otvoru nepřekračuje 90°. V širší blízké oblasti se použije konzervativní horní mez polohového faktoru 1.

Příspěvky jednotlivých otvorů se **sčítají** a součet se maximalizuje přes výšku příjmu. Každému otvoru je přiznáno samostatné optimální natočení příjmové plochy: součet je proto horním odhadem příjmu jedinou svislou plochou pro dané vstupy. Nedochází k ředění otvorů rovnoměrným rozdělením po celé fasádě ani k vynechání jejich společného sálání.

Průzkum výšek pokrývá rozsah od nejnižšího parapetu po nejvyšší nadpraží; mimo tento interval nemůže maximum pro svislou přijímací plochu narůstat. Krok vodorovné a výškové sítě je 0,05 m, doplněny jsou středy otvorů. Změna obálky proti síti 0,10 m činí nejvýše 0,041 m (Hausdorffova vzdálenost). Přídavek 0,10 m je numerická rezerva; nekryje chybějící zdroje sálání.

## 3. Jednotlivé otvory – kontrolní odstupy

Hodnoty d pro 40 kg/m² jsou odstupy proti středu samostatného otvoru na rovnoběžnou příjmovou plochu, bez příspěvku ostatních otvorů a bez přídavku 0,10 m. Jsou kontrolními výsledky, **nikoli hodnotami pro zakreslení společné obálky**. Rozměry jsou stavební otvory, nikoli jmenovité šířky dveřních křídel.

| Otvor | Umístění | Šířka × výška [m] | d [m] |
|---|---|---|---:|
| O1 | Garážová vrata | 2,275 × 2,045 | 2,57 |
| O2 | Vstup do suterénu | 1,000 × 2,035 | 1,66 |
| O3 | Okno pokoje 0.03 | 1,500 × 1,450 | 1,76 |
| O4 | Okno koupelny 0.05 | 0,625 × 0,575 | 0,71 |
| O5 | Uliční okno 2.NP | 1,500 × 1,375 | 1,71 |
| O6 | Zahradní okno 0.01 | 1,250 × 2,075 | 1,90 |
| O7 | Zahradní okno 0.02 | 1,250 × 2,075 | 1,90 |
| O8 | Zahradní okno 2.NP – 2 | 1,500 × 1,375 | 1,71 |
| O9 | Zahradní okno 2.NP – 1 | 1,500 × 1,375 | 1,71 |
| O10 | Vstupní dveře 1.NP | 1,125 × 2,175 | 1,82 |

## 4. Společná obálka – rozhodující vzdálenosti

Otvory jsou pro přehled seskupeny podle fasád. Každá skupina zahrnuje všechny uvedené otvory dané fasády včetně různých podlaží. Označení O1–O10 odpovídá výpočtu D.3-02 a situaci D.3-03.

Základní výpočtové požární zatížení rodinného domu je **pᵥ = 40 kg/m²**. Pro nehořlavý konstrukční systém se pro odstupové vzdálenosti neuplatňuje zvýšení podle čl. 10.4.4 ČSN 73 0802. Použije se **pᵥ = 40 kg/m²**, emitovaný tepelný tok **I₀ = 101,87 kW/m²** a mezní přijímaný tok **18,5 kW/m²**.

| Fasáda / skupina | l [m] | hᵤ [m] | Sₚ [m²] | Sₚₒ [m²] | pₒ [%] | d [m] |
|---|---:|---:|---:|---:|---:|---:|
| Uliční fasáda (O1, O2, O3, O4, O5) | 4,900 | 7,955 | 38,980 | 11,284 | 28,9 | **3,20** |
| Zahradní fasáda (O6, O7, O8, O9) | 4,250 | 4,930 | 20,953 | 9,312 | 44,4 | **2,75** |
| Boční vstupní fasáda (O10) | 1,125 | 2,175 | 2,447 | 2,447 | 100,0 | **1,95** |

**Význam veličin:** l a hᵤ jsou šířka a výška nejmenšího obdélníku obsahujícího otvory skupiny; Sₚ = l × hᵤ; Sₚₒ je součet ploch stavebních otvorů; pₒ = 100 × Sₚₒ / Sₚ. Všechny uvedené otvory se uvažují jako zcela požárně otevřené.

**Vzdálenost d** je největší kolmý dosah společné obálky sálání od vnějšího líce příslušné fasády, včetně numerického přídavku 0,10 m, zaokrouhlený nahoru na 0,05 m. Zahrnuje současné sálání všech otvorů domu; nejde o odstup samostatného okna. Obdélníky a procenta v tabulce slouží k přehledu geometrie, nikoli k rovnoměrnému rozdělení sálání po celé fasádě. Skutečné polohy otvorů a jejich vzájemné působení zůstávají ve výpočtu zachovány i tam, kde pₒ nedosahuje 40 %. Podmínky platnosti obálky jsou uvedeny v navazujícím textu a ve výpočtu D.3-02.


Následující hodnoty udávají největší kolmý dosah společné obálky od vnějšího líce dané fasády. Suterénní uliční otvory jsou konzervativně vysunuty do roviny uliční fasády obytných podlaží. Půdorysný tvar není tvořen rovnoměrným odsazením celého domu; je vypočten podle poloh otvorů.

| Fasáda | Dosah bez numerického přídavku [m] | Zakresleno s přídavkem 0,10 m [m] |
|---|---:|---:|
| Uliční fasáda | 3,07 | **3,20 m** |
| Zahradní fasáda | 2,61 | **2,75 m** |
| Boční vstupní fasáda | 1,82 | **1,95 m** |

Poslední sloupec se zaokrouhluje nahoru na 0,05 m. Na boční fasádě bez otvorů není samostatný sálavý zdroj; případný dosah kolem nároží vychází z oken sousedních fasád. Střešní plášť je vyňat na základě výše uvedené výjimky; odhalené okraje a přesahy se hodnotí samostatně.

## 5. Vztah k okolní zástavbě a pozemkům

Půdorysné odstupy jsou měřeny mezi vnějším obrysem navrženého domu a katastrálním obrysem sousední budovy. Nezahrnují nezaměřené přesahy střech a nejsou přesností prováděcího zaměření. Uvedená rezerva k obálce není normovým posouzením sousedního domu.

| Sousední budova | Odstup obrysů | Nejkratší vzdálenost k zakreslené obálce |
|---|---:|---:|
| Na parc. č. 102 | 14,09 m | 14,88 m |
| Na parc. č. 107 | 5,21 m | 3,66 m |

Zakreslená obálka sálání neprotíná katastrální obrys žádné ze dvou uvedených sousedních budov.

Část obálky mimo souhrn pozemků stavebníka 105, 106/1 a 103/2 má půdorysnou plochu **0,00 m²**. Přesah není oříznut hranicí pozemků ani zaměněn za automaticky přípustný zásah. Případné využití veřejného prostranství a vztah ke konkrétním parcelám vyhodnotí konečné PBŘ podle platných pravidel.

## 6. Návaznost na konečné PBŘ

Výkres D.3-03 ukazuje navrhovaný dům, otvory, vypočtenou obálku, hranice pozemků a půdorysné odstupy sousedních budov. Je podkladem pro dokončení okruhu K3 zprávy D.3-01. Pro odstupy je použita hodnota pᵥ = 40 kg/m². Konečný zpracovatel ověří převzetí nehořlavého konstrukčního systému a uvedené výjimky pro střešní plášť, odhalené okraje a přesahy, případné další zdroje a dopad hořících částí, přípustnost přesahů obálky a působení sousedních staveb směrem k domu. Poté stanoví konečný PNP a výkres autorizuje.

Metodické podklady: ČSN EN 1991-1-2, příloha G (polohové faktory), ČSN 73 0802 a ČSN 73 0833; odborné pomůcky ČKAIT TP 1.6 a TP 1.7. Použitý analytický součet je předběžnou výpočtovou pomůckou a není předstírán jako ověření všech ustanovení plného platného znění norem.
