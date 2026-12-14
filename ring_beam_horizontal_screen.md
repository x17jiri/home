# Věnec pod pozednicí – předběžná kontrola vodorovného ohybu

Historický první odhad; aktuální výpočet se třemi potvrzenými bočními podporami a 64 sněhovými vzory je v [ring_beam_roof_forces.md](ring_beam_roof_forces.md).

Interní podklad, 14. 12. 2026; bez zásahu do modelu nebo vydané dokumentace.

Posuzuje se hypotetický věnec mezi dvěma skutečně účinnými bočními podporami
ve vzdálenosti 5 m. V existenci takových podpor ani jejich únosnosti není
zahrnut žádný důkaz. Nejde o celkové posouzení věnce, ztužení nebo kotvení.

Model: průřez 240 mm napříč stěnou × 330 mm na výšku, čtyři rohové Ø16.
Při vodorovném ohybu je ohybová výška pouze 240 mm. V kontrolním řezu se
uplatňují dva tažené pruty Ø16, As=402.1 mm², d=187.0 mm.
Pracovní materiály C25/30 a B500, γc=1,5, γs=1,15, αcc=0,85; nejde o již
předepsanou a doloženou betonovou specifikaci domu. Protější výztuž se
konzervativně nezapočítává. Modelové pruty a krytí jsou schematické;
třmínky, kotevní délky, trhliny a dlouhodobý průhyb se zde nenavrhují.

- Vodorovné zatížení 2000 kgf/m = 19.62 kN/m, celkem 98.1 kN.
- Prostý nosník: M při nezvětšeném zatížení 61.31 kNm.
- Při součiniteli 1,50: MEd=91.97 kNm, VEd=73.58 kN.
- Dva Ø16 a obdélníkový tlakový blok: x=46.7 mm, z=168.3 mm,
  MRd≈29.43 kNm. Tento jednoduchý návrh **nevyhoví** zadanému zatížení.
  Již nezvětšený moment převyšuje tento odhad únosnosti přibližně dvojnásobně.
- Závěr není tvrzení, že vhodně navržený železobetonový rám nelze zhotovit;
  jde o nevhodnost nahrazení skutečných sil plošným předpokladem 2 t/m
  bez návrhu odpovídajícího výztužného a ztužujícího systému.

## Dostupné síly z dosavadního modelu krovu

Aktuální geometrie krovu je totožná s uloženou citlivostní analýzou, což je
ověřeno úplným porovnáním prvků, kontaktů a podpor; výpočetní zdroje mají
shodné kontrolní součty. Použita varianta příčně pevného osedlání krokví,
plné stálé vrstvy 150 kg/m², skutečné čtyři spojovací trámy a tlaková sedla.
Zatěžovací případy: tíha, plný sníh, jen východní nebo jen západní sníh;
nejde o úplnou 64vzorovou obálku ani o zatížení větrem. V reakci je zachován
skutečný směr: východní pozednice tlačí ven do −X, západní do +X.

- Největší síla od jedné krokve: MSP 11.74 kN;
  MSÚ 16.60 kN.
- Místní ekvivalent na šířku 0.930 m:
  MSP 12.62 kN/m
  (≈1287 kgf/m);
  nejde o konstantní zatížení po celé délce.
- Na celou jednu pozednici: MSP 56.45 kN,
  MSÚ 79.83 kN.
- Průměr po délce domu 8,99 m: MSP 6.28 kN/m
  (≈640 kgf/m),
  MSÚ 8.88 kN/m.

Skutečné síly nejsou rovnoměrné: pro návrh věnce je třeba zachovat jejich
polohy a určit skutečné boční podpory, jejich tuhost a kotvení. Průměr sám
není návrhovou obálkou. Změkčení podpory by přerozdělilo reakce v krovu;
nelze bez návrhu styku a ostatních podpor přejít na nulový vodorovný tlak.

## Zdroje

- [EC2 – betonové vlastnosti](https://cdn.eurocodeapplied.com/design/en1992/concrete-design-properties).
- [The Concrete Centre – deflection, cracking and creep](https://www.concretecentre.com/Codes/Design-Codes/Eurocode-2/Deflection.aspx).
- Geometrie a schematická výztuž: `house2.py`, `ifc_utils.py`, `house2.ifc`.
- Uložené rámové síly: `build/house2/purlin_lateral_check/results.json`.
