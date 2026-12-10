# S.05 – kontrola tepelné obálky a plán B

Interní návrhová poznámka, **10. 12. 2026**. Není samostatným průkazem PENB ani certifikovaným posouzením detailů. Aktuální geometrie zůstává beze změny; záložní izolace uvedené níže zatím nejsou v modelu ani vydaných skladbách.

## Závěr

**Rozhodnutí stavebníka:** současná izolace se prozatím ponechává. Multipor ani silnější XPS se nyní nepřidávají; výše popsané tepelně-vlhkostní otázky tím nejsou uzavřeny.

**Plošná izolace podlahy a předstěn je dostatečná v provedeném výpočtu. Celou obálku zatím nelze označit za prokázanou:** 120 mm XPS s nejvyšší dovolenou vodivostí je na hranici a betonová pata vnitřní stěny je tepelný most s rizikem studeného povrchu. Výkonová rezerva TČ tento povrchový problém neřeší.

## Současná hranice

Vytápěná S.05 (20 °C) je otevřeným schodištěm propojena s 0.04 a 1.03. S.01–S.04 jsou studené; garáž je s S.04 propojena volným otvorem. Pro zimní kontrolu se uvažují studené místnosti 5 °C a venek −15 °C. Teplota studeného suterénu není předem prokázaných 5 °C; pro výkon zdroje se kontrolují i nižší teploty.

- Vnitřní stěny: betonové ztracené bednění 300 mm, na studené straně 100 mm souvislé vaty +50 mm v CW50 roštu +SDK12,5 mm. Bez parozábrany na studeném líci.
- Předstěna v S.04: celá stěna k S.05 a návrat po zahradní stěně až k mezeře u komína. V S.02 celá stěna k S.05.
- Obvodové stěny S.05: betonové bednění 300 mm +XPS120 mm, λD≤0,040 +fasádní souvrství10 mm.
- Podlaha S.05: suchý prvek20 mm +PIR80 mm (λD≤0,023) +hydro5 mm +ŽB deska150 mm; nosná deska není snížena.
- Dva uzavíratelné průchody do S.02/S.04: požadavek **Ud≤1,20 W/(m²·K), celá sestava včetně rámu a těsného prahu**. Toto je specifikace dodávky, nikoli odvozená vlastnost běžných interiérových dveří.

## Plošné U

Porovnání používá aktuální přísnější tabulku ČSN73 0540-2:2025 jako návrhovou kontrolu; nenahrazuje energetické hodnocení podle vyhlášky264/2020 Sb. Požadavek na jednotlivou konstrukci a výsledné hodnocení budovy jsou různé kontroly. Podkladem hodnot je odborná přednáška k revizi normy, nikoli vlastní úplné znění normy.

| Konstrukce | Odhad U [W/(m²·K)] | Porovnávací požadavek | Výsledek a podmínka |
|---|---:|---:|---|
| Vnitřní stěna s předstěnou | 0,268; orientačně0,275 s uvedenými vruty | 0,30, přísnější případ sousedství se studenou garáží | Rezerva při souvislé100mm vrstvě; netýká se prahů a paty stěny |
| Podlaha S.05 | 0,263 s deklarovanou λ; 0,287 při λ PIR+10% | 0,45 konstrukce k zemině; splňuje i cíl0,30 | Bez započtení příznivého tepelného odporu zeminy |
| Obvodová stěna, XPS120/λ0,040 | 0,302 | 0,30 nad terénem | Těsné, nezakládat závěr na zaokrouhlení; výsledná návrhová λ má význam |
| Dveře k nevytápěným místnostem | Zadáno≤1,20 | 1,70 | Rezerva při skutečném dodání kompletní sestavy |

Pro vnější stěnu je konzervativně použita λ betonu2,3 a XPS0,040, Rsi0,13/Rse0,04, fasáda10 mm/λ0,7; vnitřní omítka se nepočítá. Stěna S.05 není celá pod zemí, zejména u uličního rohu. Nelze se u ní plošně odvolat jen na mírnější limit podzemní stěny.

U vaty je pro rošt použit návrhový předpoklad0,0428 (deklarovaná0,040 +7%), SDK0,25. Ocelový profil CW50 je modelován 0,6mm plechem a 50mm pásnicemi, rozteč600 mm. 100mm vrstva za ním je souvislá. Zjemnění sítě10/5/2,5 mm dává U0,26736/0,26770/0,26789; homogenní stěna je ověřena analyticky a tepelná bilance uzavírá. Předběžná oprava pro 2,5 vrutu Ø5mm na m² procházející100 mm izolace je asi+0,007. **Není zahrnuta libovolná konzola ani průběžný kovový profil skrz izolaci:** takové provedení vyžaduje jinou kontrolu, obvykle3D. V montáži zvolit kotvení zachovávající souvislou izolaci.

Plošné U podlahy se porovnává bez započtení zeminy; pro roční a návrhový tok k zemině je nutné jiné vymezení podle ČSN EN ISO13370. Uvedená podlaha nevyžaduje automaticky120 mm EPS: rozhoduje výsledný odpor a provedení PIR.

## Pata vnitřní stěny

Předběžný ustálený 2D výpočet řeší svislý řez betonovou stěnou, předstěnou, oběma podlahami, společnou ŽB deskou, pasem a zeminou. S.05 má20 °C, sousední místnost5 °C, spodní okraj zeminy v hloubce1,8 m pod podlahou0 °C. Nejde o změřenou teplotu zeminy ani o sezónní model. Povrchový odpor na teplé straně0,25 m²·K/W zachycuje horší omývání kouta; λ zeminy2,0. Běžný pas pod S.04–S.05 je900×600 mm, pod zahradní stěnou700×600 mm. Zjemnění sítě, změna šířky řešené oblasti a teplejší půdní hranice byly kontrolovány. Výpočet není validovaným průkazem podle ČSN EN ISO10211, neřeší3D roh, vlhkost betonu nebo proudění netěsnostmi.

| Detail | Minimum povrchu při zemině0 °C | Důsledek při20 °C /50% RH uvnitř |
|---|---:|---|
| Současný, bez vnitřní izolace | přibližně12 °C | povrchová RH kolem83%; upozornění na riziko plísní |
| Navíc60 mm Multipor na teplém líci, dotažený k PIR podlahy | přibližně15 °C | povrchová RH kolem68%; zřetelné zlepšení |

Při teplejší hranici zeminy5 °C vychází současný kout přibližně13 °C, s Multiporem kolem16 °C. To ukazuje citlivost na zeminu; nepředstavuje prokázaný provozní průběh. Při60% RH v S.05 by ani varianta s60mm Multiporem neměla velkou povrchovou rezervu. Nelze ji nazvat bezpodmínečným řešením všech vlhkostních situací.

Komín leží celý ve studené S.04, mimo aktuální hranici vytápěné S.05. Starší výpočet komína pro společně vytápěné S.04+S.05 není důkazem současného detailu. Návrat předstěny v S.04 přechází přes napojení zahradní stěny a nepřerušuje se přímo v T-spoji. Nadále zbývají prahy, ostění, stěna–strop, obvodový sokl, prostorové kouty, kotvy a prostupy.

## Kontrola při 25 °C /50% RH – 10. 12. 2026

Bez vnitřního Multiporu, při5 °C ve studené místnosti a0 °C na spodní hranici zeminy, vychází minimum povrchu **14,82 °C**. Rosný bod vzduchu25 °C /50% RH je **13,86 °C**, vypočtená RH u povrchu **93,95%**. Povrch je asi0,97 K nad rosným bodem; v tomto ustáleném výpočtu nevychází povrchová kondenzace, ale při trvání stavu jde o výrazné upozornění na riziko plísní. Vyšší teplota při stejné relativní vlhkosti znamená větší obsah vodní páry: při20 °C /50% RH měl tentýž detail11,98 °C a83,44% povrchové RH. Referenční případ20 °C byl znovu přepočten a shoduje se s předchozím výsledkem. Výsledky: `build/house2/s05_junction_25C.json`. Jde stále o předběžnou 2D kontrolu s předepsanými teplotami, nikoli sezónní simulaci vlhkosti.

## Vlhkost za Multiporem – doplnění 10. 12. 2026

Při25 °C /50% RH uvnitř,5 °C v sousední místnosti a0 °C na spodní hranici zeminy dává60mm teplostranný Multipor minimum viditelného povrchu v koutě18,75 °C, ale rozhraní beton–Multipor u paty pouze8,81 °C. Ve výšce100/300/500/1000 mm nad podlahou má kontakt přibližně9,75/11,54/12,94/14,99 °C. Bez Multiporu měl obnažený kout14,82 °C. Rosný bod vnitřního vzduchu je13,86 °C.

To potvrzuje riziko přesunu vlhkostního problému za izolaci. Pokles teploty pod rosný bod vzduchu v místnosti sám nepočítá množství kondenzátu: není známa skutečná distribuce tlaku páry, sorpce, kapilární transport ani vysychání. Tepelný výpočet proto **nedokazuje bezpečnost přidání Multiporu**. Teplý povrch a kapilární aktivita nejsou samostatným průkazem příznivé roční vlhkostní bilance. Je nutné rozlišovat omezení průniku vlhkého vzduchu (celoplošné lepení a těsné návaznosti) a difuzi páry, která může probíhat i správně nalepenou deskou.

Xella popisuje přenos a zpětné vysychání vlhkosti v kapilárně aktivním systému a pro vnitřní zateplení požaduje podrobnější dynamické vlhkostní posouzení: [Postupy pro posouzení vnitřního a vnějšího zateplení, text Xella](https://www.asb-portal.cz/stavebnictvi/zatepleni/postupy-pro-posouzeni-vnitrniho-a-vnejsiho-zatepleni). Pro tento kout nelze1D Glaserův výpočet ani pouhou2D vodivost zaměnit za propojený tepelně-vlhkostní průkaz. Multipor zůstává **tepelně slibnou, vlhkostně neověřenou variantou**; nelze jej zatím označit za spolehlivě ověřený plán B.

Číselný výstup: `build/house2/s05_multipor_interface_25C.json`. Kontakt na rozhraní je dopočten z teplot sousedních buněk a odporů půlbuněk (betonλ2,3, Multiporλ0,047), síť5 mm; není zahrnuta samostatná vrstva lepidla ani vlhkostně závislá vodivost.

## Plán B

1. **Vnější stěny:** nejjednodušší je XPS140 mm (U≈0,262), pro větší rezervu160 mm (U≈0,232). Zvýšení z120 na160 zvětší celkový obrys suterénu z9,06×9,31 na9,14×9,39 m, stále v obrysu fasády obytného podlaží9,16×9,41 m. Nenaruší vnitřní šířku schodů. Alternativou je doložená nižší návrhová λ při120 mm; s použitým betonem musí být nejvýše asi0,0398 pro samotný limit0,30, prakticky zvolit nižší hodnotu s rezervou. Silnější XPS samo neřeší patu vnitřní stěny.
2. **Vnitřní betonové paty / teplý líc:**60 mm Multipor pomůže podle 2D kontroly. Návrhová λ0,047; pouze celoplošně lepený kapilárně aktivní systém na suchém, soudržném podkladu s minerálními povrchovými vrstvami, bez dutin a bez dodatečné parozábrany. Spojit s podlahovou izolací a dořešit prahy/ostění. Výrobek umožňuje vysychání, nezaručuje však automaticky nepřítomnost vlhkosti za izolací; vnitřní povrch betonu se ochladí a je nutná kontrola konkrétního detailu.
3. **Prostorová podmínka Multiporu:**60 mm plus lepidlo/povrch zúží980mm schodišťové rameno přibližně na910 mm před započtením skutečných madel a bočnic. Není to ověřená čistá průchozí šířka. Současné50mm mezery za FCU a u HERU by nestačily; jednotky a kotvení je nutné posunout. Plošně by se zmenšila i mezipodesta a ostění obou dveří. Proto je to připravená tepelná varianta, **nikoli bezkolizní dodatečný zásah**. Před schválením ověřit čisté rozměry schodů, dveří a servis HERU; případně izolovat jen potřebnou patu/navazující detail po novém posouzení.

## Návazné aktualizace

A/B, PBŘ a VYT/VZT/ZTI nyní rozlišují vytápěnou S.05 a studené S.01–S.04. A/B mají aktuální plochy179,13 m² a obestavěný prostor816,1 m³. Výpočty VYT již nevyžadují odstraněnou SK7 a nepočítají strop S.05 jako ztrátu do studeného suterénu. Při −15 °C venku a5 °C ve studené části vychází návrhová kontrola celého domu asi4,96 kW, proti LG5,83 kW při A−15/W40; společná větev S.05+0.04+1.03 asi1,16 kW. Kontrola bez přínosu teplejší koupelny dává asi1,25 kW. Tato rezerva není průkazem tepelné obálky ani přirozeného proudění.

Návrhové alternativy se záměrně nepřenesly do oficiálních skladeb jako již vybrané řešení. Před předáním konečných podkladů PENB je nutné uzavřít výše uvedený detail a parametry XPS.

## Reprodukce a zdroje

- `.venv-pdf/bin/python s05_insulation_check.py` → `build/house2/s05_insulation_check.json` a obrázek teplotního pole. Jde o výpočet aktuálně popsané skladby; při změně geometrie upravit také řez a předpoklady skriptu.
- `heating_loss.py`, `heating_checks.py`, `cooling_estimate.py`, `heating_design.py` přepočítávají návazné přílohy; vyžadují aktuální IFC. `heating_stairwell_check.py` je samostatná konzervativní kontrola bez příznivého přestupu z koupelny.
- [Ing. Roman Šubrt – změny ČSN73 0540-2, Defekty budov2025](https://defektybudov.vstecb.cz/wp-content/uploads/2025/11/01-DefektyBudov_2025-Subrt-WEB.pdf), zejména tabulky stěn/podlah a dveří; upozornění na kovové mosty.
- [Xella – Multipor, technické vlastnosti a vnitřní aplikace](https://www.xella.cz/cs_CZ/pracovni-postupy-multipor). Návrhová λ0,047 pro60–200mm desky je též v produktovém katalogu Xella2025; deklarovanou hodnotu nezaměňovat za návrhovou.
- [ISO13370 – přenos tepla zeminou](https://www.iso.org/standard/65716.html).
