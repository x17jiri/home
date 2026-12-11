import unittest

from electrical_loads import CIRCUIT_PHASES, design_loads, phase_currents, report


class ElectricalLoadChecks(unittest.TestCase):
    def test_heat_pump_and_booster_are_assigned_to_distinct_phases(self):
        phases=phase_currents({'heat-pump':1,'backup':1,'dhw':1})
        self.assertAlmostEqual(phases[0],2500/230)
        self.assertAlmostEqual(phases[1],3000/230)
        self.assertAlmostEqual(phases[2],16.3)
        self.assertEqual(report()['nominal_main_breaker_a'],32)

    def test_all_maxima_are_not_claimed_to_fit_main_breaker(self):
        self.assertTrue(report()['scenarios']['all_connected_maxima']['exceeds_32a'])
        self.assertLess(max(phase_currents({'hob':1,'oven':1})),32)
        self.assertGreater(max(phase_currents({'heat-pump':1,'washer':1,'kitchen-sockets':1})),32)

    def test_ventilation_excludes_disabled_afterheater(self):
        heru = next(load for load in design_loads() if load.key == "ventilation")
        self.assertEqual(heru.phase_a, (0., 1.6, 0.))
        self.assertAlmostEqual(heru.kva, .368)

    def test_cov_remains_supplied_when_heating_loads_are_shed(self):
        self.assertEqual(CIRCUIT_PHASES["cov-blower"], "L2")
        cov = next(load for load in design_loads() if load.key == "cov-blower")
        self.assertAlmostEqual(cov.kva, .1)
        self.assertAlmostEqual(cov.phase_a[1], 100/230)
        cooking = report()["scenarios"]["hob_and_oven_source_and_dhw_shed"]["phase_a"]
        self.assertAlmostEqual(cooking[1], (3500+100+200+100)/230+1.6)

    def test_agreed_phase_assignment_and_general_reserve_are_preserved(self):
        self.assertEqual(CIRCUIT_PHASES["dishwasher"], "L2")
        self.assertEqual(CIRCUIT_PHASES["washing-machine"], "L3")
        self.assertEqual(CIRCUIT_PHASES["cooker"], "L1+L2")
        self.assertEqual(CIRCUIT_PHASES["oven"], "L1")
        self.assertEqual(phase_currents({"dishwasher": 1, "washer": 1, "kitchen-sockets": 1}),
                         (0., 10., 20.))
        self.assertEqual(phase_currents({"dishwasher": 1}), (0., 10., 0.))
        self.assertEqual(phase_currents({"washer": 1}), (0., 0., 10.))
        loads = {load.key: load for load in design_loads()}
        self.assertAlmostEqual(loads["kitchen-sockets"].kva+loads["other"].kva, 4.)
        self.assertAlmostEqual(loads["hob"].phase_a[0], 3500/230)
        # Splitting circuits must neither discard nor duplicate the oven load.
        self.assertAlmostEqual(loads["hob"].kva+loads["oven"].kva, 10.5)
        self.assertEqual(phase_currents({"hob": 1, "oven": 1}), (7000/230, 3500/230, 0.))

    def test_invalid_scenario_does_not_silently_hide_loads(self):
        for factors in ({"unknown": 1}, {"oven": -1}, {"oven": 1.1}):
            with self.assertRaises(ValueError):
                phase_currents(factors)

    def test_garage_fan_stays_on_l3_when_heating_loads_are_shed(self):
        fan = next(load for load in design_loads() if load.key == "garage-fan")
        self.assertAlmostEqual(fan.kva, .020)
        self.assertEqual(fan.phase_a[:2], (0., 0.))
        self.assertAlmostEqual(fan.phase_a[2], 20/230)
        cooking = report()["scenarios"]["hob_and_oven_source_and_dhw_shed"]["phase_a"]
        self.assertAlmostEqual(cooking[2], (100+200+300+20)/230)


if __name__ == "__main__":
    unittest.main()
