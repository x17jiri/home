# Věnec 320 × 330, 4 Ø20 – výpočtové podklady

14. 12. 2026. Interní soubor, mimo vydávaný balík.

Generování: `.venv-pdf/bin/python ring_beam_report.py`.
Reakce: `ring_beam_roof_forces.py`, 64 vzorů MSP/MSÚ, výsledky v
`build/house2/ring_beam_roof_forces/`; průřezové výsledky v
`build/house2/ring_beam_design/results.json`. Oficiální výstup D.2.2-04.

Změna pouze ŽB věnce nemění předepsaný pevně podepřený model krovu.
Shoda úplného Layout (všechny prvky, podpory, materiály, kontakty) se zdrojovým
souborem před změnou byla prokázána a zachována v `verified_geometry_reuse`
u cache reakcí. Širší věnec byl samostatně znovu analyzován.

## Obálka jednotlivých krokví, obě pozednice a všechny vzory MSÚ

| y [m] | ai [m] | HEd [kN] | HEd/ai [kN/m] |
|---|---:|---:|---:|
| -0,11 | 0,765 | -2,37 | -3,10 |
| 0,89 | 0,945 | 9,52 | 10,08 |
| 1,78 | 0,920 | 11,35 | 12,33 |
| 2,73 | 0,950 | 6,46 | 6,80 |
| 3,68 | 0,920 | 10,09 | 10,97 |
| 4,57 | 0,945 | 7,96 | 8,43 |
| 5,57 | 0,835 | 3,48 | 4,17 |
| 6,24 | 0,820 | 11,08 | 13,51 |
| 7,21 | 0,930 | 17,08 | 18,37 |
| 8,10 | 0,945 | 11,41 | 12,07 |
| 9,10 | 0,765 | -2,11 | -2,76 |

Tyto jednotlivé obálky se nesčítají jako současný stav. Úplné současné
sady jsou v původním JSON a CSV. Součet největších bodových sil nebo
samotné vyhlazení na ai by nemusely konzervativně pokrývat ohyb.
Proto se proti náhradní obálce qEd=20 kN/m výslovně porovnává každá
sada: největší kladný/záporný moment a absolutní smyk v každém poli.
Krátké záporné síly u krajních krokví a přesahy jsou v této kontrole zahrnuty.
Nejde o univerzální převod tíhy střechy na vodorovný tlak: ten závisí na
statické soustavě a styčnících. qEd je zjednodušená návrhová obálka této střechy.

## Materiály a konstrukční podmínky

C25/30, B500B, αcc=0,85, γc=1,5, γs=1,15. Dva tažené Ø20,
protilehlá výztuž ignorována. Krytí k hlavní výztuži 45 mm / k třmínku 37 mm.
Vyztužovací koš musí skutečně využívat šířku 320 mm.
Třmínky Ø8/150 jsou předepsány v modelovém Psetu i zprávě; IFC je kreslí
schematicky v řezu, nejde o výrobní výkres prostorových třmínků nebo přesahů.
Použit standardní příhradový model smyku se z=0,9d, cotθ=1, bez příznivého
osového tlaku. Splněna minimální smyková výztuž i maximální podélná rozteč.

Závěr zůstává dílčí: ohyb a smyk v půdorysu při tíze a sněhu.
Nerozšířit jej bez výpočtu na kroucení, vítr, kotevní a podporové prvky,
trhliny a dlouhodobé deformace. Současný model neřeší zpětnou vazbu
deformovaného / popraskaného věnce na rozdělení sil krovu.

## Zdroje

- [EN 1992-1-1, čl. 6.1, 6.2.3 a 9.2](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.1.2004.pdf).
- [Concrete Centre – Concise EC2](https://www.concretecentre.com/TCC/media/TCCMediaLibrary/Events/Online%20course/CCIP_Concise_EC2.pdf).
- [Beton C25/30 a součinitele](https://cdn.eurocodeapplied.com/design/en1992/concrete-design-properties).

ČSN a použité konstrukční předpoklady jsou ve zprávě; externí webové
odkazy a interní názvy souborů zůstávají pouze zde.
