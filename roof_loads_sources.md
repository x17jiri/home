# Podklady k celkovému zatížení střechy

Pracovní zdroje, ověřeno 13. 12. 2026. Tento seznam není součástí oficiální technické zprávy.

- [Fermacell – sádrovláknité desky](https://www.fermacell.com/cz-cs/produkty/steny/sadrovlaknite-desky): objemová hmotnost 1150 ± 50 kg/m³; ve výpočtu horní hodnota 1200 kg/m³.
- [SOLITEX MENTO 3000 – technické údaje výrobce](https://int.proclima.com/products/external-sealing/solitex-mento-3000/technical-specs): plošná hmotnost 150 g/m².
- [INTELLO – technický list výrobce](https://proclima-pdm.moll-group.eu/datasheets/INT/datasheet/INTELLO.pdf?language=en-xx): plošná hmotnost 85 g/m².
- [BMI BRAMAC – hmotnost střešní krytiny](https://www.bmigroup.com/cz/bmi-bramac/o-znacce-bmi-bramac/poradna/proc-je-dulezita-hmotnost-stresni-krytiny/): krytiny mají různé plošné hmotnosti. **60 kg/m² ve výpočtu je pracovní rezerva; neurčuje výrobek a není převzatá garantovaná horní mez všech krytin.**

## Projektové předpoklady

- Dřevo 450 kg/m³: zachován pracovní vstup stávajícího modelu krovu; údaj není maximální možnou hustotou vlhkého dřeva.
- Kamenná vata 60 kg/m³: zvolená hmotnostní rezerva, nikoli parametr konkrétního výrobku. Pro horní součet se započítává 400 mm na celou hrubou šikmou plochu, bez odečtení krokví i přesahů; nejde o změnu geometrie nebo návrh zateplit přesahy.
- Krytina, membrány a desky se počítají jen jednou. Hlavní nosné dřevo je přičteno k plošné rezervě 150 kg/m²; latě a kontralatě jsou zahrnuté do této rezervy.
- Samostatná příslušenská rezerva položkového odhadu: 3 kg/m² šikmé plochy.
- Sníh 1,50 kN/m² vodorovného průmětu střechy: dosavadní projektový předpoklad, nikoli nově ověřená hodnota sněhu na zemi nebo lokální závěje.
- Součinitele 1,35 pro G a 1,50 pro S: dosavadní jednoduchá tíhová návrhová kombinace modelu krovu. Při úplném návrhu se sestaví příslušné kombinace včetně větru; tento výpočet je nenahrazuje.
- Tíha komína, stropu MIAKO, zdiva a věnců se do vlastní tíhy střechy nezahrnuje. Fotovoltaika není v aktuálním návrhu započtena.

Geometrie pochází z aktuálního `house2.ifc`, skladba z `house2.py` a `skladby.md`. Krokve, vaznice, sloupky, sedla, příčné trámy, kleštiny a pozednice se počítají skutečnými objemy; konstrukční prostupy `IfcOpeningElement` se nikdy neváží jako další tělesa.
