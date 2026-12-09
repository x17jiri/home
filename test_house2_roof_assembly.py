"""Roof revision: actual layer geometry, clear cavity and preserved exterior profile."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

from ifc_utils import House
from roof_frame_3d import HouseInputs


class RoofAssemblyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(__file__).with_name("house2.py")
        with patch.object(sys, "argv", [str(source)]), patch.object(House, "write"), redirect_stdout(StringIO()):
            cls.v = runpy.run_path(str(source))

    def test_actual_boarding_membrane_and_three_separate_lining_layers(self):
        v = self.v
        layers = v["roof_layers"]
        for side in ("East", "West", "Horizontal"):
            lining = [layer for layer in layers if layer.Name.startswith(side+" Fermacell ")]
            self.assertEqual(len(lining), 3)
            self.assertTrue(all(layer.material_name == "Gypsum fibreboard" for layer in lining))
            self.assertTrue(all(abs(layer.thickness-.010) < 1e-9 for layer in lining))
            membrane = [layer for layer in layers if layer.Name.startswith(side+" INTELLO")]
            self.assertEqual(len(membrane), 1)
            self.assertAlmostEqual(membrane[0].thickness, .00025)
        boarding = [layer for layer in layers if "Timber boarding" in layer.Name]
        self.assertEqual(len(boarding), 2)
        self.assertTrue(all(layer.material_name == "Wood" and abs(layer.thickness-.024)<1e-9 for layer in boarding))
        self.assertFalse(any("MDF" in layer.Name or "OSB" in layer.Name for layer in layers))
        underlays = [layer for layer in layers if "SOLITEX MENTO 3000" in layer.Name]
        self.assertEqual(len(underlays), 2)
        self.assertTrue(all(abs(layer.thickness-.00045)<1e-9 for layer in underlays))

    def test_installation_cavity_is_forty_mm_and_unfilled(self):
        v = self.v
        for side in ("East", "West", "Horizontal"):
            membrane = next(layer for layer in v["roof_layers"] if layer.Name.startswith(side+" INTELLO"))
            lining = [layer for layer in v["roof_layers"] if layer.Name.startswith(side+" Fermacell ")]
            top = max(layer.z_offset+layer.thickness for layer in lining)
            self.assertAlmostEqual(membrane.z_offset-top, .040)
            self.assertFalse(any(layer.material_name == "Thermal insulation"
                and layer.plane is membrane.plane and layer.z_offset < membrane.z_offset
                for layer in v["roof_layers"]))
        self.assertAlmostEqual(v["RAFTER_HEIGHT"]+v["THERMAL_INSULATION_UNDER_RAFTERS"], .400)

    def test_ridge_eaves_and_floor_levels_are_preserved(self):
        v = self.v
        # Exterior reference before the December 2026 material revision.
        self.assertAlmostEqual(v["roof_tiles_top_z"], 8.14515660079953)
        self.assertAlmostEqual(v["roof_tiles_lowest_z"], 4.501912913187703)
        self.assertAlmostEqual(v["ROOF_EAVE_CUT_Z"], 4.33)
        self.assertAlmostEqual(v["UPPER_FINISHED_FLOOR_HEIGHT"], 3.155)
        self.assertAlmostEqual(v["GROUND_FINISHED_FLOOR_ELEVATION"], 418.07)
        self.assertAlmostEqual(v["roof_angle_degrees"], 35.964234402983365)
        self.assertAlmostEqual(v["plasterboard_height_at_wall"], 1.221651325785, places=6)

    def test_restricted_reader_sees_the_same_adjusted_support_geometry(self):
        inputs = HouseInputs(Path(__file__).with_name("house2.py"))
        for name in ("WALL_PLATE_Z", "PURLIN_Z", "ROOF_EAVE_CUT_Z", "GYPSUM_PLASTERBOARD_BOTTOM"):
            self.assertAlmostEqual(inputs.get(name), self.v[name])


if __name__ == "__main__":
    unittest.main()
