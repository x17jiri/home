# ČOV podklady a otevřené návaznosti

Interní poznámky k objektu IS01, aktualizace 8. 12. 2026. Nejsou součástí vydávané technické zprávy.

## Zdroj a umístění zprávy

Výchozím místním podkladem je `/home/spock/Documents/PD_Zouhar/projekt/IS02_DOMOVNÍ ČISTÍRNA ODPADNÍCH VOD/AB_TZ DČOV.pdf`, říjen 2021, spolu s původní situací a podélným profilem. Jde o předchozí návrh na stejném pozemku; jeho délky, výšky a povolení se nepřenášejí automaticky.

Nový zdroj je `official/IS01/D. Dokumentace domovní ČOV/src/IS01-D.1. Technická zpráva.md`; PDF se exportuje do nadřazené složky. Dokument zahrnuje identifikační a souhrnné údaje objektu a jeho technické řešení. Společné části A až C zůstávají na úrovni celého záměru; nevzniká druhý samostatný soubor společných A a B. [Vyhláška 131/2024 Sb., § 2 odst. 2](https://www.zakonyprolidi.cz/cs/2024-131#p2-2)

## Potvrzené zadání a návrhové předpoklady

- Investor Ing. Jiří Bobek; hl. ing. projektu Ing. Josef Chovan podle společné A. Vodohospodářský projektant není přidělen; zpráva mu nepřisuzuje autorizaci IP00 uvedenou u hlavního projektanta.
- Čtyři obyvatelé. Společné A/B uvádějí obecně ČOV pro 5 EO; konkrétní AS-VARIOcomp 5K/PB stanovuje samostatná dokumentace IS01.
- Stavebník potvrdil, že odvodňovací příkop a dešťová kanalizace v obou projektech jsou tentýž navazující systém. Jde o potvrzení identity systému, nikoli geodetické ověření skutečně provedeného potrubí či podmínek jeho využití.
- Pro velikost ČOV se uvažuje 4 × 150 l/den = 0,60 m³/den a 4 × 60 g BSK₅/den = 0,24 kg/den. Oba ukazatele jsou 80 % jmenovité kapacity 0,75 m³/den a 0,30 kg/den. Zvýšený odtok je návrhový předpoklad, nikoli nová roční bilance spotřeby vody v B.
- ZTI zatím uvádí 0,46 m³/den. Jeho starší tabulka spotřeby a zařizovacích předmětů zůstává k samostatné opravě. Návrhová kontrola ČOV na této hodnotě nezávisí.
- Datum ±0,000 = 418,070 m Bpv, suterénní podlaha 415,340 m Bpv. Ověřeno z aktuálních parametrů domu. Nejde o kótu dna venkovní přípojky.

## Výpočet množství odpadních vod

Samostatný výpočet je `official/IS01/D. Dokumentace domovní ČOV/src/IS01-D.3-01. Výpočet množství odpadních vod.md`, PDF v nadřazené složce. Převzat je počet čtyř osob a struktura bilančního výpočtu, ale měrný návrhový odtok je sjednocen se zprávou IS01 na 150 l/(os.·den). Denní odtok 600 l, roční návrhový ekvivalent 219 m³, průměrný měsíční 18,25 m³. Nejde o změnu skutečné roční spotřeby vody v B.

Součinitel kh = 4,8 je ponechán jako projektový předpoklad pro orientační hodinovou bilanci: 25 × 4,8 = 120 l/h = 0,03333 l/s. Není pro čtyřčlennou domácnost doložen jako normový okamžitý maximální průtok a takto není ve výstupu označen; nepoužít k dimenzování DN160 ani jako limit odtoku. [VUT, doplňkové učební texty](https://www.fce.vutbr.cz/tzb/vrana.j/) rozlišují dimenzování podle zařizovacích předmětů od bilančních přítoků na ČOV. Původní list používá 35 m³/(os.·rok), tedy 95,9 l/(os.·den), a má v násobení pro Qmax překlep 0,00333 místo 0,00444; do nového listu se tento řádek nepřenáší jako návrhové maximum.

## Výrobní podklady

[ASIO produktová stránka AS-VARIOcomp K](https://www.asio.cz/cz/p/2.cistirna-odpadnich-vod-as-variocomp-k) uvádí technologii a zpřístupňuje níže uvedené dokumenty. Pro zprávu jsou použity podklady od výrobce, ne údaje prodejců.

- [Projekční a instalační podklady, od 23. 5. 2023](https://www.asio.cz/download/_/materialy-variocomp-k/pip_as-variocomp_2023_05_23_cz.pdf): kapitoly 7, 9 a 15. Katalogové rozměry základního K nejsou rozměry variant PB/SV. Příkon referenčního Secoh JDK-60 je 40 W při 20 kPa; podmínky umístění zahrnují teplotu 5 až 40 °C. Energetická kontrola nepřetržitého běhu: 0,040 × 24 = 0,96 kWh/den. Rezerva 0,10 kW v textu je projektové zadání elektro, nikoli katalogový příkon.
- [Prospekt AS-VARIOcomp K](https://www.asio.cz/download/_/p.2/20220830123542.as-variocomp-k_prospekt_01_2021.pdf): popis technologie a jmenovitá velikost zařízení. Konstrukční variantu musí určit skutečné uložení.
- [Návod k obsluze a údržbě, 29. 8. 2022](https://www.asio.cz/download/_/materialy-variocomp-k/no_as-variocomp_k_2022_08_29.pdf): provoz, kontroly, údržba, kal a poruchové stavy.
- [Prohlášení o vlastnostech zpřístupněné výrobcem](https://www.asio.cz/download/_/materialy-variocomp-k/pov-as-variocomp_k.pdf): pro finální dodávku převzít dokument pro skutečnou variantu. Zpráva nestanovuje vlastní individuální limity vypouštění pouhým převzetím produktového listu.

## Aktuální rozhodnutí pro povolovací dokumentaci – 8. 12. 2026

Stavebník potvrdil, že předchozí projekt byl schválen, a výslovně přijal jeho výškové hodnoty jako návrhový podklad. Kóta napojení 412,860 m Bpv se používá bez požadavku na nové potvrzení ve vydávané dokumentaci. Nejde o tvrzení, že jsme provedli nové zaměření.

Původní AB/TZ neuvádí hladinu podzemní vody ani hydrogeologický posudek; zmiňuje pouze obecnou ochranu podzemních a povrchových vod. Tloušťka desky 150 mm je v původním D1; text uvádí betonovou desku a rovinnost ±5 mm. Převzato jako zvolená ŽB deska 150 mm. Poklop je pochozí, bez pojezdu vozidel; K/PB těleso zůstává kvůli hloubce a okolnímu zatížení. Ve zprávě zůstává věcná podmínka použití K/PB bez vztlaku podzemní vody; nebyla doplněna nepravdivá informace o prokázané nepřítomnosti vody.

Potrubí je nově pod sníženým pasem: vrchol DN160 je 100 mm pod spodní hranou pasu, v chráničce Ø250 s ŽB ochranou a přenesením zatížení mimo potrubí. Prováděcí výztuž není tímto schématem vypočtena. Vydávaná dokumentace uvádí tento návrh přímo, bez předběžných hvězdiček a poznámek o potřebě potvrzení. Na zadání stavebníka zůstává umístění dmychadla obecné stejně jako v původní zprávě: ochranný box poblíž ČOV, případně na fasádě domu. Elektrický vývod je již doplněn: FA23/WL23, L2, CYKY-J 3×2,5 mm², B10/1P+N, typ A, 30 mA. Nevzniká přesná poloha ani půdorysná trasa přívodu.

Vstup NN byl posunut k západnímu uličnímu rohu (0,80 m od hotové západní fasády). Geometrická světlá vzdálenost trasy NN od pláště ČOV je přibližně 1,096 m, od obálky se 600mm pracovním prostorem asi 0,496 m. RŠ1 je o 2,0 m podél chodníku směrem na východ proti původní poloze; odtok od ČOV má od středu ER odstup přibližně 0,486 m. RŠ1 zůstává na parcele chodníku 343/146. Vnější elektroměrový pilíř se neposouvá.

Aktuální kóty: domovní spodní obálka 413.860, přítok ČOV 413.693, odtok 413.613, dno nádrže 412.343, spára desky 412.193 m Bpv. Krytí u domu 1.280 m, výška přístupové části 1.287 m. Spád za ČOV 3.455 %, délka odtoku 21.783 m, celkové staničení 27.477 m. Aktualizovány řez, profil, zpráva, C.3 a rozvinuté schéma ZTI. Následující starší popisy polohy 800–960 mm v pasu a odstup NN 0,222 m jsou historií vývoje a byly nahrazeny tímto řešením.

## Zbývající návaznosti

1. Umístění dmychadla a propojení ponechat obecně podle zadání stavebníka; přesná poloha je prováděcím detailem, nikoli mezerou povolovacího návrhu. Samostatný vývod FA23 je ve schématu a zprávě ELE, bez odpojování proudovou prioritou.
2. Doplnit zpracovatele vodohospodářské části a dokladové návaznosti. Podle zadání stavebníka z 8. 12. 2026 zůstávají A/B obecné: ČOV pro 5 EO, bez výrobce a konstrukční varianty. Označení K/PB patří pouze do dokumentace IS01; A/B není třeba doplňovat o tento detail. Tvrzení o existujícím schválení pochází od stavebníka; není automatickým dokladem všech oprávnění k případně novým pracím.
3. Podrobnosti montáže, pažení, základového prostupu a výztuže se řeší při realizaci se zachováním podmínek výrobce a navrženého přenosu zatížení. Samotné schéma není statickým výpočtem.

## Historie předchozího návrhu (nahrazená aktuálním řešením výše)

Původní tvrzení o 0,95 m², spotřebě 0,3 kWh/den, hotových souhlasech, nulovém hluku, vyřešeném zemním objemu 34,5 m³ ani označení třídy E jako požární odolnosti nejsou do nové zprávy přenesena.

## Řez osazením IS01-D.2-01

Generátor `python cov_section.py` vytváří PDF v objektové složce IS01 a editovatelný SVG v jejím `src`. Výchozím grafickým podkladem je původní `D1_VZPR.pdf`, ale geometrie nádrže, poloha a hladiny jsou nové. Dům je v řezu částečný, stoupačka ukazuje jen princip odvětrání a nenahrazuje trasu ZTI.

Katalog K/PB: ASIO, str. 35–36, D = 1510 mm, H1 = 1670 mm, Hv = 1350 mm, Ho = 1270 mm. Výšky Hv/Ho jsou ve schématu vztaženy ke spodní hraně přípojek. Vnitřní technologické dělení v našem řezu je schematické, nejde o výrobní dokumentaci.

Předběžná ÚT 415,300 m Bpv navazuje na návrhový uliční západní terén domu; není zaměřením terénu přímo v ose nádrže. Stavebník zvolil hloubku potrubí 800–960 mm pod terénem, tedy krytí 800 mm nad DN/OD160. Jako mírně větší spád než 3 % je navrženo 4 %. Spodní obálka domovního vývodu je 414,340 m Bpv. Při tvorbě profilu byl přítok navázán na existující značku kanalizace v předním pasu S.04: střed světlého prostoru + 0,20 m směrem na západ, modelově x = 5,195 m. Půdorysná délka diagonály od uliční fasády k plášti ČOV je 4,184 m; příčný odstup 3,045 m je samostatná geometrická kóta, nikoliv délka tohoto potrubí. Při 4 % vychází pokles 167,4 mm, přítok 414,173, odtok 414,093, dno nádrže 412,823 a spodní hrana 150mm desky 412,673 m Bpv. Přístupová část nad tělesem má 807,4 mm, nikoliv přesně 1 m. Tato koordinace s delší diagonálou snižuje osazení o dalších 45,6 mm proti předchozí předběžné variantě s délkou 3,045 m. Kóty jsou ve výkresech označeny hvězdičkou; definitivní trasa včetně tvarovek a zaměření napojení je může upravit.

Přední snížený pas má horní hranu 414,720 a spodní 414,120 m Bpv. Osa DN160 při průchodu je přibližně 414,420 m, tj. středem 600mm pasu. Předběžná chránička Ø250 mm ponechává v osovém řezu asi 175 mm betonu nahoře i dole před zohledněním spádu; toto geometrické umístění není statickým posudkem. Řez ukazuje bílý prostup s chráničkou, bez návrhu výztuže. Otvor dosud není modelován v IFC. Navázat na rozvinuté schéma ZTI a prostup v základech: stará osa vývodu ve schématu 0,50 m pod podlahou suterénu už neodpovídá nové ose přibližně 0,92 m pod touto podlahou.

Kontrola nového obalu Ø1,510 m: zůstává na pozemku, od nejbližšího zakresleného auta je 2,882 m a od schematické trasy NN 0,222 m. Poslední údaj není vyhovující odstup doložený podle skutečné trasy a ochranných podmínek; v navazující koordinaci ověřit NN včetně výkopu a případně upravit vedení. Střed ČOV se při změně varianty neposunul.

Rozšíření na DN/OD 160 je v řezu nad podlahou suterénu, před prostupem deskou. Krytí nad vrcholem přítoku při předběžné rovinné ÚT 415,300 je nyní 0,800 m u domu a 0,967 m u ČOV; na odtoku u ČOV 1,047 m. [Vyhláška 146/2024 Sb., § 41 odst. 2](https://www.zakonyprolidi.cz/cs/2024-146#p41-2) připouští nezámrznou hloubku nebo ochranu proti zamrznutí. [ČVUT, Zdravotní technika, tištěná str. 52](https://tzb.fsv.cvut.cz/files/vyuka/125tz01/zti_2023_v1.pdf#page=48) uvádí 1 m, výjimečně 0,8 m, případně jinou tepelnou ochranu; prostup v základu posoudí statik. Ochrana úseku s krytím 0,8 m zůstává k návrhu podle podmínek. Zvýšený spád podporuje odvodnění, ale nenahrazuje protimrazové opatření. Obecné tvrzení, že splašky nemohou zamrznout, se nepoužije.

## Podélný profil IS01-D.2-02

Generátor `python cov_profile.py` vytváří A3 na šířku, délky 1:100 / výšky 1:50, s editovatelným SVG. Obsahuje navíc půdorysné schéma koridoru bez měřítka. Výpočet `cov_route.py` je navázán na společné osazení, skutečnou polohu domu a středu ČOV, vývod ze základového výkresu a referenční koridor odtoku.

Původní `D2_Pod_profil.pdf` není s původním `C3_SITUACE KOORD.pdf` zcela shodný v délkách a polohách revizních šachet. Nelze převzít jeho staničení ani spády. V původním profilu je navíc popisek u poklopu 425,99, který neodpovídá jeho vlastnímu terénu kolem 415,25; nepřenáší se. Poslední úsek má v původním profilu stejné kóty na obou koncích, přesto je řádek spádu spojen s předcházejícím úsekem. Nový profil navrhuje souvislý pokles až k napojení.

Pro přenos půdorysu bylo vybráno deset vrcholů parcely 105 ve vektorovém PDF a spárováno se stejnými vrcholy současného SHP. Afinní transformace má maximální zbytek 0,01064 m. To popisuje jen registraci podkladů, nikoliv skutečnou přesnost potrubí. Kontrolní body, transformace a odečtené polohy RŠ1, RŠ2 a vyústění jsou v `drawings/data/cov-route-reference.json`; nevyžaduje se DWG konvertor. Délky se znovu počítají z těchto poloh a nové ČOV, ne z textových kót starého výkresu.

Referenční terén za ČOV: RŠ1 414,850 m podle situace v okolí šachty; RŠ2 a napojení 414,210 m podle profilu. Nejde o nové zaměření ani o souvislý ověřený povrch. Referenční dno napojení **412,860 m Bpv** je návrhový předpoklad z dřívějšího profilu a je ve výstupu výslovně podkladově označeno. Stavebník potvrdil totožnost systému, nikoliv tuto kótu.

Aktuální staničení: vývod 0,000; přítok ČOV 4,184; odtok ČOV 5,694; RŠ1 12,609; RŠ2 25,922; napojení 27,378 m. Úseky za ČOV mají 6,915 + 13,314 + 1,456 = 21,684 m a pokles 1,233 m, tedy společný spád 5,6845 %. RŠ1 má návrhové dno 413,700 a RŠ2 412,943 m Bpv. Jde o nové navržené výšky: nelze z nich tvrdit, že stávající potrubí je právě takto provedeno. Odběr vzorků je uvažován v RŠ1 před smísením, přístup a konkrétní šachtu dopracovat podle skutečného stavu.

Pro konečné řešení potvrdit skutečné napojení (polohu, dno, vzdutí), terén, křížení a ochranu sítí, dopravní zatížení a rozsah stávajících či nově prováděných úseků včetně oprávnění na cizích parcelách. C.3 již obsahuje nádrž i přítok a odtok shodný s profilem; dopracování ZTI a konkrétní dílčí prostup ve výztuži zůstávají otevřené. V IFC se vývod ani otvor v pasu tímto generátorem nemění.

## Stávající obecní kanalizace v C.3

Z `C3_SITUACE KOORD.pdf` byla samostatně získána šedá síť, kterou původní legenda označuje jako „KANALIZACE JEDNOTNÁ STÁVAJÍCÍ (OBEC)“. Nejde o modrou navrženou přípojku ČOV. C.3 používá podle zadání stavebníka z 8. 12. 2026 označení **„Dešťová kanalizace, město Blansko“**. Původní popis je uchován v provenienci dat. Polohové vedení je převzatým podkladem, nikoliv novým zaměřením nebo ověřením funkčnosti konkrétního úseku.

Extraktor `extract_sewer_network.py` používá ověřený otisk PDF a pět skupin vektorových prvků (indexy, konec nezahrnut: 1968–2102, 2102–2118, 2118–2166, 2166–2197, 2224–2296). Skupiny byly identifikovány podle dvojitých šipek shodných s legendou, odděleně od vodovodu, plynu, elektřiny a textů. Krátké mezery čárkování jsou spojeny po směru původních čar; zachovány jsou změny směru a společné uzly. Zjednodušení má toleranci 0,10 PDF bodu, přibližně 9 mm v podkladu; není to deklarovaná přesnost skutečných sítí.

Data v `situation_sewer.json` obsahují pět tras a 113 unikátních vrcholů v EPSG:5514. Použita je stejná afinní registrace jako pro půdorys odtoku ČOV. Na C.3 je nová šedá vrstva se symbolem dvojitých šipek a položkou legendy. Běžné generování mapy nevyžaduje původní PDF. Výšky, dimenze potrubí ani stavy šachet nebyly z textových popisků přeneseny a profil napojení na kótě 412,860 m tímto není ověřen.

C.3 nyní zobrazuje také hnědou navrženou splaškovou přípojku: dům → ČOV a ČOV → RŠ1 → RŠ2 → napojení do městské sítě. Souřadnice se při každém generování přebírají z `cov_route.profile_data()`, shodně s podélným profilem. Přítok a odtok končí na plášti ČOV, šachty a napojení jsou označeny samostatně. Rozdíl přibližně 63 mm mezi grafickým koncem původní přípojky a osou šedého vedení je v mapě překryt symbolem napojení; nejde o nové zaměření přípojného detailu. Legenda obsahuje „Splašková kanalizace – navržená“. Poznámka o staveništi je omezena na RD; sama neprohlašuje vyřešená oprávnění pro práce na vnější kanalizaci.
