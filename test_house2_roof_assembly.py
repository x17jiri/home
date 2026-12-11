"""Roof revision: actual layer geometry, clear cavity and preserved exterior profile."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

import ifcopenshell.geom
import numpy as np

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
            for zone in ("Kitchen", "Garden"):
                lining = [layer for layer in layers if layer.Name.startswith(f"{side} {zone} Fermacell ")]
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

    def test_sloped_installation_cavity_and_unchanged_thermal_envelope(self):
        v = self.v
        for side in ("East", "West"):
            membrane = next(layer for layer in v["roof_layers"] if layer.Name.startswith(side+" INTELLO"))
            lining = [layer for layer in v["roof_layers"]
                      if layer.Name.startswith(side+" ") and layer.material_name == "Gypsum fibreboard"]
            top = max(layer.z_offset+layer.thickness for layer in lining)
            self.assertAlmostEqual(membrane.z_offset-top, .040)
            self.assertFalse(any(layer.material_name == "Thermal insulation"
                and layer.plane is membrane.plane and layer.z_offset < membrane.z_offset
                for layer in v["roof_layers"]))
        self.assertAlmostEqual(v["FLAT_VAPOUR_BARRIER_TOP_Z"],
                               v["ROOF_REFERENCE_FLAT_LINING_BOTTOM_Z"]+.07025)
        self.assertAlmostEqual(v["RAFTER_HEIGHT"]+v["THERMAL_INSULATION_UNDER_RAFTERS"], .400)

    @staticmethod
    def bounds(element):
        settings = ifcopenshell.geom.settings()
        settings.set(settings.USE_WORLD_COORDS, True)
        shape = ifcopenshell.geom.create_shape(settings, element)
        vertices = np.asarray(shape.geometry.verts).reshape(-1, 3)
        return vertices.min(axis=0), vertices.max(axis=0)

    def test_kitchen_covers_saddles_and_rear_retains_more_height(self):
        v = self.v
        self.assertAlmostEqual(v["KITCHEN_GYPSUM_PLASTERBOARD_BOTTOM_Z"]-v["UPPER_FINISHED_FLOOR_HEIGHT"],
                               3.0495599584046)
        self.assertAlmostEqual(v["FLAT_GYPSUM_PLASTERBOARD_BOTTOM_Z"]-v["UPPER_FINISHED_FLOOR_HEIGHT"],
                               3.3095599584046)
        for zone, y0, y1, bottom_z in v["ROOF_LINING_ZONES"]:
            self.assertAlmostEqual(v["roof_lining_bottom_at"](v["HOUSE_WIDTH"]/2, (y0+y1)/2), bottom_z)
            for plane in (v["roof_east"], v["roof_west"]):
                x = v["roof_lining_junction_x"](plane, bottom_z)
                sloped_z = v["plane_height_at"](*v["offset_plane"](
                    *plane.points, offset=v["GYPSUM_PLASTERBOARD_BOTTOM"]), x=x, y=y0)
                self.assertAlmostEqual(sloped_z, bottom_z)
        for saddle in v["purlin_saddles"]:
            lo, hi = self.bounds(saddle)
            self.assertLess(hi[1], v["ROOF_LINING_STEP_Y"])
            stack = [self.bounds(layer) for layer in v["roof_layers"]
                     if layer.Name.startswith("Horizontal Kitchen Fermacell ")]
            for low, high in stack:
                self.assertLessEqual(low[0], lo[0])
                self.assertGreaterEqual(high[0], hi[0])
                self.assertLessEqual(low[1], lo[1])
                self.assertGreaterEqual(high[1], hi[1])
            self.assertAlmostEqual(lo[2]-max(high[2] for low, high in stack), .040)
        for layer in v["roof_layers"]:
            if layer.material_name == "Gypsum fibreboard":
                openings = [rel.RelatedOpeningElement.Name for rel in layer.HasOpenings]
                self.assertFalse(any("Sedlo" in name for name in openings))

    def test_masonry_closes_the_ceiling_step_including_above_openings(self):
        v = self.v
        self.assertNotIn("roof_lining_step", v)
        settings = ifcopenshell.geom.settings()
        settings.set(settings.USE_WORLD_COORDS, True)
        shape = ifcopenshell.geom.create_shape(settings, v["wall_living_room_back_u"])
        vertices = np.asarray(shape.geometry.verts).reshape(-1, 3)
        faces = np.asarray(shape.geometry.faces).reshape(-1, 3)
        triangles = vertices[faces]
        a = triangles[:, 0]
        edge1, edge2 = triangles[:, 1]-a, triangles[:, 2]-a
        direction = np.array((0., 1., 0.))
        h = np.cross(direction, edge2)
        det = np.einsum('ij,ij->i', edge1, h)
        valid = abs(det) > 1e-9
        inv = np.divide(1., det, out=np.zeros_like(det), where=valid)

        def inside_masonry(point):
            s = point-a
            u = inv*np.einsum('ij,ij->i', s, h)
            q = np.cross(s, edge1)
            w = inv*(q@direction)
            t = inv*np.einsum('ij,ij->i', edge2, q)
            hit = valid & (u >= -1e-9) & (w >= -1e-9) & (u+w <= 1+1e-9) & (t > 1e-9)
            # A ray on a triangulation seam meets the same wall face twice.
            return len(np.unique(np.round(t[hit], 8))) % 2 == 1

        bottom = v["KITCHEN_GYPSUM_PLASTERBOARD_BOTTOM_Z"]
        left = v["roof_lining_junction_x"](v["roof_east"], bottom)
        right = v["roof_lining_junction_x"](v["roof_west"], bottom)
        for x in np.linspace(left+.01, right-.01, 21):
            top = v["roof_lining_bottom_at"](x, v["ROOF_LINING_STEP_Y"]+.01)
            for z in np.linspace(bottom+.001, top-.001, 3):
                for dy in (-.10, 0., .10):
                    point = np.array((x, v["ROOF_LINING_STEP_Y"]+dy, z))
                    self.assertTrue(inside_masonry(point), f"Unclosed ceiling step at {point}")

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
