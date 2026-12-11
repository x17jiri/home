"""Independent beam solution, strength bounds and removal of post restraints."""
from dataclasses import replace
from pathlib import Path
import unittest

import numpy as np
from Pynite import FEModel3D

from pbr_purlin_post_loss import member_check, without_posts
from roof_frame_3d import Timber, maximum_chord_departure, orient_section
from roof_frame_3d_house2 import Beam, Layout


class PurlinPostLossTests(unittest.TestCase):
    def test_removal_keeps_only_real_remaining_bearings(self):
        original = Layout.from_house(Path(__file__).with_name('house2.py'),
                                     saddles=True, rafter_connectors=False)
        layout = without_posts(original)
        self.assertFalse(layout.bases or layout.saddle_contacts or layout.purlin_joints)
        self.assertFalse(any(b.category in {'post', 'saddle', 'brace'} for b in layout.beams))
        self.assertFalse(any('post' in p.name or 'saddle' in p.name or 'BRACE' in p.name
                             for p in layout.pins))
        self.assertEqual(layout.gables, original.gables)
        self.assertEqual(layout.walls, original.walls)
        for b in layout.beams:
            if b.category == 'purlin':
                self.assertEqual(layout.chords[b.name], (.12, 5.369999999999999, 8.870000000000001))

    def test_bending_units_and_failure(self):
        beam = Beam('P', 'purlin', (0, 0, 0), (0, 9.39, 0), Timber(.18, .26, 'C22'))
        row = dict(Mz_abs_kNm=10., My_abs_kNm=0., axial_min_kN=0., axial_max_kN=0.,
                   shear_y_abs_kN=0., shear_z_abs_kN=0., torsion_abs_kNm=0.)
        check = member_check(beam, row)
        self.assertAlmostEqual(check['strong_bending_resistance_knm'], 55.77)
        self.assertAlmostEqual(check['bending_axial_utilisation'], 10/55.77)
        self.assertTrue(check['member_strength_pass'])
        self.assertFalse(member_check(beam, {**row, 'Mz_abs_kNm': 60.})['member_strength_pass'])
        thin = replace(beam, timber=Timber(.06, .26, 'C22'))
        self.assertLess(member_check(thin, row)['kcrit'], 1.)

    def test_shear_and_torsion_are_combined_conservatively(self):
        beam = Beam('P', 'purlin', (0, 0, 0), (0, 5, 0), Timber(.18, .26, 'C22'))
        row = dict(Mz_abs_kNm=0., My_abs_kNm=0., axial_min_kN=0., axial_max_kN=0.,
                   shear_y_abs_kN=10., shear_z_abs_kN=0., torsion_abs_kNm=0.)
        pure = member_check(beam, row)
        mixed = member_check(beam, {**row, 'shear_z_abs_kN': 10., 'torsion_abs_kNm': 1.})
        self.assertGreater(mixed['shear_torsion_utilisation'], 2*pure['shear_torsion_utilisation'])

    def test_solver_orientation_and_deflection_against_two_span_closed_form(self):
        m = FEModel3D()
        e, q, span = 8.375e9, 1000., 4.
        section = Timber(.18, .26, 'C22')
        m.add_material('T', e, .525e9, .3, 0)
        m.add_section('T', *section.properties)
        for name, y in (('A', 0), ('B', span), ('C', 2*span)):
            m.add_node(name, 0, y, 0)
            m.def_support(name, True, True, True, False, True, False)
        m.add_member('P', 'A', 'C', 'T', 'T')
        p = m.members['P']
        orient_section(p)
        m.add_member_dist_load('P', 'FZ', -q, -q, case='G')
        m.add_load_combo('G', {'G': 1})
        m.analyze_linear(check_stability=True)
        moment = max(abs(p.min_moment('Mz', 'G')), abs(p.max_moment('Mz', 'G')))
        self.assertAlmostEqual(moment, q*span**2/8, places=5)
        self.assertAlmostEqual(m.nodes['B'].RxnFZ['G'], 1.25*q*span, places=5)
        delta, _ = maximum_chord_departure(p, 'G', 0, span)
        x = np.linspace(0, span, 10001)
        inertia = .18*.26**3/12
        v = q/e/inertia*(span*x**3/16-x**4/24-span**3*x/48)
        self.assertAlmostEqual(delta, float(abs(v).max()), places=8)


if __name__ == '__main__':
    unittest.main()
