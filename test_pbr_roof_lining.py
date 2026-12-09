"""Independent physical bounds and sensitivity checks for the lining batten."""
from dataclasses import replace
from math import hypot
import unittest

from pbr_roof_lining import Batten, calculate_batten


class RoofLiningChecks(unittest.TestCase):
    def test_connection_actions_cover_continuity_and_resolve_gravity(self):
        b = Batten()
        r = calculate_batten(b)
        simple_reaction = b.load_n_m2*b.centres_m*b.support_span_m
        self.assertGreater(r['fixture_reaction_fire_n'], simple_reaction)
        self.assertAlmostEqual(hypot(r['fixture_normal_uls_n'],
                                     r['fixture_tangent_uls_n']),
                               r['fixture_reaction_uls_n'])

    def test_deflection_and_bending_scale_as_expected(self):
        b = Batten()
        base = calculate_batten(b)
        longer = calculate_batten(replace(b, support_span_m=b.support_span_m*2))
        heavier = calculate_batten(replace(b, load_n_m2=b.load_n_m2*2))
        self.assertAlmostEqual(longer['instant_deflection_mm']/base['instant_deflection_mm'], 16)
        self.assertAlmostEqual(longer['bending_utilisation_uls']/base['bending_utilisation_uls'], 4)
        self.assertAlmostEqual(heavier['fixture_reaction_uls_n']/base['fixture_reaction_uls_n'], 2)

    def test_thinner_batten_can_fail_without_lining_rating_being_inferred(self):
        r = calculate_batten(replace(Batten(), depth_m=.020))
        self.assertFalse(r['batten_ambient_checks_pass'])
        with self.assertRaises(ValueError):
            calculate_batten(replace(Batten(), depth_m=0))

    def test_inclined_load_checks_both_bending_axes(self):
        r = calculate_batten(Batten())
        self.assertAlmostEqual(r['bending_stress_uls_mpa'],
                               r['bending_stress_normal_uls_mpa']+
                               r['bending_stress_tangent_uls_mpa'])
        self.assertGreater(r['bending_stress_tangent_uls_mpa'], 0)
        flat = calculate_batten(replace(Batten(), slope_radians=0))
        self.assertAlmostEqual(flat['bending_stress_tangent_uls_mpa'], 0)


if __name__ == '__main__':
    unittest.main()
