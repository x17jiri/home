# Nosné překlady Ytong nad dvěma otvory 1675 mm v 1.NP

Interní předběžná kontrola 15. 12. 2026. Beze změny modelu a oficiálního
D.2.2-05; nejde o hotové schválení výrobku ani definitivní zamítnutí jiného
podrobnějšího řešení s příznivým roznosem zatížení.

## Výrobek a geometrie

NOP 300–2250, 2250 ×300 ×249 mm. Pro světlost1675 mm je uložení287,5 mm
na každé straně, více než katalogové minimum225 mm. NOP300–2000 má
povolenou maximální světlost1600 mm, a pro tento otvor proto není vhodný.
Výška249 mm odpovídá rezervovanému pásu250 mm pod stropem; maltové lože
a výškové tolerance je třeba zkoordinovat. Zkracování překladu není dovoleno.

Aktuální Xella PL: MRd=26,04 kNm, VRd=30,41 kN, návrhové rovnoměrné
přitížení bez tíhy překladu30,6 kN/m. Publikované qd nenahrazuje ověření
konkrétních bodových reakcí stropních nosníků; qd se nezvětšuje další1,5.

## Zatížení a metoda

Skutečné rozteče nosníků odečteny z aktuálního IFC. Jejich zatěžovací
šířky jsou poloviny sousedních roztečí; na konci přidána půlšířka160mm
nosníku. Jednotlivé reakce příčných prostých MIAKO nosníků se přenášejí
na příslušný podélný překlad. Plošné G=5,108 kN/m² (MIAKO3,28, omítka0,27,
podlaha70 mm při22 kN/m³, kročejová vlna30 mm při0,6 kN/m³), Q=3,00 kN/m².
Zvlášť přidána konzervativní rezerva0,50 kN/m² na lehké příčky.
Kombinace1,35G+1,50Q. Použita celá délka nosníku pro plošné zatížení,
včetně uložení; jde o konzervativní zatěžovací šířku, nikoli délku čistého pole.
Dále přidána tíha věnce300 ×210 mm a celá expediční tíha překladu141 kg.

Počítá se prostý překlad mezi středy skutečných podpor, včetně koncových
přesahů. U smyku se kontrolují řezy od líce podpory dovnitř světlého otvoru;
reakce od zatížení přímo nad podporami není nesprávně vydávána za smyk
v poli. Nepoužívá se další snížení smyku přímým tlakovým přenosem od břemen
blízko podpor, spolupůsobení věnce nebo klenbový efekt ve zdivu.
Síly HEB pod sloupky jsou u Y=2,74 m, před otvory Y=3,545–5,220 m.
Nejde o přímé břemeno HEB na překladu; tlak v podporové oblasti zahradní
příčné stěny tímto výpočtem není ověřen.

Pro návrhové srovnání je u pokojových nosníků navíc použita délka3,75 m
místo současných3,50 m, aby zatížení nevyužívalo nedostatečného uložení.
Změna délky nebyla aplikována do modelu. Požadavek na korekci je níže.

| Překlad | MEd [kNm] | VEd [kN] | Ohyb | Smyk |
|---|---:|---:|---:|---:|
| room3 | 18.43 | 34.27 | 70.8 % | 112.7 % |
| stairs | 14.66 | 23.81 | 56.3 % | 78.3 % |

**Stairway:** vyhoví tomuto předběžnému ohybovému a smykovému screeningu.
**Room3:** ohyb vyhoví, smyk v konzervativní obálce nevyhoví (112,7 %).
Bez rezervy na příčky vychází smyk32,49 kN, stále nad30,41 kN. Ani s dnešními
příliš krátkými3,50m nosníky nevychází plná rezerva:30,94 kN bez příček.
Nelze tedy bez dalšího předepsat stejný standardní překlad na obě místa.
Podrobnější ověření lokálního tlakového přenosu a věnce může výsledek
změnit; zde se příznivé účinky bez doložení nepřiznávají. Alternativou je
individuální ŽB překlad nebo jiné únosnější systémové řešení.

Výpočty neověřují místní otlačení AAC a zdiva pod jednotlivými nosníky,
uložení do Porfixu, příčné excentricity protilehlých reakcí a celkové
prostorové působení. Výběr Ytong v Porfixu vyžaduje zkoordinovat maltu,
uložení a zatížení podpor. Oficiální zpráva se proto nemění automaticky.

## Samostatně zjištěná chyba v modelu – následně opravena

`Ceiling - 0.03 Pokoj 3` i uliční část mají SpanLength3,50 m,
BlockStartOffset=BlockEndOffset=0,010 m v IFC. Světlost je3,48 m,
takže na obou koncích zbývá jen10 mm. Tento rozměr nelze pokládat za
vyhovující uložení MIAKO. Při délce3,75 m a stejné světlosti by bylo
uložení135 mm na každé straně. Délku a polohu nosníků je třeba opravit,
s návazností na skladbu stropu a výkaz; tímto úkolem se geometrie neměnila.

## Reprodukovatelnost

Vstupní geometrie: `build/house2/ytong_lintel_check/inputs.json`;
výstup: `build/house2/ytong_lintel_check/results.json`.
Výpočet: `.venv-roof3d/bin/python ytong_lintel_check.py`.
Rovnováha a maximální moment obou rozhodujících variant byly nezávisle
porovnány s PyNite; ověřeno také uzavřené řešení prostého nosníku se
středovým břemenem. UDL příspěvek zahrnut přesně, extrémy mezi břemeny
vyhledány z nulového smyku.

[Výrobce – nosné překlady Ytong, aktuální produktový list](https://storefrontapi.commerce.xella.com/occ/v2/cz/catalogs/czContentCatalog/versions/Online/xellamedia/PL_Ytong_NOP_CZ.pdf).

### Provedená oprava 15. 12. 2026

Na pokyn stavebníka jsou nyní obě části nad0.03 dlouhé3750 mm,
s uložením135 mm na každém konci. Koupelnové2250mm nosníky zůstávají
správně uložené150 mm na každém konci; přes300mm stěnu je mezi jejich
konci a pokojovými nosníky15 mm mezera. Stejná mezera je mezi koupelnou
a schodištěm. Polohy v Y se nezměnily. Horní návrhová varianta se3750mm
nosníky již byla ve výše uvedeném posouzení překladů zahrnuta, takže její
výsledky a závěr tímto krokem nerostou. Původní vstupní JSON s3500mm nosníky
je zachován jako doklad původního stavu; jeho otisk zdroje nyní správně
neodpovídá aktualizovanému modelu a pro další běh je nutné načíst novou
geometrii. Neobcházet kontrolu otisků pouhým přepsáním hashe.
