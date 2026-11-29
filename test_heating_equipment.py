"""Physical limits and analytical checks for provisional equipment estimates."""
import unittest
from math import exp
from heating_equipment import (HP_CAPACITY,HP_FLOW_L_H,HP_COOLING_A32_W7_KW,
    CP_WATER_WH_L_K,lmtd,bathroom_estimate,tank_conductance_kw_k,tank_charge_hours,tank_estimate,
    electrical_assessment)


class EquipmentChecks(unittest.TestCase):
    def test_three_phase_backup_shares_power_and_coincident_load_still_matters(self):
        r=electrical_assessment()
        self.assertLess(r['full_backup_current_a'],25)
        self.assertLess(r['limited_backup_current_a'],25)
        self.assertAlmostEqual(r['limited_backup_current_a']*230*3,3000)
        self.assertAlmostEqual(r['full_backup_current_a']*230*3,9000)
        self.assertAlmostEqual(r['dhw_booster_current_a']*230,2500)
        self.assertAlmostEqual(r['limited_backup_current_a']+r['backup_phase_remaining_a'],25)
        self.assertGreater(8+r['full_backup_current_a']+r['dhw_booster_current_a'],25)
        self.assertLess(r['outdoor_plus_limited_backup_plus_dhw_a_on_dhw_phase'],25)
        self.assertFalse(electrical_assessment(32)['full_backup_exceeds_main'])
        with self.assertRaises(ValueError):electrical_assessment(voltage_v=0)

    def test_selected_model_operating_points(self):
        self.assertEqual(dict(HP_CAPACITY[40])[-15],7.0)
        self.assertEqual(dict(HP_CAPACITY[55])[-15],5.7)
        self.assertEqual(HP_FLOW_L_H,1320)
        self.assertAlmostEqual(HP_COOLING_A32_W7_KW,8.3)

    def test_lmtd_equal_temperatures_and_invalid_approach(self):
        self.assertEqual(lmtd(20,20),20)
        self.assertTrue(15<lmtd(20,15)<20)
        with self.assertRaises(ValueError):lmtd(20,0)

    def test_reference_return_conserves_energy(self):
        for r in bathroom_estimate()['rows'].values():
            self.assertAlmostEqual(r['reference_w'],r['reference_water_l_h']*CP_WATER_WH_L_K*(50-r['reference_return_c']))
            self.assertLess(r['estimated_w_range'][1],r['reference_w'])
            self.assertGreater(r['estimated_w_range'][0],0)

    def test_target_reference_condition_restores_maximum_rating(self):
        r=bathroom_estimate()['rows']['maximum']
        matching=bathroom_estimate(50,r['reference_return_c'],20)['rows']['maximum']
        self.assertAlmostEqual(matching['estimated_w_range'][0],1450)
        self.assertAlmostEqual(matching['estimated_w_range'][1],1450)

    def test_coil_conductance_never_exceeds_water_heat_capacity(self):
        cw=HP_FLOW_L_H*CP_WATER_WH_L_K/1000
        for ua in (.01,.5,1,10,100):
            g=tank_conductance_kw_k(ua)
            self.assertGreater(g,0)
            self.assertLessEqual(g,cw)
            self.assertLessEqual(g,ua)
        self.assertAlmostEqual(tank_conductance_kw_k(1),cw*(1-exp(-1/cw)))

    def test_source_limited_charging_matches_energy_divided_by_power(self):
        hours=tank_charge_hours(10,20,60,2,100)
        self.assertAlmostEqual(hours,400*CP_WATER_WH_L_K*10/1000/2)

    def test_coil_limited_charging_matches_logarithmic_solution(self):
        ua=.5
        from math import log
        g=tank_conductance_kw_k(ua)
        expected=(400*CP_WATER_WH_L_K/1000)/g*log((60-40)/(60-50))
        self.assertAlmostEqual(tank_charge_hours(40,50,60,100,ua),expected,places=6)

    def test_warmer_primary_and_larger_coil_reduce_charging_time(self):
        self.assertLess(tank_charge_hours(30,50,60,7,1.5),tank_charge_hours(30,50,60,7,.5))
        self.assertLess(tank_charge_hours(30,50,60,7,1),tank_charge_hours(30,50,55,7,1))
        with self.assertRaises(ValueError):tank_charge_hours(30,55,55,7,1)

    def test_dhw_finishing_energy_and_higher_flow_pressure(self):
        r=tank_estimate()
        self.assertAlmostEqual(r['heater50to55_kwh'],2.32555555556)
        self.assertAlmostEqual(r['heater50to55_h'],r['heater50to55_kwh']/2.5)
        self.assertLess(r['comparable_pressure_kpa_range'][0],r['comparable_pressure_kpa_range'][1])

if __name__=='__main__':unittest.main()
