import math
import unittest

import numpy as np

from basement_split_landing_experiment import Geometry,flight_samples
from stair_headroom import vertical_hits


class SplitLandingChecks(unittest.TestCase):
    def setUp(self):
        h=2.695/15
        self.g=Geometry(6.27,8.47,.27,1.32,.98,.27,h,-2.475,-2.475+7*h,.22,8)

    def test_six_plus_one_plus_eight_closes_the_original_floor_rise(self):
        g=self.g
        self.assertAlmostEqual(g.floor_z+6*g.rise,g.lower_landing_z)
        self.assertAlmostEqual(g.lower_landing_z+g.rise,g.upper_landing_z)
        self.assertAlmostEqual(g.upper_landing_z+8*g.rise,g.top_z)
        self.assertAlmostEqual(g.split_x-g.x0,1.1)
        self.assertAlmostEqual(g.landing_end_y-g.front_y,1.05)

    def test_lowering_the_lower_landing_preserves_the_upper_flight(self):
        g=self.g
        trial=flight_samples(g,lower=False,lower_rises=6)
        reference=flight_samples(g,lower=False,lower_rises=7)
        np.testing.assert_array_equal(trial[0],reference[0])
        a,centre,_=flight_samples(g,lower=True,lower_rises=6)
        b,_,_=flight_samples(g,lower=True,lower_rises=7)
        self.assertAlmostEqual(a[centre,1].max(),g.landing_end_y+5*g.going-.001)
        self.assertAlmostEqual(a[centre,2].max()+g.rise,b[centre,2].max())

    def test_inclined_basis_is_orthonormal_and_normal_ray_matches_horizontal_ceiling(self):
        for lower in (True,False):
            points,centre,basis=flight_samples(self.g,lower=lower,along_count=5,across_count=3)
            np.testing.assert_allclose(basis@basis.T,np.eye(3),atol=1e-14)
            mesh=np.array([[[-100,-100,4],[100,-100,4],[100,100,4]],
                           [[-100,-100,4],[100,100,4],[-100,100,4]]],float)
            actual,_=vertical_hits(points@basis.T,[('ceiling',mesh@basis.T)])
            expected=(4-points[:,2])/math.cos(math.atan(self.g.rise/self.g.going))
            np.testing.assert_allclose(actual,expected,atol=1e-12)


if __name__=='__main__':unittest.main()
