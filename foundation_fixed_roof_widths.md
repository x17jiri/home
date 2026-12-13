# Šířky základů při pevné rezervě 2000 kg/m na střechu

Datum: 13. 12. 2026. Variantní výpočet; rozměry domu a oficiální dokumentace se nemění.

Použita metoda nejvíce zatíženého kontrolního metru bez podélného roznesení. Skutečné střešní reakce včetně sněhu a tíhy pozednic jsou nahrazeny rezervou 2000 kg/m na každé stěně kromě S.01–S.02. Zdivo je počítáno bez odečtení otvorů, obytné užitné zatížení je 3,0 kN/m². Cíl: pod 90 % předpokládaného Rdt = 150 kPa (135 kPa), u uličního pasu pod 80 % (120 kPa). Výška pasu zůstává 600 mm. Při každé změně šířky jsou přepočteny vlastní tíha pasu, stupňový náběh, přímé zatížení základovou deskou a podlahou, schodiště a tíha zeminy. Znovu se prohledávají všechny kontrolní polohy.

## Potřebné šířky

| Pas | Nyní [mm] | Mezní šířka [mm] | Navržená šířka [mm] | Tlak [kPa] | Využití |
|---|---:|---:|---:|---:|---:|
| Východní obvodová stěna | 900 | 878,4 | 900 | 132,6 | 88,40 % |
| Západní obvodová stěna | 800 | 774,7 | 800 | 131,6 | 87,71 % |
| Uliční obvodová stěna | 800 | 814,2 | 850 | 116,3 | 77,53 % |
| Zahradní obvodová stěna | 800 | 802,9 | 850 | 129,5 | 86,34 % |
| Stěna S.03–S.04 | 900 | 893,6 | 900 | 134,3 | 89,50 % |
| Stěna S.04–S.05 | 900 | 833,8 | 900 | 126,7 | 84,49 % |
| Příčná stěna zahradních pokojů | 700 | 621,9 | 700 | 122,4 | 81,63 % |
| Stěna S.01–S.02 | 600 | 534,1 | 600 | 122,7 | 81,81 % |

Mezní šířka odpovídá přesně cílovému využití. Návrh je zaokrouhlen nahoru po 50 mm a žádný současný pas se nezmenšuje. S.01–S.02 lze ponechat 600 mm; samostatný výpočet by dovolil 550 mm, ale zmenšení není pro splnění cíle potřeba.

## Rozhodující polohy po změně šířky

| Pas | Začátek kontrolního metru [m] | Konec [m] | Síla [kN/m] |
|---|---:|---:|---:|
| Východní obvodová stěna | 0,354 | 1,354 | 119,334 |
| Západní obvodová stěna | 3,180 | 4,180 | 105,252 |
| Uliční obvodová stěna | 2,720 | 3,720 | 98,849 |
| Zahradní obvodová stěna | 2,770 | 3,770 | 110,077 |
| Stěna S.03–S.04 | 0,628 | 1,628 | 120,830 |
| Stěna S.04–S.05 | 3,180 | 4,180 | 114,056 |
| Příčná stěna zahradních pokojů | 3,196 | 4,196 | 85,711 |
| Stěna S.01–S.02 | 5,922 | 6,922 | 73,627 |

Pro každý pas je původní šířka numericky ověřena vůči výpočtu pevné střešní rezervy; největší odchylka maxima je 2.84e-14 kPa. Jde o kontrolu zatěžovacího modelu a předpokládaného tlaku, nikoli o úplné posouzení sedání, výztuže, skutečných koncentrací u otvorů nebo únosnosti základové půdy.

`OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/foundation-matplotlib .venv-pdf/bin/python foundation_fixed_roof_widths.py`
