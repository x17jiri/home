"""Whole-roof vertical gravity/snow loads from the current IFC and build-up.

No drawing/model changes and no frame solve. Run with .venv-pdf/bin/python.
The adopted 150 kg/m² is a project allowance, not a measured material mass.
Wind, local drift and member/connection capacity are separate checks.
"""
from __future__ import annotations

from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path

import ifcopenshell
import ifcopenshell.geom
import ifcopenshell.util.element as element
import ifcopenshell.util.placement as placement
import ifcopenshell.util.shape as shape
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

from pdf_utils import markdown_to_pdf

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/roof_loads'
GRAVITY=9.81
TIMBER_DENSITY=450.  # Same working density as the existing roof frame model.
WOOL_DENSITY=60.    # Working upper mass allowance, not a selected product.
FERMACELL_DENSITY=1200.  # Manufacturer 1150 ± 50 kg/m³; use the upper value.
TILE_MASS=60.       # Working cover allowance, no specific tile selected.
LAYERS_ALLOWANCE=150.  # kg/m² slope, excludes principal frame; includes battens.
SNOW_ROOF_KPA=1.5  # Existing project assumption on horizontal area, not ground snow.
FRAME_PREFIXES={
    'Pozednice':'Pozednice', 'Vaznice ':'Vaznice',
    'Sloupek vaznice ':'Sloupky vaznic', 'Sedlo vaznice ':'Sedla',
    'Spojovací trám mezi vaznicemi ':'Příčné spojovací trámy',
    'Krokev ':'Krokve', 'Kleština ':'Kleštiny',
}


def roof_quantities(path):
    model=ifcopenshell.open(str(path));settings=ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS,True)
    groups=defaultdict(list);footprints=[];normals=[]
    for product in model.by_type('IfcElement'):
        # Openings have geometry and inherit their host's storey: never weigh them.
        if product.is_a('IfcOpeningElement'):continue
        storey=element.get_container(product);group=None
        if storey and (storey.Name or '').startswith('Roof - '):
            group=storey.Name.removeprefix('Roof - ')
        if product.is_a('IfcBeam'):
            for prefix,label in FRAME_PREFIXES.items():
                if (product.Name or '').startswith(prefix):group=label;break
        if group is None:continue
        holder=ifcopenshell.geom.create_shape(settings,product)
        vertices=np.asarray(holder.geometry.verts).reshape(-1,3).copy()
        faces=np.asarray(holder.geometry.faces).reshape(-1,3).copy()
        volume=float(shape.get_volume(holder.geometry))
        if volume<0:raise ValueError(('Negative solid volume',product.Name))
        row=dict(name=product.Name,guid=product.GlobalId,volume_m3=volume)
        props=element.get_pset(product,'BBIM_RoofLayer')
        if props:row['surface_equivalent_m2']=volume/props['Thickness']
        if group=='Roof tiles':
            normal=placement.get_local_placement(model.by_guid(props['RoofPlane']).ObjectPlacement)[:3,2]
            normals.append(normal)
            triangles=vertices[faces]
            cross=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
            lengths=np.linalg.norm(cross,axis=1)
            top=(cross@normal)/np.maximum(lengths,1e-20)>.999999
            row['top_area_m2']=float(lengths[top].sum()/2)
            footprints += [p for tri in triangles[top] if (p:=Polygon(tri[:,:2])).area>1e-10]
        groups[group].append(row)
    if len(normals)!=2 or abs(normals[0][2]-normals[1][2])>1e-8:
        raise ValueError('Expected two matching pitched roof slopes')
    net=unary_union(footprints);gross=net.convex_hull
    c=float(normals[0][2])
    return dict(groups=dict(groups),gross_plan_m2=gross.area,net_plan_m2=net.area,
                gross_slope_m2=gross.area/c,net_tile_surface_m2=sum(r['top_area_m2'] for r in groups['Roof tiles']),
                cosine=c,angle_deg=math.degrees(math.acos(c)),bounds=list(gross.bounds))


def calculate():
    source=ROOT/'house2.py';ifc=ROOT/'house2.ifc'
    if ifc.stat().st_mtime<source.stat().st_mtime:raise ValueError('IFC predates house2.py; regenerate one plan first')
    q=roof_quantities(ifc)
    a=q['gross_slope_m2'];groups=q['groups']
    def volume(group):return sum(r['volume_m3'] for r in groups[group])
    frame=[]
    for label in FRAME_PREFIXES.values():
        v=volume(label)
        frame.append(dict(label=label,count=len(groups[label]),volume_m3=v,mass_kg=v*TIMBER_DENSITY))
    frame_mass=sum(r['mass_kg'] for r in frame)
    lining_area=volume('Gypsum fibreboard')/.030
    rows=[]
    def add(label,quantity,rate,unit,note=''):
        mass=quantity*rate
        rows.append(dict(label=label,quantity=quantity,rate=rate,unit=unit,mass_kg=mass,
                         force_kN=mass*GRAVITY/1000,note=note))
    add('Střešní krytina',a,TILE_MASS,'m² × kg/m²','Hmotnostní rezerva 60 kg/m²; konkrétní krytina dosud neurčena.')
    add('Latě a kontralatě',volume('Tile battens')+volume('Counter-battens'),TIMBER_DENSITY,'m³ × kg/m³')
    add('Dřevěný záklop 24 mm',volume('Timber boarding'),TIMBER_DENSITY,'m³ × kg/m³')
    add('SOLITEX MENTO 3000',sum(r['surface_equivalent_m2'] for r in groups['Roofing underlay']),.150,'m² × kg/m²')
    add('Kamenná vata 200 + 200 mm',a*.4,WOOL_DENSITY,'m³ × kg/m³',
        'Pro horní hmotnostní odhad plných 400 mm na celé hrubé šikmé ploše včetně přesahů; bez odpočtu objemu krokví.')
    add('INTELLO',sum(r['surface_equivalent_m2'] for r in groups['Vapour barrier']),.085,'m² × kg/m²')
    add('Fermacell 3 × 10 mm',volume('Gypsum fibreboard'),FERMACELL_DENSITY,'m³ × kg/m³')
    # Lining battens are specified in the assembly, but not individual IFC solids.
    add('Rošt podhledu 40 × 60 mm po 400 mm',lining_area*.04*.06/.4,TIMBER_DENSITY,'m³ × kg/m³')
    add('Doplňky, klempířské prvky a spojovací prostředky',a,3.,'m² × kg/m²','Plošná hmotnostní rezerva.')
    layer_estimate=sum(r['mass_kg'] for r in rows)
    layers_adopted=a*LAYERS_ALLOWANCE
    if layer_estimate>layers_adopted:raise ValueError('Build-up exceeds the adopted 150 kg/m² allowance')
    G=(layers_adopted+frame_mass)*GRAVITY/1000
    S=q['gross_plan_m2']*SNOW_ROOF_KPA
    return dict(date='13. 12. 2026',geometry=q,frame=frame,layer_estimate=rows,
        assumptions=dict(timber_kg_m3=TIMBER_DENSITY,wool_kg_m3=WOOL_DENSITY,
                         fermacell_kg_m3=FERMACELL_DENSITY,tile_kg_m2=TILE_MASS,
                         adopted_layers_kg_m2=LAYERS_ALLOWANCE,snow_roof_kPa=SNOW_ROOF_KPA,
                         gravity_m_s2=GRAVITY,gamma_G=1.35,gamma_S=1.5),
        lining_area_m2=lining_area,frame_mass_kg=frame_mass,layer_estimate_kg=layer_estimate,
        estimated_total_dead_mass_kg=layer_estimate+frame_mass,
        adopted_layers_mass_kg=layers_adopted,adopted_dead_mass_kg=layers_adopted+frame_mass,
        layer_reserve_kg=layers_adopted-layer_estimate,G_kN=G,S_kN=S,
        service_total_kN=G+S,service_equivalent_t=(G+S)/GRAVITY,
        factored_gravity_kN=1.35*G+1.5*S,factored_equivalent_t=(1.35*G+1.5*S)/GRAVITY,
        source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,ifc,Path(__file__))})


def publish(data):
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'results.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    with (OUT/'components.csv').open('w',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(('Položka','Množství','Jednotka','Jednotková hmotnost','kg','kN','Poznámka'))
        for r in data['layer_estimate']:writer.writerow((r['label'],r['quantity'],r['unit'],r['rate'],r['mass_kg'],r['force_kN'],r['note']))
        for r in data['frame']:writer.writerow((r['label'],r['volume_m3'],'m³ × kg/m³',TIMBER_DENSITY,r['mass_kg'],r['mass_kg']*GRAVITY/1000,''))
    def n(value,digits=2):return f'{value:.{digits}f}'.replace('.',',')
    q=data['geometry'];x0,y0,x1,y1=q['bounds']
    lines=['# Celkové svislé zatížení střechy','',f"Datum: {data['date']}. Početní podklad pro další posouzení krovu; model ani výkresy se nemění.",'',
        '## Geometrie','',
        f"Střecha má dvě roviny se sklonem **{n(q['angle_deg'])}°**. Hrubý vodorovný půdorys krytiny včetně přesahů je "
        f"**{n(x1-x0)} × {n(y1-y0)} m = {n(q['gross_plan_m2'])} m²**. Celková hrubá šikmá plocha je "
        f"**A = {n(q['gross_plan_m2'])} / cos({n(q['angle_deg'])}°) = {n(q['gross_slope_m2'])} m²**. "
        'Pro tíhové zatížení se neodečítá malý otvor komína.', '',
        '## Hmotnostní kontrola aktuální skladby','',
        'Krytina 60 kg/m² a kamenná vata 60 kg/m³ jsou zvolené výpočtové hmotnostní rezervy, nikoli údaje o již vybraných výrobcích. '
        'Fermacell se počítá horní hodnotou 1200 kg/m³ z výrobního rozmezí 1150 ± 50 kg/m³. Dřevo má pracovní hustotu 450 kg/m³. '
        'Konstrukční dřevo je oceněno objemy skutečných modelovaných prvků. Otvory nejsou váženy jako další tělesa.', '',
        '| Složka skladby | Hmotnost [kg] | Síla [kN] |','|---|---:|---:|']
    for r in data['layer_estimate']:lines.append(f"| {r['label']} | {n(r['mass_kg'],1)} | {n(r['force_kN'])} |")
    lines += [f"| **Skladba celkem bez hlavního nosného dřeva** | **{n(data['layer_estimate_kg'],1)}** | **{n(data['layer_estimate_kg']*GRAVITY/1000)}** |",'',
        'Vata je pro horní odhad započtena jako plných 400 mm na celé hrubé šikmé ploše včetně přesahů, bez odpočtu krokví. '
        'Nejde o návrh doplnit izolaci do přesahů. Plocha podhledu pochází ze skutečných šikmých i vodorovných desek; '
        'rošt 40 × 60 mm po 400 mm je doplněn výpočtem, protože jednotlivé latě roštu nejsou modelovány. '
        'Instalační mezera zůstává bez vaty. Tloušťka obálkové vrstvy krytiny není převáděna na hmotnost plného betonového tělesa.', '',
        '## Hlavní nosné dřevo','', '| Prvky | Počet | Objem [m³] | Hmotnost [kg] |','|---|---:|---:|---:|']
    for r in data['frame']:lines.append(f"| {r['label']} | {r['count']} | {n(r['volume_m3'],3)} | {n(r['mass_kg'],1)} |")
    lines += [f"| **Celkem** | | **{n(sum(r['volume_m3'] for r in data['frame']),3)}** | **{n(data['frame_mass_kg'],1)}** |",'',
        f"Součet položkového odhadu skladby a dřeva je **{n(data['estimated_total_dead_mass_kg']/1000)} t**. "
        f"Pro další tíhovou kontrolu je však zachována vyšší plošná rezerva skladby **150 kg/m² šikmé plochy**, "
        f"tedy **{n(data['adopted_layers_mass_kg']/1000)} t**, k níž se hlavní nosné dřevo přičítá jednou. "
        f"Rezerva oproti položkovému odhadu skladby činí **{n(data['layer_reserve_kg']/1000)} t**.",'',
        '## Největší celkový tíhový stav při zadaném sněhu','',
        '| Zatížení | Síla [kN] | Hmotnostní ekvivalent [t] |','|---|---:|---:|',
        f"| Skladba: 150 kg/m² po celé šikmé ploše | {n(data['adopted_layers_mass_kg']*GRAVITY/1000)} | {n(data['adopted_layers_mass_kg']/1000)} |",
        f"| Hlavní nosné dřevo včetně pozednic | {n(data['frame_mass_kg']*GRAVITY/1000)} | {n(data['frame_mass_kg']/1000)} |",
        f"| **Stálé zatížení G** | **{n(data['G_kN'])}** | **{n(data['adopted_dead_mass_kg']/1000)}** |",
        f"| Sníh: 1,50 kN/m² vodorovného půdorysu | {n(data['S_kN'])} | {n(data['S_kN']/GRAVITY)} |",
        f"| **G + S** | **{n(data['service_total_kN'])}** | **{n(data['service_equivalent_t'])}** |",'',
        'Sníh 1,50 kN/m² je dosavadní projektový předpoklad zatížení střechy na vodorovném průmětu, nikoli hodnota sněhu na zemi. '
        'Nepřevádí se znovu tvarovým součinitelem. Plný sníh na obou rovinách dává největší celkovou tíhu z dosavadních sněhových stavů; '
        'nesymetrický sníh může přesto být rozhodující pro jednotlivé prvky.', '',
        f"Pro dosavadní jednoduchou tíhovou kombinaci **1,35 G + 1,50 S** vychází "
        f"**{n(data['factored_gravity_kN'])} kN** (hmotnostní ekvivalent **{n(data['factored_equivalent_t'])} t**). "
        'Jde o zatížení zvětšené součiniteli pro posouzení únosnosti, nikoli o skutečnou hmotnost střechy.', '',
        '## Rozsah','',
        'Tento výsledek je maximem uvedených tíhových a sněhových stavů, nikoli obálkou všech klimatických kombinací. '
        'Vítr, závěje a místní nahromadění sněhu nejsou tímto výpočtem ověřeny. Ze součtu nelze dovodit únosnost krokví, spojů nebo kotvení. '
        'Komín má vlastní podporu; jeho tíha ani tíha zdiva, věnců a podlah nejsou součástí tohoto součtu. '
        'Fotovoltaika není v aktuálním návrhu započtena. Plošná rezerva se nepřevádí na další plošné zatížení navíc k již zváženým vrstvám.']
    source=ROOT/'roof_loads.md';source.write_text('\n'.join(lines)+'\n')
    markdown_to_pdf(source,OUT/'roof_loads.pdf')
    print(json.dumps({k:data[k] for k in ('G_kN','S_kN','service_total_kN','service_equivalent_t','factored_gravity_kN','factored_equivalent_t')},indent=2))
    print('Saved:',source)


if __name__=='__main__':publish(calculate())
