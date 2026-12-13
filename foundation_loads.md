# Odhad svislého zatížení základových pasů

Pracovní početní podklad, 12. 12. 2026. **Nejde o posouzení únosnosti základů, sedání ani o konečný statický výpočet.** Aktuální model a vydané výkresy nebyly změněny.

## Výsledky

Základní varianta používá příčně posuvné uložení krokví. G zahrnuje konstrukce, technologie, vlastní tíhu pasů a odhad zeminy nad jejich rozšířením. Q je plné užitné zatížení bez redukce mezi podlažími; S je plný sníh. Tuny jsou pouze hmotnostní ekvivalent svislé síly při g=9,81 m/s². Délka je délka podporované suterénní stěny; průměr kN/m **není místní maximum pod pilířem nebo nosníkem**.

| Pas / patka | Šířka [m] | Délka stěny [m] | G [kN] | Q [kN] | S [kN] | G+Q+S [kN] | Ekvivalent [t] | Průměr [kN/m] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Východní obvodová | 0.90 | 8.57 | 718.7 | 77.1 | 30.9 | 826.7 | 84.3 | 96.5 |
| Západní obvodová | 0.80 | 8.57 | 614.9 | 51.3 | 28.3 | 694.5 | 70.8 | 81.0 |
| Uliční obvodová | 0.80 | 8.80 | 543.1 | 4.5 | 14.0 | 561.6 | 57.3 | 63.8 |
| Zahradní obvodová | 0.80 | 8.80 | 626.2 | 45.9 | 17.1 | 689.2 | 70.3 | 78.3 |
| S.03–S.04 | 0.90 | 5.07 | 374.3 | 91.5 | 12.4 | 478.2 | 48.7 | 94.3 |
| S.04–S.05 | 0.90 | 5.07 | 348.0 | 63.5 | 9.7 | 421.2 | 42.9 | 83.1 |
| Příčná stěna zahradních pokojů | 0.70 | 8.32 | 448.8 | 45.6 | 32.8 | 527.2 | 53.7 | 63.4 |
| S.01–S.02 | 0.60 | 3.26 | 174.8 | 43.3 | 0.0 | 218.1 | 22.2 | 66.9 |
| Samostatná patka komína | 0.90 | 0.80 | 32.4 | 1.1 | 0.0 | 33.4 | 3.4 | 41.8 |

## Způsob přenosu zatížení

- Nosné stěny jsou zváženy z jejich skutečných IFC objemů po odečtení otvorů. Zdivo nad sebou se přenáší přímo do příslušného pasu. SDK příčky se rozdělují přes strop pod nimi.
- MIAKO nad S.01/S.02 přenáší zatížení ve směru X do bočních stěn a stěny S.01–S.02. MIAKO nad pokoji0.01/0.02 přenáší zatížení ve směru Y do zahradní obvodové a příčné zahradní stěny. U ostatních polí se používá skutečný směr nosníků a dvě koncové podpory. Reakce bodového zatížení se dělí podle vzdálenosti od podpor.
- Zatížení na ploše je integrováno po buňkách50mm s přesnými oříznutými plochami. Stěny jsou vzorkovány po nejvýše100mm. Nejde o prostorový model tuhostí celého domu.
- Stropní hmotnost je konzervativně3,28kN/m² pro všechna210mm pole. U běžných625mm polí je tabulková hodnota3,14kN/m². Věnce jsou přidány samostatně; malé překrytí hmoty v uložení MIAKO/věnec je konzervativně ponecháno.
- Podlahové vrstvy se přebírají z modelu. Obytné plochy: Q=3.0 kN/m²; schodiště3,0kN/m². Suterénní sklady3,0kN/m², garáž2,5kN/m² jsou pracovní plošné předpoklady.
- Základová deska a suterénní podlahy nad půdorysem pasů zatěžují pasy; zbývající část je vykázána jako přímo podepřená zeminou. Přesná interakce desky, zeminy a pasů zde není modelována.
- Průniky pasů se při vlastní tíze rozdělí rovným dílem, aby se beton nepočítal dvakrát. Komín má vlastní patku; jeho sestavená hmotnost je odhadnuta200kg/bm. Plný400l zásobník je uvažován5,0kN, hydrobox+buffer1,5kN a kamna2,0kN.
- Zemina na rozšířeních pasů je uvažována20kN/m³ podle zjednodušeného průběhu terénu. Vyhloubené vstupy nejsou odčítány. Zhutněný zásyp nad sníženými pasy je započten; vodorovný zemní tlak, voda, tření a momenty se neposuzují.

## Střecha a nejistota podpor

Samostatně přepočten prostorový model krovu se skutečnými polohami příčných trámů z domu (`rafter_connectors=False`). Pracovní tíha střešních vrstev150kg/m² šikmé plochy platí **po celé střeše**, bez experimentální redukce na1/3; modelované dřevo je přidáno zvlášť. Pozednice jsou doplněny z geometrie. Sníh1,5kN/m² půdorysu je pracovní zatížení na střeše, nikoli nově ověřená hodnota z mapy lokality.

Reakce sloupků se rozdělují přes HEB do jeho dvou podpěrných zdí. Reakce vaznic na štítech a příčné vnitřní stěně i krokví na pozednicích se přenášejí do odpovídajících pasů. Výpočet je zopakován s příčně pevnými uloženími; výsledky obou variant jsou v JSON/CSV. Obě varianty mají stejné vstupní tíhy, rozdělení mezi podporami se může lišit.

## Materiálové předpoklady

Objemové tíhy v kN/m³: beton25; betonem vyplněné bednění24; VPC1.NP20, VPC2.NP18; Porfix6 včetně rezervy na provozní vlhkost a maltu; zakládací řada18; dřevo4,5; ocel78,5; cementový potěr22; EPS0,30; minerální vlna0,60; sádrovlákno12. SDK příčka0,35kN/m² svislé plochy; přidány orientační hmotnosti omítek, fasády a výplní otvorů. Jde o zatěžovací předpoklady, nikoli zaměnění suché katalogové hustoty za garantovanou návrhovou hodnotu.

## Omezení a další použití

Výsledky jsou vhodné pro porovnání zatížení jednotlivých pasů. Před dimenzováním je nutné doplnit skutečné geotechnické parametry, excentricity, místní tlaky pod pilíři a reakcemi nosníků, přenos přes překlady a základovou desku, vyztužení a zatěžovací kombinace. Není započten vítr a případný vztlak vody. Tíha venkovního schodiště a opěrných stěn mimo nosný systém domu není v pasových zatíženích zahrnuta.

V JSON je pro orientaci také nepříznivá obálka1,35G+1,5(Q+S) bez redukce vedlejšího proměnného zatížení; není vydávána za konečnou kombinaci podle české národní přílohy. Průměrné tlaky N/A nejsou průkazem únosnosti zeminy.

Podklady: [Porotherm – vlastní tíha210mm stropu](https://www.wienerberger.cz/content/dam/wienerberger/czech-republic/marketing/documents-magazines/technical/technical-product-info-sheet/wall/CZ_POR_TEC_Pth_strop.pdf), [Porfix P2-440 – suchá hustota440kg/m³](https://www.porfix.cz/produkty/porobetonove-zdivo/tvarnice-porfix-p10/). Podrobný rozpad: `build/house2/foundation_loads.json`; přehled pro tabulkový procesor: `build/house2/foundation_loads.csv`.

Reprodukce: `.venv-pdf/bin/python foundation_loads.py`. Skript nespouští Blender a nepřepisuje IFC ani oficiální výkresy.

[Půdorys zatížení – PDF](build/house2/foundation_loads.pdf) · [Editovatelný SVG](build/house2/foundation_loads.svg) · [Rozpad složek do CSV](build/house2/foundation_load_components.csv)

## Citlivost na uložení krokví

| Pas | Celkem, posuvné [kN] | Celkem, pevné [kN] | Rozdíl [kN] |
|---|---:|---:|---:|
| Východní obvodová | 826.7 | 874.2 | +47.5 |
| Západní obvodová | 694.5 | 744.5 | +50.0 |
| Uliční obvodová | 561.6 | 548.9 | -12.8 |
| Zahradní obvodová | 689.2 | 665.6 | -23.7 |
| S.03–S.04 | 478.2 | 466.1 | -12.1 |
| S.04–S.05 | 421.2 | 411.8 | -9.4 |
| Příčná stěna zahradních pokojů | 527.2 | 487.6 | -39.6 |
| S.01–S.02 | 218.1 | 218.1 | +0.0 |
| Samostatná patka komína | 33.4 | 33.4 | +0.0 |
