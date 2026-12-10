"""Independent arithmetic and conservative-case checks for the R15 screen."""
import math
import unittest
from pbr_stair_flights import effective_loss,tread_check,stringer_check


class StairFireTests(unittest.TestCase):
    def test_loss_counts_char_and_time_scaled_zero_strength_layer(self):
        self.assertAlmostEqual(effective_loss(),.012+.75*.007)
        self.assertAlmostEqual(effective_loss(full_zero_strength=True),.019)
        self.assertEqual(effective_loss(0),0)
        with self.assertRaises(ValueError):effective_loss(-1)

    def test_wide_tread_hand_calculation(self):
        r=tread_check(1.15)
        self.assertAlmostEqual(r['effective_thickness_mm'],5.5)
        capacity=27.5e3*.2355*.0055**2/6
        moment=.3*4*1.05/4+5*.27*.04*1.05**2/8
        self.assertAlmostEqual(r['moment_resistance_knm'],capacity)
        self.assertAlmostEqual(r['spans'][0]['point_moment_knm'],moment)
        self.assertGreater(r['spans'][0]['bending_utilisation'],9)
        self.assertFalse(r['member_section_pass'])

    def test_exposure_and_thickness_have_material_effect(self):
        for width in (.98,1.,1.15):
            self.assertFalse(tread_check(width,qk=3,Qk=2)['member_section_pass'])
            self.assertTrue(tread_check(width,top_exposed=False)['member_section_pass'])
            self.assertTrue(tread_check(width,thickness=.06)['member_section_pass'])
        self.assertAlmostEqual(tread_check(1.15,top_exposed=False)['effective_thickness_mm'],22.75)

    def test_inclined_stringer_depth_and_restraint_are_not_assumed(self):
        f=dict(length=1.89,width=1.15,stringer_thickness=.05,stringer_height=.30,
               riser_height=.1834375,tread_length=.27)
        r=stringer_check(f,.12)
        angle=math.atan(f['riser_height']/.27)
        self.assertAlmostEqual(r['effective_depth_mm'][1],(.30*math.cos(angle)-2*.01725)*1000)
        self.assertAlmostEqual(r['effective_thickness_mm'],15.5)
        cases=r['lateral_stability']
        self.assertGreater(cases['no_intermediate_bracing']['max_bending_utilisation'],
                           cases['bracing_at_every_tread']['max_bending_utilisation'])
        self.assertFalse(r['full_member_R15_verified'])


if __name__=='__main__':unittest.main()
