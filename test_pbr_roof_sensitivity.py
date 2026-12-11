"""Mixed-intensity, height and coordinate checks for the roof comparison."""
from dataclasses import replace
import unittest

import numpy as np

from pbr_distances import Opening, centred_distance, emitted_flux, projected_field
from pbr_roof_sensitivity import Radiator, fields, opening_radiators, roof_radiators


class RoofRadiationTests(unittest.TestCase):
    def test_existing_window_method_is_preserved_in_all_three_directions(self):
        openings = [Opening('street', 'street', 1, 3, 0, 2, 0),
                    Opening('garden', 'garden', 2, 4, 3, 5, 8),
                    Opening('entry', 'entry', 1, 2, 1, 3, 8)]
        x, y = np.array([-3., 2., 11.]), np.array([-3., 3., 11.])
        previous = projected_field(openings, x, y, z_step=.1)*emitted_flux(55)
        current = fields(opening_radiators(openings), x, y, .1)
        np.testing.assert_allclose(current['windows'], previous, atol=1e-10)
        np.testing.assert_allclose(current['combined'], previous, atol=1e-10)

    def test_opposite_roof_edges_are_symmetric_and_do_not_emit_inward(self):
        radiators = roof_radiators((0, 0, 10, 10), 4, 8)
        values = fields(radiators, np.array([-6., 5., 16.]), np.array([5.]), .1)['roof'][0]
        self.assertAlmostEqual(values[0], values[2], places=10)
        self.assertEqual(values[1], 0.)

    def test_roof_rectangle_matches_independent_distance_root(self):
        radiator = Radiator('test', 'roof', 0, 1, 0, -5, 5, 4, 8, emitted_flux(30))
        d = centred_distance(10, 4, 30)
        value = fields([radiator], np.array([d]), np.array([0.]), .1)['roof'][0, 0]
        self.assertAlmostEqual(value, 18.5, places=9)

    def test_emission_units_and_linear_scaling(self):
        radiator = Radiator('test', 'roof', 0, 1, 0, -1, 1, 0, 2, 80.)
        x, y = np.array([3.]), np.array([0.])
        first = fields([radiator], x, y, .1)['roof'][0, 0]
        second = fields([replace(radiator, emission_kw_m2=160.)], x, y, .1)['roof'][0, 0]
        self.assertAlmostEqual(second, 2*first)

    def test_height_is_shared_when_combining_roof_and_windows(self):
        low = Radiator('window', 'windows', 0, 1, 0, -1, 1, 0, 2, 100.)
        high = replace(low, name='roof', group='roof', z0=6, z1=8, emission_kw_m2=80.)
        result = {key: value[0, 0] for key, value in
                  fields([low, high], np.array([2.]), np.array([0.]), .05).items()}
        self.assertGreater(result['combined'], max(result['roof'], result['windows']))
        self.assertLess(result['combined'], result['roof']+result['windows'])


if __name__ == '__main__':
    unittest.main()
