# ŽB překlady otvorů 1675 mm v 1.NP – průřez 200 × 250 mm

Interní předběžný návrh, 15. 12. 2026. Posouzení možnosti řešení; model domu
ani vydávaná zpráva D.2.2-05 se tímto výpočtem nemění.

## Konstrukce

- Plný betonový průřez **200 × 250 mm**, beton **C25/30**, výztuž **B500B**.
- Dole **2Ø16**, nahoře **2Ø12**, uzavřené dvoustřižné třmínky **Ø8/100 mm**.
- Krytí vnějšího líce třmínků **35 mm**, d = 199 mm; kamenivo Dmax 16 mm.
- Předpokládané uložení **250 mm na obou koncích**, celková délka 2175 mm.
- Výpočtové rozpětí mezi středy uložení **1925 mm**, světlý otvor **1675 mm**.

Jde o 250mm pás pod stropem; výška stropního věnce 210 mm se pro podélnou
únosnost nezapočítává. Nad překladem je nutné zachovat plnou 300mm betonovou
šířku podpory MIAKO a vhodně ji spojit s překladem. Samotné zúžení celé podpory
na 200 mm by změnilo dosavadní uložení nosníků; toto se nenavrhuje.
Detail příčného přenosu a excentricity reakcí je třeba dořešit při vyztužení.

## Zatížení

Aktuální geometrie nosníků je znovu načtena z IFC, nikoli převzata ze staré
3500mm varianty. Pro pokojový překlad je náhradní zatěžovací šířka
**3750/2 + 2250/2 = 3000 mm**. Pro schodišťový překlad
**2250/2 + 2500/2 = 2375 mm**. Nejde o plochu; plochu dává až násobení délkou
zatíženého úseku. Nosníky působí jednotlivými bodovými reakcemi.

Stálé plošné zatížení je **5,608 kN/m²**, včetně MIAKO, podlah, omítky a
rezervy 0,50 kN/m² na příčky. Užitné zatížení **3,00 kN/m²**. Dále plná tíha
věnce 300 × 210 mm a samostatného překladu 200 × 250 mm, celkem
**2,825 kN/m**. Kombinace MSÚ **1,35G + 1,50Q**.
Započítává se celá délka MIAKO včetně uložení; nepoužívá se klenbový účinek
zdiva ani příznivé podélné spolupůsobení vyššího věnce.

Přímá síla sloupkového HEB je mimo oba otvory (Y = 2,74 m). Síly v zahradním
styku stěn a jejich roznesení do zdiva nejsou tímto průřezovým výpočtem
uzavřeny. Nad posuzovanými poli není podélná horní nosná stěna; horní nosná
příčná stěna stojí nad zahradní podporovou oblastí, nikoli nad světlostí otvoru.

## Výsledky

| Překlad | MEd | MRd | Využití ohybu | VEd v poli od líce podpory | VRd | Využití smyku |
|---|---:|---:|---:|---:|---:|---:|
| Pokoj 0.03 / koupelna | 18,07 kNm | 29,62 kNm | **61,0 %** | 35,04 kN | 78,28 kN | **44,8 %** |
| Koupelna / schodiště | 14,47 kNm | 29,62 kNm | **48,8 %** | 24,50 kN | 78,28 kN | **31,3 %** |

S dodatečným tahem od smyku je konzervativní využití spodní výztuže
**71,0 % / 55,8 %**. Pro tlačenou diagonálu VRd,max = 137,01 kN;
rozhoduje výztuž třmínků. Rozteč 100 mm je menší než 0,75d = 149,25 mm.
Spodní pruty mají světlou mezeru 82 mm, takže rozměr 200 mm jejich vložení
nekomplikuje. Neutrální osa x/d = 0,317; tahová ocel při MRd teče.

Počítáno kompatibilitou přetvoření, fcd = 0,85 × 25 / 1,5 = 14,17 MPa,
fyd = 500 / 1,15 = 434,78 MPa, εcu = 0,0035. Tlačená výztuž je výslovně
zahrnuta. U smyku uzavřené třmínky, z = 0,9d a cot θ = 1.
Tíha překladu a věnce působí i nad uložením; podpory jsou ve středech uložení.
Síla přímo nad podporou se nezaměňuje za smyk překladu v otvoru.

Reakce od tohoto zatížení jsou nejvýše **44,49 kN / 38,57 kN** u pokojového
překladu. Na plochu 200 × 250 mm to odpovídá průměrnému tlaku
**0,89 / 0,77 MPa**. Nejde o ověření únosnosti Porfixu; vhodná plná betonová
roznášecí oblast může využít celou tloušťku stěny 300 mm. Samotný počet
milimetrů uložení bez kontroly podkladního zdiva není dokladem vyhovění.

## Orientační použitelnost

V plně popraskaném průřezu, bez příznivého tahového spolupůsobení betonu,
s Ecm = 31 GPa a součinitelem dotvarování φ = 3, vychází průhyb od
G + 0,3Q při dlouhodobé tuhosti a zbytku 0,7Q při krátkodobé tuhosti:

- pokojový překlad **3,34 mm**;
- schodišťový překlad **2,65 mm**;
- pro srovnání L/250 = **7,70 mm**.

Jde o příspěvek ohybu včetně dotvarování při zadaném φ, bez smršťování a
sedání podpor. Výpočet trhlin pro kvazistálou kombinaci se zanedbaným
zpevňujícím účinkem tahového betonu dává orientačně **0,17 / 0,13 mm**.
Tato kontrola podporuje proveditelnost rozměru; není úplným posouzením MSP.

## Závěr a další detail

**200 × 250 mm je proveditelný kandidát pro oba otvory v základních kontrolách
podélného ohybu, smyku a tahu od smyku.** Pro pokojový překlad není nutné
zvětšit rozměr jen kvůli dřívějšímu nevyhovění smyku výrobku Ytong.
Třmínky individuálního ŽB překladu mají zde potřebnou rezervu.

Nejde ještě o prováděcí výztužný plán: zbývá kotvení a spojení s věncem,
příčný přenos reakcí MIAKO v širší betonové hlavě, uložení a tlak do zdiva,
zatížení v zahradním styku stěn a požární odolnost. Žádné tvrzení o celkovém
vyhovění ani úprava fyzické geometrie se z tohoto souboru automaticky nepřebírá.

## Reprodukce a zdroje

`.venv-pdf/bin/python ground_rc_lintel_check.py`; výsledky a kontrolní součty
aktuálního zdroje/IFC v `build/house2/ground_rc_lintel_check/results.json`.
Výpočtové reakce a maximální momenty obou variant byly nezávisle ověřeny
modelem PyNite; rovnováha sil je uzavřena. Integrace průhybu byla ověřena
na uzavřeném řešení prostého nosníku s rovnoměrným a středovým břemenem.

Postup podle EN 1992-1-1: ohyb, smyk, dodatečný tah a pravidla vyztužení;
[Concrete Centre – Concise Eurocode 2](https://www.concretecentre.com/TCC/media/TCCMediaLibrary/Events/Online%20course/CCIP_Concise_EC2.pdf).
Použité αcc = 0,85 je konzervativní předpoklad tohoto předběžného výpočtu;
nejde o převzetí britské národní přílohy pro český projekt.
