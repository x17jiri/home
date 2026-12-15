"""Independent equilibrium and closed-form checks for the compact report."""
import math
import unittest

from ring_beam_report import uniform_case, shear_resistance, calculate
from ring_beam_width_comparison import section


class RingBeamReportTests(unittest.TestCase):
    def test_equal_spans_full_and_patterned_load_closed_form(self):
        L, q = 4., 10.
        r = uniform_case(L, L, q, q)
        self.assertAlmostEqual(r['middle_moment_kNm'], -q*L**2/8)
        self.assertAlmostEqual(r['spans'][0]['M_positive_kNm'], 9*q*L**2/128)
        self.assertAlmostEqual(r['reactions_kN'][1], 5*q*L/4)
        r = uniform_case(L, L, q, 0.)
        self.assertAlmostEqual(r['middle_moment_kNm'], -q*L**2/16)
        self.assertAlmostEqual(r['spans'][0]['M_positive_kNm'], 49*q*L**2/512)
        self.assertLess(r['reactions_kN'][2], 0)  # Do not silently drop uplift.

    def test_unequal_spans_match_independent_pynite(self):
        from Pynite import FEModel3D
        for q1, q2 in ((20., 20.), (20., 0.), (0., 20.)):
            L1, L2 = 5.25, 3.5
            r = uniform_case(L1, L2, q1, q2)
            model = FEModel3D()
            model.add_material('C', 30e6, 12e6, .2, 0)
            model.add_section('RC', .32*.33, .001, .001, .001)
            for name, x in (('A', 0), ('B', L1), ('C', L1+L2)):
                model.add_node(name, x, 0, 0)
                model.def_support(name, name=='A', True, True, True, True, False)
            for name, a, b, q, L in (('AB', 'A', 'B', q1, L1), ('BC', 'B', 'C', q2, L2)):
                model.add_member(name, a, b, 'C', 'RC')
                model.add_member_dist_load(name, 'FY', q, q, 0, L, case='Q')
            model.add_load_combo('Q', {'Q': 1})
            model.analyze_linear(check_stability=True)
            for i, name in enumerate(('A', 'B', 'C')):
                self.assertAlmostEqual(-model.nodes[name].RxnFY['Q'], r['reactions_kN'][i], places=7)
            for name, u in zip(('AB', 'BC'), r['spans']):
                member = model.members[name]
                mm = [member.moment('Mz', x/200*u['L_m'], 'Q') for x in range(201)]
                self.assertAlmostEqual(max(abs(v) for v in mm),
                                       max(abs(u['M_negative_kNm']), u['M_positive_kNm']), delta=.002)

    def test_characteristic_and_design_resistances_are_distinct(self):
        s = section(320., 330., 20.)
        raw = section(320., 330., 20., gamma_c=1., gamma_s=1., alpha_cc=1.)
        self.assertAlmostEqual(s['MRd_kNm'], 64.41157617086412)
        self.assertAlmostEqual(raw['MRd_kNm'], 77.27062689522688)
        self.assertLess(s['MRd_kNm'], raw['MRd_kNm'])
        v = shear_resistance(s)
        self.assertAlmostEqual(v['VRds_kN'], 2*math.pi*8**2/4/150*.9*265*(500/1.15)/1000)
        self.assertTrue(v['minimum_reinforcement_ok'] and v['spacing_ok'])

    def test_every_actual_load_case_is_covered_and_selected_section_passes(self):
        r = calculate()  # Includes per-case checks and source hashes.
        self.assertTrue(r['verified_concentrated_load_envelope'])
        self.assertTrue(r['passes'])
        self.assertLess(r['peak_line_kN_m'], r['qd_kN_m'])
        self.assertAlmostEqual(r['uniform'][0]['M_negative_kNm'], -53.59375)


if __name__ == '__main__':
    unittest.main()
