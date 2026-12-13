# Základy – nejvíce zatížený metr s pevnou rezervou na střechu

Datum: 13. 12. 2026. Samostatná srovnávací varianta; rozměry domu a oficiální dokumentace se nemění.

Skutečné bodové reakce krovu (stálé zatížení i sníh) a vlastní tíha pozednic jsou odstraněny. Na každý pas kromě S.01–S.02 je místo nich po celé délce stěny přidáno **2000 kg/m = 19,620 kN/m**. Nejde o přídavek ke skutečným reakcím střechy. S.01–S.02 nedostává žádnou náhradu. HEB, věnce, stěny a ostatní nestřešní konstrukce zůstávají započtené.

Ostatní předpoklady původní metody: nejvíce zatížený kontrolní metr délky 1 m se nově vyhledává podél celé stěny; bez podélného roznesení jednotlivých nestřešních bodových sil, bez odečtení otvorů ze zdiva, obytné užitné zatížení 3,0 kN/m², skutečné stropní směry a podlahové skladby. Horní věnec se počítá široký nejméně 300 mm. Všechny pasy zůstávají vysoké 600 mm. Hodnoty G + Q se porovnávají s předpokladem Rdt = 150 kPa.

Pevná rezerva je zadaná nezávisle každé stěně; nejde o globálně vyrovnaný sestup tíhy skutečné střechy. Ignorování otvorů nezahrnuje koncentrace sil do ostění. Jde o kontrolní zatěžovací model, nikoli výsledek simulace kontaktních tlaků nebo ověření únosnosti všech konstrukcí.

## Souhrn

| Pas | B [mm] | n [kN/m] | Tlak [kPa] | Využití 150 kPa | Dříve [kPa] |
|---|---:|---:|---:|---:|---:|
| Východní obvodová stěna | 900 | 119,3 | 132,6 | 88,4 % | 132,5 |
| Západní obvodová stěna | 800 | 105,3 | 131,6 | 87,7 % | 132,0 |
| Uliční obvodová stěna | 800 | 97,3 | 121,6 | 81,0 % | 117,5 |
| Zahradní obvodová stěna | 800 | 108,3 | 135,4 | 90,2 % | 136,1 |
| Stěna S.03–S.04 | 900 | 120,8 | 134,3 | 89,5 % | 141,4 |
| Stěna S.04–S.05 | 900 | 114,1 | 126,7 | 84,5 % | 123,2 |
| Příčná stěna zahradních pokojů | 700 | 85,7 | 122,4 | 81,6 % | 149,8 |
| Stěna S.01–S.02 | 600 | 73,6 | 122,7 | 81,8 % | 122,7 |

Sloupec „Dříve“ je maximum původního modelu se skutečnými reakcemi střechy. Rozhodující metr se může nacházet jinde, proto rozdíl maxim není pouze změna střešní složky v jednom pevném místě.

## Rozpis jednotlivých kontrolních metrů

### Východní obvodová stěna

0,354–1,354 m od uličního vnějšího líce zdiva 1.NP.

| Položka | G/Q | Síla na 1 m [kN/m] | kg/m |
|---|:---:|---:|---:|
| Nosná stěna 1.PP | G | 17,064 | 1739,4 |
| Omítky, fasáda a izolace 1.PP | G | 0,844 | 86,0 |
| Zakládací řada zdiva 1.NP | G | 0,626 | 63,9 |
| Nosná stěna 1.NP | G | 12,960 | 1321,1 |
| Omítky, fasáda a izolace 1.NP | G | 1,593 | 162,4 |
| Nosná stěna 2.NP | G | 4,901 | 499,6 |
| Omítky, fasáda a izolace 2.NP | G | 0,820 | 83,6 |
| Krátká podezdívka pod deskou | G | 2,880 | 293,6 |
| Omítky, fasáda a izolace podezdívky | G | 0,142 | 14,5 |
| MIAKO 210 mm nad 1.PP | G | 6,150 | 626,9 |
| Omítka stropu nad 1.PP | G | 0,506 | 51,6 |
| Finální podlahová vrstva nad 1.PP | G | 0,386 | 39,3 |
| Cementový potěr nad 1.PP | G | 2,315 | 236,0 |
| Kročejová minerální vlna nad 1.PP | G | 0,032 | 3,2 |
| Podlahový EPS nad 1.PP | G | 0,063 | 6,4 |
| Užitné zatížení nad 1.PP | Q | 5,262 | 536,4 |
| MIAKO 210 mm nad 1.NP | G | 5,786 | 589,8 |
| Omítka stropu nad 1.NP | G | 0,476 | 48,6 |
| Finální podlahová vrstva nad 1.NP | G | 0,386 | 39,4 |
| Cementový potěr nad 1.NP | G | 2,318 | 236,3 |
| Kročejová minerální vlna nad 1.NP | G | 0,032 | 3,2 |
| Užitné zatížení nad 1.NP | Q | 5,269 | 537,1 |
| ŽB věnec nad 1.PP | G | 1,575 | 160,6 |
| ŽB věnec nad 1.NP | G | 1,260 | 128,4 |
| ŽB věnec pod krovem | G | 2,475 | 252,3 |
| ŽB základový pas 600 mm | G | 13,500 | 1376,1 |
| Základová deska 150 mm | G | 2,250 | 229,4 |
| Hydroizolace podlahy 1.PP | G | 0,018 | 1,8 |
| Podlaha 1.PP – cementový potěr | G | 0,462 | 47,1 |
| Užitné zatížení podlahy 1.PP | Q | 0,750 | 76,5 |
| Zemina nad rozšířením pasu | G | 6,395 | 651,9 |
| Náhradní zatížení střechou | G | 19,620 | 2000,0 |
| FCU – hmotnostní rezerva | G | 0,217 | 22,1 |
| **Celkem** | | **119,334** | **12164,5** |

### Západní obvodová stěna

3,180–4,180 m od uličního vnějšího líce zdiva 1.NP.

| Položka | G/Q | Síla na 1 m [kN/m] | kg/m |
|---|:---:|---:|---:|
| Nosná stěna 1.PP | G | 17,064 | 1739,4 |
| Omítky, fasáda a izolace 1.PP | G | 0,844 | 86,0 |
| Zakládací řada zdiva 1.NP | G | 0,626 | 63,9 |
| Nosná stěna 1.NP | G | 12,960 | 1321,1 |
| Omítky, fasáda a izolace 1.NP | G | 1,593 | 162,4 |
| Nosná stěna 2.NP | G | 4,901 | 499,6 |
| Omítky, fasáda a izolace 2.NP | G | 0,820 | 83,6 |
| MIAKO 210 mm nad 1.PP | G | 2,969 | 302,6 |
| Omítka stropu nad 1.PP | G | 0,244 | 24,9 |
| Finální podlahová vrstva nad 1.PP | G | 0,234 | 23,8 |
| Cementový potěr nad 1.PP | G | 1,404 | 143,1 |
| Kročejová minerální vlna nad 1.PP | G | 0,019 | 2,0 |
| Podlahový EPS nad 1.PP | G | 0,038 | 3,9 |
| Užitné zatížení nad 1.PP | Q | 3,190 | 325,2 |
| MIAKO 210 mm nad 1.NP | G | 2,946 | 300,3 |
| Omítka stropu nad 1.NP | G | 0,242 | 24,7 |
| Finální podlahová vrstva nad 1.NP | G | 0,246 | 25,0 |
| Cementový potěr nad 1.NP | G | 1,474 | 150,2 |
| Kročejová minerální vlna nad 1.NP | G | 0,020 | 2,0 |
| Užitné zatížení nad 1.NP | Q | 3,349 | 341,4 |
| ŽB věnec nad 1.PP | G | 1,575 | 160,6 |
| ŽB věnec nad 1.NP | G | 1,260 | 128,4 |
| ŽB věnec pod krovem | G | 2,475 | 252,3 |
| ŽB základový pas 600 mm | G | 12,000 | 1223,2 |
| Základová deska 150 mm | G | 2,063 | 210,2 |
| Hydroizolace podlahy 1.PP | G | 0,015 | 1,5 |
| Užitné zatížení podlahy 1.PP | Q | 0,750 | 76,5 |
| Podlaha 1.PP – PIR | G | 0,006 | 0,6 |
| Podlaha 1.PP – sádrovláknitý prvek | G | 0,060 | 6,1 |
| Zemina nad rozšířením pasu | G | 1,906 | 194,3 |
| Náhradní zatížení střechou | G | 19,620 | 2000,0 |
| Vlastní tíha HEB a výplně | G | 2,841 | 289,6 |
| Schodišťová ramena | G | 1,629 | 166,0 |
| Schodišťová ramena | Q | 3,869 | 394,4 |
| **Celkem** | | **105,252** | **10729,1** |

### Uliční obvodová stěna

2,720–3,720 m od východního vnějšího líce zdiva 1.NP.

| Položka | G/Q | Síla na 1 m [kN/m] | kg/m |
|---|:---:|---:|---:|
| Nosná stěna 1.PP | G | 17,064 | 1739,4 |
| Omítky, fasáda a izolace 1.PP | G | 0,844 | 86,0 |
| Zakládací řada zdiva 1.NP | G | 0,626 | 63,9 |
| Nosná stěna 1.NP | G | 12,960 | 1321,1 |
| Omítky, fasáda a izolace 1.NP | G | 1,593 | 162,4 |
| Nosná stěna 2.NP | G | 15,030 | 1532,1 |
| Omítky, fasáda a izolace 2.NP | G | 1,948 | 198,6 |
| Krátká podezdívka pod deskou | G | 2,880 | 293,6 |
| Omítky, fasáda a izolace podezdívky | G | 0,142 | 14,5 |
| ŽB věnec nad 1.PP | G | 1,575 | 160,6 |
| ŽB věnec nad 1.NP | G | 1,260 | 128,4 |
| ŽB věnec pod krovem | G | 2,475 | 252,3 |
| ŽB základový pas 600 mm | G | 12,000 | 1223,2 |
| Základová deska 150 mm | G | 2,063 | 210,2 |
| Hydroizolace podlahy 1.PP | G | 0,015 | 1,5 |
| Podlaha 1.PP – cementový potěr | G | 0,385 | 39,2 |
| Užitné zatížení podlahy 1.PP | Q | 0,625 | 63,7 |
| Zemina nad rozšířením pasu | G | 4,150 | 423,0 |
| Náhradní zatížení střechou | G | 19,620 | 2000,0 |
| **Celkem** | | **97,255** | **9913,9** |

### Zahradní obvodová stěna

2,770–3,770 m od východního vnějšího líce zdiva 1.NP.

| Položka | G/Q | Síla na 1 m [kN/m] | kg/m |
|---|:---:|---:|---:|
| Nosná stěna 1.PP | G | 17,064 | 1739,4 |
| Omítky, fasáda a izolace 1.PP | G | 0,844 | 86,0 |
| Zakládací řada zdiva 1.NP | G | 0,626 | 63,9 |
| Nosná stěna 1.NP | G | 12,960 | 1321,1 |
| Omítky, fasáda a izolace 1.NP | G | 1,593 | 162,4 |
| Nosná stěna 2.NP | G | 15,032 | 1532,3 |
| Omítky, fasáda a izolace 2.NP | G | 1,949 | 198,6 |
| MIAKO 210 mm nad 1.NP | G | 6,150 | 626,9 |
| Omítka stropu nad 1.NP | G | 0,506 | 51,6 |
| Finální podlahová vrstva nad 1.NP | G | 0,359 | 36,6 |
| Cementový potěr nad 1.NP | G | 2,154 | 219,6 |
| Kročejová minerální vlna nad 1.NP | G | 0,029 | 3,0 |
| Užitné zatížení nad 1.NP | Q | 4,896 | 499,1 |
| ŽB věnec nad 1.PP | G | 1,575 | 160,6 |
| ŽB věnec nad 1.NP | G | 1,260 | 128,4 |
| ŽB věnec pod krovem | G | 2,475 | 252,3 |
| ŽB základový pas 600 mm | G | 12,000 | 1223,2 |
| Základová deska 150 mm | G | 2,063 | 210,2 |
| Hydroizolace podlahy 1.PP | G | 0,015 | 1,5 |
| Podlaha 1.PP – EPS | G | 0,002 | 0,2 |
| Podlaha 1.PP – cementový potěr | G | 0,330 | 33,6 |
| Užitné zatížení podlahy 1.PP | Q | 0,750 | 76,5 |
| Zemina nad rozšířením pasu | G | 4,032 | 411,0 |
| Náhradní zatížení střechou | G | 19,620 | 2000,0 |
| **Celkem** | | **108,284** | **11038,1** |

### Stěna S.03–S.04

0,628–1,628 m od uličního vnějšího líce zdiva 1.NP.

| Položka | G/Q | Síla na 1 m [kN/m] | kg/m |
|---|:---:|---:|---:|
| Nosná stěna 1.PP | G | 17,064 | 1739,4 |
| Zakládací řada zdiva 1.NP | G | 0,783 | 79,8 |
| Nosná stěna 1.NP | G | 4,860 | 495,4 |
| Omítky, fasáda a izolace 1.NP | G | 1,024 | 104,4 |
| Krátká podezdívka pod deskou | G | 2,426 | 247,3 |
| MIAKO 210 mm nad 1.PP | G | 9,840 | 1003,1 |
| Omítka stropu nad 1.PP | G | 0,810 | 82,6 |
| Finální podlahová vrstva nad 1.PP | G | 0,594 | 60,6 |
| Cementový potěr nad 1.PP | G | 3,565 | 363,4 |
| Kročejová minerální vlna nad 1.PP | G | 0,049 | 5,0 |
| Podlahový EPS nad 1.PP | G | 0,097 | 9,9 |
| Užitné zatížení nad 1.PP | Q | 8,103 | 826,0 |
| MIAKO 210 mm nad 1.NP | G | 9,384 | 956,6 |
| Omítka stropu nad 1.NP | G | 0,772 | 78,7 |
| Finální podlahová vrstva nad 1.NP | G | 0,659 | 67,1 |
| Cementový potěr nad 1.NP | G | 3,952 | 402,8 |
| Kročejová minerální vlna nad 1.NP | G | 0,054 | 5,5 |
| Užitné zatížení nad 1.NP | Q | 8,981 | 915,5 |
| ŽB věnec nad 1.PP | G | 1,575 | 160,6 |
| ŽB věnec nad 1.NP | G | 1,575 | 160,6 |
| ŽB základový pas 600 mm | G | 13,500 | 1376,1 |
| Náběh výškového odskoku pasu | G | 1,131 | 115,3 |
| Základová deska 150 mm | G | 3,375 | 344,0 |
| Hydroizolace podlahy 1.PP | G | 0,036 | 3,7 |
| Podlaha 1.PP – EPS | G | 0,002 | 0,2 |
| Podlaha 1.PP – cementový potěr | G | 0,396 | 40,4 |
| Užitné zatížení podlahy 1.PP | Q | 0,900 | 91,7 |
| Podlaha 1.PP – cementový potěr | G | 0,462 | 47,1 |
| Užitné zatížení podlahy 1.PP | Q | 0,750 | 76,5 |
| Zemina nad rozšířením pasu | G | 4,044 | 412,2 |
| Náhradní zatížení střechou | G | 19,620 | 2000,0 |
| FCU – hmotnostní rezerva | G | 0,445 | 45,4 |
| **Celkem** | | **120,830** | **12317,0** |

### Stěna S.04–S.05

3,180–4,180 m od uličního vnějšího líce zdiva 1.NP.

| Položka | G/Q | Síla na 1 m [kN/m] | kg/m |
|---|:---:|---:|---:|
| Nosná stěna 1.PP | G | 17,064 | 1739,4 |
| Zakládací řada zdiva 1.NP | G | 0,783 | 79,8 |
| Nosná stěna 1.NP | G | 4,860 | 495,4 |
| Omítky, fasáda a izolace 1.NP | G | 1,024 | 104,4 |
| Izolační předstěna 1.PP | G | 0,104 | 10,6 |
| MIAKO 210 mm nad 1.PP | G | 6,543 | 667,0 |
| Omítka stropu nad 1.PP | G | 0,539 | 54,9 |
| Finální podlahová vrstva nad 1.PP | G | 0,482 | 49,1 |
| Cementový potěr nad 1.PP | G | 2,891 | 294,7 |
| Kročejová minerální vlna nad 1.PP | G | 0,039 | 4,0 |
| Podlahový EPS nad 1.PP | G | 0,079 | 8,0 |
| Užitné zatížení nad 1.PP | Q | 6,572 | 669,9 |
| MIAKO 210 mm nad 1.NP | G | 6,566 | 669,3 |
| Omítka stropu nad 1.NP | G | 0,541 | 55,1 |
| Finální podlahová vrstva nad 1.NP | G | 0,485 | 49,4 |
| Cementový potěr nad 1.NP | G | 2,911 | 296,7 |
| Kročejová minerální vlna nad 1.NP | G | 0,040 | 4,0 |
| Užitné zatížení nad 1.NP | Q | 6,615 | 674,3 |
| ŽB věnec nad 1.PP | G | 1,575 | 160,6 |
| ŽB věnec nad 1.PP | G | 0,853 | 87,0 |
| ŽB věnec nad 1.NP | G | 1,575 | 160,6 |
| ŽB základový pas 600 mm | G | 13,500 | 1376,1 |
| Základová deska 150 mm | G | 3,375 | 344,0 |
| Hydroizolace podlahy 1.PP | G | 0,026 | 2,7 |
| Podlaha 1.PP – EPS | G | 0,001 | 0,1 |
| Podlaha 1.PP – cementový potěr | G | 0,181 | 18,5 |
| Užitné zatížení podlahy 1.PP | Q | 1,312 | 133,8 |
| Podlaha 1.PP – PIR | G | 0,007 | 0,7 |
| Podlaha 1.PP – sádrovláknitý prvek | G | 0,072 | 7,3 |
| Náhradní zatížení střechou | G | 19,620 | 2000,0 |
| SDK příčky 2.NP | G | 2,495 | 254,3 |
| Vlastní tíha HEB a výplně | G | 2,841 | 289,6 |
| Schodišťová ramena | G | 2,239 | 228,3 |
| Schodišťová ramena | Q | 5,146 | 524,6 |
| Hydrobox a buffer s vodou | G | 1,100 | 112,1 |
| **Celkem** | | **114,056** | **11626,5** |

### Příčná stěna zahradních pokojů

3,196–4,196 m od východního vnějšího líce zdiva 1.NP.

| Položka | G/Q | Síla na 1 m [kN/m] | kg/m |
|---|:---:|---:|---:|
| Nosná stěna 1.PP | G | 17,064 | 1739,4 |
| Zakládací řada zdiva 1.NP | G | 0,783 | 79,8 |
| Nosná stěna 1.NP | G | 4,860 | 495,4 |
| Omítky, fasáda a izolace 1.NP | G | 1,024 | 104,4 |
| Nosná stěna 2.NP | G | 6,263 | 638,5 |
| Omítky, fasáda a izolace 2.NP | G | 1,253 | 127,7 |
| MIAKO 210 mm nad 1.NP | G | 6,150 | 626,9 |
| Omítka stropu nad 1.NP | G | 0,506 | 51,6 |
| Finální podlahová vrstva nad 1.NP | G | 0,413 | 42,1 |
| Cementový potěr nad 1.NP | G | 2,481 | 252,9 |
| Kročejová minerální vlna nad 1.NP | G | 0,034 | 3,4 |
| Užitné zatížení nad 1.NP | Q | 5,638 | 574,7 |
| ŽB věnec nad 1.PP | G | 1,575 | 160,6 |
| ŽB věnec nad 1.NP | G | 1,575 | 160,6 |
| ŽB základový pas 600 mm | G | 10,500 | 1070,3 |
| Základová deska 150 mm | G | 2,625 | 267,6 |
| Hydroizolace podlahy 1.PP | G | 0,020 | 2,1 |
| Podlaha 1.PP – EPS | G | 0,001 | 0,1 |
| Podlaha 1.PP – cementový potěr | G | 0,310 | 31,6 |
| Užitné zatížení podlahy 1.PP | Q | 0,705 | 71,9 |
| Podlaha 1.PP – cementový potěr | G | 0,162 | 16,5 |
| Užitné zatížení podlahy 1.PP | Q | 0,262 | 26,7 |
| Náhradní zatížení střechou | G | 19,620 | 2000,0 |
| Kamna | G | 1,886 | 192,2 |
| **Celkem** | | **85,711** | **8737,1** |

### Stěna S.01–S.02

5,922–6,922 m od uličního vnějšího líce zdiva 1.NP.

| Položka | G/Q | Síla na 1 m [kN/m] | kg/m |
|---|:---:|---:|---:|
| Nosná stěna 1.PP | G | 17,064 | 1739,4 |
| Zakládací řada zdiva 1.NP | G | 0,783 | 79,8 |
| Nosná stěna 1.NP | G | 4,860 | 495,4 |
| Omítky, fasáda a izolace 1.NP | G | 1,024 | 104,4 |
| MIAKO 210 mm nad 1.PP | G | 13,940 | 1421,0 |
| Omítka stropu nad 1.PP | G | 1,148 | 117,0 |
| Finální podlahová vrstva nad 1.PP | G | 0,869 | 88,6 |
| Cementový potěr nad 1.PP | G | 5,217 | 531,8 |
| Kročejová minerální vlna nad 1.PP | G | 0,071 | 7,3 |
| Podlahový EPS nad 1.PP | G | 0,142 | 14,5 |
| Užitné zatížení nad 1.PP | Q | 11,856 | 1208,5 |
| ŽB věnec nad 1.PP | G | 1,575 | 160,6 |
| ŽB věnec nad 1.NP | G | 1,575 | 160,6 |
| ŽB základový pas 600 mm | G | 9,000 | 917,4 |
| Základová deska 150 mm | G | 2,250 | 229,4 |
| Hydroizolace podlahy 1.PP | G | 0,018 | 1,8 |
| Podlaha 1.PP – EPS | G | 0,002 | 0,2 |
| Podlaha 1.PP – cementový potěr | G | 0,396 | 40,4 |
| Užitné zatížení podlahy 1.PP | Q | 0,900 | 91,7 |
| FCU – hmotnostní rezerva | G | 0,938 | 95,6 |
| **Celkem** | | **73,627** | **7505,3** |

## Kontroly a reprodukce

Před změnou byla pro všech osm pasů reprodukována předchozí maxima. Pro každý nový rozhodující úsek bylo nezávisle ověřeno: původní síla − skutečná střecha − pozednice + pevná rezerva = nová síla, a to pro obě předchozí varianty uložení krovu. Největší numerická odchylka je 2.84e-14 kN. Po náhradě nezůstává žádná samostatná sněhová složka. Výsledek S.01–S.02 je shodný s předchozím výpočtem.

`OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/foundation-matplotlib .venv-pdf/bin/python foundation_fixed_roof.py`

Vstupní hmotnost lze změnit přepínačem `--roof-kg-per-m`. JSON obsahuje úplné položky i kontrolní rozdíly; CSV obsahuje souhrn a podrobný rozpis.
