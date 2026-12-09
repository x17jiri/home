# D.3-02. Odstupové vzdálenosti – předběžný výpočet

**SO 01 – RD Lažánky; pracovní podklad pro zpracovatele PBŘ**

Datum: 9. 12. 2026

## 1. Rozsah a návrhové předpoklady

Výpočet určuje předběžnou půdorysnou obálku tepelného sálání z aktuálních oken, dveří a garážových vrat. Navazuje na kapitolu 7 zprávy D.3-01 a výkres D.3-03. Hodnotí společný požární úsek domu včetně suterénní garáže; všechny otvory se uvažují současně, i v různých podlažích. Vnější terén, opěrné stěny, výškový rozdíl sousedů ani jiné překážky nesnižují vypočtený dosah.

| Vstup | Pracovní hodnota |
|---|---|
| Základní požární zatížení OB1 | 40 kg/m²; předpoklad k potvrzení v konečném PBŘ |
| Porovnání zvýšení podle konstrukčního systému | 40 / 45 / 55 kg/m² |
| Varianta pro zakreslení | **55 kg/m²**, tj. základ 40 + rezerva 15; nejde o konečné zatřídění konstrukčního systému |
| Emisivita | 1,0 |
| Kritický tepelný tok | 18,5 kW/m² pro přenos mezi stavbami |
| Požární otevřenost výplní | 100 % každého stavebního otvoru |
| Ostatní plochy fasád a střechy | Předpokládají se požárně uzavřené; předpoklad vyžaduje doložení |
| Numerický přídavek k obálce | 0,10 m směrem ven |

**Podmíněnost výsledku:** požárně otevřené nebo částečně otevřené části střechy a obvodových stěn nejsou zahrnuty. Dopad částí sedlové střechy se řeší v D.3-01 pro její sklon přibližně 36°. Zbývá uzavřenost skutečné střešní sestavy, vliv plamenů, požár sousedních staveb a samostatné požadavky na únik osob. Hodnota 18,5 kW/m² není kritériem bezpečného průchodu osob. Zobrazená oblast je obálkou uvedeného výpočtu sálání, **není konečnou hranicí PNP**.

## 2. Výpočtový postup

Z pracovní hodnoty požárního zatížení p se určí teplota podle normové teplotní křivky a emitovaný tepelný tok. Jde o výpočetní náhradu pro odstupy, nikoli předpověď skutečné doby požáru:

```text
T = 20 + 345 × log10(8 × p + 1)                 [°C]
I₀ = ε × 5,67 × 10⁻¹¹ × (T + 273)⁴           [kW/m²]
```

Pro 40 / 45 / 55 kg/m² vychází I₀ = 101,87 / 108,20 / 119,68 kW/m².

Polohové faktory obdélníkových otvorů jsou integrovány analyticky. Pro otvor s relativními souřadnicemi u, v a kolmým odstupem d je integrand rovnoběžné přijímací plochy d²/(πr⁴), kde r² = u² + v² + d². Vodorovná tečná složka má integrand du/(πr⁴). Jejich velikost poskytuje maximum přes natočení svislé přijímací plochy, pokud horizontální úhlový rozsah otvoru nepřekračuje 90°. V širší blízké oblasti se použije konzervativní horní mez polohového faktoru 1.

Příspěvky jednotlivých otvorů se **sčítají** a součet se maximalizuje přes výšku příjmu. Každému otvoru je přiznáno samostatné optimální natočení příjmové plochy: součet je proto horním odhadem příjmu jedinou svislou plochou pro dané vstupy. Nedochází k ředění otvorů rovnoměrným rozdělením po celé fasádě ani k vynechání jejich společného sálání.

Průzkum výšek pokrývá rozsah od nejnižšího parapetu po nejvyšší nadpraží; mimo tento interval nemůže maximum pro svislou přijímací plochu narůstat. Krok vodorovné a výškové sítě je 0,05 m, doplněny jsou středy otvorů. Změna obálky proti síti 0,10 m činí nejvýše 0,042 m (Hausdorffova vzdálenost). Přídavek 0,10 m je numerická rezerva; nekryje nejistotu požárního zatížení ani chybějící zdroje sálání.

Kontrola na původním výpočtu pro jiný dům: otvor 1,2 × 0,9 m, p = 45 kg/m², plná otevřenost, přijímač proti středu. Analyticky vychází 1,281 m (ve vzoru 1,28 m). Tato shoda ověřuje dílčí výpočet; nepřenáší závěry původního PBŘ na nynější stavbu.

## 3. Jednotlivé otvory – kontrolní odstupy

Hodnoty d45 a d55 jsou odstupy proti středu samostatného otvoru na rovnoběžnou příjmovou plochu, bez příspěvku ostatních otvorů a bez přídavku 0,10 m. Jsou kontrolními výsledky, **nikoli hodnotami pro zakreslení společné obálky**. Rozměry jsou stavební otvory, nikoli jmenovité šířky dveřních křídel.

| Otvor | Umístění | Šířka × výška [m] | d45 [m] | d55 [m] |
|---|---|---|---:|---:|
| O1 | Garážová vrata | 2,275 × 2,050 | 2,67 | 2,84 |
| O2 | Vstup do suterénu | 1,000 × 2,050 | 1,73 | 1,84 |
| O3 | Okno pokoje 0.03 | 1,500 × 1,450 | 1,82 | 1,94 |
| O4 | Okno koupelny 0.05 | 0,625 × 0,575 | 0,74 | 0,79 |
| O5 | Uliční okno 2.NP | 1,500 × 1,375 | 1,78 | 1,89 |
| O6 | Zahradní okno 0.01 | 1,250 × 2,075 | 1,97 | 2,09 |
| O7 | Zahradní okno 0.02 | 1,250 × 2,075 | 1,97 | 2,09 |
| O8 | Zahradní okno 2.NP – 2 | 1,500 × 1,375 | 1,78 | 1,89 |
| O9 | Zahradní okno 2.NP – 1 | 1,500 × 1,375 | 1,78 | 1,89 |
| O10 | Vstupní dveře 1.NP | 1,125 × 2,175 | 1,89 | 2,02 |

## 4. Společná obálka – rozhodující vzdálenosti

Následující hodnoty udávají největší kolmý dosah společné obálky od vnějšího líce dané fasády. Suterénní uliční otvory jsou konzervativně vysunuty do roviny uliční fasády obytných podlaží. Půdorysný tvar není tvořen rovnoměrným odsazením celého domu; je vypočten podle poloh otvorů.

| Fasáda | 40 kg/m² | 45 kg/m² | 55 kg/m² | Zakresleno s přídavkem 0,10 m |
|---|---:|---:|---:|---:|
| Uliční fasáda | 3,07 | 3,22 | 3,48 | **3,60 m** |
| Zahradní fasáda | 2,61 | 2,80 | 3,12 | **3,25 m** |
| Boční vstupní fasáda | 1,82 | 1,89 | 2,02 | **2,15 m** |

Poslední sloupec se zaokrouhluje nahoru na 0,05 m. Na boční fasádě bez otvorů není samostatný sálavý zdroj; případný dosah kolem nároží vychází z oken sousedních fasád. Uzavřenost této stěny a střechy musí doložit PBŘ.

## 5. Vztah k okolní zástavbě a pozemkům

Půdorysné odstupy jsou měřeny mezi vnějším obrysem navrženého domu a katastrálním obrysem sousední budovy. Nezahrnují nezaměřené přesahy střech a nejsou přesností prováděcího zaměření. Uvedená rezerva k obálce není normovým posouzením sousedního domu.

| Sousední budova | Odstup obrysů | Nejkratší vzdálenost k zakreslené obálce |
|---|---:|---:|
| Na parc. č. 102 | 14,09 m | 14,75 m |
| Na parc. č. 107 | 5,21 m | 3,47 m |

Zakreslená obálka sálání neprotíná katastrální obrys žádné ze dvou uvedených sousedních budov.

Část obálky mimo souhrn pozemků stavebníka 105, 106/1 a 103/2 má půdorysnou plochu **0,00 m²**. Přesah není oříznut hranicí pozemků ani zaměněn za automaticky přípustný zásah. Případné využití veřejného prostranství a vztah ke konkrétním parcelám vyhodnotí konečné PBŘ podle platných pravidel.

## 6. Návaznost na konečné PBŘ

Výkres D.3-03 ukazuje navrhovaný dům, otvory, vypočtenou obálku, hranice pozemků a půdorysné odstupy sousedních budov. Je podkladem pro dokončení okruhu K3 zprávy D.3-01. Konečný zpracovatel ověří vstupní požární riziko a klasifikaci systému, uzavřenost fasád/střechy, případné další zdroje a dopad hořících částí, přípustnost přesahů a působení sousedních staveb směrem k domu. Poté stanoví konečný PNP a výkres autorizuje.

Metodické podklady: ČSN EN 1991-1-2, příloha G (polohové faktory), ČSN 73 0802 a ČSN 73 0833; odborné pomůcky ČKAIT TP 1.6 a TP 1.7. Použitý analytický součet je předběžnou výpočtovou pomůckou a není předstírán jako ověření všech ustanovení plného platného znění norem.
