# Sousední dům na parcele 107 – předběžná kontrola oken

Datum: 12. 12. 2026. **Interní podklad k bodu PBŘ TODO 10; nejde o konečné stanovení PNP souseda.** Oficiální zprávy a výkresy se touto kontrolou nemění.

## Podklad a otvory

Zdroj: `/home/spock/Documents/PD_Zouhar/projekt/D1.1. ARCHITEKTONICKO STAVEBNÍ ŘEŠENÍ (SO01)/D1.1.2.půdorys 1.NP.pdf`, strana 1, deklarované měřítko 1:50. [Výřez](build/house2/pbr_neighbour_windows_plan_excerpt.png). Šířky přibližně odečteny z vektorových úseček zasklení při převodu 56,693 PDF bodu/m; nejsou zaměřením ani kótami otvorů. Výšky ve výkresu uvedeny nejsou. Pořadí níže je od ulice k zahradě. Stavebník odhaduje větší okna nejvýše 1,5 × 1,5 m a malá přibližně 0,5 × 0,5 m; pro malá okna zvyšujeme předpoklad na 0,6 × 0,6 m podle nakreslených šířek.

| ID | Místnost | Šířka ze zasklení | Předpoklad pro první kontrolu |
|---|---|---:|---:|
| N1 | Obytná místnost, okno použité pro zastínění | 1.45 m | 1.50 × 1.50 m |
| N2 | Chodba | 0.55 m | 0.60 × 0.60 m |
| N3 | Spíž | 0.57 m | 0.60 × 0.60 m |
| N4 | Koupelna | 0.55 m | 0.60 × 0.60 m |
| N5 | Zadní místnost, bez popisu ve výkresu | 1.30 m | 1.50 × 1.50 m |

Všech pět oken se započítává současně jako plně otevřené sálající plochy. Zadní okno není vynecháno kvůli možné neobsazenosti místnosti. Ve výkrese je také okno do ulice; není součástí tohoto soupisu pěti oken na fasádě obrácené k našemu domu.

## Horní mez sálání bez znalosti výškového osazení

Přepočteny aktuální půdorysy z umístění domu a katastrálního obrysu souseda: nejmenší vzdálenost od dokončené fasády našeho domu **5.2051 m**, od půdorysu celé naší střechy **4.8028 m**. Střešní půdorys zahrnuje přesahy 600/375 mm od zdiva; odstup se neodečítá paušálně od fasádního rozměru. Katastrální obrys nenahrazuje přesné zaměření.

Pro citlivost použito pᵥ = **55 kg/m²** a I₀ = **119.67648 kW/m²**. Nejde o doložené zatřídění konstrukčního systému souseda. Základní normová hodnota pro RD je 40 kg/m²; přídavek 15 je zde zvolený nepříznivější scénář. Výpočet I₀ je stejný jako v ostatních radiačních podkladech: T = 20 + 345 log₁₀(8pᵥ + 1), I₀ = 5,67·10⁻¹¹(T + 273)⁴ při emisivitě 1.

Pro difuzní plošné sálání platí horní mez:

**q ≤ I₀ ΣA / (π d_min²)**.

Oba směrové kosiny jsou nahrazeny 1 a každé okno je přisunuto na nejmenší vzdálenost kterékoliv části sousedovy fasády. Svislá vzdálenost se nezapočítává; skutečná prostorová vzdálenost je alespoň vzdálenost půdorysná. Horní mez proto platí pro libovolnou výšku oken a natočení přijímající plochy v rámci uvažovaných rozměrů. Nejde o náhradu původního domu obdélníkem ani o předpoklad společného středu všech oken. Stínění stavbami a terénem se nepoužívá.

| Scénář | Součet ploch | Horní mez na fasádě [kW/m²] | Horní mez na střeše [kW/m²] | Na střeše při zkrácení odstupu o 0,20 m [kW/m²] |
|---|---:|---:|---:|---:|
| Odhadované výšky | 5.58 m² | 7.85 | 9.22 | 10.03 |
| Všechna okna vysoká 2,0 m | 9.60 m² | 13.50 | 15.85 | 17.26 |

Všechny uvedené horní meze jsou pod porovnávací hodnotou **18,5 kW/m²**. Zvýšení všech pěti výšek na 2,0 m ponechává rezervu i při dodatečném zkrácení odstupu o 0,20 m. Tento přídavek je citlivost na polohu, nikoli odhad přesnosti katastru.

**Závěr pro tuto část:** za uvedených rozměrových a zdrojových předpokladů samotné sálání těchto pěti oken nevyžaduje změnu našeho domu. Výsledek neprokazuje, že přesné výšky jsou do 2 m, že jsou podklady stavebně aktuální nebo že jde o úplný soupis zdrojů souseda.

## Zbývající rozsah bodu 10

- Ostatní zdroje, zejména sousedovy střešní přesahy a případné další požárně otevřené konstrukce. Okno do ulice posoudit s jeho skutečným natočením, pokud může působit k našemu objektu.
- Působení druhého sousedního domu na parcele 102.
- Plameny, případné odpadávání a venkovní úniková cesta; uvedené vzdálenosti platí pro náš dům a střechu, nikoli pro celou plochu venkovního schodiště/podesty a pozemku.
- Převzetí skutečných vstupů a závěru zpracovatelem PBŘ.

Zdroj postupu a základního pᵥ: [ČKAIT TP 1.7, kapitoly 9 a 13](https://profesis.ckait.cz/dokumenty-ckait/tp-1-7/). Otisky podkladu a číselné vstupy jsou v `build/house2/pbr_neighbour_windows.json`. Pro reprodukci stačí přepočítat I₀ a tři sloupce q uvedeným vzorcem; minimální vzdálenosti znovu získá `prepare_site` / `transformed_geometry` z `pbr_distances.py` pro obdélníky aktuální fasády a střechy.
