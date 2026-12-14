# D.2.2-03. Krov – základní posouzení

**SO 01 – RD Lažánky · dokumentace pro povolení záměru**  
Lažánky u Blanska, parc. č. 105 · investor Ing. Jiří Bobek  
Hlavní inženýr projektu: Ing. Josef Chovan · datum výpočtu: **14. 12. 2026**

### 1. Rozsah, materiály a zatížení

Výpočet ověřuje ohyb, smyk, otlačení dřeva a průhyby při vlastní tíze a sněhu.
Krokev je posouzena jako prostý nosník v poli mezi pozednicí a vaznicí;
vaznice jsou posouzeny v prostorovém modelu současného krovu. Kapitola 6
ověřuje delší HEB160 pod sloupkem, mezi východní stěnou a stěnou u koupelny.

| Vstup | Návrhový předpoklad |
|---|---|
| Nosné dřevo | C22; objemová hmotnost pro tíhu 450 kg/m³ |
| Vrstvy pro kontrolu krokve | **135 kg/m² šikmé plochy**, zatěžovací šířka **1,00 m**; vlastní tíha krokve navíc |
| Vrstvy pro vaznice a obálku otlačení | **150 kg/m² šikmé plochy** + vlastní tíha nosného dřeva |
| Sníh na střeše | **1,50 kN/m² vodorovného průmětu** |
| MSÚ / MSP | 1,35 G + 1,50 S / G + S |
| Třída provozu a součinitele | Třída 2; γM = 1,30; kmod = 0,80 se sněhem, 0,60 pro samotnou tíhu; kdef = 0,80; ψ₂,sníh = 0 |

C22: fm,k = 22 MPa, fv,k = 3,8 MPa, fc,90,k = 2,4 MPa; Emean = 10 000 MPa,
Gmean = 630 MPa. Pro kombinaci se sněhem fm,d = **13,538 MPa**,
fv,d = **2,338 MPa**, fc,90,d = **1,477 MPa**. Smyk s kcr = 0,67.

### 2. Krokev 80 × 200 mm

![Statické schéma krokve](<D.2.2-03. Krov – základní posouzení – krokev.svg>)

Vodorovná vzdálenost podpor **2,98 m**, rozpětí po sklonu
**3,682 m**. Svislé čárové zatížení gk = **1,395 kN/m**,
sk = **1,214 kN/m**; pro ohyb se násobí cos(sklon).
W = 533 333 mm³, I = 53,333 × 10⁶ mm⁴.
Skutečná největší zatěžovací šířka současného rozmístění je **0,95 m**.

| Kontrola | Výsledek | Mez / využití | Hodnocení |
|---|---:|---:|---|
| Ohyb | MEd = 5,08 kNm | MRd = 7,22 kNm; 70,4 % | **Vyhovuje** |
| Smyk | τd = 0,772 MPa | 2,338 MPa; 33,0 % | **Vyhovuje** |
| Otlačení v uložení | Podrobná tabulka v kap. 4 | Nejvýše 85,8 % | **Vyhovuje** |
| Okamžitý průhyb | **9,90 mm** | L/300 = 12,27 mm | **Vyhovuje** |
| Konečný průhyb | **14,13 mm** | L/250 = 14,73 mm | **Vyhovuje** |

MEd = qd L²/8; VEd = qd L/2. Průhyb zahrnuje ohybovou i smykovou deformaci:
u = 5qL⁴/(384EI) + qL²/[8(5/6)GA]. Konečný průhyb **ufin = 1,8 uG + uS**,
bez nadvýšení. Výsledek platí pro plný průřez v poli a uvedené zatížení mezi
podporami. Přesahy, osedlání a styčníky mají návazný tesařský detail.

## 3. Vaznice 180 × 260 mm

![Statické schéma vaznice](<D.2.2-03. Krov – základní posouzení – vaznice.svg>)

Dvě vaznice **C22 v jednom kuse**, uložené na obou štítech, sloupku se sedlem
a prostřední nosné stěně. Rozpětí **2,62 + 2,63 + 3,50 m**. Sedlo délky
**1,50 m** je samostatný nosník s tlakovým kontaktem; společný tuhý průřez se
nezapočítává. Ponechány čtyři skutečné řady příčných trámů a kleštiny.

Výsledky jsou obálkou **64 sněhových vzorů** ve třech podélných oblastech
obou rovin a obou variant příčného uložení krokví (posuvné / pevné).
Všechny níže uvedené hodnoty jsou horší z obou vaznic.

| Kontrola | Největší využití | Podmínka | Hodnocení |
|---|---:|---:|---|
| Ohyb kolem obou os + osová síla | **78,3 %** | η ≤ 1,00 | **Vyhovuje** |
| Smyk ve dvou směrech | **83,1 %** | τd ≤ fv,d | **Vyhovuje** |
| Doplňková interakce smyk–kroucení | **91,8 %** | ητ ≤ 1,00 | **Vyhovuje** |
| Otlačení v uložení včetně sedel | **84,4 %** | Kapitola 4 | **Vyhovuje** |

Ohybové účinky kolem obou os se sčítají konzervativně bez příznivého km = 0,7.
Pro klopení je ověřena celá délka vaznice s přídavkem 2h, E005 = 6 700 MPa;
**kcrit = 1,00** při zajištění proti přetočení na podporách.
Silové obálky se kombinují nepříznivě; pro doplňkovou kontrolu je použito
ητ = (τy/fv,d)² + (τz/fv,d)² + τtor/fv,d, bez zvýšení únosnosti tvarem.

### Průhyby jednotlivých polí

| Rozpětí [m] | Okamžitý [mm] | L/300 [mm] | Konečný [mm] | L/250 [mm] | Hodnocení |
|---|---:|---:|---:|---:|---|
| 2,62 | 1,53 | 8,73 | 2,12 | 10,48 | **Vyhovuje** |
| 2,63 | 0,99 | 8,77 | 1,25 | 10,52 | **Vyhovuje** |
| 3,50 | 4,43 | 11,67 | 6,31 | 14,00 | **Vyhovuje** |

Průhyby jsou vztaženy ke spojnici deformovaných podpor. Konečný průhyb
zahrnuje dotvarování při kdef = 0,80; v rámci prvního řádu je řešen ekvivalentní
kombinací 1,80 G + S. Globální prutový model používá Eulerovu–Bernoulliho teorii.
Uvedené konečné průhyby vaznic splňují také srovnání L/300.

**Vaznice vyhovují uvedeným průřezovým a průhybovým kontrolám při tíze a sněhu.**
Zachovat průběžné provedení, polohy podpor a pozitivní příčné a torzní
zajištění vaznic v uloženích.

## 4. Otlačení dřeva v uložení

Reakce jsou vyhledány ze všech 64 sněhových vzorů a obou variant uložení krokví
v prostorovém modelu s vyšší tíhou vrstev **150 kg/m²**. Otlačení krokví tak
není omezeno pouze reakcí z prostého pole v kapitole 2.

| Styk / posuzovaný prvek | FEd [kN] | σd / fd [MPa] | Využití | Hodnocení |
|---|---:|---:|---:|---|
| Krokev–pozednice: krokev | 21,19 | 2,649 / 3,089 | 85,8 % | **Vyhovuje** |
| Krokev–pozednice: pozednice | 21,19 | 1,514 / 1,846 | 82,0 % | **Vyhovuje** |
| Krokev–vaznice: krokev | 14,23 | 1,779 / 3,089 | 57,6 % | **Vyhovuje** |
| Krokev–vaznice: vaznice | 14,23 | 1,016 / 1,477 | 68,8 % | **Vyhovuje** |
| Vaznice–štítová stěna¹ | 30,51 | 0,706 / 1,477 | 47,8 % | **Vyhovuje** |
| Vaznice–prostřední stěna¹ | 54,80 | 1,015 / 1,477 | 68,7 % | **Vyhovuje** |
| Vaznice–sedlo | 43,90 | 0,813 / 1,477 | 55,0 % | **Vyhovuje** |
| Sedlo–sloupek: dřevo sedla | 43,90 | 1,247 / 1,477 | 84,4 % | **Vyhovuje** |

¹ U podpor ve zdivu se tato tabulka vztahuje na **otlačení dřeva vaznice**.
Únosnost zdiva, podkladních bloků a překladů patří do posouzení svislých
nosných konstrukcí s těmito soustředěnými reakcemi.

### Uvažované kontaktní plochy a podmínky

- **Krokev–pozednice / vaznice:** plné vodorovné osazení nejméně **100 mm**
  v celé šířce krokve **80 mm**. Tlak v krokvi pod úhlem ke vláknům, kc,90 = 1,5
  pro diskrétní podporu; podmínky délky a odstupu podpor podle ČSN EN 1995-1-1,
  čl. 6.1.5 a 6.2.2. Rozhodující návrhová pevnost pod úhlem je **3,089 MPa**.
- **Pozednice a vaznice pod krokví:** účinná délka podél vláken **80 + 30 + 30 =
  140 mm**. Na souvisle podepřené pozednici kc,90 = 1,25; u přesahů je samostatně
  zahrnuto kc,90 = 1,0. U vaznice je konzervativně kc,90 = 1,0.
- **Vaznice na štítu / prostřední stěně:** skutečné uložení **180 × 240 mm**,
  respektive **180 × 300 mm**; kc,90 = 1,0, bez zvětšení účinné plochy.
- **Vaznice–sedlo:** souvislý rovinný kontakt nejméně **180 × 300 mm** uvnitř
  sedla délky 1500 mm. Konzervativně uvažována celá reakce sloupku včetně
  vlastní tíhy sedla; kc,90 = 1,0.
- **Sedlo–sloupek:** skutečný kontakt **160 × 160 mm**, účinná plocha v sedle
  **160 × 220 mm** po zvětšení o 30 mm na každou stranu podél vláken;
  kc,90 = 1,0. Skutečné vzdálenosti od konců sedla toto rozšíření umožňují.

### 5. Zásady provedení a závěr

Nosné dřevo musí odpovídat třídě C22. Kontakty provést rovinné, bez lokálních
bodových opor; zachovat uvedené minimální plochy. Osedlání nesmí oslabit
výpočtový průřez v poli. Zářezy, spojovací prostředky, kotevní podklady a
zajištění proti posunu a přetočení jsou předmětem prováděcích detailů.
Koncepce jejich přenosu musí zachovat podporové podmínky použité ve výpočtu.

**Krokve a vaznice v uvedeném rozsahu vyhovují ohybu, smyku, otlačení dřeva
a okamžitému i konečnému průhybu. Delší HEB160 vyhovuje kontrolám v kapitole 6.**
Jde o dílčí posouzení prvků při tíze a
sněhu; zatížení větrem a dimenzování kotev nejsou předmětem tohoto dokumentu.
Případná fotovoltaika musí být zahrnuta do uvedené tíhové meze; samostatná
rezerva pro dodatečnou FVE se k zatížení krokví nepřičítá.

**Normové podklady:** ČSN EN 1990; ČSN EN 1991-1-3; ČSN EN 1995-1-1;
ČSN EN 338. Doplňkový interakční vztah pro smyk a kroucení odpovídá postupu
NCCI používanému s EN 1995-1-1; je zde uveden výslovně jako přijaté kritérium.
Ocelový průvlak: ČSN EN 1993-1-1 a ČSN EN 1993-1-5.
## 6. Delší HEB160 pod sloupkem vaznice

![Statické schéma HEB](<D.2.2-03. Krov – základní posouzení – HEB.svg>)

HEB160 z oceli **S235**, prosté uložení délky **100 mm** na obou
stěnách; světlost **3,480 m**, výpočtové rozpětí mezi středy
uložení **3,580 m**, celková délka **3,680 m**.
Sloupek působí 2,910 m od východní podpory. E = 210 GPa,
Iy = 2492 cm⁴, Wel,y = 311,5 cm³,
Av,z = 17,59 cm²; γM0 = γM1 = 1,00.
Beton mezi pásnicemi se započítává pouze do tíhy, bez spolupůsobení.

Síla sloupku je obálkou stejného modelu se **150 kg/m²** vrstev, 64 sněhovými
vzory a oběma variantami příčného uložení: **PEd = 43,90 kN**,
pro průhyb **Pk = 30,93 kN**. Zahrnuje vlastní tíhu sloupku a sedla.
Navíc gk = **2,418 kN/m** (ocel, betonová výplň, konzervativní pás
stropu a podlahy šířky 280 mm), qk = **0,840 kN/m**
z užitného zatížení 3,00 kN/m². MIAKO nosníky jsou s HEB rovnoběžné;
jejich koncové reakce na tento průvlak nepůsobí. Zatížení 1,35G + 1,50S + 1,50Q
je použito bez redukce souběhu proměnných zatížení.

| Kontrola | Výsledek | Mez / využití | Hodnocení |
|---|---:|---:|---|
| Ohyb, pružná únosnost | MEd = 28,32 kNm | MRd = 73,20 kNm; 38,7 % | **Vyhovuje** |
| Klopení, celé rozpětí | Mb,Rd = 47,52 kNm | 59,6 % | **Vyhovuje** |
| Smyk | VEd = 43,78 kN | Vpl,Rd = 238,66 kN; 18,3 % | **Vyhovuje** |
| Místní tlak do stojiny pod sloupkem | 43,90 kN | FRd = 457,47 kN | **Vyhovuje** |
| Místní tlak do stojiny na podpoře | 43,78 kN | FRd = 267,48 kN | **Vyhovuje** |
| Otlačení paty dřevěného sloupku | 1,715 MPa | fc,0,d = 12,308 MPa | **Vyhovuje** |
| Okamžitý průhyb, G + S + Q | **4,55 mm** | L/300 = 11,93 mm | **Vyhovuje** |
| Konečný pružný průhyb HEB | **4,55 mm** | L/250 = 14,32 mm | **Vyhovuje** |

Klopení: vidlicové zajištění na obou podporách, volná deplanace, bez mezilehlého
zajištění; konzervativně C1 = 1,0, C2 = 2,0, zatížení na horní pásnici,
Mcr = 86,73 kNm, χLT = 0,649, křivka b.
VEd ≤ 0,5 Vpl,Rd, proto se ohybová únosnost nesnižuje smykem.
Stojina podle ČSN EN 1993-1-5, kap. 6, s konzervativním kF = 2 a plným
rovinným kontaktem: sloupek 160 mm, podpora 100 mm; bez příznivého vlivu výplně.
Interakce místního tlaku a ohybu ηF + 0,8ηM = 0,473 ≤ 1,40.
Průhyb zahrnuje ohyb a horní mez smykové deformace. Ocel při běžné teplotě
nedotvaruje; uvedený konečný průhyb nezahrnuje sedání zdiva ani deformaci dřeva.

Reakce na podporách **16,31 / 43,78 kN**. Nejvyšší průměrný
tlak pod pásnicí 160 × 100 mm je **2,74 MPa**;
jde o vstup pro návrh zdiva a roznášecích podkladů, nikoli jejich ověření.
Sloupek uložit přes pevnou celoplošnou podložku přímo na horní pásnici,
bez přenosu síly plovoucí skladbou podlahy.
**HEB160 v uvedeném rozsahu: Vyhovuje.** Požární odolnost řeší PBŘ.
