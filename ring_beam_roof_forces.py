"""Roof gravity/snow thrust and lateral ring-beam force envelopes.

Fixed horizontal rafter seats; full physical roof, 64 snow patterns, ULS/SLS.
One-way transfer of complete concurrent reactions to a two-span ring beam.
Does not modify the house model or official reports.
"""
from pathlib import Path
from dataclasses import asdict
import hashlib,json,math
import numpy as np
from roof_frame_3d_house2 import House2Inputs,Layout,Settings,build_roof_model,solve_roof_model,support_rows,tributary_widths
from purlin_check import patterned_snow

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/ring_beam_roof_forces'
SOURCES=['house2.py','ring_beam_roof_forces.py','roof_frame_3d_house2.py','roof_frame_3d.py','purlin_check.py','materials.py']
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def kbeam(length,EI):
    l=length
    return EI/l**3*np.array([[12,6*l,-12,6*l],[6*l,4*l*l,-6*l,2*l*l],
        [-12,-6*l,12,-6*l],[6*l,2*l*l,-6*l,4*l*l]])


def ring_response(points,forces,supports,EI,ends):
    """m,kN,kNm. Three lateral translations fixed, all rotations free.

    Concrete continuity retained at the middle support. Outside-rafter loads
    are represented at their true stations; the short wood overhang transfers
    their force and moment to the concrete end. No fictitious extra restraints.
    """
    stations=np.array(sorted(set([*points,*supports,*ends])),dtype=float)
    index={float(y):i for i,y in enumerate(stations)}
    K=np.zeros((len(stations)*2,len(stations)*2));F=np.zeros(len(stations)*2)
    for i,(a,b) in enumerate(zip(stations,stations[1:])):
        dof=np.array([2*i,2*i+1,2*i+2,2*i+3]);K[np.ix_(dof,dof)]+=kbeam(b-a,EI)
    for y,p in zip(points,forces):F[2*index[float(y)]]+=p
    fixed=[2*index[float(y)] for y in supports]
    free=np.setdiff1d(np.arange(len(F)),fixed)
    u=np.zeros(len(F));u[free]=np.linalg.solve(K[np.ix_(free,free)],F[free])
    reaction=K@u-F
    # Keep only restrained DOFs; free-DOF residuals are numerical noise.
    nodal=F[::2].copy()
    for d in fixed:nodal[d//2]+=reaction[d]
    M=-np.array([sum(f*(x-y) for y,f in zip(stations,nodal) if y<=x) for x in stations])
    V=-np.cumsum(nodal)[:-1]
    eq=max(abs(sum(nodal)),abs(sum(nodal*stations)))
    if eq>1e-6:raise ValueError('Ring equilibrium failed: '+str(eq))
    spans=[]
    for lo,hi in zip(supports,supports[1:]):
        mask=(stations>=lo-1e-10)&(stations<=hi+1e-10)
        mid=(stations[:-1]+stations[1:])/2
        si=(mid>lo)&(mid<hi)
        ids=np.flatnonzero(mask);ip=ids[np.argmax(M[ids])];im=ids[np.argmin(M[ids])]
        spans.append(dict(start_m=lo,end_m=hi,length_m=hi-lo,
            M_positive_kNm=float(M[ip]),M_positive_y_m=float(stations[ip]),
            M_negative_kNm=float(M[im]),M_negative_y_m=float(stations[im]),
            V_abs_kN=float(max(abs(V[si])))))
    return dict(stations_m=stations.tolist(),point_loads_kN=F[::2].tolist(),
        moment_kNm=M.tolist(),shear_kN=V.tolist(),elastic_gross_deflection_mm=(u[::2]*1000).tolist(),
        support_forces_kN=[float(-reaction[2*index[float(y)]]) for y in supports],
        spans=spans,equilibrium_residual=eq)


def simple_comparison(points,forces,supports):
    """Independent spans with overhang loads outside the first/last supports.

    Middle support transfers force but no moment. Direct statics, not FE.
    """
    spans=[]
    for span,(lo,hi) in enumerate(zip(supports,supports[1:])):
        keep=[i for i,y in enumerate(points) if
              (span==0 or y>=lo) and (span==len(supports)-2 or y<hi)]
        yy=np.array([points[i] for i in keep]);pp=np.array([forces[i] for i in keep]);L=hi-lo
        rb=float(sum(pp*(yy-lo))/L);ra=float(sum(pp)-rb)
        stations=sorted(set([lo,hi,*yy.tolist()]))
        m=[ra*max(0.,x-lo)+rb*max(0.,x-hi)-sum(p*max(0.,x-y) for y,p in zip(yy,pp)) for x in stations]
        mid=[(x+y)/2 for x,y in zip(stations,stations[1:]) if x>=lo-1e-10 and y<=hi+1e-10]
        vv=[ra-sum(p for y,p in zip(yy,pp) if y<x) for x in mid]
        field=[i for i,x in enumerate(stations) if lo<=x<=hi]
        spans.append(dict(start_m=lo,end_m=hi,length_m=L,
            M_positive_kNm=max(m[i] for i in field),M_negative_kNm=min(m[i] for i in field),
            V_abs_kN=max(abs(v) for v in vv),support_forces_kN=[ra,rb]))
    return spans


def solve_roof():
    data=House2Inputs(ROOT/'house2.py')
    settings=Settings(roof_mass_outside_supports_factor=1.,rafter_connectors=False,
        gravity=9.81,horizontal_stiffness_kn_mm=None)
    layout=Layout.from_house(ROOT/'house2.py',rafter_connectors=False)
    roof=build_roof_model(layout,settings);patterned_snow(roof,data)
    for name in list(roof.model.load_combos):
        if name.startswith('FIN'):del roof.model.load_combos[name]
    print('Solving fixed-seat roof: 64 snow patterns x ULS/SLS',flush=True)
    residual=solve_roof_model(roof)
    rows=[r for r in support_rows(roof) if r['kind']=='wall_plate_seat']
    return dict(source_hashes={p:sha(ROOT/p) for p in SOURCES},settings=asdict(settings),
        max_equilibrium_residual=max(residual.values()),rows=rows)


def envelope(rows,key,limit):
    return max((r for r in rows if r['limit']==limit),key=lambda r:abs(r[key]))


def analyse(forces):
    data=House2Inputs(ROOT/'house2.py')
    supports=[data.get('FRONT_WALL_THICKNESS')/2,data.get('GARDEN_ROOMS_WALL_CENTER_Y'),
              data.get('HOUSE_DEPTH')-data.get('BACK_WALL_THICKNESS')/2]
    EI=31476000*data.get('UPPER_RING_BEAM_HEIGHT')*data.get('UPPER_SIDE_RING_BEAM_WIDTH')**3/12
    widths=tributary_widths(data.get('RAFTER_Y_POSITIONS'),-data.get('ROOF_GABLE_OVERHANG'),
        data.get('HOUSE_DEPTH')+data.get('ROOF_GABLE_OVERHANG'))
    rows=forces['rows'];cases=[];spanrows=[];simplerows=[];supprows=[];rafters=[]
    for combo in sorted(set(r['combination'] for r in rows)):
        for side,sign in [('E',-1),('W',1)]:
            rr=sorted([r for r in rows if r['combination']==combo and r['member'].endswith('PLATE_'+side)],key=lambda r:r['y_m'])
            if len(rr)!=len(widths):raise ValueError('Missing rafter seats')
            y=[r['y_m'] for r in rr];P=[sign*r['Fx_kN'] for r in rr]
            response=ring_response(y,P,supports,EI,[-data.get('WALL_PLATE_OVERHANG'),
                                    data.get('HOUSE_DEPTH')+data.get('WALL_PLATE_OVERHANG')])
            identity=dict(combination=combo,limit=combo[:3],side=side)
            cases.append(dict(**identity,response=response,total_thrust_kN=sum(P)))
            for i,t in enumerate(response['spans']):spanrows.append(dict(**identity,span=i,**t))
            for i,t in enumerate(simple_comparison(y,P,supports)):simplerows.append(dict(**identity,span=i,**t))
            for i,F in enumerate(response['support_forces_kN']):supprows.append(dict(**identity,support=i,y_m=supports[i],force_kN=F))
            for i,(row,p) in enumerate(zip(rr,P)):
                rafters.append(dict(**identity,member=row['member'],y_m=row['y_m'],
                    outward_kN=p,tributary_width_m=widths[i],equivalent_line_kN_m=p/widths[i]))
    summary={}
    for limit in ['SLS','ULS']:
        ss=[]
        for i in range(2):
            select=lambda r:r['limit']==limit and r['span']==i
            x=[r for r in spanrows if select(r)];simple=[r for r in simplerows if select(r)]
            ss.append(dict(span_m=supports[i+1]-supports[i],
                continuous_positive=max(x,key=lambda r:r['M_positive_kNm']),
                continuous_negative=min(x,key=lambda r:r['M_negative_kNm']),
                continuous_shear=max(x,key=lambda r:r['V_abs_kN']),
                simple_positive=max(simple,key=lambda r:r['M_positive_kNm']),
                simple_shear=max(simple,key=lambda r:r['V_abs_kN'])))
        summary[limit]=dict(spans=ss,peak_rafter=envelope(rafters,'outward_kN',limit),
            peak_local_line=envelope(rafters,'equivalent_line_kN_m',limit),
            support_forces=[max([r for r in supprows if r['limit']==limit and r['support']==i],key=lambda r:abs(r['force_kN'])) for i in range(3)],
            total_one_wall=max([r for r in cases if r['limit']==limit],key=lambda r:abs(r['total_thrust_kN']))['total_thrust_kN'])
    return dict(source_hashes=forces['source_hashes'],supports_m=supports,
        ring_width_mm=data.get('UPPER_SIDE_RING_BEAM_WIDTH')*1000,
        verified_geometry_reuse=forces.get('verified_geometry_reuse'),
        methods=dict(roof='Fixed horizontal rafter seats; all 64 snow masks, concurrent reactions',
            ring='Continuous two-span constant-EI beam, translations fixed at three wall centrelines, rotations free',
            alternative='Independent simply supported spans; no middle-support moment transfer',
            limitations='Plan bending/shear only. One-way transfer, no roof/ring stiffness coupling; vertical eccentricity/torsion, lateral support capacity, anchorage, cracking, creep and wind are not checked'),
        summary=summary,cases=cases,span_rows=spanrows,simple_rows=simplerows,
        restraint_forces=supprows,rafter_forces=rafters,
        max_roof_equilibrium_residual=forces['max_equilibrium_residual'])


def publish(result):
    import csv
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    with (OUT/'rafter_forces.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(result['rafter_forces'][0]));w.writeheader();w.writerows(result['rafter_forces'])
    with (OUT/'restraint_forces.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(result['restraint_forces'][0]));w.writeheader();w.writerows(result['restraint_forces'])
    for limit,s in result['summary'].items():
        print(limit,'peak rafter',s['peak_rafter'],flush=True)
        for span in s['spans']:
            print('span',span['span_m'],'M+',span['continuous_positive']['M_positive_kNm'],
                'M-',span['continuous_negative']['M_negative_kNm'],'V',span['continuous_shear']['V_abs_kN'],
                'simple M+',span['simple_positive']['M_positive_kNm'],flush=True)
        print('restraints:',[r['force_kN'] for r in s['support_forces']],flush=True)
    write_summary(result)


def write_summary(result):
    import csv
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator
    s=result['summary']['SLS'];u=result['summary']['ULS']
    supports=result['supports_m']
    cases=[r for r in result['cases'] if r['limit']=='ULS']
    stations=np.array(cases[0]['response']['stations_m'])
    moments=np.array([r['response']['moment_kNm'] for r in cases])
    by_rafter=[]
    for member in sorted(set(r['member'] for r in result['rafter_forces'])):
        rows=[r for r in result['rafter_forces'] if r['member']==member]
        a=max([r for r in rows if r['limit']=='SLS'],key=lambda r:abs(r['outward_kN']))
        b=max([r for r in rows if r['limit']=='ULS'],key=lambda r:abs(r['outward_kN']))
        by_rafter.append(dict(member=member,side=a['side'],y_m=a['y_m'],
            H_SLS_kN=a['outward_kN'],SLS_combination=a['combination'],
            H_ULS_kN=b['outward_kN'],ULS_combination=b['combination']))
    with (OUT/'rafter_envelopes.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(by_rafter[0]));w.writeheader();w.writerows(by_rafter)
    east=sorted([r for r in by_rafter if r['side']=='E'],key=lambda r:r['y_m'])
    fig,axes=plt.subplots(2,1,figsize=(10,6.6),sharex=True,gridspec_kw={'height_ratios':[1,1.3]})
    fig.suptitle('Věnec pod pozednicí – vodorovný tlak krovu',fontsize=14)
    ax=axes[0]
    ax.bar([r['y_m'] for r in east],[r['H_ULS_kN'] for r in east],width=.16,color='#a23b38',label='MSÚ – obálka jednotlivých krokví')
    ax.plot([r['y_m'] for r in east],[r['H_SLS_kN'] for r in east],'o--',color='#16638a',ms=4,label='MSP – obálka jednotlivých krokví')
    ax.set_ylabel('Síla od krokve [kN]');ax.legend(fontsize=8,loc='upper left')
    ax.set_title('Východní strana; maxima jednotlivých sil nemusí působit současně',fontsize=9)
    ax=axes[1]
    ax.fill_between(stations,moments.min(axis=0),moments.max(axis=0),color='#e9b5b3',alpha=.8,label='MSÚ – obálka obou stran a 64 sněhových vzorů')
    ax.plot(stations,moments.max(axis=0),color='#a23b38',lw=1.6)
    ax.plot(stations,moments.min(axis=0),color='#a23b38',lw=1.6)
    ax.axhline(0,color='black',lw=.8);ax.set_ylabel('Moment [kNm]')
    ax.set_xlabel('Poloha podél domu y [m]; vlevo ulice, vpravo zahrada')
    ax.legend(fontsize=8,loc='lower right')
    for at,label in zip(supports,['Uliční stěna','Příčná stěna zahradních pokojů','Zahradní stěna']):
        for ax in axes:ax.axvline(at,color='#555',ls='--',lw=.7)
        axes[1].annotate(label,xy=(at,0),xytext=(0,8),textcoords='offset points',rotation=90,
                         ha='right',va='bottom',fontsize=8)
    for ax in axes:
        ax.grid(axis='y',alpha=.2);ax.xaxis.set_major_locator(MultipleLocator(1))
    fig.tight_layout(rect=(0,0,1,.95))
    fig.savefig(OUT/'ring_beam_forces.svg');fig.savefig(OUT/'ring_beam_forces.pdf');plt.close(fig)
    fmt=lambda x:f'{x:.2f}'.replace('.',',')
    table=[]
    for i,label in enumerate(['Uliční pole','Zahradní pole']):
        a=s['spans'][i];b=u['spans'][i]
        table.append(f"| {label} | {fmt(b['span_m'])} | {fmt(a['continuous_positive']['M_positive_kNm'])} | {fmt(b['continuous_positive']['M_positive_kNm'])} | {fmt(b['continuous_shear']['V_abs_kN'])} |")
    support_table=[]
    for i,label in enumerate(['Uliční stěna','Stěna zahradních pokojů','Zahradní stěna']):
        support_table.append(f"| {label} | {fmt(s['support_forces'][i]['force_kN'])} | {fmt(u['support_forces'][i]['force_kN'])} |")
    doc=f'''# Věnec pod pozednicí – skutečné vodorovné síly z modelu krovu

Interní podklad, 14. 12. 2026. Žádné změny geometrie nebo výztuže domu,
žádný zásah do vydané dokumentace. Navazuje na první odhad 2000 kgf/m.

## Model a zatížení

- Stavebníkem potvrzené boční podepření u uliční, zahradní a příčné stěny
  zahradních pokojů. V modelu se tyto **předpokládají jako účinné tuhé boční
  podpory**; jejich pevnost a ukotvení se tímto výpočtem nedokládají.
- Osy podpor y = {', '.join(fmt(v) for v in supports)} m: skutečná rozpětí
  **5,25 + 3,50 m**. Koncové rotace jsou volné; nad prostřední podporou
  zůstává momentová kontinuita věnce.
- Průřez věnce {result['ring_width_mm']:.0f} mm napříč stěnou ×330 mm na výšku. Vodorovný ohyb
  se počítá v rovině půdorysu. Konstantní tuhost po délce; pro srovnání
  je navíc vyčísleno nezávislé prosté uložení obou polí.
- Krov podle současného `house2.py`: C22, vaznice 180×260 mm, skutečné
  sloupky a tlaková sedla, čtyři příčné trámy; bez experimentálních spojek
  u každé krokve. Stálé vrstvy **150 kg/m² skutečné šikmé plochy**,
  vlastní tíha nosného dřeva 450 kg/m³; sníh **1,50 kN/m² vodorovného průmětu**.
- **Příčně pevná osedlání krokví**. Spoje na vaznicích odpovídají
  dosavadnímu prostorovému modelu. Počítá se všech **64 nezávislých
  sněhových vzorů** (tři podélné části ×dvě střešní roviny, bez/plný sníh).
  Každý vzor samostatně v MSP G+S a MSÚ 1,35G+1,50S; tlakové kontakty
  sedel se pro každý vzor otevírají/zavírají podle výsledku.
- Do věnce se pro každý případ přenáší **celá současná sada reakcí**, nikoli
  součet nezávislých maxim jednotlivých krokví. Krátké přesahy krokví mimo
  koncové stěny se zachovávají včetně odpovídajících momentových účinků;
  zatížení musí přes pozednici a kotvy přejít do konce betonového věnce.

## Vypočtené síly

| Pole | Rozpětí [m] | Kladný moment MSP [kNm] | Kladný moment MSÚ [kNm] | Smyk MSÚ [kN] |
|---|---:|---:|---:|---:|
{chr(10).join(table)}

Záporný moment nad prostřední podporou: MSP
**{fmt(min(t['continuous_negative']['M_negative_kNm'] for t in s['spans']))} kNm**,
MSÚ **{fmt(min(t['continuous_negative']['M_negative_kNm'] for t in u['spans']))} kNm**.
Kladné momenty namáhají v tahu vnější líc, záporné vnitřní líc věnce;
modelová rohová výztuž je na obou stranách.

| Přenos do boční podpory – jedna strana domu | MSP [kN] | MSÚ [kN] |
|---|---:|---:|
{chr(10).join(support_table)}

Tyto reakce jsou **obálky jednotlivých podpor** a nemusí nastat současně.
V opačné obvodové stěně mají síly opačný globální směr (směřují ven z domu).
Při symetrickém zatížení se musí mezi obvodovými stěnami uzavřít tahovým
ztužujícím systémem; opačné globální směry neznamenají nulové lokální kotvení.

Největší vodorovná síla od jedné krokve: MSP
**{fmt(s['peak_rafter']['outward_kN'])} kN**, MSÚ
**{fmt(u['peak_rafter']['outward_kN'])} kN**,
y = {fmt(u['peak_rafter']['y_m'])} m.
Místní ekvivalent MSÚ na zatěžovací šířku {fmt(u['peak_local_line']['tributary_width_m'])} m:
**{fmt(u['peak_local_line']['equivalent_line_kN_m'])} kN/m**;
nejde o rovnoměrné zatížení celého věnce.
Součet tlaku do celé jedné pozednice nejvýše MSP {fmt(s['total_one_wall'])} kN,
MSÚ {fmt(u['total_one_wall'])} kN.

## Vliv průběžnosti a předběžný význam

Při nezávislém prostém uložení polí (bez přenosu momentu nad prostřední
podporou) roste největší moment MSÚ uličního pole na
**{fmt(u['spans'][0]['simple_positive']['M_positive_kNm'])} kNm**,
zahradního na **{fmt(u['spans'][1]['simple_positive']['M_positive_kNm'])} kNm**.
Skutečná průběžnost a vyztužení přes tuto podporu jsou tedy významné.

Pro srovnání: předchozí hrubý odhad 2 t/m na prostém rozpětí 5 m dával
MEd ≈92 kNm. Současný model místo něj dává obálku průběžného věnce
nejvýše **26,34 kNm**. Předběžná ohybová únosnost dvou tažených Ø16
z prvního odhadu (C25/30/B500, bez příznivého vlivu protilehlé výztuže)
byla přibližně29,4 kNm, tedy nyní vychází samotný ohyb blízko90 %.
**To není dokončené posouzení věnce:** zbývají skutečná výztuž, třmínky,
trhliny a dlouhodobé deformace, kotvení a přenos do příčných podpor,
excentricity a kroucení od výškové polohy připojení pozednice.

## Meze výpočtu a kontrola

Jde o jednosměrný přenos sil: krov má příčně pevné pozednice, věnec je
pak samostatně zatížen jejich reakcemi. Pružné posuny věnce nejsou zpětně
zavedeny do krovu. Přesná interakce, nerovnoměrné popraskání a poddajnost
podpor mohou měnit rozdělení sil. Tabulky věnce pokrývají ohyb a smyk
v půdorysné rovině; nejde o úplnou kombinaci svislých účinků a kroucení.
Toto jsou účinky tíhy a sněhu;
**vítr, sání a kapacity kotev nejsou zahrnuty**. Nejde o nové normové
odvození sněhového zatížení ani návrh pro provádění.

Statika věnce ověřena uzavřenými řešeními pro středové břemeno,
stejná sousední pole a konzolu; obecný nesymetrický případ porovnán
s nezávislým modelem PyNite. Rovnováha celého krovu i každého zatíženého
věnce se kontroluje silově a momentově. Jednotlivé varianty jsou zachovány
v JSON a úplné reakce krokví i podpor v CSV.

![Obálka sil a momentů](build/house2/ring_beam_roof_forces/ring_beam_forces.svg)

Podklady: ČSN EN1990, ČSN EN1991-1-3; pro koncepci průběžného železobetonu
[EN1992-1-1, kap.5 – pružná analýza](https://gmcconcrete.co.uk/pdf/EuropeanStandard.pdf).
Výsledky nejsou prezentovány jako autorizační statický posudek.
'''
    (ROOT/'ring_beam_roof_forces.md').write_text(doc)


def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--reuse-roof',action='store_true')
    p.add_argument('--unchanged-roof-from',type=Path,
                   help='Previous house source: prove the complete roof layout is unchanged before reusing its forces')
    args=p.parse_args()
    OUT.mkdir(parents=True,exist_ok=True);path=OUT/'roof_reactions.json'
    if args.reuse_roof:
        forces=json.loads(path.read_text())
        if args.unchanged_roof_from:
            old=args.unchanged_roof_from
            if sha(old)!=forces['source_hashes']['house2.py']:
                raise ValueError('Previous house source does not match cached forces')
            normal=lambda source:json.loads(json.dumps(asdict(Layout.from_house(source,rafter_connectors=False)),default=str))
            before,after=normal(old),normal(ROOT/'house2.py')
            before.pop('source');after.pop('source')
            if before!=after:raise ValueError('Roof geometry changed; solve the roof again')
            forces['verified_geometry_reuse']=dict(
                previous_house_sha256=sha(old),new_house_sha256=sha(ROOT/'house2.py'),
                identical_roof_layout_sha256=hashlib.sha256(json.dumps(after,sort_keys=True).encode()).hexdigest(),
                reason='Only RC ring beam width/reinforcement changed; complete prescribed-support timber roof layout identical')
            forces['source_hashes']['house2.py']=sha(ROOT/'house2.py')
        for name,digest in forces['source_hashes'].items():
            if name!=Path(__file__).name and sha(ROOT/name)!=digest:raise ValueError('Stale roof force cache: '+name)
        forces['source_hashes'][Path(__file__).name]=sha(__file__)
        path.write_text(json.dumps(forces,indent=2)+'\n')
    else:
        forces=solve_roof();path.write_text(json.dumps(forces,indent=2)+'\n')
    publish(analyse(forces))


if __name__=='__main__':main()
