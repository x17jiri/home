"""Assemble proposed fire layouts from the three existing architectural SVGs.

No IFC regeneration. Regenerate the architectural plans first after geometry
changes, then run with .venv-pdf/bin/python pbr_plans.py. Markers and routes are
design annotations, not an automatic evacuation-width or fire-rating check.
"""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from drawing_title_block import load_title_block, title_block_svg
from pdf_utils import save_drawing_svg

ROOT = Path(__file__).resolve().parent
FOLDER = ROOT/'official/SO01/D.3. Požárně bezpečnostní řešení'
TITLE = 'D.3-04. Požární dispozice – půdorysy'
SVG_NS = 'http://www.w3.org/2000/svg'
IFC_NS = 'http://www.ifcopenshell.org/ns'
ET.register_namespace('', SVG_NS)
ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
ET.register_namespace('ifc', IFC_NS)

# Positions are in the same model coordinates as the architectural plans.
ROOM_POSITIONS = {
    'basement': [('S.01',1.25,7.8),('S.02',7.0,7.8),('S.03',1.55,3.8),
                 ('S.04',4.9,2.7),('S.05',7.65,2.2)],
    'ground': [('0.01',1.5,7.8),('0.02',7.0,7.8),('0.03',1.3,2.8),
               ('0.04',7.45,3.7),('0.05',4.75,.65)],
    'upper': [('1.01',2.4,7.8),('1.02',5.65,3.4),('1.03',7.25,4.0)],
}
ROUTES = {
    'basement': [[(2.22,7),(2.22,5),(2.22,3.72),(4.65,3.72),(5.27,1.05),(5.27,-.8)],
                 [(6.5,7),(7.47,6.1),(7.47,3.72),(5.27,3.72),(5.27,1.05)]],
    'ground': [[(2.7,6.7),(3.50,6.0),(3.50,4.6),(7.9,4.6),(9.8,4.6)],
               [(6.2,6.7),(5.25,6.0),(5.25,4.6)],
               [(1.6,3.4),(2.3,4.67),(3.50,4.67)],
               [(7.91,2.0),(7.91,4.6)]],
    'upper': [[(3.2,1.3),(3.2,7.0),(6.25,7.0),(6.25,4.6),(6.77,4.6),(6.77,3.45)]],
}


def plan_layers(name):
    """Keep physical geometry and stair/door linework; omit drawing tables/dims."""
    path = ROOT/f'build/house2/{name}.svg'
    document = ET.fromstring(path.read_text())
    section = next(e for e in document.iter()
                   if e.get('class','').startswith('section target-view-PLANVIEW'))
    matrix = json.loads(section.get(f'{{{IFC_NS}}}matrix3'))
    parents = {child:parent for parent in document.iter() for child in parent}
    parent = parents[section]
    keep = []
    for node in parent:
        cls = node.get('class','').split()
        if (node.tag == f'{{{SVG_NS}}}defs' or node is section
            or 'wall-insulation-backdrop' in cls or 'door-symbol-overlays' in cls
            or 'door-overhead-mask' in cls or 'door-overhead' in cls
            or 'opening-mask-source' in cls or 'chimney-flue' in cls
            or 'chimney-flue-fill' in cls or 'stair' in cls
            or 'stair-landing' in cls):
            keep.append(deepcopy(node))
    # Prefix definitions and all local references so three drawings cannot
    # accidentally use each other's products, patterns or markers.
    ids = {e.attrib['id']:name+'-'+e.attrib['id'] for node in keep
           for e in node.iter() if 'id' in e.attrib}
    text = ''.join(ET.tostring(node,encoding='unicode') for node in keep)
    for old,new in sorted(ids.items(),key=lambda item:-len(item[0])):
        text = text.replace('id="'+old+'"','id="'+new+'"')
        text = text.replace('href="#'+old+'"','href="#'+new+'"')
        text = text.replace('url(#'+old+')','url(#'+new+')')
    # The source plans have no external bitmap inputs. Reject future external
    # resources rather than silently breaking their path in the new folder.
    if re.search(r'(?:href|xlink:href)="(?!#)[^"]+"',text):
        raise ValueError(f'External resource in {path}; rebase it explicitly')
    return text,matrix[0][2],matrix[1][2],sha256(path.read_bytes()).hexdigest()


def generate():
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">',
         '<rect width="420" height="297" fill="white"/>',
         '<defs><marker id="fire-arrow" markerWidth="4" markerHeight="4" refX="3.5" refY="2" orient="auto">'
         '<path d="M0,0 L4,2 L0,4Z" fill="#007744" stroke="none"/></marker></defs>']
    def text(x,y,value,size=2.7,bold=False,anchor='start',color='#000'):
        svg.append(f'<text class="pbr-text" x="{x:g}" y="{y:g}" '
                   f'style="font-family:DejaVu Sans,sans-serif !important;font-size:{size:g}px !important;'
                   f'fill:{color} !important;stroke:none !important;font-weight:{"bold" if bold else "normal"} !important;'
                   f'text-anchor:{anchor}">{escape(value)}</text>')
    text(210,12,TITLE+'  1:100',4.2,True,'middle')
    text(210,19,'NÁVRH KE KONTROLE A AUTORIZACI · SO 01 – RD Lažánky',2.8,True,'middle')
    sources={}
    for i,(name,label) in enumerate([('basement','1.PP – SUTERÉN'),('ground','1.NP – PŘÍZEMÍ'),('upper','2.NP – PODKROVÍ')]):
        left=10+i*135; top=38
        content,tx,ty,digest=plan_layers(name);sources[name]=digest
        text(left+61,29,label,3.4,True,'middle')
        text(left+61,35,'PÚ RD · II. SPB*',3,True,'middle',color='#a00035')
        svg.append(f'<defs><clipPath id="panel-{name}"><rect x="{left}" y="{top}" width="127" height="119"/></clipPath></defs>')
        svg.append(f'<g clip-path="url(#panel-{name})"><g transform="translate({left+15-tx:g},{top+100-ty:g})">{content}</g>')
        def xy(p):return left+15+10*p[0],top+100-10*p[1]
        for route in ROUTES[name]:
            points=' '.join(f'{x:g},{y:g}' for x,y in map(xy,route))
            svg.append(f'<polyline points="{points}" class="pbr-escape" style="fill:none !important;stroke:#007744 !important;stroke-width:.7 !important;marker-end:url(#fire-arrow)"/>')
        for label,x,y in ROOM_POSITIONS[name]:
            xx,yy=xy((x,y));text(xx,yy,label,2.7,True,'middle')
        def marker(tag,point,color,shape='circle',label_at=None):
            x,y=xy(point)
            if shape=='circle':
                svg.append(f'<circle cx="{x:g}" cy="{y:g}" r="2.4" style="fill:white !important;stroke:{color} !important;stroke-width:.55 !important"/>')
                text(x,y+.9,'D',2.4,True,'middle',color)
            else:
                svg.append(f'<rect x="{x-2.6:g}" y="{y-2.6:g}" width="5.2" height="5.2" style="fill:white !important;stroke:{color} !important;stroke-width:.55 !important"/>')
                text(x,y+.9,'H' if shape=='php' else 'Q',2.5,True,'middle',color)
            dx,dy=label_at or (3.4,-3)
            text(x+dx,y+dy,tag,2.1,True,color=color)
        if name=='basement':
            marker('PHP-2',(3.20,3.00),'#b00030','php',(-9,-4))
        elif name=='ground':
            marker('PHP-1',(7.1,4.2),'#b00030','php',(4,3))
            marker('AD-1',(7.1,4.95),'#bd7800',label_at=(-6,6))
            marker('QS',(5.62,3.745),'#b00030','qs',(-6,-4))
            x,y=xy((5.15,2.5));text(x,y,'TV',2.2)
            x,y=xy((5.52,3.3975));text(x-11,y+2,'TČ',2.2)
        else:
            marker('AD-2',(7.3,4.95),'#bd7800',label_at=(-4,6))
            x,y=xy((6.77,3.2));text(x,y,'↓ do 1.NP',2.4,True,'middle',color='#007744')
            x,y=xy((4.09,5.57));text(x-10,y-4,'KAMNA',2.1,True)
        svg.append('</g>')
        text(left,164,'Stěny / stropy: min. R 30; poslední NP R 15.',2.25)
        text(left,169,'Schodiště viz PBŘ §5.6; HEB180 s ochranou R 30.',2.25)
        if name=='basement':
            text(left,174,'Schodiště, podesty a spoje: kontrola K2.',2.25,True)
        elif name=='ground':
            text(left,174,'Trvale volný průchod 900 mm; dveře 800 mm.',2.25,True)
        else:
            text(left,174,'Krov R 15; doložení střešní sestavy: K2.',2.25,True)
    text(10,187,'LEGENDA A NÁVRHOVÉ POŽADAVKY',3.3,True)
    svg.append('<path d="M10,195h14" style="stroke:#007744;stroke-width:.7;fill:none;marker-end:url(#fire-arrow)"/>')
    text(28,196,'Směr úniku; šipka nevyjadřuje šířku průchodu.',2.6)
    for letter, y, description in (
        ('H',203,'PHP-1,2: ABC 6 kg, nejméně 34A/183B; umístit mimo křídla dveří.'),
        ('D',210,'AD-1,2: autonomní hlásiče kouře ČSN EN 14604 – minimum. Propojení doporučeno.'),
        ('Q',217,'QS: hlavní vypínač rozvaděče; předřazené vypnutí v ER u ulice – viz C.3.'),
    ):
        if letter == 'D':
            svg.append(f'<circle class="pbr-legend-symbol" cx="12.6" cy="{y-.9:g}" r="2.4" '
                       'style="fill:white !important;stroke:#bd7800 !important;stroke-width:.55 !important"/>')
            text(12.6,y,letter,2.4,True,'middle','#bd7800')
        else:
            svg.append(f'<rect class="pbr-legend-symbol" x="10" y="{y-3.5:g}" width="5.2" height="5.2" '
                       'style="fill:white !important;stroke:#b00030 !important;stroke-width:.55 !important"/>')
            text(12.6,y,letter,2.5,True,'middle','#b00030')
        text(28,y,description,2.6)
    text(10,226,'* Jeden společný PÚ RD, II. SPB: 1.PP + 2 NP; požární výška h = 2,935 m.',2.5,True)
    text(10,233,'Suterén je podzemním podlažím podle výšky přilehlé zahrady v pásmu 3 m; viz D.3-01.',2.4)
    text(10,240,'Rozhraní podlaží uvnitř společného PÚ nejsou vyznačena jako hranice samostatných úseků.',2.4)
    text(10,247,'Konstrukční klasifikace, schodiště, podesty a střecha: D.3-01, kapitoly 5 a 11. Odstupy: D.3-02/03.',2.4)
    text(10,254,'Vnější požární voda: odběrní místo cca 360 m, Q = 6 l/s; současné údaje k potvrzení.',2.4)
    text(10,267,'Měřítko při tisku 100 %: 1:100. Rozměry a polohy podle stavebních půdorysů.',2.4)
    text(10,274,'Odborné dokončení a autorizace: zpracovatel PBŘ.',2.4)
    # Keep an explicit scale bar on the issued drawing.
    svg.append('<path d="M10,282h50 M10,280v4 M20,281v2 M30,281v2 M40,281v2 M50,281v2 M60,280v4" style="fill:none;stroke:black;stroke-width:.3"/>')
    text(10,289,'0',2.3);text(60,289,'5 m',2.3,anchor='middle')
    output=ROOT/'build/house2/pbr_plans.svg'
    pdf=FOLDER/f'{TITLE}.pdf'
    settings=load_title_block(output)
    if settings:
        settings={**settings,'responsible_designer':'','stage':'DSP – NÁVRH'}
        svg.append(title_block_svg(settings,filename=pdf.name,scale='1:100',paper='A3',x=330,y=228))
    svg.append('<metadata id="architectural-sources">'+escape(json.dumps(sources))+'</metadata></svg>')
    output.write_text('\n'.join(svg)+'\n')
    target=save_drawing_svg(output,pdf)
    inkscape=shutil.which('inkscape')
    if not inkscape:raise RuntimeError('Inkscape is required')
    with TemporaryDirectory(prefix='.pbr-plans-',dir=FOLDER) as temp:
        generated=Path(temp)/pdf.name
        subprocess.run([inkscape,str(target),f'--export-filename={generated}',
                        '--export-type=pdf','--export-area-page','--batch-process'],check=True)
        if not generated.is_file() or generated.stat().st_size==0:
            raise RuntimeError('No fire-plan PDF generated')
        generated.replace(pdf)
    print(pdf)


if __name__=='__main__':
    generate()
