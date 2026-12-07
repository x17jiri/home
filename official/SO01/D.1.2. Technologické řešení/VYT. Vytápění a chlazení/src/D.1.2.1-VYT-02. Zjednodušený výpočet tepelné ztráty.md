# D.1.2.1-VYT-02. Zjednodušený výpočet tepelné ztráty

**RD Lažánky – orientační ustálená zimní bilance**

Výsledná ztráta při 20 °C v místnostech, 25 °C v koupelně, venku a v suterénu −15 °C je **4.78 kW**. Jde o konzervativní kontrolu velikosti zdroje a otopných těles, nikoli o výpočet podle ČSN EN 12831-1. Zvolená míra infiltrace, tepelné mosty, účinnost větrání a U dveří nejsou změřené ani konečně doložené; výsledek proto není zaručenou horní mezí skutečné ztráty.

## 1. Hranice a předpoklady

Obálku tvoří půdorys vnějšího líce zdiva 8.74 × 8.99 m (78.57 m²), obvodové stěny a dvě šikmé části podhledu s vodorovným středem. Střešní přesahy neleží nad vytápěným prostorem a nezvětšují plochu tepelné obálky. Stěna mezi podlažími není venkovní konstrukcí; výška mezistropu je započtena v obvodové stěně 1.NP.

Suterén je pro hlavní kontrolu nahrazen venkovním prostředím −15 °C. Započítává se proto ztráta podlahou nad suterénem, nikoli znovu jeho obvodovými stěnami a základovou deskou. Pod schody je samostatně zohledněna izolovaná dřevěná podlaha. Vnitřní schodiště mezi vytápěnými podlažími není venkovním otvorem. Předpokladem je vzduchové oddělení nevytápěného suterénu; netěsný nebo otevřený průchod by vyžadoval další bilanci proudění.

| Parametr | Hodnota |
|---|---:|
| Vnitřní / venkovní teplota | +20 °C, koupelna +25 °C / −15 °C |
| Větrání, normální provoz | 240 m³/h |
| Zpětné získávání tepla | 77 % – referenční hodnota HERU, předpoklad pro tuto bilanci |
| Dodatečná provozní infiltrace | 0,10 h⁻¹; nejde o n50 |
| Hrubý objem uvnitř obálky pro infiltraci | 429.2 m³ |
| Přirážka na tepelné mosty | ΔU = 0,05 W/(m²·K) celé hrubé obálky |
| Okna / vstupní dveře | Uw = 1.20 / Ud = 1.20 W/(m²·K), celé výplně včetně rámu |
| Podíl dřeva v obou střešních izolačních vrstvách | předpoklad 10 %, λ dřeva 0,18 W/(m·K) |

Objem pro infiltraci je záměrně hrubý, tedy včetně vnitřního zdiva a mezistropu; nejde o čistý vzduchový objem používaný při kontrole větrání. Nezapočítávají se tepelné zisky od osob, spotřebičů, slunce, zásobníku TV ani kamen. Není přidána další paušální výkonová rezerva. Bilance neobsahuje ohřev TV, zátop po útlumu ani samostatné ztráty potrubí a VZT vedených suterénem.

## 2. Skladby a zjednodušené U

Pro izolace se přebírají aktuální požadavky modelu. Deklarované λ jsou zde použity jako výpočtový předpoklad; konečný návrhový přepočet podle vlhkosti a provedení není proveden. Kladný odpor zdiva, potěrů, MIAKO, dřevěných desek, omítek a vzduchových vrstev je vynechán, což zvyšuje odhad prostupu tepla. U = 1 / (Rsi + Σ d/λ + Rse). U vrstvy s dřevem se používá konzervativní účinná vodivost 0,9λ izolace + 0,1λ dřeva.

| Konstrukce | Započtená izolace | U [W/(m²·K)] |
|---|---|---:|
| Obvodová stěna | 200 mm minerální vaty, λ 0.040 | 0.193 |
| Šikmá střecha | 200 + 200 mm vaty, λ 0.040; dřevo 10 % | 0.132 |
| Vodorovný podhled | 200 mm vaty, λ 0.040; dřevo 10 % | 0.260 |
| Podlaha nad suterénem | 120 mm EPS, λ 0.040 + 30 mm vaty, λ 0.040 | 0.244 |
| Podlaha pod schody | 200 mm vaty, λ 0.040 | 0.187 |

Povrchové odpory: stěny 0,13 + 0,04; střecha 0,10 + 0,04; podlaha mezi vytápěným a nevytápěným vzduchem 0,17 + 0,17 m²·K/W. Nad vodorovným podhledem se konzervativně předpokládá studená větraná dutina; izolace mezi krokvemi nad touto dutinou se proto nepřičítá. Tepelná přirážka ΔU se vztahuje na plochu včetně otvorů, nikoli pouze neprůsvitné konstrukce; i u podlahy zůstává vztažena k rozdílu místnost–venek (35 K, v koupelně 40 K) v citlivostních případech s teplejším suterénem.

## 3. Celková bilance

Prostup Q = A·U·ΔT; větrání Q = 0,34·q·(1−η)·ΔT; infiltrace Q = 0,34·n·V·ΔT. Hodnota 0,34 má jednotku Wh/(m³·K). Odvodní průtoky nejsou k přívodním přičteny podruhé. Ztráta větráním se přiřazuje přívodním místnostem, odkud přestupuje vzduch do odvodních místností.

| Složka | Plocha [m²] | Ztráta [W] |
|---|---:|---:|
| Obvodové stěny bez otvorů | 150.94 | 1028 |
| Okna | 13.91 | 586 |
| Vstupní dveře | 2.45 | 103 |
| Šikmé části střechy | 70.86 | 329 |
| Vodorovný podhled | 21.22 | 193 |
| Běžná podlaha nad suterénem | 75.67 | 653 |
| Podlaha pod schody | 2.90 | 19 |
| Tepelné mosty | — | 594 |
| Infiltrace | — | 513 |
| Řízené větrání po rekuperaci | — | 657 |
| Dohřev přestupního vzduchu v koupelně | — | 102 |
| **Celkem** | | **4777** |

Zaokrouhlené řádky se mohou od celku lišit o jednotky wattů.

## 4. Orientační rozdělení po místnostech

Plochy otvorů jsou převzaty z konstrukčních otvorů, nikoli z rozměru dveřního křídla. Obvodové plochy se přiřazují podle polohy místností. Zbývající pruhy pod vnitřním zdivem a u vnějších líců se přiřazují nejbližší místnosti na síti nejvýše 100 mm. Schodiště patří chodbám. Tím jsou zahrnuty i konstrukce mimo čisté podlahové polygony a součet odpovídá celé obálce. Síť ovlivňuje pouze rozdělení mezi místnosti, nikoli celkovou ztrátu. Koupelna má 25 °C, ostatní prostory 20 °C. Přestupy do sousedních místností se přičtou koupelně a jako stejné zisky odečtou sousedním prostorům; součet domu se jimi nezvyšuje. Pro vnitřní konstrukce se konzervativně uvažuje U ≤1,0 u 300mm pórobetonu, 2,5 u SDK včetně dveří a 1,2 W/(m²·K) u horního stropu. Dohřev 60 m³/h přestupního vzduchu z 20 na 25 °C je 102 W. Dodatečné zpětné získání tepla z teplejšího odtahu se ve prospěch bilance nezapočítává.

| Místnost | Čistá podlaha [m²] | Stěna bez otvorů [m²] | Okna [m²] | Ztráta [W] |
|---|---:|---:|---:|---:|
| 0.01 Pokoj 1 | 12.86 | 20.79 | 2.59 | 617 |
| 0.02 Pokoj 2 | 12.86 | 20.79 | 2.59 | 617 |
| 0.03 Pokoj 3 | 15.78 | 25.02 | 2.18 | 657 |
| 0.04 Chodba | 16.27 | 20.96 | 0.00 | 518 |
| 0.05 Koupelna | 3.41 | 6.35 | 0.36 | 384 |
| 1.01 Obývací pokoj + KK | 52.82 | 46.17 | 6.19 | 1699 |
| 1.02 Zachod | 1.20 | 0.00 | 0.00 | 18 |
| 1.03 Chodba | 6.47 | 10.86 | 0.00 | 267 |

Čistá plocha chodby 0.04 v tabulce nezahrnuje samostatnou dřevěnou podlahu pod schody; její konstrukce je přesto zahrnuta do ztráty této chodby.

## 5. Kontrola zařízení

Každá přízemní místnost včetně chodby 0.04 má vlastní FCU. Horní chodba 1.03 se bilančně přičítá přízemní chodbě, odkud se podle návrhové koncepce vytápí přirozeným prouděním otevřeným schodištěm. Vnitřní WC 1.02 se temperuje z okolních místností; jeho malá ztráta je připsána obývacímu pokoji. Koupelna používá Reverso BT400; přepočet jeho vlastních referenčních dat na 40/35/25 °C je ve VYT-03.

| FCU | Vlastní místnost [W] | Podíl společných prostor [W] | Rozpočtový výkon [W] | Max. katalog 45/40/20 [W] | Voda při ΔT 5 K [l/h] |
|---|---:|---:|---:|---:|---:|
| 0.01, SL 600 DC | 617 | 0 | 617 | 3020 | 106 |
| 0.02, SL 600 DC | 617 | 0 | 617 | 3020 | 106 |
| 0.03, SL 600 DC | 657 | 0 | 657 | 3020 | 113 |
| 0.04, SL 600 DC | 518 | 267 | 785 | 3020 | 135 |
| 0.05, Reverso BT400 | 384 | 0 | 384 | nedoložen | 66 |
| 1.01, SL 1000 DC | 1699 | 18 | 1717 | 4320 | 295 |

Uvedené maximální výkony IVAR jsou referenční při 45/40/20 °C; Reverso BT400 se v této tabulce neodhaduje. List IVAR však nedokládá tyto výkony při nejnižších otáčkách. Nelze je poměrově přepočítat podle průtoku vzduchu ani tím prohlásit splnění hlukového cíle. Uvedené průtoky vody jsou orientační potřeby místností při 5 K; obtok musí nadále zajistit minimální průtok zdrojem a při chlazení mohou být potřeby jiné.

Mitsubishi Electric PUZ-SWM80YAA + ERSF-YM9E má podle výkonové tabulky při A−15/W40 **7,00 kW**. Proti odhadu 4.78 kW zbývá **2.22 kW**. Jde o tabulkový maximální provoz, nikoli doložený tichý režim; skutečné podmínky instalace výkon ovlivňují. Výkonová třída 8 kW je vztažena k A2/W35; referenční A7/W35 je 6 kW. Tepelné čerpadlo pro základní zjednodušený případ vychází s rezervou; nezbývá tím automaticky rezerva na souběžný ohřev TV. Soustava využívá prioritu TV a vestavěný elektrický dohřev, jejich provozní podíl však tato ustálená bilance nestanovuje.

## 6. Citlivost výsledku

Každý řádek mění jen uvedený předpoklad vůči hlavnímu případu; kombinovaný případ mění účinnost na 65 %, infiltraci na 0,20 h⁻¹, ΔU na 0,10 a λ izolací zvyšuje o 10 %. Nejde o pravděpodobnostní interval ani o vzájemně současně platné výsledky.

| Případ | Ztráta [kW] |
|---|---:|
| Suterén -15 °C | 4.78 |
| Suterén +0 °C | 4.49 |
| Suterén +5 °C | 4.40 |
| Suterén +10 °C | 4.30 |
| Boost 300 m³/h | 4.97 |
| Rekuperace pouze 65 % | 5.12 |
| Infiltrace 0,20 h⁻¹ | 5.29 |
| Tepelné mosty ΔU = 0,10 | 5.37 |
| Vodivosti izolací +10 % | 4.97 |
| Kombinovaný nepříznivý případ | 6.42 |
| Bez zpětného získávání tepla | 6.98 |

## 7. Rozsah použití a podklady

Výpočet poskytuje podklad pro rozhodnutí o vytápění a zpřesnění projektu. Nevyčísluje letní chladicí zátěž, roční spotřebu, samostatný bod bivalence ani normovou tepelnou ztrátu místností. Pro konečné potvrzení je třeba ověřit zejména těsnost stavby, tepelné mosty, provedení a návrhové U skladeb, venkovní dveře, zimní čistou účinnost větrání včetně rozvodů v suterénu, výkon FCU při přijatelném hluku a dodržení zvolené koncepce přirozeného proudění do horní chodby a temperování vnitřního WC. Změny rozměrů a skladeb vyžadují přepočet.

- Stavební část dokumentace: půdorysy, řezy a skladby konstrukcí; část VZT: normální průtok 240 m³/h a referenční účinnost HERU 77 %.
