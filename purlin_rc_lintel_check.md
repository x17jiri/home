# ŽB překlad pod vaznicí – 200 × 500 mm

Interní předběžný návrh 15. 12. 2026. Posouzení průřezu a prostoru;
bez změny fyzického modelu. Specifikace a dílčí MSÚ byly následně na pokyn
stavebníka zahrnuty do sekce 2 zprávy D.2.2-05, včetně prostorové kontroly.

## Rozměry a navržená výztuž

Plný beton **200 × 500 mm**, **C25/30**, **B500B**, dole **3Ø20**, nahoře
**2Ø16**, uzavřené dvoustřižné třmínky **Ø8/100 mm**, krytí třmínků **35 mm**.
Kamenivo nejvýše **16 mm**. Spodní světlé mezery **27 mm**.

Světlost otvoru **2625 mm**, uložení předběžně **250 mm** na obou koncích,
celková délka **3125 mm**, výpočtové rozpětí mezi středy podpor **2875 mm**.
Překlad se vystředí v 300mm stěně; zbylých 50 mm na každé straně není součástí
účinného betonového průřezu. Kotvení a roznášecí oblasti jsou samostatný detail.

## Zatížení

Předepsaná síla vaznice **100 kN je již návrhová**; nepřidává se další
součinitel 1,35. Působí v X = 3,100 m, tedy **1230 mm od středu východního
uložení**. Je to dříve zvolená horní mez pro posouzení překladu i bez
podpěrného sloupku vaznice, nikoli nově vypočtená skutečná provozní reakce.

Navíc se započítává celý obdélník horního zdiva tloušťky 300 mm do spodku
vaznice, výška **1209,56 mm**, při 6 kN/m³ a omítce 10 mm z obou stran
při 18 kN/m³: **2,61265 kN/m**. Neodečítá se střešní sklon ani objem nového
překladu. Vlastní tíha překladu **2,50000 kN/m**. Obě tíhy včetně koncových
přesahů jsou konzervativně přesunuty do rozpětí násobkem 3125/2875:
**gk = 5,55723 kN/m**, **qEd = 1,35gk = 7,50226 kN/m**.
Spolupůsobení zdiva a vetknutí se nezapočítává.

## Průřezová únosnost

EN 1992-1-1, γc = 1,50, γs = 1,15, konzervativně αcc = 0,85:
fcd = **14,17 MPa**, fyd = **434,78 MPa**. As = **942,48 mm²**,
As′ = **402,12 mm²**, d = **447 mm**, d′ = **51 mm**.
Kompatibilita přetvoření včetně tlačené výztuže dává x = **114,45 mm**,
x/d = **0,256**, tahová ocel při MRd teče.

| Kontrola | Účinek | Únosnost | Využití |
|---|---:|---:|---:|
| Ohyb | 77,97 kNm | 163,62 kNm | **47,7 %** |
| Smyk | 68,00 kN | 175,84 kN | **38,7 %** |
| Spodní tah včetně smykového posunu | 229,26 kN | 409,77 kN | **55,9 %** |

Smyk: cot θ = 1, zV = 0,9d; tlaková diagonála VRd,max = **307,76 kN**.
Rozteč třmínků 100 mm je menší než 0,75d = **335,25 mm**.

Reakce jsou **68,00 / 53,57 kN**. Na samotnou styčnou plochu 200 × 250 mm
by nejvyšší průměrný tlak byl **1,36 MPa**. To není potvrzení únosnosti
Porfixu; je nutné navrhnout betonové roznášecí oblasti a posoudit zdivo.
Obdobně se musí doložit přenos soustředěné síly vaznice přes zdivo/podklad
nad překladem. Podpory se nepovažují za vyhovující jen podle pevnosti nosníku.

Doplňková citlivost průhybu při ponechání plných 100 kN jako dlouhodobé síly,
φ = 3, Ecm = 31 GPa a plně popraskaném průřezu bez tahového spolupůsobení
betonu dává **3,07 mm**. Pro srovnání L/300 = **9,58 mm**. Jde o konzervativní
kontrolní případ při uvedeném dotvarování, nikoli skutečně odvozenou MSP
kombinaci; nezahrnuje smršťování, sedání ani deformaci podkladního zdiva.

## Místo pod šikminou – aktuální IFC

Poloha nového překladu využívá stávající horní hranu otvoru:

- spodek překladu Z = **5,325 m**;
- vršek překladu Z = **5,825 m**;
- hotová horní podlaha Z = **3,155 m**;
- otvor nad hotovou podlahou zůstává **2170 mm**, před povrchovou úpravou
  spodku překladu;
- celý překlad včetně uložení X = **1,745 až 4,870 m**, Y = **5,270 až 5,470 m**.

| Místo | X [m] | Horní hrana stávajícího zdiva Z [m] | Rezerva nad vrškem překladu |
|---|---:|---:|---:|
| Východní konec, včetně celého uložení | 1,745 | 5,98789 | **162,89 mm** |
| Východní ostění otvoru | 1,995 | 6,16928 | **344,28 mm** |
| Osa zatížení vaznice | 3,100 | 6,53456 | **709,56 mm** |
| Západní konec překladu | 4,870 | 6,53456 | **709,56 mm** |

Po celé délce a celé 200mm šířce se vejde do obálky existujícího zdiva.
Minimum je na východním konci: dostupná výška nad otvorem **662,89 mm**,
po vložení 500mm překladu zbývá **162,89 mm**. Není třeba zvyšovat střechu
ani snižovat otvor. Hodnota není tloušťkou vzduchové mezery nebo zachované
střešní izolace; měří se ke stávající horní hraně zdiva pod střešními řezy.
Nevyskytla se ani kolize obalových kvádrů nového překladu s IFC krokvemi,
vaznicemi a příčnými spojovacími trámy. Návaznost parobrzdy a povrchů u
šikminy je stavební detail, nikoli změna této výškové geometrie.

## Závěr a reprodukce

**200 × 500 mm s uvedenou výztuží vyhovuje dílčím kontrolám podélného ohybu,
smyku a tahu od smyku při 100kN návrhové síle; prostorově se vejde i na
šikmém východním konci.** Kotvení, zdivo a roznášecí oblasti, zavedení síly
od vaznice, prostorové zajištění, úplné MSP a požární odolnost nejsou touto
kontrolou uzavřeny. Nejde o hotový prováděcí výztužný plán.

Výpočet `.venv-pdf/bin/python purlin_rc_lintel_check.py`; výsledky a kontrolní
součty v `build/house2/purlin_rc_lintel_check/results.json`.
Reakce a maximální moment nezávisle ověřeny v PyNite. Prostor ověřen z
triangulace současného IFC včetně celého uložení a nezávisle z analytické
rovnice střešního sklonu a vodorovného vrchního řezu stěny.

Postup: [Concrete Centre – Concise Eurocode 2](https://www.concretecentre.com/TCC/media/TCCMediaLibrary/Events/Online%20course/CCIP_Concise_EC2.pdf).
Použité αcc = 0,85 je konzervativní výpočtový předpoklad; nepřebírá se britská
národní příloha jako národní pravidlo pro českou stavbu.
