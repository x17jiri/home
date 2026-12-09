# Tepelné čerpadlo – prostorová kontrola šíření hluku

**Pracovní výpočet, 8. 12. 2026.** Není náhradou autorizovaného akustického posouzení. Vydané profesní zprávy tento průzkumný výpočet automaticky nepřebírají.

Výpočet používá aktuální IFC polohu LG, katastrální obrysy sousedních domů a geometrii domu. Zdroj je nejprve bod ve středu skříně; samostatná kontrola přemisťuje celý akustický výkon do jednotlivých rohů skříně. Nejde o současný součet devíti zdrojů.
Střed zdroje: 416.757 m Bpv. Opaque jádro domu je ukončeno konzervativně ve výšce 422.180 m Bpv; vyšší střešní části nepřidávají útlum.
Kontrolní body leží2 m před obrysem všech fasád v rozteči přibližně2 m; výšky se mění po0,75 m od známé základny+0,5 m k předpokládanému hřebeni. Rozhodující místo se zpřesní na0,25 m podél fasády a přibližně0,15 m výškově. Výsledkem je maximum této sítě, nikoli odhad přesné polohy všech oken. Samostatně se kontroluje skutečný zaměřený parapet417,60 m Bpv a rozsah do1,5 m nad ním.

## Výsledek podle předpokladu kamenné stěny

| Místo | Jen dům | Stěna417,8 m Bpv | Stěna418,0 m Bpv | Stěna418,8 m Bpv |
|---|---:|---:|---:|---:|
| Levý RD, parcela102 | 29.6 | 30.9 | 30.7 | 30.2 |
| Pravý RD, parcela107 | 32.7 | 34.0 | 34.0 | 34.0 |
| Zaměřený parapet souseda, kontrola před fasádou | 18.7 | 19.7 | 19.7 | 19.7 |
| Vlastní okno pokoje0.03, maximum po ploše | 43.5 | 43.9 | 43.9 | 43.9 |

Vše v dB(A), jmenovitý LWA60. Tichý režim se počítá samostatným tvarem spektra normalizovaným na58 dB(A). Výšky kamenné stěny jsou varianty, nikoli geodetické potvrzení.

## Návrhová citlivost zdroje a spektra

| Místo | Střed skříně, normální | Střed skříně, tichý | Rohy skříně v rozhodujícím bodě | Rohy v rozhodujícím bodě +3 dB rezerva |
|---|---:|---:|---:|---:|
| Levý RD, parcela102 | 30.7 | 28.7 | 31.1 | 34.1 |
| Pravý RD, parcela107 | 34.0 | 32.0 | 34.2 | 37.2 |
| Zaměřený parapet souseda, kontrola před fasádou | 19.7 | 17.6 | 20.0 | 23.0 |
| Vlastní okno pokoje0.03, maximum po ploše | 43.9 | 41.9 | 45.8 | 48.8 |

Rezerva+3 dB je samostatná zvolená citlivost, nikoli normová automatická přirážka k výrobnímu údaji. Přesun celého výkonu do rohu je další prostorová citlivost; nekombinuje se s dělením zdroje na více současných výkonově plných bodů. Krajní polohy jsou ověřeny v bodech rozhodujících pro střed skříně; nejde o novou globální optimalizaci sítě pro každý roh.

## Spektrum a výpočetní metoda

Tvar spektra byl odečten z vektorového společného grafu LG na straně43 databooku2022 a upraven pouze společným posunem na celkových60/58 dB(A). Graf uvádí pásma125–8000 Hz; nižší pásma a individuální provozní charakteristika konkrétního výrobku nejsou doloženy. Samostatná pásmová obálka níže alokuje veškerý A-vážený výkon60 dB(A) vždy do jediného pásma; přes pásma se tato hypotetická maxima nesčítají.

| Místo, varianta stěny418,0 | Výpočet společným spektrem | Nejhorší pásmo125–8000, celý výkon v jednom pásmu |
|---|---:|---:|
| Levý RD, parcela102 | 30.7 | 30.7 |
| Pravý RD, parcela107 | 34.0 | 34.0 |
| Zaměřený parapet souseda, kontrola před fasádou | 19.7 | 23.6 |
| Vlastní okno pokoje0.03, maximum po ploše | 43.9 | 43.9 |

Pásmová obálka je zde pro bod rozhodující ve výpočtu společným spektrem; nejde o globální optimalizaci obálky ve všech bodech sítě.

Použito geometrické šíření do poloprostoru (odraz země již zahrnut), bez univerzální přirážky za stěnu. Viditelné konečné stěny se řeší zrcadlovými zdroji do čtvrtého řádu s energetickou odrazivostí0,9. Ověřuje se konečná délka, výška a průchodnost obou úseků, ale frekvenční podmínka minimální velikosti odrazné plochy se neuplatní (malé reflektory se tedy ponechávají, což jejich příspěvek nadhodnocuje). Za domem se počítá horní a obě boční difrakční cesty; jejich energetické příspěvky se kombinují. Útlum hran vychází z rovnic18–21 a25 ISO9613-2:2024, s konzervativním stropem20 dB pro každou cestu. Pro kamennou stěnu je navíc zahrnuta jedna reflexe následovaná difrakcí kolem domu. Nejde o úplnou implementaci normy.

## Rozhodující cesty

### Levý RD, parcela102

Kontrolní bod: x=-12.34, y=2.36 m v osách domu, z=421.05 m Bpv.

- direct: 13.58 m
- reflection: 19.91 m, stone-east:0, house:2

### Pravý RD, parcela107

Kontrolní bod: x=12.97, y=-0.48 m v osách domu, z=416.83 m Bpv.

- direct: 12.77 m
- reflection: 12.80 m, house:3
- reflection: 20.16 m, stone-east:0
- reflection: 20.18 m, stone-east:0, house:3

### Zaměřený parapet souseda, kontrola před fasádou

Kontrolní bod: x=12.70, y=2.80 m v osách domu, z=417.60 m Bpv.

- top: 18.56 m
- side+: 25.75 m
- side-: 13.44 m
- reflection+diffraction: 28.11 m, stone-east:0
- reflection+diffraction: 20.81 m, stone-east:0

### Vlastní okno pokoje0.03, maximum po ploše

Kontrolní bod: x=1.49, y=-0.02 m v osách domu, z=418.99 m Bpv.

- direct: 2.66 m
- reflection: 8.99 m, stone-east:0

## Meze výsledku

- Shared manufacturer plot digitised and normalised, not a certified octave table.
- Finite reflections use geometric visibility; no Fresnel-size rejection, conservatively retaining small reflectors.
- Specular reflections to order4; also one stone reflection followed by house diffraction.
- Not all possible reflection/diffraction sequences or higher orders included.
- Hard-ground half-space, no favourable atmospheric absorption or vegetation attenuation.
- Opaque rectangular house core capped at lowest eave; roof ridge and overhang shielding omitted.
- House reflection planes follow finished basement façade; upper50mm façade steps omitted.
- Stone geometry is an elevation-derived scenario, not surveyed3D geometry; constant heights swept.
- Receiver grid2m/0.75m; controlling location refined to0.25m/0.15m; not a window inventory.
- Rated60/quiet58 are operating-point inputs, not verified all-weather maxima.
- Separate +3dB source margin is displayed as sensitivity only.

Podrobný protokol: cache/heating_noise_paths.json. Situace: cache/heating_noise_paths.svg.

[ISO9613-2:2024 – použitý podklad](https://gat04-live-1517c8a4486c41609369c68f30c8-aa81074.divio-media.org/filer_public/99/e7/99e73316-d797-4ed4-bc7f-60d0114e8c9f/cd843_british_standard_iso_9613-2_2024_acoustics__attenuation_of_sound_during_propagation_outdoors_part_2_engineering_method_for_the_prediction_of_sound_pressure_levels_outdoors_bsi.pdf)
