# Vaznice – zkouška dalšího příčného trámu v zahradním poli

Analýza 13. 12. 2026. **Pouze porovnání variant; `house2.py`, IFC a výkresy
nebyly změněny.** Výpočet `purlin_garden_connector_check.py`, výsledky a
kontrolní součty v `build/house2/purlin_garden_connector_check/results.json`.

## Poloha a geometrie

- Současné řady příčných trámů: **y = 0,42; 2,74; 5,76; 8,57 m**.
- Trám v **y = 2,74 m** je přímo v řadě sloupků.
- Současný zahradní trám v y = 5,76 m leží pouze 0,39 m za osou prostřední
  zděné podpory vaznic; není uprostřed zahradního rozpětí.
- Nová zkušební řada: **y = (5,37 + 8,87)/2 = 7,12 m**. Nový příčný trám má
  stejný průřez **160 × 160 mm**, světlou délku mezi vaznicemi **2,36 m** a
  hmotnost přibližně **27 kg** při 450 kg/m³.
- Žádná další svislá podpora není přidána. Trám je připojen do boků obou vaznic
  stejně jako dosavadní příčné trámy; jeho vlastní tíha je započtena.

## Porovnání příčného pohybu při tíze a sněhu

Plná tíha střechy 150 kg/m² šikmé plochy + vlastní tíha dřeva; sníh
1,50 kN/m² vodorovné plochy. Ověřena samotná tíha, plný sníh a sníh pouze
na jedné střešní rovině. Spoje bez prokluzu; zděná uložení příčně pevná.
Výsledky jsou okamžité absolutní posuny ve směru X v zahradním poli.

| Uložení krokví na pozednici | Současné uspořádání [mm] | S přidaným trámem [mm] | Snížení |
|---|---:|---:|---:|
| Příčně posuvné | 0,609 | 0,126 | 79 % |
| Příčně pevné | 0,669 | 0,486 | 27 % |

V posuvné variantě se maximum zahradního pole přesune z y ≈ 7,19 m na
y ≈ 7,88 m, mezi nový trám a trám u zahradního štítu.

Maximální pohyb **celých vaznic** se v příčně pevné variantě téměř nemění
(0,752 → 0,751 mm), protože rozhodující místo je v uliční části. Výše uvedené
zlepšení se týká zahradního pole, nikoli takto velkého snížení celého maxima.

## Přímá zkouška sdílení jedné síly

V místě zkušebního trámu působí **1 kN ve směru +X pouze na P1**. Jde o
přírůstky proti samotné tíze; nejde o návrhové větrné zatížení.

| Uložení | Varianta | P1, zatížená [mm] | P2 [mm] |
|---|---|---:|---:|
| Posuvné krokve | Současná | 0,3010 | 0,2466 |
| Posuvné krokve | S trámem v y = 7,12 m | 0,2759 | 0,2717 |
| Pevné krokve | Současná | 0,1136 | 0,0609 |
| Pevné krokve | S trámem v y = 7,12 m | 0,0894 | 0,0851 |

Nový trám zlepšuje zapojení druhé vaznice. Přírůstek zatížené vaznice se sníží
o přibližně **8 %**, respektive **21 %**. Střecha již obsahuje další propojení
krokvemi, kleštinami a příčnými trámy, proto nejde o přechod od dvou zcela
nezávislých vaznic k ideálně společnému působení.

Kontrolní dvojice sil po 1 kN na obě vaznice stejným směrem dává v místě
nového trámu prakticky stejný společný přírůstek před jeho přidáním i po něm
(0,548 mm pro posuvné krokve, 0,175 mm pro pevné). To je slučitelné se sdílením
síly působící pouze na jednu vaznici.

## Síly a závěr pro koncepci

Nový trám má ve zkoušených MSÚ případech maximální osovou sílu **14,44 kN**;
jeho spoj musí tuto sílu přenášet. Přidání trámu tedy zmenšuje relativní posun
prostřednictvím skutečného přenosu síly, nikoli zavedením nové podpory do země.

Zkoušené případy nevedou k překročení dosavadních průřezových kritérií vaznic
(nejvýše přibližně 76 % v konzervativním ohybovém součtu a 91 % v doplňkové
interakci smyku a kroucení). Toto porovnání čtyř základních sněhových stavů
nenahrazuje nové úplné obálkové posouzení, pokud se varianta zapracuje do domu.

**Přidaný trám v y = 7,12 m je účinné doplnění pro příčné sdílení zatížení
v zahradním poli.** Současné deformace jsou již malé; zkouška sama neprokazuje,
že tento trám musí být přidán kvůli porušení limitu. Celkové zavětrování při
větru a únosnost skutečných spojů zůstávají samostatnými návaznostmi.

Rovnováha sil a momentů ověřena u všech 40 kombinací čtyř variant; přidaný
výpočtový uzel pro diagnostickou sílu nemění běžný výsledek současné varianty
oproti předchozí analýze v řádu významném pro tento závěr. Maxima zahradních
posunů jsou hledána jako polynomická extréma po všech úsecích nosníku.
