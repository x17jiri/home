"""Independent distance and logarithmic sound-level checks."""
import unittest
from math import log10, pi
from heating_noise import point_box_distance,outdoor_level,indoor_estimate,noise_addition
from heating_equipment import buffer_assessment

class NoiseChecks(unittest.TestCase):
    def test_box_distance_inside_and_at_diagonal(self):
        self.assertEqual(point_box_distance((1,1,1),(0,0,0),(2,2,2)),0)
        self.assertEqual(point_box_distance((5,6,1),(0,0,0),(2,2,2)),5)

    def test_distance_doubling_reduces_level_six_db(self):
        self.assertAlmostEqual(outdoor_level(5)-outdoor_level(10),20*log10(2))
        self.assertAlmostEqual(outdoor_level(5),60-10*log10(2*pi*25)+3)
        self.assertAlmostEqual(outdoor_level(5,60)-outdoor_level(5,54),6)

    def test_catalogue_five_metre_conversion_excludes_our_wall_allowance(self):
        # LG publishes rounded pressure 38/36 dBA at5m from sound power60/58.
        self.assertAlmostEqual(outdoor_level(5,60,reflection_db=0),38,delta=.1)
        self.assertAlmostEqual(outdoor_level(5,58,reflection_db=0),36,delta=.1)
        # Ground half-space is already in 2*pi. Add only the separate wall allowance.
        self.assertAlmostEqual(outdoor_level(5,60)-outdoor_level(5,60,reflection_db=0),3)

    def test_installed_reduction_is_an_independent_input(self):
        self.assertEqual(indoor_estimate(47,25),22)
        self.assertEqual(indoor_estimate(47,30),17)
        with self.assertRaises(ValueError):indoor_estimate(47,-1)

    def test_noise_design_envelopes_do_not_mislabel_catalogue_points_as_maxima(self):
        from heating_equipment import (HP_SOUND_POWER_DB, HP_MAX_STANDARD_SOUND_POWER_DB,
            HP_REDUCED_SOUND_POWER_DB, HP_DESIGN_SOUND_POWER_LIMIT_DB)
        self.assertEqual(HP_MAX_STANDARD_SOUND_POWER_DB,HP_SOUND_POWER_DB+3)
        self.assertEqual(HP_DESIGN_SOUND_POWER_LIMIT_DB,HP_REDUCED_SOUND_POWER_DB+3)
        self.assertLess(outdoor_level(12.8,HP_DESIGN_SOUND_POWER_LIMIT_DB),35)
        self.assertGreater(outdoor_level(12.8,HP_MAX_STANDARD_SOUND_POWER_DB),35)

    def test_equal_sound_sources_add_three_db(self):
        self.assertAlmostEqual(noise_addition(30,30),10*log10(2))
        self.assertLess(noise_addition(30,20),.42)

    def test_buffer_volume_and_energy_are_distinct_from_runtime_prediction(self):
        r=buffer_assessment()
        self.assertGreater(r['volume_l'],r['minimum_active_water_l'])
        self.assertAlmostEqual(r['usable_energy_at_5k_kwh'],.2965083333333334)
        self.assertAlmostEqual(r['illustrative_minutes_at_excess_kw']['2'],8.89525)
        self.assertGreater(r['larger_comparison_energy_at_5k_kwh'],r['usable_energy_at_5k_kwh'])

if __name__=='__main__':unittest.main()
