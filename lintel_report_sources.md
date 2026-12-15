# Překlady – regenerace a výpočtové podklady

15. 12. 2026. Interní soubor mimo vydávaný balík.

Zpráva D.2.2-05 obsahuje garáž, plný souvislý průřez 200 ×460 mm,
překlad pod vaznicí 200 ×500 mm a oba otvory 1675 mm v 1.NP, plné ŽB
200 ×250 mm. Model domu se tímto úkolem nemění.

Generování zdrojů a PDF: `.venv-pdf/bin/python lintel_report.py`.
Samotný export po ruční editaci Markdownu bez jeho přepsání:
`.venv-pdf/bin/python lintel_report.py --render-only`.
Oba příkazy zpracují pouze tento dokument.

Sekce a bodové účinky se levně přepočítají z ověřené cache pomocí
`garage_rc_lintel_check.calculate(width=200)`, bez nového řešení krovu nebo
IFC. Přízemní překlady se levně přepočítají z aktuálního IFC pomocí
`ground_rc_lintel_check.calculate()`, včetně skutečných roztečí a délek
nosníků. Výsledky a kontrolní součty jsou v `build/house2/lintel_report/results.json`.
Překlad pod vaznicí se přepočítá pomocí `purlin_rc_lintel_check.calculate()`;
prostorové rezervy načítá z aktuální triangulace IFC a kontroluje kolize
s krokvemi a ostatními nosnými prvky krovu.
Podrobné původní zatížení a nezávislá kontrola reakcí/momentů PyNite jsou v
`garage_lintel_heb_check.py` a `build/house2/garage_lintel_heb_check/results.json`.

Stálé zatížení obsahuje záměrné dvojí započtení některých objemů plných stěn
a věnců. Zátěž obou štítů a obou nezávislých maxim vaznic se připisuje jedinému
překladu. Nejde o tvrzení, že jde o skutečnou současnou sadu sil.
Do jednotlivých ostění okna jsou alternativně přesunuta všechna horní
zatížení. Žádné příznivé klenbové nebo prostorové roznášení se neuplatňuje.

Šířka je plných souvislých 200 mm, ne objemový průměr dutin bednění.
Tvarová zúžení u příčných žeber bloků nejsou zahrnuta; podmínka plného
průřezu je proto přímo ve zprávě. Nosník se integruje do 210mm věnce.

Rebar detail: 3Ø20 +2Ø16, Ø10/125, cnom=35 mm. Spodní mezery25 mm,
Dmax=16 mm (vůči dřívějšímu hornímu limitu20 mm je zvoleno menší kamenivo
pro rezervu při ukládání). Není to nová fyzická geometrie ani prováděcí výkaz.

Přízemní překlady: 200 ×250 mm, C25/30, 2Ø16 +2Ø12, Ø8/100,
cnom=35 mm, uložení250 mm, celková délka2175 mm. Betonová hlava zachová
300mm podporu MIAKO; její příznivá podélná únosnost se nepočítá.
Podrobnosti v `ground_rc_lintel_check.md` a `.py`.
Orientační popraskané průhyby a trhliny zůstávají v interním podkladu;
ve zprávě se netvrdí úplné posouzení MSP.

Překlad pod vaznicí: 200 ×500 mm, C25/30, 3Ø20 +2Ø16, Ø8/100,
cnom=35 mm, uložení250 mm, celková délka3125 mm. Předepsaných100 kN
je již návrhová síla, další1,35 se použije pouze na přidané tíhy.
Ohyb47,7 %, smyk38,7 %, tah včetně smyku55,9 %. Pod šikminou se vejde
do stávajícího zdiva s nejmenší rezervou162,89 mm; otvor zůstává2170 mm
nad hotovou podlahou před povrchovou úpravou. Podrobnosti a nezávislé
kontroly v `purlin_rc_lintel_check.md` a `.py`.
Únosnost Porfixu, roznášecí oblasti a kotvení nejsou tímto průřezem uzavřeny.

Rozsah: MSÚ průřezu v ohybu, smyku a dodatečném tahu. MSP, zakotvení,
uložení, konstrukční návaznost na věnec a požární odolnost jsou výslovně
odděleny od dílčího vyhovujícího závěru. Neměnit jej na souhrnné vyhovění.

Zdroje:
- [EC2, kap.6 a8](https://www.betonvecimento.com/wp-content/uploads/2015/04/eurocode-2-part-1-1-general-rules-building-2004.pdf).
- [EC2 – rozteče a kamenivo](https://www.eurocodes.fi/wp-content/uploads/1992/sahkoinen1992/Guide_EC2_EN.pdf).
- Podrobnosti předchozích kontrol: `garage_rc_lintel_200mm.md`,
  `garage_rc_lintel_check.md`, `garage_lintel_heb_check.md`.

Číselné kontroly: shoda s již ověřeným 200mm průřezem, 942,48 mm² spodní
výztuže, 402,12 mm² horní výztuže, rovnováha obdélníkového bloku a tlačené
oceli, ukončený ohybový diagram nosníku, skupinový součet liniových tíh.
