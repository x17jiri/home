"""Checks of solar acceptance and reserved electrical/hydraulic capacity."""
import unittest

from heating_design import admission, hydraulic_design, BRANCH_FLOWS
from heating_checks import FCU_DATA, CP_WATER
from heating_equipment import HP_MAX_FLOW_L_MIN, HP_FLOW_L_H


class DesignTests(unittest.TestCase):
    def test_restore_reserves_each_phase_and_prioritises_source(self):
        r=admission([7,7,7])
        self.assertTrue(r['source_allowed'])
        self.assertTrue(r['rod_allowed'])
        self.assertEqual(r['source_reservation_a'][0],0)
        self.assertAlmostEqual(r['source_reservation_a'][1]*230,3000)
        self.assertAlmostEqual(r['source_reservation_a'][2],16.3)
        self.assertFalse(admission([2,2,12])['source_allowed'])
        self.assertFalse(admission([2,2,12])['rod_allowed'])
        self.assertTrue(admission([20,2,2])['source_allowed'])
        self.assertFalse(admission([20,2,2])['rod_allowed'])
        self.assertTrue(admission([12,12,20],source_running=True)['rod_allowed'])
        with self.assertRaises(ValueError):admission([-1,0,0])

    def test_initial_balancing_flows_match_source_and_allow_cooling_spread(self):
        self.assertEqual(sum(BRANCH_FLOWS.values()),HP_FLOW_L_H)
        self.assertLess(sum(BRANCH_FLOWS.values())/60,HP_MAX_FLOW_L_MIN)
        # A 3.33 kW living-room envelope is carried with approximately 5 K rise.
        self.assertLess(3330/(BRANCH_FLOWS['1.01']*CP_WATER),5.1)

    def test_living_branch_includes_valve_and_fits_pressure_budget(self):
        # Synthetic independent six-emitter test, not a snapshot of the report.
        rooms=tuple(BRANCH_FLOWS)
        winter={'budgets':{r:dict(model='SL 1000 DC' if r=='1.01' else
            'Reverso BT400' if r=='0.05' else 'SL 600 DC',budget_w=500)
            for r in rooms}}
        summer={'room_sensible_peaks':{r:dict(total_w=600)
            for r in (*rooms,'1.02','1.03')}}
        h=hydraulic_design(winter,summer)
        self.assertEqual(h['branches']['1.01']['inner_diameter_mm'],26)
        self.assertGreater(h['diverting_valve_kpa'],4)
        self.assertLess(h['maximum_path_kpa'],h['available_head_kpa'])
        for b in h['branches'].values():
            self.assertAlmostEqual(b['heating_delta_k']*b['flow_l_h']*CP_WATER,500)


if __name__=='__main__':
    unittest.main()
