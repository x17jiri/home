# Zpřesnění porovnávacího výpočtu požárně otevřené střechy

**11. 12. 2026. Interní výpočet; nejde o konečný normový PNP.** Navazuje na [původní porovnání](pbr_roof_sensitivity.md). Vydané zprávy ani výkresy PBŘ se nemění.

**Historický scénář, nepoužívá se pro návrh.** Aktuální D.3-01/02/03 používají pᵥ = 40 kg/m² pro otvory a vyjímají střešní plášť podle čl. 8.15.4 b)1) ČSN 73 0802. Velké odstupy této studie se do návrhu nepřenášejí; její původní vstupy zůstávají pro porovnání. Okraje a přesahy střechy se posoudí samostatně.

**Závěr:** zpřesnění významně zmenšuje dosah před štíty a odstraňuje vypočtený přesah na chodník. Půdorysný průnik katastrálního obrysu domu na parcele 107 však zůstává přibližně **9,36 m²**, oproti původním 9,39 m². Tento soused je převážně proti bočnímu okapovému průmětu, který zůstává rozměrově stejný. Zpřesnění tedy neřeší tento průnik v posuzovaném scénáři celé střechy jako požárně otevřené.

## Co se zpřesnilo

1. **Štíty již nejsou celé obdélníky.** Horní obrys náhradního sálavého průmětu sleduje dvě střešní šikminy a hřeben; zůstává spodní pás až ke spodnímu okraji dřevěné obruby. Plocha každého štítového zdroje klesá z přibližně **37,92 na 19,82 m²**. Dva boční zdroje zůstávají obdélníkové, na vnější hraně přesahu.
2. **Příjem záření má společný směr.** Vodorovné složky vektoru ozáření všech právě viditelných zdrojů se sčítají při stejné výšce příjmu. Teprve tento součet se maximalizuje přes natočení jedné svislé přijímací plochy. Původní výpočet dovoloval každému zdroji jiný nejhorší směr.
3. **Žádná úleva ze záporných kosinů.** Norma výsledného vektoru se použije pouze tam, kde všechny paprsky dopadají na přední stranu takto natočené přijímací plochy. Jinak zůstává bezpečný součet samostatných mezí zdrojů. Tato náhradní mez byla potřebná v jednom z 1 415 bodů jemné sítě v pásmu ±0,5 kW/m² kolem rozhodné kontury. Výpočet na nejvíce exponovaném bodě sousedního obrysu ji nepotřeboval.

Polygonální integrace je analytická pomocí hran prostorového zorného úhlu. Ověření proti nezávislé plošné integraci trojúhelníku a proti analytickému obdélníku je součástí testů.

## Zachované předpoklady

- Střecha **9,94 × 9,74 m**; spodní okraj dřevěné obruby Z = **4,3300 m**, spodní okraj tašek Z = **4,5019 m**, hřeben Z = **8,1452 m**. Z jsou souřadnice modelu, nikoli nadmořské výšky.
- Žádná výjimka pro střešní plášť. Střešní průměty mají **pᵥ = 30 kg/m²**, deset oken a dveří **55 kg/m²**. Zdroje působí současně při stejné přijímací výšce. Rozhodná hustota toku je **18,5 kW/m²**.
- Bez stínění opěrnou zdí, terénem, vlastní stavbou nebo jinými domy. Výška příjmu se maximalizuje bez omezení na skutečná sousední okna nebo výšku sousední střechy.
- Půdorysné obálky se zvětšují o stejný **numerický přídavek 0,20 m** jako v původním porovnání.
- **Stále jde o náhradní svislé sálavé průměty.** Štítový trojúhelník není skutečná hořící plocha tašek ani průkaz otevřenosti zděného štítu. Výpočet neintegruje pouze dva skutečné šikmé povrchy tašek a neurčuje tvar či výšku plamenů nad střechou. Dřevěné okraje se neposuzují jako samostatné tenké zdroje. Nelze z něj přiznat skutečné konstrukci klasifikaci nebo prohlásit její nevyhovění.

## Vzdálenosti od vnějšího okraje střechy

Maximální půdorysné dosahy podle stran modelu domu. Zahrnují numerický přídavek 0,20 m; společná obálka střechy, oken a dveří.

| Směr | Původní obdélníkové přiblížení | Zpřesněný výpočet | Zmenšení |
|---|---:|---:|---:|
| Východ | 6,45 m | **6,45 m** | přibližně 0 m |
| Západ / vstupní fasáda | 6,67 m | **6,67 m** | přibližně 0 m |
| Ulice | 7,45 m | **5,77 m** | **1,68 m** |
| Zahrada | 7,72 m | **6,18 m** | **1,54 m** |

Samotná střecha bez oken a dveří: východ/západ **6,45 m**, ulice/zahrada **4,76 m**.

## Pozemky a sousedé

| Kontrola | Původně | Zpřesněno |
|---|---:|---:|
| Přesah na parcelu 107 a současně do katastrálního obrysu tamního domu | 9,39 m² | **9,36 m²** |
| Přesah na chodník, parcela 343/146 | 11,30 m² | **0 m²** |
| Nejkratší mezera obálky k domu na parcele 102 | 7,35 m | **7,35 m** |

Bez numerického přídavku zůstává průnik na parcelu 107 přibližně **7,46 m²**. Rozhodující průnik tedy nevzniká pouze přidáním rezervy.

Doplňková kontrola po katastrálním obrysu sousedů s krokem nejvýše 0,05 m a zahrnutím vrcholů dává při neomezené výšce příjmu maximum **24,85 kW/m²** pro parcelu 107 a **4,94 kW/m²** pro parcelu 102. Jde o maxima v rámci tohoto náhradního modelu; nejsou to hodnoty u konkrétních oken. Půdorysný průnik obálky s obrysem domu není sám o sobě průkazem průniku skutečného trojrozměrného PNP do jeho konstrukcí.

## Numerická kontrola a výstupy

Hrubá síť XY = 0,20 m, Z = 0,10 m; jemnější XY = 0,10 m, Z = 0,05 m. Navíc jsou zahrnuty výšky vrcholů a středů zdrojů. Hausdorffova změna obálky mezi sítěmi: okna **0,085 m**, střecha **0,126 m**, společná obálka **0,127 m**. Numerický přídavek zůstává 0,20 m; není univerzální zárukou chyby fyzikálního scénáře.

Prošlo **20 testů**: sedm nových testů polygonální integrace, společného směru, jednostranného příjmu, geometrie a škálování, plus třináct dosavadních testů.

```bash
MPLCONFIGDIR=/tmp/pbr-roof-matplotlib OPENBLAS_NUM_THREADS=1 .venv-pdf/bin/python pbr_roof_refined.py
MPLCONFIGDIR=/tmp/pbr-roof-matplotlib .venv-pdf/bin/python -m unittest test_pbr_roof_refined test_pbr_roof_sensitivity test_pbr_distances
```

- [Porovnávací mapa PDF](build/house2/pbr_roof_refined.pdf) — šedá přerušovaná čára: původní obálka; červená: zpřesněná.
- [Editovatelná mapa SVG](build/house2/pbr_roof_refined.svg).
- `build/house2/pbr_roof_refined.json` — vstupy, otisky původních modelových souborů, zdroje, kontury a výsledky.
- `build/house2/pbr_roof_refined.npz` — vypočtená pole a výšky maxim.

Normový kontext zůstává stejný jako v původní studii: [ÚÚR, stav 1. 1. 2026, strany 79–80](https://www.uur.cz/media/05vfh3pt/4-zdrave-zivotni-podminky-20260101.pdf#page=79). Toto zpřesnění nepotvrzuje použitelnost výjimky pro střechu, požární odolnost skutečného pláště ani jeho okrajů. Samostatně zůstává svislý PNP, dopad hořících částí, únikové cesty a opačný směr požáru od sousedů.
