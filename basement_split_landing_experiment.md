# Suterénní schodiště – experiment 6 + 1 + 8

**12. 12. 2026. Geometrická studie, nezapracována do domu.**

[PDF – půdorys, prostorové schéma a dva řezy](build/house2/basement_split_landing_experiment.pdf).

Zachováno 15 výšek po 179.667 mm a celkový rozdíl podlah 2695 mm. Dolní přímé rameno má 6 výšek a 5 nášlapů, mezi dvěma vodorovnými plochami podesty je jeden stupeň, horní přímé rameno má 8 výšek a 7 nášlapů. Nášlap 270 mm.

Stupnice jsou 980 mm široké, mezera mezi rameny zůstává 240 mm. Dvě poloviny podesty mají každá 1100 × 1050 mm. Jde o geometrické rozměry před odečtením madel a povrchů.

Pravá dolní plocha: +1078 mm nad podlahou S.05. Levá horní plocha: +1258 mm. Horní rameno zůstává v původní poloze; všechny HEB nad schody i jejich obklady se nemění.

## Kontrola výšek

Pro srovnání je virtuálně obnoveno také původní přímé řešení 7+8. Níže jsou minima nad průběžnou spojnicí hran stupňů přes vzorkovanou šířku, nikoli jen svislá výška nad jednotlivými stupnicemi. Nejde o celkové normové posouzení.

| Část | Svisle [mm], 7+8 → 6+1+8 | Kolmo k výstupní čáře [mm], 7+8 → 6+1+8 |
|---|---:|---:|
| Dolní přímé rameno | 2412 → 2593 | 1916 → 2065 |
| Horní přímé rameno | 2482 → 2482 | 2043 → 2043 |

Svisle nad pravou dolní plochou podesty: 2626 mm; nad levou horní plochou: 2545 mm.

Rozhodující pro kolmou výšku dolního ramene je HEB na hraně otvoru stropu S.05; pro horní rameno zahradní HEB pod přízemní mezipodestou včetně požárního obkladu.

## Rozsah a omezení

- Prostor se zjišťuje z aktuálního IFC, bez regenerace modelu a výkresů.
- Stará suterénní ramena, podesta a její původní podpěra jsou pro tuto náhradu virtuálně vynechány. Nové nosné rámy a podpěry podesty je třeba navrhnout; obrázek je neřeší.
- Přízemní schodiště, HEB, betonové výplně a požární obklady zůstávají překážkami v testu.
- Ramena: 601 podélných stanic a 35 příčných stanic, 20 mm od krajů. Podesty: síť 45 × 45 bodů.
- Test neověřuje přípustnost jednoho stupně mezi mezipodestami, průchod mezi madly, výrobní tolerance, dveře, nové spoje ani požární odolnost.
- Údaje z JSON uvádějí místa a názvy rozhodujících překážek; při změně domu studii obnovit.

```bash
MPLCONFIGDIR=/tmp/stair-split-matplotlib OPENBLAS_NUM_THREADS=1 .venv-pdf/bin/python basement_split_landing_experiment.py
.venv-pdf/bin/python -m unittest test_basement_split_landing_experiment test_stair_headroom
```
