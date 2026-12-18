# ZTI – podklady a oprava bilancí

Interní návrhové poznámky, aktualizace **18. 12. 2026**. Nejsou součástí vydávané dokumentace.

## Rozsah opravy

- D.1.2.1-ZTI-01: aktuální předměty, denní voda a TV, energie, průtok vodovodu, odtokové jednotky a návaznost na ČOV. Původní tabulka s jednou vanou a nečitelným obrázkem vzorce byla odstraněna.
- IS01-D.1: jediná návazná změna výchozí denní bilance ZTI z 0,46 na 0,50 m³/den. Samostatný kapacitní výpočet IS01-D.3-01 zůstává na 600 l/den pro čtyři osoby a jmenovité kapacitě ČOV 750 l/den.
- Výkresy, počty uživatelů, zásobník, nastavení TV, rozměry potrubí a ČOV se nemění. Podrobný hydraulický návrh tras není tímto bilančním podkladem nahrazen.

## Počty a předpoklady

Z půdorysů 1.NP a 2.NP: 2 umyvadla, 2 WC s nádržkou, 1 sprcha, 1 kuchyňský dřez, 1 myčka a 1 pračka. Příprava dočasného dřezu v 0.03 je započtena do špičkových průtoků; není to další byt ani další uživatelé. Pro odpadní bilanci je zvolena pračka do 12 kg (DU 1,5), WC 6 l a sprcha bez zátky. Zálivka používá oddělenou dešťovou vodu.

Zachována je dosavadní návrhová studená složka 300 l/den, výslovně včetně směšovací vody. Zadání VYT je 300 l/den směsi při 40 °C, vstup 10 °C, zásobník 55 °C:

- TV ze zásobníku: 300 × 30/45 = 200 l/den.
- Studená pro směšování: 100 l/den; zbývající přímá studená spotřeba: 200 l/den.
- Celkem: 200 TV +300 SV = 500 l/den, zároveň 300 směsi +200 ostatní SV = 500 l/den.
- Ročně 182,50 m³ při 365 dnech; průměrně 15,21 m³/měsíc. Nezaměňovat rok se 360 dny.
- Teplo odběru 10,465 kWh/den, zásobník 0,066 ×24 = 1,584 kWh/den, součet 12,049 kWh/den. Stejná konstanta 4186/3600 Wh/(l·K) jako `heating_checks.py`; součet vychází z nezaokrouhlených hodnot. Bez ztrát rozvodů a bez cirkulace, nejde o elektrickou spotřebu.

500 l/den je návrhová bilance domácnosti, nikoli naměřená spotřeba. 600 l/den je samostatný konzervativní kapacitní případ ČOV, nikoli další přítok přičtený k ZTI.

## Průtokové kontroly

Pro rodinný dům QD = √Σ(n × QA²). QA: umyvadlo/dřez/sprcha/pračka 0,2 l/s, nádržka WC/myčka 0,1 l/s. Včetně přípravy dřezu je součet druhých mocnin 0,270 (l/s)², tedy QD = 0,5196 l/s. Pro společný přívod se místa nezdvojují jako samostatný odběr SV a TV. Pro PE d32×3,0 vychází z tohoto průtoku orientační rychlost 0,98 m/s; samotná rychlost neověřuje tlakové poměry a celou trasu.

Kanalizace, systém I: ΣDU = 9,5 l/s včetně přípravy; K = 0,5 dává 1,541 l/s. Po respektování největšího jednotlivého DU = 2,0 l/s je sanitární odtok 2,0 l/s. Pro souhrnné zadání přidána **návrhová rezerva** 0,1 l/s na technické kondenzáty, tedy 2,1 l/s. Rezerva není odhadem skutečného nepřetržitého množství kondenzátu ani pitné spotřeby.

Strojově zkontrolované vstupy a výsledky této revize: `build/zti-balance-2026-12-18/calculation.json`. Záloha před úpravou: `build/zti-balance-2026-12-18/before/`.

## Zdroje

- ČSN 75 5455 a soubor ČSN EN 806 – výpočtový průtok a dimenzování vodovodu.
- [Jakub Vrána: Stanovení výpočtového průtoku, TOPIN](https://www.topin.cz/clanky/dimenzovani-vnitrnich-vodovodu-1-cast-stanoveni-vypoctoveho-prutoku-detail-7315), §2.3.1: odmocnina součtu druhých mocnin pro rodinné domy; průtok je jen jednou částí hydraulického návrhu.
- [CTI INFO 3/2017](https://cechtop.cz/sites/default/files/2021-06/CTI-INFO-3_2017.pdf), tabulka 2: QA podle ČSN 75 5455, včetně myčky 0,1 l/s a pračky 0,2 l/s. Hodnoty LU a jiné evropské postupy se s tímto vztahem nemíchají.
- ČSN EN 12056-2, systém I, a ČSN 75 6760 – odtokové jednotky, součinitel a hydraulika kanalizace.
- [Pipelife Master3Plus, design a specifikace](https://www.pipelife.cz/content/dam/pipelife/czech-republic/ke-stazen%C3%AD/katalogy/vnitrni-odpady/Master3Plus%20design%20a%20specifikace%20%281%29.pdf), tištěné strany 14–15: DU a vztah Qww = K√ΣDU.
- [Wilo – přehled EN 12056-2](https://cms.media.wilo.com/cdndoc/wilo154009/915705/wilo154009.pdf), strana 5: pračka do 12 kg DU 1,5, WC s 6l nádržkou DU 2,0.
- [TZB-info – větrání vnitřní kanalizace](https://voda.tzb-info.cz/kanalizace-splaskova/21769-vetrani-vnitrni-kanalizace): minimální průtok podle největšího DU a K = 0,5 pro rodinné domy.
- Vydané D.1.2.1-VYT-03/05 – teploty, denní odběr TV a štítková ztráta zásobníku; IS01-D.3-01 – zachovaný kapacitní případ ČOV.

Webové podklady jsou uvedeny zde; oficiální zpráva odkazuje na normy a části projektu.
