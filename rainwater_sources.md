# Dešťové hospodářství – koordinační poznámky

16. 12. 2026. Interní podklad, mimo vydávanou dokumentaci.

Stavebník zvolil generickou akumulaci **7 m³** místo původních 10 m³.
Levá strana znamená pohled z ulice na dům: nádrž leží směrem ke garáži
od ČOV. Parametry a potrubní půdorys spravuje `rainwater_design.py`.
Oficiální zprávy a C.3 uvádějí pouze RN, objem a funkční požadavky.

Rozměrovým podkladem je [DESTO SOLID 7000](https://eshop.destovka.eu/podzemni-nadrz-na-destovou-vodu-desto-solid-7000-litru/),
2,70 ×2,15 ×2,35 m. [Montážní návod v3.1](https://eshop.destovka.eu/user/documents/upload/desto/SOLID-7000/DESTO_Solid_7000_Montazni_Navod_v3.1.pdf),
kapitoly4.2/4.3/9: pracovní prostor500 mm, od základů2,2 m,
od dalších podzemních objektů1 m; osobní vozidla do3,5 t vyžadují krytí
nejméně425 mm nad žebry, předepsanou nosnou skladbu a nezávisle založený
pojezdový poklop s teleskopem. Dodávaný zákryt není pojezdový.
Limity spodní vody a provedení obsypu jsou součástí výběru osazení.

Střed RN má v modelových osách X=4,300 aY=−4,010 m. Vnější půdorys
má od ČOV přibližně1,945 m a od uličního pasu2,655 m; pracovní jáma
s500mm přesahem zůstává v řešených parcelách. Nejde o návrh pažení.
Sběr vede ze dvou uličních svodů a povrchového vpustu přes filtraci do RN.
Přepad se připojí doRŠ1 na odtoku z ČOV, s ochranou proti vzdutí,
bez zavádění dešťové vody do biologického procesu. Stávající návrh ČOV
a jeho kóty se nemění.

Pro prostorovou orientaci při osobním pojezdu lze uvažovat krytí500 mm
nad žebry (horní hrana žeber přibližně2,12 m nade dnem) a200mm lože.
Při místní ÚT415,30 m by dno bylo412,68 a osa přepadu414,54 m Bpv,
tedy výše než dno RŠ1 (413,439 m Bpv). Jde pouze o rezervu pro gravitační
napojení, nikoli stanovené realizační výšky či ověření vztlaku.

**Otevřeno:** návrhový dešťový průtok, dovolený odtok do městského systému
a případný požadovaný trvale volný retenční objem. Sedm kubíků je zvolená
akumulace pro zálivku, nikoli vypočtený právní či hydrologický minimální
objem. Při plné nádrži se její celý objem nemůže započítat jako volná retence.
Roční bilance v B se samotnou změnou objemu nádrže nemění.
