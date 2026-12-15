# Věnec na bočních stěnách – šířka 240 / 300 mm

Interní srovnání, 14. 12. 2026. Bez změny modelu a vydané dokumentace.

Vodorovný ohyb věnce 330 mm vysokého; čtyři rohové Ø16 celkem, dva tažené
na příslušném líci. C25/30, B500, αcc=0,85, γc=1,5, γs=1,15. Jde o stejné
pracovní předpoklady jako v předchozí kontrole. Krytí hlavních prutů 45 mm
je převzato ze schematického modelu, není hotovým výztužným detailem.
Při rozšíření se musí zvětšit také šířka výztužného koše, aby pruty zůstaly
u líců se stejným krytím. Pouhé přidání betonu kolem úzkého koše neposkytne
tento nárůst ramene vnitřních sil.

| Veličina | 240 mm | 300 mm |
|---|---:|---:|
| Účinná výška pro vodorovný ohyb d [mm] | 187,0 | 247,0 |
| Rameno vnitřních sil z [mm] | 168,3 | 228,3 |
| Předběžná ohybová únosnost MRd [kNm] | 29,43 | 39,92 |
| Využití při MEd=26,34 kNm, průběžný věnec | 89,5 % | 66,0 % |
| Využití při MEd=31,28 kNm, prostá pole | 106,3 % | 78,4 % |
| Hrubý moment setrvačnosti [10⁶ mm⁴] | 380,16 | 742,50 |

- Ohybová únosnost **+35,7 %** se stejným množstvím výztuže.
- Hrubá nepopraskaná tuhost **×1,953**,
  tedy při stejné statické soustavě a předepsaných silách nepopraskaný
  pružný průhyb **×0,512**.
- Zjednodušený plně popraskaný transformovaný průřez pouze se dvěma taženými
  pruty dává poměr tuhostí ×1,829.
  Nejde o výpočet skutečného průhybu; dotvarování, tahové zpevnění mezi
  trhlinami, protilehlá výztuž a rozdílné popraskání po délce nejsou zahrnuty.
- Geometrický moment při vzniku trhlin roste o56,25 % při stejném betonu.
- Beton navíc na obou bočních stěnách délky 8,99 m:
  **0,356 m³**, orientačně
  **0,89 t**. Tento přírůstek nebyl doplněn
  do žádného vydaného modelu nebo výkazu, protože jde zatím o variantu.

Momentová obálka26,34 kNm je převzata z prostorového krovu s příčně pevnými
osedláními a samostatného průběžného věnce. Rovnoměrné zvýšení EI obou
polí při tuhých podporách nemění v této lineární soustavě rozdělení sil,
jen průhyby; nejde o nový spřažený výpočet poddajného krovu a věnce.
Skutečná tuhost podpor a popraskání mohou rozdělení změnit.
Toto srovnání nedokládá celý věnec včetně kroucení, třmínků, kotvení a větru.

Podklady:
- [EC2 – betonové vlastnosti](https://cdn.eurocodeapplied.com/design/en1992/concrete-design-properties).
- [The Concrete Centre – deflection, cracking and creep](https://www.concretecentre.com/Codes/Design-Codes/Eurocode-2/Deflection.aspx).
- [Výpočet skutečných sil](ring_beam_roof_forces.md).
