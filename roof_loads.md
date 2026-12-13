# Celkové svislé zatížení střechy

Datum: 13. 12. 2026. Početní podklad pro další posouzení krovu; model ani výkresy se nemění.

## Geometrie

Střecha má dvě roviny se sklonem **35,96°**. Hrubý vodorovný půdorys krytiny včetně přesahů je **9,94 × 9,74 m = 96,82 m²**. Celková hrubá šikmá plocha je **A = 96,82 / cos(35,96°) = 119,62 m²**. Pro tíhové zatížení se neodečítá malý otvor komína.

## Hmotnostní kontrola aktuální skladby

Krytina 60 kg/m² a kamenná vata 60 kg/m³ jsou zvolené výpočtové hmotnostní rezervy, nikoli údaje o již vybraných výrobcích. Fermacell se počítá horní hodnotou 1200 kg/m³ z výrobního rozmezí 1150 ± 50 kg/m³. Dřevo má pracovní hustotu 450 kg/m³. Konstrukční dřevo je oceněno objemy skutečných modelovaných prvků. Otvory nejsou váženy jako další tělesa.

| Složka skladby | Hmotnost [kg] | Síla [kN] |
|---|---:|---:|
| Střešní krytina | 7177,0 | 70,41 |
| Latě a kontralatě | 615,2 | 6,04 |
| Dřevěný záklop 24 mm | 1278,7 | 12,54 |
| SOLITEX MENTO 3000 | 17,8 | 0,17 |
| Kamenná vata 200 + 200 mm | 2870,8 | 28,16 |
| INTELLO | 6,6 | 0,07 |
| Fermacell 3 × 10 mm | 2905,5 | 28,50 |
| Rošt podhledu 40 × 60 mm po 400 mm | 217,9 | 2,14 |
| Doplňky, klempířské prvky a spojovací prostředky | 358,8 | 3,52 |
| **Skladba celkem bez hlavního nosného dřeva** | **15448,4** | **151,55** |

Vata je pro horní odhad započtena jako plných 400 mm na celé hrubé šikmé ploše včetně přesahů, bez odpočtu krokví. Nejde o návrh doplnit izolaci do přesahů. Plocha podhledu pochází ze skutečných šikmých i vodorovných desek; rošt 40 × 60 mm po 400 mm je doplněn výpočtem, protože jednotlivé latě roštu nejsou modelovány. Instalační mezera zůstává bez vaty. Tloušťka obálkové vrstvy krytiny není převáděna na hmotnost plného betonového tělesa.

## Hlavní nosné dřevo

| Prvky | Počet | Objem [m³] | Hmotnost [kg] |
|---|---:|---:|---:|
| Pozednice | 2 | 0,361 | 162,3 |
| Vaznice | 2 | 0,879 | 395,5 |
| Sloupky vaznic | 2 | 0,165 | 74,2 |
| Sedla | 2 | 0,140 | 63,2 |
| Příčné spojovací trámy | 4 | 0,242 | 108,7 |
| Krokve | 22 | 2,097 | 943,6 |
| Kleštiny | 22 | 0,493 | 222,0 |
| **Celkem** | | **4,377** | **1969,5** |

Součet položkového odhadu skladby a dřeva je **17,42 t**. Pro další tíhovou kontrolu je však zachována vyšší plošná rezerva skladby **150 kg/m² šikmé plochy**, tedy **17,94 t**, k níž se hlavní nosné dřevo přičítá jednou. Rezerva oproti položkovému odhadu skladby činí **2,49 t**.

## Největší celkový tíhový stav při zadaném sněhu

| Zatížení | Síla [kN] | Hmotnostní ekvivalent [t] |
|---|---:|---:|
| Skladba: 150 kg/m² po celé šikmé ploše | 176,02 | 17,94 |
| Hlavní nosné dřevo včetně pozednic | 19,32 | 1,97 |
| **Stálé zatížení G** | **195,34** | **19,91** |
| Sníh: 1,50 kN/m² vodorovného půdorysu | 145,22 | 14,80 |
| **G + S** | **340,56** | **34,72** |

Sníh 1,50 kN/m² je dosavadní projektový předpoklad zatížení střechy na vodorovném průmětu, nikoli hodnota sněhu na zemi. Nepřevádí se znovu tvarovým součinitelem. Plný sníh na obou rovinách dává největší celkovou tíhu z dosavadních sněhových stavů; nesymetrický sníh může přesto být rozhodující pro jednotlivé prvky.

Pro dosavadní jednoduchou tíhovou kombinaci **1,35 G + 1,50 S** vychází **481,54 kN** (hmotnostní ekvivalent **49,09 t**). Jde o zatížení zvětšené součiniteli pro posouzení únosnosti, nikoli o skutečnou hmotnost střechy.

## Rozsah

Tento výsledek je maximem uvedených tíhových a sněhových stavů, nikoli obálkou všech klimatických kombinací. Vítr, závěje a místní nahromadění sněhu nejsou tímto výpočtem ověřeny. Ze součtu nelze dovodit únosnost krokví, spojů nebo kotvení. Komín má vlastní podporu; jeho tíha ani tíha zdiva, věnců a podlah nejsou součástí tohoto součtu. Fotovoltaika není v aktuálním návrhu započtena. Plošná rezerva se nepřevádí na další plošné zatížení navíc k již zváženým vrstvám.
