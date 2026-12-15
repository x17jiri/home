"""Read shared floor formulas without executing the house generator."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from roof_frame_3d import HouseInputs
from roof_frame_3d_house2 import House2Inputs


class FloorInputTests(unittest.TestCase):
    def test_live_basement_floor_layers_with_both_readers(self):
        for reader in (HouseInputs, House2Inputs):
            with self.subTest(reader=reader.__name__):
                house = reader(Path(__file__).with_name('house2.py'))
                layers = house.get('BASEMENT_ROOM_FLOOR_LAYERS')
                thicknesses = house.get('BASEMENT_ROOM_FLOOR_THICKNESSES')
                for room, room_layers in layers.items():
                    expected = .005 + sum(thickness for _, thickness in room_layers)
                    self.assertAlmostEqual(thicknesses[room], expected)
                self.assertAlmostEqual(house.get('BASEMENT_FLOOR_THICKNESS'), .085)
                self.assertAlmostEqual(thicknesses['S.03'], .075)
                self.assertAlmostEqual(thicknesses['S.05'], .105)
                heights = house.get('BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS')
                self.assertAlmostEqual(heights['S.05']-heights['S.04'], .020)

    def test_nested_unpacking_scopes_and_duplicate_dictionary_keys(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)/'data.py'
            path.write_text("raise RuntimeError('must not execute')\n"
                            "thickness = 99\n"
                            "layers = {'room': (('a', .02), ('b', .06))}\n"
                            "totals = {room: sum(thickness for _, thickness in rows) "
                            "for room, rows in layers.items()}\n"
                            "duplicates = {key: value for key, value in ((1, 2), (1, 3))}\n")
            for reader in (HouseInputs, House2Inputs):
                data = reader(path)
                self.assertAlmostEqual(data.get('totals')['room'], .08)
                self.assertEqual(data.get('duplicates'), {1: 3})
                self.assertEqual(data.local_values, {})
                self.assertEqual(data.get('thickness'), 99)

    def test_unsupported_code_is_rejected_and_local_scope_restored(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)/'data.py'
            path.write_text("bad = {key: __import__('os') for key in (1,)}\n"
                            "bad_items = (1, 2).items()\n"
                            "bad_target = {key: 1 for obj.attr in (1,)}\n"
                            "bad_unpack = {a: b for a, b in ((1,),)}\n")
            for reader in (HouseInputs, House2Inputs):
                data = reader(path)
                for name in ('bad', 'bad_items', 'bad_target', 'bad_unpack'):
                    with self.subTest(reader=reader.__name__, name=name):
                        with self.assertRaises(ValueError):
                            data.get(name)
                        self.assertEqual(data.local_values, {})

    def test_cov_profile_uses_live_basement_floor_and_downhill_route(self):
        from cov_route import profile_data
        data = profile_data()
        house = HouseInputs(Path(__file__).with_name('house2.py'))
        expected = (data['levels']['origin']+house.get('BASEMENT_FLOOR_START')
                    +house.get('BASEMENT_FLOOR_THICKNESS'))
        self.assertAlmostEqual(data['levels']['basement'], expected)
        self.assertTrue(all(segment['slope'] > 0 for segment in data['segments']))
        self.assertEqual(len(data['nodes']), 6)


if __name__ == '__main__':
    unittest.main()
