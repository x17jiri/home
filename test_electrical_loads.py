import unittest

from electrical_loads import CIRCUIT_PHASES, design_loads, phase_currents, report


class ElectricalLoadChecks(unittest.TestCase):
    def test_heat_pump_and_booster_are_not_treated_as_balanced_total_power(self):
        phases = phase_currents({"heat-pump": 1, "backup": 1, "dhw": 1})
        self.assertAlmostEqual(phases[0], 12.330127, places=5)
        self.assertAlmostEqual(phases[2], 23.199692, places=5)
        self.assertGreater(phases[2], 23)  # First shedding threshold, before household loads.

    def test_heat_shedding_cannot_fix_an_excessive_household_load(self):
        scenarios = report()["scenarios"]
        self.assertFalse(scenarios["hob_and_oven_source_and_dhw_shed"]["exceeds_25a"])
        overloaded = scenarios["hob_oven_dishwasher_source_and_dhw_shed"]
        self.assertTrue(overloaded["exceeds_25a"])
        self.assertGreater(overloaded["phase_a"][1], 25)

    def test_ventilation_excludes_disabled_afterheater(self):
        heru = next(load for load in design_loads() if load.key == "ventilation")
        self.assertEqual(heru.phase_a, (1.6, 0., 0.))
        self.assertAlmostEqual(heru.kva, .368)

    def test_cov_remains_supplied_when_heating_loads_are_shed(self):
        self.assertEqual(CIRCUIT_PHASES["cov-blower"], "L2")
        cov = next(load for load in design_loads() if load.key == "cov-blower")
        self.assertAlmostEqual(cov.kva, .1)
        self.assertAlmostEqual(cov.phase_a[1], 100/230)
        cooking = report()["scenarios"]["hob_and_oven_source_and_dhw_shed"]["phase_a"]
        self.assertAlmostEqual(cooking[1], (3500+100+200+100)/230)

    def test_agreed_phase_assignment_and_general_reserve_are_preserved(self):
        self.assertEqual(CIRCUIT_PHASES["dishwasher"], "L2")
        self.assertEqual(CIRCUIT_PHASES["washing-machine"], "L3")
        self.assertEqual(CIRCUIT_PHASES["cooker"], "L1–L3")
        self.assertNotIn("oven", CIRCUIT_PHASES)
        self.assertEqual(phase_currents({"dishwasher": 1, "washer": 1, "kitchen-sockets": 1}),
                         (10., 10., 10.))
        self.assertEqual(phase_currents({"dishwasher": 1}), (0., 10., 0.))
        self.assertEqual(phase_currents({"washer": 1}), (0., 0., 10.))
        loads = {load.key: load for load in design_loads()}
        self.assertAlmostEqual(loads["kitchen-sockets"].kva+loads["other"].kva, 4.)
        self.assertAlmostEqual(loads["hob"].phase_a[0], 3500/230)
        # Combining the connection must neither discard nor duplicate the oven load.
        self.assertAlmostEqual(loads["hob"].kva+loads["oven"].kva, 10.5)
        self.assertEqual(phase_currents({"hob": 1, "oven": 1}), (3500/230,)*3)

    def test_invalid_scenario_does_not_silently_hide_loads(self):
        for factors in ({"unknown": 1}, {"oven": -1}, {"oven": 1.1}):
            with self.assertRaises(ValueError):
                phase_currents(factors)


if __name__ == "__main__":
    unittest.main()
