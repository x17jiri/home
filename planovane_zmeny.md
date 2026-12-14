# Plánované změny domu

Interní seznam změn pro příští revizi projektu RD Lažánky. Podklady již byly předány zpracovatelům PENB a PBŘ. Střecha byla na pokyn stavebníka aktualizována 9. 12. 2026; propojení suterénu přes S.05 bylo zapracováno 10. 12. 2026. Tento soubor nepatří do vydávané dokumentace v `official`.

## Aktuální přijatý stav suterénu – 10. 12. 2026

Tento oddíl nahrazuje starší návrhy propojení suterénu níže; jejich hodnoty nejsou současným zadáním.

- Vytápěná S.05, studené S.01–S.04. S.05 oddělují dvě těsné dveře Ud ≤1,20 včetně rámů a prahů. S.03–S.04 zůstává volný otvor.
- Na studené straně S.05: 100 mm souvislé vaty +50 mm v CW roštu +12,5 mm SDK, bez studené parozábrany; návrat v S.04 po zahradní stěně až k mezeře u komína. Podlaha S.05: PIR80 +suchý prvek20 +hydro5 na společné desce.
- Nové suterénní schody 7 +8 výšek, ramena980, mezera240, podesta2200×1050. SK7 a šest dřevěných podpěr odstraněny; horní podesta má dva HEB180 s obkladem PROMATECT20015. Suterénní strop S.05 bez uličního dílu, HEB přední hrana y3,24.
- HERU v levém zahradním rohu S.05; společný SL600 pod horním ramenem S.05. Hydrobox, TV400l a buffer51l zůstávají v chodbě 0.04. Vodoměr v S.04 posunut zahradním směrem mimo dveře a předstěnu.
- Tepelná obálka S.05 není celkově uzavřený průkaz: viz [kontrola a plán B](s05_tepelna_obalka.md). Multipor60 ani silnější vnější XPS zatím nejsou zapracovány do geometrie. Nezaměnit plán B za vydané skladby.

## Změna střechy

Zapsáno **3. 12. 2026**, aktualizováno **9. 12. 2026**. Stav: **zapracovaná varianta na nový pokyn stavebníka**. Novým zpracovatelům PENB/PBŘ předat tuto revizi. Předchozí pokyn odložit změnu střechy je tímto nahrazen.

### Zamýšlená skladba

Pořadí od exteriéru do interiéru:

| Vrstva | Tloušťka a provedení |
| --- | --- |
| Střešní taška | 30 mm, ponechat stávající řešení krytiny |
| Latě | 40 mm, ponechat stávající řešení |
| Kontralatě a odvětrání pod krytinou | 60 mm, ponechat odvětranou mezeru |
| Difuzně otevřená pojistná hydroizolace | **pro clima SOLITEX MENTO 3000**, monolitická funkční vrstva TEEE, sd **0,05 m**; tloušťka podle výrobku |
| Dřevěný záklop | **24 mm**, místo dosavadní DHF/MDF desky |
| Minerální vata mezi krokvemi | **200 mm**, krokve ponechat ve stávajícím průřezu |
| Minerální vata pod krokvemi | **200 mm** |
| Vlhkostně proměnná parobrzda | **pro clima INTELLO**, mezi podkrokevní vatou a instalačním roštem |
| Prázdný instalační rošt | **40 mm, latě 40×60 mm, bez minerální vaty** |
| Sádrovláknitý podhled | **3 × 10 mm Fermacell**, celkem 30 mm |

Celkem **400 mm minerální vaty**, vše **vně INTELLO**. Nad dřevěným záklopem není přidaná izolace. Pro navazující tepelný návrh zachovat dosavadní požadavek λD ≤ 0,040 W/(m·K).

Odstranit OSB desku i dosavadní parobrzdu s pevným odporem. INTELLO bude souvislou vzduchotěsnou vrstvou se slepenými spoji a utěsněnými napojeními a prostupy. Dřevěný záklop tuto funkci nepřebírá. Dosavadní dvojitý SDK podhled nahradit třemi vrstvami sádrovláknitých desek.

Dne 4. 12. 2026 stavebník zvolil SOLITEX MENTO 3000 jako náhradu původně uvažované Sunflex Contact PRO a snížil tloušťku záklopu z 28 na 24 mm. Důvodem změny fólie je preference monolitické vodotěsnicí vrstvy před mikroporézní funkční vrstvou. [Technické údaje SOLITEX MENTO 3000](https://int.proclima.com/products/external-sealing/solitex-mento-3000/technical-specs) uvádějí použití na bednění, sd 0,05 m a vodotěsnost W1 před i po umělém stárnutí. Podnětem byl [průzkum trvanlivosti fólií DEK z roku 2012](https://cdn1.idek.cz/dek_cz/document/1971081623); nejde o doložení selhání konkrétní dnešní Sunflex Contact PRO.

### Akustický podklad DIN 4109-33

Stavebník uvádí jako akustické východisko střechy **DIN 4109-33**, konkrétně dodaný výřez **řádku 5**. Referenční detail uvádí:

- střešní krytinu, latě a kontralatě;
- mezikrokevní izolaci tloušťky **nejméně 200 mm**;
- laťování podhledu;
- **3 × 10 mm sádrovláknité desky GF**;
- **Rw = 59 dB, C = −4 dB, Ctr = −11 dB**.

Tato čísla patří k referenční skladbě z dodaného výřezu. Pro naši upravenou skladbu s dřevěným záklopem a další izolací je automaticky nepřebírat jako doložený výsledek. Při zapracování navázat na příslušné podmínky detailu, zejména provedení a upevnění podhledu, izolaci a napojení konstrukcí. Zachovat zvolený princip podhledu **3 × 10 mm sádrovlákna**.

### Zapracovaná geometrie – 9. 12. 2026

Výška hřebene, vnější roviny krytiny, okapové hrany i podlahy zůstávají zachovány. Skutečné tloušťky fólií jsou MENTO 0,45 mm a INTELLO 0,25 mm. Výšková změna podpor je přibližně −10,44 mm; světlá výška u vnitřního líce obvodové stěny vychází 1221,7 mm po změně roštu z 30 na 40 mm (před touto změnou 1234,0 mm; původní skladba 1232,4 mm). Fermacell je modelován třemi samostatnými 10mm vrstvami. Instalační mezera je prázdná. Latě 40×60 mm se mechanicky připojí ke krovu a každá vrstva desek přímo do latí šrouby Ø3,9×30/40/55 mm, s roztečí nejvýše 200 mm a počátečním zakotvením nejméně 20 mm. Referenční REI20 systému 2 HD 11 slouží pro porovnání; není automatickou klasifikací naší skladby.

Poslední experiment z 8. 12. 2026 měl 60 mm vaty nad 24mm záklopem, 200 +100 mm pod ním a 40 mm v instalační zóně. Tato zkouška ani dřívější varianty níže nejsou vlhkostním ověřením nyní zapracované skladby 200 +200 mm s prázdnou mezerou. Nová vlhkostní simulace v této revizi neproběhla. INTELLO se zachovává; test bez membrány nebyl návrhem jejího odstranění.

### Výsledky vlhkostního porovnání předchozí varianty

Dokončený experiment s INTELLO ze 3. 12. 2026 používá **28mm dřevěný záklop a Sunflex Contact PRO se sd 0,045 m**. Níže uvedené výsledky patří této předchozí variantě; změna na **24 mm a SOLITEX MENTO 3000 se sd 0,05 m zatím nebyla přepočítána**. Výpočet porovnává dva roky při vnitřní teplotě **25 °C v zimě a 20 °C v létě**, relativní vlhkosti **50 %** a dvou předpokladech difuzního odporu dřeva. Tyto zkušební teploty samy nemění provozní zadání v profesních zprávách.

| Podmínky | Pevná parobrzda sd = 20 m | INTELLO |
| --- | ---: | ---: |
| Typické počasí, maximum zadrženého kondenzátu | 5,1–6,4 g/m² | **0 g/m²** |
| Teplejší a vlhčí letní citlivost, maximum zadrženého kondenzátu | 14,9–21,2 g/m² | **0,7–1,5 g/m²** |

Jemnější síť dala v kontrolovaném horkém srpnu přibližně **1,9 g/m²**. Ve všech čtyřech ročních variantách se neobjevila zimní kondenzace; na konci června nezůstal kapalný kondenzát a celková zásoba vody mezi roky nerostla. Místní vlhkost dřevěného záklopu dosáhla přibližně **23 %**, při zimním zjemnění sítě **23,2 %**. Samostatná přibližně dvoutýdenní zkouška při −15 °C také nevedla ke kondenzaci.

Jde o porovnání v 1D modelu difuze a tepla. Nezahrnuje proudění netěsnostmi, déšť, 2D krokve a spoje, přerozdělování kapaliny ani růst plísní; Fermacell je zastoupen odpory bez vlastní vlhkostní akumulace. Hranice 25 % vlhkosti dřeva byla zvoleným srovnávacím kritériem, nikoliv doložením trvanlivosti konkrétního výrobku.

Podklady pro pozdější navázání:

- [Souhrnné porovnání a grafy v PDF](sandbox/roof-runs/timber-inner40-intello-20261203/timber-intello-results.pdf).
- [Číselné výsledky všech variant](sandbox/roof-runs/timber-inner40-intello-20261203/comparison.json).
- [Kontroly výpočtu, jemnější síť a mrazová epizoda](sandbox/roof-runs/timber-inner40-intello-20261203/numerical-checks.json).
- [Použité materiálové zdroje a křivka INTELLO](sandbox/roof-runs/timber-inner40-intello-20261203/sources.json).
- Podrobný postup a reprodukce jsou na konci [README.md](README.md), oddíl „INTELLO in the timber / 40 mm inner-wool roof (3 December 2026)“.

Dřívější test INTELLO měl OSB a DHF. Parobrzda se v něm v létě neotevírala dostatečně: nejnižší sd zůstalo kolem 4 m. V experimentu s 28mm dřevěným záklopem dosahuje při kritických vlhkých epizodách přibližně 0,25 m. Samostatně zkoušenou polohu parobrzdy uprostřed izolace nepoužít; v zimě vedla k přibližně 99% relativní vlhkosti u membrány.

### Koordinace zapracované revize

- [ ] Přepočítat vlhkostní chování aktuální skladby: **24mm záklop, MENTO 3000, 200 +200 mm vaty, INTELLO a prázdná 40mm instalační mezera**. Dosavadní číselné výsledky zachovat jako výsledky odlišných zkoušených variant.
- [x] Upravit model: MENTO 3000, 24mm záklop, 200 +200 mm izolace, samostatná INTELLO, prázdný 40mm instalační rošt a 3×10 mm Fermacell. Výšky a vnější střešní profil ověřeny.
- [x] Sjednotit SK1 modelu, SK3 v `skladby.md`, `vrstvy.md` a popis střechy v B.
- [ ] Zkoordinovat tíhu záklopu a podhledu, jejich kotvení a akustické provedení podle zvoleného detailu.
- [ ] Předat změnu zpracovateli **PENB** k aktualizaci skladby a tepelných parametrů včetně dřevěných prvků.
- [ ] Předat změnu zpracovateli **PBŘ**, zejména náhradu desek a podhledu, napojení a prostupy. Požární parametry dosavadního SDK podhledu automaticky nepřenášet na nové provedení.
- [x] Regenerovat dotčené výstupy revize 9. 12. 2026: AA/BB/CC, podkroví, krov, pohledy, sousední zástavba a kanalizační schéma; zpráva B, objemy VZT a výpočtové zprávy VYT-02 až VYT-05.

## Propojení suterénu s přízemím

Zapsáno **4. 12. 2026**. Stav: **varianta k prověření, dosud nerozhodnuto**. Záměrem je umožnit přímé schodišťové propojení suterénu s přízemím. Hlavní otázkou je tepelné oddělení těchto podlaží.

Stavebník navrhuje zvážit zvětšení vnější perimetrické izolace suterénu ze současných **100 na 120 mm**, s cílem dosáhnout na obvodových stěnách **U ≤ 0,30 W/(m²·K)**. Prověřit, zda pak lze suterén nebo jeho propojenou část zahrnout do tepelné obálky domu a **omezit či vypustit dodatečnou tepelnou izolaci mezi suterénem a přízemím**. Jde o předpoklad k výpočtu a koordinaci, nikoliv o potvrzené splnění předpisů.

### Tepelné a energetické podmínky

**Upřesnění stavebníka 9. 12. 2026:** S.05 může být zateplená schodišťová místnost otevřená do přízemí, ale **bez radiátoru, FCU, jiného otopného prvku a bez požadavku udržovat cílovou teplotu**. Nižší, volně se ustalující teplota je přijatelná. Nezavádět aktivní vytápění suterénu jen kvůli zvolenému zařazení v PENB. Prověřovaná varianta má tepelně izolační dveře až ve stávajících otvorech mezi místnostmi suterénu S.05–S.04 a S.05–S.02, nikoli na rameni nebo mezipodestě schodiště. Jde o otvory v úrovni suterénní podlahy. Ostatní suterénní místnosti včetně garáže zůstávají nevytápěné. Tato varianta dosud není schválena k provedení; samotný souhlas se zateplením není pokynem měnit model.

Přenos tepla otevřeným schodištěm bude součástí výpočtu; nelze předpokládat nulový tepelný tok ani bez výpočtu označit S.05 za vytápěnou místnost s teplotou obytného podlaží. Energetické zařazení a průběh tepelné obálky se musí opírat o skutečné propojení, izolace a výslednou teplotu. Teprve výpočet určí, zda lze navrhované propojení splnit bez otopného prvku a bez uzávěru na schodišti.

Samotných 120 mm izolace ani dosažení cílového U stěny nerozhoduje o potřebě izolace stropu. Rozhodující bude vymezení teplotních zón a teplosměnné obálky, zamýšlená teplota suterénu a posouzení celé soustavy konstrukcí. Při různých návrhových teplotách mohou zůstat požadavky i na vnitřní dělicí konstrukce. Vyhodnotit podle aktuálních pravidel pro PENB a tepelné ochrany budov; nepovažovat otevřené schodiště samo o sobě za splnění těchto podmínek.

Při uvažované vodivosti λ = 0,040 W/(m·K) má samotná 120mm izolace tepelný odpor **R = 3,0 m²·K/W**. Výsledné U závisí také na návrhové vodivosti konkrétního výrobku, 300mm betonem vyplněném bednění, dalších vrstvách a detailech; **U ≤ 0,30 zatím není doloženo**. Konstrukce přilehlé k zemině a jejich tepelné ztráty posoudit se zohledněním zeminy a geometrie suterénu.

Podklady pro pozdější posouzení: [vyhláška 264/2020 Sb. o energetické náročnosti budov](https://www.zakonyprolidi.cz/cs/2020-264) a [ČSN 73 0540-2 vydání 2025 v katalogu ČAS](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=520674).

### Varianta S.04 + S.05 – předběžná studie 9. 12. 2026

Nově prověřit společný oddělený prostor **S.04 + S.05, přibližně 20,54 m²**. Otevírá se do přízemí schodištěm; požadavek stavebníka zůstává **bez otopného prvku a bez udržované teploty**. S.01, S.02 a garáž S.03 zůstávají oddělené. Varianta je pouze k rozhodnutí, model a oficiální dokumentace se nemění.

Tepelná hranice uvnitř suterénu by vedla podél stěny S.03–S.04 a podél zahradní dělicí stěny nad oběma místnostmi (k S.01/S.02). Stěna S.04–S.05 by se nezateplovala. Dveře na hranici prostoru: stávající dveře S.03–S.04 a nový uzávěr ve stávajícím otvoru S.02–S.05; přímý otvor S.04–S.05 zůstává uvnitř společného prostoru. Dveře řešit tepelně izolačně a těsně, včetně návaznosti ostění; větrání garáže nesmí vést přes tento prostor.

**Rozměrový odhad izolace:** pro konzervativní porovnání použito U ≤ 0,30 W/(m²·K), bez závěru o povinném zařazení zóny. Stěna 300 mm uvažována jako plný beton s λ = 2,3 W/(m·K), vnitřní povrchové odpory 0,13 + 0,13 m²·K/W, návrhová λ Multiporu 0,047 W/(m·K). Rovinné U: 100 mm → 0,397; 120 mm → 0,340; 140 mm → 0,297; 160 mm → 0,264 W/(m²·K). Nezapočtena pomoc omítek/malty, ale ani tepelné mosty a kotvení. **Koncepčně doporučeno 160 mm Multipor**, 140 mm je jen těsně na cíli. Výpočetní vstupy a výsledky: `build/house2/basement_stair_insulation.json`.

Izolaci přednostně umístit na studené strany stěn v S.03/S.01/S.02, aby stěny zůstaly teplejší a neubyla šířka S.04/S.05 a schodiště. Při izolaci na straně S.04/S.05 použít celoplošně lepený kapilárně aktivní minerální systém, bez vzduchových dutin a bez dodatečné PE/Al parozábrany; systémová minerální povrchová úprava s difúzně otevřeným nátěrem. Kapilární aktivita ani nízké μ nejsou průkazem nulové kondenzace. Skladbu ověřit pro očekávané teploty a vlhkosti; materiál nenahrazuje hydroizolaci a ochranu proti vzlínání.

Aktuální konstanta `EXTERIOR_XPS_INSULATION_THICKNESS` již činí **120 mm**, nikoli historických 100 mm v prvním odstavci této kapitoly. Pro vnější stěnu s 300 mm betonu (λ 2,3) a XPS λ 0,040 vychází jednoduché rovinné U: 120 mm → 0,303; 140 mm → 0,263; 160 mm → 0,233 W/(m²·K). Nejde o finální výpočet konstrukce v zemině. Přednost má vnější zateplení; na tyto stěny automaticky nepřidávat dalších 160 mm zevnitř. Podlaha místností na terénu nadále nemá tepelnou izolaci a potřebuje vlastní návrh; ověřit také venkovní vstupní dveře S.04, návaznost na sokl a stavební detaily.

Podklady k materiálu: Xella, **Multipor – Vnitřní zateplení, vydání 03/2025**, str. 5–8 a 12: λD 0,043 / návrhová λ 0,047 W/(m·K), μ 3, A1, plnoplošné lepení a posouzení celé skladby. [Systémové pracovní postupy Xella](https://www.xella.cz/cs_CZ/pracovni-postupy-multipor). Alternativní klasické kalciumsilikátové klimatické desky mají zpravidla vyšší λ; konkrétní [Calsitherm](https://www.ebk.cz/wp-content/uploads/2024/01/klimaplatte-materialovy-list-ebk.pdf) uvádí návrhovou λ 0,066 W/(m·K), proto nejsou tloušťkově zaměnitelné s Multiporem.

### Orientační výměra vnitřní izolace S.04 + S.05 – 9. 12. 2026

Výměra pro izolaci na studených stranách dělicích stěn, ověřená proti geometrii aktuálního `house2.ifc`; bez úprav modelu. Výška od hotové podlahy k nosnému stropu 2,30 m (konzervativně neodečtena 15mm rezerva omítky). Oba otvory mají stavební rozměr 1,00 × 2,05 m.

| Hranice | Délka | Hrubá plocha | Odečet otvoru | Čistá plocha |
|---|---:|---:|---:|---:|
| S.03–S.04, ze strany garáže | 4,95 m | 11,385 m² | 2,05 m² | 9,335 m² |
| K S.01/S.02, ze strany zahradních místností | 4,45 m | 10,235 m² | 2,05 m² | 8,185 m² |
| **Celkem** | **9,40 m** | **21,620 m²** | **4,10 m²** | **17,520 m²** |

Délka zahradní hranice zahrnuje návaznost nad stěnou S.03–S.04 a odečítá průnik příčky S.01–S.02. Po přidání 10 % na prořezy vychází 19,27 m² hlavních desek; přibližně 84 kusů 600 × 390 mm po zaokrouhlení na čtyřkusová balení. Pro ostění a místní návaznosti předběžně připočíst 1–2 m² tenčích desek; rozsah tepelných mostů není tímto detailně vyřešen. **Rozpočtově celkem přibližně 20–22 m².** Vnější stěny již mají vlastní XPS; stěna mezi S.04 a S.05 se nezatepluje.

Pro 160mm Multipor zobrazuje [PRO-DOMA](https://www.pro-doma.cz/deska-tep-izol-multipor-160-160x390x600-42-md) 327,06 Kč/ks s DPH, tedy přibližně 1 398 Kč/m². [E-shop Xella](https://eshop.ytong.cz/multipor-160-4ks.html) uvádí 1 510,08 Kč s DPH za čtyřkusový paket, přibližně 1 613 Kč/m². **Předběžný rozpočet desek 30–36 tisíc Kč s DPH**, včetně orientační rezervy na menší tloušťky do ostění. Lepidlo, výztužná vrstva, finální povrch, práce, doprava, izolační dveře a případné zateplení podlahy nejsou zahrnuty. Jde o veřejně zobrazené ceny, nikoli nabídku dodavatele. Výpočet: `build/house2/basement_stair_insulation_takeoff.json`.

**Doplnění k průniku stěny S.01–S.02:** tato 300mm betonem vyplněná stěna přerušuje izolaci zahradní hranice přímo za komínem (x = 4,22–4,52 m). Samotné zateplení dostupných ploch z místností S.01/S.02 tedy nezajišťuje souvislou izolaci; předchozí výměra není důkazem vyřešení tohoto tepelného mostu. Koncepční řešení je vrátit izolaci na oba líce stěny S.01–S.02 směrem do zahradních místností. Pro studii lze porovnat návraty délky 0,6–1,0 m; tloušťku a délku určit podle 2D teplotního pole, tepelných toků a vlhkostních podmínek, nikoli převzetím rovinného U. Nejde o schválený detail ani normové předepsání těchto délek. Při výšce 2,30 m přibude na obou lících čistá plocha 2,76–4,60 m²; tuto plochu přičíst k dosavadní výměře, není zahrnuta do rozpočtových 20–22 m². Komínové mezery se tímto řešením nevyplňují.

### Varianta celý suterén kromě garáže při 20 °C – studie 9. 12. 2026

Pouze porovnání, nikoli přijatá změna modelu nebo oficiální dokumentace. S.01/S.02/S.04/S.05 mají 45,82 m² čisté plochy, přibližně 57,79 m² obálkového půdorysu včetně konstrukcí. Uvažováno 20 °C v těchto místnostech, venku −15 °C, garáž +5 °C; nahoře stávající teploty (20 °C, koupelna 25 °C). Na hranici garáže se předpokládá 160mm Multipor a oboje dveře U = 1,7 W/(m²·K); nejde o stav současného modelu bez úprav. Budoucí dveře na schodišti nejsou započteny. Pro případné budoucí dveře musí existovat samostatné vyhovující stavební řešení.

Nově přepočtené horní části domu: s celým suterénem +5 °C přibližně 4,50 kW; po převedení podlah nad nově vytápěnými místnostmi na vnitřní konstrukce, při zachování garáže +5 °C, přibližně 4,28 kW. Neodečítá se tedy celá dřívější ztráta podlahou, část nad garáží zůstává.

| Případ | Ztráta nově vytápěného suterénu | Celý dům | Zvýšení proti stávajícímu suterénu +5 °C |
|---|---:|---:|---:|
| Nynější podlaha bez izolace, střední předpoklady | 1,88 kW | 6,15 kW | 1,65 kW |
| Podlaha doplněná 100 mm EPS, střední předpoklady | 1,55 kW | 5,83 kW | 1,33 kW |

Při změně předpokládané zeminy, roční venkovní teploty, vlivu podzemní vody a dodatečné výměny venkovního vzduchu vychází bez izolace podlahy suterén 1,46–2,42 kW a dům 5,73–6,70 kW. S 100mm EPS v podlaze dům 5,53–6,18 kW. Jedná se o rozsah zvolených citlivostních scénářů, nikoli statistický interval nebo zaručenou mez. Případ 100mm EPS neřeší stavební proveditelnost ani změnu výšek podlah/schodů.

Zemina zahrnuta zjednodušením vztahů pro vytápěný suterén podle ISO 13370, s průměrnou hloubkou podle délky obvodu; částečně vytápěný L-půdorys není řešen sdruženým modelem s garáží. Střední předpoklady: λ zeminy 2 W/(m·K), roční venkovní průměr 9 °C, sezónní faktor 1,45 převzatý jako výslovný předběžný předpoklad, dodatečná výměna vzduchu 0,3 h⁻¹ bez rekuperace; alternativy 0,1/0,5 h⁻¹. Nejde o normový návrh větrání skladů ani konečný výpočet ČSN EN 12831. Ekvivalentní U se zeminou není U samotné skladby pro porovnání s limitem konstrukce. Neizolovanou podlahu nelze považovat za tepelně vyhovující pouhým přejmenováním prostoru na vytápěný.

LG HU071MR má při A−15/W40 tabulkové maximum 5,83 kW včetně odmrazování. Bez podlahové izolace je ve středním scénáři schodek přibližně 0,32 kW před ohřevem TV; stávající řízený dohřev 3 kW má bilančně dostatečný výkon, ale není řešen časový souběh priorit a TV. Při A−15/W45 výkon klesá na 5,66 kW. Chodbový SL600 při 40/35/20 má předběžný odhad 0,93 / 1,68 / 2,34 kW (minimum / střed / maximum); maximum odvozeno z katalogových 3,02 kW při 45/40/20. Střední potřeba chodeb a suterénu by činila přibližně 2,49 kW, po přidání 100mm EPS 2,16 kW. Toto porovnání není průkaz dopravy tepla: přirozené proudění od FCU v přízemí nezajišťuje 20 °C v místnostech o patro níže, zvláště za zavřenými dveřmi. Pro takto udržovaných 20 °C by bylo potřeba skutečné řešení předávání tepla do suterénu.

Výsledky a úplné předpoklady: `build/house2/basement_heating_study.json`; opakovatelný pracovní výpočet `build/house2/basement_heating_study.py` (spouštět z kořene projektu s `PYTHONPATH=.`). Základní kontrola součtů bilance a poklesu ztrát po izolaci podlahy provedena. Zdroj výkonů: [LG – R32 Split](https://www.lg.com/content/dam/channel/wcms/uk/business/download/airsolution/THERMA%20V%20%28AWHP%29%20R32%20Split%20and%20R410A%20Split%20leaflet_20240521_140316_.pdf), [IVAR SL DC](https://www.ivarcs.cz/storage/Folder_File/82001-84000/360054f7-d649-40dc-bfc5-9bfc64f13a35_file_cstl-ivar-sl-fancoil.pdf). Nižší návrhová teplota přirozeně temperovaného suterénu zůstává možnou variantou k prověření, nikoli zatím uzavřeným normovým zařazením.

### Výpočet tepelné vazby u komína a izolace podlahy – 9. 12. 2026

Pracovní výpočet `basement_chimney_bridge.py`, výstupy `build/house2/basement_chimney_bridge.json` a `.png`. Stacionární 2D řešení v půdorysném řezu zahrnuje nejen průnik stěny S.01–S.02 do zahradní příčné stěny, ale i blízké napojení stěny garáže S.03–S.04, jehož osa je 500 mm od osy prvního průniku. Všechny stěny 300 mm jsou pro studii nahrazeny homogenním betonem λ = 2,3 W/(m·K). Na studených stranách 160 mm Multipor λ = 0,047 W/(m·K). Komín není započítán jako zdroj tepla ani jako materiál spojený se stěnou. Rezerva 50 mm za komínem zůstává volná.

V zimním porovnání uloženy teploty S.04 20 °C, S.01/S.02/garáž shodně 5 °C; pro citlivost i 0/−5 °C. Tyto teploty nejsou předpovědí skutečné rovnováhy nevytápěných místností. Pro tepelný tok použito Rsi = 0,13 na obou stranách; pro konzervativní porovnání povrchových teplot Rsi = 0,25 na teplých plochách a 0,13 na studených. Nejhorší přístup vzduchu za komínem navíc porovnán s místním Rsi = 0,50. Nejde o měření přestupu tepla v reálné 50mm mezeře.

| Varianta návratů | Minimum za komínem, 20/5 °C | Minimum všech teplých povrchů v modelu, 20/5 °C | Minimum za komínem, 20/0 °C | Přidaná čistá plocha návratů |
|---|---:|---:|---:|---:|
| Bez návratů | 14,57 °C | 14,21 °C | 12,76 °C | 0 m² |
| 50 mm, délka 0,6 m, oba líce stěny S.01–S.02 | 15,12 °C | 14,60 °C | 13,49 °C | 2,76 m² |
| 100 mm, délka 0,6 m, oba líce stěny S.01–S.02 | 15,21 °C | 14,68 °C | 13,62 °C | 2,76 m² |
| 50 mm, délka 1,0 m, oba líce stěny S.01–S.02 | 15,23 °C | 14,69 °C | 13,65 °C | 4,60 m² |
| 50 mm, délka 0,6 m, návraty u obou napojení | 15,81 °C | 15,53 °C | 14,42 °C | 5,52 m² |
| 100 mm, délka 1,0 m, návraty u obou napojení | 16,44 °C | 16,18 °C | 15,25 °C | 9,20 m² |

„Obě napojení“ znamenají oba líce stěny S.01–S.02 směrem do zahradních místností a dále oba studené líce zahradní příčné stěny směrem do S.01 a garáže od napojení stěny S.03–S.04. Délky návratů jsou měřeny od původního líce betonové stěny, nikoli od hotového líce hlavní izolace. Tloušťky v tabulce jsou výpočetní varianty, nikoli potvrzená objednací skladba. Nejde o zásah do nosných stěn.

Samotné přidání neizolované stěny S.01–S.02 zvětšuje měrný tok tohoto detailu přibližně o **0,777 W/(m·K)** proti shodné geometrii bez této odbočky; přes výšku 2,30 m jde při 20/5 °C o **26,8 W**, při 20/0 °C o 35,7 W. Toto je přírůstek proti konkrétní porovnávací geometrii, nikoli automaticky normový ψ z vnějších rozměrů k přímému porovnání s tabulkou vnějších stěn. U variant s upraveným napojením garáže se porovnávací geometrie upravuje shodně. Malý energetický vliv neznamená automaticky přijatelné povrchové podmínky nebo splnění souhrnné výjimky 2 % pro PENB.

Při vzduchu 20 °C vychází jednoduchý kritický povrch pro 80% povrchovou RH na **12,62 °C při prostorové RH 50 %**, **15,43 °C při RH 60 %** a 17,86 °C při RH 70 %. Bez návratů odpovídá 14,57 °C za komínem povrchové RH asi 70,5 % / 84,6 % při prostorové RH 50 % / 60 %. S místním Rsi = 0,50 může povrch za komínem při 20/5 °C klesnout na **13,66 °C**. Variantu bez návratů nelze z těchto výsledků označit za obecně vyhovující pro 60% RH a libovolnou teplotu studených místností. Ani návraty pouze u S.01–S.02 neposkytují v tomto scénáři dostatečnou rezervu. U všech variant je třeba odlišit dlouhodobý vlhkostní režim od krátké teplotní špičky.

Ověření numeriky: homogenní stěna a dvouvrstvá stěna souhlasí s analytickým prostupem, kontrola maxima/minima a správného přiřazení teplých/studených líců, uzavření tepelné bilance každého řešení. Zjemnění 10 → 5 mm mění přídavný tok nejvýše asi 0,2 % a teplotu za komínem při 20/5 °C nejvýše 0,015 K; zvětšení vzdálenosti řezných hranic 2 → 3 m mění teplotu asi 0,00033 K. **Nejde o certifikovaný program/protokol ISO 10211, konečný normový průkaz ani dynamickou vlhkostní simulaci.** Nezahrnuty 3D vlivy podlahy/stropu, proudění vzduchu kolem komína, přesná struktura bednění a normové bezpečnostní přirážky. Model ani oficiální dokumentace nezměněny.

**Podlaha na zemině:** tabulka vydání ČSN 73 0540-2:2025 uvádí pro vytápěný prostor běžně požadované U ≤ 0,45 a doporučené U ≤ 0,30 W/(m²·K), nikoli obecný předpis 120 mm EPS. Celkové PENB může vyžadovat lepší úroveň. Podklad: [Šubrt – porovnání normy 2011/2025, tabulka na str. 10 PDF](https://defektybudov.vstecb.cz/wp-content/uploads/2025/11/01-DefektyBudov_2025-Subrt-WEB.pdf#page=10).

Orientační výpočet pouze vrstev podlahy, **bez odporu zeminy**: Rsi 0,17; potěr 65 mm / λ 1,4; hydroizolace 5 mm / λ 0,17; beton 150 mm / λ 2,3; na straně zeminy Rse 0. Návrhová λ EPS = 0,039 × 1,03 = 0,04017 W/(m·K). U = 1 / (0,31106 + d_EPS/0,04017). Bez přirážek za kotvy a lokální mosty.

| Přidaný EPS | U samotné skladby |
|---|---:|
| 0 mm | 3,215 W/(m²·K) |
| 60 mm | 0,554 W/(m²·K) |
| 80 mm | 0,434 W/(m²·K) |
| 100 mm | 0,357 W/(m²·K) |
| 120 mm | 0,303 W/(m²·K) |
| 130 mm | 0,282 W/(m²·K) |

Čistě rovinně tedy přibližně 80 mm pro 0,45, pro striktní 0,30 nejméně 122 mm → obvykle 130 mm s těmito předpoklady. Jiný konkrétní EPS může mít jinou potřebnou tloušťku. Přidání EPS není vyřešeno stavebně: vyžaduje místo ve skladbě, kontrolu světlé výšky, dveří a schodů. Pokud budou pouze S.04/S.05 součástí podmíněné tepelné obálky, jejich podlahy na zemině se tím automaticky z posouzení nevyjímají; dřívější otevřená otázka zařazení přirozeně temperovaného prostoru trvá.

### Varianta pouze S.05, izolace na straně S.05 – 10. 12. 2026

Nově zvažovaná varianta stavebníka: do propojeného prostoru přízemí zahrnout pouze S.05, ostatní suterén ponechat oddělený a nevytápěný. Na stěny S.02–S.05 a S.04–S.05 celoplošně lepit 160 mm Multipor **ze strany S.05**, s difúzně otevřeným minerálním povrchem. Komín zůstává v S.04 mimo tento prostor. Vnější XPS obvodových stěn zůstává samostatnou vrstvou. Nejde o změnu modelu, oficiálních výkresů ani potvrzení normového teplotního zařazení S.05.

Při stejných konzervativních předpokladech jako dříve vychází rovinné U přibližně 0,264 W/(m²·K). Čistá plocha dvou stěn po odečtu obou otvorů 1,00 × 2,05 m činí **12,345 m²**; rozpočtová objednací plocha přibližně **15–16 m²** po rezervě na prořezy a tenčí desky ostění (bez detailního řešení spojů). Nynější čistá šířka S.05 2,20 m se zmenší na **2,04 m**, hloubka 4,95 m na **4,79 m**, bez povrchových vrstev.

Důležitý skutečný střet: dva dřevěné sloupky podesty `1.1` a `2.1` mají x = 6,27–6,39 m a leží v plánovaném pásu izolace x = 6,27–6,43 m. Nesmí se automaticky předpokládat provedení celoplošně lepeného systému přes dřevo; navrhnout návaznost nebo změnu polohy/konstrukčního řešení sloupků. Pro případné nové suterénní schody neposkytuje šířka 2,04 m prostor na dvě ramena šířek 1,15 + 1,00 m vedle sebe; jejich geometrie dosud není navržena. Nelze zatím prohlásit, že zbývá pouze tepelný most podlahy: řešit také napojení na strop a stávající vnější izolaci, otvory, sokl a prostupy podpor. Podlaha na zemině i vlhkost rozhraní Multipor–beton zůstávají předmětem návrhu. Výpočet plochy: `build/house2/basement_s05_lining.json`.

### S.04 + S.05 při 15 °C, studené místnosti 5 °C – 10. 12. 2026

Na žádost stavebníka znovu posouzena původní varianta s **160mm Multiporem na studených lících**: zahradní stěna ze S.01/S.02 a stěna S.03–S.04 ze strany garáže. S.04/S.05 uvažovány při 15 °C; S.01/S.02/garáž při 5 °C. Žádné teplostranné obložení ani komínový box; mezery u komína zůstávají volné. Bez změny modelu a oficiálních dokumentů.

Výsledky jsou přesným teplotním přepočtem stejného ověřeného **lineárního** stacionárního 2D modelu: T = 5 + 10·f, zatímco dříve T = 5 + 15·f; měrné toky jsou úměrné rozdílu teplot. Není zapotřebí znovu generovat IFC nebo řešit celý soubor sítí. Příkaz `.venv-pdf/bin/python basement_chimney_bridge.py --warm 15 --cold 5`, výstup `build/house2/basement_chimney_bridge_15_5.json`. Původní výsledky 20/5 zachovány. Kontrola rekonstrukce původních teplot provedena.

| Varianta | Minimum za komínem | Minimum teplých povrchů u obou napojení | Povrchová RH v nejchladnějším místě při prostorové RH 60 % |
|---|---:|---:|---:|
| Bez návratů | 11,38 °C | 11,14 °C | 77,2 % |
| Návraty 50 mm × 0,6 m pouze na oba líce stěny S.01–S.02 | 11,74 °C | 11,40 °C | 75,9 % |
| Návraty 50 mm × 0,6 m u obou napojení | 12,21 °C | 12,02 °C | 72,9 % |
| Návraty 100 mm × 1,0 m u obou napojení | 12,63 °C | 12,45 °C | 70,8 % |

U rovinné souvisle zateplené stěny vychází teplý povrch přibližně 14,36 °C. Přídavný tok způsobený samotným průnikem stěny S.01–S.02 bez návratů se sníží z 26,8 na **17,9 W** přes výšku 2,30 m. Při zhoršeném přestupu za komínem Rsi = 0,50 klesá povrch na **10,77 °C**, při RH 60 % zde vychází povrchová RH **79,1 %**; rezerva je malá. V běžném povrchovém modelu zůstává Rsi = 0,25 na teplých a 0,13 na studených lících.

Pro vzduch 15 °C je prostý kritický povrch pro 80% povrchovou RH **7,90 °C při prostorové RH 50 %**, **10,60 °C při 60 %**, **12,94 °C při 70 %**. Bez návratů tedy při zadaných 15/5 °C a RH 60 % výsledek nepřekračuje tento zjednodušený práh, avšak při RH 70 % již ano. Nejde o konečný normový průkaz s bezpečnostními přirážkami, posouzení všech podlahových/stropních vazeb ani vlhkosti uvnitř skladby.

**Teplota a vlhkost nejsou nezávislé při přenosu vzduchu z přízemí.** Pokud se vzduch z 20 °C / RH 40 % pouze ochladí na 15 °C, má RH 54,8 % a na nejchladnějším povrchu bez návratů přibližně 70,6 %. Pro původních 20 °C / RH 50 % vychází při 15 °C RH **68,6 %** a povrchová RH **88,2 %** (za komínem 86,8 %, při horším přestupu 90,4 %). Pro 20 °C / RH 60 % se při 15 °C dosáhne RH 82,3 % a na nejchladnějších místech by výpočet překročil nasycení. Tyto případy nejsou předpovědí skutečné infiltrace, větrání nebo vlhkosti domu. Samotné snížení teploty S.04/S.05 proto není zárukou zlepšení: příznivý výsledek 15/5 vyžaduje odpovídající skutečný obsah vodní páry, orientačně RH kolem 55–60 % při 15 °C pro použitý povrchový screening.

### Zvolená předstěna kolem S.05 – 10. 12. 2026

Stavebník zvolil levnější rozebíratelnou minerální předstěnu místo lepeného Multiporu. **Zapracováno do modelu a půdorysu suterénu:**

- v S.04 celý pravý líc stěny S.04–S.05;
- v S.04 zahradní stěna od pravého kouta po komín, s ukončením **30 mm od jeho pravého líce**;
- v S.02 celý uliční líc stěny k S.05.

Skladba od betonu do studené místnosti: **100 mm souvislé minerální vaty + rošt CW 50 vyplněný 50 mm minerální vaty + SDK 12,5 mm**, celkem **162,5 mm**. Bez parozábrany na studeném líci; spáry a prostupy původní betonové stěny vzduchotěsné, izolace bez dutin a bez propojené vzduchové mezery za ní, s podporou proti sesunutí. Použít výplňovou minerální izolaci určenou do svislých předstěn, například Knauf AKUSTIK BOARD nebo odpovídající levnější výrobek. Opláštění zvolit podle skutečné vlhkosti sklepních místností. Rošt je ve vrstvě popsán, jednotlivé profily se v IFC nekreslí. Výběr izolace je podložen [určením AKUSTIK BOARD do předstěn](https://knauf.com/cs-CZ/p/vyrobek/akustik-board-23825_4216); montáž izolace bez mezer a zajištění proti sesunutí popisuje [Rigips](https://api.profikalkulator.rigips.cz/f/1f/21/1f21d830591a17b90056a0gdd6901bd5-7627.pdf?1729684083=).

Nové předstěny jsou nenosné. Původní polohy nosných zdí, základy a uložení MIAKO zůstávají stejné. Světlé rozměry S.05 zůstávají **2,20 × 4,95 m**. Hlavní světlá šířka S.04 se zmenšuje na **1,7875 m**, hloubka S.02 na **3,0375 m**; půdorysné plochy bez předstěn jsou S.04 **8,660 m²**, S.02 **11,998 m²**, S.05 **10,890 m²**. Veškeré stávající otvory pokračují i skrz předstěnu; jejich šířky se nemění. Rekuperace se posunula o **162,5 mm do S.04**, zachovává 50 mm od hotového líce i 800 mm před čelem. Závěs přenést distančními prvky do betonu, nezatěžovat samotný SDK. Aktualizován navazující bod elektrického připojení.

**Podlahy i suterénní schodiště byly následně vloženy; aktuální stav schodiště shrnuje oddíl níže.** Zatím proto nejde o uzavřenou ověřenou tepelnou obálku S.05. Do obou stávajících průchodů S.04–S.05 a S.02–S.05 byly doplněny dveře jmenovité šířky 900 mm, ve stávajících stavebních otvorech 1000 × 2015 mm při nové podlaze S.05. Jsou navrženy jako tepelněizolační s obvodovým a spodním těsněním, otevírané do studených místností mimo S.05. O případném ponechávání otevřených dveří se rozhodne později; dveře mezi garáží a S.04 zůstávají zatím zachovány. Vnější stěny se 120mm XPS při konzervativní λ = 0,040 vycházejí rovinně přibližně U = 0,303 W/(m²·K), tedy nelze nyní tvrdit U < 0,30 u všech konstrukcí. U předstěny ověřit i kovový rošt a návaznosti; starší 2D výpočty Multiporu neplatí jako ověření této nové geometrie. Také letní vlhkost vyžaduje samostatné posouzení.

**Zvolená podlaha – zapracováno 10. 12. 2026:** společná původní 150mm železobetonová deska i její výška se zachovávají. Nad ní zůstává hydroizolace 5 mm. S.01/S.02/S.04: EPS 20 mm + betonový potěr 60 mm (celkem nad deskou 85 mm). S.03: betonový potěr 70 mm (celkem 75 mm). S.05: PIR 80 mm + sádrovláknitý podlahový prvek 20 mm (celkem 105 mm). S.05 je tedy o **20 mm** výše než S.02/S.04; rozdíl je v prahu dveří. Výšky podlah: 415,355 / 415,345 / 415,375 m Bpv v uvedených skupinách. Nové dvě dveře S.05 zachovávají horní hranu otvoru, jejich stavební světlá výška je nyní 2015 mm. Dřívější úvaha o 130 mm EPS nebyla přijata.

Pro suchou podlahu je zvolen **Rigidur E20 nebo rovnocenný 20mm systém**, ne automaticky Fermacell 2E11: tabulka Fermacell pro přídavné izolace neuvádí 2E11 na PIR jako povolenou kombinaci. [Tabulky Rigidur, str. 14–15](https://www.rigips.de/media/23921/download?attachment=) připouštějí EE20 na EPS/XPS/PUR s pevností ≥ 200 kPa a tloušťkou do 100 mm i pro užitné zatížení 3 kN/m² a bodové 3 kN. Proto požadujeme PIR **CS(10) ≥ 200 kPa**, λD ≤ 0,023 W/(m·K), celoplošnou podporu na rovném podkladu a systémové spojení polodrážek. CS(10) není dovolené dlouhodobé napětí. [Rigidur E20 v české nabídce DEK](https://www.dek.cz/produkty/detail/3630050460-rigidur-podlaha-e20-2x10mm-500-1500mm/2767) uvádí reakci desek na oheň A2-s1,d0; tato třída se nepřisuzuje celé skladbě s PIR ani nedokládá R/EI stropu. Jde o podlahu na terénu na betonové desce, nikoli náhradu vyvýšené SK7. PIR musí být zakrytý i u hran a prostupů. Nosné prvky nových schodů vyžadují vlastní uložení do nosné konstrukce.

Orientační rovinné U samotných vrstev SK8 je **0,270 W/(m²·K)** při Rsi = 0,17; sádrovlákno 20 mm / λ = 0,32; PIR 80 mm / návrhové λ = 1,03 × 0,023; hydroizolace 5 mm / λ = 0,17; beton 150 mm / λ = 2,3; bez odporu zeminy a Rse. Nejde o výpočet podlahy podle ČSN EN ISO 13370 ani o průkaz všech hran a mostů. Stěny se 120mm XPS a návaznosti nadále potřebují zkoordinovat; nelze z výsledku podlahy prohlásit celou obálku S.05 za ověřenou.


**Podpory horní mezipodesty:** šest původních sloupků zatím zůstává, dokud nebude navržené náhradní uložení. Koncepčně prověřit dva příčné nosníky pod uliční a zahradní hranou stávající mezipodesty, rozpětí přibližně **2,23 m mezi přízemními bočními zdmi**. V obou místech je levá přízemní nosná stěna plná; průchod v ní začíná až v y = 3,545 m, zatímco podesta končí v y = 1,29 m. Nosníky tedy mohou přenést zatížení do bočních zdí místo sloupků procházejících spodní podestou. Zdivo v této výšce je přízemní Porfix a VPC, nikoli níže končící beton suterénu. Ověřit únosnost uložení, roznášecí prvky, boční zajištění, spoje obou ramen a požární odolnost; nevymýšlet přímé kotvení velkých sil do pórobetonu bez návrhu.

Rezervovaná geometrie budoucích suterénních schodů má mezipodestu přibližně v z = −1,2173 m, spodní líc horní podesty je v z = +1,5375 m. Rozdíl **2,7548 m** dovoluje předběžně uvažovat i 200mm nosník pod horní podestou, pak by nad dolní podestou zůstalo asi **2,5548 m**. Jde o geometrickou rezervu, nikoli statické dimenzování nosníku ani průkaz podchodné výšky všech stupňů. Polohy a výšky nových schodů se mohou změnit podle návrhu podlahy. V rámci tohoto kroku se sloupky neodstraňují a nosníky se nevkládají do modelu.

### Co prověřit před rozhodnutím

- [ ] Určit rozsah propojení a teplotní režim suterénu: celý suterén, nebo jen schodiště a přilehlé prostory; vymezit návaznost na garáž.
- [ ] Se zpracovatelem PENB porovnat současný oddělený nevytápěný suterén s navrhovaným propojením a určit výslednou tepelnou obálku i požadavky na strop mezi podlažími.
- [ ] Spočítat stěny s 120 mm konkrétní perimetrické izolace, tepelné mosty a návaznost izolace u soklu, základů a otvorů. Podle výsledku upravit tloušťku nebo parametry izolace.
- [ ] Posoudit také **podlahy suterénu na terénu včetně nově izolované S.05**, venkovní dveře, garážová vrata a okna. Samotné zlepšení stěn nenahrazuje posouzení těchto konstrukcí.
- [ ] Přepočítat tepelné ztráty, potřebné vytápění a případné dopady propojení na letní vlhkost a kondenzaci v suterénu.
- [ ] S PBŘ a návrhem větrání zkoordinovat schodiště, požární oddělení garáže a přenos vzduchu mezi garáží, suterénem a obytnou částí.
- [ ] Teprve podle výsledku rozhodnout o rozsahu izolace stropu a aktualizovat model, skladby, výkresy a zprávy v další společné revizi. Kročejovou izolaci a ostatní funkční vrstvy podlah neposuzovat jako automaticky zrušené spolu s tepelným oddělením.


### Vložení suterénního schodiště – 10. 12. 2026

Do S.05 byla vložena dřevěná dvouramenná schodišťová sestava: obě ramena 980 mm, mezera 240 mm, 7 + 8 výšek po 179,67 mm, nášlap 270 mm. Celkový rozdíl hotových podlah S.05–1.NP je 2695 mm. Mezipodesta má půdorys 2200 × 1050 mm a horní líc v z = −1,2173 m; pod ní je modelována stejná 150mm tloušťka jako u dosavadní podesty. Stávající šestice sloupků 120 × 120 mm zachovává polohy X/Y, spodní konce jsou zkráceny k hornímu líci nové suterénní podesty. Horní konce zůstávají pod podestou mezi 1.NP a podkrovím, délka nyní přibližně 2755 mm. Jde o výslovně dočasné geometrické uspořádání; únosnost nové spodní podesty, její uložení a spoje se tímto krokem neprokazují.

Původní uzavření otvoru SK7 (dřevo 50 mm, vata 200 mm, SDK 12,5 mm) bylo z modelu odstraněno, stejně jako značka SK7 v řezu a položka v tabulce skladeb. Ostatní identifikátory skladeb se nepřečíslovávají.

**Výslovné rozhodnutí stavebníka:** stávající oba díly stropu MIAKO nad S.05 a HEB180 zůstávají na svých místech; střety se schodištěm mají zůstat viditelné pro další krok. Uliční díl MIAKO má y = 1,54–2,95 m; HEB je v y = 3,00–3,18 m, horní rameno schodů končí v y = 3,21 m. Nejde tedy zatím o dokončený průchozí a staticky koordinovaný otvor. Polohy nosníků ani jejich výkaz se při vložení schodů nemění. Zatím se také nezvyšují dveřní otvory S.05.

Zdrojově doplněny schody do příslušných půdorysů (včetně profesních při příštím generování); pro kontrolu se generují pouze půdorysy suterénu/přízemí a řezy AA/BB/CC. Po ustálení otvoru a podpor aktualizovat navazující zprávy B/PBŘ a energetické vymezení S.05; dřívější popis uzavřené SK7 a sloupků až k základové desce již nevystihuje tuto pracovní variantu.


### Náhrada podpěr horní podesty nosníky – 10. 12. 2026

Na pokyn stavebníka byly vloženy **dva HEB180 S235** napříč podestou mezi 1.NP a podkrovím, při její uliční a zahradní hraně. Světlé rozpětí 2,230 m, délka 2,630 m, uložení na každé straně 200 mm do přízemních bočních zdí (Porfix a VPC). Model obsahuje čtyři betonové roznášecí bloky 200 × 400 × 100 mm; nejde o přenos soustředěného zatížení přímo do neupravené tvárnice. Původních šest dočasně zkrácených dřevěných sloupků bylo z IFC odstraněno, nová spodní podesta tedy již není zatěžována těmito sloupky. Vlastní podporu spodní podesty a nosné spoje schodišť je nadále nutné uzavřít staticky.

Oba nové HEB jsou ve světlém rozpětí uzavřeny **čtyřmi deskami PROMATECT-200 15 mm**: nahoře, dole a po obou bocích. Příruby jsou chráněny i vůči dřevěné podestě; konce jsou uloženy do zdiva. Nominalní obal má průřez 210 × 210 mm, horní deska přiléhá k podestě. Spodní líc obkladu je v z = 1,3275 m, horní líc suterénní podesty v z = −1,2173 m; zbývá **2,5448 m**. Konkrétní tolerance, přířezy, styky a upevnění patří k montážnímu detailu systému, nejsou jednotlivě modelovány. Délka oceli se zapuštěnými uloženími se nemění s délkou obkladu (2,230 m mezi líci zdí).

Podklad: [Promat, ochrana ocelových nosných konstrukcí, konstrukce 245 a tabulka PROMATECT-200](https://www.promatpraha.cz/wp-content/uploads/dokumenty/Ocelove_nosne_konstrukce_Promat.pdf), strany katalogu 110–111 (PDF strany 5–6). Pro R30 a 450 °C uvádí 15 mm až do Ap/V = 378,4 m⁻¹. Pro HEB180 vychází konzervativně Ap/V ≤ 113,8 m⁻¹ při zanedbání příznivého příspěvku kořenových rádiusů k ploše oceli. Jde o výběr tepelné ochrany podle systémové tabulky; konečné dimenzování nosníků, betonových roznášecích bloků, kotev a dřevěných spojů je součástí statického řešení. V PBŘ je u podpěr schodiště požadavek R15 a ochrana nových ocelových nosníků je specifikována s rezervou pro R30.

Stávající MIAKO a HEB v úrovni stropu nad S.05 zůstávají výslovně nezměněny; jejich střety s novými schody jsou stále ponechány viditelné pro další krok. Aktualizovány popisy schodiště v B a návrhu PBŘ; konstrukční kontrola K2 zůstává otevřena pro podesty, spoje a otvor. Nové nosníky pod podestou nemají betonovou výplň mezi pásnicemi; čtyři dosavadní stropní HEB ji zachovávají.


### Přesun rekuperace do teplé S.05 – 10. 12. 2026

HERU 100 T EC-y2 je přesunuta ze studené S.04 do horního levého (zahradního) rohu S.05, na betonovou stěnu k S.04. Skříň je otočena o 180° oproti původnímu osazení, servisní čelo směřuje doprava do S.05. Od levé stěny i zahradní stěny je 50 mm. Půdorysný obrys je x = 6,320–6,812 m, y = 4,374–5,170 m. Dveřní otvor S.04–S.05 končí v y = 4,220 m, zbývá tedy 154 mm. Předepsaný minimální boční odstup od tohoto otvoru byl upraven z původních 200 na 150 mm; nejde o servisní vzdálenost výrobce. Zadní 50mm odsazení je projektová rezerva pro uchycení.

Spodní hrana je 800 mm nad podlahou S.05 (nikoli S.04), z = −1,675 m, horní hrana z = −0,916 m. Ke spodnímu líci dokončeného stropu zbývá 691 mm. Servisní obdélník 800 × 796 mm je celý v S.05, vpravo od čela, bez průniku do půdorysu schodišťových ramen nebo mezipodesty. Dveře na zahradní stěně se otevírají do S.02; nový přístroj jejich otvor nezakrývá. Uchycení je přímo do betonové stěny z teplé strany; minerální předstěna zůstává na studeném líci v S.04. Prostupy zachovat vzduchotěsné, odhlučnění a horní napojení dopracovat podle VZT.

Samostatný elektrický okruh HERU a jeho identifikátor se nemění. Zásuvka a trasa jsou posunuty na líc v S.05, do mezery mezi skříní a zahradním ostěním dveří; popis místnosti v rozvaděči je nyní S.05. Sjednocena také stará věta ELE reportu z L1 na skutečnou L2, kterou už používají bilanční tabulka, FA20 i schéma; zapojení fází se tímto přesunem nemění. Aktualizovány polohové odkazy v A/B, VZT, VYT, ZTI, ELE a návrhu PBŘ.


### 14. 12. 2026 – čtyři stropní HEB160

Realizováno: oba průvlaky pod sloupky vaznic a oba okraje schodišťových
stropních otvorů změněny z HEB180 na HEB160. Beton mezi pásnicemi pro R30
ponechán. Zachovány délky uložení, přední hrany schodišťových nosníků,
osy pod sloupky a polohy MIAKO. Oba HEB pod horní mezipodestou zůstávají
180 s deskovou požární ochranou. Zpráva D.2.2-03 obsahuje přepočtený delší
HEB160 (průhyb 4,55 mm, ohyb 38,7 %, klopení 59,6 %); ostatní tři stropní
nosníky a jejich zděná uložení tím nejsou samostatně staticky ověřeny.
