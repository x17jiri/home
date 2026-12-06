"""Equipment feed geometry and coordination without rendering or writing IFC."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

import ifcopenshell.util.placement
import numpy as np
from shapely.geometry import LineString, Point

from ifc_utils import House


class ElectricalEquipmentFeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(__file__).with_name("house2.py")
        with patch.object(sys, "argv", [str(source)]), \
             patch.object(House, "write"), redirect_stdout(StringIO()):
            cls.v = runpy.run_path(str(source))

    def test_heat_pump_feed_follows_unit_when_it_moves(self):
        v = self.v
        def endpoint():
            return next(row[2] for row in v["electrical_basement_three_phase_layout"]()
                        if row[0] == "Heat pump")
        pump = v["heat_pump"]
        before = endpoint()
        centre = v["sewer_fixture_center"](pump)
        self.assertAlmostEqual(before[0], centre[0])
        self.assertAlmostEqual(before[1], centre[1]+v["HEAT_PUMP_SIZE"][1]/2)
        location = pump.ObjectPlacement.RelativePlacement.Location
        original = location.Coordinates
        try:
            location.Coordinates = (original[0]+1.7, original[1]-.2, original[2])
            after = endpoint()
            self.assertAlmostEqual(after[0]-before[0], 1.7)
            self.assertAlmostEqual(after[1]-before[1], -.2)
        finally:
            location.Coordinates = original

    def test_independent_heater_feeds_reach_the_correct_casings(self):
        v = self.v
        feeds = {f["key"]: f for f in v["electrical_ground_equipment_layouts"]()}
        for key, unit, width in (
            ("hydrobox-backup", v["bathroom_hydrobox"], v["HYDROBOX_SIZE"][0]),
            ("dhw-booster", v["bathroom_water_heater"], v["DHW_TANK_SIZE"][0]),
        ):
            x, y = v["sewer_fixture_center"](unit)
            end = feeds[key]["route"][-1]
            if key == "hydrobox-backup":
                placement = ifcopenshell.util.placement.get_local_placement(unit.ObjectPlacement)
                local_end = np.linalg.inv(placement) @ np.array((*end, placement[2, 3], 1.))
                self.assertAlmostEqual(local_end[1], -v["HYDROBOX_SIZE"][1]/2)
                self.assertGreater(local_end[0], 0.)  # Side connection near the supporting wall.
                self.assertLess(local_end[0], width/2)
                route = feeds[key]["route"]
                self.assertLess(route[1][1], route[0][1]-.20)
                self.assertAlmostEqual(route[1][0], route[0][0])
            else:
                self.assertAlmostEqual(end[0], x-width/2)
                self.assertAlmostEqual(end[1], y)
        starts = [f["route"][0] for f in feeds.values()]
        self.assertEqual(len(set(starts)), 2)
        self.assertNotIn(v["electrical_board_ports"]()["0.05_sockets"], starts)
        for socket in v["electrical_room05_layout"]()["sockets"]:
            for feed in feeds.values():
                self.assertGreater(LineString(feed["route"]).distance(Point(socket[1])), .10)

    def test_bathroom_keeps_only_basin_socket_with_orthogonal_feed(self):
        layout = self.v["electrical_room05_layout"]()
        self.assertEqual({s[0] for s in layout["sockets"]}, {"basin"})
        routes = [LineString(layout[key]) for key in ("socket_feed", "socket_perimeter")]
        for _, point, _, _ in layout["sockets"]:
            self.assertLess(min(route.distance(Point(point)) for route in routes), 1e-8)
        feed = layout["socket_feed"]
        self.assertGreater(feed[1][0], feed[0][0])
        self.assertLess(feed[2][1], feed[1][1])
        for start, end in zip(feed, feed[1:]):
            self.assertTrue(abs(start[0]-end[0]) < 1e-8 or abs(start[1]-end[1]) < 1e-8)
        self.assertLess(routes[0].distance(routes[1]), 1e-8)

    def test_bathroom_light_does_not_follow_the_hep_lead(self):
        light = LineString(self.v["electrical_room05_layout"]()["lighting"])
        hep = LineString(self.v["bathroom_grounding_layout"]()["hep_route"])
        self.assertLess(light.intersection(hep).length, 1e-8)

    def test_heru_socket_is_separate_and_clear_of_casing(self):
        v = self.v
        feed = v["electrical_basement_ventilation_layout"]()
        _, y = v["sewer_fixture_center"](v["basement_recuperation"])
        self.assertEqual(feed["kind"], "socket")
        self.assertGreater(feed["route"][-1][1], y+v["RECUPERATION_SIZE"][0]/2)
        circuits = v["electrical_distribution_circuits"]()
        self.assertEqual(len(circuits), 35)
        self.assertEqual(len({c.key for c in circuits}), len(circuits))
        self.assertEqual(next(c for c in circuits if c.key == "ventilation").kind, "socket")
        for key in ("hydrobox-backup", "dhw-booster", "ventilation", "basement-Heat pump"):
            self.assertIn(key, v["electrical_circuit_ids"]())

    def test_board_specs_are_complete_and_keep_equipment_coordination(self):
        circuits = self.v["electrical_distribution_circuits"]()
        by_key = {c.key: c for c in circuits}
        for circuit in circuits:
            self.assertNotIn(circuit.protection, ("", "— A"))
            self.assertTrue(circuit.cable.startswith("CYKY-J "))
            self.assertTrue(circuit.phase)
            self.assertEqual(circuit.rcd_ma, 30)
            if circuit.kind == "light":
                self.assertEqual(circuit.rcd_type, "A")
                self.assertFalse(circuit.separate_rcd)
        for key in ("hydrobox-backup", "dhw-booster"):
            self.assertEqual(by_key[key].room, "0.04")
        pump = by_key["basement-Heat pump"]
        self.assertEqual(pump.protection, "C16")
        self.assertEqual(pump.rcd_type, "B")
        self.assertTrue(pump.separate_rcd)
        self.assertEqual(pump.phase, "L1–L3")
        self.assertEqual(by_key["hydrobox-backup"].protection, "B16")
        for key in ("fan-coils", "ventilation", "washing-machine"):
            self.assertEqual(by_key[key].rcd_type, "F")


if __name__ == "__main__":
    unittest.main()
