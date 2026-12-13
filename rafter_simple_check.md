# Krokev – prostý nosník mezi pozednicí a vaznicí

Kontrola 13. 12. 2026. Geometrie z aktuálního `house2.py`; model se nemění.

- Průřez 80 × 200 mm, C22.
- Rozteč krokví 1,000 m. Vodorovná vzdálenost podpor 2.980 m;
  rozpětí po sklonu 3.682 m; sklon 35.96°.
- Dvě neposuvné svislé podpory, volné natočení; bez rámového působení.
  Zatížení působí pouze mezi podporami, bez přesahů a části nad vaznicí.
- Stálé vrstvy 150 kg/m² šikmé plochy + vlastní tíha krokve (450 kg/m³).
  FVE je případně součástí tohoto limitu 150 kg/m², není přidána navíc.
- Sníh 1,50 kN/m² vodorovného průmětu střechy – dosavadní projektový předpoklad.
- Třída provozu 2; kmod = 0,8 pro kombinaci se sněhem, 0,6 pro samotné stálé
  zatížení; γM = 1,3; kdef = 0,8; ψ2,sníh = 0.
- C22: fm,k = 22 MPa, fv,k = 3,8 MPa, Emean = 10 000 MPa, Gmean = 630 MPa.
  Bez zvýšení pevnosti společným působením krokví; kcr = 0,67 pro smyk.

Svislé zatížení na metr šikmé krokve: G = 1.5421 kN/m,
S = 1.2141 kN/m. Pro ohyb se obě hodnoty násobí cos(sklon).
Návrhová kombinace 1,35 G + 1,50 S. Celková svislá provozní síla na úseku
je 10.15 kN; návrhová svislá reakce každé podpory
7.19 kN.

| Kontrola | Výsledek | Srovnání |
|---|---:|---|
| Ohyb MEd / MRd | 5.35 / 7.22 kNm | 74.1%, vyhovuje |
| Smyk, plný průřez | 34.8% | vyhovuje |
| Okamžitý průhyb kolmo ke krokvi | 10.46 mm | L/300 = 12.27 mm, vyhovuje |
| Konečný průhyb včetně dotvarování | 15.14 mm | L/250 = 14.73 mm, mírně překročeno |

Vzorce: M = qL²/8, V = qL/2, W = bh²/6, I = bh³/12.
Průhyb = 5qL⁴/(384EI) + qL²/[8(5/6)GA]. Konečný průhyb = 1,8 uG + uS.
Uvedené průhyby jsou kolmo k ose krokve, bez nadvýšení a bez sedání podpor.
L/300 a L/250 jsou zde zvolená srovnávací kritéria; nejsou tvrzením o jediném
povinném limitu pro všechny střechy a podhledy.

**Závěr:** plný průřez vyhovuje ohybu a smyku za uvedených předpokladů.
Konečný průhyb je na hranici a pro zvolený cíl L/250 mírně nevyhovuje.
Celkové ověření krokve dosud nezahrnuje zářezy, otlačení, spoje, stabilitu,
osovou sílu a její interakci s ohybem, poddajnost vaznice, zatížení mimo podporovaný
úsek, vítr ani lokální navátí sněhu. Při posuzování stability je nutné doložit
boční zajištění krokve. Výsledek není průkazem celého krovu.

Podklady pro materiál a postup: [Swedish Wood – Design of timber structures,
Volume 2, EN 338 / Eurocode 5](https://www.svenskttra.se/siteassets/5-publikationer/pdfer/sw-design-of-timber-structures-vol2-2022.pdf).
Konkrétní české národní parametry a kritéria podhledu patří do konečného posouzení.
