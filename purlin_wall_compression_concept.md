# Vaznice – tlakové opření o zdivo mezi vaznicemi

Koncepční zkouška, **13. 12. 2026**. Podnět stavebníka: využít část stěny mezi
vaznicemi jako tlačenou rozpěru pro jejich převážně dovnitř působící síly.
Jde o návrhovou možnost; geometrie domu ani výkresy nebyly změněny.

## Princip

**Souvislý a správně uložený pás stěny mezi vnitřními boky vaznic může působit
jako tlaková rozpěra.** Vodorovná síla se přenese bočním otlačením dřeva,
kontaktní úpravou a tlakem ve zdivu; pro tuto složku nemusí veškerou sílu
přenášet ocelová kotva nebo tření pod vaznicí.

Při dvojici stejně velkých protisměrných sil H přenáší pás stěny osový tlak
**H, nikoli 2H**. Pokud jsou síly rozdílné, jejich nevyrovnaná část se musí
přenést do stěny pod pásem a dále do nosného systému. Pás není náhradou
celkové kontroly stěny, jejích otvorů a překladů.

## Prostor v současné geometrii

- Vaznice 180 × 260 mm mají osy x = 3,10 a 5,64 m. Vnitřní boky jsou
  x = **3,19 a 5,55 m**, tedy světlý tlakový pás délky **2,36 m**.
- Horní úroveň stávajících štítových a prostřední nosné stěny je v modelu
  vodorovně oříznuta **u spodního líce vaznic**. Stávající zdivo tedy zatím
  nezajišťuje plný boční kontakt podle této nové úvahy.
- Zvýšení zdiva pouze mezi vaznicemi k jejich hornímu líci může vytvořit
  kontakt až na **260 mm výšky**. Vnitřní bok je pod spodním lícem krokví
  přibližně **56,5 mm**; nejde o bezkolizní povolení vyplnit libovolně vše
  kolem dřeva. Zachovat potřebnou vůli u krokví, izolaci, požární a vlhkostní
  návaznosti a dodržet rozměrové tolerance.
- Otvory v prostřední stěně jsou níže než tento horní pás. Velký průchod
  x = 1,995–4,620 m se nachází i pod P1; jeho překlad a zdivo nad ním zůstávají
  samostatnou svislou nosnou cestou.

## Předběžná průměrná boční napětí

Uvažuje se plný kontakt po celé výšce 260 mm a celé tloušťce stěny v místě
vaznice. Hodnoty H jsou zaokrouhlené obálky dosavadních MSÚ od tíhy a sněhu,
včetně zkoušky uvolněného torzního uložení; vítr zde není zahrnut.

**σ = H / (tloušťka stěny × skutečná výška bočního kontaktu).**

| Uložení | H [kN] | Tloušťka stěny [mm] | Kontaktní plocha [m²] | Průměrné napětí [MPa] |
|---|---:|---:|---:|---:|
| Uliční a zahradní štít | 10 | 240 | 0,0624 | 0,160 |
| Prostřední stěna | 17 | 300 | 0,0780 | 0,218 |

Pro C22 je při kmod = 0,8 a γM = 1,3 základní návrhová pevnost dřeva v tlaku
kolmo k vláknům **0,8 × 2,4 / 1,3 = 1,477 MPa**. Samotné průměrné boční
otlačení dřeva tak vychází nejvýše přibližně **15 %**, bez započtení příznivého
zvětšení lokální únosnosti. Nejde o průkaz zdiva ani skutečně rovnoměrného
kontaktu po celé ploše. Menší či nerovnoměrná kontaktní plocha zvýší napětí.

## Co je nutné zachovat a ověřit

1. **Nosný pás v tlaku.** Souvislé, provázané zdivo, vhodně vyplněné spáry
   ve směru přenosu a skutečná boční opora. Deklarovaná pevnost zdiva kolmo
   k ložným spárám se nesmí bez podkladu převzít jako návrhová pevnost ve
   vodorovném směru. Porfix PDK má běžně suché styčné spáry; kontakt a
   provedení krátkého tlakového pásu se musí určit pro tuto funkci.
2. **Přenos nevyrovnané síly.** U jednostranného sněhu byly do celé stěny
   vyčísleny výslednice až přibližně 6,05 / 10,43 / 4,77 kN. Těm se musí
   podřídit napojení horního pásu a vlastní stěny včetně otvorů.
3. **Kontakt se dřevem.** Boční tlak se musí přenášet definovanou opěrnou
   plochou; konstrukce nesmí spoléhat na montážní pěnu ani na to, že
   náhodná malta vyplní spáru po celé ploše. Zohlednit vysychání a pohyb
   dřeva i ochranu proti vlhkosti; nevytvářet nepromyšlené úplné zazdění
   dřevěného prvku.
4. **Další směry a nadzvednutí.** Pás přenáší tlak. Při oddálení vaznice
   nebo obrácení síly se kontakt může otevřít; samotný pás nepřenese tah
   ani sání větru. Potřebné kotvení a zajištění proti přetočení tím nejsou
   automaticky nahrazeny.

## Proveditelná záloha pro koncepci

Pokud by samotný pórobeton nebo kontaktní detail nevyhověl, stejný princip
lze dále navrhnout jako **vyztužený betonový tlakový pás / lokální vyztužená
uložení** v horní části stěny mezi vaznicemi, v prostoru stávající geometrie.
To poskytuje také možný podklad pro boční zajištění; zde však ještě nejsou
dimenzovány jeho výztuž, spáry ani kotvy.

**Závěr:** návrh je fyzikálně správný a prostorově věrohodný způsob převzetí
dosavadního vnitřního příčného tlaku bez další vzpěry v místnosti. Nízká
průměrná napětí sama o sobě ještě neuzavírají návrh zdiva ani větrné kotvení.
V dalším kroku lze ověřit konkrétní tlakový pás; detail všech šroubů není
podmínkou tohoto koncepčního ověření.

Podklady: [reakce do stěn](purlin_lateral_check.md), aktuální `house2.py`,
materiálový registr `materials.py`;
[Swedish Wood – C22 a tlak kolmo k vláknům](https://www.svenskttra.se/siteassets/5-publikationer/pdfer/sw-design-of-timber-structures-vol2-2022.pdf);
[PORFIX P2-440 – výrobní údaje](https://www.porfix.cz/produkty/porobetonove-zdivo/tvarnice-porfix-p10/).
Svislá deklarovaná pevnost Porfix zde není použita jako vodorovná únosnost.

## Alternativa – dřevěná rozpěra nad stěnou, 14. 12. 2026

Stejnou tlakovou funkci může předběžně převzít **dřevěný příčný trám
160 × 160 mm, C22**, mezi vnitřními boky vaznic, délky **2,36 m**,
v řadě jejich zděného uložení. Jde o možnou alternativu k vyzdění tlakového
pásu, nikoli již provedenou změnu modelu.

Při ose trámu ve výšce osy vaznic je spodní líc trámu **50 mm nad současným
horním lícem stěny** (vaznice 260 mm, trám 160 mm). Stejný průřez a princip
používají současné příčné trámy; prostorově zde tedy nejde o další sloupek
nebo vzpěru zasahující do místnosti.

Předběžná kontrola nezářezovaného trámu s plným čelním kontaktem, bez
zkrácení vzpěrné délky podporou stěny:

- A = 0,0256 m², i = 0,16/√12 m, Lcr = 2,36 m, C22 E005 = 6 700 MPa.
- kmod = 0,8, γM = 1,3; fc,0,d = 12,308 MPa.
- Relativní štíhlost 0,889; pro rostlé dřevo βc = 0,2, kc = 0,769.
- **Návrhová vzpěrná únosnost v prostém tlaku ≈ 242 kN.** Při reprezentativní
  síle 17 kN je využití přibližně **7 %**; při 26 kN přibližně **11 %**.
- Na boku vaznice se kontroluje tlak **kolmo k vláknům**, ne podélná pevnost
  rozpěry. Při plném kontaktu 160 × 160 mm dává 17 kN napětí **0,664 MPa**,
  tedy přibližně **45 %** základní návrhové pevnosti C22 fc,90,d = 1,477 MPa.
  Při 26 kN jde přibližně o **69 %**. Bez příznivého zvětšení kontaktní plochy
  nebo koeficientu kc,90.

Síla 17 kN je řádová obálka dosavadního bočního uložení do stěny; 26 kN je
srovnávací hodnota nejvíce zatíženého současného příčného trámu. **Nejde o
přesně stanovenou sílu nové rozpěry:** přidání trámu a případná změna
bočního uložení vaznice přerozdělí reakce. Zatížení při větru není stanoveno
těmito dvěma srovnávacími hodnotami.

Pro tuto tlakovou nosnou cestu je podstatný těsný a rovný čelní kontakt,
zachování účinné plochy při sesychání a zajištění trámu proti vypadnutí,
posunu a přetočení. Vruty mohou udržovat polohu; nesmí být bez výpočtu
považovány za náhradu chybějícího čelního opření. Potřebná vazba pro tah,
vítr a nadzvednutí zůstává samostatnou funkcí spoje. Výše uvedená kontrola
prostého tlaku není úplnou kontrolou současného ohybu, spojů a kotvení.

**Závěr pro koncepci:** dřevěná rozpěra uvedeného průřezu má pro dosavadní
vnitřní příčný tlak věrohodnou prostorovou i průřezovou rezervu. Umožňuje
přenést vyrovnanou část tlaku mezi vaznicemi bez závislosti na vodorovné
únosnosti nového pásu pórobetonu. Nevyrovnané zatížení celé dvojice musí
nadále přejít do skutečně zajištěných stěn nebo pozednic.
