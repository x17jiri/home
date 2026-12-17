"""Prepare a separate, explicitly styled SVG for QCAD's limited SVG importer.

No changes to issued SVGs/PDFs. Pattern fills become clipped vector linework,
markers/use references become geometry, and CSS is resolved before removal.
Coordinates remain in sheet millimetres (not automatically a 1:1 BIM model).
"""
from __future__ import annotations

import argparse
import os
from copy import deepcopy
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

import cssselect2
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from lxml import etree as ET
import numpy as np
from PIL import ImageFont
from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import polygonize, unary_union, substring
import tinycss2

SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
INKSCAPE = "http://www.inkscape.org/namespaces/inkscape"
NUMBER = r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?"
INHERITED = set("fill fill-rule fill-opacity stroke stroke-width stroke-opacity stroke-dasharray "
                "stroke-dashoffset stroke-linecap stroke-linejoin font-family font-size font-weight "
                "font-style text-anchor dominant-baseline visibility color marker-start marker-mid marker-end".split())
DEFAULTS = dict(fill="black", stroke="none", color="black", **{
    "fill-rule": "nonzero", "stroke-width": "1", "font-family": "sans-serif",
    "font-size": "16", "font-weight": "normal", "font-style": "normal",
    "text-anchor": "start", "visibility": "visible", "display": "inline",
})
PRESENTATION = INHERITED | set("opacity display clip-path mask vector-effect paint-order".split())
SHAPES = {"path", "rect", "line", "polyline", "polygon", "circle", "ellipse"}


def tag(element):
    return ET.QName(element).localname if isinstance(element.tag, str) else ""


def length(value, reference=1.):
    value = str(value).strip()
    match = re.fullmatch(f"({NUMBER})(px|mm|cm|in|pt|pc|em|rem|%)?", value)
    if not match:
        raise ValueError(f"Unsupported SVG length: {value!r}")
    number, unit = float(match[1]), match[2] or "px"
    return number * {"px": 1., "mm": 96/25.4, "cm": 96/2.54, "in": 96.,
                     "pt": 96/72, "pc": 16., "em": reference,
                     "rem": 16., "%": reference/100}[unit]


def values(value):
    return [float(v) for v in re.findall(NUMBER, value or "")]


def opacity(value):
    value=str(value).strip()
    number=float(value[:-1])/100 if value.endswith('%') else float(value)
    if not math.isfinite(number):raise ValueError(f'Invalid SVG opacity: {value}')
    return max(0.,min(1.,number))


def matrix(value=None):
    result = np.eye(3)
    for kind, args in re.findall(r"([a-zA-Z]+)\s*\(([^)]*)\)", value or ""):
        a = values(args); m = np.eye(3)
        if kind == "matrix":
            m = np.array([[a[0], a[2], a[4]], [a[1], a[3], a[5]], [0., 0., 1.]])
        elif kind == "translate": m[:2, 2] = a[0], a[1] if len(a)>1 else 0.
        elif kind == "scale": m[0, 0], m[1, 1] = a[0], a[1] if len(a)>1 else a[0]
        elif kind == "rotate":
            c, s = math.cos(math.radians(a[0])), math.sin(math.radians(a[0]))
            m[:2, :2] = [[c, -s], [s, c]]
            if len(a)>1: m[:2, 2] = np.array(a[1:3])-m[:2, :2]@np.array(a[1:3])
        elif kind in ("skewX", "skewY"):
            m[0 if kind == "skewX" else 1, 1 if kind == "skewX" else 0] = math.tan(math.radians(a[0]))
        else: raise ValueError(f"Unsupported SVG transform: {kind}")
        result = result@m
    return result


def svg_matrix(m):
    return "matrix("+" ".join(f"{v:.12g}" for v in (m[0,0],m[1,0],m[0,1],m[1,1],m[0,2],m[1,2]))+")"


def declarations(tokens):
    return [(d.lower_name, tinycss2.serialize(d.value).strip(), d.important)
            for d in tinycss2.parse_declaration_list(tokens, skip_comments=True, skip_whitespace=True)
            if d.type == "declaration"]


@lru_cache(maxsize=32)
def font_family(value):
    """Use one installed family; the importer mishandles CSS fallback lists."""
    families = [v.strip().strip("\"'") for v in value.split(",")]
    # Keep aliases such as DejaVu Sans Condensed. Replacing that alias with
    # fc-match's primary family name (DejaVu Sans) widens the table lettering.
    installed = installed_fonts()
    for family in families:
        if family.casefold() in installed: return family
    requested = ",".join(families)
    return subprocess.check_output(
        ["fc-match", "--format", "%{family[0]}", requested], text=True,
    ).strip() or "DejaVu Sans"


@lru_cache(maxsize=1)
def installed_fonts():
    output = subprocess.check_output(["fc-list", "--format", "%{family}\n"], text=True)
    return {family.strip().casefold() for line in output.splitlines() for family in line.split(",")}


@lru_cache(maxsize=32)
def font_filename(family,weight,style):
    bold=weight in ('bold','bolder','600','700','800','900')
    pattern=f"{family}:weight={'bold' if bold else 'regular'}:slant={'italic' if style in ('italic','oblique') else 'roman'}"
    return subprocess.check_output(['fc-match','--format','%{file}',pattern],text=True).strip()


@lru_cache(maxsize=32)
def font_metrics(family, weight, style):
    filename=font_filename(family,weight,style)
    with TTFont(filename) as font:
        units=font['head'].unitsPerEm
        glyphs=font.getGlyphSet();pen=BoundsPen(glyphs)
        glyphs[font.getBestCmap()[ord('x')]].draw(pen)
        xheight=pen.bounds[3]/units
        ascent,descent=font['hhea'].ascent/units,font['hhea'].descent/units
    return xheight,ascent,descent,ImageFont.truetype(filename,1000)


def flatten_text(root):
    """Resolve tspan cursor offsets and baselines into standalone CAD text.

    In particular, QCAD treats a dy='1em' line offset incorrectly. Plain text
    at an explicit baseline preserves editability without turning glyphs into
    thousands of curves.
    """
    count=0
    for e in list(root.iter()):
        if tag(e)!='text' or any(tag(p)=='defs' for p in e.iterancestors()):continue
        group=ET.Element(f'{{{SVG}}}g')
        for key in ('transform','opacity','visibility','display'):
            if e.get(key):group.set(key,e.get(key))
        for key,value in e.attrib.items():
            if key.startswith('data-cad-'):group.set(key,value)
        cursor=[0.,0.]
        def visit(node,span_opacity=1.):
            nonlocal count
            if node is not e:span_opacity*=opacity(node.get('opacity',1))
            size=float(node.get('font-size',16))
            for axis,key in enumerate(('x','y')):
                if node.get(key) is not None:
                    nums=values(node.get(key))
                    if len(nums)!=1:raise ValueError('Per-character SVG text positions are unsupported')
                    cursor[axis]=nums[0]
            for axis,key in enumerate(('dx','dy')):
                if node.get(key):cursor[axis]+=length(node.get(key),size)
            raw=node.text or ''
            if raw.strip() and size>0:
                text=' '.join(raw.split())
                xheight,ascent,descent,font=font_metrics(node.get('font-family','sans-serif'),
                    node.get('font-weight','normal'),node.get('font-style','normal'))
                baseline=node.get('dominant-baseline','baseline')
                offset={'middle':xheight/2,'central':(ascent+descent)/2,
                        'text-before-edge':ascent,'text-after-edge':descent,
                        'hanging':.8*ascent,
                        'baseline':0.,'auto':0.,'alphabetic':0.}.get(baseline)
                if offset is None:raise ValueError(f'Unsupported text baseline: {baseline}')
                attrs={k:v for k,v in node.attrib.items() if k in PRESENTATION
                       and not k.startswith('marker-') and k!='dominant-baseline'}
                # The root text opacity is already on the replacement group.
                # Only tspan opacities belong on the individual text runs.
                attrs.pop('opacity',None)
                if span_opacity!=1.:attrs['opacity']=str(span_opacity)
                attrs.update(x=f'{cursor[0]:.10g}',y=f'{cursor[1]+offset*size:.10g}',
                             **{'dominant-baseline':'alphabetic'})
                if node is not e and node.get('transform'):attrs['transform']=node.get('transform')
                out=ET.SubElement(group,f'{{{SVG}}}text',**attrs);out.text=text;count+=1
                cursor[0]+=font.getlength(text)*size/1000
            for child in node:
                if tag(child)!='tspan':raise ValueError(f'Unsupported SVG text child: {tag(child)}')
                visit(child,span_opacity)
                if (child.tail or '').strip():raise ValueError('Mixed SVG text tails are unsupported')
        visit(e)
        e.getparent().replace(e,group)
    return count


def resolve_styles(root):
    matcher = cssselect2.Matcher()
    for element in root.iter():
        if tag(element) != "style": continue
        for rule in tinycss2.parse_stylesheet(element.text or "", skip_comments=True, skip_whitespace=True):
            if rule.type != "qualified-rule": continue
            selector = tinycss2.serialize(rule.prelude)
            try: selectors = cssselect2.compile_selector_list(selector)
            except cssselect2.SelectorError as error:
                raise ValueError(f"Unsupported CSS selector: {selector}") from error
            for item in selectors:
                if item.pseudo_element is None: matcher.add_selector(item, declarations(rule.content))
    computed = {}
    for wrapper in cssselect2.ElementWrapper.from_xml_root(root).iter_subtree():
        e = wrapper.etree_element
        parent = computed.get(e.getparent(), DEFAULTS)
        style = dict(DEFAULTS)
        style.update((k, v) for k, v in parent.items() if k in INHERITED)
        winners = {}
        for key in PRESENTATION:
            if e.get(key) is not None: winners[key] = ((0, (0,0,0), -1), e.get(key))
        for specificity, order, _, ds in matcher.match(wrapper):
            for key, value, important in ds:
                if key not in PRESENTATION: continue
                priority = (int(important), specificity, order)
                if key not in winners or priority >= winners[key][0]: winners[key] = priority, value
        for key, value, important in declarations(e.get("style", "")):
            if key in PRESENTATION:
                priority = (int(important), (1000000,0,0), 0)
                if key not in winners or priority >= winners[key][0]: winners[key] = priority, value
        for key, (_, value) in winners.items():
            style[key] = parent.get(key, DEFAULTS.get(key, "")) if value == "inherit" else value
        style["font-size"] = str(length(style["font-size"], float(parent.get("font-size", 16))))
        style["font-family"] = font_family(style["font-family"])
        for key in ("fill", "stroke"):
            if style[key] == "currentColor": style[key] = style["color"]
        computed[e] = style
    for e, style in computed.items():
        e.attrib.pop("style", None); e.attrib.pop("class", None)
        for key, value in style.items():
            e.set(key, value)
    return computed


def expand_uses(root):
    refs = {e.get("id"): e for e in root.iter() if e.get("id")}
    count = 0
    def visit(parent, stack=()):
        nonlocal count
        for e in list(parent):
            if tag(e) == "use":
                ref = e.get("href", e.get(f"{{{XLINK}}}href", ""))
                if not ref.startswith("#") or ref[1:] not in refs:
                    raise ValueError(f"Unsupported/missing SVG use: {ref}")
                if ref in stack: raise ValueError(f"Cyclic SVG use: {ref}")
                g = ET.Element(f"{{{SVG}}}g", **{k:v for k,v in e.attrib.items()
                    if k not in {"href",f"{{{XLINK}}}href","x","y","width","height","id","transform"}})
                move = matrix(e.get("transform"))@matrix(f"translate({e.get('x','0')},{e.get('y','0')})")
                g.set("transform", svg_matrix(move))
                child = deepcopy(refs[ref[1:]])
                if tag(child) == "symbol": child.tag = f"{{{SVG}}}g"
                g.append(child); parent.replace(e, g); count += 1
                visit(g, (*stack, ref))
            else: visit(e, stack)
    visit(root)
    return count


class FlattenPen(BasePen):
    def __init__(self, tolerance=.015):
        super().__init__(None); self.paths=[]; self.current=[]; self.tolerance=tolerance
    def _moveTo(self, p):
        if self.current: self.paths.append(self.current)
        self.current=[tuple(p)]
    def _lineTo(self, p):
        if not self.current or tuple(p)!=self.current[-1]: self.current.append(tuple(p))
    def _curveToOne(self, a, b, c):
        self.bezier(np.array(self.current[-1]), np.array(a), np.array(b), np.array(c))
    def _qCurveToOne(self, a, b):
        p=np.array(self.current[-1]); a=np.array(a); b=np.array(b)
        self.bezier(p,p+2/3*(a-p),b+2/3*(a-b),b)
    def bezier(self, p, a, b, q, depth=0):
        direction=q-p; size=np.linalg.norm(direction)
        error=max(np.linalg.norm(a-p),np.linalg.norm(b-p)) if size<1e-12 else max(
            abs(np.cross(direction,a-p))/size,abs(np.cross(direction,b-p))/size)
        if error<=self.tolerance or depth>=16: self._lineTo(q); return
        pa=(p+a)/2; ab=(a+b)/2; bq=(b+q)/2; left=(pa+ab)/2; right=(ab+bq)/2; middle=(left+right)/2
        self.bezier(p,pa,left,middle,depth+1); self.bezier(middle,right,bq,q,depth+1)
    def _closePath(self):
        if self.current: self._lineTo(self.current[0]); self.paths.append(self.current); self.current=[]
    def _endPath(self):
        if self.current: self.paths.append(self.current); self.current=[]


def paths(e):
    t=tag(e)
    if t == "path":
        pen=FlattenPen(); parse_path(e.get("d", ""),pen); pen._endPath(); return pen.paths
    if t in ("polyline","polygon"):
        nums=values(e.get("points")); p=list(zip(nums[::2],nums[1::2]))
        return [p+([p[0]] if t=="polygon" and p else [])]
    if t == "line": return [[(float(e.get('x1',0)),float(e.get('y1',0))),
                             (float(e.get('x2',0)),float(e.get('y2',0)))]]
    if t == "rect":
        x,y,w,h=(float(e.get(k,0)) for k in ('x','y','width','height'))
        return [[(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)]]
    if t in ("circle","ellipse"):
        x,y=float(e.get('cx',0)),float(e.get('cy',0))
        rx=float(e.get('r',e.get('rx',0))); ry=float(e.get('r',e.get('ry',0)))
        n=max(24,math.ceil(2*math.pi*max(rx,ry)/.10))
        return [[(x+rx*math.cos(2*math.pi*i/n),y+ry*math.sin(2*math.pi*i/n)) for i in range(n+1)]]
    return []


def flatten_rounded_outlines(root):
    """Avoid QCAD's filled/spiked rendering of rotated thick rounded rects."""
    count=0
    for e in root.iter():
        if tag(e)!='rect' or e.get('fill','none')!='none' or e.get('stroke','none')=='none':continue
        x,y,w,h=(float(e.get(k,0)) for k in ('x','y','width','height'))
        rx=min(float(e.get('rx',e.get('ry',0))),w/2)
        ry=min(float(e.get('ry',e.get('rx',0))),h/2)
        if min(rx,ry)<=0:continue
        transform=np.eye(3)
        for node in [*reversed(list(e.iterancestors())),e]:transform=transform@matrix(node.get('transform'))
        scale=np.linalg.svd(transform[:2,:2],compute_uv=False)[0]
        tolerance=.005/max(scale,1e-12)  # Maximum chord error in sheet units.
        angle=2*math.acos(max(-1.,1.-min(tolerance/max(rx,ry),1.)))
        steps=max(4,math.ceil(math.pi/2/angle))
        points=[]
        for cx,cy,start in ((x+w-rx,y+ry,-math.pi/2),(x+w-rx,y+h-ry,0),
                            (x+rx,y+h-ry,math.pi/2),(x+rx,y+ry,math.pi)):
            for i in range(steps+1):
                a=start+math.pi/2*i/steps
                points.append((cx+rx*math.cos(a),cy+ry*math.sin(a)))
        e.tag=f'{{{SVG}}}polygon'
        for key in ('x','y','width','height','rx','ry'):e.attrib.pop(key,None)
        e.set('points',' '.join(f'{a:.12g},{b:.12g}' for a,b in points))
        count+=1
    return count


def region(e):
    rings=[p for p in paths(e) if len(p)>=3]
    if not rings: return Polygon()
    polygons=[Polygon(p).buffer(0) for p in rings]
    edges=[LineString([*p,p[0]]) for p in rings]
    faces=list(polygonize(unary_union(edges)))
    selected=[]
    signs=[1 if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,[*p[1:],p[0]]))>0 else -1 for p in rings]
    for face in faces:
        point=face.representative_point()
        inside=[i for i,p in enumerate(polygons) if p.covers(point)]
        if (len(inside)%2 if e.get('fill-rule')=='evenodd' else sum(signs[i] for i in inside)!=0): selected.append(face)
    return unary_union(selected)


def transform_geometry(g,m):
    return affinity.affine_transform(g,[m[0,0],m[0,1],m[1,0],m[1,1],m[0,2],m[1,2]])


def geometry_path(g):
    if g.is_empty: return ""
    if g.geom_type in ("GeometryCollection","MultiLineString","MultiPolygon"):
        return " ".join(geometry_path(v) for v in g.geoms)
    if g.geom_type == "Polygon":
        return " ".join("M"+" L".join(f"{x:.8g},{y:.8g}" for x,y in ring.coords)+" Z"
                        for ring in [g.exterior,*g.interiors])
    if g.geom_type in ("LineString","LinearRing"):
        return "M"+" L".join(f"{x:.8g},{y:.8g}" for x,y in g.coords)
    return ""


def primitives(parent, transform=None):
    transform=np.eye(3) if transform is None else transform
    for child in parent:
        m=transform@matrix(child.get('transform'))
        if tag(child) in SHAPES: yield child,m
        elif tag(child) == 'g': yield from primitives(child,m)


def add_clipped(parent, geometry, style, *, stroke=False, width_scale=1.):
    d=geometry_path(geometry)
    if not d: return 0
    attrs={'d':d,'fill':'none' if stroke else style.get('fill','black'),
           'stroke':style.get('stroke','none') if stroke else 'none',
           'stroke-width':str(length(style.get('stroke-width',1))*width_scale),
           'fill-rule':'evenodd'}
    for key in ('stroke-linecap','stroke-linejoin','fill-opacity','stroke-opacity'):
        if key in style: attrs[key]=style[key]
    ET.SubElement(parent,f'{{{SVG}}}path',**attrs)
    return 1


def expand_patterns(root):
    patterns={e.get('id'):e for e in root.iter() if tag(e)=='pattern'}
    clips={e.get('id'):e for e in root.iter() if tag(e)=='clipPath'}
    count=0; shapes=0
    for e in list(root.iter()):
        if tag(e) not in SHAPES or any(tag(a)=='defs' for a in e.iterancestors()): continue
        match=re.fullmatch(r'url\([\"\']?#([^\)\"\']+)[\"\']?\)',e.get('fill',''))
        if not match: continue
        p=patterns.get(match[1])
        if p is None: raise ValueError(f'Missing pattern: {match[1]}')
        clip=region(e)
        if clip.is_empty:
            e.getparent().remove(e);continue
        xmin,ymin,xmax,ymax=clip.bounds
        clip_ref=e.get('clip-path','none')
        if clip_ref!='none':
            reference=re.fullmatch(r'url\([\"\']?#([^\)\"\']+)[\"\']?\)',clip_ref)
            boundary=clips.get(reference[1]) if reference else None
            if boundary is None or boundary.get('clipPathUnits','userSpaceOnUse')!='userSpaceOnUse':
                raise ValueError(f'Unsupported hatch clipping: {clip_ref}')
            if e.get('stroke','none')!='none' or e.get('mask','none')!='none':
                raise ValueError('Clipped hatch outlines/masks require separate stroke handling')
            regions=[]
            for child,transform in primitives(boundary,matrix(boundary.get('transform'))):
                shape=deepcopy(child)
                shape.set('fill-rule',child.get('clip-rule',boundary.get('clip-rule','nonzero')))
                regions.append(transform_geometry(region(shape),transform))
            clip=clip.intersection(unary_union(regions))
        if clip.is_empty:
            e.getparent().remove(e);continue
        m=matrix(p.get('patternTransform'))
        if p.get('patternUnits','objectBoundingBox')=='objectBoundingBox':
            m=matrix(f'translate({xmin},{ymin}) scale({xmax-xmin},{ymax-ymin})')@m
        px,py,w,h=(float(p.get(k,0)) for k in ('x','y','width','height'))
        if w<=0 or h<=0: raise ValueError('Pattern has no positive tile size')
        child_matrix=np.eye(3)
        vb=values(p.get('viewBox'))
        if vb:
            child_matrix=matrix(f'scale({w/vb[2]},{h/vb[3]}) translate({-vb[0]},{-vb[1]})')
        elif p.get('patternContentUnits')=='objectBoundingBox':
            child_matrix=matrix(f'scale({xmax-xmin},{ymax-ymin})')
        tile=transform_geometry(clip,np.linalg.inv(m))
        a,b,c,d=tile.bounds
        xs=range(math.floor((a-px)/w)-1,math.ceil((c-px)/w)+1)
        ys=range(math.floor((b-py)/h)-1,math.ceil((d-py)/h)+1)
        if len(xs)*len(ys)>200000: raise ValueError('Pattern expansion exceeds 200,000 tiles')
        group=ET.Element(f'{{{SVG}}}g')
        for key,value in e.attrib.items():
            if key.startswith('data-cad-'):group.set(key,value)
        if e.get('transform'):group.set('transform',e.get('transform'))
        items=list(primitives(p,child_matrix))
        background=None
        if items:
            first,fm=items[0]
            if tag(first)=='rect' and first.get('stroke','none')=='none':
                bg=transform_geometry(region(first),fm)
                if bg.equals(Polygon([(0,0),(w,0),(w,h),(0,h)])):
                    background=first.get('fill','none');items=items[1:]
        if background and background!='none':
            shapes+=add_clipped(group,clip,{'fill':background})
        for ix in xs:
            for iy in ys:
                tm=m@matrix(f'translate({px+ix*w},{py+iy*h})')
                # Most tiles in a thin wall's bounding rectangle miss the wall.
                tile_box=transform_geometry(Polygon([(0,0),(w,0),(w,h),(0,h)]),tm)
                if not tile_box.intersects(clip):continue
                for child,cm in items:
                    total=tm@cm
                    scale=math.sqrt(abs(np.linalg.det(total[:2,:2])))
                    if child.get('fill','none')!='none':
                        fill=transform_geometry(region(child),total).intersection(clip)
                        shapes+=add_clipped(group,fill,child.attrib)
                    if child.get('stroke','none')!='none':
                        for line in paths(child):
                            if len(line)<2:continue
                            line=transform_geometry(LineString(line),total).intersection(clip)
                            shapes+=add_clipped(group,line,child.attrib,stroke=True,width_scale=scale)
        if e.get('stroke','none')!='none':
            outline=deepcopy(e);outline.attrib.pop('transform',None);outline.set('fill','none')
            group.append(outline)
        e.getparent().replace(e,group);count+=1
    return count,shapes


def refine_cad_hatches(root):
    """Use fine SDK diagonals without changing the source drawing or outline."""
    count=0
    for pattern in root.iter(f'{{{SVG}}}pattern'):
        name=pattern.get('id','')
        if name!='drywall-diagonal1' and not name.endswith('-drywall-diagonal1'):continue
        for element in pattern.iter():
            if tag(element) in SHAPES and element.get('stroke','none')!='none':
                if length(element.get('stroke-width',1))>.05:
                    element.set('stroke-width','.05');count+=1
    return count


def expand_markers(root):
    markers={e.get('id'):e for e in root.iter() if tag(e)=='marker'};count=0;missing=set()
    for e in list(root.iter()):
        if tag(e) not in SHAPES or any(tag(a)=='defs' for a in e.iterancestors()):continue
        lines=paths(e)
        for key in ('marker-start','marker-end','marker-mid'):
            value=e.attrib.pop(key,None)
            if not value or value=='none':continue
            match=re.search(r'#([^\)\"\']+)',value)
            if not match:raise ValueError(f'Unsupported marker {value}')
            if match[1] not in markers:
                # A dangling SVG marker reference paints no marker in the
                # issued SVG/PDF either. Keep its ordinary stroke and record
                # the source defect instead of inventing missing geometry.
                missing.add(match[1]);continue
            marker=markers[match[1]]
            if key=='marker-mid': locations=[(p, np.array(b)-np.array(a)) for line in lines
                for a,p,b in zip(line,line[1:],line[2:])]
            elif key=='marker-start': locations=[(line[0],np.array(line[1])-line[0]) for line in lines if len(line)>1]
            else: locations=[(line[-1],np.array(line[-1])-line[-2]) for line in lines if len(line)>1]
            for point,direction in locations:
                orient=marker.get('orient','0')
                angle=math.degrees(math.atan2(direction[1],direction[0])) if orient.startswith('auto') else float(orient)
                if orient=='auto-start-reverse' and key=='marker-start':angle+=180
                units=length(e.get('stroke-width',1)) if marker.get('markerUnits','strokeWidth')=='strokeWidth' else 1.
                mw,mh=float(marker.get('markerWidth',3)),float(marker.get('markerHeight',3))
                vb=values(marker.get('viewBox')); sx,sy=(mw/vb[2],mh/vb[3]) if vb else (1.,1.)
                if vb and marker.get('preserveAspectRatio','xMidYMid meet')!='none':sx=sy=min(sx,sy)
                rx,ry=float(marker.get('refX',0)),float(marker.get('refY',0))
                m=matrix(e.get('transform'))@matrix(f'translate({point[0]},{point[1]}) rotate({angle}) scale({units}) scale({sx},{sy}) translate({-rx},{-ry})')
                g=ET.Element(f'{{{SVG}}}g',transform=svg_matrix(m))
                for key,value in e.attrib.items():
                    if key.startswith('data-cad-'):g.set(key,value)
                if e.get('data-cad-dimension'):
                    g.set('data-cad-dimension-role','geometry')
                for child in marker:g.append(deepcopy(child))
                e.addnext(g);count+=1
    return count,sorted(missing)


def flatten_viewports(root):
    for e in list(root.iter()):
        if e is root or tag(e)!='svg':continue
        vb=values(e.get('viewBox'));x,y=float(e.get('x',0)),float(e.get('y',0))
        m=matrix(e.get('transform'))@matrix(f'translate({x},{y})')
        if vb:
            w,h=float(e.get('width',vb[2])),float(e.get('height',vb[3]))
            sx,sy=w/vb[2],h/vb[3]
            if e.get('preserveAspectRatio','xMidYMid meet')!='none':
                s=min(sx,sy);m=m@matrix(f'translate({(w-vb[2]*s)/2},{(h-vb[3]*s)/2})');sx=sy=s
            m=m@matrix(f'scale({sx},{sy}) translate({-vb[0]},{-vb[1]})')
        e.tag=f'{{{SVG}}}g';e.set('transform',svg_matrix(m))
        for key in ('x','y','width','height','viewBox','preserveAspectRatio'):e.attrib.pop(key,None)


def clip_map_groups(root):
    """Resolve user-space clipping geometrically; retain wholly visible text.

    Parcel labels crossing a frame become clipped glyph outlines. All other
    labels remain editable CAD text. Partial strokes are buffered and clipped
    as filled geometry, so their thickness cannot protrude beyond the frame.
    """
    definitions={e.get('id'):e for e in root.iter() if tag(e)=='clipPath'}
    stats={'regions':0,'outlined_texts':0}

    def text_geometry(e):
        text=e.text or '';size=float(e.get('font-size',16))
        family=e.get('font-family','sans-serif');weight=e.get('font-weight','normal');style=e.get('font-style','normal')
        _,_,_,font=font_metrics(family,weight,style)
        x,y=float(e.get('x',0)),float(e.get('y',0))
        anchor={'start':0.,'middle':.5,'end':1.}[e.get('text-anchor','start')]
        x-=anchor*font.getlength(text)*size/1000
        bounds=font.getbbox(text,anchor='ls')
        rectangle=box(x+bounds[0]*size/1000,y+bounds[1]*size/1000,
                      x+bounds[2]*size/1000,y+bounds[3]*size/1000)
        return rectangle,(text,size,font,x,y,family,weight,style)

    def outlined_text(info):
        text,size,font,x,y,family,weight,style=info
        parts=[]
        with TTFont(font_filename(family,weight,style)) as data:
            units=data['head'].unitsPerEm;glyphs=data.getGlyphSet();cmap=data.getBestCmap()
            for i,char in enumerate(text):
                pen=FlattenPen(tolerance=.015*units/size)
                glyphs[cmap.get(ord(char),'.notdef')].draw(pen);pen._endPath()
                offset=(font.getlength(text[:i+1])-font.getlength(char))*size/1000
                rings=[]
                for points in pen.paths:
                    rings.append([(x+offset+a*size/units,y-b*size/units) for a,b in points])
                shape=ET.Element(f'{{{SVG}}}path',d=' '.join(
                    'M'+' L'.join(f'{a:.10g},{b:.10g}' for a,b in points)+' Z' for points in rings))
                parts.append(region(shape))
        return unary_union(parts)

    def stroke_geometry(e):
        lines=[LineString(p) for p in paths(e) if len(p)>1]
        dash=e.get('stroke-dasharray','none')
        if dash not in ('none',''):
            pattern=[length(v) for v in re.split(r'[ ,]+',dash.strip()) if v]
            if not pattern or any(v<0 for v in pattern) or sum(pattern)<=0:
                raise ValueError(f'Invalid clipped dash pattern: {dash}')
            if len(pattern)%2:pattern*=2
            dashed=[]
            for line in lines:
                position=-length(e.get('stroke-dashoffset',0));index=0
                while position<line.length:
                    end=position+pattern[index%len(pattern)]
                    if index%2==0 and end>max(0.,position):
                        dashed.append(substring(line,max(0.,position),min(line.length,end)))
                    position=end;index+=1
            lines=dashed
        width=length(e.get('stroke-width',1))
        cap={'butt':2,'round':1,'square':3}.get(e.get('stroke-linecap','butt'),2)
        join={'miter':2,'round':1,'bevel':3}.get(e.get('stroke-linejoin','miter'),2)
        return unary_union([line.buffer(width/2,cap_style=cap,join_style=join) for line in lines])

    def visit(e,parent_matrix,clip=None):
        if tag(e) in ('defs','style','metadata'):return
        transform=parent_matrix@matrix(e.get('transform'))
        ref=e.get('clip-path','none')
        if ref!='none':
            match=re.fullmatch(r'url\([\"\']?#([^\)\"\']+)[\"\']?\)',ref)
            definition=definitions.get(match[1]) if match else None
            if definition is None or definition.get('clipPathUnits','userSpaceOnUse')!='userSpaceOnUse':
                raise ValueError(f'Unsupported clipping: {ref}')
            pieces=[]
            for child,m in primitives(definition,matrix(definition.get('transform'))):
                shape=deepcopy(child);shape.set('fill-rule',child.get('clip-rule',definition.get('clip-rule','nonzero')))
                pieces.append(transform_geometry(region(shape),transform@m))
            own=unary_union(pieces);clip=own if clip is None else clip.intersection(own)
            e.attrib.pop('clip-path',None);stats['regions']+=1
        if clip is not None and tag(e) in SHAPES|{'text','image'}:
            local=transform_geometry(clip,np.linalg.inv(transform))
            if tag(e)=='text':
                boundary,info=text_geometry(e)
                if local.covers(boundary):return
                if not local.intersects(boundary):e.getparent().remove(e);return
                fill=outlined_text(info);stroke=Polygon();stats['outlined_texts']+=1
            elif tag(e)=='image':
                x,y,w,h=(float(e.get(k,0)) for k in ('x','y','width','height'))
                boundary=box(x,y,x+w,y+h)
                if local.covers(boundary):return
                if not local.intersects(boundary):e.getparent().remove(e);return
                raise ValueError('Partly clipped raster image requires raster cropping')
            else:
                fill=region(e) if e.get('fill','none')!='none' else Polygon()
                stroke=stroke_geometry(e) if e.get('stroke','none')!='none' else Polygon()
                boundary=fill.union(stroke)
                if local.covers(boundary):return
                if not local.intersects(boundary):e.getparent().remove(e);return
            replacement=ET.Element(f'{{{SVG}}}g')
            for key,value in e.attrib.items():
                if key.startswith('data-cad-') or key in ('transform','opacity'):replacement.set(key,value)
            if e.get('fill','none')!='none':add_clipped(replacement,fill.intersection(local),e.attrib)
            if not stroke.is_empty:
                attrs={'fill':e.get('stroke'),'fill-opacity':e.get('stroke-opacity','1')}
                add_clipped(replacement,stroke.intersection(local),attrs)
            e.getparent().replace(e,replacement)
            return
        for child in list(e):visit(child,transform,clip)
    visit(root,np.eye(3))
    return stats


def remove_page_background(root):
    """Remove blank sheet/layout fills, retaining borders and drawing masks."""
    viewbox=values(root.get('viewBox'))
    if len(viewbox)!=4:
        viewbox=[0,0,length(root.get('width',0)),length(root.get('height',0))]
    counts={'page':0,'layout':0}
    for e in list(root.iter()):
        if tag(e)!='rect':continue
        if e.get('fill','').lower() not in ('white','#fff','#ffffff','rgb(255,255,255)'):continue
        if opacity(e.get('fill-opacity',1))!=1 or any(
                opacity(n.get('opacity',1))!=1 for n in [e,*e.iterancestors()]):continue
        kind=None
        if e.getparent() is root or e.get('data-cad-background')=='page':
            transform=np.eye(3)
            for node in [*reversed(list(e.iterancestors())),e]:
                transform=transform@matrix(node.get('transform'))
            geometry=transform_geometry(region(e),transform)
            page=box(viewbox[0],viewbox[1],viewbox[0]+viewbox[2],viewbox[1]+viewbox[3])
            if viewbox[2]>0 and viewbox[3]>0 and geometry.hausdorff_distance(page)<1e-8:
                kind='page'
        if e.get('data-cad-background')=='layout':kind='layout'
        if kind is None:continue
        # A table's rectangle also draws its border. Only discard its fill;
        # do not change material swatches, symbols or masks inside the model.
        if e.get('stroke','none')=='none':e.getparent().remove(e)
        else:e.set('fill','none')
        counts[kind]+=1
    return counts


def annotate_cad_source(root):
    """Keep drawing meaning before CSS resolution discards IFC classes."""
    categories={'IfcWall':'Walls','IfcDoor':'Doors','IfcWindow':'Windows',
                'IfcSlab':'Slabs','IfcBeam':'Beams','IfcColumn':'Posts',
                'IfcRailing':'Railings','IfcStair':'Stairs','IfcStairFlight':'Stairs',
                'IfcFurniture':'Furniture','IfcUnitaryEquipment':'Equipment',
                'IfcFlowTerminal':'Equipment','IfcFlowMovingDevice':'Equipment'}
    named={'wall-insulation-backdrop':'Walls','section-outlines':'Walls',
           'door-symbol-overlays':'Doors','door-overhead-mask':'Doors',
           'door-overhead':'Doors','furniture-symbol-overlays':'Furniture',
           'furniture-label-overlays':'Equipment_labels','furniture-label':'Equipment_labels',
           'cut-symbol-overlays':'Cut_lines','dimension-overlays':'Dimensions',
           'door-dimension-overlays':'Dimensions','dimension-extension':'Dimensions',
           'stair-landing':'Stairs'}
    paper={'right-side-panel':'Legends','construction-assemblies':'Legends',
           'drawing-title-block':'Title_block',
           'drawing-title':'Sheet_titles','drawing-generation-time':'Title_block'}
    def visit(e,layer='Annotations',scope='model'):
        if not tag(e) or tag(e) in ('defs','style','marker','pattern'):return
        classes=e.get('class','').split()
        parent=e.getparent()
        if tag(e)=='rect' and parent is not None and tag(parent)=='svg':
            # Composed sheets can embed an entire SVG, including its own
            # paper rectangle. Keep this identity through viewport flattening.
            e.set('data-cad-background','page')
        if tag(e)=='rect' and (set(classes)&{'right-side-panel-background','right-panel-table-outline'} or
                (parent is not None and 'drawing-title-block' in parent.get('class','').split())):
            e.set('data-cad-background','layout')
        for name,value in paper.items():
            if name in classes:layer,scope=value,'paper';break
        if scope!='paper':
            for name,value in named.items():
                if name in classes:layer=value;break
            else:
                for name,value in categories.items():
                    if name in classes:layer=value;break
            if 'PredefinedType-DIMENSION' in classes:layer='Dimensions'
        e.set('data-cad-layer',layer);e.set('data-cad-scope',scope)
        for child in e:visit(child,layer,scope)
    visit(root)
    # In Bonsai's dimension overlay the baseline is followed by its primary
    # value and, for openings, an optional second height/sill label.
    for e in root.iter():
        if tag(e)!='line' or 'PredefinedType-DIMENSION' not in e.get('class','').split():continue
        identifier=next((c[9:] for c in e.get('class','').split() if c.startswith('GlobalId-')),None)
        identifier=identifier or f'dimension-{len(root.xpath("//*[@data-cad-dimension]"))}'
        e.set('data-cad-dimension',identifier);e.set('data-cad-dimension-role','baseline')
        if 'fill-bg' in e.get('class','').split():e.set('data-cad-highlight','true')
        following=e.getnext()
        if following is not None and tag(following)=='text':
            following.set('data-cad-dimension',identifier)
            following.set('data-cad-dimension-role','value')


def cad_metadata(root, *, wrap_layers):
    """Carry paint-ordered semantic runs through QCAD using unique layer IDs.

    Adjacent objects need not be reordered into category groups: temporary
    unique layer names preserve paint order and map back to semantic layers
    after the import. Consecutive siblings with identical metadata share one
    channel, avoiding thousands of temporary layers for hatch linework.
    Inkscape's group IDs are understood by QCAD's importer.
    """
    channels={};dimensions={}
    def inherited(e,key,default=None):
        for node in [e,*e.iterancestors()]:
            if node.get(key) is not None:return node.get(key)
        return default
    def world(e):
        result=np.eye(3)
        for node in [*reversed(list(e.iterancestors())),e]:result=result@matrix(node.get('transform'))
        return result
    previous=None
    for e in list(root.iter()):
        if tag(e) not in SHAPES|{'text','image'}:continue
        m=world(e)
        record={'layer':inherited(e,'data-cad-layer','Annotations'),
                'scope':inherited(e,'data-cad-scope','model')}
        alpha=math.prod(opacity(node.get('opacity',1)) for node in [e,*e.iterancestors()])
        fill_alpha=alpha*opacity(e.get('fill-opacity',1))
        stroke_alpha=alpha*opacity(e.get('stroke-opacity',1))
        if fill_alpha!=1. or stroke_alpha!=1. or alpha!=1.:
            record.update(fill_opacity=fill_alpha,stroke_opacity=stroke_alpha,image_opacity=alpha)
        dim=inherited(e,'data-cad-dimension')
        if dim:
            role=inherited(e,'data-cad-dimension-role')
            record.update(dimension=dim,dimension_role=role)
            if role=='baseline' and tag(e)=='line':
                points=[m@np.array([float(e.get('x'+n,0)),float(e.get('y'+n,0)),1.]) for n in ('1','2')]
                dimensions[dim]={'id':dim,'p1':[points[0][0],-points[0][1]],
                                 'p2':[points[1][0],-points[1][1]],
                                 'highlight':inherited(e,'data-cad-highlight')=='true'}
        dash=e.get('stroke-dasharray','none')
        if dash not in ('none','') and e.get('stroke','none')!='none':
            scale=math.sqrt(abs(np.linalg.det(m[:2,:2])))
            if not np.allclose(m[:2,:2].T@m[:2,:2],np.eye(2)*scale**2,atol=1e-8):
                raise ValueError('Non-uniformly transformed dashed strokes need explicit geometry')
            pattern=[length(v)*scale for v in re.split(r'[ ,]+',dash.strip()) if v]
            if not pattern or any(v<0 for v in pattern) or sum(pattern)<=0:
                raise ValueError(f'Invalid dash pattern: {dash}')
            if len(pattern)%2:pattern*=2
            offset=length(e.get('stroke-dashoffset',0))*scale
            if abs(offset)>1e-8:
                raise ValueError('Nonzero SVG dash offset needs explicit phase handling')
            record['dash']=pattern
            record['stroke_width']=length(e.get('stroke-width',1))*scale
        if wrap_layers:
            parent=e.getparent()
            if previous is not None and previous[0] is parent and previous[2]==record and e.getprevious() is previous[1]:
                previous[1].append(e)
                continue
        identifier=f'CAD{len(channels)+1:06d}';channels[identifier]=record
        if wrap_layers:
            group=ET.Element(f'{{{SVG}}}g',id=identifier)
            group.set(f'{{{INKSCAPE}}}groupmode','layer')
            group.set(f'{{{INKSCAPE}}}label',identifier)
            parent.replace(e,group);group.append(e)
            previous=(parent,group,record)
    return channels,list(dimensions.values())


def prepare(source, output, *, cad_layers=False):
    source,output=Path(source),Path(output)
    if source.resolve()==output.resolve():raise ValueError('CAD export must be a separate file')
    root=ET.parse(str(source),ET.XMLParser(resolve_entities=False,no_network=True)).getroot()
    stats={'source':str(source), 'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
           'coordinates':'sheet millimetres; printed drawing scale retained'}
    scales={e.get('data-scale') for e in root.iter() if e.get('data-scale')}
    scale_source='data-scale'
    if not scales:
        # Standalone map/section generators use a printed title-block label
        # rather than Bonsai's data-scale. Require an exact, unqualified label:
        # mixed scales and the overview's qualified "1:1000*" stay on paper.
        scales={''.join(e.itertext()).strip() for e in root.iter(f'{{{SVG}}}text')
                if re.fullmatch(r'[\d.]+\s*:\s*[\d.]+',''.join(e.itertext()).strip())}
        scale_source='printed-scale-label'
    if len(scales)==1:
        match=re.fullmatch(r'([\d.]+)\s*:\s*([\d.]+)',next(iter(scales)))
        if match:
            stats['model_scale']=float(match[2])/float(match[1])
            stats['model_scale_source']=scale_source
    annotate_cad_source(root)
    stats['expanded_uses']=expand_uses(root)
    resolve_styles(root)
    # CAD importers may ignore display:none even after CSS has been resolved.
    # Drop hidden subtrees explicitly rather than accidentally exposing them.
    for e in list(root.iter()):
        if e is not root and (e.get('display')=='none' or e.get('opacity')=='0'):
            if e.getparent() is not None:e.getparent().remove(e)
    stats['text_runs']=flatten_text(root)
    stats['refined_sdk_hatch_strokes']=refine_cad_hatches(root)
    stats['expanded_patterns'],stats['pattern_paths']=expand_patterns(root)
    stats['expanded_markers'],stats['unresolved_source_markers']=expand_markers(root)
    flatten_viewports(root)
    stats['flattened_rounded_outlines']=flatten_rounded_outlines(root)
    stats['clipping']=clip_map_groups(root)
    backgrounds=remove_page_background(root)
    stats['removed_page_backgrounds']=backgrounds['page']
    stats['removed_layout_backgrounds']=backgrounds['layout']
    for e in list(root.iter()):
        if tag(e) in ('style','defs','metadata','script'):
            if e.getparent() is not None:e.getparent().remove(e)
        else:
            e.attrib.pop('id',None)
            if tag(e) in ('g','svg'):
                # All drawable descendants already carry their effective
                # presentation, including cloned marker contents. Drop stale
                # inherited resource references along with unused defaults.
                for key in INHERITED:e.attrib.pop(key,None)
    # Fail explicitly instead of silently publishing an unsupported clipping.
    unsupported=[tag(e) for e in root.iter() if e.get('clip-path','none')!='none' or e.get('mask','none')!='none']
    if unsupported:raise ValueError(f'CAD SVG still contains clipping/masks: {unsupported[:5]}')
    unresolved=[e.get(key) for e in root.iter() for key in ('fill','stroke')
                if 'url(' in e.get(key,'')]
    if unresolved:raise ValueError(f'CAD SVG still contains unsupported paint servers: {unresolved[:5]}')
    stats['channels'],stats['dimensions']=cad_metadata(root,wrap_layers=cad_layers)
    output.parent.mkdir(parents=True,exist_ok=True)
    ET.ElementTree(root).write(str(output),encoding='utf-8',xml_declaration=True)
    output.with_suffix('.json').write_text(json.dumps(stats,indent=2)+'\n')
    return stats


def export_dwg(source, output, qcad, *, include_model=True, model_scale=None):
    """Prepare SVG, import to DXF, assign CAD paint semantics, then save DWG."""
    from cad_dxf import finish_dxf, model_dxf
    source,output,qcad=Path(source).resolve(),Path(output).resolve(),Path(qcad).resolve()
    if model_scale is not None and (not math.isfinite(model_scale) or model_scale<=0):
        raise ValueError('Model scale must be finite and positive')
    if output.suffix.lower() not in ('.dwg','.dxf'):
        raise ValueError('CAD output must end in .dwg or .dxf')
    if source==output:raise ValueError('CAD export must be a separate file')
    if not (qcad/'svg2dwg').is_file() or not (qcad/'dwg2dwg').is_file():
        raise ValueError('--qcad must name the QCAD installation directory')
    output.parent.mkdir(parents=True,exist_ok=True)
    svg=output.with_suffix('.cad.svg')
    imported=output.with_suffix('.import.dxf')
    paper=output.with_suffix('.paper.dxf')
    finished=output.with_suffix('.cad.dxf') if output.suffix.lower()=='.dwg' else output
    stats=prepare(source,svg,cad_layers=True)
    with tempfile.TemporaryDirectory(prefix='qcad-export-') as settings:
        env=dict(os.environ,XDG_CONFIG_HOME=settings,XDG_CACHE_HOME=settings)
        def run(tool,*args):
            subprocess.run([str(qcad/tool),'-platform','offscreen','-f',*map(str,args)],
                           env=env,check=True)
        run('svg2dwg','-o',imported,svg)
        stats['cad_colours']=finish_dxf(imported,paper,metadata=stats)
        scale=model_scale if model_scale is not None else stats.get('model_scale')
        if scale:
            stats['sheet']=model_dxf(paper,finished,stats,scale,include_paper=True)
        else:
            finished.write_bytes(paper.read_bytes())
            stats['sheet']={'skipped':'No unique source drawing scale; retained paper millimetres and graphical dimensions'}
        if output.suffix.lower()=='.dwg':run('dwg2dwg','-o',output,finished)
        if include_model and scale:
            model_path=output.with_name(output.stem+'-model.dxf')
            stats['model']=model_dxf(paper,model_path,stats,scale)
            if output.suffix.lower()=='.dwg':
                run('dwg2dwg','-o',model_path.with_suffix('.dwg'),model_path)
        elif include_model:
            stats['model']={'skipped':'No unique source drawing scale; supply --model-scale'}
    stats['package']=str(package_cad(output,finished,stats))
    output.with_suffix('.export.json').write_text(json.dumps(stats,indent=2)+'\n')
    return stats


def package_cad(output,sheet_dxf,stats):
    """Keep relative image assets with the files when sharing the CAD export."""
    output,sheet_dxf=Path(output),Path(sheet_dxf)
    archive=output.with_name(output.stem+'-cad.zip')
    items={output.name:output,output.with_suffix('.dxf').name:sheet_dxf}
    if stats.get('model',{}).get('scale'):
        for suffix in ('.dxf','.dwg'):
            path=output.with_name(output.stem+'-model'+suffix)
            if path.exists():items[path.name]=path
    for name in stats.get('cad_colours',{}).get('image_assets',[]):
        relative=Path(name)
        if relative.is_absolute() or '..' in relative.parts:raise ValueError('CAD assets must have portable relative paths')
        items[name]=output.parent/relative
    sheet_description=('the complete sheet in real millimetres (1:1), with native dimensions, tables and title block'
                       if stats.get('sheet',{}).get('scale') else 'the complete sheet in paper millimetres')
    description=('CAD export\n\n'+output.name+' is '+sheet_description+'.\n'
                 'The -model file is the separate plan in real millimetres (1:1), when a drawing scale was supplied.\n'
                 'Keep cad_assets next to the drawings. DejaVu Sans and DejaVu Sans Condensed fonts are used.\n'
                 'Model dimensions are native CAD dimensions using definition points; they are not associated with wall objects.\n'
                 'Special dimension labels can have text overrides. Material stripe/curved hatching remains vector linework.\n')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as bundle:
        for name,path in items.items():bundle.write(path,name)
        bundle.writestr('README.txt',description)
    return archive


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path);parser.add_argument('output',type=Path)
    parser.add_argument('--qcad',type=Path,help='QCAD installation directory; required for DXF/DWG output')
    parser.add_argument('--no-model',action='store_true',help='Export the sheet only, without the separate 1:1 plan')
    parser.add_argument('--model-scale',type=float,help='Paper-to-model multiplier, e.g. 100 for a 1:100 source')
    args=parser.parse_args()
    if args.output.suffix.lower() in ('.dwg','.dxf'):
        if not args.qcad:parser.error('DXF/DWG output requires --qcad /path/to/qcad-directory')
        stats=export_dwg(args.source,args.output,args.qcad,include_model=not args.no_model,model_scale=args.model_scale)
    else:stats=prepare(args.source,args.output)
    summary={k:(len(v) if k in ('channels','dimensions') else v) for k,v in stats.items()}
    for key in ('model','sheet'):
        if key in summary:summary[key]={k:v for k,v in summary[key].items() if k!='measurements'}
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
