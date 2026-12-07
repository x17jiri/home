# ČOV podklady a otevřené návaznosti

Interní poznámky k objektu IS01, 7. 12. 2026. Nejsou součástí vydávané technické zprávy.

## Zdroj a umístění zprávy

Výchozím místním podkladem je `/home/spock/Documents/PD_Zouhar/projekt/IS02_DOMOVNÍ ČISTÍRNA ODPADNÍCH VOD/AB_TZ DČOV.pdf`, říjen 2021, spolu s původní situací a podélným profilem. Jde o předchozí návrh na stejném pozemku; jeho délky, výšky a povolení se nepřenášejí automaticky.

Nový zdroj je `official/IS01/D. Dokumentace domovní ČOV/src/IS01-D.1. Technická zpráva.md`; PDF se exportuje do nadřazené složky. Dokument zahrnuje identifikační a souhrnné údaje objektu a jeho technické řešení. Společné části A až C zůstávají na úrovni celého záměru; nevzniká druhý samostatný soubor společných A a B. [Vyhláška 131/2024 Sb., § 2 odst. 2](https://www.zakonyprolidi.cz/cs/2024-131#p2-2)

## Potvrzené zadání a návrhové předpoklady

- Investor Ing. Jiří Bobek; hl. ing. projektu Ing. Josef Chovan podle společné A. Vodohospodářský projektant není přidělen; zpráva mu nepřisuzuje autorizaci IP00 uvedenou u hlavního projektanta.
- Čtyři obyvatelé. AS-VARIOcomp 5K podle stávající B.
- Stavebník potvrdil, že odvodňovací příkop a dešťová kanalizace v obou projektech jsou tentýž navazující systém. Jde o potvrzení identity systému, nikoli geodetické ověření skutečně provedeného potrubí či podmínek jeho využití.
- Pro velikost ČOV se uvažuje 4 × 150 l/den = 0,60 m³/den a 4 × 60 g BSK₅/den = 0,24 kg/den. Oba ukazatele jsou 80 % jmenovité kapacity 0,75 m³/den a 0,30 kg/den. Zvýšený odtok je návrhový předpoklad, nikoli nová roční bilance spotřeby vody v B.
- ZTI zatím uvádí 0,46 m³/den. Jeho starší tabulka spotřeby a zařizovacích předmětů zůstává k samostatné opravě. Návrhová kontrola ČOV na této hodnotě nezávisí.
- Datum ±0,000 = 418,070 m Bpv, suterénní podlaha 415,340 m Bpv. Ověřeno z aktuálních parametrů domu. Nejde o kótu dna venkovní přípojky.

## Výrobní podklady

[ASIO produktová stránka AS-VARIOcomp K](https://www.asio.cz/cz/p/2.cistirna-odpadnich-vod-as-variocomp-k) uvádí technologii a zpřístupňuje níže uvedené dokumenty. Pro zprávu jsou použity podklady od výrobce, ne údaje prodejců.

- [Projekční a instalační podklady, od 23. 5. 2023](https://www.asio.cz/download/_/materialy-variocomp-k/pip_as-variocomp_2023_05_23_cz.pdf): kapitoly 7, 9 a 15. Katalogové rozměry základního K nejsou rozměry variant PB/SV. Příkon referenčního Secoh JDK-60 je 40 W při 20 kPa; podmínky umístění zahrnují teplotu 5 až 40 °C. Energetická kontrola nepřetržitého běhu: 0,040 × 24 = 0,96 kWh/den. Rezerva 0,10 kW v textu je projektové zadání elektro, nikoli katalogový příkon.
- [Prospekt AS-VARIOcomp K](https://www.asio.cz/download/_/p.2/20220830123542.as-variocomp-k_prospekt_01_2021.pdf): popis technologie a jmenovitá velikost zařízení. Konstrukční variantu musí určit skutečné uložení.
- [Návod k obsluze a údržbě, 29. 8. 2022](https://www.asio.cz/download/_/materialy-variocomp-k/no_as-variocomp_k_2022_08_29.pdf): provoz, kontroly, údržba, kal a poruchové stavy.
- [Prohlášení o vlastnostech zpřístupněné výrobcem](https://www.asio.cz/download/_/materialy-variocomp-k/pov-as-variocomp_k.pdf): pro finální dodávku převzít dokument pro skutečnou variantu. Zpráva nestanovuje vlastní individuální limity vypouštění pouhým převzetím produktového listu.

## Následující kroky

1. ČOV je předběžně zakreslena v C.3 před uličním západním rohem domu. Střed zůstává na schváleném místě: 3,80 m před uliční fasádou a 0,60 m východně od roviny západní fasády; modelové souřadnice (8,35; −4,01) m. Kvůli provozu aut v okolí byl pro řez osazením zvolen K/PB, průměr 1,510 m; nová světlá vzdálenost pláště je 3,045 m. Změna průměru neposouvá střed. Společné parametry situace a řezu jsou v `cov_design.py`. Nejde o ověření ochranných pásem skutečných podzemních sítí. Přenést také odtok z původní situace, potvrdit polohu a skutečně využitelné stávající úseky.
2. Udělat podélný profil z aktuálního suterénního vývodu ke skutečnému napojení. Nepřebírat 2,4 m a 19,9 m potrubí ani původní absolutní kóty.
3. K/PB je předběžně zvoleno kvůli zatížení zpevněného předprostoru. Potvrdit podzemní vodu; nad deskou je nutné K/PB-SV a jeho odlišné výšky. Doprava je u základního K vyloučena i v okolí v dosahu hloubky osazení (ASIO, kap. 4). Poklop a přístupová šachta nejsou automaticky součástí dodávky K/PB. Doplnit návrh celé sestavy a statiku desky; výkresových 150 mm a 600 mm pracovního prostoru jsou předběžné hodnoty.
4. Umístit dmychadlo se splněním podmínek výrobce. Nevytápěný suterén ani venkovní kontejner nejsou automatickým dokladem zajištění minimální teploty; vyřešit skutečné prostředí. Na tomto stupni není místo dmychadla závazně určeno.
5. Doplnit do ELE samostatný vývod a ochrany a do ZTI návaznost vývodu, vzorkování a odvětrání. Nový vývod zatím není zakreslen ve schématu rozvaděče.
6. Sjednotit společné A, B a C s konkrétním IS01, skutečně dotčenými parcelami a podmínkami odvádění. Parcely 343/146 a 115/1 v předchozí dokumentaci nejsou automaticky novým výkopovým záborem.
7. Při dokončení doplnit zpracovatele a jeho vodohospodářskou autorizaci a odpovídající doklady. Případné přísnější požadavky na kvalitu odtoku mohou vyžadovat doplnění technologie; základní varianta není bez těchto podmínek konečným vodoprávním návrhem.

Původní tvrzení o 0,95 m², spotřebě 0,3 kWh/den, hotových souhlasech, nulovém hluku, vyřešeném zemním objemu 34,5 m³ ani označení třídy E jako požární odolnosti nejsou do nové zprávy přenesena.

## Řez osazením IS01-D.2-01

Generátor `python cov_section.py` vytváří PDF v objektové složce IS01 a editovatelný SVG v jejím `src`. Výchozím grafickým podkladem je původní `D1_VZPR.pdf`, ale geometrie nádrže, poloha a hladiny jsou nové. Dům je v řezu částečný, stoupačka ukazuje jen princip odvětrání a nenahrazuje trasu ZTI.

Katalog K/PB: ASIO, str. 35–36, D = 1510 mm, H1 = 1670 mm, Hv = 1350 mm, Ho = 1270 mm. Výšky Hv/Ho jsou ve schématu vztaženy ke spodní hraně přípojek. Vnitřní technologické dělení v našem řezu je schematické, nejde o výrobní dokumentaci.

Předběžná ÚT 415,300 m Bpv navazuje na návrhový uliční západní terén domu; není zaměřením terénu přímo v ose nádrže. Výchozí domovní dno 414,760 m je odvozeno z osy schématu 0,50 m pod podlahou suterénu a poloviny vnějšího průměru 160 mm. Jde o předběžnou spodní obálku potrubí, ne přesné zaměřené vnitřní dno. Při 2 % na 3,045 m vychází přítok 414,699, odtok 414,619, dno nádrže 413,349 a spodní hrana 150mm desky 413,199 m Bpv. Tyto kóty jsou ve výkresu označeny hvězdičkou; musí je sjednotit skutečný podélný profil, včetně půdorysné délky trasy, která může být větší než přímý odstup od domu. Kóty starého vyústění nejsou tímto potvrzeny.

Kontrola nového obalu Ø1,510 m: zůstává na pozemku, od nejbližšího zakresleného auta je 2,882 m a od schematické trasy NN 0,222 m. Poslední údaj není vyhovující odstup doložený podle skutečné trasy a ochranných podmínek; v navazující koordinaci ověřit NN včetně výkopu a případně upravit vedení. Střed ČOV se při změně varianty neposunul.
