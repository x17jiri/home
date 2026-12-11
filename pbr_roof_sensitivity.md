# Celá střecha jako požárně otevřená – porovnávací výpočet

**11. 12. 2026. Interní citlivostní kontrola, nikoli konečný normový PNP.** Výpočet nepoužívá výjimku pro střešní plášť. Vydané zprávy D.3-01/02 ani situace D.3-03 nebyly touto kontrolou změněny.

**Historický scénář, nepoužívá se pro návrh.** Aktuální návrh podle rozhodnutí stavebníka používá pᵥ = 40 kg/m² pro otvory a výjimku pro střešní plášť podle čl. 8.15.4 b)1) ČSN 73 0802. Níže uvedené velké odstupy se do návrhových výkresů nepřenášejí. Původní vstupy střechy 30 / otvorů 55 kg/m² jsou zachovány pro reprodukci tohoto srovnání. Okraje a přesahy čekají na samostatné posouzení.

**Navazující zpřesnění:** [trojúhelníkové štíty a společný směr příjmu](pbr_roof_refined.md) zmenšují dosah před štíty a odstraňují přesah na chodník; půdorysný průnik domu na parcele 107 zůstává přibližně 9,36 m². Níže je zachován původní obdélníkový scénář pro porovnání.

**Výsledek: zvolený konzervativní model celé požárně otevřené střechy se do dostupných odstupů nevejde.** Obálka zasahuje na parcelu 107 a protíná katastrální obrys tamního sousedního domu. To není průkaz nevyhovění skutečné střechy: rozhodující zůstává správné normové zařazení pláště a okrajů, použitelnost výjimky a případné přesnější vyhodnocení skutečných sálavých ploch.

## Model

- Půdorys střechy **9,94 × 9,74 m**, včetně přesahů; globální X = −0,600 až 9,340 m, Y = −0,375 až 9,365 m.
- Nejvyšší povrch tašek Z = **8,1452 m**. Nejnižší povrch tašek Z = 4,5019 m. Pro tento model je spodní okraj úmyslně snížen až na spodní řez dřevěné okapové obruby Z = **4,3300 m**. Souřadnice Z jsou modelové, nikoli výšky nad hotovou podlahou.
- Výška všech náhradních sálavých průmětů je proto **3,8152 m**. Dva boční průměty mají délku 9,74 m; uliční a zahradní průmět 9,94 m. Každý průmět leží na skutečném vnějším okraji přesahu, nikoli v líci zdiva.
- **Záměrně nadhodnocené obdélníkové průměty:** i na štítových stranách je použita celá obdélníková výška od okapu po hřeben, ne pouze skutečný trojúhelník nebo úzké dřevěné lemování. Všechny čtyři průměty se uvažují současně. Nejde o přesnou integraci po dvou šikmých rovinách střechy ani o výpočet pouze odhalených čelních prken. Konzervativnost je vlastností tohoto srovnávacího scénáře, nikoli doloženou univerzální horní mezí pro všechny možné tvary plamenů nad střechou.
- Střešní průměty: **pᵥ = 30 kg/m²**, emisivita 1, emitovaný tok **87,57 kW/m²**. Okna a dveře: původních **55 kg/m²**, tok **119,68 kW/m²**. Mez příjmu **18,5 kW/m²** je určena pro přenos mezi stavbami, nikoli pro bezpečnost osob na úniku.
- Všech deset stavebních otvorů je převzato z aktuálního IFC. Jejich sálání se sčítá se střechou **při stejné výšce příjmu**. Každému zdroji je přiznáno vlastní nejnepříznivější natočení svislé přijímací plochy, takže součet je horním odhadem příjmu jedné svislé plochy pro tyto náhradní zdroje.
- Bez stínění terénem, opěrnou zdí nebo budovami. Nepoužívá se skutečná výška sousedního okna jako úleva; obálka se maximalizuje přes výšky příjmu. Katastrální obrysy sousedů nezahrnují nezaměřené přesahy jejich střech.

## Vzdálenosti od vnějšího okraje střechy

Výsledky jsou maximální půdorysné dosahy podle jednotlivých světových stran **modelu domu**, nikoli vzdálenosti od jednoho konkrétního okna. Obsahují vnější numerický přídavek 0,20 m.

| Směr od domu | Pouze náhradní střešní průměty | Střecha společně s okny a dveřmi |
|---|---:|---:|
| Východ | 6,45 m | **6,45 m** |
| Západ / vstupní boční fasáda | 6,45 m | **6,67 m** |
| Ulice | 6,50 m | **7,45 m** |
| Zahrada | 6,50 m | **7,72 m** |

Pro kontrolu: samostatný boční obdélník 9,74 × 3,815 m má proti svému středu na rovnoběžnou přijímací plochu odstup **6,254 m bez přídavku**. Zde se ale navíc započítávají ostatní zdroje a nejnepříznivější natočení příjmu.

## Pozemky a sousedé

| Sousední budova | Nejmenší odstup od naší hotové fasády | Nejmenší odstup od obrysu naší střechy | Výsledek společné obálky |
|---|---:|---:|---|
| Parcela 102 | 14,09 m | 13,70 m | Bez průniku; nejkratší mezera k obálce přibližně **7,35 m** |
| Parcela 107 | 5,21 m | 4,80 m | Průnik do půdorysu budovy přibližně **9,39 m²** |

Společná obálka přesahuje pozemky stavebníka 105, 106/1 a 103/2 celkem o **20,70 m²**:

- **9,39 m² na parcelu 107**, v tomto případě současně do katastrálního obrysu sousedního domu;
- **11,30 m² na parcelu 343/146**, chodník.

Vztah k veřejnému prostranství není totožný s posouzením sousední soukromé budovy. Tento výpočet neuděluje souhlas s přesahem do veřejného prostoru. Průnik na parcelu 107 se v daném scénáři vyskytuje i po úplném odebrání numerického přídavku: přibližně **7,48 m²**; nejde tedy jen o vliv zvolené rezervy 0,20 m.

Při stejné numerické rezervě vychází kontrola pouze oken a dveří bez přesahu našich parcel a bez průniku do sousedních budov. Její obálka má k domu na parcele 107 odstup přibližně **3,37 m**. Drobné rozdíly oproti vydané D.3-02 jsou dány sítí a zde použitou rezervou 0,20 m namísto 0,10 m.

## Numerická kontrola a reprodukce

Hrubá síť XY = 0,20 m, Z = 0,10 m; jemnější XY = 0,10 m, Z = 0,05 m. Zahrnuty jsou rovněž středy a horní okraje zdrojů. Hausdorffova změna obálky činí 0,085 m pro okna a 0,127 m pro střechu / společnou obálku. Použita je rezerva 0,20 m. Nejde o důkaz všech lokálních numerických chyb; výsledky jsou určeny pro porovnání scénářů. Bezpečné použití normového postupu a jeho předpoklady musí být vyřešeny před převzetím výsledku do PBŘ.

```bash
MPLCONFIGDIR=/tmp/pbr-roof-matplotlib .venv-pdf/bin/python pbr_roof_sensitivity.py
MPLCONFIGDIR=/tmp/pbr-roof-matplotlib .venv-pdf/bin/python -m unittest test_pbr_roof_sensitivity test_pbr_distances
```

Výstupy:

- [Porovnávací mapa PDF](build/house2/pbr_roof_sensitivity.pdf).
- [Editovatelná mapa SVG](build/house2/pbr_roof_sensitivity.svg).
- `build/house2/pbr_roof_sensitivity.json` – vstupy, otisky souborů, obálky, vzdálenosti a přesahy.
- `build/house2/pbr_roof_sensitivity.npz` – jemnější síť a vypočtené pole tepelného toku pro všechny tři případy.

Pět nových kontrol ověřuje souřadnice a orientaci zdrojů, shodu s dosavadním výpočtem oken, jednotky a škálování, odstup samostatného obdélníku a společnou maximalizaci přes výšku. Společně s osmi existujícími testy výpočtu odstupů prošlo **13 testů**.

## Další rozhodnutí

Výsledek nepotvrzuje použitelnost výjimky pro střechu ani neřeší klasifikaci obkladu okrajů. Prakticky ukazuje, že **nelze bez dalšího přijmout scénář celé střechy jako otevřené a současně ponechat dosavadní závěr o nezasahování PNP k sousedům**. Dalším krokem je uzavřít normové zařazení střechy a jejích okrajů, případně přepočítat skutečné relevantní plochy nebo navrhnout jejich ochranu. Tato studie sama nepředepisuje stavební změnu.

## Metodický podklad

[ÚÚR, Limity a jiné požadavky na využití území, stav 1. 1. 2026](https://www.uur.cz/media/05vfh3pt/4-zdrave-zivotni-podminky-20260101.pdf), tištěné strany 79–80: měření odstupu od okraje střechy, výška průmětu mezi nejnižším bodem a hřebenem, tabulka pro pᵥ = 30 kg/m² a možnost podrobnějšího výpočtu tepelného toku. Samostatně zůstává svislý PNP, případný dopad hořících částí, únikové cesty a požár od sousedů směrem k domu. Publikovaný přehled nenahrazuje použití celého aktuálního znění ČSN na konkrétní stavbu.
