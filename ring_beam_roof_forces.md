# Věnec pod pozednicí – skutečné vodorovné síly z modelu krovu

Interní podklad, 14. 12. 2026. Žádné změny geometrie nebo výztuže domu,
žádný zásah do vydané dokumentace. Navazuje na první odhad 2000 kgf/m.

## Model a zatížení

- Stavebníkem potvrzené boční podepření u uliční, zahradní a příčné stěny
  zahradních pokojů. V modelu se tyto **předpokládají jako účinné tuhé boční
  podpory**; jejich pevnost a ukotvení se tímto výpočtem nedokládají.
- Osy podpor y = 0,12, 5,37, 8,87 m: skutečná rozpětí
  **5,25 + 3,50 m**. Koncové rotace jsou volné; nad prostřední podporou
  zůstává momentová kontinuita věnce.
- Průřez věnce 240 mm napříč stěnou ×330 mm na výšku. Vodorovný ohyb
  se počítá v rovině půdorysu. Konstantní tuhost po délce; pro srovnání
  je navíc vyčísleno nezávislé prosté uložení obou polí.
- Krov podle současného `house2.py`: C22, vaznice 180×260 mm, skutečné
  sloupky a tlaková sedla, čtyři příčné trámy; bez experimentálních spojek
  u každé krokve. Stálé vrstvy **150 kg/m² skutečné šikmé plochy**,
  vlastní tíha nosného dřeva 450 kg/m³; sníh **1,50 kN/m² vodorovného průmětu**.
- **Příčně pevná osedlání krokví**. Spoje na vaznicích odpovídají
  dosavadnímu prostorovému modelu. Počítá se všech **64 nezávislých
  sněhových vzorů** (tři podélné části ×dvě střešní roviny, bez/plný sníh).
  Každý vzor samostatně v MSP G+S a MSÚ 1,35G+1,50S; tlakové kontakty
  sedel se pro každý vzor otevírají/zavírají podle výsledku.
- Do věnce se pro každý případ přenáší **celá současná sada reakcí**, nikoli
  součet nezávislých maxim jednotlivých krokví. Krátké přesahy krokví mimo
  koncové stěny se zachovávají včetně odpovídajících momentových účinků;
  zatížení musí přes pozednici a kotvy přejít do konce betonového věnce.

## Vypočtené síly

| Pole | Rozpětí [m] | Kladný moment MSP [kNm] | Kladný moment MSÚ [kNm] | Smyk MSÚ [kN] |
|---|---:|---:|---:|---:|
| Uliční pole | 5,25 | 15,09 | 21,41 | 25,01 |
| Zahradní pole | 3,50 | 11,05 | 15,90 | 28,54 |

Záporný moment nad prostřední podporou: MSP
**-18,63 kNm**,
MSÚ **-26,34 kNm**.
Kladné momenty namáhají v tahu vnější líc, záporné vnitřní líc věnce;
modelová rohová výztuž je na obou stranách.

| Přenos do boční podpory – jedna strana domu | MSP [kN] | MSÚ [kN] |
|---|---:|---:|
| Uliční stěna | 12,14 | 17,22 |
| Stěna zahradních pokojů | 36,80 | 52,03 |
| Zahradní stěna | 10,07 | 14,41 |

Tyto reakce jsou **obálky jednotlivých podpor** a nemusí nastat současně.
V opačné obvodové stěně mají síly opačný globální směr (směřují ven z domu).
Při symetrickém zatížení se musí mezi obvodovými stěnami uzavřít tahovým
ztužujícím systémem; opačné globální směry neznamenají nulové lokální kotvení.

Největší vodorovná síla od jedné krokve: MSP
**12,06 kN**, MSÚ
**17,08 kN**,
y = 7,21 m.
Místní ekvivalent MSÚ na zatěžovací šířku 0,93 m:
**18,37 kN/m**;
nejde o rovnoměrné zatížení celého věnce.
Součet tlaku do celé jedné pozednice nejvýše MSP 56,45 kN,
MSÚ 79,83 kN.

## Vliv průběžnosti a předběžný význam

Při nezávislém prostém uložení polí (bez přenosu momentu nad prostřední
podporou) roste největší moment MSÚ uličního pole na
**31,28 kNm**,
zahradního na **24,55 kNm**.
Skutečná průběžnost a vyztužení přes tuto podporu jsou tedy významné.

Pro srovnání: předchozí hrubý odhad 2 t/m na prostém rozpětí 5 m dával
MEd ≈92 kNm. Současný model místo něj dává obálku průběžného věnce
nejvýše **26,34 kNm**. Předběžná ohybová únosnost dvou tažených Ø16
z prvního odhadu (C25/30/B500, bez příznivého vlivu protilehlé výztuže)
byla přibližně29,4 kNm, tedy nyní vychází samotný ohyb blízko90 %.
**To není dokončené posouzení věnce:** zbývají skutečná výztuž, třmínky,
trhliny a dlouhodobé deformace, kotvení a přenos do příčných podpor,
excentricity a kroucení od výškové polohy připojení pozednice.

## Meze výpočtu a kontrola

Jde o jednosměrný přenos sil: krov má příčně pevné pozednice, věnec je
pak samostatně zatížen jejich reakcemi. Pružné posuny věnce nejsou zpětně
zavedeny do krovu. Přesná interakce, nerovnoměrné popraskání a poddajnost
podpor mohou měnit rozdělení sil. Tabulky věnce pokrývají ohyb a smyk
v půdorysné rovině; nejde o úplnou kombinaci svislých účinků a kroucení.
Toto jsou účinky tíhy a sněhu;
**vítr, sání a kapacity kotev nejsou zahrnuty**. Nejde o nové normové
odvození sněhového zatížení ani návrh pro provádění.

Statika věnce ověřena uzavřenými řešeními pro středové břemeno,
stejná sousední pole a konzolu; obecný nesymetrický případ porovnán
s nezávislým modelem PyNite. Rovnováha celého krovu i každého zatíženého
věnce se kontroluje silově a momentově. Jednotlivé varianty jsou zachovány
v JSON a úplné reakce krokví i podpor v CSV.

![Obálka sil a momentů](build/house2/ring_beam_roof_forces/ring_beam_forces.svg)

Podklady: ČSN EN1990, ČSN EN1991-1-3; pro koncepci průběžného železobetonu
[EN1992-1-1, kap.5 – pružná analýza](https://gmcconcrete.co.uk/pdf/EuropeanStandard.pdf).
Výsledky nejsou prezentovány jako autorizační statický posudek.
