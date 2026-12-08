# D.1.2.1-ELE-01. Technická zpráva

| Údaj | Hodnota |
|---|---|
| Stavba | Novostavba rodinného domu na pozemcích parc. č. 105 a 106/1, k. ú. Lažánky u Blanska |
| Objekt | SO 01 Rodinný dům |
| Obsah | D.1.2.1-ELE-01 – Elektroinstalace, technická zpráva |
| Stupeň PD | DSP (Dokumentace pro povolení stavby) |
| Investor | Jiří a Zuzana Bobkovi, Na Kovárně 702/5, 644 00 Brno |

## 1. Úvodní údaje

Projekt řeší silnoproudé rozvody, přípravu tras pro slaboproud, ochranu před bleskem a uzemnění novostavby rodinného domu v Lažánkách. Jednobytový dům má jedno podzemní a dvě nadzemní podlaží. Bude postaven v místě původního domu po jeho odstranění.

Projekt je vypracován jako dokumentace pro povolení stavby. Přívod do RD bude veden kabelem uloženým v zemi ze stávajícího elektroměrného pilíře na hranici pozemku.

### Projektové podklady

- Stavební dispozice a výkresy domu.
- Požadavky investora.
- Návrh vytápění, chlazení, přípravy teplé vody a řízeného větrání.

### Rozsah projektovaného zařízení

- Rozvody osvětlení, zásuvek a samostatné spotřebičové obvody.
- Napájení tepelného čerpadla, dohřevu hydroboxu, patrony TV, FCU a větrací jednotky.
- Rozvaděč RD, ochranné pospojování a ochrana před přepětím.
- Základový zemnič a vnější ochrana před bleskem.
- Trubkování pro slaboproud (TV, datové rozvody).

Součástí této části dokumentace jsou půdorysy elektroinstalace D.1.2.2-ELE-01 až ELE-03, jednopólové schéma rozvaděče D.1.2.2-ELE-04 a výkres ochrany před bleskem D.1.2.2-ELE-05. Podrobné montážní a řídicí zapojení se dopracuje při přípravě provádění podle funkčního zadání této zprávy a části VYT.

## 2. Základní technické údaje

Napájení: 3~ 50 Hz, 230/400 V; přívod v síti TN-C, za rozdělením PEN rozvody TN-S (celkové uspořádání TN-C-S).

Základní ochrana: izolace živých částí, přepážky a kryty.

Ochrana při poruše: automatické odpojení od zdroje a ochranné pospojování. Doplňková ochrana: proudové chrániče podle druhu obvodu a požadavků příslušných prostorů.

### 2.1. Bilance elektrických zatížení

Hlavní jistič je **3×25 A**, odpovídající přibližně **17,32 kVA** při rovnoměrném zatížení. Rozhodující je proud jednotlivých fází. Tepelný výkon TČ 8 kW se nezaměňuje za elektrický příkon.

| Spotřebič / skupina | Bilanční zatížení | Rozdělení fází a podklad |
|---|---:|---|
| Mitsubishi PUZ-SWM80YAA | ≤5,54 kVA | L1–L3; maximálně 8 A na fázi podle výrobce |
| ERSF-YM9E, povolený záložní ohřívač BH1 | 3,00 kW | L1–L3; asi 4,33 A na fázi, BH2 6 kW zablokována |
| Dolní patrona zásobníku QUANTUM | 2,50 kW | L3; 10,87 A, přes stykač |
| Šest FCU | 0,30 kVA | L1; návrhová rezerva včetně elektrického panelu koupelnové jednotky |
| HERU 100 T EC-y2, elektrický dohřev vypnut | 0,37 kVA | L1; ventilátory do 1,6 A, příslušenství zahrnuto v ostatní rezervě |
| Dmychadlo ČOV | 0,10 kVA | L2; samostatný obvod, referenční příkon 40 W |
| Sporák – varná deska a trouba | 10,50 kW | Jeden společný třífázový přívod; bilančně deska 2×3,5 kW na L1/L2 a trouba 3,5 kW na L3, po 15,22 A. Konečné rozložení podle výrobce. |
| Myčka | 2,30 kW | Návrhová rezerva; L2, 10 A |
| Pračka | 2,30 kW | Návrhová rezerva; L3, 10 A |
| Lednice s mrazákem | 0,30 kVA | Návrhová rezerva; L3 |
| Osvětlení | 0,30 kVA | Tři obvody podle podlaží; bilanční rezerva po 0,10 kVA na L1, L2 a L3 |
| Obecné kuchyňské zásuvky | 2,30 kVA | L1; návrhová rezerva 10 A, mimo samostatné spotřebičové obvody |
| Ostatní zásuvky, žaluzie a příslušenství VZT | 1,70 kVA | Zbývající rezerva rozdělená mezi fáze; zahrnuje zahradu a garáž |
| **Nesoudobý součet návrhových zatížení** | **31,51 kVA** | Pro navržené provozní nastavení a uvedené rezervy |

U dosud nevybraných domácích spotřebičů jsou uvedeny návrhové rezervy. U TČ se pro dimenzování ponechává maximální proud výrobce 8 A na fázi; skutečný odběr závisí na požadovaném výkonu. Údaj hydroboxu 3 kW představuje povolený záložní ohřívač BH1, nikoli trvalý provozní odběr.

### 2.2. Rozdělení zatížení a řízení priorit

Ponechává se hlavní jistič **3×25 A**. Rozdělení velkých spotřebičů mezi fáze je uvedeno v tabulce a schématu rozvaděče. Automatické proudové řízení přednostně odkládá patronu TV a následně tepelný zdroj podle kapitoly „Technická zařízení budovy“. Větrání zůstává v provozu bez elektrického dohřevu. Domácí spotřebiče se tímto řízením neodpojují.

### 2.3. Jištění a kabelové vývody rozvaděče

Před elektroměrem je hlavní jistič B25/3P (3×25 A). Rozvaděč RD má hlavní vypínač QM01 63 A/3P a přívod CYKY-J 4×16 mm²; PEN se rozdělí před proudovými chrániči. Světelné obvody mají jištění B10 a kabel CYKY-J 3×1,5 mm², běžné zásuvkové obvody B16 a CYKY-J 3×2,5 mm². Pro dlouhý společný zásuvkový rozvod suterénu je navržen průřez 3×4 mm². Konkrétní vývody, fáze a ochrany stanoví jednopólové schéma D.1.2.2-ELE-04.

Každý koncový obvod má vlastní ochranu 30 mA. Použijí se jističochrániče typu A; pro FCU, HERU a pračku typu F. Venkovní TČ má samostatný jistič C16/3P a chránič FI22 40 A/4P, typ B, 30 mA. Před tento vývod se nevkládá společný chránič typu A/AC. N každého vývodu prochází vlastním chráničem a za chrániči se nespojuje s jinými N ani s PE; PE se nespíná. Jističe a jističochrániče mají vypínací schopnost nejméně 10 kA. Při provádění se ověří uložení a skutečné délky kabelů, úbytky napětí, zkratové a vypínací podmínky; rozvaděč bude mít nejméně 25 % prostorové rezervy.

Přívod z RE: CYKY-J 4×16 mm².

Vývod HDO: CYKY-O 3×1,5 mm² do RD.

Předpokládané jištění v přípojkové skříni před RE: pojistky PHN 00 3×50 A.

Jištění před elektroměrem: B25/3P (3×25 A).

Pro přívod z RE se uvažuje délka nejvýše 50 m a návrhový úbytek napětí nejvýše 2 %. Skutečná délka a celkový úbytek včetně koncových obvodů se ověří při provádění.

Ochrana proti přepětí: kombinovaný svodič T1+T2 SALTEK FLP-12,5 V/3 S (F001), v rozvaděči RD před rozdělením PEN, zapojení 3+0.

Návrhové hodnoty osvětlení jsou uvedeny níže; rozmístění a volba svítidel navazují na dispozici a užívání místností.

Počty světelných a zásuvkových vývodů dle ČSN 33 2130 ed. 4

Rozdělení PEN vodiče: v rozvaděči RD na přípojnici PE a samostatnou přípojnici N, před proudovými chrániči.

Hlavní uzemňovací přípojnice HEP: v přístupné skříni pod rozvaděčem RD v chodbě 0.04, s připojením na vývod základového zemniče u stěny mezi S.03 a S.04.

Zemnič: základový pásek FeZn 30×4 mm podle výkresu základů; předpokládané množství 80 m, požadovaný Rz ≤ 5 Ω.

Značení vodičů a svorek: podle ČSN EN IEC 60445 ed. 6 včetně platných změn.

### 2.3.1. Příprava na případné zvýšení hlavního jističe na 3×32 A

Výchozí osazení je **B25/3P (3×25 A)**. Přívod a rozvaděče se již při realizaci připraví na případné budoucí **B32/3P (3×32 A)**, přibližně **22,17 kVA**, bez výměny nově navrženého přívodu RE–RD a hlavních proudových cest rozvaděče RD.

Přívod CYKY-J 4×16 mm² se ověří pro 32 A po započtení skutečného uložení a korekčních součinitelů, úbytku napětí a vypínacích podmínek. Návrhový limit úbytku přívodu 2 % se vztahuje i na tuto rezervní variantu. Rozvaděč RD se dodá jako ověřená sestava se jmenovitým proudem InA nejméně 40 A; hlavní přípojnice a rozvodné bloky budou dimenzovány nejméně na 63 A. Vnitřní propoje a svorky se ověří podle oteplení a podmínek sestavy pro vstupní jištění 32 A. Hlavní vypínač QM01 63 A/3P a chránič FI22 40 A/4P lze ponechat; ochrany koncových obvodů B10/B16/C16 se kvůli této změně nezvyšují. Svodič F001 se ponechá při zachování jeho předepsaného předjištění.

Při současné realizaci se zkoordinuje také proudová zatížitelnost stávajícího přívodu před RE, propojů elektroměrového rozvaděče, svorek, vypínače a měřicího uspořádání pro 32 A. Předpokládané pojistky 3×50 A v HDS se nezvyšují automaticky; jejich návaznost na B32 a zkratové poměry se ověří podle podmínek distributora. Koncepce rezervy neznamená již schválené navýšení rezervovaného příkonu. Vlastní přechod na 3×32 A se provede po odsouhlasení distributorem a změně smlouvy o připojení, s předepsaným ověřením změny a úpravou označení a dokumentace.

Proudové priority budou nastavitelné pro obě hodnoty hlavního jističe. Do skutečného přechodu zůstávají platné meze pro 3×25 A z kapitoly 5 a části VYT. Po přechodu na 3×32 A lze při zachování navržených příkonů použít:

| Nastavení proudových priorit | 3×25 A – výchozí | 3×32 A – po schválené změně |
|---|---:|---:|
| Odložení patrony TV po 1 s na kterékoli fázi | >23 A | >30 A |
| Odstavení tepelného zdroje, trvá-li přetížení po odložení patrony další 2 s | >24 A | >31 A |
| Mez pro návrat včetně rezervy odpojeného spotřebiče, stabilní 120 s | ≤21 A | ≤28 A |

Minimální odstavení zdroje 10 minut, rezerva 12,35 A na každé fázi pro kompresor a BH1 a rezerva 10,9 A na L3 pro patronu TV se nemění. Měření 0–50 A vyhovuje oběma nastavením. Omezení BH1 na 3 kW a vypnutí BH2 i elektrického dohřevu HERU se zachovávají; jejich případná změna by vyžadovala novou bilanci. Při uvedení varianty 32 A do provozu se nastavení a funkční zkoušky sjednotí s částí VYT.

### 2.4. Vnější vlivy a výběr zařízení

Zařízení se volí podle ČSN 33 2000-5-51 ed. 3+Z1+Z2 včetně platných oprav a podle skutečné expozice v místě instalace.

| Prostředí | Návrhové podmínky a požadavky |
|---|---|
| Běžné obytné místnosti, kuchyň, chodby a WC | Běžné vnitřní prostředí bez přímého působení vody; přístroje určené pro domovní instalace. |
| Koupelna | Zóny sprchy a umývací prostor podle kapitoly „Elektroinstalace koupelny“; odpovídající krytí, umístění a doplňková ochrana. |
| Nevytápěný suterén a garáž | Zohlednit nižší teplotu, vlhkost, případnou kondenzaci a místní mechanické namáhání. Přístroje a svítidla budou určeny pro tyto podmínky. |
| Venkovní instalace | Zohlednit déšť a stříkající vodu, teplotu, UV záření a korozi. Zásuvky, instalační krabice a přístroje vystavené stříkající vodě nejméně IP44; technologická zařízení podle odpovídajícího určení a návodu výrobce. |

Při provádění se určení vnějších vlivů upřesní podle konečného osazení, skutečných podmínek jednotlivých prostorů a PBŘ a promítne do volby přístrojů a způsobu uložení vedení. U dřevěných částí krovu a dalších hořlavých podkladů se dodrží požadavky na ochranu před účinky tepla a montážní pokyny výrobků.

Ochrana před přetížením a zkratem: použitím vhodně dimenzovaných jistících prvků.

Dodávka elektrické energie: běžné napájení RD bez záložního zdroje.

Uzemnění: RE a RD se připojí ke společné uzemňovací soustavě podle požadavků distributora; návrhový požadavek Rz ≤ 5 Ω.

Samostatná kompenzace účiníku není navržena.

### 2.5. Osvětlení

Osvětlení je rozděleno do tří společných světelných obvodů podle podlaží. Každý má vlastní jističochránič B10/1P+N, typ A, 30 mA, a vedení CYKY-J 3×1,5 mm². Svítidla jednotlivých místností nevyžadují samostatný obvod; růžové trasy v půdorysech znázorňují větve společného podlažního obvodu.

| Obvod | Rozsah | Fáze |
|---|---|---|
| FA01 | 1.NP včetně vstupní podesty, schodiště a schodišťové mezipodesty | L1 |
| FA09 | Místnosti 2.NP; schodišťová mezipodesta náleží FA01 | L2 |
| FA17 | Celý 1.PP, místnosti S.01–S.05 | L3 |

Samostatná ochrana podlaží omezuje rozsah výpadku osvětlení při vybavení podlažního jističochrániče. Ovládání jednotlivých svítidel zůstává samostatné podle půdorysů. Ve společných krabicích u schodiště se nespojují pracovní nulové vodiče různých obvodů. Při výběru LED svítidel a spínacích prvků se zohlední příkon a zapínací proudy jejich předřadníků. Rezerva 100 VA na obvod je bilanční hodnota, nikoli stanovený příkon jednotlivého svítidla.

| Prostor | Návrhová osvětlenost celková [lx] | Návrhová osvětlenost místní [lx] |
|---|---:|---:|
| Chodby a schodiště | min. 100 lx | — |
| Obytné kuchyně, WC, koupelny | min. 200 lx | — |
| Pracovní prostory (deska kuch. linky apod.) | min. 300 lx | až 500 lx |

## 3. Stávající stav

V místě stavby se využije stávající připojení s hlavním jističem 3×25 A a dvoutarifním měřením. Elektroměrový rozvaděč RE je na hranici pozemku; stávající přívod je uložen v zemi, kabelem CYKY 4×16 mm².

## 4. Vnitřní rozvody

Z elektroměrového rozvaděče povede do rozvaděče RD kabel CYKY-J 4×16 mm² a ovládací kabel HDO CYKY-O 3×1,5 mm². V přípojkové skříni se předpokládají pojistky PHN 00 3×50 A. Přívod se uloží do země v chráničce, s návrhovým krytím 0,70 m a červenou výstražnou fólií nad vedením. Křížení sítí a komunikací, místní krytí a mechanická ochrana se upraví podle skutečné trasy a požadavků správců. PEN se rozdělí v rozvaděči RD.

Rozvaděč RD je v chodbě 0.04, se spodní hranou nejméně 1200 mm nad hotovou podlahou a přístupnými ovládacími prvky. Bude proveden a ověřen jako domovní rozvodnice podle ČSN EN IEC 61439-1 ed. 3 a ČSN EN IEC 61439-3 ed. 2, s popisem obvodů a hlavního vypínače. Vnitřní vedení bude provedeno kabely CYKY pod omítkou, ve stropech nebo v chráněných trasách v podlahách. Prostupy a chráničky pro stropní přívody se zkoordinují před betonáží; nezasáhnou nepřípustně do nosných prvků.

Sporák (varná deska a trouba) má jeden společný třífázový obvod. Pračka, myčka a lednice mají samostatné obvody. Rozmístění zásuvkových a světelných vývodů odpovídá dispozici a požadavkům ČSN 33 2130 ed. 4. Běžné zásuvky se osadí ve výšce 400 mm nad hotovou podlahou; zásuvky nad pracovní deskou, spotřebičové vývody a dvojzásuvka u umyvadla se osadí podle jejich účelu a kapitoly „Elektroinstalace koupelny“. Při provádění se přívody kuchyně přizpůsobí konečné sestavě nábytku a spotřebičů. Vedení v nábytku musí odpovídat ČSN 33 2000-7-713 a návodům výrobců.

Ovládání osvětlení na chodbě je navrženo střídavými přepínači.

Osvětlení místností bude ovládáno spínači a přepínači podle půdorysů. Spínače se osadí ve výšce 1150–1200 mm nad hotovou podlahou.

Dle požadavku stavebníka je uvažováno s el. vývody pro žaluzie u oken, které stavebník určil.

### Elektroinstalace koupelny

Instalace se provede podle ČSN 33 2000-7-701 ed. 3 včetně platných změn a oprav a ČSN 33 2130 ed. 4. Jediná dvojzásuvka u umyvadla bude mimo umývací prostor, se spodní hranou 1200 mm nad hotovou podlahou a mimo zakázané zóny sprchy. Umístění a krytí svítidla, vypínače, FCU a přívodů musí odpovídat příslušným zónám a pokynům výrobců; koupelnový FCU Reverso Bath má krytí IPX4. Obvody napájející koupelnu budou chráněny proudovým chráničem IΔn ≤ 30 mA, typu vhodného pro připojená zařízení. Konečné osazení se při provádění zkoordinuje se skutečnou sprchovou zástěnou, dveřmi a výtoky. Ochranné pospojování je řešeno v samostatné kapitole.

## 5. Technická zařízení budovy

### Řízené větrání

Jednotka **HERU 100 T EC-y2** je umístěna v S.04 v nevytápěném suterénu. Samostatný jednofázový okruh je na L1; jednotka se dodanou vidlicí připojí do vyhrazené přístupné zásuvky u skříně jednotky. Tato zásuvka není součástí společného zásuvkového obvodu suterénu. Vestavěný elektrický dohřev 1,2 kW je v regulaci deaktivován; pro provozní bilanci se uvažují ventilátory do 1,6 A. Přívod a jeho ochrany se dimenzují podle katalogového provedení jednotky 1,41 kW / 6,9 A. Základní větrání se při odkládání tepelného zdroje zachovává.

### Domovní ČOV

Pro dmychadlo ČOV se navrhuje samostatný obvod **FA23 / WL23**, 230 V na L2, kabel **CYKY-J 3×2,5 mm²**, jističochránič **B10/1P+N, typ A, 30 mA**. Bilanční rezerva je 0,10 kVA. Dmychadlo bude umístěno poblíž ČOV, případně na fasádě domu, v ochranném boxu podle pokynů výrobce. Přívod bude mít přístupné místní odpojení a provedení odpovídající prostředí. Napájení ČOV se proudovým řízením priorit vytápění neodpojuje.

### Ohřev TUV, vytápění, chlazení

Vytápění, chlazení a ohřev TV zajišťuje **Mitsubishi PUZ-SWM80YAA + ERSF-YM9E**. Elektrická koordinace zahrnuje samostatné výkonové přívody a proudové řízení priorit:

- Venkovní TČ: samostatný pevný třífázový přívod CYKY-J 5×2,5 mm², maximální proud 8 A na fázi; jistič C16/3P a samostatný chránič typu B podle kapitoly 2.3.
- Záložní ohřívač hydroboxu: samostatný třífázový přívod; zapojena pouze banka BH1 3 kW, banka BH2 6 kW zablokována nastavením SW2-3 ON. Navrženo jištění B16/3P+N s ochranou 30 mA typu A a přívod CYKY-J 5×2,5 mm².
- Jediná dolní patrona TV 2,5 kW: samostatný jednofázový přívod na L3 přes stykač a bezpečnostní termostat. Výstup FTC7 OUT9 ovládá oddělovací relé, nikoli výkon patrony přímo.
- Šest FCU: společný jednofázový okruh; oddělené řídicí kontakty a sezónní volba podle části VYT. Pasivní 51l buffer nemá elektrický přívod.

Elektronika a čerpadlo hydroboxu se napájí v zapojení S1/S2/S3 podle výrobce; v bilanci se nepřidává další domnělý 9kW nebo 6kW dohřev. Uvedené přívody TČ, hydroboxu a patrony jsou ve schématu rozvaděče samostatnými obvody. Hydrobox, zásobník TV a buffer jsou umístěny v chodbě 0.04. Obecný zásuvkový obvod koupelny napájí pouze dvojzásuvku u umyvadla. Hydrobox ani patrona zásobníku se do tohoto obvodu nepřipojují; používají popsané samostatné přívody. FCU mají vlastní společný okruh a HERU vlastní zásuvku v S.04. Pasivní buffer nevyžaduje napájení.

Proudové řízení sleduje True-RMS proud všech tří fází v rozsahu nejméně 0–50 A, s obnovou do 1 s. Při překročení 23 A po 1 s na kterékoli fázi odebere povolení stykače patrony TV. Trvá-li po jejím odložení proud nad 24 A po 2 s, sepne IN4 /TBI.1 1–2 v režimu Demand control = Heat source OFF. Tento vstup odstaví kompresor i záložní ohřívač. Výkonový přívod kompresoru ani elektroniky se proudovým řízením neodpojuje; IN5 se k odlehčení nepoužije.

Zdroj se znovu povolí nejdříve po 10 minutách odstavení a po 120 s stabilní rezervy: měřený proud plus rezervovaných 12,35 A na každé fázi musí zůstat nejvýše 21 A. Patrona TV se povolí teprve při rezervě pro dalších 10,9 A na L3 do 21 A po dobu 120 s. Při poruše řízení se patrona zablokuje a vyhlásí porucha. Ochranné funkce FTC zůstávají zachovány. Podrobný funkční postup a přezkoušení jsou uvedeny v části VYT.

Pračka, myčka a lednice mají každý vlastní zásuvkový obvod vedený z rozvaděče přes sdruženou stoupací trasu; jejich zásuvky nejsou součástí obecných zásuvkových smyček místností. Pro sporák (varnou desku a troubu) se navrhuje jediný společný přívod CYKY-J 5×2,5 mm², L1–L3, N a PE, ukončený jedním pevným připojovacím místem u sporáku. Obvod má společný jističochránič B16/3P+N, typ A, 30 mA. Konečné zakončení a případné rozdělení v systémové připojovací krabici musí odpovídat příkonu, montážním návodům zvolených spotřebičů a pravidlům pro společný vícefázový obvod; N se nesmí rozdělit mezi nezávislé proudové chrániče. Samostatný vývod pro troubu se nenavrhuje. Jištění, doplňková ochrana a průřezy musí odpovídat délce, uložení a vypínacím podmínkám.

## 6. Uzemnění, pospojování a ochrana před přepětím

HEP je umístěna v přístupné skříni pod domovním rozvaděčem v chodbě 0.04. Připojí se na společný základový zemnič vývodem u stěny mezi S.03 a S.04. Zemnicí vývod bude ukončen v přístupném, proti korozi chráněném přechodu na měděný zemnicí vodič Cu 16 mm². HEP se propojí s přípojnicí PE/PEN rozvaděče vodičem Cu 16 mm². Rozdělení PEN se provede v rozvaděči; za místem rozdělení se PE a N znovu nespojují.

Hlavní ochranné pospojování propojí HEP s cizími vodivými částmi vstupujícími do objektu a s relevantními kovovými konstrukcemi a potrubím vytápění. Pro hlavní větve pospojování se navrhuje Cu 10 mm². Doplňující pospojování koupelny se provede Cu 4 mm² podle ČSN 33 2000-7-701 a skutečného uspořádání současně přístupných neživých a cizích vodivých částí. Ochranné vodiče spotřebičů zůstávají součástí jejich napájecích přívodů. Samostatný kovový předmět na plastovém potrubí se nepovažuje automaticky za cizí vodivou část.

### Provedení základového zemniče

Základový zemnič tvoří uzavřený pásek FeZn 30×4 mm podle výkresu základů. Pásek se ukládá na stojato na distanční podpěry, s obklopením betonem nejméně 50 mm ze všech stran. Při výškovém odskoku základových pasů bude veden souvisle uvnitř betonového průřezu při zachování krytí. Elektrická spojitost se zajistí i přes pracovní spáry; výztuž základů se připojí certifikovanými spojovacími součástmi.

Vývody pro pět svodů a HEP budou vyvedeny v polohách podle výkresů základů a ochrany před bleskem. S1–S4 se připojí na rohové vývody; S5 využije boční vývod na východní straně v ose stěny zahradních pokojů. Podélný posun mezi osou S5 a tímto vývodem se provede pod terénem. Úseky v zemině a přechody beton–zemina–vzduch se provedou s odpovídající trvalou ochranou proti korozi; pro vývody v zemině se použije korozivzdorná ocel V4A Ø 10 mm. Přechody materiálů se provedou vhodnými spojovacími součástmi. HEP a zkušební svorky zůstanou přístupné.

Před betonáží se ověří spojitost, poloha a krytí zemniče a pořídí se fotodokumentace. Před uvedením do provozu se provede měření uzemnění a výchozí revize. Návrhové předpoklady a požadované meze odporu jsou uvedeny níže.

### Ochrana před přepětím

F001 je kombinovaný svodič bleskových proudů a přepětí **SALTEK FLP-12,5 V/3 S**, T1+T2, zapojení **3+0 mezi L1/L2/L3 a PEN před jeho rozdělením**. Impulsní výbojový proud Iimp je 12,5 kA na pól při vlně 10/350 µs, napěťová ochranná hladina Up ≤ 1,5 kV, nejvyšší trvalé provozní napětí Uc = 275 V AC. Svodič je určen pro navrženou třídu LPS III.

Svodič se připojí krátkými přímými vodiči Cu 16 mm²; celková připojovací délka se udrží nejvýše 0,5 m podle zapojení výrobce. Připojení zahrne PE/PEN rozvaděče i návaznost na HEP. Předřazené jištění musí odpovídat návodu výrobce, maximálně 160 A gL/gG; ve schématu přívodu jsou uvažovány nadřazené pojistky 3×50 A. Napájení spotřebičů se vede mimo přívody svodiče, aby se omezila indukční vazba. U koncových přístrojů na dlouhých vedeních se ochrana koordinuje navazujícím stupněm T2/T3 podle ochranné vzdálenosti výrobce. Stav vyjímatelných modulů bude dostupný pro kontrolu.

## 7. Ochrana před bleskem

Střecha objektu: sedlová

Krytina: skládaná střešní taška

Typ LPS: střešní soustava s místně oddáleným jímačem u komína na izolačních podpěrách.

Hladina ochrany : LPL III

Třída ochrany : LPS III

Použitá metoda: mřížová soustava pro plochy střechy; geometrická kontrola ochrany komína metodou valící se koule R = 45 m.

Jímací vedení: AlMgSi Ø 8 mm (přibližně 50 mm²), po obvodu střechy a hřebeni s obtokem komína. Jímač J1 se přednostně upevní ke komínu systémovými izolačními podpěrami. Prostorová rezerva vychází ze standardních podpěr třídy délky 1030 mm (např. DEHNiso nebo rovnocenný systém). Referenční poloha je přibližně 1,0 m od pláště a vrchol 1,8 m nad dokončenou hlavicí, včetně krycí desky nebo stříšky; délka jímače od krytiny je přibližně 4,0 m. Kóty vymezují referenční řešení pro DSP; konečné odsazení, výšku a účinnou izolaci určí prováděcí návrh podle výpočtu dostatečné vzdálenosti s, ochranného prostoru a montážního systému. Výkres D.1.2.2-ELE-05.

Počet svodů: **5 ks, S1–S5**, s přístupnými označenými zkušebními svorkami SZ1–SZ5. Z uzlu u paty J1 povede přímé vedení po východní střešní rovině k okapu a dále svod S5 po fasádě na boční vývod společného základového zemniče. Obvodové a hřebenové propojení i čtyři rohové svody S1–S4 zůstávají součástí soustavy. S5 se v místě okapu vodivě propojí s obvodovým jímacím vedením určenou svorkou.

Materiál spojů a podpěr bude vzájemně korozně kompatibilní s vodiči a klempířskými prvky. Pro přechody rozdílných kovů se použijí určené přechodové spojovací součásti. Jímač a vedení u komína budou odděleny od vodivých částí komínového systému; izolované uchycení se nesmí vodivě přemostit. Dostatečná vzdálenost s se dodrží i vůči ostatním vodivým částem a instalacím podle souboru ČSN EN IEC 62305.

Izolační podpěry budou systémové podle ČSN EN IEC 62561-8. Celková délka podpěry se nezaměňuje za účinnou izolační délku; zohlední se materiálový koeficient, kovové koncové díly, skutečné vodivé části komína a střechy a zatížení větrem. Před provedením komína se stanoví příprava pro jeho systémové kotvení a případné zpevnění podle výrobce komína; při nevhodnosti tohoto uchycení se jímač podepře ze střešní nosné konstrukce. Upevnění nesmí zasáhnout komínovou vložku ani omezit její dilataci.

Záložní řešení je systémově izolovaný jímač se svodem HVI odpovídající izolační třídy, vedeným po vyhrazené trase S5 na společný základový zemnič. Tato varianta zahrnuje podpůrnou trubku, oblast koncovky, připojení vyrovnání potenciálů a návaznost na ostatní jímací soustavu podle návodu výrobce; izolovaný úsek nesmí být přemostěn holým vodičem. Další možností je doplnění prostorově oddělené přímé proudové cesty k již navrženému západnímu vývodu zemniče, s novým výpočtem dělení proudu. Konečné provedení se zkoordinuje před montáží střechy a komína; dispoziční koncepce umožňuje tyto úpravy bez změny polohy komína.

Uzemňovací soustava: společná, tvořená zemničem - páskem FeZn 30×4 mm ulož. nastojato v bet. základu.

Předepsaný zemní odpor: Rz ≤ 10 Ω - pro svody, společný zemnič Rz ≤ 5 Ω

Třída zeminy: 3

Provedení podle souboru ČSN EN IEC 62305, ČSN 33 2000-5-54 a příslušných částí souboru ČSN EN IEC 62561.

Návrhový předpoklad měrného odporu půdy: ρ ≤ 200 Ωm. Požadovaný odpor uzemnění se ověří měřením před uvedením do provozu.

## 8. Bezpečnost práce, zkoušky a předání

Odborné montáže, opravy a revize zajistí osoby s oprávněním a odbornou způsobilostí v odpovídajícím rozsahu podle zákona č. 250/2021 Sb. a nařízení vlády č. 190/2022 Sb. a č. 194/2022 Sb. Běžná obsluha domovních přístrojů se provádí podle jejich určení a návodů.

Před uvedením do provozu se provede výchozí revize instalace podle ČSN 33 2000-6 ed. 2 a ověření ochrany před bleskem podle příslušných částí souboru ČSN EN IEC 62305. Součástí předání bude dokumentace skutečného provedení, výsledky měření, ověření rozvaděče, návody a funkční zkoušky ochranných a řídicích vazeb. Následné kontroly, údržba a revize se stanoví podle charakteru zařízení, prostředí, platných předpisů a návodů výrobců.

Rozvaděče a příslušná zařízení se označí bezpečnostními značkami podle ČSN ISO 3864-1 a ČSN EN ISO 7010; hlavní vypínač a jednotlivé obvody budou jednoznačně popsány. Prostupy požárně dělicími konstrukcemi se utěsní odpovídajícími systémy podle PBŘ.

Při stavebních a montážních pracích se dodrží zákon č. 309/2006 Sb. a nařízení vlády č. 591/2006 Sb. Před zemními pracemi se zajistí vytýčení sítí a dodržení podmínek jejich správců. Odpady z montáže se vytřídí a předají oprávněným příjemcům podle zákona č. 541/2020 Sb.

## 9. Související normy a předpisy

Pro návrh a provedení se použijí příslušná ustanovení níže uvedených dokumentů včetně platných změn a oprav. U souběžně platných vydání se v navazujícím prováděcím řešení použije ucelený soubor požadavků zvoleného vydání.

### Technické normy

| Dokument | Oblast použití |
|---|---|
| ČSN 33 2000-1 ed. 2 | Základní hlediska elektrických instalací. |
| ČSN 33 2000-4-41 ed. 3 | Ochrana před úrazem elektrickým proudem. |
| ČSN 33 2000-4-42 ed. 2 | Ochrana před účinky tepla. |
| ČSN 33 2000-4-43 ed. 3 | Ochrana před nadproudy. |
| ČSN 33 2000-4-443 ed. 3 | Ochrana před atmosférickým a spínacím přepětím. |
| ČSN 33 2000-5-51 ed. 3+Z1+Z2 | Vnější vlivy a obecné požadavky na výběr zařízení. |
| ČSN 33 2000-5-52 ed. 2 | Elektrická vedení, zatížitelnost a uložení. |
| ČSN 33 2000-5-53 ed. 3 | Spínací, řídicí a ochranné přístroje, včetně SPD. |
| ČSN 33 2000-5-54 ed. 3 | Uzemnění, ochranné vodiče a pospojování. |
| ČSN 33 2000-6 ed. 2; ČSN 33 1500 | Revize elektrických instalací a zařízení. |
| ČSN 33 2000-7-701 ed. 3 | Prostory s vanou nebo sprchou. |
| ČSN 33 2000-7-713 | Elektrické instalace v nábytku. |
| ČSN 33 2130 ed. 4 | Vnitřní elektrické rozvody. |
| ČSN EN IEC 60445 ed. 6 | Identifikace vodičů a svorek. |
| ČSN EN IEC 61439-1 ed. 3; ČSN EN IEC 61439-3 ed. 2 | Provedení a ověření domovní rozvodnice. |
| Soubor ČSN EN IEC 62305 | Ochrana před bleskem a její návrhové posouzení. |
| Příslušné části souboru ČSN EN IEC 62561 | Součásti ochrany před bleskem, včetně izolačních podpěr. |
| ČSN EN 60529 | Stupně ochrany krytem (IP). |
| ČSN ISO 3864-1; ČSN EN ISO 7010 | Bezpečnostní barvy a značky. |
| ČSN 73 4301 | Obytné budovy. |

### Právní předpisy

- Vyhláška č. 131/2024 Sb., o dokumentaci staveb.
- Vyhláška č. 146/2024 Sb., o požadavcích na výstavbu.
- Zákon č. 250/2021 Sb., o bezpečnosti práce v souvislosti s provozem vyhrazených technických zařízení a o změně souvisejících zákonů.
- Nařízení vlády č. 190/2022 Sb., o vyhrazených technických elektrických zařízeních a požadavcích na zajištění jejich bezpečnosti.
- Nařízení vlády č. 194/2022 Sb., o požadavcích na odbornou způsobilost k výkonu činnosti na elektrických zařízeních a na odbornou způsobilost v elektrotechnice.
- Zákon č. 309/2006 Sb., o zajištění dalších podmínek bezpečnosti a ochrany zdraví při práci.
- Nařízení vlády č. 591/2006 Sb., o bližších minimálních požadavcích na bezpečnost a ochranu zdraví při práci na staveništích.
- Zákon č. 541/2020 Sb., o odpadech.
- Vyhláška č. 23/2008 Sb., o technických podmínkách požární ochrany staveb.

Právní předpisy se použijí ve znění pozdějších předpisů. Podmínky připojení a měření budou odpovídat požadavkům provozovatele distribuční soustavy.
