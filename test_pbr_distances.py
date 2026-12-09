"""Independent numerical checks of the preliminary radiation calculation."""

import math
import unittest

import numpy as np
from scipy.integrate import dblquad

from pbr_distances import (Opening, centred_distance, emitted_flux, projected_field,
                           rectangle_factors, rectangle_vertical_bound)


class RadiationTests(unittest.TestCase):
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
