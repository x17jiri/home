# D.1.2.1-VYT-03. Technické ověření vytápění a přípravy TV

**RD Lažánky – aktualizace 29. 11. 2026**

## 1. Zvolená soustava a výsledek

LG HU071MR.U44 + HN091MR.NK5, šest paralelních FCU: 4× IVAR.SL DC600 (pokoje 0.01–0.03 a chodba 0.04), 1× IVAR.SL DC1000 (obývací pokoj 1.01) a 1× Thermann Pro THE-BT400 (koupelna 0.05). Zásobník TV QUANTUM Q7-400-WWM, 400 l pro čtyři osoby.
Návrh vytápění: +20 °C ve všech vytápěných prostorech, venku −15 °C, voda 40/35 °C. Nevytápěný suterén se zkouší při +5 °C a samostatně při 0 a −15 °C. Hodnota +5 °C není výsledkem výpočtu teploty suterénu. Nejnižší otáčky nejsou požadavkem pro obývací pokoj v návrhovém mrazu. Kamna nejsou započtena jako automatický zdroj.
Při suterénu +5 °C je ztráta **4.40 kW** a LG při A−15/W40 poskytuje **5,83 kW**, rezerva **1.43 kW**. Pro ustálené prostorové vytápění v uvedených podmínkách je investorem zvolen 7kW model. Vestavěný 6kW dohřev se pro přívod 3×25 A navrhuje omezit na 3 kW; pro společné prostory je přijata níže uvedená koncepce předání tepla do místností bez těles. Přesný čas nabíjení TV závisí na skutečném provedení. Jde o předběžné technické ověření, nikoli normový výpočet ČSN EN 12831-1.

## 2. Ztráty a zdroj

Použita je aktuální geometrie VYT-02 a návrhová citlivost vodivostí: minerální vata +7 %, EPS +3 %, XPS beze změny. Nadále se vynechává kladný odpor zdiva a dalších pevných vrstev; nezapočítávají se slunce, osoby ani kamna. Větrání 240 m³/h, účinnost 77 %, dodatečná infiltrace 0,10 h⁻¹ a přirážka tepelných mostů ΔU 0,05 W/(m²·K). Vlastní ztráty suterénu se k jeho podlaze nepřičítají podruhé.

| Venku / suterén [°C] | 1.NP [kW] | 2.NP [kW] | Celkem [kW] | LG W40 [kW] | Rezerva [kW] |
|---|---:|---:|---:|---:|---:|
| -15 / -15 | 2.75 | 2.05 | 4.80 | 5.83 | 1.03 |
| -15 / +5 | 2.36 | 2.05 | 4.40 | 5.83 | 1.43 |
| -15 / +0 | 2.45 | 2.05 | 4.50 | 5.83 | 1.33 |
| -5 / +5 | 1.77 | 1.46 | 3.23 | 7.00 | 3.77 |

Výkony LG jsou maxima včetně odmrazování, nikoli tichý režim. Při hypotetickém suterénu −15 °C zbývá asi 1,03 kW; nejde o zaručenou horní mez skutečné ztráty. Změna infiltrace na 0,20 h⁻¹, účinnosti větrání nebo tepelných mostů může rezervu vyčerpat. Přesný návrhový stav se koordinuje se stavební částí a energetickým hodnocením.

### Orientační bod bivalence pro prostorové vytápění

| Přívod [°C] | Suterén [°C] | Venkovní bod [°C] |
|---:|---:|---:|
| 40 | -15 | -19.5 |
| 40 | +5 | -21.2 |

Toto není teplota zákazu elektrodohřevu. Nabíjení TV přerušuje vytápění, teploty a výkony jsou přibližné a dohřev musí zůstat dostupný i nad tímto bodem.

## 3. Jednotky při 40/35/20 °C

Odhad používá poměr LMTD vůči referenci 45/40/20 °C, přibližně 0,776. Jde o první přiblížení, nikoli garantovaný výrobkový výběr. SL600 má referenční výkon 1,20 kW na nízké rychlosti, SL1000 2,82 kW na střední rychlosti podle certifikovaných referenčních INNOVA AirLeaf; shodu skutečné dodávky IVAR a pracovní průtok potvrdit. Z toho vychází přibližně 0,931 kW pro SL600 nízko a 2,187 kW pro SL1000 středně.

| Místnost / jednotka | Vlastní ztráta [W] | Připsané společné prostory [W] | Bilanční potřeba [W] | Odhad maxima 40/35 [W] | Voda při 5 K [l/h] |
|---|---:|---:|---:|---:|---:|
| 0.01, SL 600 DC | 552 | 0 | 552 | 2342 | 95 |
| 0.02, SL 600 DC | 552 | 0 | 552 | 2342 | 95 |
| 0.03, SL 600 DC | 601 | 0 | 601 | 2342 | 103 |
| 0.04, SL 600 DC | 501 | 275 | 776 | 2342 | 133 |
| 0.05, Thermann THE-BT400 | 151 | 0 | 151 | 823–938 (analogie) | 26 |
| 1.01, SL 1000 DC | 1755 | 19 | 1774 | 3351 | 305 |

Chodba 0.04 má vlastní SL600 pod schody. Její FCU podle zvoleného návrhového předpokladu vytápí také horní chodbu přirozeným prouděním otevřeným schodištěm; její ztráta se proto přičítá přízemní chodbě. Vnitřní WC 1.02 je temperováno z okolních vytápěných místností a jeho malá ztráta je bilančně připsána obývacímu pokoji. Nejde o samostatný výpočet přirozeného proudění; jde o přijatou koncepci návrhu.
Thermann publikuje 1,45 kW při vstupní vodě 50 °C / místnosti 20 °C bez údaje zpátečky a výkonu jednotlivých rychlostí. Samotný neúplný bod neurčuje výkon při 40/35 °C; analogový odhad je v kapitole 6. Elektrický čelní panel 150 W se do vodního výkonu nezapočítává. Ověřit kompatibilní ventil, termostat a centrální sezónní přepínání; IVAR regulace se na Thermann nepřenáší.
SL600 má katalogový akustický tlak nízko/středně 26/34 dB(A), SL1000 28/38 dB(A) v 1 m. Nejde o hluk u postele nebo sedačky. V nejchladnějších dnech jsou u SL1000 přípustné vyšší otáčky nebo dobrovolná kamna; kompresorová bilance kamna nezapočítává. V běžném počasí ekvitermní regulace snižuje teplotu přívodu, při zprovoznění se respektuje blokace ventilátoru při nedostatečně teplé vodě.

## 4. Hydraulika a objem

Šest větví: pět IVAR s ventilovou sadou IVAR.139 V20139 a ECA644II; jedna samostatně koordinovaná Thermann. Vestavěné čerpadlo LG, společná potrubí 32×3 mm, větve SL600 20×2 mm a SL1000 26×3 mm. Větev Thermann předběžně 20×2 mm, potvrdit výrobcem. Kontrolní délky jsou 20 m společných a 30 m každé větve, vždy součet přívodu a zpátečky; nejde o zaměřené trasy ani délku schématických šipek.

| Větev | Průtok [l/h] | Cesta [kPa] | Poznámka |
|---|---:|---:|---|
| 0.01 | 95 | 28.3 | Odhad z tlakové charakteristiky IVAR a Kvs 3,6 |
| 0.02 | 95 | 28.3 | Odhad z tlakové charakteristiky IVAR a Kvs 3,6 |
| 0.03 | 103 | 28.5 | Odhad z tlakové charakteristiky IVAR a Kvs 3,6 |
| 0.04 | 133 | 29.4 | Odhad z tlakové charakteristiky IVAR a Kvs 3,6 |
| 0.05 | 26 | 46.9 | 10 kPa výměník + 10 kPa ventil pouze rezervováno, neověřeno |
| 1.01 | 305 | 34.4 | Odhad z tlakové charakteristiky IVAR a Kvs 3,6 |

Součet větví **758 l/h**, zdroj **1206 l/h**; obtok přibližně **448 l/h**. Nejvyšší kontrolní cesta **46.9 kPa** proti katalogově dostupným **68.7 kPa**. Při přívodu 40 °C je smíšená zpátečka asi **36.9 °C**. Spád 5 K je návrhový na větvích; obtok mění spád zdroje. Ztráty zahrnují Darcyho výpočet vody přibližně 10 °C, 50 % potrubních odporů na tvarovky a 20 kPa na společné prvky a vyvážení. Přesné trasy, armatury a charakteristiku Thermann doplnit před realizací.
Regulus PS50ZC, 51 l sériově na zpátečce prostorového okruhu; Caleffi519500 před bufferem zajistí průtok při zavřených místních ventilech. Minimum LG 20 l a 15 l/min musí být dostupné i při uzavření jednotek. Nastavení obtoku přibližně 20 kPa je počáteční, potvrzuje se měřením všech provozních stavů. Větev výměníku TV buffer obchází, a proto musí samostatně splnit objem i průtok.
Známý objem pěti IVAR je **6,32 l** plus zatím neznámý Thermann. Kontrolní potrubí má **50.2 l**, prostorová větev bez objemu Thermann **107.5 l**. Se srovnávacím 25l výměníkem TV a 10l rezervou je součet **142.5 l + Thermann**, pod referencí LG 230 l pro 8l expanzi za stanovených tlaků a výšek. Objem/odpor Quantum nejsou potvrzeny: 25 l a kvadraticky přepočtené ztráty asi 8,6–13,4 kPa pocházejí ze srovnávacího Hu.Ray, nikoli potvrzené dodávky. Konečné součty a nastavení se ověří.
51l buffer při rozdílu 5 K uchová **0.297 kWh**, asi 18 minut proti přebytku 1 kW nebo 6 minut proti 3 kW. Bez minima modulace LG nelze stanovit počty startů.

51l nádrž má s izolací průměr 480 mm, výšku 579 mm a hmotnost prázdná asi 38 kg, s vodou nejméně 89 kg. Ponechává se 51 l: samotná stále průtočná nádoba překračuje minimum LG 20 l; větší objem není nutný pouze kvůli změně zdroje z 5 na 7 kW. Při 5K využitelném rozdílu teplot je energie 0,297 kWh, při ilustračním přebytku 2 kW asi 8,9 min. Větší 97l provedení by uchovalo asi 0,564 kWh, tedy 16,9 min; jde o ilustraci, nikoli počet startů. Větší nádrž má smysl při doložené potřebě omezit cyklování. Místo pro trubky, odvzdušnění a servis se přidává k rozměru tělesa.

## 5. Teplá voda a časová bilance

Čtyři osoby, 300 l/den vody smíchané na 40 °C, studená voda 10 °C. Energie odběru **10.46 kWh/den**, štítková ztráta zásobníku **1.58 kWh/den**, celkem **12.05 kWh/den** bez rozvodů; cirkulace se neuvažuje. Při 55 °C by 400 l ideálně poskytlo **600 l** smíchaných na 40 °C; skutečná využitelná dodávka závisí na stratifikaci a řízení.

| Venku / suterén [°C] | Ideální čas TV [h/den] | Zbývající čas vytápění [h/den] | Chybějící teplo prostoru [kWh/den] |
|---|---:|---:|---:|
| -15 / -15 | 2.26 | 21.74 | 0.00 |
| -15 / +5 | 2.26 | 21.74 | 0.00 |
| -15 / +0 | 2.26 | 21.74 | 0.00 |
| -5 / +5 | 1.72 | 22.28 | 0.00 |

Jde o ideální denní dostupnost: stálý výkon LG podle tabulky, bez přepínacích ztrát a omezení přenosu výměníku; nulový deficit nepotvrzuje skutečné nabití. Při A−15/W55 je dostupné maximum 5,32 kW, ale voda 55 °C sama nezaručuje dokončení celého zásobníku na 55 °C. UA výměníku, čidlo, skutečnou nabíjecí křivku a hygienický režim potvrdí dodavatel a zprovoznění. Studený start 400 l z 10 na 55 °C vyžaduje **20.93 kWh**, nejde o běžný denní odběr.
Navržená 2,5kW patrona dodá denních 12,05 kWh asi za **4.82 h**. V návrhovém mrazu může ohřívat TV a ponechat kompresoru čas na vytápění. Vnitřní automatická záloha je pro přívod 3×25 A navržena s omezením na 3 kW z instalovaných 6 kW. Příslušenství LG PHLTA/PHRSTA0 a OSHA-3V se koordinuje s řízením Dražice TJ6/4, 2,5 kW. Mechanická zástavba délky 405±10 mm v Quantum se pro návrh předpokládá vyhovující. Zvětšení na 7kW model je zvoleno investorem; samo neřeší nabíjecí charakteristiku zásobníku.

## 6. Odhad výkonu Thermann a nabíjení Quantum

### 6.1. Thermann Pro THE-BT400 při 40/35/20 °C

Thermann udává vodní výkon 1,45 kW při vstupu 50 °C a místnosti 20 °C, průtok vzduchu 120–225 m³/h a samostatný elektrický panel 150 W. Výrobce nezveřejňuje návrat vody ani výkon po rychlostech. Thermics Zefiro Bath400 má shodné publikované body 1,45 kW topení, 1,20 kW chlazení, průtok 120/175/225 m³/h a hluk 19,1/26/34 dB(A), ale rozdíly v hmotnosti a příslušenství neumožňují prohlásit totožnost dodávky.
Zefiro uvádí při vstupu 50 °C výkony 720/1100/1450 W a vodní průtoky 103/154/206 l/h. Z nich vychází zpátečka přibližně 44 °C. Odhad pro 40/35/20 používá poměr LMTD voda–místnost k referenci s exponentem 1 až 1,3 jako citlivost. Panel 150 W se nepřičítá. Jde o analogový odhad, nikoli potvrzený výběr Thermann.

| Rychlost reference | Odhad 40/35/20 [W] | Referenční vzduch [m³/h] |
|---|---:|---:|
| Nízká | 408–466 | 120 |
| Střední | 626–713 | 175 |
| Maximální standardní | 823–938 | 225 |

Odhad nízké rychlosti přibližně 0,4–0,5 kW převyšuje předběžnou ztrátu koupelny asi 0,15 kW při suterénu +5 °C a 0,19 kW při suterénu −15 °C. Početně tedy vypadá vhodně; skutečný nízkoteplotní režim, ventil, čidla a nastavení Thermann je třeba potvrdit. Odhad nízkého výkonu předpokládá odpovídající průtok vody, asi 70–80 l/h při spádu 5 K; bilančních 26 l/h pro místní ztrátu není potvrzeným nastavením plného referenčního výkonu. Zefiro má při 7/12 °C a 27 °C citelný výkon 0,45/0,60/0,89 kW; orientačně po LMTD přepočtu na 25 °C asi 0,40/0,53/0,79 kW. Tato čísla nejsou potvrzením latence ani výkonu skutečného Thermann při 25 °C.

### 6.2. Quantum Q7-400-WWM

Quantum potvrzuje 400 l a výměník 4,7 m². Produktový list výslovně připouští šroubovací TJ6/4; hrdlo N je 6/4 palce ve výšce 895 mm, jímky čidel ve výškách 595 a 1135 mm. Pro návrh se předpokládá vyhovující mechanická zástavba 2,5kW patrony délky 405±10 mm včetně vůle vůči spirále. Návod ani produktový list nedává křivku nabíjení nebo UA.
Srovnávací Hu.Ray Q7 400 WWM má stejné hlavní rozměry a plochu, uvádí 25 l ve spirále a 42 kW při průtocích/teplotách 50/30–45/10 °C. Jde o průtočnou zkoušku, nikoli výkon do celého zásobníku o teplotě 45 °C. Z tohoto bodu se nesmí přímo slíbit 42 kW při nabíjení. Další list stejného označení uvádí 130 kW při 80/60–45/10 °C. Oba jsou podpůrné analogie, nikoli potvrzení Quantum.
Pro odhad se používá úplně promíchaných 400 l a výměník s předpokládaným UA = 0,5 / 1,0 / 1,5 kW/K, tedy U asi 106 / 213 / 319 W/(m²·K). Tyto hodnoty jsou zvolená citlivost, nejsou odvozeným ani garantovaným parametrem. Při návrhovém průtoku LG 1206 l/h je Cw asi 1,40 kW/K a G = Cw·[1−exp(−UA/Cw)]. Přenos Q = min(Pzdroje, G·[Tpřívod−Tzásobník]). Čas se integruje z 400·cp·dT/Q; nepřipočítává se podruhé štítková ztráta zahrnutá v denní energii.

| Předpokládané UA [kW/K] | Výměník při 55 °C přívod / 45 °C zásobník [kW] | Při 55 / 50 °C [kW] |
|---:|---:|---:|
| 0.5 | 4.21 | 2.10 |
| 1.0 | 7.15 | 3.58 |
| 1.5 | 9.21 | 4.61 |

Výkony tabulky jsou schopnost výměníku v předpokládaném modelu; výkon kompresoru ji může dále omezit. Většinu nabíjení by měl omezovat zdroj, u konce může omezovat spirála. Při 55 °C přívodu a 55 °C v celém zásobníku je přenos nulový bez ohledu na plochu spirály.
Denních 12,05 kWh odpovídá v tomto pouze početním modelu ochlazení celých 400 l z 55 °C na **29.1 °C**. Není to předpověď skutečného rozvrstvení po sprchování. Za mírného počasí se zkouší přívod 60 °C a výkon zdroje 7 kW; za −15 °C přívod 55 °C / zdroj nejvýše 5,32 kW, dosažení 50 °C a následné dokončení elektrickou patronou.

| UA [kW/K] | Denní obnova na 55 °C, přívod 60 °C [h TČ] | Denní zimní obnova na 50 °C, přívod 55 °C [h TČ] | Studený start 10→55 °C, přívod 60 °C [h TČ] |
|---:|---:|---:|---:|
| 0.5 | 2.28 | 2.19 | 3.55 |
| 1.0 | 1.84 | 1.87 | 3.11 |
| 1.5 | 1.76 | 1.83 | 3.03 |

Zimní dokončení z 50 na 55 °C celého idealizovaného objemu představuje **2.33 kWh**, tedy asi **0.93 h** patronou 2,5 kW. Ta může běžet v době, kdy kompresor opět vytápí dům. Reálná patrona ve výšce 895 mm ohřívá zejména horní část; nelze tím slíbit homogenních 55 °C v celých 400 l nebo hygienické prohřátí spodní části. Volba čidla, využitelný objem, nastavení LG a hygienický režim se ověří samostatně.
Uvedený odhad znamená řádově 1,8–2,3 h kompresoru pro denní obnovu za mírného počasí, v návrhovém mrazu asi 1,8–2,2 h do 50 °C a následně pomoc patrony. Nejde o garantované doby: stratifikace, čidla, modulace, přepínání, skutečný průtok a UA je mohou změnit. Setpointy jsou zkoušený scénář, nikoli nastavení již dodaného zařízení.
Srovnávací tlakové podklady dávají po kvadratickém přepočtu na 1,206 m³/h asi 8,6–13,4 kPa spirály. Potrubí a armatury se přičítají; tato rozpětí nenahrazují ověření minimálního průtoku a objemu skutečné TV větve.

[Thermann – údaje BT400](https://www.thermannpro.cz/sortiment/fancoily/koupelnove-fancoily/), [Thermics – Zefiro Bath, str. 15–16](https://www.thermics-energie.it/images/pdf/depliant-prodotti/Zefiro.pdf?=1677684835).
[Quantum – produktový list](https://quantumas.cz/files/2024/06/quantum_produktove-listy_q7-wwm-2.pdf), [Quantum – návod](https://quantumas.cz/files/2024/06/quantum_manualy_q7-wwm-1.pdf), [Hu.Ray – srovnávací Q7 WWM](https://huray.hu/hu/termek/hmv-tarolo-hoszivattyukhoz-300-500-liter).

## 7. Koordinace a zbývající ověření

- Horní chodba: přijatý návrhový předpoklad přirozeného proudění od FCU přízemní chodby otevřeným schodištěm. Vnitřní WC je temperováno okolními vytápěnými prostory. - TODO – výrobková koordinace a regulace: Thermann ventil/řízení, rozměry, vodní objem a odpor; výkon 40/35/20 je zatím přijatým analogovým odhadem. Stávající koupelnový půdorysný obrys je do ověření rozměrů schematický.
- Gravitační kondenzát: 0.03 a 0.04 přes nejbližší stěnu do koupelny; 0.01 a 0.02 stropem do suterénu a suterénem do S.04; 0.05 místně u sprchy; 1.01 stropem do chodby 0.04 a dále do koupelny. Vanička hydroboxu místně v koupelně. Koordinovat výšky, spády (IVAR min. 3 %), nosné prvky v prostupech a ochranu proti zápachu. Čerpadla se v této koncepci nepředepisují. Parotěsné izolace studených částí včetně armatur; letní zátěže a místní citelné výkony jsou ve VYT-04.
- Hydrobox má nahoře 475 mm proti požadovaným 250 mm a vedle zásobníku 220 mm proti požadovaným 200 mm. Buffer 51 l je osazen za stěnou pod horním ramenem schodiště, 200 mm nad podlahou. Umístění pitné expanze zbývá koordinovat.
- Elektro: potvrzeno 3×25 A. Plný 6kW jednofázový dohřev by při 230 V odebíral 26,1 A; navrhuje se výrobcem podporované omezení na 3 kW (13,0 A). L1 venkovní jednotka, L2 dohřev, L3 patrona TV 2,5 kW (10,9 A), s kontrolou zatížení jednotlivých fází a prioritním omezením pomocných ohřevů. Kontrolní souběh A−15/W40 klesá na 8,7 kW před ostatními spotřebiči. Nenahrazuje celodomovní bilanci; konečné kabely, jištění, chrániče a reléové svorkové schéma zůstávají k návrhu ELE.
- Všechna uliční okna: Rw + Ctr ≥40 dB za celé okno včetně rámu, doložené pro objednané rozměry a způsob otevírání; běžné větrání mechanické při zavření. Pro pokoj 0.03 podmíněný odhad vzduchem přenášeného příspěvku TČ je 17–22 dB(A) v interiéru při samostatně předpokládaném účinném rozdílu venek–vnitř 25–30 dB; nejde o odpočet Rw + Ctr ani paušální montážní ztrátu. Viz kap. 4.3.2 hlavní zprávy. Konečné dimenze a měření průtoku ve všech režimech zůstávají podle technické zprávy; měření při zprovoznění není dopředu provedenou zkouškou.

TODO: roční potřeba tepla a elektřiny se převezme z PENB po jeho zpracování.

## Podklady

- [lg_capacity](https://www.lg.com/content/dam/channel/wcms/hu/business/download/airsolution/2021_THERMA_V_%28AWHP%29_R32_Split_R410A_Split_leaflet_0302_FIN_20211102_223018918_.pdf)
- [lg_engineering](https://cms.intermetal.bg/storage/uploads/2022/07/20/62d7c8195b938PDB-R32-heatpump-KR_ThermaV_SplitR32_50Hz_HP_EU_MFL66101114_5BPU0-03DNov.2021_compressed.pdf)
- [lg_installation](https://www.lgklimaat.nl/media/reofgoez/installatie-handleiding-hn091mrnk5.pdf)
- [ivar](https://www.ivarcs.cz/storage/Folder_File/82001-84000/360054f7-d649-40dc-bfc5-9bfc64f13a35_file_cstl-ivar-sl-fancoil.pdf)
- [ivar_controls](https://www.ivarcs.cz/storage/Folder_File/78001-80000/fc078428-b5f0-420e-8603-603d0b21f574_file_csnavod-instalace-regulace-fancoily-ivar-749-649-644-647-b3v-08-2024.pdf)
- [reference_sl600](https://www.eurovent-certification.com/en/catalog/program/certificate/participant/model/show/200275034)
- [tank](https://quantumas.cz/files/2024/06/quantum_produktove-listy_q7-wwm-2.pdf)
- [reference_sl1000](https://www.eurovent-certification.com/en/catalog/program/certificate/participant/model/show/200275046)
- [thermann](https://www.thermannpro.cz/sortiment/fancoily/koupelnove-fancoily/)
