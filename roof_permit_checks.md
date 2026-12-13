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
| Krokve | Úsek pozednice–vaznice předběžně posouzen. Při šířce 0,95 m konečný průhyb 14,41 mm vůči L/250 = 14,73 mm. Zbývá celý krokvový systém, uložení a skutečné oslabení. |
| Vaznice | Průřezová kontrola pro tíhu a 64 sněhových vzorů hotova; obálka obou variant vodorovného uložení krokví. Ohyb 78,3 %, doplňková interakce smyk–kroucení 91,8 %. Konečný průhyb nejvýše 6,31 mm. |
| Sloupky, sedla a otlačení | Zbývá základní průřezová a uložení kontrola. |
| Vítr, prostorové ztužení a kotvení | Zbývá ověřit koncepci a reprezentativní proveditelné řešení. Nejsou uzavřeny samotným gravitačním modelem. |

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
