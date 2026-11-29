# D.1.2.1-VYT-04. Orientační odhad letní chladicí zátěže

**RD Lažánky – 29. 11. 2026**

Jde o transparentní předběžný odhad z aktuální obálky domu, nikoli dynamický výpočet nebo potvrzení dosažení 25 °C. Hodnotí se současná zátěž zdroje a samostatná maxima místností. Nejisté vlastnosti oken a stínění jsou uvedeny jako předpoklady.

## 1. Předpoklady

- Venkovní vzduch +32 °C / 50 % relativní vlhkosti; interiér +25 °C / 50 %. Vlhkost je zvolená zkušební hodnota, nikoli ověřený klimatický návrhový údaj pro lokalitu. Vnitřní RH 50 % je výpočtová hypotéza, nikoli požadavek investora nebo příslib regulace vlhkosti.
- Stejná geometrie a konzervativní U s návrhovými korekcemi izolací jako VYT-03. Podlaha nad chladnějším suterénem nemá připsaný chladicí zisk.
- Okna: plocha skla 75 % konstrukčního otvoru; solární faktor skla g = 0,50. Tyto hodnoty nejsou potvrzeným výběrem oken.
- Zvolené řešení: účinné venkovní stínění zahradních oken s činitelem 0,25. Uliční okna zůstávají bez venkovního stínění, činitel 1,00. Pro srovnání se zachovává varianta všech oken bez stínění i se stíněním. Stínění sousedními domy, stromy ani přesahy střechy není započteno. Varianta 0,25 představuje návrhový předpoklad účinku vybraného venkovního stínění.
- Slunce: místní orientace průčelí a zeměpisná šířka z geodetického osazení; dny 21. 6., 21. 7., 21. 8. a 15. 9., krok 15 minut v místním slunečním čase. Zkušební přímé záření 750 W/m² kolmo k paprskům, difuzní 120 W/m², albedo 0,20; nejde o změřenou meteorologickou řadu.
- Ohřev neprůsvitných povrchů: ekvivalentní navýšení venkovní teploty o 10 K u stěn, 20 K u šikmé střechy a 15 K u vodorovného stropu do půdy. Konstantní ustálený odhad nezohledňuje příznivý časový posun a akumulaci těžkých konstrukcí; maxima se mohou lišit.
- Čtyři osoby: denní profil všechny v obývacím pokoji, druhý profil 2/1/1 v pokojích 0.01/0.02/0.03; nikdy více než čtyři současně. Osoba 75 W citelně + 55 W latentně. Osvětlení 3 W/m²; další citelné zisky v pokojích 100/100/150 W, kuchyně a obývací pokoj 600 W, koupelna 50 W, chodby 30/50 W a WC 10 W. Jde o provozní předpoklady.
- Normální větrání 240 m³/h, citelné zpětné získávání 77 % při teplejším venkovním vzduchu; by-pass nesmí tento chladicí účinek zrušit. Dodatečná infiltrace 0,10 h⁻¹. Letní zpětné získávání vlhkosti se nezapočítává. Tlak 96,5 kPa, hustota vzduchu 1,15 kg/m³.
- Mírné dodatečné vlhkostní zisky 150 W v koupelně a 150 W v kuchyni; krátké špičky sprchování, intenzivního vaření a otevřených oken nejsou pokryty. Elektrické zisky včetně fan-coilů jsou zahrnuty v uvedených příkonech spotřebičů.

Zahradní průčelí má azimut přibližně **147°**, uliční **327°** (od zeměpisného severu).

## 2. Metoda

Citelný prostup Q = A·U·ΔT, pro osluněné neprůsvitné plochy s výše uvedenou ekvivalentní teplotou. Solární zisk oknem Q = Aotvoru·0,75·g·Fstínění·Iprůčelí. Na svislé průčelí dopadá přímá složka podle směru slunce a poloviny difuzní a odražené složky. Veškerý okamžitý solární zisk se konzervativně počítá do chladicí zátěže bez útlumu akumulací. Latentní zátěž vzduchu Q = ṁ·2501 kJ/kg·max(0, xvenku−xuvnitř); měrná vlhkost se počítá z teploty, relativní vlhkosti a tlaku. Součet větrání je pouze přívodní průtok, odtah se nepřičítá podruhé.

## 3. Současná zátěž celého domu

| Varianta | Citelná [kW] | Latentní [kW] | Celkem [kW] |
|---|---:|---:|---:|
| Bez venkovního stínění, RH 50 % | 5.87 | 1.72 | 7.60 |
| Všechna okna stíněná, srovnávací varianta RH 50 % | 3.85 | 1.72 | 5.57 |
| Bez stínění, RH 40 % | 5.87 | 1.00 | 6.87 |
| Bez stínění, RH 60 % | 5.87 | 2.46 | 8.33 |
| Zvoleno: stínění zahradní strany, RH 50 % | 4.62 | 1.72 | 6.35 |
| Stínění zahradní strany, RH 40 % | 4.62 | 1.00 | 5.62 |
| Stínění zahradní strany, RH 60 % | 4.62 | 2.46 | 7.08 |

Latentní výkon odvlhčuje vzduch; nelze jej zaměňovat s citelným výkonem, který snižuje teplotu. Součty místních maxim nejsou maximem celého domu.

## 4. Místnosti a koncové jednotky

| Místnost | Bez stínění, citelná [kW] | Zahradní stínění, citelná [kW] |
|---|---:|---:|
| 0.01 | 1.13 | 0.60 |
| 0.02 | 1.05 | 0.53 |
| 0.03 | 1.06 | 1.06 |
| 0.04 | 0.20 | 0.20 |
| 0.05 | 0.26 | 0.26 |
| 1.01 | 2.92 | 2.35 |
| 1.02 | 0.02 | 0.02 |
| 1.03 | 0.20 | 0.20 |

IVAR publikuje maximální citelné výkony 2,11 kW pro SL600 a 2,90 kW pro SL1000 při 7/12 °C a vzduchu 27 °C. První přiblížení pouze poměrem LMTD při 25 °C dává **1.87 / 2.56 kW**. Nejde o garantované výkony při skutečném průtoku nebo nízkých otáčkách. Celkový a latentní výkon se tímto poměrem nepřepočítává; výběr musí zohlednit vlhkost a mokrý výměník.
Thermann udává BT400 celkový chladicí výkon 1,20 kW při 7/12 °C a vzduchu 27 °C / 47 % RH. Rozdělení na citelný a latentní výkon a výkon při 25 °C není doložen. Horní chodba a WC nemají vlastní FCU, místní ochlazování závisí na skutečném přenosu vzduchu.

## 5. Zdroj a závěr

LG HU071MR.U44 má při A35/W7 maximální celkový chladicí výkon 7,00 kW; interpolace mezi A30 a A35 pro A32/W7 dává **7.14 kW**. Nejde o tichý režim. Tepelný a chladicí výkon jsou odlišné provozní body. Příprava TV přerušuje chlazení; tabulka nezajišťuje její časovou rezervu.
Bez stínění vychází při RH 50 % celkem **7.60 kW**, tedy nad maximem zdroje; se zahradním stíněním **6.35 kW**, s rezervou na straně zdroje. Obývací pokoj bez stínění vychází citelně **2.92 kW**, se zahradním stíněním **2.35 kW**; odhad maxima SL1000 je asi 2,56 kW. Zvolená sestava proto tímto odhadem nezaručuje 25 °C bez dalších podmínek. Při nedostatečné rezervě má smysl nejprve prověřit venkovní stínění, skutečné g oken, vlhkost a provozní zisky. Silnější tepelné čerpadlo samo nezvyšuje výkon jediného obývacího fan-coilu nebo neřeší rozvod vzduchu za příčkami.
Zpřesnění vyžaduje vybrané zasklení a stínění, klimatické podmínky, skutečné vnitřní zisky a výběr jednotek při 25 °C včetně citelné a latentní složky. Zpráva nenahrazuje dynamické posouzení letní stability ani výpočet roční potřeby chladu.

## Podklady

- [method](https://handbook.ashrae.org/Handbooks/F21/SI/f21_ch17/F21_Ch17_si.aspx)
- [solar](https://gml.noaa.gov/grad/solcalc/solareqns.PDF)
- [lg](https://www.lg.com/content/dam/channel/wcms/hu/business/download/airsolution/2021_THERMA_V_%28AWHP%29_R32_Split_R410A_Split_leaflet_0302_FIN_20211102_223018918_.pdf)
- [ivar](https://www.ivarcs.cz/storage/Folder_File/82001-84000/360054f7-d649-40dc-bfc5-9bfc64f13a35_file_cstl-ivar-sl-fancoil.pdf)
- [thermann](https://www.thermannpro.cz/sortiment/fancoily/koupelnove-fancoily/)
