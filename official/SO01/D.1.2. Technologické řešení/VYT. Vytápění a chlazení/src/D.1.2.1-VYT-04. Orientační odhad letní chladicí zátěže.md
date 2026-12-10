# D.1.2.1-VYT-04. Orientační odhad letní chladicí zátěže

**RD Lažánky – 10. 12. 2026**

FCU společných prostor je nyní v S.05. Tato bilance hodnotí obytná podlaží; S.05 se aktivně nechladí a pro chodby 0.04/1.03 se neslibuje dosažení 25 °C prouděním chladu od suterénní jednotky. Jejich orientační zisky zůstávají v celkové rezervě zdroje, předání chladu do chodeb je pasivní ze sousedních místností.

Jde o transparentní předběžný odhad z aktuální obálky domu, nikoli dynamický výpočet nebo potvrzení dosažení 25 °C. Hodnotí se současná zátěž zdroje a samostatná maxima místností. VYT-01 a VYT-05 předepisují venkovní stínění všech oken, nikoli číselný solární faktor skla nebo stínění. Následující hodnoty jsou výpočtové předpoklady a citlivosti, nikoli požadavky objednávky.

## 1. Předpoklady

- Venkovní vzduch +32 °C / 50 % relativní vlhkosti; interiér +25 °C / 50 %. Vlhkost je zvolená zkušební hodnota, nikoli ověřený klimatický návrhový údaj pro lokalitu. Vnitřní RH 50 % je výpočtová hypotéza, nikoli požadavek investora nebo příslib regulace vlhkosti.
- Stejná geometrie a konzervativní U s návrhovými korekcemi izolací jako VYT-03. Podlaha nad chladnějším suterénem nemá připsaný chladicí zisk.
- Okna: výpočtově podíl skla 75 % otvoru a **g =0,60**, citlivost 0,50–0,65. Zasklení nemá předepsanou maximální hodnotu g. Uw celého okna ≤1,20 W/(m²·K) zůstává tepelnětechnickým požadavkem; nejde o solární faktor.
- Zvolené řešení: venkovní stínění všech oken, výpočtový činitel **0,35**, včetně uliční a bočních fasád. Pro srovnání se zachovává varianta bez stínění a různé solární vlastnosti skla a účinnost stínění. Stínění sousedními domy, stromy ani přesahy střechy není započteno. Činitel 0,35 odpovídá při g =0,60 společnému gtot =0,21. Čísla nejsou přejímacími mezemi; značka, sklo ani typ boxu se nepředepisují. Bez účinného spuštění stínění se tyto výsledky neuplatní.
- Slunce: místní orientace průčelí a zeměpisná šířka z geodetického osazení; dny 21. 6. 21. 7. 21. 8. a 15. 9. krok 15 minut v místním slunečním čase. Zkušební přímé záření 750 W/m² kolmo k paprskům, difuzní 120 W/m², albedo 0,20; nejde o změřenou meteorologickou řadu.
- Ohřev neprůsvitných povrchů: ekvivalentní navýšení venkovní teploty o 10 K u stěn, 20 K u šikmé střechy a 15 K u vodorovného stropu do půdy. Konstantní ustálený odhad nezohledňuje příznivý časový posun a akumulaci těžkých konstrukcí; maxima se mohou lišit.
- Čtyři osoby: denní profil všechny v obývacím pokoji, druhý profil 2/1/1 v pokojích 0.01/0.02/0.03; nikdy více než čtyři současně. Osoba 75 W citelně + 55 W latentně. Osvětlení 3 W/m²; další citelné zisky v pokojích 100/100/150 W, kuchyně a obývací pokoj 600 W, koupelna 50 W, chodby 30/50 W a WC 10 W. Jde o provozní předpoklady.
- Normální větrání 240 m³/h, citelné zpětné získávání 77 % při teplejším venkovním vzduchu; by-pass nesmí tento chladicí účinek zrušit. Dodatečná infiltrace 0,10 h⁻¹. Letní zpětné získávání vlhkosti se nezapočítává. Tlak 96,5 kPa, hustota vzduchu 1,15 kg/m³.
- Mírné dodatečné vlhkostní zisky 150 W v koupelně a 150 W v kuchyni; krátké špičky sprchování, intenzivního vaření a otevřených oken nejsou pokryty. Elektrické zisky včetně fan-coilů jsou zahrnuty v uvedených příkonech spotřebičů.

Zahradní průčelí má azimut přibližně **147°**, uliční **327°** (od zeměpisného severu).

## 2. Metoda

Citelný prostup Q = A·U·ΔT, pro osluněné neprůsvitné plochy s výše uvedenou ekvivalentní teplotou. Solární zisk oknem Q = Aotvoru·0,75·g·Fstínění·Iprůčelí. Pro hlavní odhad g =0,60 a Fstínění =0,35. Na svislé průčelí dopadá přímá složka podle směru slunce a poloviny difuzní a odražené složky. Veškerý okamžitý solární zisk se konzervativně počítá do chladicí zátěže bez útlumu akumulací. Latentní zátěž vzduchu Q = ṁ·2501 kJ/kg·max(0, xvenku−xuvnitř); měrná vlhkost se počítá z teploty, relativní vlhkosti a tlaku. Součet větrání je pouze přívodní průtok, odtah se nepřičítá podruhé.

## 3. Současná zátěž celého domu

| Varianta | Citelná [kW] | Latentní [kW] | Celkem [kW] |
|---|---:|---:|---:|
| Srovnání: bez stínění, g 0,50, RH 50 % | 5.84 | 1.72 | 7.57 |
| Srovnání: všechna okna, g 0,50 / F 0,25 / RH 50 % | 3.82 | 1.72 | 5.55 |
| Hlavní odhad: g 0,60 / F 0,35 / RH 50 % | 4.28 | 1.72 | 6.00 |
| g 0,60 / F 0,35 / RH 40 % | 4.28 | 1.00 | 5.28 |
| g 0,60 / F 0,35 / RH 60 % | 4.28 | 2.46 | 6.73 |
| g 0,55 / F 0,25 / RH 50 % | 3.89 | 1.72 | 5.61 |
| g 0,60 / F 0,25 / RH 50 % | 3.96 | 1.72 | 5.68 |
| g 0,65 / F 0,25 / RH 50 % | 4.02 | 1.72 | 5.75 |
| g 0,65 / F 0,35 / RH 50 % | 4.37 | 1.72 | 6.10 |
| g 0,60 / F 0,50 / RH 50 % | 4.76 | 1.72 | 6.49 |
| g 0,65 / F 0,50 / RH 50 % | 4.90 | 1.72 | 6.62 |

Latentní výkon odvlhčuje vzduch; nelze jej zaměňovat s citelným výkonem, který snižuje teplotu. Součty místních maxim nejsou maximem celého domu.

## 4. Místnosti a koncové jednotky

| Místnost | Bez stínění, citelná [kW] | Všechna okna stíněná, citelná [kW] |
|---|---:|---:|
| 0.01 | 1.13 | 0.72 |
| 0.02 | 1.05 | 0.65 |
| 0.03 | 1.06 | 0.70 |
| 0.04 | 0.19 | 0.19 |
| 0.05 | 0.20 | 0.14 |
| 1.01 | 2.92 | 2.23 |
| 1.02 | 0.02 | 0.02 |
| 1.03 | 0.20 | 0.20 |

### Nízká rychlost v pokojích 0.01–0.03

Referenční INNOVA SL600 má na nízké rychlosti citelný chladicí výkon 0,83 kW při 7/12 °C a vzduchu 27 °C; poměr LMTD pro 25 °C dává asi **0.734 kW**. Jde o odhad z referenční jednotky, nikoli garantovaný výběr dodávky IVAR. Zimní kontrola nízké rychlosti nenahrazuje tuto letní kontrolu.

| Pokoj | Hlavní citelná letní zátěž [W] | Odhad SL600 nízko při 25 °C [W] |
|---|---:|---:|
| 0.01 | 722 | 734 |
| 0.02 | 647 | 734 |
| 0.03 | 696 | 734 |

Nízká rychlost je v hlavním odhadu těsně nad citelnou zátěží, ale bez dostatečné rezervy pro nejistotu skla, stínění, skutečného průtoku a přepočtu výkonu. Dodatečná 15% výkonová srážka by dala asi 624 W, méně než zátěž těchto pokojů. Trvale nejnižší rychlost proto není tímto odhadem pro letní špičky prokázána; vyšší otáčky mohou být potřebné. Cíl nízké rychlosti v ostatních místnostech se nestanovuje.

IVAR publikuje maximální citelné výkony 2,11 kW pro SL600 a 2,90 kW pro SL1000 při 7/12 °C a vzduchu 27 °C. První přiblížení pouze poměrem LMTD při 25 °C dává **1.87 / 2.56 kW**. Nejde o garantované výkony při skutečném průtoku nebo nízkých otáčkách. Celkový a latentní výkon se tímto poměrem nepřepočítává; výběr musí zohlednit vlhkost a mokrý výměník.
Reverso BT400 má podle návodu MIU.REBATH.015.22 celkový/citelný chladicí výkon 0,60/0,45 kW nízko, 0,90/0,60 kW středně a 1,20/0,89 kW na standardním maximu při 7/12 °C a vzduchu 27 °C / 47 % RH. Citelný odhad při 25 °C je asi 0,40/0,53/0,79 kW; latentní výkon tímto přepočtem určen není. Horní chodba a WC nemají vlastní FCU, místní ochlazování závisí na skutečném přenosu vzduchu.

## 5. Zdroj a závěr

LG THERMA V HU071MR má při A35/W7 referenční celkový chladicí výkon 7.00 kW a maximum 7,00 kW. Interpolace maxim mezi A30 a A35 pro A32/W7 dává **7.14 kW**. Nejde o tichý režim ani záruku výkonu při libovolném průtoku. Proti referenčním 7,00 kW vychází se stíněním všech oken asi 1.00 kW rezervy. Maximum 7,14 kW vyžaduje při projektových 22.0 l/min spád asi 4.65 K; pro přesný spád 5 K odpovídá přibližně 20,5 l/min. Tabulkové maximum se proto nezaměňuje za garantovaný výkon při přesných 7/12 °C. Tepelný a chladicí výkon jsou odlišné provozní body. Příprava TV přerušuje chlazení; tabulka nezajišťuje její časovou rezervu.
Bez stínění vychází při RH 50 % celkem **7.57 kW**, tedy nad referenčním výkonem 7,00 kW; se stíněním všech oken **6.00 kW**, pod referenčním výkonem s rezervou na straně zdroje. Obývací pokoj bez stínění vychází citelně **2.92 kW**, se stíněním všech oken **2.23 kW**; odhad maxima SL1000 je asi 2,56 kW. Zvolená sestava proto tímto odhadem nezaručuje 25 °C bez dalších podmínek. Při nedostatečné rezervě má smysl nejprve prověřit venkovní stínění, skutečné g oken, vlhkost a provozní zisky. Silnější tepelné čerpadlo samo nezvyšuje výkon jediného obývacího fan-coilu nebo neřeší rozvod vzduchu za příčkami.
V dokumentaci se předepisuje venkovní stínění všech oken bez závazného solárního faktoru zasklení či stínění. Volnější specifikace umožňuje uvedený odhad a citlivosti, nikoli neomezenou záruku 25 °C pro libovolnou kombinaci skla, rámu a polohy lamel. Další zpřesnění vyžaduje klimatické podmínky, skutečné vnitřní zisky a výběr jednotek při 25 °C včetně citelné a latentní složky. Zpráva nenahrazuje dynamické posouzení letní stability ani výpočet roční potřeby chladu.
