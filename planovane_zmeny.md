# Plánované změny domu

Interní seznam změn pro příští revizi projektu RD Lažánky. Podklady již byly předány zpracovatelům PENB a PBŘ. Níže popsané změny jsou odložené; zapracují se až při další koordinované revizi na pokyn stavebníka. Tento soubor nepatří do vydávané dokumentace v `projekt2`.

## Změna střechy

Zapsáno **3. 12. 2026**, aktualizováno **4. 12. 2026**. Stav: **zvolená budoucí varianta, zatím nezapracovat do modelu ani předaných podkladů**.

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
| Minerální vata pod krokvemi | **160 mm** |
| Vlhkostně proměnná parobrzda | **pro clima INTELLO**, mezi podkrokevní vatou a instalačním roštem |
| Instalační rošt vyplněný minerální vatou | **40 mm vaty v roštu 40 mm**, bez prázdné vzduchové mezery |
| Sádrovláknitý podhled | **3 × 10 mm Fermacell**, celkem 30 mm |

Celkem **400 mm minerální vaty**, z toho **360 mm vně INTELLO a 40 mm na její interiérové straně**. Pro navazující tepelný návrh zachovat dosavadní požadavek λD ≤ 0,040 W/(m·K).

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

### Zapracování při příští revizi

- [ ] Přepočítat vlhkostní chování pro **24mm záklop a SOLITEX MENTO 3000, sd 0,05 m**; dosavadní číselné výsledky zachovat jako výsledky původní zkoušené varianty.
- [ ] Upravit geometrii a materiály střechy v `house2.py`: SOLITEX MENTO 3000, 24mm záklop, rozdělení izolace, samostatnou INTELLO, vyplněný instalační rošt a sádrovláknitý podhled. Zkontrolovat výsledné výšky a napojení na obvodové stěny, pozednici, komín a střešní otvory.
- [ ] Sjednotit popisy v `CONSTRUCTION_ASSEMBLIES[1]` v `house2.py`, v `skladby.md` (střecha je nyní pod SK3), ve `vrstvy.md` a ve stavebních zprávách.
- [ ] Zkoordinovat tíhu záklopu a podhledu, jejich kotvení a akustické provedení podle zvoleného detailu.
- [ ] Předat změnu zpracovateli **PENB** k aktualizaci skladby a tepelných parametrů včetně dřevěných prvků.
- [ ] Předat změnu zpracovateli **PBŘ**, zejména náhradu desek a podhledu, napojení a prostupy. Požární parametry dosavadního SDK podhledu automaticky nepřenášet na nové provedení.
- [ ] Regenerovat dotčené výkresy a zprávy jako jednu koordinovanou revizi a odlišit ji od již předaných podkladů.

## Propojení suterénu s přízemím

Zapsáno **4. 12. 2026**. Stav: **varianta k prověření, dosud nerozhodnuto**. Záměrem je umožnit přímé schodišťové propojení suterénu s přízemím. Hlavní otázkou je tepelné oddělení těchto podlaží.

Stavebník navrhuje zvážit zvětšení vnější perimetrické izolace suterénu ze současných **100 na 120 mm**, s cílem dosáhnout na obvodových stěnách **U ≤ 0,30 W/(m²·K)**. Prověřit, zda pak lze suterén nebo jeho propojenou část zahrnout do tepelné obálky domu a **omezit či vypustit dodatečnou tepelnou izolaci mezi suterénem a přízemím**. Jde o předpoklad k výpočtu a koordinaci, nikoliv o potvrzené splnění předpisů.

### Tepelné a energetické podmínky

Samotných 120 mm izolace ani dosažení cílového U stěny nerozhoduje o potřebě izolace stropu. Rozhodující bude vymezení teplotních zón a teplosměnné obálky, zamýšlená teplota suterénu a posouzení celé soustavy konstrukcí. Při různých návrhových teplotách mohou zůstat požadavky i na vnitřní dělicí konstrukce. Vyhodnotit podle aktuálních pravidel pro PENB a tepelné ochrany budov; nepovažovat otevřené schodiště samo o sobě za splnění těchto podmínek.

Při uvažované vodivosti λ = 0,040 W/(m·K) má samotná 120mm izolace tepelný odpor **R = 3,0 m²·K/W**. Výsledné U závisí také na návrhové vodivosti konkrétního výrobku, 300mm betonem vyplněném bednění, dalších vrstvách a detailech; **U ≤ 0,30 zatím není doloženo**. Konstrukce přilehlé k zemině a jejich tepelné ztráty posoudit se zohledněním zeminy a geometrie suterénu.

Podklady pro pozdější posouzení: [vyhláška 264/2020 Sb. o energetické náročnosti budov](https://www.zakonyprolidi.cz/cs/2020-264) a [ČSN 73 0540-2 vydání 2025 v katalogu ČAS](https://csnonline.agentura-cas.cz/Detailnormy.aspx?k=520674).

### Co prověřit před rozhodnutím

- [ ] Určit rozsah propojení a teplotní režim suterénu: celý suterén, nebo jen schodiště a přilehlé prostory; vymezit návaznost na garáž.
- [ ] Se zpracovatelem PENB porovnat současný oddělený nevytápěný suterén s navrhovaným propojením a určit výslednou tepelnou obálku i požadavky na strop mezi podlažími.
- [ ] Spočítat stěny s 120 mm konkrétní perimetrické izolace, tepelné mosty a návaznost izolace u soklu, základů a otvorů. Podle výsledku upravit tloušťku nebo parametry izolace.
- [ ] Posoudit také **podlahu suterénu na terénu, která nyní nemá tepelnou izolaci**, venkovní dveře, garážová vrata a okna. Samotné zlepšení stěn nenahrazuje posouzení těchto konstrukcí.
- [ ] Přepočítat tepelné ztráty, potřebné vytápění a případné dopady propojení na letní vlhkost a kondenzaci v suterénu.
- [ ] S PBŘ a návrhem větrání zkoordinovat schodiště, požární oddělení garáže a přenos vzduchu mezi garáží, suterénem a obytnou částí.
- [ ] Teprve podle výsledku rozhodnout o rozsahu izolace stropu a aktualizovat model, skladby, výkresy a zprávy v další společné revizi. Kročejovou izolaci a ostatní funkční vrstvy podlah neposuzovat jako automaticky zrušené spolu s tepelným oddělením.
