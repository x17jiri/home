import unittest
import numpy as np
from stair_headroom import vertical_hits, within_headroom_region, profile_hits


class HeadroomTests(unittest.TestCase):
    def test_developed_section_intersects_ceiling_at_the_expected_normal_distance(self):
        points=np.array([[0.,0.], [1.,1.]])
        directions=np.tile([.6,.8],(2,1))
        profile=np.array([[-1.,3.],[4.,3.]])
        distances,names=profile_hits(points,directions,profile,['ceiling','ceiling'])
        np.testing.assert_allclose(distances,[3/.8,2/.8])
        self.assertEqual(list(names),['ceiling','ceiling'])

    def test_slanted_ray_obstructions_beyond_stair_exit_are_retained(self):
        # Regression: the ceiling HEB starts at y3.24 while the flight ends
        # at y3.21. Vertical-only filtering incorrectly removed it.
        beam = np.array([[6.15, 3.24, -.195], [8.62, 3.42, -.015]])
        self.assertTrue(within_headroom_region(beam, (6.27, .27, 8.47, 3.21)))
        self.assertFalse(within_headroom_region(beam+[5, 0, 0], (6.27, .27, 8.47, 3.21)))

    def test_selects_nearest_overhead_face_and_interpolates_slope(self):
        points = np.array([[.25, .25, 0.], [.25, .25, 2.], [2., 2., 0.]])
        sloped = np.array([[[0., 0., 3.], [1., 0., 4.], [0., 1., 3.]]])
        below = np.array([[[0., 0., -.2], [1., 0., -.2], [0., 1., -.2]]])
        upper = sloped + [0, 0, 1]
        heights, names = vertical_hits(points, [('below', below), ('upper', upper), ('beam', sloped)])
        np.testing.assert_allclose(heights[:2], [3.25, 1.25])
        self.assertEqual(list(names[:2]), ['beam', 'beam'])
        self.assertTrue(np.isinf(heights[2]))


if __name__ == '__main__':
    unittest.main()
