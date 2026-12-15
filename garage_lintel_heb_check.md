# HEB200 nad garážovými vraty – předběžná kontrola

Interní podklad, 14. 12. 2026. Bez změny modelu a oficiálních výstupů.

Otvor 2275 mm, předběžná uložení 250 mm na obou koncích, výpočtové rozpětí
2525 mm, celková délka 2775 mm. HEB200 S235; bez nosného spolupůsobení výplně.
Ocelové vlastnosti jsou shodné s kontrolou překladu pod vaznicí.

## Zatížení

MIAKO nad S.03 i nad pokojem 0.03 má hlavní nosníky podél X, tedy rovnoběžně
s uliční stěnou. Do překladu se nepřevádějí koncové reakce celých stropů.
Pro místní okrajové účinky je přesto konzervativně přidán pás šířky 0,5 m
z obou stropů, včetně podlah, omítek a užitného zatížení 3 kN/m².

Zdivo 1.NP se ponechává jako plný obdélník bez odečtu okna; celý horní štít
je nahrazen obdélníkem výšky 3,480 m bez odečtu sklonu a otvorů. VPC 20 /18
kN/m³, vyplněné bednění 24 kN/m³. Přidány povrchy, izolace a samostatné věnce,
i když jejich objem není z obdélníků zdiva odečten. Zahrnuty HEB a beton mezi
pásnicemi. Tíha na koncových přesazích je konzervativně přesunuta do rozpětí.
Základová deska, pas, podlaha suterénu ani zemina překladem neseny nejsou.

Ze stejného nezměněného prostorového modelu krovu se použijí obálky svislých
reakcí na štítech obou vaznic, 2 ×30,505 = **61,010 kN již návrhově**.
Záměrně jsou oba nezávislé extrémy, včetně možnosti jejich výskytu na zadním
štítu, připsány tomuto jedinému překladu a přesunuty do středu rozpětí.
Nejde o tvrzení, že tato zatížení v této poloze skutečně současně působí.

Pro nerovnoměrný přenos přes okno pokoje 0.03 (1500 mm) jsou navíc uvažovány
dva případy: celé zatížení horní stěny nad pruhem překladu a obě střešní síly
se přenesou pouze jedním z ostění okna. Výsledné body leží v X=1,370 /3,120 m.
Neprovádí se odpočet spodního obdélníku zdiva. Tato obálka sleduje možnou
koncentraci u ostění; nenahrazuje detailní návrh všech nadřazených překladů
nebo obecný důkaz celého zděného systému kolem otvorů.

Dodatečné G násobeno 1,35, Q 1,50; střešní návrhové reakce se znovu nenásobí.

| Případ | MEd [kNm] | Ohyb | Klopení | VEd [kN] | Horní mez průhybu [mm] |
|---|---:|---:|---:|---:|---:|
| Full rectangular walls + both roof forces at centre | 95.86 | 71.6 % | 95.0 % | 121.35 | 5.37 |
| All upper-wall and roof load at east window jamb | 78.19 | 58.4 % | 77.5 % | 159.92 | 4.58 |
| All upper-wall and roof load at west window jamb | 53.38 | 39.9 % | 52.9 % | 174.30 | 3.36 |

MRd,el = **133.86 kNm**, Mb,Rd = **100.93 kNm**,
VRd = **336.89 kN**. Klopení kontrolováno na celé délce s vidlicovými
podporami, volnou deplanací, C1=1, C2=2, zatížení na horní pásnici a křivkou b.
Průhyb úmyslně ponechává plné návrhové zatížení; není skutečným MSP výpočtem,
ale přísnější horní mezí. L/300 = 8,42 mm. Reakce a momenty každého případu
ověřeny nezávislým modelem PyNite.

**Ocelový nosník HEB200 v této předběžné kontrole vyhovuje.** Největší využití
konzervativního klopení je 95,0 %. Detail bočního a torzního zajištění na
koncích musí být skutečně proveden. Uložení na betonové podezdívce se nesmí
zaměnit za již ověřené jen proto, že vyhověl ocelový průřez: reakce dosahují
174,30 kN a tlak pod samotnou pásnicí 200 ×250 mm až 3,49 MPa v extrémní
jednostranné obálce. Je třeba navrhnout betonové roznášecí podklady, ověřit
místní zatížení vyplněného bednění a požární ochranu. Toto není dokončený
návrh překladu ani jeho požární klasifikace.

Skript: `garage_lintel_heb_check.py`; úplná vstupní data, součty a výsledky:
`build/house2/garage_lintel_heb_check/results.json`. Data podkladních sil krovu
byla před použitím ověřena porovnáním úplného Layout před/po změně věnce a
kontrolními součty všech zdrojů výpočtu. Model domu se nespouštěl.

Zdroj ocelových vlastností:
[SWT HE Details](https://www.stahlwerk-thueringen.de/wp-content/uploads/2025/06/SWT-HE-Details.pdf).
