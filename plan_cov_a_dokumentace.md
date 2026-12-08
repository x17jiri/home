# Plán projektu ČOV a uspořádání dokumentace

Interní plán pro RD Lažánky, 7. 12. 2026. Cílem je doplnit vlastní projekt domovní ČOV podle podkladů z roku 2021 a převést vydávanou dokumentaci z `projekt2` do `official`. Tento plán nemění současné výstupy ani model.

Stavebník potvrdil, že odvodňovací příkop v původním projektu ČOV a dešťová kanalizace v současné zprávě B označují stejný systém. Toto potvrzení sjednotí popis recipientu; samo nedokládá provedení všech původně navržených potrubí ani jejich skutečné výšky.

**Stav 8. 12. 2026:** Přesun do `official`, oddělení zdrojů a pracovních souborů a úpravy exportních cest byly provedeny. Textový návrh ČOV je připraven jako `official/IS01/D. Dokumentace domovní ČOV/src/IS01-D.1. Technická zpráva.md` s PDF v nadřazené složce. ČOV je předběžně umístěna v C.3; výkres IS01-D.2-01 doplňuje řez osazením K/PB; IS01-D.2-02 podélný profil s návrhovými spády a podkladovou kótou napojení 412,860 m Bpv. Samostatná bilance je v IS01-D.3-01. Následuje ověření skutečného napojení a dokončení návazností C/ZTI/ELE a konstrukce. Záloha a migrační manifest jsou v `archive/official-migration-20261207-062900/`.

## Navržené členění složek

Použít `SO01` pro rodinný dům a `IS01` pro domovní ČOV. Části A, B a C ponechat společné pro celý záměr na nejvyšší úrovni. Do `SO01` se přesunou nynější části D pro dům. Objektová část `IS01` bude obsahovat technickou zprávu a výkresy ČOV.

Pro společně předkládaný soubor staveb stanoví nynější § 2 odst. 2 vyhlášky 131/2024 Sb. společné A až C a část D po jednotlivých stavbách. Proto se nynější `projekt2` nerozdělí prostým vložením celého obsahu do `SO01`. Označení `SO01` a `IS01` jsou přehledné pracovní identifikátory objektů; předepsané formální členění v průvodním listu se uvede podle příslušného režimu dokumentace. [Vyhláška 131/2024 Sb.](https://www.zakonyprolidi.cz/cs/2024-131#p2-2)

```text
official/
  A. Průvodní list/
    A. Průvodní list.pdf
    src/
      A. Průvodní list.md
  B. Souhrnná technická zpráva/
    B. Souhrnná technická zpráva.pdf
    src/
      B. Souhrnná technická zpráva.md
      assets/
  C. Situační výkresy/
    C.1-C.2. Přehledová a katastrální situace.pdf
    C.3. Koordinační situační výkres.pdf
    C.4-01. Posouzení odstupového úhlu stínění.pdf
    src/
      ...svg
      assets/
  SO01/
    D.1.1. Architektonicko-stavební řešení/
      ...pdf
      src/
        ...svg
    D.1.2. Technologické řešení/
      ELE. Elektroinstalace/
        ...pdf
        src/
          ...md
          ...svg
      VYT. Vytápění a chlazení/
        ...pdf
        src/
          ...md
          ...svg
      VZT. Vzduchotechnika/
        ...pdf
        src/
          ...md
          ...svg
      ZTI. Zdravotně technické instalace/
        ...pdf
        src/
          ...md
          ...svg
          assets/
    D.2. Základní stavebně konstrukční řešení/
      ...pdf
      src/
        ...svg
  IS01/
    D. Dokumentace domovní ČOV/
      ...technická zpráva.pdf
      ...situace ČOV.pdf
      ...podélný profil.pdf
      ...řez a osazení.pdf
      ...výpočet zatížení.pdf
      src/
        ...md
        ...svg
        assets/
```

Samostatná situace ČOV v `IS01` bude podrobnějším výřezem společné C.3 ze stejných dat, nikoli druhou nezávisle udržovanou mapou. Konečné názvy a čísla dokumentů ČOV se nastaví společně s katalogem dokumentů podle části D pro vodní dílo.

V dokumentových složkách budou jen PDF a podsložky. Upravitelná MD a finální SVG se uloží do příslušných `src`, obrázky a další jejich závislosti do `src/assets`. Výpočtové JSON, pracovní SVG, renderovací cache, IFC a historické podklady zůstanou mimo `official`. Parametrické generátory Python zůstávají v kořeni repozitáře; SVG je upravitelný výstup a přímé ruční změny SVG může další generování přepsat.

## Migrace současné dokumentace

1. **Inventura a záloha.** Zapsat seznam PDF, zdrojů a jejich závislostí s kontrolními součty. Existující `projekt2` zazálohovat do `archive` mimo `official`. Zaznamenat uživatelské změny a oddělit vydané dokumenty od cache a náhledů. Migrace nemění rozměry domu ani odloženou skladbu střechy.
2. **Společný katalog cest.** V `project_documents.py` zavést kořen `official`, cestu objektu `SO01`, cestu `IS01` a společné cesty A až C. Pro každý dokument určit PDF a jeho zdroj v `src`. Identitu dokumentu tvoří objekt a číslo; dosavadní čísla výkresů domu zachovat. V razítku a odkazech rozlišovat `SO01` a `IS01`.
3. **Oddělit pracovní výstupy.** Pracovní SVG a cache směrovat například do `build/house2`, nikoli do kořene `official` ani do objektových složek. Zachovat návaznost výkresových cache a cest k IFC při dílčím generování.
4. **Přesunout soubory a opravit odkazy.** A až C přesunout do společných složek, dosavadní D do `SO01`. MD přesunout do `src`; nynější obrázky zpráv přemístit s nimi a přepočítat relativní odkazy. U hydraulického schématu se odkaz z MD změní z `src/...svg` na sousední `...svg`. U SVG přepočítat odkazy na styly, obrázky a vložené zdroje, aby nebyla závislá na staré `projekt2/cache`.
5. **Upravit generátory.** Zapojit nové cesty do `house2.py`, mapových generátorů, sousedního pohledu, reportů VYT a exportních pomocných funkcí. Odstranit aktivní natvrdo uvedené cesty `projekt2`. Export MD musí podporovat PDF do nadřazené složky; výstup již nelze určovat pouze přes `md.with_suffix('.pdf')`.
6. **Určit zdroje zpráv.** Ručně udržované zprávy budou mít jeden hlavní zdroj v příslušném `src`. U VYT-01 přesunout autoritativní `topeni.md` do nového `src` a upravit návody i publikování, aby nevznikly dvě odlišné editované verze. Výpočtové přílohy VYT zůstanou generované z Pythonu a aktuálního modelu.
7. **Upravit ovládání a balení.** Zachovat příkazy jednotlivých výkresů a `python house2.py C` pro společné situace. Pro ČOV přidat samostatný příkaz například `python cov_project.py`, bez regenerace IFC domu. `zip.sh` bude vytvářet `official.zip` z `official`, včetně `src`, a přepisovat starý archiv. Volitelný přepínač pro archiv pouze s PDF umožní předání bez zdrojů.
8. **Ověřit a dokončit přesun.** Nejprve přenést hotová PDF bez jejich přepočtu. Vyzkoušet malý reprezentativní vzorek exportů: půdorys domu, C.3 a zprávu s obrázkem. Ostatní PDF generovat jen při změně obsahu nebo razítka. Po ověření nenechávat `projekt2` jako druhou aktivní kopii; záloha bude v `archive` a dokumentované příkazy budou používat výhradně nový kořen.

Konkrétní místa nynější implementace: `PROJECT_DIR` je definován v katalogu i znovu v `house2.py`; některé mapové generátory mají vlastní cestu `projekt2/...svg`. `save_drawing_svg` již umí ukládat finální SVG pod PDF do `src`, ale musí při přesunu zachovat všechny závislosti. Současný `zip.sh` balí výslovně `projekt2`.

## Převzetí původního projektu ČOV

Podklady jsou v `/home/spock/Documents/PD_Zouhar/projekt/IS02_DOMOVNÍ ČISTÍRNA ODPADNÍCH VOD/`. Uchovat je v původním stavu jako referenci mimo vydávanou dokumentaci. Nové zprávy a výkresy vytvořit jako vlastní upravitelné MD a SVG s novým razítkem.

| Původní podklad | Využití pro nový projekt |
| --- | --- |
| `AB_TZ DČOV.pdf` | Převzít použitelný technický popis. Údaje celého záměru sjednotit ve společných A a B; technické řešení ČOV vložit do objektové zprávy IS01. Nahradit osoby, termíny, odkazy na předpisy a původní majetkoprávní údaje. |
| `C1_SITUACE PREHLEDNA.pdf` | Použít společné aktuální C.1–C.2; nevytvářet další nezávislou přehledovou mapu. |
| `C3_SITUACE KOORD.pdf` a DWG | Převzít původní zamýšlenou polohu a návaznost odtoku jako podklad k porovnání. Zakreslit na současnou mapu s novým domem, sítěmi, zpevněnými plochami a skutečným rozlišením stávajících a nových částí. |
| `D1_VZPR.pdf` | Znovu nakreslit detail osazení a řezu. Dům může zůstat schematický, ale musí odpovídat hloubka základů, vývod z domu, terén, odstup ČOV a hloubka potrubí. Nepřebírat automaticky starých 2400 mm ani původní výšku nástavce. |
| `D2_Pod_profil.pdf` | Vytvořit nový podélný profil na základě skutečných výšek. Původní absolutní kóty a spády jsou podklady, nikoli zadání nového domu. |
| `Výpočet množství OV.pdf` | Přepočítat pro čtyři skutečné obyvatele a zvolenou ČOV třídy 5 EO, ve shodě se ZTI. Rozlišit skutečné zatížení domu a jmenovitou kapacitu zařízení. |

## Technický postup návrhu ČOV

1. **Přenést trasu do současné mapy.** Z původní situace a dostupného DWG určit ČOV, revizní a vzorkovací místo a vyústění do společného systému příkopu a dešťové kanalizace. Zjistit, které úseky jsou již skutečně provedené. Stavebníkův souhlas s totožností systému neznamená souhlas s novými zásahy na cizích parcelách.
2. **Stanovit výškové napojení.** Z aktuálního domu převzít polohu a kótu suterénního vývodu DN160. Převést ji do stejného systému Bpv jako terén a původní profil. Ověřit spád do ČOV a dále k existujícímu vyústění, krytí potrubí, křížení sítí a možnost čištění. Schematický konec kanalizace v modelu není zaměřená kóta skutečné venkovní přípojky.
3. **Umístit nádrž.** Vyjít z původní polohy a zachovat využitelné stávající odtokové vedení. Prověřit kolize s novým domem, základy, vodovodem, elektřinou, nádrží dešťové vody, plotem a parkovacími místy. Zajistit přístup pro servis a odvoz kalu.
4. **Vybrat provedení AS-VARIOcomp 5K.** Model zůstává výchozí volbou podle dosavadní B. Určit konkrétní variantu pro skutečnou hloubku nátoku, zatížení dopravou a poměry podzemní vody. Z aktuálních podkladů výrobce převzít rozměry, přípojky, základovou desku, případné obetonování, ochranu proti vztlaku a přípustné nástavce. Původní detail samonosné nádrže nelze použít bez vazby na tyto podmínky.
5. **Doplnit technologii a napájení.** Umístit dmychadlo či ovládání podle výrobce, popsat větrání přes domovní kanalizaci, odběr vzorků a provozní přístup. Doplnit samostatný elektrický vývod a rezervu v rozvaděči podle skutečných elektrických parametrů ČOV; promítnout jej do půdorysu, schématu a zprávy ELE.
6. **Zpracovat zprávu a výpočty.** Sjednotit vodní a látkové zatížení se ZTI, kapacitu pro čtyři osoby, parametry odtoku a provozní požadavky. Popsat skutečný způsob odvedení vyčištěné vody; dešťová voda nesmí být přivedena do biologické ČOV. Přepad dešťové nádrže a odtok ČOV zachytit jako dvě samostatné větve s vyřešeným napojením do společného systému.
7. **Koordinovat celý záměr.** Aktualizovat společné A, B a C.3, navazující ZTI a ELE. V A uvést objekt ČOV a zpracovatele příslušné odborné části; do společných údajů promítnout skutečně dotčené pozemky. Parcely 343/146 a 115/1 jsou uvedeny v původním projektu; do nového rozsahu vstoupí podle skutečného návrhu a využití stávajících přípojek.

## Výstupy a podmínky dokončení

Výsledkem bude objektová technická zpráva ČOV, podrobná situace, podélný profil, řez osazením a výpočet zatížení. Společná C.3 zobrazí ČOV a její návaznosti. Certifikace a prohlášení o vlastnostech vybraného provedení, podmínky přijetí odtoku a potřebné souhlasy budou součástí příslušné dokladové části, až budou k dispozici.

Před uzavřením návrhu jsou potřeba skutečná poloha a výška stávajícího vyústění, rozlišení provedených a pouze navržených úseků původního projektu, definitivní poloha ČOV a údaje rozhodné pro výběr konstrukční varianty. Tyto vstupy mohou změnit nástavce, hloubku uložení nebo potřebu přečerpání. Nejprve se proto vyřeší situace a profil, potom se dokončí instalační detail a zpráva.

Převzaté povolení nebo souhlas z původního záměru se nepovažuje automaticky za doklad pro nový záměr. Při dokončení použít právní režim a dokumentaci platnou pro plánované podání. Nynější vyhláška 131/2024 Sb. má podle zákona 215/2026 Sb. skončit k 1. 1. 2027; přechodná ustanovení zároveň umožňují dočasné použití dosavadních prováděcích předpisů. Před finálním číslováním a odevzdáním ověřit použitelné přechodné podmínky a obor autorizace zpracovatele vodního díla. [Zákon 215/2026 Sb.](https://www.zakonyprolidi.cz/cs/2026-215)

## Kontrola migrace a exportů

- Každý původní vydaný PDF má právě jedno odpovídající nové umístění a je zaznamenán jeho přesun.
- V dokumentových složkách mimo `src` jsou pouze PDF; cache, IFC, náhledy a historické soubory nejsou součástí `official`.
- Relativní odkazy MD a SVG fungují po přesunu i po rozbalení archivu, bez vazby na `/home/spock` nebo starou složku `projekt2`.
- Regenerace zprávy, společné situace, půdorysu SO01 a dokumentu IS01 zapisuje pouze do správných nových cest. Vydávaná PDF nevznikají v `src`.
- Shodují se názvy objektů, razítka, seznam dokumentů a odkazy mezi A, B, C, SO01 a IS01. U ČOV nejsou převzaté podpisy či stará identifikační pole.
- Situace a profil ČOV vycházejí ze stejných souřadnic a výšek; spády odpovídají rozdílům kót a délkám.
- `zip.sh` lze spustit i z jiné pracovní složky; opakované spuštění nahradí předchozí archiv a nezahrne zálohy ani pracovní výstupy.

Provést cílené testy katalogu dokumentů, relativních cest a exportů. Samotné přestěhování nemá vyvolat úplnou regeneraci všech plánů domu.
