"""CAD export invariants: cascade, clipping, marker placement and source safety."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from lxml import etree as ET
from shapely.geometry import LineString, Point, Polygon, box

from cad_export import SVG, matrix, paths, prepare, transform_geometry


class CadExportTests(unittest.TestCase):
    def convert(self, body):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        source=Path(directory.name)/'input.svg'
        output=Path(directory.name)/'cad.svg'
        source.write_text(f'<svg xmlns="{SVG}" width="100mm" height="100mm" viewBox="0 0 100 100">{body}</svg>')
        digest=hashlib.sha256(source.read_bytes()).digest()
        stats=prepare(source,output)
        self.assertEqual(digest,hashlib.sha256(source.read_bytes()).digest())
        return ET.parse(str(output)).getroot(),stats

    def test_css_and_zero_parent_text_are_resolved(self):
        root,_=self.convert('''<style>
            .label {font-size:3px !important;fill:blue}
            g .shape {stroke:red;fill:none;stroke-width:.2}
            </style><g><path class="shape" d="M0 0L10 0"/>
            <text style="font-size:0"><tspan class="label" style="font-size:9px">0.01</tspan></text></g>''')
        span=next(e for e in root.iter(f'{{{SVG}}}text') if e.text=='0.01')
        self.assertEqual(float(span.get('font-size')),3)
        self.assertEqual(span.get('fill'),'blue')
        line=root.find(f'.//{{{SVG}}}path')
        self.assertEqual(line.get('stroke'),'red')
        self.assertFalse(any(e.get('class') or e.get('style') for e in root.iter()))

    def test_multiline_text_offsets_remain_in_font_units(self):
        root,_=self.convert('''<text font-family="DejaVu Sans" font-size="2" transform="translate(10,20)">
            <tspan x="0" y="0" dy="0em">Hydro-</tspan>
            <tspan x="0" y="0" dy="1em">box</tspan></text>''')
        texts=list(root.iter(f'{{{SVG}}}text'))
        self.assertEqual([e.text for e in texts],['Hydro-','box'])
        self.assertAlmostEqual(float(texts[1].get('y'))-float(texts[0].get('y')),2.)
        self.assertFalse(any(e.get('dy') for e in texts))

    def test_hatch_strokes_are_clipped_around_hole(self):
        root,stats=self.convert('''<defs><pattern id="h" width="1" height="1" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="1" y2="1" stroke="black" stroke-width=".1"/>
            </pattern></defs><path fill="url(#h)" fill-rule="evenodd" stroke="none"
            d="M0 0H4V4H0Z M1 1H3V3H1Z"/>''')
        expected=box(0,0,4,4).difference(box(1,1,3,3))
        found=0
        for e in root.iter(f'{{{SVG}}}path'):
            if e.get('stroke')=='none':continue
            for p in paths(e):
                g=LineString(p)
                self.assertLess(g.difference(expected.buffer(1e-8)).length,1e-8)
                found+=1
        self.assertGreater(found,4)
        self.assertEqual(stats['expanded_patterns'],1)

    def test_sdk_hatch_is_fine_and_outline_is_unchanged(self):
        root,stats=self.convert('''<defs><pattern id="sheet-1-drywall-diagonal1" width="1" height="1" patternUnits="userSpaceOnUse">
            <rect width="1" height="1" fill="white"/><line x1="0" y1="0" x2="0" y2="1" stroke="black" stroke-width=".25"/>
            </pattern></defs><rect x="0" y="0" width="5" height="1" fill="url(#sheet-1-drywall-diagonal1)" stroke="black" stroke-width=".18"/>''')
        widths=[float(e.get('stroke-width')) for e in root.iter(f'{{{SVG}}}path') if e.get('stroke')=='black']
        self.assertTrue(widths)
        self.assertTrue(all(abs(v-.05)<1e-10 for v in widths))
        outline=next(e for e in root.iter(f'{{{SVG}}}rect') if e.get('fill')=='none')
        self.assertAlmostEqual(float(outline.get('stroke-width')),.18)
        self.assertEqual(stats['refined_sdk_hatch_strokes'],1)

    def test_roof_hatch_respects_explicit_clip_and_hole(self):
        root,stats=self.convert('''<defs>
            <pattern id="roof" width="1" height="1" patternUnits="userSpaceOnUse">
            <rect width="1" height="1" fill="white"/>
            <line x1="0" y1="0" x2="1" y2="1" stroke="black" stroke-width=".1"/></pattern>
            <clipPath id="top" clipPathUnits="userSpaceOnUse" transform="translate(1 0)">
            <path clip-rule="evenodd" d="M0 0H4V4H0Z M1 1H3V3H1Z"/></clipPath>
            </defs><rect width="10" height="10" fill="url(#roof)" stroke="none" clip-path="url(#top)"/>''')
        expected=box(1,0,5,4).difference(box(2,1,4,3))
        strokes=[]
        for e in root.iter(f'{{{SVG}}}path'):
            for p in paths(e):
                if e.get('stroke')!='none':strokes.append(LineString(p))
        self.assertTrue(strokes)
        for stroke in strokes:self.assertLess(stroke.difference(expected.buffer(1e-7)).length,1e-6)
        self.assertEqual(stats['expanded_patterns'],1)
        self.assertFalse(any(e.get('clip-path','none')!='none' for e in root.iter()))

    def test_marker_tip_remains_at_line_endpoint(self):
        root,stats=self.convert('''<defs><marker id="a" markerUnits="userSpaceOnUse"
            markerWidth="10" markerHeight="10" viewBox="0 0 10 10" refX="10" refY="5" orient="auto">
            <path d="M0 0L10 5L0 10Z" fill="black"/></marker></defs>
            <line x1="10" y1="20" x2="10" y2="40" stroke="black" marker-end="url(#a)"/>''')
        groups=list(root.iter(f'{{{SVG}}}g'))
        marker=next(g for g in groups if g.get('transform'))
        triangle=marker.find(f'{{{SVG}}}path')
        g=transform_geometry(LineString(paths(triangle)[0]),matrix(marker.get('transform')))
        self.assertLess(g.distance(Point(10,40)),1e-8)
        self.assertEqual(stats['expanded_markers'],1)
        self.assertFalse(any(e.get('marker-end') for e in root.iter()))

    def test_missing_source_marker_does_not_remove_its_stroke(self):
        root,stats=self.convert('<line x1="0" y1="0" x2="5" y2="0" stroke="black" marker-end="url(#absent)"/>')
        self.assertEqual(stats['unresolved_source_markers'],['absent'])
        line=next(root.iter(f'{{{SVG}}}line'))
        self.assertEqual(line.get('stroke'),'black')
        self.assertIsNone(line.get('marker-end'))

    def test_use_geometry_and_nested_viewport_keep_position(self):
        root,stats=self.convert('''<defs><path id="p" d="M0 0L2 0" fill="none" stroke="blue"/></defs>
            <svg x="10" y="20" width="20" height="20" viewBox="0 0 10 10">
            <use href="#p" x="3" y="4"/></svg>''')
        line=next(root.iter(f'{{{SVG}}}path'))
        m=matrix()
        for parent in reversed(list(line.iterancestors())):m=m@matrix(parent.get('transform'))
        g=transform_geometry(LineString(paths(line)[0]),m)
        self.assertEqual(tuple(g.coords[0]),(16,28))
        self.assertEqual(tuple(g.coords[-1]),(20,28))
        self.assertEqual(stats['expanded_uses'],1)

    def test_refuses_overwriting_original(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'source.svg';path.write_text('original')
            with self.assertRaisesRegex(ValueError,'separate file'):prepare(path,path)
            self.assertEqual(path.read_text(),'original')

    def test_printed_scale_requires_one_unqualified_value(self):
        _,stats=self.convert('<text font-size="2">1:200</text>')
        self.assertEqual(stats['model_scale'],200)
        self.assertEqual(stats['model_scale_source'],'printed-scale-label')
        for labels in ('1:1000*','1:100 / 1:50'):
            _,stats=self.convert(f'<text font-size="2">{labels}</text>')
            self.assertNotIn('model_scale',stats)
        _,stats=self.convert('<text font-size="2">1:100</text><text font-size="2">1:50</text>')
        self.assertNotIn('model_scale',stats)

    def test_fill_stroke_and_nested_text_opacity_survive_preparation(self):
        _,stats=self.convert('''<g opacity="50%">
            <rect width="4" height="4" fill="red" fill-opacity="80%" stroke="blue" stroke-opacity="60%"/>
            <text x="5" y="2" font-size="1" opacity=".5">Text</text>
            <text x="5" y="4" font-size="1" opacity=".5"><tspan opacity=".5"><tspan opacity=".5">Nested</tspan></tspan></text>
            </g>''')
        records=list(stats['channels'].values())
        self.assertAlmostEqual(records[0]['fill_opacity'],.4)
        self.assertAlmostEqual(records[0]['stroke_opacity'],.3)
        self.assertAlmostEqual(records[1]['fill_opacity'],.25)
        self.assertAlmostEqual(records[2]['fill_opacity'],.0625)

    def test_map_frame_clips_stroke_thickness_and_keeps_inside_text(self):
        root,stats=self.convert('''<defs><clipPath id="frame"><rect width="4" height="4"/></clipPath></defs>
            <g transform="translate(10 5)" clip-path="url(#frame)">
            <line x1="-1" y1="2" x2="5" y2="2" fill="none" stroke="red" stroke-width="1"/>
            <text x=".5" y="1" font-size=".4">OK</text>
            <text x="8" y="1" font-size=".4">OUTSIDE</text></g>''')
        self.assertEqual(stats['clipping']['regions'],1)
        self.assertEqual([e.text for e in root.iter(f'{{{SVG}}}text')],['OK'])
        shape=next(e for e in root.iter(f'{{{SVG}}}path') if e.get('fill')=='red')
        polygon=Polygon(paths(shape)[0])
        self.assertEqual(polygon.bounds,(0,1.5,4,2.5))
        m=matrix()
        for parent in reversed(list(shape.iterancestors())):m=m@matrix(parent.get('transform'))
        self.assertEqual(transform_geometry(polygon,m).bounds,(10,6.5,14,7.5))
        self.assertFalse(any(e.get('clip-path','none')!='none' for e in root.iter()))

    def test_only_partially_clipped_text_is_outlined(self):
        root,stats=self.convert('''<defs><clipPath id="frame"><rect width="4" height="4"/></clipPath></defs>
            <g clip-path="url(#frame)"><text x="3.5" y="2" font-size="2">H</text>
            <text x=".5" y="3" font-size=".5">Keep</text></g>''')
        self.assertEqual(stats['clipping']['outlined_texts'],1)
        self.assertEqual([e.text for e in root.iter(f'{{{SVG}}}text')],['Keep'])
        outlined=[p for e in root.iter(f'{{{SVG}}}path') for p in paths(e)]
        self.assertTrue(outlined)
        self.assertTrue(all(0<=x<=4 and 0<=y<=4 for p in outlined for x,y in p))

    def test_publication_selects_only_issued_sheets(self):
        from cad_publish import issued_drawings
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);src=folder/'part'/'src';src.mkdir(parents=True)
            (src/'Drawing.svg').write_text('drawing');(src.parent/'Drawing.pdf').write_bytes(b'pdf')
            (src/'Report illustration.svg').write_text('illustration')
            (src/'assets').mkdir();(src/'assets'/'logo.svg').write_text('logo')
            self.assertEqual(issued_drawings(folder),[src/'Drawing.svg'])

    def test_adjacent_semantic_runs_share_channels_without_reordering(self):
        from cad_export import cad_metadata
        root=ET.fromstring(f'''<svg xmlns="{SVG}">
            <path d="M0 0H1" data-cad-layer="Walls"/>
            <path d="M1 0H2" data-cad-layer="Walls"/>
            <path d="M2 0H3" data-cad-layer="Doors"/>
            <path d="M3 0H4" data-cad-layer="Walls"/>
            </svg>''')
        channels,_=cad_metadata(root,wrap_layers=True)
        self.assertEqual(len(channels),3)
        self.assertEqual(len(root[0]),2)
        self.assertEqual([e.get('d') for e in root.iter(f'{{{SVG}}}path')],
                         ['M0 0H1','M1 0H2','M2 0H3','M3 0H4'])

    def test_only_plain_sheet_background_is_removed(self):
        root,stats=self.convert('''<rect width="100" height="100" fill="white"/>
            <rect x="10" y="10" width="20" height="10" fill="white"/>
            <rect width="100" height="100" fill="#eeeeee"/>''')
        self.assertEqual(stats['removed_page_backgrounds'],1)
        self.assertEqual(len(list(root.iter(f'{{{SVG}}}rect'))),2)

    def test_layout_backgrounds_removed_but_borders_and_drawing_masks_remain(self):
        root,stats=self.convert('''<rect width="100" height="100" fill="white" stroke="black"/>
            <g class="right-side-panel">
              <rect class="right-side-panel-background" x="60" width="40" height="80" fill="white"/>
              <rect class="right-panel-table-outline" x="62" y="2" width="36" height="30" fill="white" stroke="black"/>
              <rect class="material-legend-swatch" x="64" y="4" width="5" height="5" fill="white"/>
            </g>
            <g class="drawing-title-block" transform="translate(60,80)">
              <rect width="40" height="20" fill="white" stroke="black"/>
              <g><rect width="2" height="2" fill="white"/></g>
            </g>
            <g class="IfcDoor"><rect width="10" height="2" fill="white"/></g>
            <g class="dimension-overlays"><rect width="4" height="2" fill="white"/></g>
            <rect class="right-panel-table-outline" width="3" height="3" fill="#eeeeee"/>
            <rect class="right-panel-table-outline" width="3" height="3" fill="white" fill-opacity=".5"/>''')
        self.assertEqual(stats['removed_page_backgrounds'],1)
        self.assertEqual(stats['removed_layout_backgrounds'],3)
        rects=list(root.iter(f'{{{SVG}}}rect'))
        self.assertEqual(sum(e.get('fill')=='none' and e.get('stroke')=='black' for e in rects),3)
        self.assertEqual(sum(e.get('fill')=='white' and e.get('fill-opacity','1')=='1' for e in rects),4)
        self.assertEqual(sum(e.get('fill')=='#eeeeee' for e in rects),1)

    def test_nested_sheet_background_removed_but_smaller_viewport_mask_kept(self):
        root,stats=self.convert('''<rect width="100" height="100" fill="white"/>
            <svg x="0" y="0" width="100" height="100" viewBox="0 0 100 100">
              <rect width="100" height="100" fill="white"/>
              <svg x="10" y="10" width="80" height="80" viewBox="0 0 100 100">
                <rect width="100" height="100" fill="white"/>
              </svg>
            </svg>
            <g class="IfcWall"><rect width="100" height="100" fill="white"/></g>''')
        self.assertEqual(stats['removed_page_backgrounds'],2)
        self.assertEqual(len(list(root.iter(f'{{{SVG}}}rect'))),2)

    def test_nested_scaled_sheet_background_removed(self):
        root,stats=self.convert('''<svg width="100" height="100" viewBox="0 0 200 200">
              <rect width="200" height="200" fill="white" stroke="black"/>
            </svg>''')
        self.assertEqual(stats['removed_page_backgrounds'],1)
        rect=next(root.iter(f'{{{SVG}}}rect'))
        self.assertEqual(rect.get('fill'),'none')
        self.assertEqual(rect.get('stroke'),'black')

    def test_saved_dxf_page_check_distinguishes_full_masks_from_outlines(self):
        import ezdxf
        from cad_dxf import page_background_handles
        d=ezdxf.new();m=d.modelspace()
        page=m.add_wipeout([(0,0),(100,0),(100,-100),(0,-100)])
        m.add_wipeout([(10,-10),(20,-10),(20,-20),(10,-20)])
        m.add_lwpolyline([(0,0),(100,0),(100,-100),(0,-100)],close=True)
        tint=m.add_hatch(color=7);tint.paths.add_polyline_path([(0,0),(100,0),(100,-100),(0,-100)],is_closed=True)
        tint.transparency=.5
        frame=m.add_hatch(color=7)
        frame.paths.add_polyline_path([(0,0),(100,0),(100,-100),(0,-100)],is_closed=True)
        frame.paths.add_polyline_path([(1,-1),(99,-1),(99,-99),(1,-99)],is_closed=True)
        solid=m.add_hatch(color=7);solid.paths.add_polyline_path([(0,0),(100,0),(100,-100),(0,-100)],is_closed=True)
        self.assertEqual(set(page_background_handles(d,[0,0,100,100])),{page.dxf.handle,solid.dxf.handle})

    def test_rotated_rounded_outline_keeps_transparent_interior_and_round_corners(self):
        root,stats=self.convert('''<g transform="rotate(40) scale(.05 .0555555556)">
            <rect x="-51" y="-24" width="102" height="135" rx="13" fill="none" stroke="#202020" stroke-width="2.4"/>
            <rect width="20" height="20" rx="2" fill="red" stroke="black"/>
            </g>''')
        self.assertEqual(stats['flattened_rounded_outlines'],1)
        outline=next(root.iter(f'{{{SVG}}}polygon'))
        self.assertEqual(outline.get('fill'),'none')
        self.assertEqual(outline.get('stroke'),'#202020')
        p=Polygon(paths(outline)[0])
        self.assertTrue(p.is_valid)
        self.assertEqual(p.bounds,(-51.,-24.,51.,111.))
        self.assertLess(abs(p.area-(102*135-(4-3.141592653589793)*13**2)),10)
        self.assertEqual(len(list(root.iter(f'{{{SVG}}}rect'))),1)

    def test_dark_neutral_text_uses_foreground_but_coloured_text_and_materials_keep_rgb(self):
        import ezdxf
        from cad_dxf import finish_dxf
        with tempfile.TemporaryDirectory() as directory:
            source=Path(directory)/'source.dxf';output=Path(directory)/'output.dxf'
            d=ezdxf.new();m=d.modelspace()
            for label,rgb in (('Legend',0x222222),('Note',0x333333),('Height',0xD94B9B),('Equipment',0x007F87)):
                m.add_text(label,dxfattribs={'true_color':rgb})
            material=m.add_hatch(dxfattribs={'true_color':0x222222})
            material.paths.add_polyline_path([(0,0),(2,0),(2,2),(0,2)],is_closed=True)
            d.saveas(source);stats=finish_dxf(source,output)
            result=ezdxf.readfile(output);texts={e.dxf.text:e for e in result.modelspace().query('TEXT')}
            for label in ('Legend','Note'):
                self.assertEqual(texts[label].dxf.color,7)
                self.assertIsNone(texts[label].dxf.get('true_color'))
            self.assertEqual(texts['Height'].dxf.true_color,0xD94B9B)
            self.assertEqual(texts['Equipment'].dxf.true_color,0x007F87)
            self.assertEqual(result.modelspace().query('HATCH')[0].dxf.true_color,0x222222)
            self.assertEqual(stats['foreground_entities'],2)

    def test_source_layers_dimensions_and_dash_metadata_survive_preparation(self):
        root,stats=self.convert('''<svg data-scale="1:100" viewBox="0 0 100 100" width="100" height="100">
            <g class="IfcWall"><path d="M0 0H10" stroke="black" fill="none"/></g>
            <g class="dimension-overlays"><line class="GlobalId-a IfcAnnotation PredefinedType-DIMENSION fill-bg"
              x1="0" y1="10" x2="10" y2="10"/><text x="5" y="9" font-size="2">1000</text></g>
            <path d="M0 20H10" stroke="black" fill="none" stroke-dasharray="8 2 .3 2"/>
            <g class="right-side-panel"><text x="50" y="50" font-size="2">Legend</text></g></svg>''')
        self.assertEqual(stats['model_scale'],100)
        self.assertEqual(len(stats['dimensions']),1)
        self.assertEqual(stats['dimensions'][0]['p2'],[10,-10])
        self.assertTrue(stats['dimensions'][0]['highlight'])
        records=list(stats['channels'].values())
        self.assertIn('Walls',[r['layer'] for r in records])
        self.assertIn('paper',[r['scope'] for r in records])
        self.assertEqual(next(r['dash'] for r in records if 'dash' in r),[8,2,.3,2])

    def test_transport_layers_preserve_order_and_dimension_markers(self):
        from cad_export import INKSCAPE
        with tempfile.TemporaryDirectory() as directory:
            source=Path(directory)/'input.svg';output=Path(directory)/'cad.svg'
            source.write_text(f'''<svg xmlns="{SVG}" width="100mm" height="100mm" viewBox="0 0 100 100">
              <defs><marker id="tick" markerUnits="userSpaceOnUse" markerWidth="2" markerHeight="2"
                refX="1" refY="1"><path d="M0 0L2 2" stroke="black"/></marker></defs>
              <g class="dimension-overlays"><line class="GlobalId-a PredefinedType-DIMENSION"
                x1="1" y1="10" x2="11" y2="10" marker-end="url(#tick)"/>
                <text x="6" y="9" font-size="2">1000</text></g>
              <g class="right-side-panel"><g class="IfcWall"><path d="M50 0H60"/></g></g>
              <g class="construction-assemblies"><text x="0" y="80" font-size="2">Skladba 1</text></g></svg>''')
            stats=prepare(source,output,cad_layers=True);root=ET.parse(str(output)).getroot()
            ids=[e.get('id') for e in root.iter() if e.get('id')]
            self.assertEqual(len(ids),len(set(ids)))
            self.assertTrue(all(root.xpath('//*[@id="'+i+'"]')[0].get(f'{{{INKSCAPE}}}groupmode')=='layer' for i in ids))
            records=list(stats['channels'].values())
            self.assertEqual({r.get('dimension_role') for r in records if r.get('dimension')=='a'},
                             {'baseline','geometry','value'})
            self.assertEqual(records[-1]['scope'],'paper')
            self.assertEqual(records[-1]['layer'],'Legends')


class CadDxfTests(unittest.TestCase):
    def test_cut_pattern_block_keeps_svg_lengths_and_model_scale(self):
        import ezdxf
        from cad_dxf import finish_dxf,model_dxf
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);source=folder/'import.dxf';sheet=folder/'sheet.dxf';model=folder/'model.dxf'
            doc=ezdxf.new('R2010');m=doc.modelspace();doc.layers.new('CAD000001')
            m.add_lwpolyline([(10,20),(50,20)],dxfattribs={'layer':'CAD000001','const_width':.08,'true_color':0})
            doc.saveas(source)
            metadata={'channels':{'CAD000001':{'layer':'Cut_lines','scope':'model','dash':[8,2,.3,2]}}}
            report=finish_dxf(source,sheet,metadata=metadata)
            doc=ezdxf.readfile(sheet);entity=doc.modelspace().query('INSERT')[0]
            strokes=list(doc.blocks[entity.dxf.name].query('LWPOLYLINE'))
            self.assertAlmostEqual(strokes[0].get_points()[1][0],8)
            self.assertAlmostEqual(strokes[1].get_points()[0][0],10)
            self.assertAlmostEqual(strokes[1].get_points()[1][0],10.3)
            self.assertAlmostEqual(strokes[2].get_points()[0][0],12.3)
            self.assertTrue(all(abs(s.dxf.const_width-.08)<1e-8 for s in strokes))
            self.assertEqual(report['geometric_cut_patterns'],1)
            model_dxf(sheet,model,metadata,100)
            doc=ezdxf.readfile(model);entity=doc.modelspace().query('INSERT')[0]
            self.assertEqual(tuple(entity.dxf.insert),(1000,2000,0))
            self.assertEqual(entity.dxf.xscale,100)
            self.assertFalse(doc.audit().has_errors)

    def test_share_package_includes_relative_assets(self):
        import zipfile
        from cad_export import package_cad
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);output=folder/'sheet.dwg';dxf=folder/'sheet.cad.dxf'
            output.write_bytes(b'dwg');dxf.write_bytes(b'dxf')
            (folder/'cad_assets').mkdir();(folder/'cad_assets'/'logo.png').write_bytes(b'png')
            stats={'cad_colours':{'image_assets':['cad_assets/logo.png']}}
            result=package_cad(output,dxf,stats)
            with zipfile.ZipFile(result) as bundle:
                self.assertEqual(set(bundle.namelist()),{'sheet.dwg','sheet.dxf','cad_assets/logo.png','README.txt'})
                self.assertEqual(bundle.read('cad_assets/logo.png'),b'png')

    def test_layer_dash_and_native_model_export(self):
        import ezdxf
        from cad_dxf import finish_dxf,model_dxf
        with tempfile.TemporaryDirectory() as directory:
            source=Path(directory)/'input.dxf';sheet=Path(directory)/'sheet.dxf';model=Path(directory)/'model.dxf'
            d=ezdxf.new('R2010');m=d.modelspace()
            project_font=d.styles.new('ProjectDim',dxfattribs={'font':'DejaVuSansCondensed.ttf'})
            project_font.set_extended_font_data('DejaVu Sans Condensed')
            channels={
                'CAD000001':{'layer':'Walls','scope':'model'},
                'CAD000002':{'layer':'Dimensions','scope':'model','dimension':'a','dimension_role':'baseline'},
                'CAD000003':{'layer':'Dimensions','scope':'model','dimension':'a','dimension_role':'value'},
                'CAD000004':{'layer':'Title_block','scope':'paper'},
                'CAD000005':{'layer':'Hidden_lines','scope':'model','dash':[8,2,.3,2]},
                'CAD000006':{'layer':'Doors','scope':'model'},
                'CAD000007':{'layer':'Dimensions','scope':'model'}}
            for name in channels:d.layers.new(name)
            m.add_lwpolyline([(0,-2),(10,-2)],dxfattribs={'layer':'CAD000001','const_width':.13,'true_color':0})
            m.add_lwpolyline([(0,0),(10,0)],dxfattribs={'layer':'CAD000002','const_width':.05,'true_color':0})
            m.add_text('1000',dxfattribs={'layer':'CAD000003','insert':(5,1),'height':1,'true_color':0,'style':'ProjectDim'})
            # Coincident secondary labels occur in some original overlays.
            m.add_text('1000',dxfattribs={'layer':'CAD000007','insert':(5,1),'height':1,'true_color':0})
            m.add_text('Title',dxfattribs={'layer':'CAD000004','height':2,'true_color':0})
            m.add_lwpolyline([(0,-2),(0,2)],dxfattribs={'layer':'CAD000005','const_width':.08,'true_color':0})
            white=m.add_hatch(color=7,dxfattribs={'layer':'CAD000006'})
            white.paths.add_polyline_path([(1,1),(2,1),(2,2),(1,2)],is_closed=True)
            d.saveas(source)
            metadata={'channels':channels,'dimensions':[{'id':'a','p1':[0,0],'p2':[10,0],'highlight':True}]}
            report=finish_dxf(source,sheet,metadata=metadata)
            result=ezdxf.readfile(sheet)
            self.assertEqual(report['dashed_strokes'],1)
            cuts=[e for e in result.modelspace() if e.dxf.layer=='Hidden_lines']
            self.assertEqual(cuts[0].dxftype(),'LINE')
            self.assertTrue(cuts[0].dxf.linetype.startswith('SVG_DASH_'))
            self.assertFalse(any(l.dxf.name.startswith('CAD') for l in result.layers))
            self.assertEqual(result.modelspace().query('WIPEOUT')[0].dxf.layer,'Doors')
            model_report=model_dxf(sheet,model,metadata,100)
            result=ezdxf.readfile(model);m=result.modelspace()
            self.assertEqual(model_report['native_dimensions'],1)
            dimension=m.query('DIMENSION')[0]
            self.assertAlmostEqual(dimension.get_measurement(),1000)
            self.assertIn('<>',dimension.dxf.text)
            self.assertIn('DejaVu Sans Condensed',dimension.dxf.text)
            self.assertTrue(model_report['measurements'][0]['dynamic_text'])
            self.assertFalse(any(e.dxf.layer=='Title_block' for e in m))
            self.assertTrue(dimension.dxf.dimstyle.startswith('HOUSE_DIM_'))
            self.assertEqual(result.header['$DIMSTYLE'],dimension.dxf.dimstyle)
            self.assertEqual(result.header['$DIMTXSTY'],result.dimstyles.get(dimension.dxf.dimstyle).dxf.dimtxsty)
            dimstyle=result.dimstyles.get(dimension.dxf.dimstyle)
            self.assertEqual(dimstyle.dxf.dimtfill,1)
            self.assertGreaterEqual(dimstyle.dxf.dimasz,100)  # visible at the 1:100 plot scale in QCAD
            self.assertEqual(result.header['$DIMASZ'],dimstyle.dxf.dimasz)
            ticks=list(result.blocks.get(dimension.dxf.geometry).query('INSERT'))
            self.assertEqual(len(ticks),2)
            self.assertTrue(all(t.dxf.name=='_OBLIQUE' for t in ticks))
            self.assertEqual(model_report['duplicate_dimension_labels_removed'],1)
            self.assertFalse(any(e.dxf.text=='1000' for e in m.query('TEXT')))
            self.assertAlmostEqual(next(e for e in m if e.dxf.layer=='Walls').get_points()[1][0],1000)
            self.assertFalse(result.audit().has_errors)
            complete=Path(directory)/'complete.dxf'
            complete_report=model_dxf(sheet,complete,metadata,100,include_paper=True)
            complete_doc=ezdxf.readfile(complete);complete_model=complete_doc.modelspace()
            self.assertIn('complete sheet',complete_report['scope'])
            self.assertEqual(len(complete_model.query('DIMENSION')),1)
            self.assertAlmostEqual(complete_model.query('DIMENSION')[0].get_measurement(),1000)
            title=next(e for e in complete_model.query('TEXT') if e.dxf.text=='Title')
            self.assertEqual(title.dxf.layer,'Title_block')
            self.assertAlmostEqual(title.dxf.height,200)
            self.assertEqual(len(complete_model.query('WIPEOUT')),2)
            self.assertEqual(complete_report['native_dimension_backgrounds'],1)
            self.assertAlmostEqual(next(e for e in complete_model if e.dxf.layer=='Walls').get_points()[1][0],1000)
            self.assertFalse(complete_doc.audit().has_errors)

    def test_image_reference_is_portable_png(self):
        import ezdxf
        from PIL import Image
        from cad_dxf import finish_dxf
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);image=folder/'image.png'
            Image.new('RGB',(16,12),'red').save(image)
            doc=ezdxf.new();m=doc.modelspace()
            definition=doc.add_image_def(str(image),size_in_pixel=(16,12))
            m.add_image(definition,insert=(1,2),size_in_units=(4,3))
            source=folder/'source.dxf';output=folder/'result.dxf';doc.saveas(source)
            stats=finish_dxf(source,output)
            doc=ezdxf.readfile(output);entity=doc.modelspace().query('IMAGE')[0]
            filename=doc.entitydb[entity.dxf.image_def_handle].dxf.filename
            self.assertFalse(Path(filename).is_absolute())
            self.assertTrue((folder/filename).is_file())
            self.assertEqual(stats['portable_images'],1)
            self.assertEqual(tuple(entity.dxf.insert),(1,2,0))

    def test_truncated_qcad_image_reference_resolves_unique_generated_file(self):
        import ezdxf
        from PIL import Image
        from cad_dxf import finish_dxf
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);assets=folder/'svg_images';assets.mkdir()
            image=assets/'sheet.cad_abcdef012345.png';Image.new('RGB',(16,12),'red').save(image)
            doc=ezdxf.new();definition=doc.add_image_def('svg_images/sheet.cad_abcdef0123',size_in_pixel=(16,12))
            doc.modelspace().add_image(definition,insert=(1,2),size_in_units=(4,3))
            source=folder/'source.dxf';output=folder/'result.dxf';doc.saveas(source)
            stats=finish_dxf(source,output)
            self.assertEqual(stats['portable_images'],1)
            self.assertTrue((folder/stats['image_assets'][0]).is_file())

    def test_masks_preserve_holes_paint_order_and_coloured_geometry(self):
        import ezdxf
        from cad_dxf import finish_dxf
        from shapely.ops import unary_union
        with tempfile.TemporaryDirectory() as directory:
            source=Path(directory)/'input.dxf';output=Path(directory)/'output.dxf'
            output.with_suffix('.json').write_text('SVG preparation manifest')
            doc=ezdxf.new('R2010');m=doc.modelspace()
            behind=m.add_line((0,5),(10,5),dxfattribs={'true_color':0})
            mask=m.add_hatch(color=7)
            mask.paths.add_polyline_path([(1,1),(9,1),(9,9),(1,9)],is_closed=True)
            mask.paths.add_polyline_path([(4,4),(6,4),(6,6),(4,6)],is_closed=True,flags=0)
            front=m.add_text('Visible',dxfattribs={'height':1,'true_color':0})
            blue=m.add_line((1,1),(2,2),dxfattribs={'true_color':0x70BAD6})
            doc.saveas(source);digest=hashlib.sha256(source.read_bytes()).digest()
            stats=finish_dxf(source,output)
            self.assertEqual(digest,hashlib.sha256(source.read_bytes()).digest())
            self.assertEqual(output.with_suffix('.json').read_text(),'SVG preparation manifest')
            result=ezdxf.readfile(output);m=result.modelspace()
            self.assertEqual(len(m.query('HATCH')),0)
            self.assertEqual(m.query('TEXT')[0].dxf.text,'Visible')
            self.assertEqual(m.query('TEXT')[0].dxf.color,7)
            self.assertFalse(m.query('TEXT')[0].dxf.hasattr('true_color'))
            self.assertEqual(result.entitydb[blue.dxf.handle].dxf.true_color,0x70BAD6)
            masks=list(m.query('WIPEOUT'))
            geometry=unary_union([Polygon([(p.x,p.y) for p in e.boundary_path_wcs()]) for e in masks])
            self.assertAlmostEqual(geometry.area,60)
            self.assertFalse(geometry.covers(Point(5,5)))
            order=list(m.entities_in_redraw_order())
            self.assertEqual(list(m),order)  # QCAD WIPEOUT reader uses physical order too
            self.assertEqual(order[0].dxf.handle,behind.dxf.handle)
            self.assertTrue(all(e.dxftype()=='WIPEOUT' for e in order[1:-2]))
            self.assertEqual(order[-2].dxf.handle,front.dxf.handle)
            self.assertEqual(stats['foreground_entities'],2)
            self.assertEqual(result.header['$INSUNITS'],4)
            self.assertFalse(result.audit().has_errors)

    def test_native_transparency_keeps_fill_outline_and_white_tint_distinct(self):
        import ezdxf
        from cad_dxf import finish_dxf,model_dxf
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);source=folder/'import.dxf';sheet=folder/'sheet.dxf';model=folder/'model.dxf'
            d=ezdxf.new('R2010');m=d.modelspace()
            channels={
                'CAD000001':{'layer':'Walls','scope':'model','fill_opacity':.8,'stroke_opacity':1.},
                'CAD000002':{'layer':'Walls','scope':'model','fill_opacity':.45,'stroke_opacity':.3},
                'CAD000003':{'layer':'Walls','scope':'model'},
                'CAD000004':{'layer':'Annotations','scope':'model','fill_opacity':.6,'stroke_opacity':.2}}
            for name in channels:d.layers.new(name)
            def hatch(layer,rgb,x):
                h=m.add_hatch(dxfattribs={'layer':layer,'true_color':rgb})
                h.paths.add_polyline_path([(x,0),(x+1,0),(x+1,1),(x,1)],is_closed=True)
                return h
            red=hatch('CAD000001',0xff0000,0);red.transparency=.4
            outline=m.add_lwpolyline([(0,0),(1,0)],dxfattribs={'layer':'CAD000001','const_width':.1,'true_color':0x0000ff})
            white=hatch('CAD000002',0xffffff,2)
            hatch('CAD000003',0xffffff,4)
            text=m.add_text('alpha',dxfattribs={'layer':'CAD000004','true_color':0,'height':1})
            handles=[e.dxf.handle for e in (red,outline,white,text)]
            d.saveas(source)
            stats=finish_dxf(source,sheet,metadata={'channels':channels})
            doc=ezdxf.readfile(sheet)
            self.assertAlmostEqual(doc.entitydb[handles[0]].transparency,.2,delta=1/255)
            self.assertEqual(doc.entitydb[handles[1]].transparency,0)
            self.assertAlmostEqual(doc.entitydb[handles[2]].transparency,.55,delta=1/255)
            self.assertEqual(doc.entitydb[handles[2]].dxf.true_color,0xffffff)
            self.assertAlmostEqual(doc.entitydb[handles[3]].transparency,.4,delta=1/255)
            self.assertEqual(stats['transparent_entities'],3)
            self.assertEqual(len(doc.modelspace().query('WIPEOUT')),1)
            model_dxf(sheet,model,{},100,include_paper=True)
            full=ezdxf.readfile(model)
            self.assertAlmostEqual(full.entitydb[handles[0]].transparency,.2,delta=1/255)
            self.assertFalse(full.audit().has_errors)

    def test_white_outline_masks_only_its_stroke_band(self):
        import ezdxf
        from cad_dxf import masking_polygons
        from shapely.ops import unary_union
        doc=ezdxf.new();m=doc.modelspace()
        outline=m.add_lwpolyline([(0,0),(10,0),(10,10),(0,10)],close=True,
                                 dxfattribs={'color':7,'const_width':.3})
        mask=unary_union(list(masking_polygons(outline)))
        self.assertTrue(mask.covers(Point(0,5)))
        self.assertFalse(mask.covers(Point(5,5)))
        self.assertAlmostEqual(mask.area,12)

    def test_importer_degenerate_fills_and_roundoff_are_handled(self):
        import ezdxf
        from cad_dxf import masking_polygons
        doc=ezdxf.new();m=doc.modelspace()
        empty=m.add_hatch(color=7)
        empty.paths.add_polyline_path([(0,0),(0,1),(0,0)],is_closed=True)
        self.assertEqual(list(masking_polygons(empty)),[])
        rect=m.add_hatch(color=7)
        edges=rect.paths.add_edge_path()
        for a,b in [((0,0),(10,0)),((10,0),(10,10)),((10,10),(0,10)),((0,10),(0,1e-14))]:
            edges.add_line(a,b)
        self.assertAlmostEqual(sum(p.area for p in masking_polygons(rect)),100)


if __name__=='__main__':unittest.main()
