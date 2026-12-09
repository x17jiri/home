"""Independent physical bounds on the reduced timber-column resistance."""
from math import pi
import unittest

from pbr_landing_posts import axial_fire_resistance


class TimberFireBoundsTests(unittest.TestCase):
    def test_capacity_is_below_euler_and_material_limits(self):
        r=axial_fire_resistance(.12,4.1175)
        b=r['effective_section_m']
        # Independent Euler bound using the fire stiffness E20=kfi*E005.
        euler=pi*pi*(1.25*6700e6)*(b**4/12)/(4.1175**2)/1000
        squash=1.25*20e6*b*b/1000
        self.assertGreater(r['axial_resistance_kn'],0)
        self.assertLess(r['axial_resistance_kn'],euler)
        self.assertLess(r['axial_resistance_kn'],squash)

    def test_longer_exposure_and_longer_unbraced_length_reduce_capacity(self):
        base=axial_fire_resistance(.12,4.1175)['axial_resistance_kn']
        self.assertLess(axial_fire_resistance(.12,4.1175,30)['axial_resistance_kn'],base)
        self.assertLess(axial_fire_resistance(.12,5.)['axial_resistance_kn'],base)


if __name__=='__main__':
    unittest.main()
