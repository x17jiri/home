"""Independent numerical checks of the preliminary radiation calculation."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from scipy.integrate import dblquad
from shapely.geometry import LineString

from pbr_distances import (Opening, centred_distance, emitted_flux, projected_field,
                           rectangle_factors, rectangle_vertical_bound, facade_summary,
                           update_main_report, calculate, fire_load_statement)


class RadiationTests(unittest.TestCase):
    def test_summary_keeps_wall_gaps_and_simultaneous_distance(self):
        openings = [Opening('left', 'garden', 0, 1, 0, 1, 10),
                    Opening('right', 'garden', 3, 4, 0, 1, 10)]
        rows = facade_summary({'facade_distances_m': {'garden': 2.101}}, openings)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['ids'], ['O1', 'O2'])
        self.assertEqual(row['area'], 4)
        self.assertEqual(row['open_area'], 2)
        self.assertEqual(row['percentage'], 50)
        self.assertEqual(row['distance'], 2.15)

    def test_main_report_refresh_preserves_prose_and_is_repeatable(self):
        openings = [Opening('example', 'garden', 0, 1, 0, 1, 10)]
        result = dict(facade_distances_m={'garden': 2.1}, selected_fire_load_kg_m2=40,
                      critical_flux_kw_m2=18.5, outward_numerical_allowance_m=.1)
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            source = folder/'src'/'D.3-01. Požárně bezpečnostní řešení.md'
            source.parent.mkdir()
            before = '# User-edited report\n\n## 7. Odstupové vzdálenosti\n\n'
            after = 'Při sklonu střechy user-edited roof paragraph.\n\n## 8. Other edits\n'
            source.write_text(before+'Následující přehled poskytuje rozměry stavebních '
                              'otvorů pro výpočet.\n\nOld table\n\n'+after)
            with patch('pbr_distances.FOLDER', folder), patch('pbr_distances.markdown_to_pdf'):
                update_main_report(result, openings)
                first = source.read_text()
                update_main_report(result, openings)
            self.assertEqual(source.read_text(), first)
            self.assertTrue(first.startswith(before))
            self.assertTrue(first.endswith(after))
            self.assertNotIn('Old table', first)
            self.assertEqual(first.count('[pbr-opening-tables-start]'), 1)
            self.assertIn('neuplatňuje zvýšení', first)
            self.assertNotIn('55 kg/m²', first)

    def test_selected_40_contour_matches_independent_single_opening_distance(self):
        opening = Opening('test', 'street', -1., 1., 0., 2., 0.)
        polygons = calculate([opening], 8., 8., step=.1, z_step=.1)
        centreline = LineString(((0., -8.), (0., -.01)))
        reach40 = -polygons[40.].intersection(centreline).bounds[1]
        expected = centred_distance(2., 2., 40.)
        self.assertAlmostEqual(reach40, expected, delta=.005)
        self.assertLess(reach40, -polygons[55.].intersection(centreline).bounds[1])
        self.assertEqual(set(polygons), {40., 45., 50., 55.})

    def test_load_wording_uses_selected_result_without_stale_increment(self):
        text = fire_load_statement(dict(selected_fire_load_kg_m2=40., critical_flux_kw_m2=18.5))
        self.assertIn('nehořlavý', text)
        self.assertIn('neuplatňuje zvýšení', text)
        self.assertIn(f'{emitted_flux(40.):.2f}'.replace('.', ','), text)
        self.assertNotIn('55', text)
        self.assertNotIn('15 kg', text)

    def test_components_match_independent_area_integration(self):
        # Asymmetric receiver, neither horizontally nor vertically centred.
        x0,x1,z0,z1,d = -.7,1.8,-1.3,.5,2.1
        normal,tangent=rectangle_factors(x0,x1,z0,z1,d)
        expected_normal=dblquad(lambda z,x:d*d/(math.pi*(d*d+x*x+z*z)**2),
                                x0,x1,lambda x:z0,lambda x:z1)[0]
        expected_tangent=dblquad(lambda z,x:d*x/(math.pi*(d*d+x*x+z*z)**2),
                                 x0,x1,lambda x:z0,lambda x:z1)[0]
        self.assertAlmostEqual(normal,expected_normal,places=11)
        self.assertAlmostEqual(tangent,expected_tangent,places=11)

    def test_optimal_vertical_orientation_bounds_clipped_receiver_cosines(self):
        # Includes a cone wider than 90°: simply taking a vector norm would
        # integrate negative cosines and could under-estimate the exposure.
        for x0,x1,z0,z1,d in ((-1,1,-1,1,.2),(-.7,1.8,-1.3,.5,2.1),(2,3,-1,1,.7)):
            bound=float(rectangle_vertical_bound(x0,x1,z0,z1,d))
            for angle in np.linspace(-math.pi,math.pi,25):
                value=dblquad(lambda z,x:d*max(0,d*math.cos(angle)+x*math.sin(angle))/
                              (math.pi*(d*d+x*x+z*z)**2),
                              x0,x1,lambda x:z0,lambda x:z1,epsabs=2e-6)[0]
                self.assertLessEqual(value,bound+2e-6)

    def test_historical_small_opening_and_heat_flux(self):
        self.assertAlmostEqual(emitted_flux(45),108.20,places=2)
        self.assertAlmostEqual(centred_distance(1.2,.9,45),1.28,places=2)

    def test_known_independent_square_view_factor(self):
        # A square subtending half-width/normal-distance = 1.
        expected=4/(2*math.pi)*2/math.sqrt(2)*math.atan(1/math.sqrt(2))
        normal,tangent=rectangle_factors(-1,1,-1,1,1)
        self.assertAlmostEqual(normal,expected,places=12)
        self.assertAlmostEqual(tangent,0,places=12)

    def test_other_floor_contributes_and_front_back_are_masked(self):
        ground=Opening('ground','street',-1,1,0,2,0)
        upper=Opening('upper','street',-1,1,3,5,0)
        one=projected_field([ground],np.array([0.]),np.array([-2.,2.]),z_step=.05)
        both=projected_field([ground,upper],np.array([0.]),np.array([-2.,2.]),z_step=.05)
        self.assertGreater(both[0,0],one[0,0])
        self.assertEqual(both[1,0],0)

    def test_distance_increases_with_load_and_opening(self):
        self.assertGreater(centred_distance(1.5,2,55),centred_distance(1.5,2,45))
        self.assertGreater(centred_distance(2,2,45),centred_distance(1,2,45))
        for args in ((0,2,45),(1,2,45,1.2)):
            with self.assertRaises(ValueError):centred_distance(*args)


if __name__=='__main__':
    unittest.main()
