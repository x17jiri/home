import unittest
from math import hypot

from shapely.geometry import LineString, Point, box

from lightning_protection import chimney_protection_radius, roof_layout


def example_layout(**overrides):
    inputs=dict(width=8.74,depth=8.99,roof_bounds=(-.6,-.375,9.34,9.365),
                ridge_z=8.1,slope=.7256,chimney_center=(4.37,4.97),
                chimney_size=(.5,.4),chimney_top_z=9.35,
                earth_corners=((.12,.12),(8.62,.12),(8.62,8.87),(.12,8.87)),earth_z=-3.9)
    return roof_layout(**{**inputs,**overrides})


class LightningGeometryTests(unittest.TestCase):
    def test_ridge_routes_around_chimney_with_specified_air_gap(self):
        layout=example_layout()
        chimney=box(4.12,4.77,4.62,5.17)
        route=LineString(layout['ridge_route'])
        self.assertFalse(route.intersects(chimney))
        self.assertAlmostEqual(route.distance(chimney),1.2)
        self.assertLess(route.distance(Point(layout['terminal'])),1e-10)

    def test_four_separate_downconductors_match_the_four_foundation_corners(self):
        layout=example_layout()
        self.assertEqual(len(set(layout['test_points'])),4)
        for test,corner in zip(layout['test_points'],layout['earth_corners']):
            self.assertGreater(Point(test).distance(Point(corner)),0)
        self.assertLess(layout['max_mesh_width'],15)
        self.assertLess(layout['max_mesh_length'],15)

    def test_chimney_crown_is_inside_local_rolling_sphere_envelope(self):
        layout=example_layout()
        self.assertLess(layout['furthest_chimney'],layout['protection_radius'])
        self.assertAlmostEqual(chimney_protection_radius(2),176**.5)
        self.assertLess(layout['protection_radius'],2)
        self.assertGreater(layout['terminal_length'],4)

    def test_elevated_crown_does_not_act_as_a_continuous_reference_plane(self):
        self.assertAlmostEqual(chimney_protection_radius(15,protected_height=13),
                               (2*45*15-15**2)**.5-(2*45*13-13**2)**.5)
        self.assertLess(chimney_protection_radius(15,protected_height=13),
                        chimney_protection_radius(2))

    def test_four_metre_candidate_needs_a_smaller_offset(self):
        for clearance,covered in ((1.2,False),(1.1,True)):
            rise=4-1.25-.7256*(.25+clearance)
            if covered:
                layout=example_layout(chimney_clearance=clearance,terminal_rise=rise)
                self.assertAlmostEqual(layout['terminal_length'],4)
                self.assertTrue(layout['local_chimney_air_gap_pass'])
            else:
                with self.assertRaisesRegex(ValueError,'does not cover'):
                    example_layout(chimney_clearance=clearance,terminal_rise=rise)

    def test_three_metre_candidate_covers_crown_but_fails_current_air_gap_screen(self):
        layout=example_layout(chimney_clearance=.5,terminal_rise=3-1.25-.7256*.75)
        self.assertAlmostEqual(layout['terminal_length'],3)
        self.assertFalse(layout['local_chimney_air_gap_pass'])

    def test_air_separation_screen_does_not_assume_current_sharing(self):
        layout=example_layout()
        self.assertGreater(layout['air_separation_bound'],.8)
        self.assertTrue(layout['local_chimney_air_gap_pass'])
        deeper=example_layout(earth_z=-4.9)
        self.assertAlmostEqual(deeper['air_separation_bound']-layout['air_separation_bound'],.04)
        close=example_layout(chimney_clearance=.5)
        self.assertFalse(close['local_chimney_air_gap_pass'])

    def test_chimney_mounted_layout_covers_crown_and_uses_existing_side_exit(self):
        layout=example_layout(chimney_clearance=.5,terminal_rise=1.3,
                              direct_earth_connection=(.12,5.37))
        route=layout['direct_downconductor']
        self.assertEqual(layout['downconductor_count'],5)
        self.assertEqual(route['roof'][0],layout['terminal'])
        self.assertEqual(route['roof'][0][1],route['roof'][1][1])
        self.assertEqual(route['earth'],(.12,5.37))
        self.assertEqual(route['earth_route'][-1],route['earth'])
        # Stay outside the wall until reaching the existing side exit.
        self.assertEqual(route['earth_route'][1],(route['test_point'][0],5.37))
        self.assertAlmostEqual(route['roof'][0][0],3.62)
        self.assertLess(layout['furthest_chimney'],layout['protection_radius'])
        self.assertLess(hypot(1.1,.3),layout['protection_radius'])
        self.assertEqual(layout['mounting'],'chimney_insulating_supports')
        self.assertEqual(layout['separation_check_status'],'network_calculation_required')
        self.assertFalse(layout['local_chimney_air_gap_pass'])
        self.assertGreater(layout['direct_full_current_air_separation_bound'],.5)
        self.assertLess(layout['direct_full_current_air_separation_bound'],
                        layout['air_separation_bound'])

    def test_direct_earth_connection_must_use_the_east_ring_segment(self):
        for earth in ((8.62,5.37),(.12,12)):
            with self.assertRaisesRegex(ValueError,'east-side'):
                example_layout(direct_earth_connection=earth)

    def test_large_standard_spacer_envelope_preserves_crown_coverage(self):
        layout=example_layout(chimney_clearance=1.0,terminal_rise=1.8,
                              direct_earth_connection=(.12,5.37))
        # Include 100 mm head overhang; a wider stand-off needs a taller rod.
        self.assertLess(hypot(1.0+.5+.1,.2+.1),layout['protection_radius'])
        self.assertLess(layout['terminal_length'],4.1)
        self.assertEqual(layout['separation_check_status'],'network_calculation_required')
        # Product rating alone is no complete design proof; this checks only
        # that a <=0.9 m equivalent-air HVI option has a credible length envelope.
        self.assertLess(layout['direct_full_current_air_separation_bound'],.9)

    def test_invalid_inputs_are_rejected(self):
        for changes in (dict(terminal_rise=0),dict(chimney_clearance=0),dict(chimney_center=(4.37,.1))):
            with self.assertRaises(ValueError):
                example_layout(**changes)


if __name__=='__main__':
    unittest.main()
