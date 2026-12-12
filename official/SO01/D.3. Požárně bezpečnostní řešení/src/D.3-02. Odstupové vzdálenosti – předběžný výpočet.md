# D.3-02. Odstupové vzdálenosti – předběžný výpočet

**SO 01 – RD Lažánky; pracovní podklad pro zpracovatele PBŘ**

Datum: 12. 12. 2026

## 1. Rozsah a návrhové předpoklady

Výpočet určuje předběžnou půdorysnou obálku tepelného sálání z oken, dveří, garážových vrat a dřevěných přesahů. Kapitoly 3–5 obsahují kontrolu samotných otvorů; společnou návrhovou obálku obsahuje kapitola 7 a reprodukci výpočtu kapitola 8. Navazuje na kapitolu 7 zprávy D.3-01 a výkres D.3-03. Hodnotí společný požární úsek domu včetně suterénní garáže; všechny otvory se uvažují současně, i v různých podlažích. Vnější terén, opěrné stěny, výškový rozdíl sousedů ani jiné překážky nesnižují vypočtený dosah.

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
| Okraje a přesahy střechy | Zahrnuty v rozšířené obálce podle kapitoly 7; původní tabulky otvorů zůstávají kontrolní |
| Numerický přídavek k obálce | 0,10 m u kontroly otvorů; 0,20 m u společné obálky s přesahy |

Střešní plášť se podle čl. 8.15.4 b)1) ČSN 73 0802 nepovažuje za požárně otevřenou plochu: požární úsek je ve II. SPB, požadavek na požární odolnost střešního pláště je nulový a pᵥ = 40 kg/m² ≤ 50 kg/m². Požadavek R 15 na nosnou konstrukci střechy tím není dotčen.

**Rozsah výsledku:** plocha střešního pláště se jako sálavý zdroj nepřidává; velké odstupy ze scénáře celé požárně otevřené střechy se pro návrh nepoužívají. Okraje a spodní obálka přesahů jsou zahrnuty v rozšířeném výpočtu kapitoly 7. Odpadávání se řeší podle sklonu a vyložení v D.3-01. Samostatně zůstává vliv plamenů, požár sousedních staveb a požadavky na únik osob. Hodnota 18,5 kW/m² není kritériem bezpečného průchodu osob. Zobrazená oblast je obálkou uvedeného výpočtu sálání, **není konečnou hranicí PNP**.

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

Poslední sloupec se zaokrouhluje nahoru na 0,05 m. Na boční fasádě bez otvorů není samostatný sálavý zdroj; případný dosah kolem nároží vychází z oken sousedních fasád. Střešní plášť je vyňat na základě výše uvedené výjimky; odhalené okraje a přesahy jsou zahrnuty v kapitole 7.

## 5. Vztah k okolní zástavbě a pozemkům

Půdorysné odstupy jsou měřeny mezi vnějším obrysem navrženého domu a katastrálním obrysem sousední budovy. Nezahrnují nezaměřené přesahy střech a nejsou přesností prováděcího zaměření. Uvedená rezerva k obálce není normovým posouzením sousedního domu.

| Sousední budova | Odstup obrysů | Nejkratší vzdálenost k zakreslené obálce |
|---|---:|---:|
| Na parc. č. 102 | 14,09 m | 14,88 m |
| Na parc. č. 107 | 5,21 m | 3,66 m |

Zakreslená obálka sálání neprotíná katastrální obrys žádné ze dvou uvedených sousedních budov.

Část obálky mimo souhrn pozemků stavebníka 105, 106/1 a 103/2 má půdorysnou plochu **0,00 m²**. Přesah není oříznut hranicí pozemků ani zaměněn za automaticky přípustný zásah. Případné využití veřejného prostranství a vztah ke konkrétním parcelám vyhodnotí konečné PBŘ podle platných pravidel.

## 6. Návaznost na konečné PBŘ

Výkres D.3-03 ukazuje navrhovaný dům, otvory, vypočtenou obálku, hranice pozemků a půdorysné odstupy sousedních budov. Je podkladem pro dokončení okruhu K3 zprávy D.3-01. Pro odstupy je použita hodnota pᵥ = 40 kg/m². Konečný zpracovatel ověří převzetí nehořlavého konstrukčního systému a uvedené výjimky pro střešní plášť, výpočet přesahů v kapitole 7, případné další zdroje a dopad hořících částí, přípustnost přesahů obálky a působení sousedních staveb směrem k domu. Poté stanoví konečný PNP a výkres autorizuje.

Metodické podklady: ČSN EN 1991-1-2, příloha G (polohové faktory), ČSN 73 0802 a ČSN 73 0833; odborné pomůcky ČKAIT TP 1.6 a TP 1.7. Použitý analytický součet je předběžnou výpočtovou pomůckou a není předstírán jako ověření všech ustanovení plného platného znění norem.

[pbr-overhang-results-start]: #

## 7. Dřevěné přesahy – společná návrhová obálka

Výše uvedené samostatné otvory a jejich společná obálka jsou kontrolní výpočty bez přesahů. Výkres D.3-03 zobrazuje rozšířený výpočet v této kapitole. Zatížení otvorů zůstává 40 kg/m²; střešní plášť jako celek se nepřidává.

Z modelu jsou převzaty okrajové profily prken; obálky šesti stran zahrnují i lemování. Pod přesahy je pro výpočet přidán plný náhradní sálavý povrch na dolní hranici objemu střechy. Jde o výpočtovou obálku, nikoli nově navržený podhled. Mezery mezi krokvemi a stínění domem, krytinou, terénem či opěrnou zdí se nevyužívají. Celková sálavá plocha těchto zdrojů je **29,36 m²**.

Tok přesahů je zvolen stejně jako u plně otevřených otvorů, **101,87 kW/m²**. Nejde o naměřenou charakteristiku konkrétního dřeva. Polygonální faktory jsou integrovány analyticky v jejich skutečných rovinách. Příjem se maximalizuje přes výšku a sčítají se horní meze natočení svislé plochy jednotlivých zdrojů. Záporné kosiny příjmu jsou oříznuty; vzorkované natočení má dodatečnou horní mez nejvýše +0,382 %.

| Směr od hotové fasády | Otvory + dřevěné přesahy [m] |
|---|---:|
| Východní fasáda | **1,20** |
| Boční vstupní fasáda | **2,30** |
| Uliční fasáda | **3,60** |
| Zahradní fasáda | **4,25** |

Jemnější síť má XY = 0,10 m a Z = 0,05 m. Změna společné obálky proti XY = 0,20 m a Z = 0,10 m je **0,085 m**. Použit je vnější přídavek **0,20 m** a zaokrouhlení nahoru na 0,05 m.

Společná návrhová obálka se vejde na pozemky stavebníka a neprotíná katastrální obrysy sousedních budov.

| Sousední dům | Mezera k rozšířené obálce |
|---|---:|
| Parcela 102 | 12,93 m |
| Parcela 107 | 3,30 m |

Dodatečná zátěžová varianta zvýší pouze tok přesahů na **150 kW/m²**. Tato obálka má přesah mimo vlastní parcely **0,00 m²**. Ani zátěžová obálka neprotíná sousední domy. Pro uvedené radiační vstupy není nutné měnit dřevěné provedení přesahů. Odpadávání se podle sklonu a vyložení řeší výjimkou uvedenou v kapitole 7 D.3-01.

Výpočet neřeší tvar plamenů, konkrétní únikové podmínky nebo opačný směr požáru od sousedů; nejde o výrobkovou požární klasifikaci.

[pbr-overhang-results-end]: #

[pbr-review-start]: #

## 8. Kontrolní příloha – vstupy a reprodukce výpočtu

Příloha identifikuje všechny sálavé plochy a umožňuje kontrolu jednotlivých příspěvků v tabulkovém procesoru. O1–O10 odpovídají otvorům v kapitole 3; P1–P16 jsou čela a náhradní spodní plochy přesahů. Střešní plášť jako celek se nepřidává.

### 8.1 Původ návrhového toku 101,87 kW/m²

Hodnota není tabulkovou vlastností dřeva. Je vypočtena z přijatého požárního zatížení 40 kg/m² s referenční dobou t = 40 min, normovou teplotní křivkou a Stefanovým–Boltzmannovým zákonem. Referenční doba je výpočtová náhrada pro odstupy, nikoli předpověď skutečné délky požáru.

```text
T = 20 + 345 log10(8 × 40 + 1) = 884,74 °C
I₀ = ε σ (T + 273)⁴
ε = 1; σ = 5,67 × 10⁻¹¹ kW/(m²·K⁴)
I₀ = 101,86701 kW/m² ≈ 101,87 kW/m²
```

U otvorů jde o návrhové sálání požáru. U čel a spodních ploch přesahů se tato intenzita přebírá jako plný návrhový tok bez snížení za skutečný podíl dřeva, mezery a stínění; nejde o doloženou emisní vlastnost konkrétních prken. Doplňková varianta 150 kW/m² mění pouze přesahy.

Metodické odkazy: ČSN EN 1991-1-2, normová teplotní křivka a příloha G; ČSN 73 0802, stanovení odstupových vzdáleností; ČKAIT TP 1.7, kapitola 13.

### 8.2 Identifikace a geometrie zdrojů

Souřadnice jsou v metrech. X roste od východu k západu, Y od ulice k zahradě. Z = 0 odpovídá hrubé podlaze 1.NP, hotová podlaha je Z = +0,220 m. Rozměry a vrcholy jsou převzaty ze stejného modelu jako výpočet kapitoly 7.

![Půdorysná identifikace přesahů](<D.3-02. Kontrola sálání – zdroje půdorys.svg>)

![Identifikace otvorů a okrajových profilů](<D.3-02. Kontrola sálání – zdroje fasády.svg>)

| ID | Plocha / umístění | S [m²] | I₀ [kW/m²] |
|---|---|---:|---:|
| O1 | Garážová vrata | 4,652 | 101,87 |
| O2 | Vstup do suterénu | 2,035 | 101,87 |
| O3 | Okno pokoje 0.03 | 2,175 | 101,87 |
| O4 | Okno koupelny 0.05 | 0,359 | 101,87 |
| O5 | Uliční okno 2.NP | 2,062 | 101,87 |
| O6 | Zahradní okno 0.01 | 2,594 | 101,87 |
| O7 | Zahradní okno 0.02 | 2,594 | 101,87 |
| O8 | Zahradní okno 2.NP – 2 | 2,062 | 101,87 |
| O9 | Zahradní okno 2.NP – 1 | 2,062 | 101,87 |
| O10 | Vstupní dveře 1.NP | 2,447 | 101,87 |
| P1 | Východní okapové čelo | 1,808 | 101,87 |
| P2 | Západní okapové čelo | 1,808 | 101,87 |
| P3 | Uliční štít – východ | 3,618 | 101,87 |
| P4 | Uliční štít – západ | 3,618 | 101,87 |
| P5 | Zahradní štít – východ | 3,618 | 101,87 |
| P6 | Zahradní štít – západ | 3,618 | 101,87 |
| P7 | Východní okap – spodní plocha | 3,799 | 101,87 |
| P8 | Uliční přesah V – spodní plocha 1 | 0,064 | 101,87 |
| P9 | Uliční přesah V – spodní plocha 2 | 0,855 | 101,87 |
| P10 | Zahradní přesah V – spodní plocha 1 | 0,064 | 101,87 |
| P11 | Zahradní přesah V – spodní plocha 2 | 0,855 | 101,87 |
| P12 | Západní okap – spodní plocha | 3,799 | 101,87 |
| P13 | Uliční přesah Z – spodní plocha 1 | 0,855 | 101,87 |
| P14 | Uliční přesah Z – spodní plocha 2 | 0,064 | 101,87 |
| P15 | Zahradní přesah Z – spodní plocha 1 | 0,855 | 101,87 |
| P16 | Zahradní přesah Z – spodní plocha 2 | 0,064 | 101,87 |

Následující souřadnice jsou přesné rozsahy polygonů, nikoli náhrada jejich skutečného tvaru obdélníkem. Seřazené vrcholy a normály obsahuje editovatelný kontrolní sešit. Normála určuje vyzařující stranu.

| ID | X min…max [m] | Y min…max [m] | Z min…max [m] |
|---|---:|---:|---:|
| O1 | 0,970…3,245 | -0,210…-0,210 | -2,505…-0,460 |
| O2 | 4,720…5,720 | -0,210…-0,210 | -2,495…-0,460 |
| O3 | 1,495…2,995 | -0,210…-0,210 | 1,145…2,595 |
| O4 | 5,245…5,870 | -0,210…-0,210 | 2,020…2,595 |
| O5 | 2,495…3,995 | -0,210…-0,210 | 4,075…5,450 |
| O6 | 2,245…3,495 | 9,200…9,200 | 0,520…2,595 |
| O7 | 5,245…6,495 | 9,200…9,200 | 0,520…2,595 |
| O8 | 2,370…3,870 | 9,200…9,200 | 4,075…5,450 |
| O9 | 4,870…6,370 | 9,200…9,200 | 4,075…5,450 |
| O10 | 8,950…8,950 | 4,020…5,145 | 0,220…2,395 |
| P1 | -0,600…-0,600 | -0,355…9,345 | 4,330…4,516 |
| P2 | 9,340…9,340 | -0,355…9,345 | 4,330…4,516 |
| P3 | -0,600…4,370 | -0,395…-0,395 | 4,330…8,145 |
| P4 | 4,370…9,340 | -0,395…-0,395 | 4,330…8,145 |
| P5 | -0,600…4,370 | 9,385…9,385 | 4,330…8,145 |
| P6 | 4,370…9,340 | 9,385…9,385 | 4,330…8,145 |
| P7 | -0,600…-0,210 | -0,375…9,365 | 4,330…4,330 |
| P8 | -0,210…0,176 | -0,375…-0,210 | 4,330…4,330 |
| P9 | 0,176…4,370 | -0,375…-0,210 | 4,330…7,373 |
| P10 | -0,210…0,176 | 9,200…9,365 | 4,330…4,330 |
| P11 | 0,176…4,370 | 9,200…9,365 | 4,330…7,373 |
| P12 | 8,950…9,340 | -0,375…9,365 | 4,330…4,330 |
| P13 | 4,370…8,564 | -0,375…-0,210 | 4,330…7,373 |
| P14 | 8,564…8,950 | -0,375…-0,210 | 4,330…4,330 |
| P15 | 4,370…8,564 | 9,200…9,365 | 4,330…7,373 |
| P16 | 8,564…8,950 | 9,200…9,365 | 4,330…4,330 |

### 8.3 Kontrolní body a dílčí příspěvky

K1–K4 leží v zaokrouhlených návrhových odstupech od hotových fasád. Příčná poloha odpovídá extrému původní obálky; v každém z těchto čtyř XY byla znovu prohledána výška příjmu. Nejde o čtyři body postačující k nahrazení prostorového průzkumu celé hranice; slouží k reprodukci výpočtu a ověření rezervy zakreslených odstupů.

| Bod | Směr | d [m] | X [m] | Y [m] | Z [m] |
|---|---|---:|---:|---:|---:|
| K1 | Východ | 1,20 | -1,410 | 4,500 | 4,00938 |
| K2 | Vstupní strana | 2,30 | 11,250 | 4,600 | 1,55750 |
| K3 | Ulice | 3,60 | 2,600 | -3,810 | -0,79062 |
| K4 | Zahrada | 4,25 | 4,400 | 13,450 | 4,76250 |

Příspěvek zdroje je qᵢ = Iᵢ Fᵢ. Výpočet sešitu pro každý zdroj provede přesný ořez polygonu před svislou přijímací rovinu a vyhodnotí 36 azimutů po 10°. Nejvyšší příjem dělí cos 5°; tím ohraničí i mezilehlá natočení. Faktor je nejvýše 1. Samostatná maxima jednotlivých zdrojů se sčítají, takže jde o horní odhad příjmu jedinou svislou plochou.

Sešit používá úhlovou horní mez u všech ploch. Hlavní výpočet ji potřebuje jen tam, kde nestačí přímá výslednice. Proto může kontrolní součet vyjít až o 0,382 % vyšší; srovnávací reference není vstupem do výpočtu.

Pro kontrolu vzorců se po ořezu vezmou po sobě jdoucí vrcholy a, b vztažené k přijímači. Příspěvek orientované hrany do vektoru M je:

```text
c = a × b;  α = atan2(|c|, a · b)
M = − Σ [c α / (2 π |c|)]
F(θ) = max[0; Mx cos θ + My sin θ]
Fhorní = min[1; max F(0°, 10°, …, 350°) / cos 5°]
q = Σ Iᵢ Fhorní,ᵢ
```

Degenerované hrany s nulovým vektorovým součinem přispívají nulou. Přijímač za vyzařující rovinou dostává od daného zdroje nulový příspěvek. Používá se pouze vodorovná složka M, protože přijímací rovina je svislá. Polygon se ořezává pro každý azimut samostatně a uzavírá hranou od výstupního k vstupnímu průsečíku.

| Zdroj | K1 [kW/m²] | K2 [kW/m²] | K3 [kW/m²] | K4 [kW/m²] |
|---|---:|---:|---:|---:|
| O1 | 0,0000 | 0,0000 | 9,6119 | 0,0000 |
| O2 | 0,0000 | 0,0000 | 2,5033 | 0,0000 |
| O3 | 0,0000 | 0,0000 | 2,2603 | 0,0000 |
| O4 | 0,0000 | 0,0000 | 0,2004 | 0,0000 |
| O5 | 0,0000 | 0,0000 | 0,4585 | 0,0000 |
| O6 | 0,0000 | 0,0000 | 0,0000 | 1,7497 |
| O7 | 0,0000 | 0,0000 | 0,0000 | 1,7626 |
| O8 | 0,0000 | 0,0000 | 0,0000 | 3,1643 |
| O9 | 0,0000 | 0,0000 | 0,0000 | 3,1955 |
| O10 | 0,0000 | 12,5283 | 0,0000 | 0,0000 |
| P1 | 8,2887 | 0,0000 | 0,0000 | 0,0000 |
| P2 | 0,0000 | 0,7732 | 0,0000 | 0,0000 |
| P3 | 0,0000 | 0,0000 | 0,4189 | 0,0000 |
| P4 | 0,0000 | 0,0000 | 0,3559 | 0,0000 |
| P5 | 0,0000 | 0,0000 | 0,0000 | 3,2965 |
| P6 | 0,0000 | 0,0000 | 0,0000 | 3,3399 |
| P7 | 5,5974 | 0,1754 | 0,5949 | 0,0000 |
| P8 | 0,0053 | 0,0028 | 0,0225 | 0,0000 |
| P9 | 0,0000 | 0,1612 | 0,1776 | 0,0213 |
| P10 | 0,0053 | 0,0029 | 0,0034 | 0,0000 |
| P11 | 0,0000 | 0,1649 | 0,0431 | 0,4463 |
| P12 | 0,0297 | 2,4945 | 0,3755 | 0,0000 |
| P13 | 0,2010 | 0,0334 | 0,2079 | 0,0210 |
| P14 | 0,0005 | 0,0220 | 0,0129 | 0,0000 |
| P15 | 0,2013 | 0,0351 | 0,0536 | 0,4450 |
| P16 | 0,0005 | 0,0237 | 0,0028 | 0,0000 |
| **Součet** | **14,3297** | **16,4172** | **17,3032** | **17,4421** |
| Mez | 18,5 | 18,5 | 18,5 | 18,5 |
| Rezerva | 4,1703 | 2,0828 | 1,1968 | 1,0579 |

V uvedených kontrolních bodech je přijímaný tok nižší než 18,5 kW/m². Závěr o celé obálce a pozemcích vychází z prostorového výpočtu kapitoly 7, nikoli jen z těchto čtyř součtů.

### 8.4 Postup kontroly v tabulkovém procesoru

1. Porovnat označené plochy a souřadnice s výkresy; prověřit vyzařující stranu a geometrii přesahů.
2. Na listu Vstupy ověřit požární zatížení, emisivitu, vypočtený tok otvorů a samostatně zadaný tok přesahů.
3. Na listu Body zkontrolovat K1–K4 a součty. List Prispevky rozepisuje faktory Fᵢ a příspěvky qᵢ.
4. Listy Vrcholy a Zdroje obsahují kompletní geometrii; Hrany, Relativni, Klip a Uhly obsahují viditelné vzorce bez maker a externích dat.
5. Po změně X/Y/Z se přepočítají zadané body. Hledáním řešení lze pro pevné Y/Z nebo X/Z nalézt vzdálenost při 18,5 kW/m²; rozhodující výšku je třeba znovu vyhledat.
6. Změny vstupů v sešitu automaticky nepřekreslí situační obálku ani neaktualizují katastrální kontrolu.

[pbr-review-end]: #
