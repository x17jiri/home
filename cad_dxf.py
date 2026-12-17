"""Give QCAD's prepared SVG import foreground colours and background masks.

This is deliberately limited to the explicit, flattened SVG produced by
cad_export.py. White paint is masking paint; coloured materials remain RGB.
"""
from __future__ import annotations

import json
import hashlib
import math
from pathlib import Path
import re
import subprocess

import ezdxf
from ezdxf import bbox, path, transform
from shapely.geometry import LineString, Polygon, box
from shapely.ops import triangulate, unary_union


def polygons(geometry):
    if geometry.is_empty:
        return
    if geometry.geom_type == "Polygon":
        yield geometry
    elif hasattr(geometry, "geoms"):
        for part in geometry.geoms:
            yield from polygons(part)


def set_adaptive_foreground(entity):
    """Use canvas-aware ink for black paint and dark neutral annotation text."""
    rgb=entity.dxf.get('true_color')
    neutral_text=False
    if rgb is not None and entity.dxftype() in ('TEXT','MTEXT','ATTRIB','ATTDEF'):
        red,green,blue=(rgb>>16)&255,(rgb>>8)&255,rgb&255
        neutral_text=red==green==blue and red<=64
    if rgb!=0 and not neutral_text:return False
    entity.dxf.discard('true_color')
    entity.dxf.color=7
    return True


def page_background_handles(document, viewbox, scale=1.):
    """Find actual sheet-sized masking fills, regardless of SVG ancestry."""
    x,y,width,height=viewbox
    page=box(x*scale,-(y+height)*scale,(x+width)*scale,-y*scale)
    tolerance=max(width,height)*scale*1e-8
    handles=[]
    for e in document.modelspace().query('WIPEOUT HATCH'):
        if e.dxftype()=='HATCH':
            rgb=e.dxf.get('true_color')
            if (not e.dxf.solid_fill or e.transparency>0 or
                    not (rgb==0xFFFFFF or (rgb is None and e.dxf.color==7))):continue
        bounds=bbox.extents([e])
        if not bounds.has_data:continue
        if any(abs(a-b)>tolerance for a,b in zip(
                (bounds.extmin.x,bounds.extmin.y,bounds.extmax.x,bounds.extmax.y),page.bounds)):continue
        geometry=(Polygon([(p.x,p.y) for p in e.boundary_path_wcs()]) if e.dxftype()=='WIPEOUT'
                  else unary_union(list(masking_polygons(e))))
        if (geometry.is_valid and geometry.hausdorff_distance(page)<=tolerance and
                abs(geometry.area-page.area)<=tolerance*page.length):
            handles.append(e.dxf.handle)
    return handles


def masking_polygons(entity, tolerance=.015):
    """Convert filled boundaries or white stroke bands, preserving holes."""
    if entity.dxftype() == "HATCH":
        if not entity.dxf.solid_fill or entity.dxf.hatch_style != 0:
            raise ValueError("White masking requires a solid hatch with normal islands")
        geometry = Polygon()
        for boundary in path.from_hatch(entity):
            vertices = [(p.x, p.y) for p in boundary.flattening(tolerance)]
            if len(vertices)>1 and sum((a-b)**2 for a,b in zip(vertices[0],vertices[-1]))<1e-16:
                vertices[-1]=vertices[0]
            ring = Polygon(vertices)
            # The SVG importer also emits zero-area SOLID fills for unfilled
            # marker segments. They do not mask anything and need no wipeout.
            if ring.convex_hull.area <= 1e-12:
                continue
            if not ring.is_valid:
                raise ValueError(f"Invalid white hatch boundary: {entity.dxf.handle}")
            geometry = geometry.symmetric_difference(ring)
    elif entity.dxftype() == "LWPOLYLINE":
        # QCAD represents SVG strokes by constant-width polylines. Buffer only
        # the stroke, not its interior, including when the polyline is closed.
        if any(start or end for _, _, start, end, _ in entity.get_points()):
            raise ValueError("Variable-width white strokes are unsupported")
        width = entity.dxf.const_width
        if width <= 0:
            raise ValueError("White masking stroke must have an explicit width")
        vertices = [(p.x, p.y) for p in path.make_path(entity).flattening(tolerance)]
        geometry = LineString(vertices).buffer(width / 2, cap_style=2, join_style=2)
    else:
        raise ValueError(f"Unsupported white masking entity: {entity.dxftype()}")
    for polygon in polygons(geometry):
        if not polygon.interiors:
            yield polygon
            continue
        # WIPEOUT has one boundary. Split annular masks without covering their
        # holes (e.g. the chimney cutout), rather than filling the outer ring.
        for triangle in triangulate(polygon):
            for part in polygons(triangle.intersection(polygon)):
                if part.interiors:
                    raise ValueError("Unable to split a masking polygon with holes")
                if part.area > 1e-12:
                    yield part


CAD_APP = 'HOUSE_CAD'


def source_info(entity):
    if entity.has_xdata(CAD_APP):
        return [v for code,v in entity.get_xdata(CAD_APP) if code==1000]
    return ['model','','']


def attach_source(entity,record):
    entity.set_xdata(CAD_APP,[(1000,record.get('scope','model')),
                            (1000,record.get('dimension','')),
                            (1000,record.get('dimension_role',''))])


def set_paint_order(layout,handles):
    layout.set_redraw_order((handle,format(i+1,'X')) for i,handle in enumerate(handles))
    layout.entity_space.entities[:]=[layout.doc.entitydb[h] for h in handles]


def fit_view(document):
    layout=document.modelspace()
    extents=bbox.extents(layout,fast=True)
    if extents.has_data:
        low,high=extents.extmin,extents.extmax
        width,height=high.x-low.x,high.y-low.y
        for viewport in document.viewports:
            if viewport.dxf.name=='*Active':
                viewport.dxf.center=((low.x+high.x)/2,(low.y+high.y)/2)
                viewport.dxf.height=max(height*1.1,1.)
                viewport.dxf.aspect_ratio=max(width,1.)/max(height,1.)
        document.header['$LIMMIN']=(low.x,low.y)
        document.header['$LIMMAX']=(high.x,high.y)


def portable_images(document,source,output):
    """Use relative PNG assets instead of absolute SVG references."""
    count=0
    for image in document.modelspace().query('IMAGE'):
        definition=document.entitydb[image.dxf.image_def_handle]
        filename=Path(definition.dxf.filename)
        filename=filename if filename.is_absolute() else source.parent/filename
        if not filename.is_file() and filename.parent.name=='svg_images' and '.cad_' in filename.name:
            candidates=[p for p in filename.parent.glob(filename.name+'*') if p.is_file()]
            if len(candidates)==1:filename=candidates[0]
        if not filename.is_file():raise ValueError(f'Missing CAD image asset: {filename}')
        assets=output.parent/'cad_assets';assets.mkdir(exist_ok=True)
        digest=hashlib.sha256(filename.read_bytes()).hexdigest()[:16]
        target=assets/f'image-{digest}.png'
        if not target.exists():
            if filename.suffix.lower()=='.svg':
                # Preserve the source pixel size: changing it would require
                # changing IMAGE's per-pixel U/V vectors and clipping boundary.
                subprocess.run(['inkscape',str(filename),'--export-type=png',
                                '--export-filename='+str(target),
                                '--export-width='+str(int(definition.dxf.image_size.x)),
                                '--export-height='+str(int(definition.dxf.image_size.y))],
                               check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            else:
                from PIL import Image
                with Image.open(filename) as raster:raster.save(target)
        definition.dxf.filename=target.relative_to(output.parent).as_posix()
        count+=1
    return count


def cut_pattern_block(layout,entity,pattern,record):
    """Keep cut-marker dash lengths independent of viewer lineweight scaling.

    QCAD optionally multiplies native linetype lengths by pen weight. Section
    markers are graphical annotations; an editable block of explicit strokes
    preserves the SVG dash lengths and phase in every viewer and plot scale.
    """
    if not pattern or any(not math.isfinite(v) or v<0 for v in pattern) or sum(pattern)<=0:
        raise ValueError('Cut pattern must have finite nonnegative lengths and a positive period')
    if entity.dxftype()=='LINE':
        start,end=entity.dxf.start,entity.dxf.end
        width=record.get('stroke_width',.08)
    else:
        points=list(entity.get_points())
        if len(points)!=2 or entity.closed or any(p[4] for p in points):
            raise ValueError('Curved section cut patterns require explicit path handling')
        start,end=points[0][:2],points[1][:2]
        width=entity.dxf.const_width
    if width<=0:raise ValueError('Cut pattern needs an explicit stroke width')
    dx,dy=end[0]-start[0],end[1]-start[1]
    distance=math.hypot(dx,dy)
    name='HOUSE_CUT_'+entity.dxf.handle
    block=layout.doc.blocks.new(name)
    cursor=0.;index=0
    while cursor<distance-1e-9:
        size=pattern[index%len(pattern)]
        if index%2==0:
            end_at=min(distance,cursor+max(size,width if size==0 else size))
            block.add_lwpolyline([(cursor,0),(end_at,0)],
                dxfattribs={'const_width':width,'color':0,'layer':'0'})
        cursor+=size;index+=1
    attrs={k:entity.dxf.get(k) for k in ('layer','color','true_color','transparency') if entity.dxf.hasattr(k)}
    attrs['rotation']=math.degrees(math.atan2(dy,dx))
    result=layout.add_blockref(name,(start[0],start[1]),dxfattribs=attrs)
    attach_source(result,record)
    layout.delete_entity(entity)
    return result


def finish_dxf(source, output, *, metadata=None):
    """Write a separate DXF with native WIPEOUTs in the original paint order."""
    source, output = Path(source), Path(output)
    if source.resolve() == output.resolve():
        raise ValueError("CAD colour correction must write a separate file")
    document = ezdxf.readfile(source)
    layout = document.modelspace()
    if CAD_APP not in document.appids:document.appids.new(CAD_APP)
    metadata=metadata or {}
    channels=metadata.get('channels',{})
    original = list(layout.entities_in_redraw_order())
    order = []
    stats = {"foreground_entities": 0, "masked_entities": 0, "wipeouts": 0,
             "coloured_entities": 0,'dashed_strokes':0,'portable_images':0,
             'geometric_cut_patterns':0,'transparent_entities':0}
    patterns={}
    for entity in original:
        record=channels.get(entity.dxf.layer.upper(),{})
        if channels and not record:
            raise ValueError(f'QCAD did not preserve the source layer channel: {entity.dxf.layer}')
        layer=record.get('layer',entity.dxf.layer)
        if layer not in document.layers:document.layers.new(layer)
        entity.dxf.layer=layer
        if channels:attach_source(entity,record)
        # QCAD's SVG importer discards fill/stroke opacity. A source channel
        # can contain a fill and an outline, so recover each paint separately
        # rather than making a solid outline translucent with its fill.
        paint=('image' if entity.dxftype()=='IMAGE' else
               'fill' if entity.dxftype() in ('HATCH','SOLID','TRACE','TEXT','MTEXT','ATTRIB','ATTDEF') else 'stroke')
        if paint+'_opacity' in record:
            entity.transparency=1.-record[paint+'_opacity']
        if entity.transparency>0:stats['transparent_entities']+=1
        rgb = entity.dxf.get("true_color")
        is_white = rgb == 0xFFFFFF or (rgb is None and entity.dxf.color == 7)
        if is_white and entity.transparency<=0:
            for polygon in masking_polygons(entity):
                wipeout = layout.add_wipeout(list(polygon.exterior.coords),
                                            dxfattribs={"layer": entity.dxf.layer})
                # set_masking_area() in ezdxf currently resets common DXF
                # attributes; assign the semantic layer after constructing it.
                wipeout.dxf.layer=layer
                if channels:attach_source(wipeout,record)
                order.append(wipeout.dxf.handle)
                stats["wipeouts"] += 1
            layout.delete_entity(entity)
            stats["masked_entities"] += 1
        else:
            if is_white:
                # Translucent white is painted tint, not an opaque WIPEOUT;
                # keep it explicitly white on either CAD canvas colour.
                entity.dxf.true_color=0xFFFFFF
            if set_adaptive_foreground(entity):
                stats["foreground_entities"] += 1
            elif rgb is not None:
                stats["coloured_entities"] += 1
            if record.get('dash') and entity.dxftype() in ('LINE','LWPOLYLINE'):
                pattern=tuple(record['dash'])
                if layer=='Cut_lines':
                    entity=cut_pattern_block(layout,entity,pattern,record)
                    stats['geometric_cut_patterns']+=1
                    stats['dashed_strokes']+=1
                    order.append(entity.dxf.handle)
                    continue
                if pattern not in patterns:
                    name=f'SVG_DASH_{len(patterns)+1}'
                    if name not in document.linetypes:
                        document.linetypes.new(name,dxfattribs={
                            'description':'Source SVG stroke pattern',
                            'pattern':[sum(pattern),*[v if i%2==0 else -v for i,v in enumerate(pattern)]]})
                    patterns[pattern]=name
                width=entity.dxf.get('const_width',.1)
                if entity.dxftype()=='LWPOLYLINE':
                    if any(a or b for _,_,a,b,_ in entity.get_points()):
                        raise ValueError('Variable-width dashed polyline cannot be converted safely')
                    points=list(entity.get_points())
                    if len(points)==2 and not any(p[4] for p in points) and not entity.closed:
                        original_entity=entity
                        attrs={k:entity.dxf.get(k) for k in ('layer','color','true_color','transparency') if entity.dxf.hasattr(k)}
                        entity=layout.add_line(points[0][:2],points[1][:2],dxfattribs=attrs)
                        if channels:attach_source(entity,record)
                        layout.delete_entity(original_entity)
                    else:
                        entity.dxf.const_width=0
                        entity.dxf.flags|=128
                entity.dxf.linetype=patterns[pattern]
                weights=(0,5,9,13,15,18,20,25,30,35,40,50,53,60,70,80,90,100,106,120,140,158,200,211)
                entity.dxf.lineweight=min(weights,key=lambda v:abs(v-width*100))
                stats['dashed_strokes']+=1
            order.append(entity.dxf.handle)
    # New masks are appended to modelspace by the library. Explicit sort order
    # puts each one at its old fill/stroke position, not above the whole sheet.
    # QCAD's reader can fall back to physical entity order for WIPEOUTs.
    # Keep that order identical to SORTENTSTABLE as well as recording the
    # standard table for other CAD readers.
    set_paint_order(layout,order)
    for layer_entry in list(document.layers):
        if layer_entry.dxf.name.upper() in channels:document.layers.remove(layer_entry.dxf.name)
    fit_view(document)
    document.header["$INSUNITS"] = 4  # sheet millimetres, not full-size model
    document.set_raster_variables(frame=0, quality=1, units="mm")
    document.set_wipeout_variables(frame=0)
    output.parent.mkdir(parents=True, exist_ok=True)
    stats['portable_images']=portable_images(document,source,output)
    stats['image_assets']=sorted({document.entitydb[e.dxf.image_def_handle].dxf.filename
                                 for e in layout.query('IMAGE')})
    stats['layers']=sorted({e.dxf.layer for e in layout})
    document.saveas(output)
    output.with_name(output.name + ".json").write_text(json.dumps(stats, indent=2) + "\n")
    return stats


def model_dxf(source,output,metadata,scale,*,include_paper=False):
    """Export native dimensions and geometry in real millimetres.

    Native dimensions use source dimension baselines. Existing extension
    lines remain graphical; their wall-object associations are not inferred.
    include_paper keeps the tables, title and title block, scaled together
    with the plan so a complete sheet can also have live 1:1 dimensions.
    """
    if not math.isfinite(scale) or scale<=0:raise ValueError('Model scale must be positive')
    source,output=Path(source),Path(output)
    if source.resolve()==output.resolve():raise ValueError('Model output must be separate from the sheet')
    document=ezdxf.readfile(source);layout=document.modelspace()
    definitions={d['id']:d for d in metadata.get('dimensions',[])}
    values={}
    for entity in list(layout):
        scope,identifier,role=source_info(entity)[:3]
        if scope=='paper' and not include_paper:layout.delete_entity(entity);continue
        if identifier in definitions and role=='value' and entity.dxftype()=='TEXT':
            if identifier in values:raise ValueError(f'Multiple primary dimension labels: {identifier}')
            values[identifier]={'text':entity.dxf.text,'height':entity.dxf.height,
                                'position':tuple(entity.dxf.align_point if entity.dxf.halign else entity.dxf.insert),
                                'rotation':entity.dxf.rotation,'style':entity.dxf.style}
    eligible={identifier for identifier in definitions if identifier in values}
    def label_key(text,position,height,rotation):
        return (text,round(position[0],5),round(position[1],5),round(height,5),round(rotation%360,4))
    primary_keys={label_key(v['text'],v['position'],v['height'],v['rotation']):i for i,v in values.items() if i in eligible}
    duplicates=0
    for entity in layout.query('TEXT'):
        _,identifier,role=source_info(entity)[:3]
        if identifier or entity.dxf.layer!='Dimensions':continue
        position=entity.dxf.align_point if entity.dxf.halign else entity.dxf.insert
        match=primary_keys.get(label_key(entity.dxf.text,position,entity.dxf.height,entity.dxf.rotation))
        if match:
            attach_source(entity,{'dimension':match,'dimension_role':'geometry'})
            duplicates+=1
    # Preserve the dimension's original paint position for its native
    # replacement, particularly where a text background masks nearby lines.
    sequence=[];seen=set()
    for entity in layout.entities_in_redraw_order():
        _,identifier,role=source_info(entity)[:3]
        if identifier in eligible and role in ('baseline','geometry','value'):
            if identifier not in seen:sequence.append(('dimension',identifier));seen.add(identifier)
        else:sequence.append(('entity',entity.dxf.handle))
    for entity in list(layout):
        _,identifier,role=source_info(entity)[:3]
        if identifier in eligible and role in ('baseline','geometry','value'):layout.delete_entity(entity)
    # Uniformly scale geometry and lettering. Native linetype lengths are in
    # model coordinates, so their scale must follow the geometry as well.
    report=transform.scale_uniform(layout,scale)
    if len(report):raise ValueError(f'Unsupported model scaling: {list(report)}')
    for entity in layout:
        if entity.dxf.get('linetype','BYLAYER').upper().startswith('SVG_DASH_'):
            entity.dxf.ltscale=entity.dxf.ltscale*scale
    dimensions={};measurements=[];styles={};dimension_masks={}
    for identifier in sorted(eligible):
        definition,value=definitions[identifier],values[identifier]
        a=[v*scale for v in definition['p1']];b=[v*scale for v in definition['p2']]
        if (b[0]-a[0],b[1]-a[1])<(0.,0.):a,b=b,a
        angle=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
        measured=math.dist(a,b)
        label=value['text'].strip()
        numeric=float(label.replace(',','.')) if re.fullmatch(r'\d+(?:[,.]\d+)?',label) else None
        dynamic_text=numeric is not None and abs(numeric-measured)<.6
        text='<>' if dynamic_text else label
        family,italic,bold=document.styles.get(value['style']).get_extended_font_data()
        if family:
            # QCAD can still use its stroke-font fallback for a native
            # dimension despite correct DIMSTYLE/HEADER text-style references.
            # Standard MTEXT font formatting fixes that while retaining the
            # live <> measurement substitution (not a fixed numeric label).
            if any(c in family for c in '\\{};|'):raise ValueError('Unsafe dimension font family')
            text='{\\f'+family+f'|b{int(bold)}|i{int(italic)};'+text+'}'
        r=math.radians(value['rotation'])
        location=(value['position'][0]*scale-math.sin(r)*value['height']*scale/2,
                  value['position'][1]*scale+math.cos(r)*value['height']*scale/2)
        highlight=bool(definition.get('highlight'))
        style_key=(value['style'],value['height'],highlight)
        if style_key not in styles:
            style_name=f'HOUSE_DIM_{len(styles)+1}'
            # QCAD honours the named DIMSTYLE reliably; per-entity font
            # overrides on Standard can fall back to its SHX stroke font.
            document.dimstyles.new(style_name,dxfattribs={
                'dimtxt':value['height']*scale,'dimtxsty':value['style'],
                # QCAD also uses DIMASZ for architectural end marks. Leaving
                # it at the 2.5-unit default makes the ticks disappear in a
                # full-size model even when DIMTSZ and cached ticks are right.
                'dimtsz':.65*scale,'dimasz':1.3*scale,'dimtad':0,'dimgap':.25*scale,
                'dimse1':1,'dimse2':1,'dimdec':0,'dimzin':8,
                'dimtfill':1 if highlight else 0,
                'dimclrd':7,'dimclre':7,'dimclrt':7,'dimlwd':9})
            styles[style_key]=style_name
        dim=layout.add_linear_dim(base=a,p1=a,p2=b,angle=angle,location=location,
            text=text,text_rotation=value['rotation'],dxfattribs={'layer':'Dimensions','color':7},
            dimstyle=styles[style_key])
        dim.render()
        attach_source(dim.dimension,{'dimension':identifier,'dimension_role':'native'})
        dimensions[identifier]=dim.dimension.dxf.handle
        if highlight:
            # QCAD does not consistently paint DIMTFILL behind rich native
            # dimension text. Retain the source's clearing as an explicit
            # background mask at the manually placed label, as well as the
            # standard native background setting for other CAD readers.
            text_width=len(label)*value['height']*scale*.8
            if family:
                from cad_export import font_metrics
                font=font_metrics(family,'bold' if bold else 'normal',
                                  'italic' if italic else 'normal')[3]
                cap=font.getbbox('H');cap_height=cap[3]-cap[1]
                text_width=font.getlength(label)*value['height']*scale/cap_height
            half_width=text_width/2+.25*scale
            half_height=value['height']*scale/2+.25*scale
            corners=[(location[0]+math.cos(r)*x-math.sin(r)*y,
                      location[1]+math.sin(r)*x+math.cos(r)*y)
                     for x,y in [(-half_width,-half_height),(half_width,-half_height),
                                 (half_width,half_height),(-half_width,half_height)]]
            mask=layout.add_wipeout(corners)
            mask.dxf.layer='Dimensions'
            attach_source(mask,{'dimension':identifier,'dimension_role':'highlight-background'})
            dimension_masks[identifier]=mask.dxf.handle
        measurements.append({'id':identifier,'source_label':label,
                             'measurement_mm':measured,'dynamic_text':dynamic_text})
    order=[]
    for kind,value in sequence:
        if kind=='dimension':
            if value in dimension_masks:order.append(dimension_masks[value])
            order.append(dimensions[value])
        else:order.append(value)
    set_paint_order(layout,order)
    if styles:
        # QCAD also reads drawing-wide dimension defaults. Keep the active
        # style/header and Standard fallback aligned with the named styles.
        active=next(iter(styles.values()))
        settings=document.dimstyles.get(active).dxf.all_existing_dxf_attribs()
        for key,value in settings.items():
            if key.startswith('dim'):
                document.dimstyles.get('Standard').dxf.set(key,value)
                header='$'+key.upper()
                if header in document.header:document.header[header]=value
        document.header['$DIMSTYLE']=active
    document.header['$INSUNITS']=4
    fit_view(document)
    output.parent.mkdir(parents=True,exist_ok=True)
    document.saveas(output)
    stats={'scale':scale,'native_dimensions':len(dimensions),'measurements':measurements,
           'native_dimension_backgrounds':len(dimension_masks),
           'duplicate_dimension_labels_removed':duplicates,
           'dimension_associativity':'definition points; no inferred wall-object association',
           'scope':('complete sheet; tables, title and title block retained at the same scale'
                    if include_paper else 'model geometry only; sheet title, legends and title block omitted')}
    output.with_name(output.name+'.json').write_text(json.dumps(stats,indent=2)+'\n')
    return stats
