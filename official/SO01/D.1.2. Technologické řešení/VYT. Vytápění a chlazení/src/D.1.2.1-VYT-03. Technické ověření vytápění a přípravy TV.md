# D.1.2.1-VYT-03. Technické ověření vytápění a přípravy TV

**RD Lažánky – aktualizace 7. 12. 2026**

## 1. Zvolená soustava a výsledek

Mitsubishi Electric Ecodan PUZ-SWM80YAA + ERSF-YM9E, šest paralelních FCU: 4× IVAR.SL DC600 (pokoje 0.01–0.03 a chodba 0.04), 1× IVAR.SL DC1000 (obývací pokoj 1.01) a 1× Reverso BT400 (koupelna 0.05). Zásobník TV QUANTUM Q7-400-WWM, 400 l pro čtyři osoby.
Návrh vytápění: +20 °C, koupelna +25 °C, venku −15 °C, voda 40/35 °C. Nevytápěný suterén se zkouší při +5 °C a samostatně při 0 a −15 °C. Hodnota +5 °C není výsledkem výpočtu teploty suterénu. Nízké otáčky jsou cílem pro pokoje 0.01–0.03; u chodby, koupelny a obývacího pokoje jsou přípustné vyšší otáčky podle potřebného výkonu. Kamna nejsou započtena jako automatický zdroj.
Při suterénu +5 °C je ztráta **4.50 kW** a Mitsubishi při A−15/W40 poskytuje **7.00 kW**, rezerva **2.50 kW**. Investorem je zvolen třífázový model Power Inverter výkonové třídy 8 kW (A2/W35). Vestavěný 9kW třífázový dohřev se pro přívod 3×25 A navrhuje omezit na 3 kW; pro společné prostory je přijata níže uvedená koncepce předání tepla do místností bez těles. Přesný čas nabíjení TV závisí na skutečném provedení. Jde o předběžné technické ověření, nikoli normový výpočet ČSN EN 12831-1.

## 2. Ztráty a zdroj

Použita je aktuální geometrie VYT-02 a návrhová citlivost vodivostí: minerální vata +7 %, EPS +3 %, XPS beze změny. Nadále se vynechává kladný odpor zdiva a dalších pevných vrstev; nezapočítávají se slunce, osoby ani kamna. Větrání 240 m³/h, účinnost 77 %, dodatečná infiltrace 0,10 h⁻¹ a přirážka tepelných mostů ΔU 0,05 W/(m²·K). Vlastní ztráty suterénu se k jeho podlaze nepřičítají podruhé.

| Venku / suterén [°C] | 1.NP [kW] | 2.NP [kW] | Celkem [kW] | Mitsubishi W40 [kW] | Rezerva [kW] |
|---|---:|---:|---:|---:|---:|
| -15 / -15 | 2.86 | 2.03 | 4.89 | 7.00 | 2.11 |
| -15 / +5 | 2.47 | 2.03 | 4.50 | 7.00 | 2.50 |
| -15 / +0 | 2.56 | 2.03 | 4.60 | 7.00 | 2.40 |
| -5 / +5 | 1.89 | 1.45 | 3.33 | 8.71 | 5.38 |

Výkony jsou tabulková maxima Mitsubishi, nikoli tichý režim. Výrobce zahrnuje odmrazování do šedě vyznačených bodů tabulky (−7 a +2 °C); nelze tento údaj zobecnit na každou buňku. Při hypotetickém suterénu −15 °C zbývá asi 2.11 kW; nejde o zaručenou horní mez skutečné ztráty. Změna infiltrace na 0,20 h⁻¹, účinnosti větrání nebo tepelných mostů může rezervu vyčerpat. Přesný návrhový stav se koordinuje se stavební částí a energetickým hodnocením.

### Orientační bod bivalence pro prostorové vytápění

| Přívod [°C] | Suterén [°C] | Venkovní bod [°C] |
|---:|---:|---:|
| 40 | -15 | -22.5 |
| 40 | +5 | -23.3 |

Toto není teplota zákazu elektrodohřevu. Nabíjení TV přerušuje vytápění, teploty a výkony jsou přibližné a dohřev musí zůstat dostupný i nad tímto bodem.

## 3. Jednotky při 40/35 °C, místnosti 20 °C a koupelna 25 °C

Odhad používá poměr LMTD vůči referenci 45/40/20 °C, přibližně 0,776. Jde o první přiblížení, nikoli garantovaný výrobkový výběr. SL600 má referenční výkon 1,20 kW na nízké rychlosti, SL1000 2,82 kW na střední rychlosti podle certifikovaných referenčních INNOVA AirLeaf; shodu skutečné dodávky IVAR a pracovní průtok potvrdit. Z toho vychází přibližně 0,931 kW pro SL600 nízko a 2,187 kW pro SL1000 středně.

| Místnost / jednotka | Vlastní ztráta [W] | Připsané společné prostory [W] | Bilanční potřeba [W] | Odhad maxima 40/35 [W] | Voda při 5 K [l/h] |
|---|---:|---:|---:|---:|---:|
| 0.01, SL 600 DC | 552 | 0 | 552 | 2342 | 95 |
| 0.02, SL 600 DC | 552 | 0 | 552 | 2342 | 95 |
| 0.03, SL 600 DC | 578 | 0 | 578 | 2342 | 99 |
| 0.04, SL 600 DC | 419 | 277 | 696 | 2342 | 120 |
| 0.05, Reverso BT400 | 366 | 0 | 366 | 527–666 (odhad) | 63 |
| 1.01, SL 1000 DC | 1738 | 19 | 1757 | 3351 | 302 |

Koupelna při 25 °C potřebuje asi 366 W při suterénu +5 °C nebo 389 W při −15 °C. Zahrnut je dohřev přestupního vzduchu a přestup do sousedních 20°C prostor; vnitřní přestupy se v celkové bilanci domu vyrovnají. Na nejchladnější dny se počítá s vyššími otáčkami Reverso.

### Nízké otáčky v pokojích 0.01–0.03 při vytápění

Při vodě 40/35 °C a vnitřní teplotě 20 °C vychází odhad SL600 nízko 931 W, po dodatečné 15% výkonové srážce 791 W. Tato srážka je výpočtovou rezervou, nikoli certifikovanou tolerancí výrobku. Venkovní teplota v obou sloupcích je −15 °C.

| Pokoj | Potřeba, suterén +5 °C [W] | Potřeba, suterén −15 °C [W] | SL600 nízko po srážce [W] |
|---|---:|---:|---:|
| 0.01 | 552 | 631 | 791 |
| 0.02 | 552 | 631 | 791 |
| 0.03 | 578 | 674 | 791 |

V uvedených zimních variantách vychází nízká rychlost s rezervou ve všech třech pokojích. Referenční nízkorychlostní bod pochází z INNOVA SL600; shoda skutečné dodávky IVAR a vodních průtoků zůstává přejímací podmínkou. Letní výkon při nízké rychlosti se posuzuje samostatně ve VYT-04.

Chodba 0.04 má vlastní SL600 pod schody. Její FCU podle zvoleného návrhového předpokladu vytápí také horní chodbu přirozeným prouděním otevřeným schodištěm; její ztráta se proto přičítá přízemní chodbě. Vnitřní WC 1.02 je temperováno z okolních vytápěných místností a jeho malá ztráta je bilančně připsána obývacímu pokoji. Nejde o samostatný výpočet přirozeného proudění; jde o přijatou koncepci návrhu.
Reverso BT400 má doloženy výkony po rychlostech a referenční vodní průtoky při vstupní vodě 50 °C / místnosti 20 °C; přepočet vlastních dat na 40/35 °C je v kapitole 6. Elektrický čelní panel 150 W se do vodního výkonu nezapočítává. Ověřit kompatibilní ventil, termostat a centrální sezónní přepínání; IVAR regulace se na Reverso BT400 nepřenáší.
SL600 má katalogový akustický tlak nízko/středně 26/34 dB(A), SL1000 28/38 dB(A) v 1 m. Nejde o hluk u postele nebo sedačky. V nejchladnějších dnech jsou u SL1000 přípustné vyšší otáčky nebo dobrovolná kamna; kompresorová bilance kamna nezapočítává. Ekvitermní přívod 40 °C při −15 °C /36 °C při +15 °C podle VYT-05 zachovává spouštěcí práh vodní sondy Reverso nad 35 °C.

## 4. Hydraulika a objem

Šest větví: pět IVAR s ventilovou sadou IVAR.139 V20139 a ECA644II; jedna samostatně koordinovaná jednotka Reverso BT400. Vestavěné čerpadlo Mitsubishi, společná potrubí 32×3 mm, větve SL600 20×2 mm a SL1000 32×3 mm. Větev Reverso BT400 20×2 mm, přechody na G 3/4 vpravo. Kontrolní délky jsou 20 m společných a 30 m každé větve, vždy součet přívodu a zpátečky; nejde o zaměřené trasy ani délku schématických šipek.

| Větev | Průtok [l/h] | Cesta [kPa] | Poznámka |
|---|---:|---:|---|
| 0.01 | 95 | 34.3 | Odhad z tlakové charakteristiky IVAR a Kvs 3,6 |
| 0.02 | 95 | 34.3 | Odhad z tlakové charakteristiky IVAR a Kvs 3,6 |
| 0.03 | 99 | 34.4 | Odhad z tlakové charakteristiky IVAR a Kvs 3,6 |
| 0.04 | 120 | 34.9 | Odhad z tlakové charakteristiky IVAR a Kvs 3,6 |
| 0.05 | 63 | 53.3 | Rezerva 10 kPa výměník + 10 kPa ventil; návod: výměník 5 kPa při 103 l/h topení |
| 1.01 | 302 | 38.0 | Odhad z tlakové charakteristiky IVAR a Kvs 3,6 |

Součet větví **774 l/h**, zdroj **1320 l/h**; obtok přibližně **546 l/h**. Nejvyšší kontrolní cesta **53.3 kPa** proti konzervativně odečteným **55.0 kPa** z křivky ERSF při rychlosti 5 a zvoleném průtoku (B-123). Při přívodu 40 °C je smíšená zpátečka asi **37.1 °C**. Spád 5 K je návrhový na větvích; obtok mění spád zdroje. Ztráty zahrnují Darcyho výpočet vody přibližně 10 °C, 50 % potrubních odporů na tvarovky a 20 kPa na společné prvky a vyvážení, navíc 4.84 kPa ESBE VZD162. Reverso má v návodu odpor výměníku 5/8/11 kPa při 103/154/206 l/h v topení a 6,2/9,1/12,2 kPa při stejných průtocích v chlazení. Pro jeho nižší bilanční průtok se ponechává konzervativní rezerva 10 kPa na výměník a 10 kPa na ventil. Jde o bilanční průtoky při přesném spádu 5 K; výchozí seřízení otevřených ventilů a kontrolu letního průtoku obsahuje VYT-05. Konečné vyvážení respektuje skutečné armatury a délky.
Regulus PS50ZC, 51 l sériově na zpátečce prostorového okruhu; Caleffi519500 před bufferem zajistí průtok při zavřených místních ventilech. Dovolený rozsah je 7,2–22,9 l/min; projektový průtok je 22,0 l/min. Konzervativní požadavek tabulky pro chladnější klima je 5 l uvnitř + 29 l dodatečně, tedy 34 l i v obtokovém režimu. Nastavení obtoku přibližně 35 kPa je počáteční, potvrzuje se měřením všech provozních stavů. Větev výměníku TV buffer obchází, a proto musí samostatně splnit objem i průtok.
Známý objem pěti IVAR je **6,32 l**, Reverso BT400 má **0,52 l**. Kontrolní potrubí má **56.7 l**, hydrobox **5.1 l**, prostorová větev včetně všech šesti jednotek **119.6 l**. S horní návrhovou mezí 30 l spirály TV a 10l rezervou je kontrolní součet **159.6 l**, vestavěná topná expanze má **10 l**. Při předtlaku 1 bar a nejvyšším pracovním přetlaku 2,5 bar je přijímaný objem asi **4.29 l**. Kontrola s objemovou roztažností 2,3 % (10→70 °C) a 0,5l rezervou potřebuje **4.17 l**, tedy méně než dostupný přijímaný objem. Soustava se provede v této objemové a teplotní obálce; předtlak a plnicí tlak se nastaví při zprovoznění podle statické výšky.
51l buffer při rozdílu 5 K uchová **0.297 kWh**, asi 18 minut proti přebytku 1 kW nebo 6 minut proti 3 kW. Minimum A7/W35 je 2,4 kW; při menší okamžité potřebě se očekává cyklování. Četnost závisí na hysterezi, aktivním objemu a aktuální teplotě vody, nikoli jen na katalogovém minimu.

51l nádrž má s izolací průměr 480 mm, výšku 579 mm a hmotnost prázdná asi 38 kg, s vodou nejméně 89 kg. Ponechává se 51 l: samotná stále průtočná nádoba překračuje konzervativní požadavek 34 l pro zvolený model. Při 5K využitelném rozdílu teplot je energie 0,297 kWh, při ilustračním přebytku 2 kW asi 8,9 min. Větší 97l provedení by uchovalo asi 0,564 kWh, tedy 16,9 min; jde o ilustraci, nikoli počet startů. Větší nádrž má smysl při doložené potřebě omezit cyklování. Místo pro trubky, odvzdušnění a servis se přidává k rozměru tělesa.

## 5. Teplá voda a časová bilance

Čtyři osoby, 300 l/den vody smíchané na 40 °C, studená voda 10 °C. Energie odběru **10.46 kWh/den**, štítková ztráta zásobníku **1.58 kWh/den**, celkem **12.05 kWh/den** bez rozvodů; cirkulace se neuvažuje. Při 55 °C by 400 l ideálně poskytlo **600 l** smíchaných na 40 °C; skutečná využitelná dodávka závisí na stratifikaci a řízení.

| Venku / suterén [°C] | Ideální čas TV [h/den] | Zbývající čas vytápění [h/den] | Chybějící teplo prostoru [kWh/den] |
|---|---:|---:|---:|
| -15 / -15 | 2.11 | 21.89 | 0.00 |
| -15 / +5 | 2.11 | 21.89 | 0.00 |
| -15 / +0 | 2.11 | 21.89 | 0.00 |
| -5 / +5 | 1.70 | 22.30 | 0.00 |

Jde o ideální denní dostupnost: stálý výkon Mitsubishi podle tabulky, bez přepínacích ztrát a omezení přenosu výměníku; nulový deficit nepotvrzuje skutečné nabití. Při A−15/W55 je dostupné maximum 5,70 kW; bod A−15/W60 tabulka neuvádí. Voda 55 °C sama nezaručuje dokončení celého zásobníku na 55 °C. Návrh proto zahrnuje dolní elektrickou patronu a řídí nabíjení i hygienický cyklus podle VYT-05. Studený start 400 l z 10 na 55 °C vyžaduje **20.93 kWh**, nejde o běžný denní odběr.
Navržená 2,5kW patrona dodá denních 12,05 kWh asi za **4.82 h**. V návrhovém mrazu může ohřívat TV a ponechat kompresoru čas na vytápění. Vnitřní automatická záloha je pro přívod 3×25 A navržena s omezením na 3 kW z instalovaných 9 kW. Čidlo Mitsubishi PAC-TH011TK2-E (THW5B), externí přepínací ventil OUT4 a stykač patrony ovládaný OUT9 se koordinují s řízením jediné Dražice TJ6/4, 2,5 kW, v dolní přírubě Quantum ve výšce 320 mm; horní hrdlo 895 mm bude zaslepeno. Volba výkonové třídy zdroje sama neřeší nabíjecí charakteristiku zásobníku.

## 6. Odhad výkonu Reverso BT400 a nabíjení Quantum

### 6.1. Reverso BT400 při 40/35/25 °C

Zvolen je Reverso BT400 podle návodu MIU.REBATH.015.22: skříň 565 × 1100 × 122 mm, celková hloubka s držáky ručníků 156 mm, IPX4 pro koupelnové použití. Nástěnná montáž 200 mm nad hotovou podlahou, boční prostor nejméně 80 mm, nad jednotkou nejméně 200 mm. Přípojky G 3/4 vpravo při pohledu zepředu, kondenzát 16 mm, vodní objem 0,52 l.
Návod uvádí při vstupu 50 °C a vzduchu 20 °C výkony 720/1100/1450 W a vodní průtoky 103/154/206 l/h. Z nich vychází zpátečka přibližně 44 °C. Odhad pro 40/35/25 používá poměr LMTD voda–místnost k referenci s exponentem 1 až 1,3 jako citlivost. Panel 150 W se nepřičítá. Jde o přepočet dat zvoleného výrobku, nikoli analogii jiného přístroje; výkon v tomto pracovním bodě je odhadovaný.

| Rychlost reference | Odhad 40/35/25 [W] | Referenční vzduch [m³/h] |
|---|---:|---:|
| Nízká | 261–330 | 120 |
| Střední | 401–506 | 175 |
| Maximální standardní | 527–666 | 225 |

Při 25 °C odhad vychází 0,26–0,33 kW nízko, 0,40–0,51 kW středně a 0,53–0,67 kW na standardním maximu. Nízké otáčky proto nejsou návrhovým režimem pro nejchladnější dny. Koupelnová bilance zahrnuje 102 W na dohřev přestupního vzduchu a přestup do okolních 20°C prostor. Odhad výkonu není výrobní garancí při libovolném průtoku; výchozích 100 l/h z VYT-05 se ověří při vyvážení. Reverso má při 7/12 °C a 27 °C citelný výkon 0,45/0,60/0,89 kW; orientačně po LMTD přepočtu na 25 °C asi 0,40/0,53/0,79 kW. Latentní výkon se tímto přepočtem neurčuje. Hluk podle návodu je 19,1/26/34 dB(A) v 2 m pro nízkou/střední/standardní maximální rychlost.

### 6.2. Quantum Q7-400-WWM

Quantum potvrzuje 400 l a výměník 4,7 m². Produktový list výslovně připouští šroubovací TJ6/4 také v účelové přírubě se závitovým otvorem. Navrhuje se jediná patrona 2,5 kW v dolní kontrolní přírubě M, střed 320 mm nad základnou zásobníku. Dodávka obsahuje přírubu určenou výrobcem pro Q7-400-WWM, závit G6/4, těsnění a spojovací materiál, pro zvolenou délku tělesa 405±10 mm. Horní hrdlo N ve výšce 895 mm bude zaslepeno; druhá patrona se neosazuje. Jímky čidel jsou ve výškách 595 a 1135 mm.
Dodávka zásobníku a primární větve splní výkonové a hydraulické požadavky VYT-05: odpor spirály nejvýše 20 kPa při 1320 l/h, objem spirály nejvýše 30 l, aktivní objem při ohřevu TV nejméně 34 l a efektivní UA nejméně 0,5 kW/K v podmínkách níže uvedeného modelu. Jde o projektové požadavky na dodávku.
Výpočet používá úplně promíchaných 400 l a výměník s návrhovým UA = 0,5 / 1,0 / 1,5 kW/K, tedy U asi 106 / 213 / 319 W/(m²·K). Hodnota 0,5 kW/K je dolní návrhová mez; vyšší hodnoty slouží citlivostnímu porovnání. Model určuje návrhovou časovou bilanci, nikoli výrobní zkušební charakteristiku. Při zvoleném projektovém průtoku 1320 l/h je Cw asi 1.53 kW/K a G = Cw·[1−exp(−UA/Cw)]. Přenos Q = min(Pzdroje, G·[Tpřívod−Tzásobník]). Čas se integruje z 400·cp·dT/Q; nepřipočítává se podruhé štítková ztráta zahrnutá v denní energii.

| Návrhové UA [kW/K] | Výměník při 55 °C přívod / 45 °C zásobník [kW] | Při 55 / 50 °C [kW] |
|---:|---:|---:|
| 0.5 | 4.27 | 2.13 |
| 1.0 | 7.35 | 3.67 |
| 1.5 | 9.57 | 4.79 |

Výkony tabulky jsou schopnost výměníku v předpokládaném modelu; výkon kompresoru ji může dále omezit. Většinu nabíjení by měl omezovat zdroj, u konce může omezovat spirála. Při 55 °C přívodu a 55 °C v celém zásobníku je přenos nulový bez ohledu na plochu spirály.
Denních 12,05 kWh odpovídá v tomto pouze početním modelu ochlazení celých 400 l z 55 °C na **29.1 °C**. Není to předpověď skutečného rozvrstvení po sprchování. Za mírného počasí se zkouší přívod 60 °C a tabulkové maximum A7/W60 6,8 kW; za −15 °C přívod 55 °C / zdroj nejvýše 5,7 kW, dosažení 50 °C a následné dokončení elektrickou patronou.

| UA [kW/K] | Denní obnova na 55 °C, přívod 60 °C [h TČ] | Denní zimní obnova na 50 °C, přívod 55 °C [h TČ] | Studený start 10→55 °C, přívod 60 °C [h TČ] |
|---:|---:|---:|---:|
| 0.5 | 2.29 | 2.09 | 3.59 |
| 1.0 | 1.87 | 1.76 | 3.18 |
| 1.5 | 1.80 | 1.71 | 3.10 |

Zimní dokončení z 50 na 55 °C celého idealizovaného objemu představuje **2.33 kWh**, tedy asi **0.93 h** patronou 2,5 kW. Ta může běžet v době, kdy kompresor opět vytápí dům. Dolní osazení v přírubě M ve výšce 320 mm umožňuje ohřev větší části nádrže přirozeným prouděním; časy nadále vycházejí z idealizovaného promíchaného objemu. Při zprovoznění se funkční zkouškou nastaví čidla a řízení Mitsubishi a zaznamenají teploty ve spodní i horní části nádrže při hygienickém cyklu.
Přesné výsledky zkoušené citlivosti jsou v tabulce; v návrhovém mrazu následuje po dosažení 50 °C dokončení patronou. Nejde o garantované doby: stratifikace, čidla, modulace, přepínání, skutečný průtok a UA je mohou změnit. Provozní setpointy stanovuje VYT-05; při zprovoznění se odzkouší teploty, čidla a funkce hygienického cyklu.
Hydraulická kontrola VYT-05 používá horní projektovou mez odporu spirály 20 kPa, nikoli nižší odpor odhadovaný ze srovnávacích podkladů.

## 7. Koordinace profesí a požadavky na provedení

- Horní chodba: přijatý návrhový předpoklad přirozeného proudění od FCU přízemní chodby otevřeným schodištěm. Vnitřní WC je temperováno okolními vytápěnými prostory.

- Reverso BT400: rozměry, IPX4, vodní objem, odpor a výkony po rychlostech jsou doloženy návodem MIU.REBATH.015.22; model používá skutečný obal včetně držáků ručníků. IRC + V2AM, místní ruční sezónní volba a reléový požadavek dle VYT-05. Výkon koupelny při 40/35/25 °C je přepočten z vlastních referenčních dat.
- Gravitační kondenzát: 0.03 a 0.04 přes nejbližší stěnu do koupelny; 0.01 a 0.02 stropem do suterénu a suterénem do S.04; 0.05 místně u sprchy; 1.01 stropem do chodby 0.04 a dále do koupelny. Vanička hydroboxu v chodbě 0.04 se připojí do kanalizace v koupelně 0.05. Koordinovat výšky, spády (IVAR min. 3 %), nosné prvky v prostupech a ochranu proti zápachu. Čerpadla se v této koncepci nepředepisují. Parotěsné izolace studených částí včetně armatur; letní zátěže a místní citelné výkony jsou ve VYT-04.
- Hydrobox, zásobník TV i buffer jsou v chodbě 0.04. Hydrobox je na zahradní straně krátké zesílené SDK stěny délky 900 mm, čelem k zahradě; spodní / horní hrana je 1360 / 2160 mm nad podlahou. Nad skříní zbývá 465 mm. Zásobník TV je v metrové nice mezi touto stěnou a příčkou koupelny, u schodišťové stěny. Buffer Ø480 × 579 mm je zavěšen na opačné straně podpůrné stěny nad zásobníkem, vlevo zarovnaný s koncem stěny; spodní / horní hrana 1800 / 2379 mm, svislá mezera nad zásobníkem 100 mm. Nosný rám SDK stěny přenese zatížení obou zavěšených zařízení. Před hydroboxem se vyhradí servisní prostor nejméně 500 mm; kontrola výšek skříní nepotvrzuje celý servisní prostor. Zásobník používá spodní anodu v revizní přírubě; horní druhá anoda je volitelná a neosazuje se. Přístup ke spodní přírubě se zachová i s dolní topnou patronou. Pitná expanze se osadí na přístupný studený přívod.
- Elektro: potvrzeno 3×25 A. Venkovní jednotka 3~400 V, nejvýše 8 A/fázi, doporučené jištění 3×16 A. Hydrobox má samostatný třífázový přívod pro 9kW dohřev (13 A/fázi); SW2-3 ponechá jen 3kW banku BH1, asi 4,35 A/fázi. Patrona TV 2,5 kW zůstává samostatně 230 V, asi 10,9 A. Řídit proudové priority všech fází a zabránit nevhodným souběhům s vařením a dalšími spotřebiči. Rozdělení fází, přívody a ochrany stanoví část ELE včetně rezervy pro budoucích 3×32 A. Při provádění se doplní skutečné délky, kabelové výpočty a svorkové zapojení řízení; nastavení se sjednotí s ELE.
- Všechna uliční okna: Rw + Ctr ≥40 dB za celé okno včetně rámu, doložené pro objednané rozměry a způsob otevírání; běžné větrání mechanické při zavření. Pro pokoj 0.03 podmíněný odhad vzduchem přenášeného příspěvku TČ používá nově doložené výrobcem deklarované maximum normálního provozu 60 dB(A) a samostatně předpokládaný účinný rozdíl venek–vnitř 25–30 dB; nejde o odpočet Rw + Ctr ani paušální montážní ztrátu. Viz kap. 4.3.2 hlavní zprávy. Konečné dimenze a měření průtoku ve všech režimech zůstávají podle technické zprávy; měření při zprovoznění není dopředu provedenou zkouškou.

Funkční hydrauliku, výchozí seřízení, řízení TV, proudové priority a výkonové zadání oken/stínění stanovuje VYT-05. Roční potřeba tepla a elektřiny naváže na PENB po jeho zpracování.
