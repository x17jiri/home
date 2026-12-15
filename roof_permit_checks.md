# Krov – rozsah ověření pro povolení stavby

Dohoda se stavebníkem, **13. 12. 2026**. Interní pracovní podklad; není součástí
vydávaného balíku. Cílem je rychle uzavřít základní konstrukční návrh a stručný
statický výpočet. Podrobný návrh provedení naváže po povolení.

## Co ověřujeme nyní

1. **Zatížení a hlavní rozměry.** Stálá tíha včetně rezervy pro FVE, sníh,
   základní účinky větru a nesymetrie. Pevnost, stabilita a průhyby hlavních
   prvků při skutečných rozpětích a podporách.
2. **Nosná cesta.** Přenos svislých i vodorovných sil přes krokve, vaznice,
   sedla, sloupky a zdivo do stropů, věnců a základů. Neopřít závěr o podporu,
   která ve skutečnosti není navržena nebo nemá kam předat svou reakci.
3. **Proveditelnost ztužení.** Vymezit alespoň jednu prostorově a konstrukčně
   uskutečnitelnou cestu zavětrování obou střešních rovin, podélného zajištění
   a zajištění vaznic proti posunu a přetočení. Stanovit rozhodující síly a
   doložit řádovou kapacitní rezervu běžného řešení; pouhý příslib budoucího
   zavětrování nestačí. Jednotlivé vruty a všechny montážní detaily se nyní
   nerozkreslují.
4. **Proveditelnost rozhodujících spojů a uložení.** Ověřit velikost reakcí,
   dostupné opěrné plochy, prostor pro běžné spojovací prostředky a vhodný
   nosný podklad pro kotvy. U kritického místa předběžně ověřit reprezentativní
   sestavu s dokumentovanou únosností. Výběr každého výrobku a úplný soupis
   spojovacích prostředků není cílem tohoto stupně.
5. **Rozhraní, která mění návrh.** Zapsat nezbytné předpoklady: C22, průběžné
   vaznice v jednom kuse, polohy podpor, minimální uložení, princip ztužení
   a skutečně potřebné kotvení. Změny těchto předpokladů vyžadují návazné
   posouzení. Nevytvářet obecný seznam montážních výhrad v oficiální zprávě.

Pokud proveditelnost spoje nebo ztužení může vyžadovat změnu hlavních rozměrů,
poloh podpor nebo dispozice, vyřeší se už nyní. Pokud je doloženo běžně
proveditelné řešení s rezervou ve stávající geometrii, jeho výrobní a montážní
podrobnosti mohou navázat v prováděcí dokumentaci.

## Upřesnění rozsahu 15. 12. 2026

Stavebník nyní požaduje především doložit, že zbývající návrh lze provést
bez zásahu do obytného prostoru; nízká táhla v úrovni pozednice nejsou
přípustnou zálohou. [Koncepční kontrola](roof_stability_concept.md) vymezuje
X-diagonály ve střešních rovinách, vysoké stávající spojovací trámy/kleštiny,
kotvení do ŽB a případná lokální vyztužená uložení v tloušťce stěn.
Koncepce je prostorově věrohodná; není to hotové větrné posouzení domu.
Výztuž základových pasů je nyní doplněna v D.2.2-01 a D.2.3-01 jako
konstrukční rezerva, ne jako průkaz všech podélných/zemních účinků.

## Co ponecháváme do provádění

- Přesný výrobce a typ každého vrutu, hřebíku, svorníku, úhelníku a kotvy,
  počet, rozteče, vrtání, podložky a úplné výrobní detaily.
- Konečný plán spojů záklopu, blokování, hřebíkování a případných diagonál
  podle nyní ověřeného principu ztužení.
- Podrobnosti zářezů, montážních tolerancí, pracovního postupu a dočasného
  zajištění při stavbě. Pokud by zásadní zářez zmenšil účinný průřez pro
  nynější posouzení, jeho obálku je nutné zahrnout už do základního výpočtu.
- Závěsy podhledu a detailní koordinace prostupů; zachovat parametry potřebné
  pro tíhu, požární ochranu a hlavní nosnou cestu.

## Současný stav podkladů

| Oblast | Stav |
|---|---|
| Celková tíha a sníh | Vyčísleny; rezerva 150 kg/m² se posuzuje místně, nelze ji přesouvat mezi střešními rovinami. |
| Krokve | Ve zprávě D.2.2-03 je úsek pozednice–vaznice posouzen pro vrstvy 135 kg/m² a výpočtovou šířku 1,00 m: konečný průhyb 14,13 mm vůči L/250 = 14,73 mm. Skutečná největší zatěžovací šířka je 0,95 m. Otlačení ověřeno vyšší rámovou obálkou 150 kg/m². Zbývá celý krokvový systém a skutečné oslabení. |
| Vaznice | Průřezová kontrola pro tíhu a 64 sněhových vzorů hotova; obálka obou variant vodorovného uložení krokví. Ohyb 78,3 %, doplňková interakce smyk–kroucení 91,8 %. Konečný průhyb nejvýše 6,31 mm. |
| Sloupky, sedla a otlačení | Otlačení dřeva ve všech hlavních stycích je uvedeno v D.2.2-03 s minimálními kontaktními plochami. Zbývá průřezová kontrola sloupků/sedel a posouzení zdiva, podkladů a překladů. |
| Delší HEB pod sloupkem | D.2.2-03, kap. 6: HEB160 S235, světlost 3,48 m, uložení 100 mm, rozpětí 3,58 m. PEd 43,90 kN; ohyb 38,7 %, klopení 59,6 %, smyk 18,3 %, místní tlak do stojiny a pata dřevěného sloupku vyhovují. Průhyb 4,55 mm vůči L/300 11,93 mm. Reakce do stěn 16,31 / 43,78 kN; zdivo a roznášecí podklady nejsou zatím posouzeny, tlak pod pásnicí až 2,74 MPa. Kratší HEB a oba okrajové HEB schodiště jsou nyní také HEB160, jejich změna není samostatným statickým posouzením. |
| Garážový překlad | D.2.2-05, kap. 1: plný souvislý ŽB průřez 200 ×460 mm, C25/30, B500B, 3Ø20 dole +2Ø16 nahoře, Ø10/125, cnom35 mm, Dmax16 mm. Světlost2275 mm, předběžně uložení250 mm, rozpětí2525 mm. Konzervativní obálka včetně koncentrace sil u ostění okna: MEd96,91 / MRd145,98 kNm, VEd175,97 / VRd199,15 kN, dodatečný tah od smyku zahrnut. Dílčí MSÚ vyhovuje. MSP, kotvení, uložení a požár nejsou uzavřeny. D.2.2-05 nyní obsahuje také ŽB200 ×500 mm pod vaznicí při100 kN a oba ŽB200 ×250 mm nad1675mm otvory; uvedeny dílčí MSÚ, podporové detaily zůstávají otevřené. [Podklady](lintel_report_sources.md). Model nebyl změněn. |
| Vítr, prostorové ztužení a kotvení | Zbývá ověřit koncepci a reprezentativní proveditelné řešení. Nejsou uzavřeny samotným gravitačním modelem. |
| Vodorovné zatížení věnců od krovu | [ring_beam_roof_forces.md](ring_beam_roof_forces.md): 64 sněhových vzorů, pevná příčná osedlání; boční podpory potvrzené stavebníkem u uliční, příčné zahradních pokojů a zahradní stěny. Rozpětí 5,25 +3,50 m, průběžný věnec: MSÚ M+ 21,41 /15,90 kNm, M− nad středem 26,34 kNm, V 25,01 /28,54 kN. Reakce do podpor nejvýše17,22 /52,03 /14,41 kN na jednu stranu domu. Bez momentové kontinuity uliční pole MEd31,28 kNm. D.2.2-04 doplňuje věnec 320 × 330 mm, 4 Ø20, Ø8/150: zaokrouhlená a proti bodovým silám ověřená obálka 20 kN/m, ohyb 83,2 % a smyk 90,2 %, vyhovuje. Při skutečných reakcích ohyb 40,9 %. [Podklady a regenerace](ring_beam_report_sources.md). Kroucení, zakotvení, podpory, trhliny, deformace a vítr tím nejsou uzavřeny. |

Příčný pohyb vaznic kolem sloupků je prověřen samostatně v
[purlin_lateral_check.md](purlin_lateral_check.md): v gravitačních/sněhových
variantách posuny do 0,76 mm se současnými příčnými trámy. Dodatečné šikmé
vzpěry u sloupků z této kontroly nevyplynuly. Závěr vyžaduje skutečně zajištěná
zděná uložení a spoje trámů; neuzavírá vítr ani podélné zavětrování střechy.

Další koncepční možností je [tlakový pás stěny mezi vaznicemi](purlin_wall_compression_concept.md):
geometrie umožňuje boční kontakt na vnitřních plochách vaznic. Průměrná
kontaktní napětí od dosavadní obálky jsou 0,16–0,22 MPa; zbývá ověřit
vodorovnou únosnost zdiva, napojení pásu a účinky větru. Nejde o již
zapracovanou změnu modelu ani o náhradu všech kotev.

**Alternativa 14. 12. 2026:** místo vyzděného pásu lze předběžně uvažovat
rozpěru C22 160 × 160 mm nad stěnou. Pro délku 2,36 m vychází jednoduchá
tlaková/vzpěrná kontrola při 17 kN na 7 % a boční otlačení vaznice při plném
kontaktu na 45 %. Tato možnost je popsána v témže podkladu; není dosud
zapracována do modelu a nevylučuje kontrolu přerozdělení reakcí a větru.

Aktuálnost čísel je podmíněna shodou geometrie s jednotlivými výpočty a jejich
kontrolními součty. Změny modelu neznamenají automatické přepočítání všech
pracovních analýz.

## Podoba oficiálního výstupu

Stručný popis nosného systému a ztužení, přehled zatížení a materiálů,
jednoduché statické schéma a kompaktní tabulka rozhodujících průřezů,
využití a průhybů. Uvést použité limity a výsledek; pro finální zprávu nepřebírat
závěr z okamžitého průhybu jako náhradu konečného průhybu.

Podrobné modely, sněhové vzory, citlivostní varianty, výpočtové skripty a
výstupy se zachovají jako podklad pro kontrolu. Oficiální zpráva musí uvádět
jen ověřené závěry a podstatné podmínky, ne celou pracovní historii.

## Podklad k rozsahu dokumentace

[Vyhláška č. 131/2024 Sb., část D.2.1–D.2.2](https://www.zakonyprolidi.cz/cs/2024-131)
požaduje popis konstrukčního systému, zatížení a materiálů, ověření základní
koncepce, stability a rozměrů hlavních prvků. Tato dohoda určuje pracovní
prioritu; neprohlašuje dosud otevřené kontroly za splněné.
