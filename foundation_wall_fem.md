# Roznášení zatížení ve dvou stěnách – první 2D model

Datum: 12. 12. 2026. **Průzkumný pružný výpočet; nemění návrh základů ani oficiální dokumentaci.**

## Metoda a rozsah

Rovinná napjatost, lineárně pružné trojúhelníkové prvky T3; dva posuny v uzlu. Geometrie stěn, skutečných otvorů, věnců, podezdívek a výškového odskoku pasu pochází z modelu. Plošná tíha vychází z čisté geometrie s otvory. ŽB deska se uvažuje pouze v lokálním pruhu šířky pasu. Příčné stěny nemají přidělenou vzdálenou přírubovou tuhost; u obou konců stěny S.03–S.04 je zahrnut pouze fyzický lokální průnik příčné stěny a věnce.

Reakce MIAKO, podlah a vybavení se přebírají z dosavadního sestupu zatížení, po jednotlivých polohách a podlažích. Dvě varianty uložení krovu se posuzují odděleně. Zatížení G + Q + S je provozní porovnání s předpokladem Rdt = 150 kPa, nikoli nová geotechnická únosnost Rd.

Podloží: svislé Winklerovy pružiny pouze v tlaku; k = 5, 20 a 80 MN/m³. **Tyto tuhosti jsou zvolené citlivostní scénáře, nikoli výsledky průzkumu.** Pružiny na šikmém spodním líci mají tíhovou plochu podle vodorovného průmětu; boční odpor zeminy se neuvažuje. Jeden vodorovný posun je zajištěn proti tuhému posunu modelu.

### Pracovní tuhosti a překlady

| Materiál | Vyšší E [MPa] | Snížené E [MPa] |
|---|---:|---:|
| concrete | 30000 | 10000 |
| basement | 20000 | 7000 |
| vpc | 6000 | 2000 |
| aac | 1500 | 500 |
| lintel | 10000 | 3000 |

Poissonovo číslo 0,20. Tuhosti jsou pracovní předpoklady. Snížení E je citlivostní scénář; **nenahrazuje výpočet vzniku trhlin a ztráty tahové únosnosti zdiva.** Překlady nejsou v IFC samostatnými nosnými objemy. Nad otvory je proto pro tento pokus vyčleněn betonový ekvivalentní pruh výšky 250 mm s uložením do 250 mm, omezený skutečnou dostupnou geometrií. Jeho proveditelnost, výztuž a skutečná tuhost se tím nedokládají.

## Výsledky

Uvedené rozsahy zahrnují obě tuhosti konstrukce, tři tuhosti zeminy a dvě varianty krovu. Maximum průměru přes 1 m není totéž co špička kontaktního tlaku. Zkrácené průměrování přes 0,25 m pomáhá odlišit lokální koncentraci od rozprostřeného zatížení.

### Uliční obvodová – pas 800 mm

Síť 4144 uzlů / 7800 prvků, cílová velikost 160 mm. Dosavadní metoda bez roznesení: 117.5 kPa na 1 m při šířce 800 mm.

| Konstrukce | Krov | k [MN/m³] | Celkem [kN] | Průměr pasu [kPa] | Max. 1 m [kPa] | Max. 0,25 m [kPa] | Špička [kPa] |
|---|---|---:|---:|---:|---:|---:|---:|
| stiff | sliding | 5 | 591.6 | 80.0 | 88.4 | 89.1 | 89.4 |
| stiff | sliding | 20 | 591.6 | 80.0 | 88.3 | 89.1 | 89.3 |
| stiff | sliding | 80 | 591.6 | 80.0 | 88.2 | 88.8 | 89.0 |
| stiff | fixed | 5 | 578.9 | 78.2 | 86.6 | 87.4 | 87.6 |
| stiff | fixed | 20 | 578.9 | 78.2 | 86.6 | 87.3 | 87.5 |
| stiff | fixed | 80 | 578.9 | 78.2 | 86.5 | 87.1 | 87.2 |
| reduced | sliding | 5 | 591.6 | 80.0 | 88.3 | 89.1 | 89.3 |
| reduced | sliding | 20 | 591.6 | 80.0 | 88.3 | 88.9 | 89.1 |
| reduced | sliding | 80 | 591.6 | 80.0 | 87.9 | 88.2 | 88.2 |
| reduced | fixed | 5 | 578.9 | 78.2 | 86.6 | 87.3 | 87.6 |
| reduced | fixed | 20 | 578.9 | 78.2 | 86.5 | 87.1 | 87.4 |
| reduced | fixed | 80 | 578.9 | 78.2 | 86.1 | 86.4 | 86.5 |

Největší odchylka rovnováhy sil / momentu: 5.21e-08 kN / kNm. Podíl plochy zdiva s pružným hlavním tahem > 0,05 MPa: 0.2–0.2 %. Tah je upozornění na omezení pružného modelu, nikoli přiznaná únosnost zdiva.

V reprezentativním scénáři vytváří střešní reakce 32.80 kN přírůstek tlaku s maximem 4.50 kPa. Ekvivalentní délka F/(B × maximum přírůstku) je 9.12 m. Jde o popis vypočtené nerovnoměrné křivky, nikoli o skutečnou rovnoměrně zatíženou délku nebo normově předepsaný rozměr.

Tentýž scénář vyžaduje v pasu podélný ohyb až |M| = 5.5 kNm a smyk |V| = 19.9 kN. To jsou požadované vnitřní síly pružného modelu; únosnost pasu a jeho výztuže se zde neověřuje.

![Napětí a tlak v podloží](build/house2/foundation_wall_fem/front.png)

### S.03–S.04 – pas 800 mm

Síť 1837 uzlů / 3381 prvků, cílová velikost 160 mm. Dosavadní metoda bez roznesení: 156.2 kPa na 1 m při šířce 800 mm.

| Konstrukce | Krov | k [MN/m³] | Celkem [kN] | Průměr pasu [kPa] | Max. 1 m [kPa] | Max. 0,25 m [kPa] | Špička [kPa] |
|---|---|---:|---:|---:|---:|---:|---:|
| stiff | sliding | 5 | 503.1 | 112.9 | 120.9 | 122.2 | 122.6 |
| stiff | sliding | 20 | 503.1 | 112.9 | 120.8 | 122.0 | 122.4 |
| stiff | sliding | 80 | 503.1 | 112.9 | 120.4 | 121.2 | 121.5 |
| stiff | fixed | 5 | 491.1 | 110.2 | 118.2 | 119.5 | 119.9 |
| stiff | fixed | 20 | 491.1 | 110.2 | 118.1 | 119.3 | 119.7 |
| stiff | fixed | 80 | 491.1 | 110.2 | 117.7 | 118.6 | 118.9 |
| reduced | sliding | 5 | 503.1 | 112.9 | 120.9 | 122.1 | 122.5 |
| reduced | sliding | 20 | 503.1 | 112.9 | 120.5 | 121.5 | 121.8 |
| reduced | sliding | 80 | 503.1 | 112.9 | 119.4 | 119.5 | 119.5 |
| reduced | fixed | 5 | 491.1 | 110.2 | 118.1 | 119.4 | 119.8 |
| reduced | fixed | 20 | 491.1 | 110.2 | 117.9 | 118.8 | 119.2 |
| reduced | fixed | 80 | 491.1 | 110.2 | 116.8 | 116.9 | 116.9 |

Největší odchylka rovnováhy sil / momentu: 1.68e-08 kN / kNm. Podíl plochy zdiva s pružným hlavním tahem > 0,05 MPa: 0.1–0.1 %. Tah je upozornění na omezení pružného modelu, nikoli přiznaná únosnost zdiva.

V reprezentativním scénáři vytváří střešní reakce 29.98 kN přírůstek tlaku s maximem 6.85 kPa. Ekvivalentní délka F/(B × maximum přírůstku) je 5.47 m. Jde o popis vypočtené nerovnoměrné křivky, nikoli o skutečnou rovnoměrně zatíženou délku nebo normově předepsaný rozměr.

Tentýž scénář vyžaduje v pasu podélný ohyb až |M| = 6.6 kNm a smyk |V| = 35.9 kN. To jsou požadované vnitřní síly pružného modelu; únosnost pasu a jeho výztuže se zde neověřuje.

![Napětí a tlak v podloží](build/house2/foundation_wall_fem/s03_s04.png)

## Kontrolované porovnání otvorů

Pouze otvory v 1.PP jsou ve srovnávací variantě pomyslně vyplněny betonovým zdivem. Přibude jejich vlastní tíha; ostatní geometrie a vnější zatížení jsou stejné. Oba výpočty používají snížené tuhosti, posuvné uložení krovu a k = 20 MN/m³. Síla ve stěně se kontroluje vodorovným řezem v Z = −1,00 m, tedy přes pilíře mezi otvory. Lokální hodnota je průměrována přes 0,25 m; tlak pod pasem přes 1,00 m.

| Stěna | Otvory | Celkem [kN] | Max. síla v řezu stěny [kN/m] | Max. tlak pod pasem na 1 m [kPa] |
|---|---|---:|---:|---:|
| Uliční obvodová | Skutečné | 591.6 | 110.3 | 88.3 |
| Uliční obvodová | 1.PP vyplněno | 639.8 | 41.2 | 89.8 |
| S.03–S.04 | Skutečné | 503.1 | 147.7 | 120.5 |
| S.03–S.04 | 1.PP vyplněno | 517.8 | 86.9 | 121.2 |
## Kontrola sítě

| Stěna | Tuhost / krov / k | Max. 1 m, hrubá [kPa] | Jemná [kPa] | Změna |
|---|---|---:|---:|---:|
| Uliční obvodová | reduced-sliding-k20000 | 88.25 | 88.26 | 0.00 % |
| S.03–S.04 | reduced-sliding-k20000 | 120.54 | 120.50 | -0.03 % |

## Co lze a nelze z výsledku vyvodit

- Model zachovává polohy a velikosti sil a přesměrovává je kolem otvorů. Není předepsán úhel roznesení 60° ani délka jednoho metru.
- Výsledky jsou závislé na pružném spojení jednotlivých materiálů; stavební spáry, odtržení zdiva a tahové trhliny nejsou řešeny.
- Pružný model nesmí být použit jako doklad únosnosti zdiva, překladů, stěn ani pasu. Modelové tahy, ohyb a smyk je nutné pokrýt skutečným nosným řešením.
- Nejsou modelovány prostorové účinky celého domu, boční zemní tlak, excentricita napříč pasem ani redistribuce zatížení mezi všemi křížícími se pasy. Jednotlivé modely nelze sečíst jako nezávislé části domu.
- Vrcholová napětí u ostrých koutů a na hranách podloží závisejí na síti. Žádné automatické „vyhovuje“ se z tohoto pokusu nevydává a žádná šířka pasu se nemění.

## Úhly roznesení

60° od vodorovné znamená boční rozšíření h / tan(60°) = 0,577 h na každé straně. Poměr 2 svisle : 1 vodorovně znamená 0,5 h na každé straně, tedy 63,435° od vodorovné. Geometricky jsou blízké. Pravidlo pro místní tlak ve zdivu a pravidlo pro vyložení základového pasu jsou však různé kontroly a nelze jimi bez dalšího nahradit podélný ohyb pasu a interakci se zeminou.

## Reprodukce

`OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/foundation-matplotlib .venv-pdf/bin/python foundation_wall_fem.py`

Vstupy, zdrojové kontrolní součty, tlaky všech variant, zatěžovací soupis a reprezentativní síť / napětí jsou uloženy v `build/house2/foundation_wall_fem/`. Přepínač `--reuse-inputs` dovoluje opakovat výpočet bez nové tvorby IFC v paměti; kontroluje aktuálnost zdrojů.
