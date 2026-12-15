"""Independent physical and geometric checks of the overhang calculation."""
import math
import json
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from scipy.integrate import dblquad
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from pbr_distances import ROOT, Opening, CALC_TITLE, rectangle_factors, read_openings
from pbr_overhangs import (clipped_factor, read_edge_sources, surface, vertical_bound,
                           fields_at_points, publish)


class OverhangTests(unittest.TestCase):
    def test_publication_is_repeatable_and_keeps_user_prose_and_window_inventory(self):
        opening = Opening('Example','street',1.,2.,0.,1.,-.2)
        polygon = box(-1.,-1.,9.,9.).difference(box(-.2,-.2,8.2,8.2))
        case = dict(distances_from_facades_m=dict(east=.8,west=.8,street=.8,garden=.8),
                    outside_owned_parcels_m2=0.,neighbours=[],
                    geometry_model=polygon.__geo_interface__,geometry_map=polygon.__geo_interface__)
        result = dict(cases=dict(combined=case,stress=case),sources=[dict(group='roof',area_m2=2.)],
            geometry=dict(facade_thickness=.2),allowance_m=.2,grid_xy_m=.1,grid_z_m=.05,
            mesh_change_m=dict(combined=.04),edge_flux_kw_m2=101.87)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root/'official'
            (folder/'src').mkdir(parents=True)
            (root/'build').mkdir()
            main = folder/'src'/'D.3-01. Požárně bezpečnostní řešení.md'
            calc = folder/'src'/f'{CALC_TITLE}.md'
            main.write_text('# User report\n\nManual beginning\n\n[pbr-opening-tables-end]: #\n\nManual ending\n')
            calc.write_text('# Calculation\n\nUser calculation note\n')
            cache = root/'build'/'pbr_odstupy.json'
            cache.write_text(json.dumps(dict(openings=[asdict(opening)],neighbours=[],
                sensitivity_distances_m={'40.0':{'street':.5}})))
            with patch('pbr_overhangs.ROOT',root),patch('pbr_overhangs.read_openings',return_value=([opening],8.,8.)),\
                 patch('pbr_overhangs.prepare_site',return_value=dict(placed=lambda x,y:(x,y))),\
                 patch('pbr_distances.FOLDER',folder),patch('pbr_distances.WORK_DIR','build'),\
                 patch('pbr_distances.render_drawing') as drawing,patch('pdf_utils.markdown_to_pdf') as pdf:
                original = main.read_bytes(), calc.read_bytes()
                publish(result, write_reports=False)
                self.assertEqual((main.read_bytes(),calc.read_bytes()),original)
                drawing.assert_called_once()
                pdf.assert_not_called()
                publish(result)
                first = main.read_text(),calc.read_text(),json.loads(cache.read_text())
                publish(result)
                second = main.read_text(),calc.read_text(),json.loads(cache.read_text())
            self.assertEqual(first,second)
            self.assertTrue(second[0].startswith('# User report\n\nManual beginning'))
            self.assertTrue(second[0].endswith('Manual ending\n'))
            self.assertIn('User calculation note',second[1])
            self.assertEqual(second[0].count('[pbr-overhang-results-start]'),1)
            self.assertEqual(second[1].count('[pbr-overhang-results-start]'),1)
            self.assertEqual(second[2]['overhangs']['area_m2'],2.)
            self.assertEqual(second[2]['openings'],[asdict(opening)])

    def test_distance_bound_pruning_preserves_full_height_search(self):
        sources = [surface('underside','roof',((-1,-1,2),(1,-1,2),(1,1,2),(-1,1,2)),(0,0,-1),80.),
                   surface('wall','windows',((0,-1,0),(0,1,0),(0,1,1),(0,-1,1)),(1,0,0),100.)]
        x,y = np.array([.3,1.8,4.,10.]),np.array([2.,-.8,0.,0.])
        first = fields_at_points(sources,x,y,.3,prune=False)[0]
        second = fields_at_points(sources,x,y,.3,prune=True)[0]
        for key in first:
            np.testing.assert_allclose(first[key],second[key],atol=1e-11,rtol=0.)

    def test_horizontal_underside_matches_independent_area_integration(self):
        s = surface('underside','roof',((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)),(0,0,-1),1.)
        x,y,z = 3.,.7,-1.2
        value = clipped_factor(s.vertices,np.array([x]),np.array([y]),z,math.pi)[0]
        expected = dblquad(lambda v,u:1.2*(x-u)/
            (math.pi*((u-x)**2+(v-y)**2+z*z)**2),-1,1,lambda u:-1,lambda u:1)[0]
        self.assertAlmostEqual(value,expected,places=11)
        self.assertEqual(vertical_bound(s,np.array([x]),np.array([y]),1.)[0],0.)

    def test_sloped_underside_matches_independent_area_integration(self):
        a = .5
        s = surface('slope','roof',((-1,-1,-a),(1,-1,a),(1,1,a),(-1,1,-a)),(a,0,-1),1.)
        x,y,z,theta = 2.,.4,-1.5,2.4
        value = clipped_factor(s.vertices,np.array([x]),np.array([y]),z,theta)[0]
        expected = dblquad(lambda v,u:(a*x-z)*max(0.,math.cos(theta)*(u-x)+math.sin(theta)*(v-y))/
            (math.pi*((u-x)**2+(v-y)**2+(a*u-z)**2)**2),-1,1,lambda u:-1,lambda u:1)[0]
        self.assertAlmostEqual(value,expected,places=10)

    def test_clipped_wide_vertical_rectangle_matches_positive_cosine_integration(self):
        s = surface('wall','windows',((0,-2,-1),(0,2,-1),(0,2,1),(0,-2,1)),(1,0,0),1.)
        d,y,z = .25,1.8,.3
        x = np.array([d])
        for theta in (0.,.6,1.8,2.6,math.pi):
            value = clipped_factor(s.vertices,x,np.array([y]),z,theta)[0]
            expected = dblquad(lambda v,u:d*max(0.,-d*math.cos(theta)+(u-y)*math.sin(theta))/
                (math.pi*(d*d+(u-y)**2+(v-z)**2)**2),-2,2,lambda u:-1,lambda u:1,
                epsabs=1e-8)[0]
            self.assertAlmostEqual(value,expected,delta=2e-7)
        bound = vertical_bound(s,x,np.array([y]),z)[0]
        dense = max(clipped_factor(s.vertices,x,np.array([y]),z,t)[0]
                    for t in np.linspace(0,2*np.pi,721))
        self.assertGreaterEqual(bound+1e-12,dense)
        self.assertLessEqual(bound,dense/np.cos(np.pi/36)+1e-5)

    def test_thin_long_fascia_has_no_artificial_near_field_view_factor_one(self):
        s = surface('fascia','roof',((0,-5,-.05),(0,5,-.05),(0,5,.05),(0,-5,.05)),(1,0,0),1.)
        value = vertical_bound(s,np.array([2.]),np.array([0.]),0.)[0]
        expected = rectangle_factors(-5,5,-.05,.05,2.)[0]
        self.assertAlmostEqual(value,expected,places=12)
        self.assertLess(value,.05)

    def test_sources_cover_the_overhang_plan_once_and_have_no_whole_roof_face(self):
        _,w,d = read_openings()
        sources,g = read_edge_sources(ROOT/'house2.ifc',ROOT/'house2.py',w,d)
        under = [s for s in sources if 'underside' in s.name]
        projected = [Polygon([(p[0],p[1]) for p in s.vertices]) for s in under]
        target = box(*g['roof_bounds']).difference(box(-g['facade_thickness'],-g['facade_thickness'],
            w+g['facade_thickness'],d+g['facade_thickness']))
        self.assertLess(unary_union(projected).symmetric_difference(target).area,1e-8)
        self.assertAlmostEqual(sum(p.area for p in projected),target.area,places=9)
        self.assertEqual(len([s for s in sources if 'fascia' in s.name]),6)
        self.assertTrue(all(s.normal[2] <= 1e-9 for s in sources))


if __name__ == '__main__':
    unittest.main()
