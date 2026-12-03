# Plánované změny domu

Interní seznam změn pro příští revizi projektu RD Lažánky. Podklady již byly předány zpracovatelům PENB a PBŘ. Níže popsané změny jsou odložené; zapracují se až při další koordinované revizi na pokyn stavebníka. Tento soubor nepatří do vydávané dokumentace v `projekt2`.

## Změna střechy

Zapsáno **3. 12. 2026**. Stav: **zvolená budoucí varianta, zatím nezapracovat do modelu ani předaných podkladů**.

### Zamýšlená skladba

Pořadí od exteriéru do interiéru:

| Vrstva | Tloušťka a provedení |
| --- | --- |
| Střešní taška | 30 mm, ponechat stávající řešení krytiny |
| Latě | 40 mm, ponechat stávající řešení |
| Kontralatě a odvětrání pod krytinou | 60 mm, ponechat odvětranou mezeru |
| Difuzně otevřená pojistná hydroizolace | Sunflex Contact PRO, sd přibližně 0,045 m; tloušťka podle výrobku |
| Dřevěný záklop | **28 mm**, místo dosavadní DHF/MDF desky |
| Minerální vata mezi krokvemi | **200 mm**, krokve ponechat ve stávajícím průřezu |
| Minerální vata pod krokvemi | **160 mm** |
| Vlhkostně proměnná parobrzda | **pro clima INTELLO**, mezi podkrokevní vatou a instalačním roštem |
| Instalační rošt vyplněný minerální vatou | **40 mm vaty v roštu 40 mm**, bez prázdné vzduchové mezery |
| Sádrovláknitý podhled | **3 × 10 mm Fermacell**, celkem 30 mm |

Celkem **400 mm minerální vaty**, z toho **360 mm vně INTELLO a 40 mm na její interiérové straně**. Pro navazující tepelný návrh zachovat dosavadní požadavek λD ≤ 0,040 W/(m·K).

Odstranit OSB desku i dosavadní parobrzdu s pevným odporem. INTELLO bude souvislou vzduchotěsnou vrstvou se slepenými spoji a utěsněnými napojeními a prostupy. Dřevěný záklop tuto funkci nepřebírá. Dosavadní dvojitý SDK podhled nahradit třemi vrstvami sádrovláknitých desek.

### Akustický podklad DIN 4109-33

Stavebník uvádí jako akustické východisko střechy **DIN 4109-33**, konkrétně dodaný výřez **řádku 5**. Referenční detail uvádí:

- střešní krytinu, latě a kontralatě;
- mezikrokevní izolaci tloušťky **nejméně 200 mm**;
- laťování podhledu;
- **3 × 10 mm sádrovláknité desky GF**;
- **Rw = 59 dB, C = −4 dB, Ctr = −11 dB**.

Tato čísla patří k referenční skladbě z dodaného výřezu. Pro naši upravenou skladbu s dřevěným záklopem a další izolací je automaticky nepřebírat jako doložený výsledek. Při zapracování navázat na příslušné podmínky detailu, zejména provedení a upevnění podhledu, izolaci a napojení konstrukcí. Zachovat zvolený princip podhledu **3 × 10 mm sádrovlákna**.

### Výsledky vlhkostního porovnání

Zvolená varianta odpovídá dokončenému experimentu s INTELLO ze 3. 12. 2026. Výpočet porovnává dva roky při vnitřní teplotě **25 °C v zimě a 20 °C v létě**, relativní vlhkosti **50 %** a dvou předpokladech difuzního odporu dřeva. Tyto zkušební teploty samy nemění provozní zadání v profesních zprávách.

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

Dřívější test INTELLO měl OSB a DHF. Parobrzda se v něm v létě neotevírala dostatečně: nejnižší sd zůstalo kolem 4 m. V nové skladbě dosahuje při kritických vlhkých epizodách přibližně 0,25 m. Samostatně zkoušenou polohu parobrzdy uprostřed izolace nepoužít; v zimě vedla k přibližně 99% relativní vlhkosti u membrány.

### Zapracování při příští revizi

- [ ] Upravit geometrii a materiály střechy v `house2.py`: záklop, rozdělení izolace, samostatnou INTELLO, vyplněný instalační rošt a sádrovláknitý podhled. Zkontrolovat výsledné výšky a napojení na obvodové stěny, pozednici, komín a střešní otvory.
- [ ] Sjednotit popisy v `CONSTRUCTION_ASSEMBLIES[1]` v `house2.py`, v `skladby.md` (střecha je nyní pod SK3), ve `vrstvy.md` a ve stavebních zprávách.
- [ ] Zkoordinovat tíhu záklopu a podhledu, jejich kotvení a akustické provedení podle zvoleného detailu.
- [ ] Předat změnu zpracovateli **PENB** k aktualizaci skladby a tepelných parametrů včetně dřevěných prvků.
- [ ] Předat změnu zpracovateli **PBŘ**, zejména náhradu desek a podhledu, napojení a prostupy. Požární parametry dosavadního SDK podhledu automaticky nepřenášet na nové provedení.
- [ ] Regenerovat dotčené výkresy a zprávy jako jednu koordinovanou revizi a odlišit ji od již předaných podkladů.
