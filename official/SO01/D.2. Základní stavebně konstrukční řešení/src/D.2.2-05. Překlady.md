# Překlady

**RD Lažánky · SO 01 · D.2.2-05 · dokumentace pro povolení stavby**

Zpráva postupně zahrnuje překlad garážových vrat, překlad pod vaznicí
nad velkým otvorem mezi kuchyní a obývacím pokojem a překlady otvorů
šířky 1 675 mm v 1.NP. Pro všechny uvedené překlady obsahuje materiálovou
specifikaci a dílčí posouzení průřezové únosnosti.

## 1. Překlad nad garážovými vraty

### 1.1 Konstrukce a materiály

**Plný souvislý železobetonový průřez 200 × 460 mm**, beton **C25/30**,
výztuž **B500B: 3Ø20 dole, 2Ø16 nahoře, uzavřené třmínky Ø10 po 125 mm**.
Krytí vnějšího líce třmínků **35 mm**. Beton s největším zrnem kameniva
**16 mm**. Světlost vrat **2 275 mm**, uložení na obou koncích **250 mm**,
výpočtové rozpětí mezi středy uložení **2 525 mm**, celková délka **2 775 mm**.

Výška 460 mm zahrnuje 250 mm nad otvorem a 210 mm v úrovni stropního věnce.
Překlad a stropní věnec tvoří společně betonovaný a vyztužený nosník.
Po celé délce musí být zachován plný betonový průřez alespoň 200 × 460 mm;
žebra bednicích tvárnic nesmějí tuto účinnou šířku zmenšovat.
Příznivý účinek případného širšího betonu věnce se nezapočítává.

![Schéma překladu](<D.2.2-05. Překlady – garáž.svg>)

### 1.2 Zatížení

Nosníky MIAKO nad S.03 a pokojem 0.03 jsou rovnoběžné s uliční stěnou.
Neuvažuje se jejich celá koncová reakce do překladu; konzervativně se přidává
okrajový pás šířky 0,50 m z každého stropu včetně podlah a omítek.
Užitné zatížení je 3,00 kN/m², tedy celkem qk = **3,00 kN/m**.

Zdivo 1.NP se ponechává bez odečtu okna a horní štít jako obdélník výšky
3,480 m bez odečtu otvorů a střešního sklonu.
Objemové tíhy: VPC 1.NP / 2.NP 20 / 18 kN/m³, vyplněné bednění 24 kN/m³,
železobeton 25 kN/m³. Věnce a plné pruhy zdiva jsou sčítány konzervativně.

| Stálé zatížení před přerozdělením koncových přesahů | gk [kN/m] |
|---|---:|
| Zdivo 1.NP, povrchy a věnec | 16,509 |
| Horní štít, povrchy a věnec | 18,960 |
| Pruh nad vraty a věnec nad 1.PP | 3,464 |
| Okrajové pásy obou stropů s podlahami | 5,126 |
| Vlastní tíha ŽB překladu 200 × 460 mm | 2,300 |

Tíha koncových přesahů je přesunuta do rozpětí násobkem 2,775 / 2,525.
Pro první zatěžovací případ vychází gk = **50,949 kN/m**,
qEd = 1,35gk + 1,50qk = **73,282 kN/m**.

### 1.3 Střešní reakce a zatěžovací případy

Krov: vrstvy 150 kg/m² skutečné šikmé plochy, navíc tíha nosného dřeva,
sníh 1,50 kN/m² vodorovného průmětu; 64 vzorů sněhu a obě varianty
příčného uložení krokví. Nejvyšší návrhová reakce na štítech každé vaznice
je 30,505 kN. Obě nezávislá maxima se konzervativně přiřadí tomuto jedinému
překladu: **PEd = 2 × 30,505 = 61,01 kN**.
Tato síla již zahrnuje součinitele zatížení a znovu se nenásobí.

První případ umísťuje obě střešní síly do středu rozpětí a ponechává plné
stěny jako rovnoměrné zatížení. Dva další případy připisují celé zatížení
horního štítu a obě střešní síly postupně jednomu z ostění okna pokoje 0.03,
v osách X = 1,370 / 3,120 m. Tím se prověří i soustředění sil nad vraty.
Jde o samostatné horní odhady; jejich maxima se mezi sebou nesčítají.

### 1.4 Průřezová únosnost

Podle ČSN EN 1992-1-1: γc = 1,50, γs = 1,15 a konzervativně αcc = 0,85.
**fcd = 14,17 MPa**, **fyd = 434,78 MPa**. Uložení je prosté, bez příznivého
vetknutí a bez redistribuce momentů.

Tažená výztuž As = **942,5 mm²**, horní výztuž As′ =
**402,1 mm²**. Účinná výška d = 460 − 35 − 10 − 20/2 =
**405 mm**, d′ = **53 mm**.
V dolní řadě jsou 25 mm světlé mezery; pro kamenivo 16 mm je minimální
mezera max(20; 16 + 5; 20) = 21 mm, takže výztuž se do průřezu vejde.

Ohyb se počítá kompatibilitou přetvoření s účinným obdélníkovým tlakovým
blokem 0,8x a s tlačenou horní výztuží; z její síly se odečítá vytlačený
tlačený beton. Pro εcu = 3,5 ‰ vychází **x = 115,90 mm**,
x/d = **0,286** a tažené pruty dosahují meze kluzu.
Výsledné rameno vnitřních sil zM = **356,26 mm**:

**MRd = As fyd zM = 145,98 kNm**.

Smyk: dvě účinné větve třmínku Ø10, Asw = 157,08 mm², s = 125 mm;
zV = 0,9d = 364,5 mm, θ = 45° a cotθ = 1:

**VRd,s = (Asw/s) zV fyd cotθ = 199,15 kN**.

Tlaková diagonála: ν1 = 0,6(1 − fck/250) = 0,54;
**VRd,max = b zV ν1 fcd / (cotθ + tanθ) = 278,84 kN**.
Rozhoduje **VRd = 199,15 kN**. Poskytnutá smyková výztuž
Asw/s = 1,257 mm²/mm překračuje minimum 0,160 mm²/mm;
rozteč 125 mm je menší než 0,75d = 303,75 mm.

### 1.5 Výsledky

| Zatěžovací případ | MEd [kNm] | VEd [kN] | Ohyb | Smyk |
|---|---:|---:|---:|---:|
| Plný pruh stěn; obě střešní síly uprostřed | 96,91 | 123,02 | 66,4 % | 61,8 % |
| Horní zatížení do východního ostění okna | 78,99 | 161,59 | 54,1 % | 81,1 % |
| Horní zatížení do západního ostění okna | 54,38 | 175,97 | 37,3 % | 88,4 % |

Největší moment a smyk nejsou ze stejného případu:
**MEd,max = 96,91 kNm**, **VEd,max = 175,97 kN**.
Ve smykovém modelu je zahrnut i dodatečný tah spodní výztuže
ΔFtd = 0,5VEd cotθ. Konzervativní součet MEd/zM + ΔFtd je pro každý
případ nejvýše **81,4 %** únosnosti tažených prutů.

**Průřez 200 × 460 mm s uvedenou výztuží vyhovuje v mezním stavu únosnosti
na ohyb a smyk, včetně dodatečného tahu od smyku.** Reakce do podpor
dosahuje nejvýše **175,97 kN**; jde o vstup pro návrh podporové oblasti.

Uložení 250 mm není samo o sobě kotevní délkou hlavních prutů. Kotvení,
roznos do vyplněného bednění a společné vyztužení věnce musí odpovídat
uvedeným silám. Tato část ověřuje průřezovou únosnost při běžné teplotě;
neobsahuje ověření trhlin, dlouhodobého průhybu, kotevních a podporových
oblastí ani požární odolnosti. Požární požadavky stanovuje PBŘ.

Podklady: ČSN EN 1990, ČSN EN 1991-1-1 a ČSN EN 1991-1-3;
ČSN EN 1992-1-1, čl. 6.1, 6.2.3, 8.2, 8.4 a 9.2;
D.2.2-03 Krov – základní posouzení.

## 2. Překlad pod vaznicí

### 2.1 Konstrukce a materiály

Nad velkým otvorem mezi kuchyní a obývacím pokojem se navrhuje
**plný železobetonový překlad 200 × 500 mm**, beton **C25/30**, výztuž
**B500B: 3Ø20 dole, 2Ø16 nahoře, uzavřené dvoustřižné třmínky Ø8
po 100 mm**. Krytí vnějšího líce třmínků **35 mm**, největší zrno kameniva
**16 mm**. Spodní světlé mezery mezi pruty jsou **27 mm**.

Světlost otvoru **2 625 mm**, uložení **250 mm na každém konci**,
celková délka **3 125 mm**, výpočtové rozpětí mezi středy uložení **2 875 mm**.
Překlad se vystředí v 300mm stěně; jeho účinná betonová šířka je 200 mm.

### 2.2 Zatížení a průřezová únosnost

Vaznice zatěžuje překlad v ose X = 3,100 m, tedy **1 230 mm od středu
východního uložení**. Použije se horní návrhová mez **PEd = 100 kN**,
zahrnující také dříve posuzovaný stav bez podpěrného sloupku vaznice.
Síla již obsahuje součinitele zatížení a znovu se nenásobí.

Navíc se započítává celý obdélník horního zdiva tloušťky 300 mm do spodku
vaznice, výšky **1,210 m**, při 6 kN/m³,
a omítka 10 mm z obou stran při 18 kN/m³. Neodečítá se sklon střechy ani
objem překladu. Tíha tohoto pruhu je **2,613 kN/m**,
vlastní tíha překladu **2,500 kN/m**. Tíha koncových
přesahů se přesune do rozpětí násobkem 3,125/2,875:
**gk = 5,557 kN/m**,
**qEd = 1,35gk = 7,502 kN/m**.
Uložení je prosté, bez příznivého klenbového přenosu zdiva.

Podle ČSN EN 1992-1-1, γc = 1,50, γs = 1,15 a αcc = 0,85:
fcd = **14,17 MPa**, fyd = **434,78 MPa**,
As = **942,5 mm²**, As′ = **402,1 mm²**,
d = **447 mm**.
Kompatibilitou přetvoření včetně horní výztuže vychází
**MRd = 163,62 kNm**. Pro třmínky Ø8/100,
z = 0,9d a cotθ = 1 je **VRd,s = 175,84 kN**,
**VRd,max = 307,76 kN**; rozhodují třmínky.

| Kontrola | Návrhový účinek | Únosnost | Využití |
|---|---:|---:|---:|
| Ohyb | 77,97 kNm | 163,62 kNm | **47,7 %** |
| Smyk | 68,00 kN | 175,84 kN | **38,7 %** |

Dodatečný tah spodní výztuže od smyku ΔFtd = 0,5VEd cotθ je zahrnut;
konzervativní součet MEd/zM + ΔFtd využívá
**55,9 %** únosnosti tažených prutů.
**Překlad vyhovuje v mezním stavu únosnosti na podélný ohyb, smyk
a dodatečný tah od smyku.**

### 2.3 Výška a návaznost na šikminu

Spodek překladu je ve stávající horní hraně otvoru **Z = 5,325 m**,
vršek **Z = 5,825 m**. Nad hotovou podlahou
Z = 3,155 m zůstává otvor **2170 mm**,
před povrchovou úpravou spodku překladu.

Na nejnižším východním konci, včetně celého uložení, je X = 1,745 m
a horní hrana stávajícího zdiva pod šikminou Z = 5,988 m.
Pro překlad je zde dostupná výška **663 mm**, takže nad jeho vrškem zbývá
**163 mm** do této hrany zdiva.
Nejde o tloušťku vzduchové mezery ani střešní izolace.
Překlad se po celé délce i šířce vejde do stávajícího profilu stěny;
nekoliduje s krokvemi, vaznicemi ani příčnými spojovacími trámy.
Střechu není třeba zvyšovat ani otvor snižovat.

Reakce do podpor jsou **68,00 / 53,57 kN**.
Konstrukční detail musí zajistit roznos do Porfixu, přenos soustředěné síly
vaznice a zakotvení prutů. Uložení 250 mm není samo o sobě kotevní délkou.
Tato část neuzavírá podkladní zdivo a podporové oblasti, úplné MSP ani
požární odolnost; požární požadavky stanovuje PBŘ.

Podklady: ČSN EN 1990; ČSN EN 1992-1-1, čl. 6.1, 6.2.3, 8.2, 8.4 a 9.2;
D.2.2-03 Krov – základní posouzení; půdorys a řezy 2.NP.


## 3. Překlady otvorů šířky 1 675 mm v 1.NP

### 3.1 Konstrukce a materiály

Pro oba otvory ve stěnách mezi pokojem 0.03, koupelnou s chodbou a schodištěm
se navrhují **plné železobetonové překlady 200 × 250 mm**, beton **C25/30**,
výztuž **B500B: 2Ø16 dole, 2Ø12 nahoře, uzavřené dvoustřižné třmínky Ø8
po 100 mm**. Krytí vnějšího líce třmínků **35 mm**, největší zrno kameniva
**16 mm**. Světlost **1 675 mm**, uložení **250 mm na obou koncích**,
celková délka **2 175 mm**, výpočtové rozpětí mezi středy uložení **1 925 mm**.

Překlad vyplňuje 250mm pás pod stropem a navazuje na stropní věnec.
Betonová podpora nosníků MIAKO nad překladem zachová **šířku 300 mm**;
její spolupůsobení pro podélnou ohybovou únosnost překladu se nezapočítává.
Příčné vyztužení zajistí přenos excentrických reakcí do užšího překladu.

### 3.2 Zatížení a výpočet

Překlady zatěžují jednotlivé reakce MIAKO podle roztečí nosníků.
U pokojového překladu je náhradní zatěžovací šířka
**3,750/2 + 2,250/2 = 3,000 m**; u schodišťového
**2,250/2 + 2,500/2 = 2,375 m**. Konzervativně se započítává celá délka
nosníků včetně uložení.

Stálé plošné zatížení stropu s podlahou, omítkou a rezervou na příčky
0,50 kN/m² je **gk = 5,608 kN/m²**;
užitné zatížení **qk = 3,00 kN/m²**. Tíha překladu a plného věnce
300 × 210 mm dohromady **2,825 kN/m**.
Kombinace **1,35G + 1,50Q**, prosté uložení bez příznivého klenbového
účinku zdiva. Přímé síly HEB pod sloupky vaznic leží mimo posuzované otvory.

Podle ČSN EN 1992-1-1, γc = 1,50, γs = 1,15 a αcc = 0,85:
**fcd = 14,17 MPa**, **fyd = 434,78 MPa**,
As = **402,1 mm²**, As′ = **226,2 mm²**,
d = **199 mm**.
Kompatibilitou přetvoření včetně horní výztuže vychází
**MRd = 29,62 kNm**. Pro třmínky Ø8/100, z = 0,9d a cotθ = 1
je **VRd,s = 78,28 kN**,
**VRd,max = 137,01 kN**; rozhodují třmínky.
Rozteč 100 mm vyhovuje mezní hodnotě 0,75d = 149,25 mm.

### 3.3 Výsledky a rozsah posouzení

| Překlad | Zatěžovací šířka [m] | MEd [kNm] | VEd [kN] | Ohyb | Smyk |
|---|---:|---:|---:|---:|---:|
| Pokoj 0.03 / koupelna a chodba | 3,000 | 18,07 | 35,04 | 61,0 % | 44,8 % |
| Koupelna a chodba / schodiště | 2,375 | 14,47 | 24,50 | 48,8 % | 31,3 % |

Smyk se hodnotí od líce podpory do světlosti otvoru; zatížení přímo nad
uložením se nepovažuje za smyk překladu v poli. Dodatečný tah spodní výztuže
od smyku ΔFtd = 0,5VEd cotθ je zahrnut. Konzervativní součet MEd/zM + ΔFtd
využívá nejvýše **71,0 %** únosnosti tažených prutů.

**Oba překlady 200 × 250 mm s uvedenou výztuží vyhovují v mezním stavu
únosnosti na podélný ohyb, smyk a dodatečný tah od smyku.**

Největší reakce od uvedeného zatížení je **44,49 kN**. Konstrukční
detail musí zajistit její roznesení do zdiva, kotvení prutů a příčný přenos
v širší betonové hlavě; uložení 250 mm není samo o sobě kotevní délkou.
Tato část neuzavírá únosnost podporového styku se zahradní příčnou stěnou,
kompletní MSP ani požární odolnost. Požární požadavky stanovuje PBŘ.

Podklady: ČSN EN 1990; ČSN EN 1991-1-1; ČSN EN 1992-1-1,
čl. 6.1, 6.2.3, 8.2, 8.4 a 9.2; kladečský plán stropu nad 1.NP.

