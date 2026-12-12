"""Publish an auditable, macro-free radiation workbook from the cached study.

No envelope simulation or Blender regeneration. The workbook independently
evaluates spherical polygon edge integrals at four editable checking points.
It samples all vertical receiver azimuths at 10 degrees and bounds intermediate
angles, rather than importing view factors or final sums as opaque constants.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import re
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np

from pbr_distances import ROOT, FOLDER, CALC_TITLE, contour_polygon
from pbr_overhangs import Surface, fields_at_points, vertical_bound

TITLE = 'D.3-02. Kontrola sálání'
START, END = '[pbr-review-start]: #', '[pbr-review-end]: #'
SIDES = ('Východ', 'Vstupní strana', 'Ulice', 'Zahrada')
NAMES = (
    'Garážová vrata', 'Vstup do suterénu', 'Okno pokoje 0.03',
    'Okno koupelny 0.05', 'Uliční okno 2.NP', 'Zahradní okno 0.01',
    'Zahradní okno 0.02', 'Zahradní okno 2.NP – 2', 'Zahradní okno 2.NP – 1',
    'Vstupní dveře 1.NP',
    'Východní okapové čelo', 'Západní okapové čelo',
    'Uliční štít – východ', 'Uliční štít – západ',
    'Zahradní štít – východ', 'Zahradní štít – západ',
    'Východní okap – spodní plocha',
    'Uliční přesah V – spodní plocha 1', 'Uliční přesah V – spodní plocha 2',
    'Zahradní přesah V – spodní plocha 1', 'Zahradní přesah V – spodní plocha 2',
    'Západní okap – spodní plocha',
    'Uliční přesah Z – spodní plocha 1', 'Uliční přesah Z – spodní plocha 2',
    'Zahradní přesah Z – spodní plocha 1', 'Zahradní přesah Z – spodní plocha 2',
)


def identifier(i):
    return f'O{i+1}' if i < 10 else f'P{i-9}'


def f(value, decimals=2):
    return f'{value:.{decimals}f}'.replace('.', ',')


def load_study():
    result = json.loads((ROOT/'build/house2/pbr_overhangs.json').read_text())
    for name, digest in result['source_hashes'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Stale overhang study: {name}; regenerate the study first')
    sources = [Surface(**{k:row[k] for k in ('name','group','vertices','normal','emission_kw_m2')})
               for row in result['sources']]
    if len(sources) != len(NAMES):
        raise ValueError('Source inventory changed; update the review labels')
    return result, sources


def checking_points(result, sources):
    """Use published rounded facade reaches, with tangential extremal locations.

    Search only four receiver columns, not a new whole-site raster. Heights are
    determined with the same verified height search as the issued study.
    """
    with np.load(ROOT/'build/house2/pbr_overhangs.npz') as raster:
        polygon = contour_polygon(raster['x'],raster['y'],raster['combined'],
                                  result['critical_flux_kw_m2'])
    vertices = np.asarray(polygon.exterior.coords)
    g = result['geometry']
    facade = g['facade_thickness']
    west = g['roof_bounds'][2]+g['roof_bounds'][0]+facade
    garden = g['roof_bounds'][3]+g['roof_bounds'][1]+facade
    ds = result['cases']['combined']['distances_from_facades_m']
    distances = [math.ceil((ds[key]-1e-10)*20)/20 for key in ('east','west','street','garden')]
    bounds = [-facade-distances[0],west+distances[1],
              -facade-distances[2],garden+distances[3]]
    points = []
    for i,(axis,sign) in enumerate(((0,-1),(0,1),(1,-1),(1,1))):
        p = vertices[np.argmax(sign*vertices[:,axis])].copy()
        p[axis] = bounds[i]
        points.append(p)
    values,heights = fields_at_points(sources,np.array(points)[:,0],np.array(points)[:,1],.05)
    return [dict(id=f'K{i+1}',side=SIDES[i],x=float(p[0]),y=float(p[1]),
                 z=float(heights['combined'][i]),distance=distances[i],
                 production_flux=float(values['combined'][i])) for i,p in enumerate(points)]


def edge_moment(a, b):
    """Scalar counterpart for cached workbook values; formulas remain visible."""
    c = np.cross(a,b)
    length = float(np.linalg.norm(c))
    dot = float(np.dot(a,b))
    weight = -math.atan2(length,dot)/(2*math.pi*length) if length > 1e-14 else 0.
    return (*map(float,c),length,dot,weight,float(c[0]*weight),float(c[1]*weight))


def clip_edges(vertices, receiver, azimuth):
    """One convex source clipped against the receiver's front half-space."""
    nx,ny = math.cos(azimuth),math.sin(azimuth)
    rel = np.array(vertices)-receiver
    rows,entry,exit = [],np.zeros(3),np.zeros(3)
    for a,b in zip(rel,np.roll(rel,-1,axis=0)):
        ta,tb = float(nx*a[0]+ny*a[1]),float(nx*b[0]+ny*b[1])
        crossing = (ta >= 0) != (tb >= 0)
        t = ta/(ta-tb) if crossing else 0.
        p = a+t*(b-a)
        first,last = a if ta >= 0 else p,b if tb >= 0 else p
        entering,leaving = ta < 0 <= tb,tb < 0 <= ta
        if entering: entry = p
        if leaving: exit = p
        rows.append((ta,tb,t,p,first,last,int(entering),int(leaving)))
    rows.append((0.,0.,0.,np.zeros(3),exit,entry,0,0))
    return rows


def sampled_factor(s, receiver):
    front = np.dot(s.normal,np.array(receiver)-s.vertices[0]) > 1e-8
    if not front: return 0.
    best = 0.
    for angle in range(0,360,10):
        theta = math.radians(angle)
        moments = [edge_moment(row[4],row[5]) for row in clip_edges(s.vertices,receiver,theta)]
        vx,vy = sum(m[-2] for m in moments),sum(m[-1] for m in moments)
        best = max(best,math.cos(theta)*vx+math.sin(theta)*vy)
    return min(1.,best/math.cos(math.radians(5)))


def col(index):
    value = ''
    while index:
        index,r = divmod(index-1,26)
        value = chr(65+r)+value
    return value


class Sheet:
    def __init__(self,name,headers=()):
        self.name,self.rows = name,defaultdict(dict)
        self.widths = {}
        self.freeze = 1
        if headers:
            for c,h in enumerate(headers,1): self.put(1,c,h,style=1)

    def put(self,row,column,value=None,*,formula=None,style=0):
        self.rows[row][column] = (value,formula,style)
        return f'{col(column)}{row}'

    def xml(self):
        out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
               '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
               f'<sheetViews><sheetView workbookViewId="0"><pane ySplit="{self.freeze}" '
               f'topLeftCell="A{self.freeze+1}" activePane="bottomLeft" state="frozen"/>'
               '</sheetView></sheetViews><cols>']
        for c,width in self.widths.items():
            out.append(f'<col min="{c}" max="{c}" width="{width}" customWidth="1"/>')
        out.append('</cols><sheetData>')
        for r,cells in sorted(self.rows.items()):
            out.append(f'<row r="{r}">')
            for c,(v,formula,style) in sorted(cells.items()):
                address = f'{col(c)}{r}'
                if formula:
                    # Supplying numeric formula caches keeps the workbook usable
                    # in viewers; Excel/Calc also recalculates on opening.
                    out.append(f'<c r="{address}" s="{style}"><f>{escape(formula.lstrip("="))}</f>'
                               f'<v>{float(v or 0):.16g}</v></c>')
                elif isinstance(v,(int,float,np.number)):
                    out.append(f'<c r="{address}" s="{style}"><v>{float(v):.16g}</v></c>')
                else:
                    out.append(f'<c r="{address}" s="{style}" t="inlineStr"><is><t xml:space="preserve">'
                               f'{escape(str(v or ""))}</t></is></c>')
            out.append('</row>')
        out.append('</sheetData><pageMargins left="0.3" right="0.3" top="0.4" bottom="0.4" '
                'header="0.2" footer="0.2"/></worksheet>')
        return ''.join(out)


def save_xlsx(sheets,path):
    """Small OOXML writer: formulas, numerical caches, no macros/dependencies."""
    namespace = 'http://schemas.openxmlformats.org/package/2006/relationships'
    with ZipFile(path,'w',ZIP_DEFLATED,compresslevel=6) as archive:
        types = ('<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                 '<Default Extension="xml" ContentType="application/xml"/>'
                 '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                 '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>')
        for i in range(len(sheets)):
            types += f'<Override PartName="/xl/worksheets/sheet{i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        archive.writestr('[Content_Types].xml',types+'</Types>')
        archive.writestr('_rels/.rels',f'<Relationships xmlns="{namespace}"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        names = ''.join(f'<sheet name="{escape(s.name)}" sheetId="{i+1}" r:id="rId{i+1}"/>' for i,s in enumerate(sheets))
        archive.writestr('xl/workbook.xml','<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                        f'<sheets>{names}</sheets><calcPr calcId="0" calcMode="auto" calcOnSave="1" fullCalcOnLoad="1" forceFullCalc="1"/></workbook>')
        rels = ''.join(f'<Relationship Id="rId{i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i+1}.xml"/>' for i in range(len(sheets)))
        rels += f'<Relationship Id="rId{len(sheets)+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        archive.writestr('xl/_rels/workbook.xml.rels',f'<Relationships xmlns="{namespace}">{rels}</Relationships>')
        archive.writestr('xl/styles.xml','''<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<numFmts count="2"><numFmt numFmtId="164" formatCode="0.000000"/><numFmt numFmtId="165" formatCode="0.00E+00"/></numFmts>
<fonts count="3"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font><font><color rgb="FF1565C0"/><sz val="11"/><name val="Calibri"/></font></fonts>
<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFE8EEF3"/><bgColor indexed="64"/></patternFill></fill></fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="6"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0"/><xf numFmtId="164" fontId="2" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf><xf numFmtId="165" fontId="2" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>''')
        for i,s in enumerate(sheets): archive.writestr(f'xl/worksheets/sheet{i+1}.xml',s.xml())


def verify_workbook(path,expected):
    """Check externally recalculated OOXML caches against reference sums.

    Pass a workbook saved by Excel/LibreOffice, not merely the generated file,
    to verify the spreadsheet engine's independent evaluation of all formulas.
    """
    ns = {'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with ZipFile(path) as archive:
        sheets = {}
        errors,formula_count = [],0
        for name in archive.namelist():
            if not (name.startswith('xl/worksheets/') and name.endswith('.xml')):
                continue
            tree = ET.fromstring(archive.read(name))
            cells = {c.attrib['r']:c for c in tree.findall('.//s:c',ns)}
            for address,c in cells.items():
                formula_count += c.find('s:f',ns) is not None
                if c.get('t') == 'e': errors.append((name,address,c.findtext('s:v',namespaces=ns)))
            sheets[name] = cells
        if errors: raise ValueError(f'Spreadsheet formula errors: {errors[:10]}')
        def number(sheet,address):
            return float(sheets[f'xl/worksheets/sheet{sheet}.xml'][address].findtext('s:v',namespaces=ns))
        differences = []
        for i,p in enumerate(expected):
            differences.append(abs(number(3,f'H{i+2}')-p['spreadsheet_flux']))
            for j,q in enumerate(p['contributions']):
                differences.append(abs(number(4,f'G{2+i*len(p["contributions"])+j}')-q))
        if max(differences) > 1e-8:
            raise ValueError(f'Spreadsheet sum mismatch: {max(differences)}')
    return dict(formulas=formula_count,max_difference=max(differences),errors=0)


def make_workbook(result,sources,points,path):
    guide = Sheet('Navod',('Kontrola sálání – RD Lažánky','Pokyny'))
    instructions = [
        ('Účel','Ověření příspěvků 26 zdrojů ve čtyřech zadaných bodech; nejde o automatickou tvorbu celé obálky.'),
        ('Začátek','Vstupy: požární zatížení, emisivita a tok přesahů. Body: modré X, Y, Z lze měnit.'),
        ('Souřadnice','Metry; X od východu k západu, Y od ulice k zahradě. Z=0 je hrubá podlaha 1.NP; hotová je +0,220 m.'),
        ('Označení','O1–O10 jsou otvory, P1–P16 čela a spodní plochy přesahů; stejné značky má příloha D.3-02.'),
        ('101,87 kW/m²','Výpočet pro p=40, referenční t=40 min a ε=1. U přesahů jde o převzatý návrhový tok, nikoli tabulkovou vlastnost dřeva.'),
        ('Body','Z obsahuje maximum původního výškového průzkumu v daném XY. Po změně polohy je nutné znovu hledat rozhodující výšku.'),
        ('Vzorce','Příjem každého zdroje je maximalizován ve 36 azimutech a dělen cos(5°). Součet samostatných maxim je horní odhad jediné svislé plochy.'),
        ('Příspěvky','Výsledky nejsou vložené polohové faktory. Pocházejí ze vzorců listů Relativni, Klip a Uhly; referenční hodnoty jsou jen pro porovnání.'),
        ('Podrobný postup','Klip ořízne každý polygon před přijímací rovinu; zahrnuje i uzavírací hranu od výstupu ke vstupu.'),
        ('Hledání vzdálenosti','V Excelu/Calcu lze hledat řešení H=I na listu Body změnou X nebo Y; předtím a potom ověřit rozhodující Z.'),
        ('Rozsah změn','Změna listů přepočítá zadané body; původní obálka, katastrální kontrola a reference se tím neaktualizují.'),
        ('Předpoklady','Rovinné konvexní jednostranné zdroje se správným pořadím vrcholů a normálou; bez stínění a bez geometrie plamenů.'),
        ('Otevření','Bez maker, bez externích odkazů; všechna data i vzorce jsou v tomto souboru. Modré buňky jsou vstupy.'),
        ('Zaokrouhlení','Součty z nekrácených hodnot; teplota používá historickou konvenci +273 a σ=5,67E-11 kW/(m² K⁴).'),
    ]
    for r,row in enumerate(instructions,2):
        for c,v in enumerate(row,1): guide.put(r,c,v,style=4 if c == 2 else 0)
    guide.widths = {1:25,2:145}
    inputs = Sheet('Vstupy',('Veličina','Hodnota','Jednotka / původ'))
    p = result['selected_fire_load_kg_m2']
    temperature = 20+345*math.log10(8*p+1)
    flux = result['edge_flux_kw_m2']
    inputs_data = [
        ('Požární zatížení',p,'kg/m²'),
        ('Referenční doba',p,'min; přijatá výpočtová náhrada pro odstupy'),
        ('Emisivita',1.,'bezrozměrná'),
        ('Stefanova konstanta',5.67e-11,'kW/(m² K⁴)'),
        ('Teplota',temperature,'°C'),
        ('Tok otvorů',flux,'kW/m²; vypočtený, nikoli měřený'),
        ('Tok přesahů',flux,'kW/m²; převzatý návrhový předpoklad; lze zadat např. 150'),
        ('Mezní přijímaný tok',result['critical_flux_kw_m2'],'kW/m²'),
        ('Horní mez úhlového kroku',1/math.cos(math.radians(5)),'bezrozměrná; 36 azimutů po 10°'),
    ]
    for r,(label,value,unit) in enumerate(inputs_data,2):
        inputs.put(r,1,label); inputs.put(r,2,value,style=2); inputs.put(r,3,unit)
    for r,formula in {3:'B2',6:'20+345*LOG10(8*B3+1)',7:'B4*B5*(B6+273)^4',
                      8:'B7',10:'1/COS(PI()/36)'}.items():
        inputs.put(r,2,inputs_data[r-2][1],formula=formula,style=3 if r != 8 else 2)
    inputs.put(5,2,5.67e-11,style=5)
    inputs.widths = {1:34,2:22,3:70}
    src = Sheet('Zdroje',('ID','Popis','Skupina','nx','ny','nz','S [m²]','I [kW/m²]','Počet vrcholů'))
    verts = Sheet('Vrcholy',('Zdroj','Vrchol','X [m]','Y [m]','Z [m]'))
    edges = Sheet('Hrany',('Zdroj','Hrana','Ax','Ay','Az','Bx','By','Bz','Cx','Cy','Cz'))
    bodies = Sheet('Body',('Bod','Směr','X [m]','Y [m]','Z [m]','Otvory [kW/m²]',
                           'Přesahy [kW/m²]','Součet [kW/m²]','Mez [kW/m²]',
                           'Rezerva [kW/m²]','Reference [kW/m²]','Rozdíl vůči ref. [%]'))
    contributions = Sheet('Prispevky',('Bod','Zdroj','Skupina','max F vzorků','F horní mez',
                                     'I [kW/m²]','q [kW/m²]','F reference'))
    relative = Sheet('Relativni',('Bod','Zdroj','Hrana','Ax-Px','Ay-Py','Az-Pz','Bx-Px','By-Py','Bz-Pz'))
    angles = Sheet('Uhly',('Bod','Zdroj','Azimut [°]','cos','sin','Mx','My','Před zdrojem','F'))
    clips = Sheet('Klip',('Bod','Zdroj','Azimut [°]','cos','sin','tA','tB','t',
                         'Ix','Iy','Iz','Ax','Ay','Az','Bx','By','Bz',
                         'Cx','Cy','Cz','|C|','A·B','w','Mx','My','Vstup','Výstup'))
    ranges = []
    vr,er = 2,2
    for i,s in enumerate(sources):
        start = vr
        for j,v in enumerate(s.vertices):
            verts.put(vr,1,identifier(i)); verts.put(vr,2,j+1)
            for k,value in enumerate(v,3): verts.put(vr,k,value,style=2)
            vr += 1
        e0 = er
        for j,a in enumerate(s.vertices):
            b = s.vertices[(j+1)%len(s.vertices)]
            edges.put(er,1,identifier(i)); edges.put(er,2,j+1)
            for k in range(3):
                edges.put(er,3+k,a[k],formula=f'Vrcholy!{col(k+3)}{start+j}',style=3)
                edges.put(er,6+k,b[k],formula=f'Vrcholy!{col(k+3)}{start+(j+1)%len(s.vertices)}',style=3)
            for k,formula in enumerate((f'D{er}*H{er}-E{er}*G{er}',
                                        f'E{er}*F{er}-C{er}*H{er}',
                                        f'C{er}*G{er}-D{er}*F{er}'),9):
                edges.put(er,k,float(np.cross(a,b)[k-9]),formula=formula,style=3)
            er += 1
        ranges.append((start,e0,er-1))
        for c,value in enumerate((identifier(i),NAMES[i],'Otvory' if i < 10 else 'Přesahy',
                                  *s.normal,s.area,s.emission_kw_m2,len(s.vertices)),1):
            src.put(i+2,c,value,style=2 if c in (4,5,6) else 0)
        src.put(i+2,7,s.area,formula='SQRT('+ '+'.join(f'SUM(Hrany!{k}{e0}:{k}{er-1})^2' for k in ('I','J','K'))+')/2',style=3)
        src.put(i+2,8,s.emission_kw_m2,formula=f'Vstupy!$B${7 if i < 10 else 8}',style=3)
    rr,ar,cr,pr = 2,2,2,2
    expected = []
    for pi,point in enumerate(points):
        receiver = np.array([point[k] for k in ('x','y','z')])
        bodyrow = pi+2
        values = []
        for si,s in enumerate(sources):
            source_row = si+2
            _,e0,e1 = ranges[si]
            rel_start = rr
            for j in range(e1-e0+1):
                for c,value in enumerate((point['id'],identifier(si),j+1),1): relative.put(rr,c,value)
                a = np.array(s.vertices[j])-receiver
                b = np.array(s.vertices[(j+1)%len(s.vertices)])-receiver
                for k in range(3):
                    for c,value,ec in ((4+k,a[k],3+k),(7+k,b[k],6+k)):
                        relative.put(rr,c,value,formula=f'Hrany!{col(ec)}{e0+j}-Body!{col(3+k)}{bodyrow}',style=3)
                rr += 1
            angle_start = ar
            factor_values = []
            for angle in range(0,360,10):
                theta = math.radians(angle)
                nx,ny = math.cos(theta),math.sin(theta)
                clip_start = cr
                numeric_rows = clip_edges(s.vertices,receiver,theta)
                moments = []
                for j,data in enumerate(numeric_rows):
                    ta,tb,t,p,first,last,entering,leaving = data
                    for c,value in enumerate((point['id'],identifier(si),angle),1): clips.put(cr,c,value)
                    clips.put(cr,4,nx,formula=f'Uhly!D{ar}',style=3)
                    clips.put(cr,5,ny,formula=f'Uhly!E{ar}',style=3)
                    for c,value in ((6,ta),(7,tb),(8,t)):
                        clips.put(cr,c,value,style=3)
                    if j < len(s.vertices):
                        r = rel_start+j
                        clips.put(cr,6,ta,formula=f'D{cr}*Relativni!D{r}+E{cr}*Relativni!E{r}',style=3)
                        clips.put(cr,7,tb,formula=f'D{cr}*Relativni!G{r}+E{cr}*Relativni!H{r}',style=3)
                        clips.put(cr,8,t,formula=f'IF((F{cr}>=0)<>(G{cr}>=0),F{cr}/(F{cr}-G{cr}),0)',style=3)
                        for k in range(3):
                            acol,bcol = col(4+k),col(7+k)
                            clips.put(cr,9+k,p[k],formula=f'Relativni!{acol}{r}+H{cr}*(Relativni!{bcol}{r}-Relativni!{acol}{r})',style=3)
                            clips.put(cr,12+k,first[k],formula=f'IF(F{cr}>=0,Relativni!{acol}{r},{col(9+k)}{cr})',style=3)
                            clips.put(cr,15+k,last[k],formula=f'IF(G{cr}>=0,Relativni!{bcol}{r},{col(9+k)}{cr})',style=3)
                        clips.put(cr,26,entering,formula=f'IF(AND(F{cr}<0,G{cr}>=0),1,0)')
                        clips.put(cr,27,leaving,formula=f'IF(AND(F{cr}>=0,G{cr}<0),1,0)')
                    else:
                        for k in range(3):
                            for c,flag,vec in ((12+k,'AA',first),(15+k,'Z',last)):
                                clips.put(cr,c,vec[k],formula=f'SUMPRODUCT({col(9+k)}{clip_start}:{col(9+k)}{cr-1},{flag}{clip_start}:{flag}{cr-1})',style=3)
                    moment = edge_moment(first,last)
                    formulas = (f'M{cr}*Q{cr}-N{cr}*P{cr}',f'N{cr}*O{cr}-L{cr}*Q{cr}',
                                f'L{cr}*P{cr}-M{cr}*O{cr}',f'SQRT(R{cr}^2+S{cr}^2+T{cr}^2)',
                                f'L{cr}*O{cr}+M{cr}*P{cr}+N{cr}*Q{cr}',
                                f'IF(U{cr}>1E-14,-ATAN2(V{cr},U{cr})/(2*PI()*U{cr}),0)',
                                f'R{cr}*W{cr}',f'S{cr}*W{cr}')
                    for c,(value,formula) in enumerate(zip(moment,formulas),18):
                        clips.put(cr,c,value,formula=formula,style=3)
                    moments.append(moment)
                    cr += 1
                vx,vy = sum(m[-2] for m in moments),sum(m[-1] for m in moments)
                front = int(np.dot(s.normal,receiver-s.vertices[0]) > 1e-8)
                factor = max(0.,nx*vx+ny*vy) if front else 0.
                factor_values.append(factor)
                for c,value in enumerate((point['id'],identifier(si),angle,nx,ny,vx,vy,front,factor),1):
                    angles.put(ar,c,value,style=3 if c >= 4 else 0)
                for c,formula in {4:f'COS(C{ar}*PI()/180)',5:f'SIN(C{ar}*PI()/180)',
                                  6:f'SUM(Klip!X{clip_start}:X{cr-1})',
                                  7:f'SUM(Klip!Y{clip_start}:Y{cr-1})',
                                  8:'IF('+ '+'.join(f'Zdroje!{col(4+k)}{source_row}*(Body!{col(3+k)}{bodyrow}-Vrcholy!{col(3+k)}{ranges[si][0]})' for k in range(3))+'>1E-8,1,0)',
                                  9:f'IF(H{ar}=1,MAX(0,D{ar}*F{ar}+E{ar}*G{ar}),0)'}.items():
                    angles.put(ar,c,angles.rows[ar][c][0],formula=formula,style=3)
                ar += 1
            upper = min(1.,max(factor_values)/math.cos(math.radians(5)))
            reference = float(vertical_bound(s,np.array([point['x']]),np.array([point['y']]),point['z'])[0])
            for c,value in enumerate((point['id'],identifier(si),'Otvory' if si < 10 else 'Přesahy',
                                      max(factor_values),upper,s.emission_kw_m2,upper*s.emission_kw_m2,reference),1):
                contributions.put(pr,c,value,style=3 if c >= 4 else 0)
            for c,formula in {4:f'MAX(Uhly!I{angle_start}:I{ar-1})',
                              5:f'MIN(1,D{pr}*Vstupy!$B$10)',6:f'Zdroje!H{source_row}',
                              7:f'E{pr}*F{pr}'}.items():
                contributions.put(pr,c,contributions.rows[pr][c][0],formula=formula,style=3)
            values.append(upper*s.emission_kw_m2)
            pr += 1
        w,e = sum(values[:10]),sum(values[10:])
        total = w+e
        expected.append(dict(**point,spreadsheet_flux=total,contributions=values))
        for c,value in enumerate((point['id'],point['side'],point['x'],point['y'],point['z'],
                                  w,e,total,result['critical_flux_kw_m2'],result['critical_flux_kw_m2']-total,
                                  point['production_flux'],100*(total/point['production_flux']-1)),1):
            bodies.put(bodyrow,c,value,style=2 if c in (3,4,5) else 3 if c >= 6 else 0)
        begin = 2+pi*len(sources)
        for c,formula in {6:f'SUM(Prispevky!G{begin}:G{begin+9})',
                          7:f'SUM(Prispevky!G{begin+10}:G{begin+len(sources)-1})',
                          8:f'F{bodyrow}+G{bodyrow}',9:'Vstupy!$B$9',
                          10:f'I{bodyrow}-H{bodyrow}',12:f'100*(H{bodyrow}/K{bodyrow}-1)'}.items():
            bodies.put(bodyrow,c,bodies.rows[bodyrow][c][0],formula=formula,style=3)
    for sheet in (src,verts,edges,bodies,contributions,relative,angles,clips):
        sheet.widths = {c:16 for c in range(1,len(sheet.rows[1])+1)}
    src.widths.update({1:8,2:48,3:15})
    bodies.widths.update({1:8,2:22})
    save_xlsx([guide,inputs,bodies,contributions,src,verts,edges,relative,angles,clips],path)
    return expected


def diagrams(result,sources,points,folder):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon,Rectangle
    from matplotlib import patheffects
    def label(ax,x,y,text,**kwargs):
        return ax.text(x,y,text,ha='center',va='center',fontsize=8,fontweight='bold',
                       path_effects=[patheffects.withStroke(linewidth=2.5,foreground='white')],**kwargs)
    colors = ['#fae2cf','#dfb9bc','#d5d8ab','#cfe4cc','#ccdfe9','#d6d3ee']
    fig,ax = plt.subplots(figsize=(7.1,7.3),layout='constrained')
    f0 = result['geometry']['facade_thickness']
    x0,y0,x1,y1 = result['geometry']['roof_bounds']
    w,d = x0+x1,y0+y1
    ax.add_patch(Rectangle((-f0,-f0),w+2*f0,d+2*f0,facecolor='#f4f4f4',edgecolor='black',lw=1.3))
    for i,s in enumerate(sources[10:],10):
        v = np.array(s.vertices)
        if 'underside' in s.name:
            ax.add_patch(Polygon(v[:,:2],facecolor=colors[(i-10)%len(colors)],edgecolor='#777',lw=.7))
            c = v.mean(axis=0)
            # Narrow gable strips: leader labels make the two partitions readable.
            if i not in (16,21):
                shift = -(.65 if i%2 else 1.0) if c[1] < d/2 else (.65 if i%2 else 1.0)
                ax.annotate(identifier(i),xy=c[:2],xytext=(c[0],c[1]+shift),ha='center',va='center',fontsize=8,
                            bbox=dict(fc='white',ec='none',pad=.3),arrowprops=dict(arrowstyle='-',lw=.6))
            else: label(ax,c[0],c[1],identifier(i),rotation=90)
        else:
            ax.plot(v[:,0],v[:,1],color='#b44b47',lw=2)
            c = v.mean(axis=0)
            dx = -.8 if i == 10 else .8 if i == 11 else 0
            dy = -.3 if 12 <= i <= 13 else .3 if i >= 14 else 0
            label(ax,c[0]+dx,c[1]+dy,identifier(i),color='#963a37')
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,edgecolor='#b44b47',lw=.7))
    label(ax,w/2,d/2,'Půdorys domu – hotový líc fasád')
    ax.set(xlim=(x0-1.6,x1+1.6),ylim=(y0-1.8,y1+1.8),xlabel='X [m] – východ → západ',ylabel='Y [m] – ulice → zahrada',
           title='P1–P16: čela a náhradní spodní plochy přesahů\nOkap 390 mm; štít 165 mm za hotovým lícem fasády')
    ax.set_aspect('equal'); ax.grid(alpha=.15)
    plan = folder/f'{TITLE} – zdroje půdorys.svg'
    fig.savefig(plan); fig.savefig(plan.with_suffix('.png'),dpi=180); plt.close(fig)
    fig,axes = plt.subplots(2,2,figsize=(7.1,7.4),layout='constrained')
    for ax,(caption,axis,sign) in zip(axes.flat,(('Uliční fasáda',1,-1),('Zahradní fasáda',1,1),
                                               ('Východní fasáda',0,-1),('Vstupní fasáda',0,1))):
        for i,s in enumerate(sources):
            if abs(s.normal[axis]-sign) > 1e-8 or abs(s.normal[2]) > 1e-8: continue
            v = np.array(s.vertices)[:,[1-axis,2]]
            ax.add_patch(Polygon(v,facecolor='#d9e8f5' if i < 10 else '#f1cbc7',edgecolor='#333',lw=.8))
            c = v.mean(axis=0)
            label(ax,c[0],c[1],identifier(i),color='#245b8a' if i < 10 else '#963a37')
        ax.set(xlim=(-1,10),ylim=(-2.8,8.5),xlabel='Y [m]' if axis == 0 else 'X [m]',ylabel='Z [m]',title=caption)
        ax.axhline(.22,color='#777',lw=.6,ls='--'); ax.grid(alpha=.15); ax.set_aspect('equal')
    elevation = folder/f'{TITLE} – zdroje fasády.svg'
    fig.savefig(elevation); fig.savefig(elevation.with_suffix('.png'),dpi=180); plt.close(fig)
    return plan.name,elevation.name


def publish_appendix(result,sources,points,expected,figures):
    source = FOLDER/'src'/f'{CALC_TITLE}.md'
    text = source.read_text()
    text = text.replace(
        'Výpočet určuje předběžnou půdorysnou obálku tepelného sálání z aktuálních oken, dveří a garážových vrat.',
        'Výpočet určuje předběžnou půdorysnou obálku tepelného sálání z oken, dveří, '
        'garážových vrat a dřevěných přesahů. Kapitoly 3–5 obsahují kontrolu samotných '
        'otvorů; společnou návrhovou obálku obsahuje kapitola 7 a reprodukci výpočtu kapitola 8.')
    text = text.replace('| Numerický přídavek k obálce | 0,10 m směrem ven |',
        '| Numerický přídavek k obálce | 0,10 m u kontroly otvorů; 0,20 m u společné obálky s přesahy |')
    temperature = 20+345*math.log10(8*result['selected_fire_load_kg_m2']+1)
    lines = [START,'','## 8. Kontrolní příloha – vstupy a reprodukce výpočtu','',
        'Příloha identifikuje všechny sálavé plochy a umožňuje kontrolu jednotlivých '
        'příspěvků v tabulkovém procesoru. O1–O10 odpovídají otvorům v kapitole 3; '
        'P1–P16 jsou čela a náhradní spodní plochy přesahů. Střešní plášť jako celek se nepřidává.','',
        '### 8.1 Původ návrhového toku 101,87 kW/m²','',
        'Hodnota není tabulkovou vlastností dřeva. Je vypočtena z přijatého požárního '
        'zatížení 40 kg/m² s referenční dobou t = 40 min, normovou teplotní křivkou '
        'a Stefanovým–Boltzmannovým zákonem. Referenční doba je výpočtová náhrada '
        'pro odstupy, nikoli předpověď skutečné délky požáru.','',
        '```text',
        f'T = 20 + 345 log10(8 × 40 + 1) = {f(temperature)} °C',
        'I₀ = ε σ (T + 273)⁴',
        'ε = 1; σ = 5,67 × 10⁻¹¹ kW/(m²·K⁴)',
        f'I₀ = {f(result["edge_flux_kw_m2"],5)} kW/m² ≈ 101,87 kW/m²','```','',
        'U otvorů jde o návrhové sálání požáru. U čel a spodních ploch přesahů se '
        'tato intenzita přebírá jako plný návrhový tok bez snížení za skutečný podíl '
        'dřeva, mezery a stínění; nejde o doloženou emisní vlastnost konkrétních prken. '
        'Doplňková varianta 150 kW/m² mění pouze přesahy.','',
        'Metodické odkazy: ČSN EN 1991-1-2, normová teplotní křivka a příloha G; '
        'ČSN 73 0802, stanovení odstupových vzdáleností; ČKAIT TP 1.7, kapitola 13.','',
        '### 8.2 Identifikace a geometrie zdrojů','',
        'Souřadnice jsou v metrech. X roste od východu k západu, Y od ulice k zahradě. '
        'Z = 0 odpovídá hrubé podlaze 1.NP, hotová podlaha je Z = +0,220 m. '
        'Rozměry a vrcholy jsou převzaty ze stejného modelu jako výpočet kapitoly 7.','',
        f'![Půdorysná identifikace přesahů](<{figures[0]}>)','',
        f'![Identifikace otvorů a okrajových profilů](<{figures[1]}>)','',
        '| ID | Plocha / umístění | S [m²] | I₀ [kW/m²] |', '|---|---|---:|---:|']
    for i,s in enumerate(sources):
        lines.append(f'| {identifier(i)} | {NAMES[i]} | {f(s.area,3)} | {f(s.emission_kw_m2)} |')
    lines += ['','Následující souřadnice jsou přesné rozsahy polygonů, nikoli náhrada '
              'jejich skutečného tvaru obdélníkem. Seřazené vrcholy a normály obsahuje '
              'editovatelný kontrolní sešit. Normála určuje vyzařující stranu.','',
              '| ID | X min…max [m] | Y min…max [m] | Z min…max [m] |','|---|---:|---:|---:|']
    for i,s in enumerate(sources):
        v = np.array(s.vertices)
        lines.append('| '+identifier(i)+' | '+' | '.join(f'{f(v[:,j].min(),3)}…{f(v[:,j].max(),3)}' for j in range(3))+' |')
    lines += ['','### 8.3 Kontrolní body a dílčí příspěvky','',
        'K1–K4 leží v zaokrouhlených návrhových odstupech od hotových fasád. '
        'Příčná poloha odpovídá extrému původní obálky; v každém z těchto čtyř XY '
        'byla znovu prohledána výška příjmu. Nejde o čtyři body postačující k '
        'nahrazení prostorového průzkumu celé hranice; slouží k reprodukci výpočtu '
        'a ověření rezervy zakreslených odstupů.','',
        '| Bod | Směr | d [m] | X [m] | Y [m] | Z [m] |','|---|---|---:|---:|---:|---:|']
    for p in points:
        lines.append(f'| {p["id"]} | {p["side"]} | {f(p["distance"])} | {f(p["x"],3)} | {f(p["y"],3)} | {f(p["z"],5)} |')
    lines += ['','Příspěvek zdroje je qᵢ = Iᵢ Fᵢ. Výpočet sešitu pro každý zdroj '
        'provede přesný ořez polygonu před svislou přijímací rovinu a vyhodnotí '
        '36 azimutů po 10°. Nejvyšší příjem dělí cos 5°; tím ohraničí i mezilehlá '
        'natočení. Faktor je nejvýše 1. Samostatná maxima jednotlivých zdrojů se '
        'sčítají, takže jde o horní odhad příjmu jedinou svislou plochou.','',
        'Sešit používá úhlovou horní mez u všech ploch. Hlavní výpočet ji potřebuje '
        'jen tam, kde nestačí přímá výslednice. Proto může kontrolní součet vyjít '
        'až o 0,382 % vyšší; srovnávací reference není vstupem do výpočtu.','',
        'Pro kontrolu vzorců se po ořezu vezmou po sobě jdoucí vrcholy a, b '
        'vztažené k přijímači. Příspěvek orientované hrany do vektoru M je:', '',
        '```text',
        'c = a × b;  α = atan2(|c|, a · b)',
        'M = − Σ [c α / (2 π |c|)]',
        'F(θ) = max[0; Mx cos θ + My sin θ]',
        'Fhorní = min[1; max F(0°, 10°, …, 350°) / cos 5°]',
        'q = Σ Iᵢ Fhorní,ᵢ',
        '```','',
        'Degenerované hrany s nulovým vektorovým součinem přispívají nulou. '
        'Přijímač za vyzařující rovinou dostává od daného zdroje nulový příspěvek. '
        'Používá se pouze vodorovná složka M, protože přijímací rovina je svislá. '
        'Polygon se ořezává pro každý azimut samostatně a uzavírá hranou '
        'od výstupního k vstupnímu průsečíku.','',
        '| Zdroj | K1 [kW/m²] | K2 [kW/m²] | K3 [kW/m²] | K4 [kW/m²] |','|---|---:|---:|---:|---:|']
    for i,s in enumerate(sources):
        lines.append('| '+identifier(i)+' | '+' | '.join(f(e['contributions'][i],4) for e in expected)+' |')
    lines += ['| **Součet** | '+' | '.join('**'+f(e['spreadsheet_flux'],4)+'**' for e in expected)+' |',
              '| Mez | 18,5 | 18,5 | 18,5 | 18,5 |',
              '| Rezerva | '+' | '.join(f(18.5-e['spreadsheet_flux'],4) for e in expected)+' |','',
        'V uvedených kontrolních bodech je přijímaný tok nižší než 18,5 kW/m². '
        'Závěr o celé obálce a pozemcích vychází z prostorového výpočtu kapitoly 7, '
        'nikoli jen z těchto čtyř součtů.','',
        '### 8.4 Postup kontroly v tabulkovém procesoru','',
        '1. Porovnat označené plochy a souřadnice s výkresy; prověřit vyzařující stranu a geometrii přesahů.',
        '2. Na listu Vstupy ověřit požární zatížení, emisivitu, vypočtený tok otvorů a samostatně zadaný tok přesahů.',
        '3. Na listu Body zkontrolovat K1–K4 a součty. List Prispevky rozepisuje faktory Fᵢ a příspěvky qᵢ.',
        '4. Listy Vrcholy a Zdroje obsahují kompletní geometrii; Hrany, Relativni, Klip a Uhly obsahují viditelné vzorce bez maker a externích dat.',
        '5. Po změně X/Y/Z se přepočítají zadané body. Hledáním řešení lze pro pevné Y/Z nebo X/Z nalézt vzdálenost při 18,5 kW/m²; rozhodující výšku je třeba znovu vyhledat.',
        '6. Změny vstupů v sešitu automaticky nepřekreslí situační obálku ani neaktualizují katastrální kontrolu.','',END,'']
    block = '\n'.join(lines)
    if START in text:
        text = re.sub(re.escape(START)+'.*?'+re.escape(END)+'\n?',lambda m:block,text,flags=re.S)
    else:
        text = text.rstrip()+'\n\n'+block
    source.write_text(text)
    main_source = FOLDER/'src'/'D.3-01. Požárně bezpečnostní řešení.md'
    main_text = main_source.read_text()
    old = 'Podrobnosti výpočtu přesahů obsahuje kapitola 7 D.3-02.'
    new = ('Podrobnosti výpočtu přesahů obsahuje kapitola 7 D.3-02; '
           'kapitola 8 obsahuje označené zdroje, souřadnice, vzorce a kontrolní součty '
           'pro reprodukci v tabulkovém procesoru.')
    if old in main_text:
        main_source.write_text(main_text.replace(old,new))
    from pdf_utils import markdown_to_pdf
    markdown_to_pdf(source,FOLDER/f'{CALC_TITLE}.pdf')
    if old in main_text:
        markdown_to_pdf(main_source,FOLDER/'D.3-01. Požárně bezpečnostní řešení.pdf')


def main():
    result,sources = load_study()
    points = checking_points(result,sources)
    folder = FOLDER/'src'
    figures = diagrams(result,sources,points,folder)
    expected = make_workbook(result,sources,points,folder/f'{TITLE}.xlsx')
    for e in expected:
        if not (e['production_flux']-1e-7 <= e['spreadsheet_flux'] <= e['production_flux']/math.cos(math.radians(5))+1e-7):
            raise ValueError(f'Workbook/reference mismatch: {e}')
        if e['spreadsheet_flux'] >= result['critical_flux_kw_m2']:
            raise ValueError(f'Checking point exceeds critical flux: {e}')
    metadata = dict(date=str(date(2026,12,12)),points=expected,
                    study_sha256=hashlib.sha256((ROOT/'build/house2/pbr_overhangs.json').read_bytes()).hexdigest())
    (ROOT/'build/house2/pbr_review.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
    publish_appendix(result,sources,points,expected,figures)
    for e in expected:
        print(e['id'],e['side'],'reference',e['production_flux'],'workbook',e['spreadsheet_flux'])
    print('Workbook:',folder/f'{TITLE}.xlsx')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',type=Path,help='Workbook independently recalculated by Excel/LibreOffice')
    args = parser.parse_args()
    if args.verify:
        expected = json.loads((ROOT/'build/house2/pbr_review.json').read_text())['points']
        print(verify_workbook(args.verify,expected))
    else:
        main()
