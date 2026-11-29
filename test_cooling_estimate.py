"""Independent physical/energy checks for the summer screening."""
import unittest
from dataclasses import replace
from math import radians, sin
from cooling_estimate import (Summer, humidity_ratio, solar_gain,
                              irradiance_vertical, sun_vector, capacity_at25)
from heating_loss import emitter_budgets, calculate
from test_heating_loss import Inputs, room_geometry


class CoolingEstimateTests(unittest.TestCase):
    def test_humidity_difference_vanishes_at_same_conditions(self):
        self.assertAlmostEqual(humidity_ratio(25,.5)-humidity_ratio(25,.5),0)
        self.assertGreater(humidity_ratio(32,.5),humidity_ratio(25,.5))
        self.assertGreater(humidity_ratio(32,.6),humidity_ratio(32,.4))

    def test_shading_only_reduces_solar_gain(self):
        a=Summer()
        self.assertAlmostEqual(solar_gain(2,600,a),450)
        self.assertAlmostEqual(solar_gain(2,600,replace(a,shade_factor=.25)),112.5)

    def test_vertical_projection_distinguishes_front_and_back(self):
        a=Summer(diffuse_horizontal_w_m2=0,ground_albedo=0)
        south_sun=(0,-.6,.8)
        self.assertAlmostEqual(irradiance_vertical(south_sun,180,a),450)
        self.assertAlmostEqual(irradiance_vertical(south_sun,0,a),0)
        self.assertEqual(irradiance_vertical((0,0,-1),180,a),0)

    def test_solar_vector_is_normalized_and_morning_in_east(self):
        morning=sun_vector(49.2,172,9)
        noon=sun_vector(49.2,172,12)
        self.assertAlmostEqual(sum(x*x for x in morning),1)
        self.assertGreater(morning[0],0)
        self.assertAlmostEqual(noon[0],0)
        self.assertGreater(noon[2],morning[2])

    def test_lower_room_temperature_reduces_sensible_cooling_capacity(self):
        self.assertGreater(capacity_at25(2900),2500)
        self.assertLess(capacity_at25(2900),2900)

    def test_six_emitters_assign_upper_hall_to_ground_hall_and_wc_to_living(self):
        rooms={r:room_geometry() for r in ('0.01','0.02','0.03','0.04','0.05','1.01','1.02','1.03')}
        g=dict(inputs=Inputs(),rooms=rooms)
        loss=calculate(g)
        b=emitter_budgets(g,loss)
        self.assertEqual(len(b),6)
        self.assertEqual(b['0.04']['common_w'],loss['rooms']['1.03']['total_w'])
        self.assertEqual(b['1.01']['common_w'],loss['rooms']['1.02']['total_w'])
        self.assertAlmostEqual(b['0.04']['budget_w'],loss['rooms']['0.04']['total_w']+loss['rooms']['1.03']['total_w'])
        self.assertIsNone(b['0.05']['catalogue_max_w'])
        self.assertAlmostEqual(sum(v['budget_w'] for v in b.values()),loss['total_w'])

    def test_garden_shading_does_not_shade_street(self):
        a=Summer(shade_factor=.25,shaded_facades=('garden',))
        self.assertAlmostEqual(solar_gain(2,600,a,'garden'),112.5)
        self.assertAlmostEqual(solar_gain(2,600,a,'street'),450)

    def test_all_window_shading_reduces_gains_on_every_facade(self):
        a=Summer(shade_factor=.25)
        for facade in ('garden','street','x+','x-'):
            self.assertAlmostEqual(solar_gain(2,600,a,facade),112.5)

    def test_invalid_humidity_or_shading_rejected(self):
        for call in (lambda:humidity_ratio(25,1.1),lambda:Summer(shade_factor=-.1),
                     lambda:Summer(outdoor_c=20)):
            with self.assertRaises(ValueError):call()

if __name__=='__main__': unittest.main()
