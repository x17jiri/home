# Věnec pod pozednicí – vodorovný ohyb

**RD Lažánky · SO 01 · D.2.2-04 · dokumentace pro povolení stavby**

## 1. Konstrukce a materiály

Věnce na východní a západní stěně: **320 × 330 mm**, vystředěné na zdivu
šířky 240 mm, přesah **40 mm na každou stranu**. Ostatní části horního věnce
mají šířku zdiva pod nimi. Beton **C25/30**, výztuž **B500B, 4 Ø20**
v rozích průřezu; dva podélné pruty u každého bočního líce.
Uzavřené třmínky **Ø8 po 150 mm**. Krytí hlavních prutů 45 mm odpovídá
krytí vnějšího líce třmínků 37 mm.

Posuzuje se vodorovný ohyb a smyk od tíhy a sněhu. Věnec je průběžný
přes účinné boční podpory u uliční, příčné stěny zahradních pokojů
a zahradní stěny. Rozpětí mezi osami podpor **5,25 + 3,50 m**.
Výztuž je spojitá a řádně kotvená přes prostřední podporu i v nárožích;
neuvažuje se vetknutí konců.

![Statické schéma](<D.2.2-04. Věnec pod pozednicí – vodorovný ohyb – schéma.svg>)

## 2. Zatížení a odvození náhradního zatížení

Pro prostorový krov se uvažují stálé vrstvy **150 kg/m² skutečné šikmé
plochy**, navíc vlastní tíha nosného dřeva 450 kg/m³; sníh
**1,50 kN/m² vodorovného průmětu střechy**. Použity skutečné krokve,
průběžné vaznice, sloupky, sedla a příčné trámy; příčně pevná osedlání
na pozednicích. Vyhodnoceno 64 nezávislých vzorů sněhu při
**1,35G + 1,50S**, včetně jednostranného zatížení střechy.

Vodorovná síla každé krokve HEd se dělí její zatěžovací šířkou
ai = (rozteč vlevo + rozteč vpravo)/2. Nejvyšší místní hodnota na obou
stěnách je **17,08 / 0,930 = 18,37 kN/m**.
Pro přehledné ruční posouzení se zaokrouhluje nahoru na
**qEd = 20,00 kN/m**, rovnoměrně směrem ven z domu.
Jde již o **návrhové** zatížení; znovu se nenásobí součinitelem 1,50.

Samotné rozdělení síly na zatěžovací šířku nenahrazuje kontrolu bodových sil.
Proto byla navíc pro oba věnce ověřena každá současná sada skutečných
reakcí krokví včetně přesahů za koncové stěny. Náhradní zatížení pokrývá
největší kladné i záporné momenty a smyk v obou polích.

| Skutečné síly – pole [m] | MEd+ [kNm] | MEd−, abs. [kNm] | VEd [kN] |
|---|---:|---:|---:|
| 5,25 | 21,41 | 26,34 | 25,01 |
| 3,50 | 15,90 | 26,34 | 28,54 |

## 3. Výpočet náhradního spojitého nosníku

Pro konstantní tuhost a zatížení q1, q2 v jednotlivých polích:

MB = −(q1 L1³ + q2 L2³) / [8(L1 + L2)].

Pro obě plně zatížená pole je **MB = −20 × 2,6796875 = −53,59 kNm**.
Pro obálku kladných momentů a smyků se kromě obou plných polí zahrnují
také obě možnosti plného zatížení pouze jednoho pole. Nejde pouze
o kontrolu rovnoměrně zasněžené střechy.

## 4. Průřezová únosnost

Vodorovný ohyb: tlačená šířka b = 330 mm, účinná výška
**d = 320 − 45 − 20/2 = 265 mm**.
Tažená výztuž **As = 2 × π × 20²/4 = 628,3 mm²**;
příznivý účinek protilehlých prutů se nezapočítává.
Podle ČSN EN 1992-1-1 se použije γc = 1,50, γs = 1,15 a konzervativně
αcc = 0,85: **fcd = 14,17 MPa**, **fyd = 434,78 MPa**.

x = As fyd / (0,8 b fcd) = **73,04 mm**;
z = d − 0,4x = **235,78 mm**.

**MRd = As fyd z = 64,41 kNm**;
x/d = 0,276 < 0,45.
Stejná únosnost je pro oba směry ohybu díky symetrické výztuži.

Smyk v půdorysné rovině: dva účinné úseky uzavřeného třmínku Ø8,
Asw = **100,53 mm²**, s = **150 mm**,
z = 0,9d = **238,5 mm**. Pro θ = 45°:

**VRd,s = (Asw/s) z fyd cot θ = 69,50 kN**.

Tlaková diagonála: ν1 = 0,6(1 − fck/250) = 0,54;
**VRd,max = b z ν1 fcd / (cot θ + tan θ) = 301,05 kN**.
Použije se nižší hodnota **VRd = 69,50 kN**.
Minimální smyková výztuž: Asw/s = 0,670 ≥
0,264 mm²/mm; rozteč 150 ≤ 0,75d =
198,8 mm. Uzavřené třmínky musí být řádně zakotveny.

## 5. Výsledky pro náhradní zatížení 20 kN/m

| Pole [m] | MEd+ [kNm] | MEd−, abs. [kNm] | VEd [kN] | Ohyb | Smyk | Závěr |
|---|---:|---:|---:|---:|---:|---|
| 5,25 | 49,78 | 53,59 | 62,71 | 83,2 % | 90,2 % | **Vyhovuje** |
| 3,50 | 24,81 | 53,59 | 50,31 | 83,2 % | 72,4 % | **Vyhovuje** |

Náhradní zatížení má proti skutečné obálce krovu rezervu:
největší skutečný moment **26,34 kNm** využívá průřez na
**40,9 %**;
vyšší moment od zjednodušeného zatížení **53,59 kNm** na
**83,2 %**.

Kontrola citlivosti bez přenosu momentu přes prostřední podporu:
skutečné bodové reakce dávají pro prosté uliční pole
**31,28 kNm < 64,41 kNm**.
U náhradního rovnoměrného zatížení 20 kN/m je však průběžnost součástí
výše použité statické soustavy a konstrukčního návrhu.

## 6. Závěr a přenos sil

**Věnec 320 × 330 mm, 4 Ø20, třmínky Ø8/150, C25/30:
vodorovný ohyb a smyk od tíhy krovu a sněhu vyhovují.**
Návrhové reakce náhradního zatížení do uliční / prostřední / zahradní
boční podpory jsou nejvýše **44,62 / 113,02 / 31,50 kN na jednu stranu domu**;
skutečný model krovu dává **17,22 / 52,03 / 14,41 kN**.
Síly se přenesou spojitým vyztužením věnců a napojením příčných stěn;
protisměrné reakce obou stran domu nenahrazují kotvení.

Rozsah této dílčí kontroly je **mezní stav únosnosti vodorovného ohybu
a smyku**. Nezahrnuje kroucení od výškové excentricity pozednice,
kombinaci se svislými účinky, vítr, únosnost kotev a příčných podpor
ani mezní stavy použitelnosti. Tyto návaznosti nejsou doloženy samotným
výsledkem této průřezové kontroly.

Podklady: ČSN EN 1990, ČSN EN 1991-1-3, ČSN EN 1992-1-1
(ohyb čl. 6.1, smyk čl. 6.2.3, konstrukční zásady kap. 8 a 9);
D.2.2-03 Krov – základní posouzení.
