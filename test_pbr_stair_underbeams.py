"""Independent equilibrium/arithmetic checks for the candidate member screen."""
import unittest
from pbr_stair_underbeams import check, loss, tread_moments


class UnderbeamTests(unittest.TestCase):
    def test_loss_and_destroyed_tread(self):
        self.assertAlmostEqual(loss(15), .01725)
        self.assertAlmostEqual(loss(30), .031)
        flight = dict(width=1.15, length=1.89, tread_length=.27,
                      riser_height=.1834375, treads=7)
        self.assertFalse(check(flight, .12, .20, .06, 30)['checks']['fire']['pass'])

    def test_simple_span_and_cantilever_moments(self):
        self.assertAlmostEqual(tread_moments(1, 0, 0, 0, 4), 1)
        self.assertAlmostEqual(tread_moments(1, 0, 0, 2, 0), .25)
        # Supports 300 mm from each end: 4 kN at cantilever tip governs.
        self.assertAlmostEqual(tread_moments(1, .3, 0, 0, 4), 1.2)
        with self.assertRaises(ValueError):
            tread_moments(1, .5, 0, 0, 4)

    def test_governing_tread_capacity_by_hand(self):
        flight = dict(width=1.15, length=1.89, tread_length=.27,
                      riser_height=.1834375, treads=7)
        row = check(flight, .12, .20, .09, 30)['checks']['fire']
        capacity = 27.5e3 * .208 * .028 ** 2 / 6
        moment = (5 * .27 * .09) * 1.15 ** 2 / 8 + 1.2 * .95 / 4
        self.assertAlmostEqual(row['tread_moment_knm'], moment)
        self.assertAlmostEqual(row['utilisation']['tread_bending'], moment / capacity)

    def test_candidates_cover_all_flights_and_normal_loads(self):
        for args in ((.10, .20, .06, 15), (.12, .20, .06, 15), (.12, .20, .09, 30)):
            for width, run, riser, treads in ((.98, 1.62, .1796667, 6),
                    (.98, 1.89, .1796667, 7), (1.15, 1.89, .1834375, 7),
                    (1., 1.89, .1834375, 7)):
                row = check(dict(width=width, length=run, riser_height=riser,
                                 tread_length=.27, treads=treads), *args)
                for case in row['checks'].values():
                    self.assertTrue(case['pass'])
                self.assertLess(row['vertical_deflection_upper_bound_mm'],
                                row['reference_L_over_300_mm'])
                self.assertFalse(row['complete_stair_fire_resistance_verified'])


if __name__ == '__main__':
    unittest.main()
