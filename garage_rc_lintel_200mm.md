# ŽB překlad 200 ×460 mm – dílčí pevnostní kontrola

15. 12. 2026, interní podklad, model a vydaná dokumentace beze změny.

**Souvislý plný obdélník 200 ×460 mm**, C25/30, B500B. Příklady výztuže:
3 Ø20 dole, 2 Ø16 nahoře, uzavřené třmínky Ø10/125. Krytí třmínků 35 mm,
účinná výška d=405 mm. γc=1,5, γs=1,15, αcc=0,85, bez redistribuce momentů.
Krytí vůči požárnímu namáhání není tímto zadáním ověřeno.

- Ohybová únosnost **MRd=145.98 kNm**.
- Smyková únosnost s uvedenými třmínky a cotθ=1:
  **VRd=199.15 kN**; betonová tlaková diagonála
  **VRd,max=278.84 kN**.
- x/d=0.286, tažená výztuž na mezi kluzu.
- Spodní řada má **25 mm světlé mezery**. Z hlediska doporučeného vztahu
  EC2 max(Ø, dg+5 mm, 20 mm) to odpovídá nejvýše dg=20 mm, bez rezervy
  v horizontálním uspořádání. Dostupná plocha uvnitř třmínků je 110 mm:
  3×20 +2×25 =110 mm. Nutno dodržet skutečné krytí a montážní geometrii.

Ponechána konzervativní obálka zdiva, věnců, okrajových pásů stropů,
užitného zatížení a nezávislých maxim obou střešních reakcí. Zahrnuty
alternativy přenosu do jednotlivých ostění okna nad garáží. Jen vlastní tíha
nového nosníku odpovídá zmenšené šířce. Světlost vrat 2275 mm,
předběžně uložení 250 mm na obou koncích, výpočtové rozpětí 2525 mm.

- MEd nejvýše **96.91 kNm**,
  využití **66.4 %**.
- VEd nejvýše **175.97 kN**,
  využití **88.4 %**.
- Konzervativní součet tahového požadavku od maxima ohybu a dodatečného
  tahu od smyku využívá **81.4 %**.

**Dílčí průřezová pevnostní kontrola vyhovuje.** Výsledek platí pro plný
souvislý obdélník, nikoli automaticky pro dutiny a zúžení 300mm bednicích
tvárnic. Příčná žebra běžného bednění nelze ignorovat. Není dokončeno MSP
(trhliny a dlouhodobý průhyb), zakotvení, uložení, pracovní spáry ani požár.

Proti variantě 300 ×460 mm klesá únosnost v ohybu jen z 149,52 na
145,98 kNm: zachováno množství podélné výztuže i účinná výška. Omezuje
se však prostor pro výztuž a horní mez smykové únosnosti betonu.

Data: `build/house2/garage_rc_lintel_check/results_200mm.json`.
Generování: `.venv-roof3d/bin/python garage_rc_lintel_check.py --width 200`.

Kontroly výpočtu: nezměněné původní 300mm výsledky, nezávislé uzavřené
řešení 200mm průřezu bez tlačené výztuže, rovnováha s tlačenou výztuží,
tečení spodních prutů a jejich geometrické uspořádání.

[EC2 – rozteče výztuže, čl.8.2](https://www.betonvecimento.com/wp-content/uploads/2015/04/eurocode-2-part-1-1-general-rules-building-2004.pdf).
