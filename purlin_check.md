# Vaznice – kontrola aktuálního krovu

Výpočet 13. 12. 2026. Posouzení průřezů vaznic za běžné teploty pro tíhu a sníh;
nejde o celkový průkaz krovu ani požární posouzení. Výkresy a model se nemění.

## Konstrukce a zatížení

- Dvě průběžné vaznice **180 × 260 mm, C22**, v jednom kuse.
- Podpory v y = **0,12; 2,74; 5,37; 8,87 m**: uliční štít, sloupek se sedlem,
  stěna mezi zahradními a uličními místnostmi, zahradní štít.
- Rozpětí **2,62 + 2,63 + 3,50 m**. Sedla délky 1,50 m jsou samostatné prvky
  s tlakovým kontaktem; společný tuhý průřez vaznice a sedla se nezapočítává.
- Aktuální polohy všech krokví; rozdělení plochy po půlce sousedních roztečí,
  krajní krokve včetně příslušného přesahu střechy. Největší šířka je 0,95 m.
- Stálé vrstvy **150 kg/m² skutečné šikmé plochy na celé střeše**, plus vlastní
  tíha rámu při 450 kg/m³ a g = 9,81 m/s². FVE musí být zahrnuta do této rezervy.
- Sníh **1,50 kN/m² vodorovné plochy střechy**, dosavadní projektový předpoklad.
- Oba případy vodorovného uložení krokví: posuvné a pevné. Skutečné čtyři řady
  příčných spojovacích trámů; vypnut experiment s trámem u každého páru krokví.
- 64 kombinací nezávislého zatížení sněhem ve třech podélných oblastech každé
  střešní roviny (bez sněhu / plný sníh). Jde o zatěžovací obálku, nikoli odvození
  normových tvarů navátí. Každý vzor je řešen v MSÚ, okamžitém MSP a konečném MSP.
- MSÚ: 1,35 G + 1,50 S. Třída provozu 2, γM = 1,3; kmod = 0,8 se sněhem,
  0,6 bez sněhu. MSP včetně dotvarování: ekvivalentní 1,80 G + S při kdef = 0,8
  a ψ2,sníh = 0. Tlakové kontakty sedel se řeší pro každou kombinaci.

## Výsledky

Hodnoty v jednotlivých sloupcích mohou pocházet z různých sněhových vzorů
a různých míst; vždy jde o horší z obou vaznic.

| Varianta | Ohyb + osová síla | Smyk ve dvou směrech | Doplňková interakce smyk + kroucení | Největší konečný průhyb |
|---|---:|---:|---:|---:|
| Posuvné uložení krokví | 78.3% | 83.1% | 91.8% | 6.31 mm |
| Vodorovně pevné uložení krokví | 44.3% | 47.2% | 31.9% | 2.00 mm |

**Obě vaznice vyhovují uvedeným průřezovým kontrolám.** Největší využití ohybem
je 78.3%, smykem 83.1%,
samotným kroucením 30.4% a doplňkovou interakcí
91.8%.

### Průhyby po jednotlivých polích

| Podpory y [m] | Rozpětí [m] | Okamžitý [mm] | Konečný [mm] | L/300 [mm] |
|---|---:|---:|---:|---:|
| 0.12–2.74 | 2.62 | 1.53 | 2.12 | 8.73 |
| 2.74–5.37 | 2.63 | 0.99 | 1.25 | 8.77 |
| 5.37–8.87 | 3.50 | 4.43 | 6.31 | 11.67 |

Konečný průhyb vyhovuje ve všech polích i přísnějšímu srovnání L/300;
nejde pouze o průchod při L/250. Průhyby jsou maximální 3D vzdálenosti osy
vaznice od spojnice deformovaných podpor. Nevyjadřují absolutní sednutí
celého krovu. Globální model používá Eulerovu–Bernoulliho teorii bez samostatné
smykové deformace prutů; zahrnuje poddajnost sloupků a tlakového styku sedel.
Ekvivalentní konečná kombinace je zjednodušením dotvarování, nikoli časovou
viskoelastickou simulací styčníků.

## Průřezové kontroly a jejich meze

C22: fm,k = 22 MPa, fv,k = 3,8 MPa, Emean = 10 000 MPa, E005 = 6 700 MPa.
Návrhová pevnost v ohybu se sněhem je 13,54 MPa, ve smyku 2,338 MPa.
Ohybové účinky kolem obou os se sčítají konzervativně bez příznivého km = 0,7.
Posouzena je také malá osová síla s konzervativní vzpěrnou délkou celé vaznice.
Klopení s účinnou délkou celé vaznice + 2h vychází kcrit = 1,0; předpokládá se
zajištění proti přetočení na hlavních podporách. Krokve se nezapočítávají jako
mezilehlé boční zajištění pro tuto kontrolu klopení.

Smykové napětí používá kcr = 0,67 a výslednici obou smykových sil.
Pro kroucení se konzervativně používá Wt = 0,20 b²h a **kshape = 1,0**, bez
zvýšení únosnosti tvarem průřezu. Nezávislé obálky sil se mohou kombinovat,
i když jejich maxima neleží ve stejném průřezu, což je na straně bezpečnosti.

Doplňková kontrola interakce používá publikovaný NCCI postup:

**η = τtor/(kshape fv,d) + (τy/fv,d)² + (τz/fv,d)² ≤ 1.**

Jde o doplňující vztah z německé/rakouské národní přílohy popsaný v dokumentaci
InfoGraph, nikoli tvrzení, že jde o samostatný povinný vztah české přílohy.
Diagnostický lineární součet všech nezávislých smykových obálek je uložen
v JSON; není zde použit jako normové kritérium této interakce.

Zbývá samostatné ověření otlačení v podporách, zářezů a otvorů, spojů sedel,
sloupků, kotev, nosných stěn/překladů a prostorového zajištění. Vítr, jeho sání
a lokální navátí sněhu nejsou tímto výpočtem pokryty. Žádné únosnosti styčníků
nejsou odvozeny z numericky tuhých pomocných ramen modelu.

## Ověření výpočtu

- Vyhodnocena přesná polynomická maxima průhybů všech 64 vzorů, nikoli pouze
  průhyb v polovině nebo maximum vzorkovací sítě.
- Rovnováha sil a momentů ověřena u všech kombinací obou variant; největší
  relativní zbytek je 1.25e-10.
- Čtyři existující testy zachování zatížení, kontinuity vaznic, numerické
  tuhosti pomocných ramen a tlakových kontaktů sedel prošly.
- Kontrolní součty zdroje, použitých výpočtových modulů a podrobné výsledky:
  `build/house2/purlin_check/results.json`. Přepočet průřezů ze stejných sil
  pomocí `--reuse-forces` nezopakuje řešení rámu.

## Podklady

- [Swedish Wood – Design of timber structures, Volume 2 (2022)](https://www.svenskttra.se/siteassets/5-publikationer/pdfer/sw-design-of-timber-structures-vol2-2022.pdf),
  materiálové vlastnosti, modifikační součinitele, klopení a doporučené průhyby.
- [InfoGraph – EN 1995-1-1 Timber Checks](https://download.infograph.de/man_en/en1995_timber_checks.pdf),
  část Combined Shear and Torsion, doplňující interakční vztah.
