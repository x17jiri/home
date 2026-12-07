"""Check RCD conductor paths and complete exports without IFC or Blender."""

from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock

from electrical_schematic import Circuit, add_distribution_board, specify_circuits


class BoardSchematicTests(unittest.TestCase):
    def test_neutrals_pass_through_individual_devices_while_pe_bypasses_them(self):
        circuits = specify_circuits((
            Circuit("ground-lighting", "1.NP", "Podlaží, vstup a schodiště", "light"),
            Circuit("basement-Heat pump", "Suterén", "TČ", "three_phase_appliance"),
        ))
        drawing = MagicMock()
        house = SimpleNamespace(add_drawing=MagicMock(return_value=drawing))
        add_distribution_board(house, circuits)
        lines = {call.kwargs["name"]: call.args[:2]
                 for call in drawing.add_line.call_args_list}
        boxes = {call.kwargs["name"]: call.args[:2]
                 for call in drawing.add_rectangle.call_args_list}
        neutral_bar = lines["rozvadec Neutral supply bar before RCDs"]
        earth_bar = lines["rozvadec Protective-earth bar"]
        for index in (1, 2):
            prefix = f"rozvadec FA{index:02}"
            lower, upper = boxes[f"{prefix} Residual-current device"]
            supply = lines[f"{prefix} Neutral supply before RCD"]
            outgoing = lines[f"{prefix} Neutral after own RCD"]
            pe = lines[f"{prefix} PE cable conductor"]
            self.assertEqual(supply[0][1], neutral_bar[0][1])
            self.assertEqual(supply[1][1], upper[1])
            self.assertEqual(outgoing[0][1], lower[1])
            self.assertLess(outgoing[1][1], earth_bar[0][1])
            self.assertEqual(pe[1][1], earth_bar[0][1])
            self.assertLess(max(p[1] for p in pe), lower[1])
        labels = [call.args[1] for call in drawing.add_text.call_args_list]
        self.assertTrue(any("3×25 A/B" in value for value in labels))
        self.assertTrue(any("C16 / 3P" in value for value in labels))
        self.assertTrue(any("3×32 A" in value and "InA ≥ 40 A" in value for value in labels))
        # Every note must remain inside this drawing's -40 mm lower camera bound.
        notes = [call for call in drawing.add_text.call_args_list
                 if "Design note" in call.kwargs.get("name", "")]
        self.assertTrue(all(call.args[0][1] > -.04 for call in notes))
        self.assertFalse(any("doplnit" in value or "— A" in value for value in labels))

    def test_rejects_unspecified_protection_instead_of_publishing_blanks(self):
        with self.assertRaises(ValueError):
            add_distribution_board(MagicMock(), [Circuit("unfinished", "", "", "light")])


if __name__ == "__main__":
    unittest.main()
