# Překlad pod vaznicí – porovnání HEB při 100 kN

Interní podklad, 14. 12. 2026. Žádná změna modelu ani vydané dokumentace.

Otvor 2625 mm, předběžně uložení 250 mm na obou koncích, výpočtové rozpětí
2875 mm, celková délka 3125 mm. Síla vaznice 1230 mm od středu východního
uložení. Ocel S235. **100 kN je již návrhová síla**; znovu se nenásobí.

Navíc celý obdélník zdiva tl.300 mm, výšky 1,210 m nad otvorem při 6 kN/m³,
bez příznivého klenbového přenosu a bez odečtu otvorů nebo objemu překladu;
omítka 10 mm z obou stran při 18 kN/m³. Vlastní tíha HEB a beton mezi pásnicemi
při 25 kN/m³ bez spolupůsobení. Dodatečné stálé zatížení násobeno 1,35.
Tíha koncových přesahů je konzervativně přesunuta do rozpětí.

| Profil | MEd [kNm] | MRd,el [kNm] | Mb,Rd, konzervativní klopení [kNm] | Klopení | Průhyb při plných 100 kN [mm] |
|---|---:|---:|---:|---:|---:|
| HEB140 | 75.31 | 50.67 | 34.39 | 219.0 % | 16.91 |
| HEB160 | 75.62 | 73.20 | 50.85 | 148.7 % | 10.38 |
| HEB180 | 75.96 | 100.02 | 70.23 | 108.2 % | 6.89 |
| HEB200 | 76.34 | 133.86 | 96.45 | 79.2 % | 4.72 |

Pro průhyb se úmyslně ponechává celých 100 kN, přestože jde o návrhovou
sílu; jde o horní kontrolní mez, nikoli odvozenou MSP kombinaci. Mez L/300
je 9,58 mm. Přičtena horní mez smykového průhybu. Okamžitý a konečný
pružný průhyb samotné oceli jsou při běžné teplotě shodné.

Klopení: plná nezajištěná délka mezi středy podpor, vidlicové zajištění na obou
koncích, volná deplanace, zatížení na horní pásnici, C1=1, konzervativní C2=2,
křivka b, γM0=γM1=1. Nejde o přesné hledání nejmenšího použitelného profilu:
HEB180 může vyhovět při konkrétním bočním zajištění nebo přesnějším výpočtu
kritického momentu pro skutečný průběh momentu. HEB160 v této elastické
kontrole nevyhoví už samotnému ohybu; plastická rezerva se neuplatňuje.

HEB200 má únosnost ocelového průřezu a rezervu i v uvedené konzervativní
kontrole klopení. Platí uvedené koncové zajištění a centrické zavedení síly.
Místní tlak do stojiny se kontroluje pro délku přenosu síly 180 mm nahoře,
uložení 250 mm na koncích; interakce s ohybem je uchována v JSON.
**Není doložena únosnost Porfixu, roznášecích podkladů ani požární odolnost.**
Předběžný tlak pod samotnou pásnicí HEB200 dosahuje přibližně
1.31 MPa; podklad nelze považovat za ověřený
jen proto, že vyhověl ocelový nosník. R30 je nutné řešit jako samostatnou
chráněnou sestavu s potřebným kotvením ochrany.

Reakce a ohyb všech čtyř variant ověřeny nezávislým modelem PyNite.

Zdroje:
- [SWT – HE B rozměry a statické vlastnosti, str.1–2](https://www.stahlwerk-thueringen.de/wp-content/uploads/2025/06/SWT-HE-Details.pdf).
- [JRC – Commentary EN1993-1-5, místní tlak do stojiny](https://eurocodes.jrc.ec.europa.eu/sites/default/files/2021-12/EUR22898EN.pdf).
- Výpočtové vztahy a stejný konzervativní model klopení jako `roof_heb_check.py`.
