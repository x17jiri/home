"""Independent area integration and geometry checks for the refined study."""
from dataclasses import replace
import math
import unittest

import numpy as np
from scipy.integrate import dblquad

from pbr_distances import rectangle_factors
from pbr_roof_refined import (emitter, fields_at_points, from_rectangle,
                              polygon_horizontal_vector, refined_sources,
                              source_vector_and_bound)
from pbr_roof_sensitivity import Radiator


class RefinedRoofTests(unittest.TestCase):
    def test_polygon_vector_matches_analytic_rectangle_for_every_normal(self):
        for axis in (0, 1):
            for sign in (-1, 1):
                s = from_rectangle(Radiator('r', 'roof', axis, sign, 0., -.7, 1.8,
                                            -1.3, .5, 1.))
                receiver = [0., 0.]
                receiver[axis] = sign*2.1
                x, y = (np.array([a]) for a in receiver)
                vx, vy = polygon_horizontal_vector(s.vertices, x, y, 0.)
                normal, tangent = rectangle_factors(-.7, 1.8, -1.3, .5, 2.1)
                expected = [-sign*normal, tangent] if axis == 0 else [tangent, -sign*normal]
                np.testing.assert_allclose([vx[0], vy[0]], expected, atol=1e-13)

    def test_triangle_matches_independent_area_integral(self):
        s = emitter('triangle', 'roof', 0, 1, 0., ((-2., 0.), (2., 0.), (0., 3.)), 1.)
        d, u, z = 2.3, .8, 1.2
        vx, vy = polygon_horizontal_vector(s.vertices, np.array([d]), np.array([u]), z)
        def integrand(v, a, component):
            r2 = d*d+(a-u)**2+(v-z)**2
            return d*component(a)/(math.pi*r2*r2)
        normal = dblquad(lambda v,a: integrand(v,a,lambda a:d), -2., 2.,
                         lambda a:0., lambda a:3.*(1.-abs(a)/2.), epsabs=1e-11)[0]
        tangent = dblquad(lambda v,a: integrand(v,a,lambda a:a-u), -2., 2.,
                          lambda a:0., lambda a:3.*(1.-abs(a)/2.), epsabs=1e-11)[0]
        np.testing.assert_allclose([vx[0], vy[0]], [-normal, tangent], atol=1e-10)

    def test_gable_fits_inside_old_rectangle_and_retains_fascia(self):
        geometry = dict(bounds=(-.6, -.375, 9.34, 9.365), lowest_edge_z=4.33,
                        lowest_tile_z=4.50, ridge_z=8.145)
        sources = refined_sources(geometry, [])
        self.assertEqual(len(sources), 4)
        for s in sources[2:]:
            v = np.asarray(s.vertices)[:, [0, 2]]
            area = abs(np.dot(v[:,0], np.roll(v[:,1], -1))-
                       np.dot(v[:,1], np.roll(v[:,0], -1)))/2
            expected = 9.94*(4.50-4.33)+9.94*(8.145-4.50)/2
            self.assertAlmostEqual(area, expected)
            self.assertAlmostEqual(v[:,1].min(), 4.33)
            self.assertLess(area, 9.94*(8.145-4.33))

    def test_common_azimuth_reduces_independent_maxima(self):
        sources = [from_rectangle(Radiator('x', 'roof', 0, 1, 0., -1, 1, -1, 1, 80.)),
                   from_rectangle(Radiator('y', 'roof', 1, 1, 0., -1, 1, -1, 1, 80.))]
        x, y = np.array([3.]), np.array([3.])
        fields, _, fallback = fields_at_points(sources, x, y, .1)
        components = [source_vector_and_bound(s, x, y, 0.) for s in sources]
        expected = np.hypot(sum(c[0][0] for c in components), sum(c[1][0] for c in components))
        self.assertFalse(fallback[0])
        self.assertAlmostEqual(fields['combined'][0], expected, places=10)
        self.assertLess(expected, sum(c[2][0] for c in components))
        self.assertEqual(fields['windows'][0], 0.)

    def test_triangle_near_field_does_not_integrate_negative_cosines(self):
        s = emitter('triangle', 'roof', 0, 1, 0., ((-2., 0.), (2., 0.), (0., 3.)), 1.)
        d, u, z = .15, 1.8, 1.2
        bound = source_vector_and_bound(s, np.array([d]), np.array([u]), z)[2][0]
        for angle in np.linspace(-math.pi, math.pi, 9):
            value = dblquad(lambda v,a:
                d*max(0., d*math.cos(angle)+(a-u)*math.sin(angle))/
                (math.pi*(d*d+(a-u)**2+(v-z)**2)**2),
                -2., 2., lambda a:0., lambda a:3.*(1.-abs(a)/2.), epsabs=2e-6)[0]
            self.assertLessEqual(value, bound+2e-6)

    def test_mask_and_emission_scaling(self):
        s = emitter('triangle', 'roof', 0, 1, 0., ((-2., 0.), (2., 0.), (0., 3.)), 80.)
        x, y = np.array([-3., 3.]), np.array([0., 0.])
        first = fields_at_points([s], x, y, .1)[0]['combined']
        second = fields_at_points([replace(s, emission_kw_m2=160.)], x, y, .1)[0]['combined']
        self.assertEqual(first[0], 0.)
        np.testing.assert_allclose(second, 2*first)

    def test_upper_refined_envelope_does_not_exceed_rectangle_bound_at_probes(self):
        geometry = dict(bounds=(0., 0., 10., 10.), lowest_edge_z=4.,
                        lowest_tile_z=4.2, ridge_z=8.)
        sources = refined_sources(geometry, [])
        x = np.array([-5., 5., 15., 15., -5., 5.])
        y = np.array([5., -5., 5., 15., -5., 15.])
        value = fields_at_points(sources, x, y, .1)[0]['combined']
        from pbr_roof_sensitivity import fields, roof_radiators
        old = fields(roof_radiators(geometry['bounds'], 4., 8.), np.unique(x), np.unique(y), .1)['roof']
        expected = np.array([old[list(np.unique(y)).index(b),list(np.unique(x)).index(a)] for a,b in zip(x,y)])
        self.assertTrue(np.all(value <= expected+1e-10))


if __name__ == '__main__':
    unittest.main()
