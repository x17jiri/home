"""Independent numerical and load-basis checks for the compact roof report."""
import copy
import math
from pathlib import Path
import unittest

from roof_report_calculations import bearing_checks,layer_audit,rafter
from roof_frame_3d_house2 import House2Inputs
from roof_heb_check import beam_effects,patch_resistance

ROOT=Path(__file__).resolve().parent


class RoofReportTests(unittest.TestCase):
    def setUp(self):self.inputs=House2Inputs(ROOT/'house2.py')

    def test_rafter_matches_independent_two_node_fe_solution(self):
        from Pynite import FEModel3D
        r=rafter(self.inputs);b,h=r['width_m'],r['height_m'];L=r['span_m']
        model=FEModel3D();model.add_material('C22',10e9,.63e9,.3,0)
        model.add_section('R',b*h,h*b**3/12,b*h**3/12,1e-5)
        model.add_node('A',0,0,0);model.add_node('B',L,0,0)
        model.add_member('R','A','B','C22','R')
        model.def_support('A',True,True,True,True,False,False)
        model.def_support('B',False,True,True,False,False,False)
        for case,q in [('G',r['qG_normal_kN_m']),('S',r['qS_normal_kN_m'])]:
            model.add_member_dist_load('R','Fy',-q*1000,-q*1000,case=case)
        model.add_load_combo('SLS',{'G':1,'S':1})
        model.add_load_combo('ULS',{'G':1.35,'S':1.5})
        model.analyze_linear(check_stability=True)
        beam=model.members['R']
        self.assertAlmostEqual(max(abs(beam.min_moment('Mz','ULS')),abs(beam.max_moment('Mz','ULS')))/1000,r['MEd_kNm'],places=9)
        shear_part=(r['qG_normal_kN_m']+r['qS_normal_kN_m'])*L**2/(8*(5/6)*630000*b*h)*1000
        self.assertAlmostEqual(abs(beam.deflection('dy',L/2,'SLS'))*1000+shear_part,r['instantaneous_mm'],places=8)
        self.assertAlmostEqual(r['final_mm'],1.8*r['deflection_G_mm']+r['deflection_S_mm'],places=10)

    def test_layer_bound_covers_actual_grid_but_not_real_one_metre_grid(self):
        actual=layer_audit(self.inputs)
        self.assertLessEqual(actual['upper_layer_line_mass_kg_m'],actual['design_line_mass_kg_m'])
        self.assertGreater(actual['local_layers_kg_m2_at_1m'],135.)
        altered=House2Inputs(ROOT/'house2.py')
        altered.cache['RAFTER_Y_POSITIONS']=tuple(-.11+i for i in range(10))
        with self.assertRaisesRegex(ValueError,'exceeds'):
            layer_audit(altered)

    def rows(self):
        return [dict(kind=kind,member=('R02E/PLATE_E' if kind=='rafter_plate' else 'TEST'),
            combination='ULS_111111',variant='test',F_vertical_kN=1.) for kind in
            ['rafter_plate','rafter_purlin','purlin_gable','purlin_midwall','post']]

    def test_permanent_only_bearing_can_govern_despite_smaller_force(self):
        rows=self.rows()
        rows += [dict(kind='purlin_midwall',member='P1',combination=combo,
            variant='test',F_vertical_kN=force) for combo,force in
            [('ULS_111111',100.),('ULS_000000',80.)]]
        check=next(t for t in bearing_checks(self.inputs,{'a':{'rows':rows}}) if t['key']=='purlin_midwall')
        self.assertEqual(check['demand']['combination'],'ULS_000000')
        self.assertAlmostEqual(check['strength_MPa'],.6*2.4/1.3)

    def test_plate_overhang_gets_no_continuous_support_enhancement(self):
        rows=self.rows()
        rows += [dict(kind='rafter_plate',member=name,combination='ULS_111111',
            variant='test',F_vertical_kN=10.) for name in ['R01E/PLATE_E','R02E/PLATE_E']]
        check=next(t for t in bearing_checks(self.inputs,{'a':{'rows':rows}}) if t['key']=='rafter_plate_plate')
        self.assertEqual(check['demand']['member'],'R01E/PLATE_E')
        self.assertAlmostEqual(check['strength_MPa'],.8*2.4/1.3)

    def test_heb_off_centre_point_load_and_uniform_load_match_fe(self):
        from Pynite import FEModel3D
        L,a,P,q=3.58,2.91,43.9,4.8
        r=beam_effects(L,a,P,q)
        model=FEModel3D();model.add_material('S235',210e9,210e9/2.6,.3,0)
        model.add_section('HEB',65.25e-4,1362e-8,3831e-8,42.16e-8)
        model.add_node('A',0,0,0);model.add_node('B',L,0,0)
        model.add_member('HEB','A','B','S235','HEB')
        model.def_support('A',True,True,True,True,False,False)
        model.def_support('B',False,True,True,False,False,False)
        model.add_member_dist_load('HEB','Fy',-q*1000,-q*1000,case='D')
        model.add_member_pt_load('HEB','Fy',-P*1000,a,case='D')
        model.add_load_combo('D',{'D':1});model.analyze_linear(check_stability=True)
        m=model.members['HEB']
        self.assertAlmostEqual(r['M_kNm'],max(abs(m.max_moment('Mz','D')),abs(m.min_moment('Mz','D')))/1000,places=8)
        self.assertAlmostEqual(r['RA_kN']+r['RB_kN'],P+q*L,places=10)
        u=abs(m.deflection('dy',r['deflection_x_m'],'D'))*1000
        self.assertAlmostEqual(r['bending_deflection_mm'],u,places=8)

    def test_heb_bearing_checks_include_web_buckling_reduction(self):
        internal=patch_resistance(160);end=patch_resistance(100,True)
        self.assertLess(internal['chi'],1.)
        self.assertGreater(internal['FRd_kN'],100.)
        self.assertGreater(end['FRd_kN'],100.)
        self.assertLess(end['FRd_kN'],internal['FRd_kN'])

    def test_heb_centred_load_limit_and_mirror_symmetry(self):
        L,P,q=4.,20.,2.
        middle=beam_effects(L,L/2,P,q)
        self.assertAlmostEqual(middle['M_kNm'],P*L/4+q*L**2/8,places=10)
        expected=P*L**3/(48*210e6*3831e-8)+5*q*L**4/(384*210e6*3831e-8)
        self.assertAlmostEqual(middle['bending_deflection_mm'],expected*1000,places=9)
        left=beam_effects(L,.9,P,q);right=beam_effects(L,L-.9,P,q)
        for key in ['M_kNm','V_kN','deflection_mm']:
            self.assertAlmostEqual(left[key],right[key],places=9)


if __name__=='__main__':unittest.main()
