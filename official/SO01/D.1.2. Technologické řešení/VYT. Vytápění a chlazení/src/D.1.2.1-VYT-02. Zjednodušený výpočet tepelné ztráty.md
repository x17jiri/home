# D.1.2.1-VYT-02. Zjednodušený výpočet tepelné ztráty

**RD Lažánky – aktualizace 10. 12. 2026**

## 1. Hranice a metoda

Vytápěnou část tvoří 1.NP, obytné podkroví a S.05. Otevřené schodiště propojuje S.05 s chodbami 0.04 a 1.03. Uzavření pod schody skladbou SK7 se neuvažuje. S.01–S.04 jsou mimo vytápěnou obálku; oddělení S.05 tvoří dveře, zateplené stěny a podlaha. Garáž S.03 je propojena s S.04 volným otvorem.

Jde o ustálenou orientační bilanci pro kontrolu zařízení, nikoli normový výpočet ČSN EN 12831-1 ani průkaz PENB. Q = A·U·ΔT; infiltrace Q = 0,34·n·V·ΔT; větrání Q = 0,34·q·(1−η)·ΔT. Tepelné zisky se nezapočítávají.

| Předpoklad | Hodnota |
|---|---|
| Teplota místností / koupelny 0.05 | 20 / 25 °C |
| Venkovní teplota / zemina pod S.05 | −15 / 0 °C |
| Studená část suterénu, hlavní konzervativní případ | −15 °C |
| Větrání / zpětné získávání tepla | 240 m³/h / 77 % |
| Infiltrace / přirážka na mosty | 0,10 h⁻¹ / ΔU = 0,05 W/(m²·K) |
| Okna / dveře v tepelné obálce | Uw / Ud ≤ 1,20 W/(m²·K), včetně rámů |

Suterénní teplota je předpoklad, nikoli výsledek teplotní bilance. Tabulka citlivosti zahrnuje +5, 0 a další teploty studené části. Obvodové stěny S.05 jsou konzervativně celé vystaveny venkovní teplotě, i jejich zakopané části. U podlahy S.05 se nezapočítává příznivý odpor zeminy. Podlahy 1.NP nad S.05 ani schodišťový otvor nejsou druhým prostupem do studeného suterénu.

## 2. Zjednodušené součinitele prostupu

Hodnoty slouží výkonové bilanci. U stěn obytných podlaží se vynechává kladný odpor zdiva; u střechy se používá účinná vodivost 0,9λ vaty + 0,1λ dřeva (λ dřeva 0,18). Nad vodorovným podhledem se uvažuje studená dutina. V bilanci vnitřních stěn S.05 se konzervativně započítává pouze 100 mm souvislé vaty a vynechává 50 mm v ocelovém roštu. Posouzení skutečné skladby včetně roštu je samostatnou tepelnětechnickou kontrolou.

| Konstrukce | U [W/(m²·K)] |
|---|---:|
| Obvodová stěna obytných podlaží | 0.193 |
| Šikmá střecha | 0.132 |
| Vodorovný podhled | 0.260 |
| Podlaha 1.NP nad studeným suterénem | 0.244 |
| Obvodová stěna S.05, 120 mm XPS | 0.302 |
| Vnitřní stěna S.05 – konzervativní výkonová bilance | 0.340 |
| Podlaha S.05, 80 mm PIR + 20 mm suchý podlahový prvek | 0.263 |

## 3. Ztráty po místnostech

Plochy obytných podlaží jsou rozděleny podle čistých polygonů místností; zdivo a zbytkové pruhy připadnou nejbližší místnosti. Schodišťové otvory patří chodbám. S.05 je vymezena středy vnitřních a vnějšími líci obvodových stěn. Hrubý objem pro infiltraci zahrnuje konstrukce. Koupelně se přičítá dohřev přestupního vzduchu a přestup do sousedních 20°C místností; stejné vnitřní přestupy se sousedům odečtou, takže nezvyšují ztrátu domu dvakrát.

| Místnost | Čistá podlaha [m²] | Ztráta [W] |
|---|---:|---:|
| 0.01 | 12.86 | 617 |
| 0.02 | 12.86 | 617 |
| 0.03 | 15.78 | 657 |
| 0.04 | 12.47 | 380 |
| 0.05 | 3.41 | 383 |
| 1.01 | 52.82 | 1695 |
| 1.02 | 1.20 | 18 |
| 1.03 | 6.47 | 266 |
| S.05 | 10.89 | 732 |
| **Celkem** | | **5365** |

Čistá plocha podlahy neobsahuje otvory schodišť; jejich tepelná obálka se však neztrácí z bilance.

| Složka | Ztráta [W] |
|---|---:|
| Obvodové stěny | 1215 |
| Okna | 586 |
| Vstupní dveře | 103 |
| Šikmá střecha | 329 |
| Vodorovný podhled | 193 |
| Podlahy nad studeným suterénem a podlaha S.05 | 631 |
| Tepelné mosty | 656 |
| Infiltrace | 557 |
| Řízené větrání | 657 |
| Dohřev vzduchu koupelny | 102 |
| Stěny S.05 ke studeným místnostem | 166 |
| Dveře S.05 ke studeným místnostem | 169 |

## 4. Přiřazení těles

Čtyři SL600 obsluhují pokoje 0.01–0.03 a schodiště S.05; Reverso BT400 koupelnu a SL1000 obývací pokoj. Společná větev označená 0.04 má těleso fyzicky v S.05. Zahrnuje S.05 a obě chodby; předání tepla výše je navrženo přirozeným prouděním otevřeným schodištěm. Nejde o výpočet proudového pole. WC 1.02 se temperuje ze sousedních místností a jeho ztráta se přičítá obývacímu pokoji.

| Větev / FCU | Vlastní prostor [W] | Společné prostory [W] | Potřeba [W] | Voda při 5 K [l/h] |
|---|---:|---:|---:|---:|
| 0.01, SL 600 DC | 617 | 0 | 617 | 106 |
| 0.02, SL 600 DC | 617 | 0 | 617 | 106 |
| 0.03, SL 600 DC | 657 | 0 | 657 | 113 |
| S.05 (větev 0.04), SL 600 DC | 732 | 646 | 1378 | 237 |
| 0.05, Reverso BT400 | 383 | 0 | 383 | 66 |
| 1.01, SL 1000 DC | 1695 | 18 | 1713 | 295 |

LG THERMA V HU071MR U44 + HN091MR NK5: tabulkový maximální výkon při A−15/W40 je **5.83 kW**, proti této konzervativní bilanci zbývá **0.46 kW**. Provozní kontrolu s návrhovými λ a studenými místnostmi při +5 °C obsahuje VYT-03. Příprava TV má prioritu a její vliv na denní bilanci i elektrický dohřev se posuzují tamtéž.

## 5. Citlivost

| Změna proti hlavnímu případu | Ztráta [kW] |
|---|---:|
| Suterén -15 °C | 5.37 |
| Suterén +0 °C | 4.99 |
| Suterén +5 °C | 4.86 |
| Suterén +10 °C | 4.73 |
| Boost 300 m³/h | 5.56 |
| Rekuperace pouze 65 % | 5.71 |
| Infiltrace 0,20 h⁻¹ | 5.92 |
| Tepelné mosty ΔU = 0,10 | 6.02 |
| Vodivosti izolací +10 % | 5.59 |
| Kombinovaný nepříznivý případ | 7.14 |
| Bez zpětného získávání tepla | 7.56 |

Změny teplot suterénu se týkají jen studené části S.01–S.04. S.05 zůstává vytápěná a zemina pod její podlahou má ve všech případech 0 °C. Kombinovaná varianta mění rekuperaci na 65 %, infiltraci na 0,20 h⁻¹, ΔU na 0,10 a λ izolací o +10 %. Výsledek neprokazuje povrchové teploty a vlhkost v detailech, roční energii ani soulad celé budovy s PENB. Vnitřní dveře S.05 musejí být těsné, včetně prahu. Tepelné mosty a provedení izolací jsou samostatnou stavební kontrolou.
