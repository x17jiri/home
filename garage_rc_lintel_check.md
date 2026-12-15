# ŽB překlad nad garáží – výška 250 /460 mm

Interní studie proveditelnosti, 14. 12. 2026. Beze změny modelu a oficiálních
výkresů. Navazuje na konzervativní zatížení v `garage_lintel_heb_check.md`.

## Dostupný prostor

Horní hrana garážového otvoru je Z=−0,460 m. Spodek stropní konstrukce je
Z=−0,210 m, horní hrana Z=0,000 m. Nad otvorem je tudíž 250 mm zdiva a
210 mm stropního věnce. Monolitický nosník při zachování spodku v Z=−0,460 m
může mít celkem **460 mm** až do roviny horní hrany stropu. Šířka odpovídá
300mm suterénní stěně. Nosníky MIAKO nad S.03 jsou podél X, rovnoběžně
s uliční stěnou; nejde o nutnost zvednout dveřní nadpraží nebo podlahu.
Konečný detail musí zkoordinovat okraj stropu, pruty věnce a překladu.

Nelze jen sečíst dva nezávislé betonové díly. Účinná výška 460 mm předpokládá
jeden železobetonový nosník se spojeným košem a monolitickým spolupůsobením.
Ideálně společná betonáž; při rozdílných betonážích návrh pracovní spáry a
přecházející výztuže podle EN1992-1-1 6.2.5.

## Pevnostní varianty

Společné: B500B, γs=1,15, γc=1,5, αcc=0,85, krytí třmínků 35 mm,
obdélníkový tlakový blok λ=0,8 a εcu=3,5 ‰. Tažené i tlačené pruty jsou
v jedné řadě, tlačené pruty se explicitně počítají z přetvoření, bez redistribuce
momentů. Od síly tlačené oceli se odečítá vytlačený tlačený beton.
Průřezová rovnováha určena z kompatibility přetvoření, nikoli odhadem
ramene 0,9d pro silně vyztužený mělký průřez.

- **300 ×250 mm, C30/37:** 4 Ø25 dole +4 Ø20 nahoře, třmínky Ø10/80,
  cotθ=1,5. d=192.5 mm, x/d=0.563,
  MRd=122.54 kNm proti MEd nejvýše
  96.41 kNm. Smyková únosnost
  215.32 kN, požadavek nejvýše
  175.17 kN. Společný konzervativní
  tahový požadavek od maxima ohybu a dodatečného tahu od smyku využívá
  89.4 % dostupné tahové síly.
  Tahová ocel při mezním stavu teče; x/d není omezeno na 0,45, protože se
  nevyužívá redistribuce. Jde o silně vyztužený doubly reinforced průřez,
  ne o běžný lehce vyztužený překlad. Světlé mezery v dolní řadě
  36.7 mm, v horní 43.3 mm.
- **300 ×460 mm, C25/30:** 3 Ø20 dole +2 Ø16 nahoře, třmínky Ø10/125,
  cotθ=1,0. d=405.0 mm, x/d=0.219,
  MRd=149.52 kNm proti MEd nejvýše
  98.27 kNm. Smyková únosnost
  199.15 kN, požadavek nejvýše
  178.12 kN. Tahový požadavek včetně
  smykového posunu využívá 81.0 %.

Zkušební lehčí 250mm varianta C25/30, 4 Ø20 dole a 2 Ø16 nahoře má
MRd pouze 80,04 kNm a pevnostně této konzervativní obálce nevyhoví.

## Rozsah

**Obě výše uvedené zesílené varianty projdou dílčí kontrolou průřezové
únosnosti v ohybu a smyku.** Pro integrovanou variantu je návrh výrazně
méně vyztužený. Výztuž je příklad pro proveditelnost, nikoli prováděcí výkaz.

Dosavadní obálka zdiva a věnců je ponechána i po doplnění tíhy nového ŽB
nosníku; některé objemy zdiva/věnce tak zůstávají záměrně započtené dvakrát.
Stálé zatížení se mění jen výměnou tíhy oceli a výplně za celý ŽB nosník.
Nesnižují se obálky bodových střešních sil nebo zatížení u ostění okna.

**Nejsou ověřeny trhliny a dlouhodobý průhyb, ukotvení hlavních prutů,
uložení do vyplněného bednění, pracovní spáry a požární odolnost.**
U mělké varianty s velkými pruty je zvlášť důležité dostatečné ukotvení
za podpory; 250 mm délky uložení není automaticky dostatečná kotevní délka.
Tlačená výztuž musí být skutečně zajištěna třmínky. Při volbě tohoto řešení
se také koordinuje potřebné krytí s požárním posouzením.
Proto nejde o tvrzení, že 250mm varianta je již hotovým vyhovujícím návrhem.

Ověření výpočtu: nezávislé uzavřené řešení průřezu bez tlačené výztuže,
rovnováha v obou vybraných dvojitě vyztužených řezech, dosažení meze kluzu
spodní výztuže a rozteče třmínků. Původní síly ověřeny samostatně PyNite.

Skript: `garage_rc_lintel_check.py`; data `build/house2/garage_rc_lintel_check/results.json`.
Zdroj: [EN1992-1-1, čl.6.1, 6.2.3, 6.2.5, 7 a 8](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1992.1.1.2004.pdf).

## Upřesnění šířky – 15. 12. 2026

Výše počítaných 300 mm je **souvislý plný ŽB průřez vytvořený samostatným
bedněním**, nikoli automaticky jádro 300mm bednicích tvárnic. Při ponechání
tvárnic v nadpraží je nutné řešit jejich skutečnou dutinu a příčná žebra.
Například BEST ZB30 má hlavní dutinu přibližně 230 mm mezi bočnicemi,
ale řez v místě příčného žebra ukazuje průchozí zúžení 154 mm a horní výřez
170 mm. Takový tvar není plný obdélník 300 mm ani souvislý obdélník 230 mm.
Dosavadní příklady výztuže a únosnosti se na něj nepřenášejí bez přepočtu.
Výrobce bednicích tvárnic není v současném modelu určen.

[Technický list BEST, 2025/03, str. 3 – půdorys a řez A–A ZB30](https://cdn1.idek.cz/dek_cz/document/1394504916-best-ztracene-bedneni-ztracene-bedneni-brousene).
