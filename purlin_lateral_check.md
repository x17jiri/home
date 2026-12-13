# Vaznice – příčný posun a proveditelnost zajištění

Kontrola koncepce pro povolení, **13. 12. 2026**. Výpočet:
`purlin_lateral_check.py`; podrobná data a kontrolní součty:
`build/house2/purlin_lateral_check/results.json`.

## Zadání a význam výsledku

Ověřit předpoklad, že dvě vaznice propojené příčnými trámy a zajištěné ve
zdivu mohou mít dostatečně malé příčné pohyby bez dalších šikmých vzpěr
u sloupků. Souřadnice X je napříč domem, Y podél vaznic a Z svisle.

Jde o kontrolu příčného pohybu při tíze a sněhu a o citlivost na idealizaci
podpor. Není to dosud průkaz celého zavětrování při větru, únosnosti kotev
ani poddajnosti skutečného zdiva.

## Model

- Aktuální geometrie z `house2.py`: vaznice 180 × 260 mm, sloupky 160 × 160 mm,
  sedla délky 1,50 m, čtyři skutečné řady příčných trámů 160 × 160 mm a všechny
  dvojice kleštin. Vaznice jsou průběžné v jednom kuse.
- Plná tíha vrstev 150 kg/m² šikmé střechy, vlastní tíha dřeva 450 kg/m³,
  g = 9,81 m/s². Sníh 1,50 kN/m² vodorovné plochy: celá střecha, pouze východ,
  pouze západ, a případ samotné tíhy. MSÚ 1,35 G + 1,50 S.
- Bez diagonálních vzpěr a bez započtení deskového působení záklopu.
- Ideální posuvné nebo pevné příčné uložení krokví na pozednicích. Ve směru Y
  zůstávají krokve zajištěné; toto není test volného podélného zavětrování.
- Spoje příčných trámů a kleštin přenášejí osovou sílu bez prokluzu. Model
  jejich únosnost nepovažuje za doloženou pouze tím, že jsou zakreslené.
- V základních variantách jsou zděné podpory vaznic pevné v posunech. Citlivost
  je navíc ověřena pružinami 5,0 a 0,5 kN/mm v příčném směru každého uložení.
  Tyto tuhosti jsou zkušební vstupy, nikoli odvozené vlastnosti kotev nebo stěn.
- Samostatně vyzkoušeno uvolnění torzního podepření vaznic ve zdivu; ostatní
  skutečné vazby střechy zůstávají. Stabilita této varianty nedokládá únosnost
  detailu proti přetočení.

## Výsledky při tíze a sněhu

Posuny jsou okamžité, absolutní posuny osy vaznice ve směru X. Nejsou to
konečné průhyby s dotvarováním ani pohyb skutečného zdiva.

| Varianta | Největší posun vaznice X [mm] | Největší posun nad sloupkem [mm] | Největší návrhová síla Fx do zděného uložení [kN] |
|---|---:|---:|---:|
| Posuvné krokve, pevné zděné podpory | 0,609 | 0,082 | 12,38 |
| Příčně pevné krokve, pevné zděné podpory | 0,752 | 0,632 | 13,83 |
| Posuvné krokve, vynechané čtyři příčné trámy | 2,071 | 2,071 | 27,91 |
| Posuvné krokve, zděné podpory Kx = 5 kN/mm | 0,565 | 0,083 | 0,92 |
| Posuvné krokve, zděné podpory Kx = 0,5 kN/mm | 0,562 | 0,084 | 0,10 |
| Posuvné krokve, uvolněné torzní podepření ve zdivu | 0,660 | 0,085 | 16,47 |

Změna tuhosti podpor přerozděluje vnitřní síly. Menší reakce v pružné podpoře
není její větší únosností ani důvodem navrhovat kotvy pouze na malou reakci
jedné zvolené pružinové varianty. Pro koncepci se zachová obálka realistických
uložení. Lokální spojová poddajnost příčných trámů zatím není proměnnou tohoto
výpočtu; varianta s jejich odstraněním představuje výrazně horší srovnání,
ale sama neprokazuje rezervu pro libovolně poddajné skutečné spoje.

### Porovnání vodorovných a svislých sil

V nejvíce zatíženém prostředním zděném uložení jedné vaznice:

- Posuvné krokve, plný sníh: **Fx = 12,38 kN**, svislá síla **53,43 kN**,
  poměr přibližně **23 %**.
- Příčně pevné krokve, jednostranný sníh: **Fx = 13,83 kN**, svislá síla
  **28,92 kN**, poměr přibližně **48 %**.
- Největší osová síla příčného trámu v základních případech: **25,20 kN**;
  dvojice kleštin až **17,92 kN**. Při zkoušené poddajnosti zděných podpor
  příčný trám až **25,67 kN**, kleštiny až **18,32 kN**.

Vodorovné síly jsou menší než svislé, ale nejsou zanedbatelné. Pro stabilitu
se **nezapočítává tření z gravitačního přitížení**. Spoje musí skutečně přenášet
potřebné síly oběma směry a jejich uložení musí být prostorově zajištěné.

### Obálka příčných sil do jednotlivých stěn

Upřesnění pro současný stav **bez zkušebního přidaného zahradního trámu**.
Jde o návrhové síly MSÚ od tíhy a sněhu, včetně součinitelů zatížení;
větrné účinky zde dosud nejsou. Hodnoty se vztahují na **jedno uložení jedné
vaznice**, nikoli součet absolutních sil obou vaznic.

| Stěna | y [m] | Posuvné/pevné krokve, obálka Fx [kN] | Včetně zkoušky uvolněného torzního uložení [kN] |
|---|---:|---:|---:|
| Uliční štít | 0,12 | 9,06 | 9,92 |
| Prostřední stěna | 5,37 | 13,83 | 16,47 |
| Zahradní štít | 8,87 | 8,52 | 9,99 |

Prozatímní řádový požadavek gravitační/sněhové koncepce je tedy přibližně
**10 / 17 / 10 kN na jedno uložení**. Maximální svislé a vodorovné účinky
je nutné při navazujícím posouzení kombinovat ze stejného zatěžovacího stavu,
ne automaticky sčítat nezávislá maxima tabulek.

Příčné síly Fx leží v rovině těchto stěn, nikoli kolmo na jejich plochu.
Při plném sněhu působí do stěny z P1 síla směrem +X a z P2 směrem −X:
jde převážně o dvojici tlačící mezi uloženími směrem ke středu domu.
Nulový součet sil této dvojice neodstraňuje místní sílu v každém spoji.
Otvory a překlady pod uložením rovněž nelze při ověření nosné cesty ignorovat.

U jednostranného sněhu s příčně pevnými krokvemi se síly úplně nevyruší.
Největší výslednice do celé stěny je přibližně **6,05 kN na uličním štítu,
10,43 kN na prostřední stěně a 4,77 kN na zahradním štítu**. Stále musí
existovat návazná cesta do spodních stěn, stropů a věnců.

Z těchto reakcí zatím nelze prohlásit únosnost skutečného kotevního detailu
ani zdiva za ověřenou. Pro koncepci lze dále ověřit pozitivní boční zajištění
vaznic v místních vyztužených uloženích nebo přenos k existujícímu věnci;
konkrétní řešení musí přenést i současnou svislou reakci, nikoli jen hodnotu Fx.
Výpis obálek je uložen v `build/house2/purlin_lateral_check/wall_forces.csv`.

## Co příčné trámy zajišťují

Pro rozlišení pohybů byly nad sloupky přidány dvě diagnostické síly, vždy
**1 kN na každou vaznici**. Vyhodnocuje se změna proti stavu samotné tíhy;
nejde o větrné zatížení ani návrhovou kombinaci větru.

| Posuvné krokve, pevné zděné podpory | Se čtyřmi příčnými trámy | Bez příčných trámů, kleštiny ponechány |
|---|---:|---:|
| Obě síly stejným směrem: společný přírůstek posunu | 1,581 mm | 1,581 mm |
| Síly proti sobě: změna vzdálenosti vaznic | 0,0088 mm | 0,2194 mm |

Trámy velmi účinně omezují **vzájemnou změnu vzdálenosti** vaznic. Samy však
nezajišťují dvojici proti **společnému posunu**. Ten přenášejí vaznice do
zděných podpor a podle zvoleného detailu i krokve do kotvených pozednic.
Při příčně pevném uložení krokví je společný přírůstek posunu v diagnostické
zkoušce pouze **0,224 mm**.

### Sdílení zatížení při síle pouze na jednu vaznici

Upřesnění na základě dotazu stavebníka: smyslem příčných trámů je také zapojit
druhou vaznici do ohybu, když se z boku zatíží jen jedna. Toto působení je
správné; předchozí zkouška společného pohybu je nevyvrací.

Přímá zkouška 1 kN ve směru +X na **P1 nad sloupkem**, s posuvnými krokvemi
a pevnými zděnými podporami, dává následující přírůstky proti samotné tíze:

| Sestava | Zatížená P1 [mm] | Druhá P2 [mm] |
|---|---:|---:|
| Současná střecha se čtyřmi příčnými trámy | 0,7925 | 0,7881 |
| Bez těchto trámů, ostatní střecha a kleštiny ponechány | 0,8452 | 0,7354 |

Obě vaznice se při zatížení jediné pohybují téměř společně a přenášejí
zatížení do podpor. Odstranění čtyř příčných trámů nevytvoří dvě nezávislé
vaznice: dále je propojují krokve a kleštiny. Z tohoto porovnání proto nelze
očekávat dvojnásobný průhyb. U dvou jinak nezávislých shodných nosníků by
ideální propojení v místě síly mohlo rozdělit sílu přibližně napůl.

Sloupky jsou v tomto modelu kloubově uložené a netvoří příčné ztužení.
Jejich vodorovné reakce jsou v numerické toleranci nulové, i ve zkoušce
jednostrannou silou. U skutečných spojů může být určitá boční tuhost, ale
tento závěr ji nezapočítává.

Ve variantě posuvných krokví s plným sněhem je posun u sloupku pouze
**0,082 mm**; největší příčný posun **0,609 mm** je v zahradním poli kolem
**y = 7,20 m**. Sloupek v y = 2,740 m je přitom téměř přesně uprostřed
uličního bočně podepřeného pole 0,120–5,370 m (střed 2,745 m), tedy nejde
o podstatné vyosení sloupku z poloviny tohoto pole. Malý posun zde souvisí
s propojením vaznic v této řadě a s tvarem zatížení; není účinkem pevné boční
podpory ve sloupku.

Reprodukovatelná přímá zkouška a profily posunů:
`purlin_load_sharing_check.py`,
`build/house2/purlin_load_sharing_check/results.json`.

## Závěr pro koncepci povolení

**Současné uspořádání má při tíze a uvažovaném sněhu malou příčnou deformaci.
Tato kontrola nevyvolává potřebu dalších šikmých vzpěr u sloupků ani změnu
dispozice.** Základem závěru je zachování příčných trámů, kleštin a skutečně
zajištěných podpor, ne pouhá vlastní tíha střechy.

Pro proveditelnou návaznost ponechat:

1. Pozitivní přenos osových sil příčných trámů a kleštin; pro současnou
   gravitační/sněhovou obálku počítat řádově s **26 kN na spoj příčného trámu**.
   Nejde o definitivní hodnotu po započtení větru.
2. Skutečné příčné zajištění vaznic ve zděných uloženích; dosavadní zkoušky
   dávají obálku přibližně **17 kN na jedno uložení**. Samotné volné položení
   na zdivo se nepovažuje za realizaci pevné podpory.
3. Vhodný podklad kotev. V modelu je horní obvodový věnec vodorovný v úrovni
   nadezdívky, zatímco vaznice leží výše na štítovém zdivu. Nelze automaticky
   předpokládat betonový věnec přímo pod každou vaznicí. Pokud by samotné
   zdivo neumožnilo vhodné kotvení, koncepční zálohou je místní vyztužené
   betonové uložení či vazba k věnci; jeho rozměry a přenos sil se ověří v
   návazném návrhu. Toto řešení zde není ještě prohlášeno za dimenzované.
4. Základní kontrolu větru a podélného zajištění střechy. Pokud vyžaduje
   další zavětrování, přednostně ověřit řešení v rovině střechy bez šikmých
   vzpěr zasahujících do místností. Jeho proveditelnost zatím není uzavřena
   touto příčnou gravitační analýzou.

Celkové tvrzení „střecha nepotřebuje žádné další zavětrování“ by přesahovalo
rozsah těchto výsledků. Závěr je užší: **příčné zajištění vaznic kolem sloupků
je v současném systému věrohodné a neukazuje zásadní dispoziční problém**;
větrná koncepce a nosný podklad kotev zůstávají k ověření.

## Ověření a podklad

Rovnováha sil a momentů je nezávisle kontrolována pro každou kombinaci všech
šesti variant. Společný posun při jednotkové zkoušce je s příčnými trámy a bez
nich shodný s relativní odchylkou pod 10⁻⁷. Záporné tuhosti ani umělé příčné
pružiny u sloupků nebyly přidány.

[Swedish Wood – Design of timber structures, Volume 1 (2022), kapitola 6](https://www.svenskttra.se/siteassets/5-publikationer/pdfer/sw-design-of-timber-structures-vol1-2022.pdf)
popisuje význam prostorového ztužení a přenos sil přes střešní rovinu do
stabilizujících stěn. Tento princip nelze nahradit pouhou velikostí svislého
zatížení.
