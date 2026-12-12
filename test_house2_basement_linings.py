"""Check cold-side lining clearances without changing structural supports."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

import ifcopenshell.geom
import ifcopenshell.util.element as element
import ifcopenshell.util.placement
import ifcopenshell.util.representation
import ifcopenshell.util.shape
import numpy as np
from shapely.geometry import Polygon, box

from ifc_utils import House


class BasementLiningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(__file__).with_name("house2.py")
        with patch.object(sys, "argv", [str(source)]), patch.object(House, "write"), \
             redirect_stdout(StringIO()):
            cls.v = runpy.run_path(str(source))
        cls.settings = ifcopenshell.geom.settings()
        cls.settings.set(cls.settings.USE_WORLD_COORDS, True)

    def geometry(self, product):
        return ifcopenshell.geom.create_shape(self.settings, product)

    def test_street_access_retaining_walls_follow_each_room_floor(self):
        v=self.v
        with patch.object(v['house'], 'add_drawing') as create:
            v['add_exterior_view']('pohled_ulice',(4.37,-2),(0,1,0))
        rectangles=create.return_value.add_rectangle.call_args_list
        for label,room in (('Garage','S.03'),('S.05 entrance','S.04')):
            walls=[call for call in rectangles if call.kwargs.get('name','').startswith(label+' retaining wall')]
            self.assertEqual(len(walls),2)
            for call in walls:
                self.assertAlmostEqual(call.args[0][1],v['BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS'][room])

    def bounds(self, product):
        shape = self.geometry(product)
        points = np.asarray(shape.geometry.verts).reshape(-1, 3)
        return points.min(0), points.max(0)

    def test_linings_are_cold_side_and_leave_s05_and_structural_bounds_unchanged(self):
        v = self.v
        self.assertEqual(len(v["basement_insulated_linings"]), 3)
        s05 = v["basement_rooms_by_id"]["S.05"]
        self.assertTrue(v["basement_finished_room_regions"]["S.05"].equals(s05))
        np.testing.assert_allclose(s05.bounds, (6.27, .27, 8.47, 5.22))
        for lining, (room_id, footprint) in zip(v["basement_insulated_linings"],
                                               v["basement_lining_footprints"]):
            self.assertLess(footprint.difference(v["basement_rooms_by_id"][room_id]).area, 1e-9)
            self.assertLess(footprint.intersection(s05).area, 1e-9)
            self.assertFalse(element.get_pset(lining, "Pset_WallCommon", "LoadBearing"))
        for room in v["basement_room_floors"]:
            lo, hi = self.bounds(room)
            self.assertAlmostEqual(lo[2], v["BASEMENT_FLOOR_START"]+.005)
            self.assertAlmostEqual(hi[2], v["BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS"][room.room_id])
            expected = {"S.01": .08, "S.02": .08, "S.03": .07, "S.04": .08, "S.05": .10}
            self.assertAlmostEqual(hi[2]-lo[2], expected[room.room_id])

    def test_chimney_clearance_and_lining_corner_have_no_overlap(self):
        v = self.v
        cx, cy = v["CHIMNEY_CENTER"]
        sx, sy = v["CHIMNEY_SIZE"]
        chimney = box(cx-sx/2, cy-sy/2, cx+sx/2, cy+sy/2)
        footprints = [p for _, p in v["basement_lining_footprints"]]
        self.assertAlmostEqual(footprints[1].distance(chimney), .03)
        for index, first in enumerate(footprints):
            for second in footprints[index+1:]:
                self.assertLess(first.intersection(second).area, 1e-9)

    def test_existing_passages_are_physically_cut_through_complete_lining(self):
        v = self.v
        for index in (0, 2):
            lining = v["basement_insulated_linings"][index]
            self.assertEqual(len(lining.HasOpenings), 1)
            opening = lining.HasOpenings[0].RelatedOpeningElement
            lo, hi = self.bounds(opening)
            axis = 1 if index == 0 else 0
            self.assertAlmostEqual(hi[axis]-lo[axis], 1.)
            self.assertAlmostEqual(hi[2]-lo[2], 2.015)
            shape = self.geometry(lining)
            expected_volume = lining.thickness*(lining.length*lining.height-1.*2.015)
            self.assertAlmostEqual(ifcopenshell.util.shape.get_volume(shape.geometry), expected_volume)

    def test_heru_clears_the_finished_wall_and_retains_front_service_space(self):
        v = self.v
        lo, hi = self.bounds(v["basement_recuperation"])
        room = v["basement_finished_room_regions"]["S.05"]
        self.assertAlmostEqual(lo[0]-room.bounds[0], .05)
        self.assertAlmostEqual(room.bounds[3]-hi[1], .05)
        self.assertAlmostEqual(lo[2]-v["BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS"]["S.05"], .8)
        self.assertGreaterEqual(v["BASEMENT_FINISHED_CEILING_Z"]-hi[2], .3)
        self.assertGreaterEqual(v["recuperation_door_clearance"], .15)
        self.assertAlmostEqual(v["recuperation_door_clearance"], .154)
        service = v["basement_recuperation_service_region"]
        self.assertTrue(room.covers(service))
        self.assertAlmostEqual(service.bounds[0], hi[0])
        self.assertAlmostEqual(service.bounds[2]-service.bounds[0], .8)
        self.assertGreater(service.bounds[1], v["basement_upper_end_y"])
        self.assertEqual(v["stair_landing_posts"], ())
        for room_floor in v["basement_room_floors"]:
            self.assertTrue(Polygon(room_floor.outline).equals(
                v["basement_finished_room_regions"][room_floor.room_id]))

    def test_floor_materials_thresholds_and_stair_datum_follow_each_room(self):
        v = self.v
        for floor in v["basement_room_floors"]:
            for actual, expected in zip(floor.layers, v["BASEMENT_ROOM_FLOOR_LAYERS"][floor.room_id], strict=True):
                self.assertEqual(actual[0], expected[0])
                self.assertAlmostEqual(actual[1], expected[1])
            self.assertFalse(element.get_pset(floor, "Pset_SlabCommon", "LoadBearing"))
        self.assertAlmostEqual(v["BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS"]["S.05"]
                               -v["BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS"]["S.04"], .02)
        self.assertAlmostEqual(v["BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS"]["S.05"]
                               -v["BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS"]["S.02"], .02)
        for opening in (v["basement_stairway_opening"], v["basement_garden_opening"]):
            lo, _ = self.bounds(opening)
            self.assertAlmostEqual(lo[2], v["BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS"]["S.05"])
        for waterproofing in v["basement_floor_waterproofing"]:
            lo, hi = self.bounds(waterproofing)
            self.assertAlmostEqual(lo[2], v["BASEMENT_FLOOR_START"])
            self.assertAlmostEqual(hi[2]-lo[2], .005)
        self.assertAlmostEqual(v["BASEMENT_STAIR_RISE"],
                               v["GROUND_FLOOR_THICKNESS"]-v["BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS"]["S.05"])

    def test_basement_flights_join_finished_floors_and_split_middle_landings(self):
        v = self.v
        lower, upper = v["basement_lower_stairs"], v["basement_upper_stairs"]
        self.assertEqual((lower.risers, upper.risers), (6, 8))
        self.assertAlmostEqual(lower.width, 1.15)
        self.assertAlmostEqual(upper.width, 1.)
        self.assertAlmostEqual(lower.tread_length, .27)
        self.assertAlmostEqual(upper.tread_length, .27)
        self.assertAlmostEqual(lower.riser_height, upper.riser_height)
        self.assertAlmostEqual(lower.start_height+v["basement"].elevation,
                               v["BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS"]["S.05"])
        self.assertAlmostEqual(upper.end_height+v["basement"].elevation,
                               v["GROUND_FLOOR_THICKNESS"])
        lo, hi = self.bounds(v["basement_middle_stair_landing"])
        np.testing.assert_allclose(lo[:2], (6.27, .27))
        np.testing.assert_allclose(hi[:2], (7.295, 1.32))
        self.assertAlmostEqual(hi[2], lower.end_height+v["basement"].elevation+lower.riser_height)
        self.assertAlmostEqual(hi[2], upper.start_height+v["basement"].elevation)

    def test_split_landing_supports_and_protected_steel_frames_have_real_meshes(self):
        v = self.v
        self.assertEqual(v['basement_lower_stairs'].treads, 5)
        self.assertAlmostEqual(v['landing_girder_ys'][1], 1.085)
        self.assertTrue(v['basement_split_stair_supports'])
        flights = (v['basement_upper_stairs'], v['lower_stairs'], v['upper_stairs'])
        for flight in flights:
            self.assertEqual(flight.stringer_position, 'none')
            self.assertEqual(len(flight.steel_beams), 2)
            self.assertAlmostEqual(flight.tread_thickness, .06)
            props = element.get_pset(flight, 'BBIM_SteelStairFrame')
            self.assertAlmostEqual(props['BoxDepth'], .16)
            self.assertEqual(props['ProtectedSides'], 4)
            for beam in flight.steel_beams:
                self.assertEqual(beam.ObjectType, 'IPE120')
        for part in (*v['basement_split_stair_supports'], *v['steel_stair_frame_components']):
            lo, hi = self.bounds(part)
            self.assertTrue(np.all(np.isfinite(lo)))
            self.assertTrue(np.all(hi-lo > 1e-8), part.Name)

    def test_flight_edges_align_between_floors_with_a_50mm_gap(self):
        v = self.v
        for upper_key, lower_key, lower_width in (
            ('basement_upper_stairs', 'basement_lower_stairs', 1.15),
            ('upper_stairs', 'lower_stairs', 1.18),
        ):
            upper, lower = v[upper_key], v[lower_key]
            upper_min, upper_max = self.bounds(upper.flight)
            lower_min, lower_max = self.bounds(lower.flight)
            self.assertAlmostEqual(upper_min[0], 6.27)
            self.assertAlmostEqual(upper_max[0], 7.27)
            self.assertAlmostEqual(lower_min[0], 7.32)
            self.assertAlmostEqual(lower_max[0]-lower_min[0], lower_width)
            self.assertAlmostEqual(lower_min[0]-upper_max[0], .05)
        self.assertAlmostEqual(self.bounds(v['upper_stairs'].flight)[0][0], v['GROUND_STAIR_LEFT_X'])

    def test_elliptical_plan_b_still_builds_without_modifying_the_source(self):
        source = Path(__file__).with_name('house2.py')
        text = source.read_text()
        original = 'BASEMENT_STAIR_LAYOUT = "split_landing"'
        self.assertEqual(text.count(original), 1)
        namespace = {'__file__': str(source), '__name__': '__plan_b_check__'}
        with patch.object(sys, 'argv', [str(source)]), patch.object(House, 'write'), \
             redirect_stdout(StringIO()):
            exec(compile(text.replace(original, 'BASEMENT_STAIR_LAYOUT = "elliptical"'),
                         str(source), 'exec'), namespace)
        self.assertIsNone(namespace['basement_split_layout'])
        self.assertEqual(namespace['basement_lower_stairs'].risers, 7)
        self.assertEqual(namespace['basement_upper_stairs'].risers, 8)
        self.assertAlmostEqual(namespace['basement_upper_stairs'].width, 1.)
        self.assertGreaterEqual(min(namespace['basement_winder_layout']['minimum_nose_distances']), .14-1e-7)

    def test_landing_girders_replace_posts_and_have_two_200mm_wall_bearings(self):
        v = self.v
        self.assertEqual(v["stair_landing_posts"], ())
        self.assertFalse(any((obj.Name or "").startswith("Middle stair landing support post")
                             for obj in v["house"].model.by_type("IfcBeam")))
        self.assertEqual(len(v["stair_landing_girders"]), 2)
        for beam in v["stair_landing_girders"]:
            lo, hi = self.bounds(beam)
            self.assertEqual(beam.ObjectType, "HEB180")
            self.assertAlmostEqual(v["GROUND_STAIR_LEFT_X"]-lo[0], .2)
            self.assertAlmostEqual(hi[0]-v["STAIR_RIGHT_X"], .2)
            self.assertAlmostEqual(hi[0]-lo[0], 2.63)
            self.assertAlmostEqual(hi[2], v["landing_underside_z"]-.015)
            self.assertEqual(element.get_material(beam).Name, "Structural steel")
        self.assertEqual(len(v["stair_landing_padstones"]), 4)
        for block, wall in zip(v["stair_landing_padstones"],
                               (v["wall_stairway_g"], v["wall_west_g"])*2):
            lo, hi = self.bounds(block)
            wall_lo, wall_hi = self.bounds(wall)
            self.assertTrue(np.all(lo[:2] >= wall_lo[:2]-1e-8))
            self.assertTrue(np.all(hi[:2] <= wall_hi[:2]+1e-8))
            self.assertAlmostEqual(hi[2], v["landing_girder_bottom_z"])
        self.assertAlmostEqual(v["basement_s05_edge_heb"].start[1], 3.33)

    def test_s05_ceiling_matches_upstairs_and_leaves_both_flights_uncovered(self):
        v = self.v
        slab, = v["basement_ceilings_by_room"]["S.05"]
        self.assertEqual(slab.structure, v["ceiling_stairway"].structure)
        self.assertEqual((len(slab.beams), slab.structure.count("wide"),
                          slab.structure.count("narrow")), (4, 1, 2))
        lo, hi = self.bounds(v["basement_s05_edge_heb"])
        self.assertAlmostEqual(lo[1], v["ceiling_stairway_heb_front_y"])
        self.assertAlmostEqual(lo[1]-v["basement_upper_end_y"], .03)
        self.assertAlmostEqual(min(y for x, y in slab.footprint)-hi[1], .05)
        np.testing.assert_allclose(sorted({y for x, y in slab.footprint}), (3.47, 5.255))
        self.assertAlmostEqual(v["basement_stair_opening_length"], 2.97)
        self.assertNotIn("basement_ceiling_s05_front", v)
        self.assertFalse(any(obj.Name == "Basement ceiling - S.05 street part"
                             for obj in v["house"].model.by_type("IfcSlab")))
        self.assertLess(Polygon(v["chodba"].outline).intersection(
            v["ground_stair_opening_region"]).area, 1e-9)
        for stair in (v["basement_lower_stairs"], v["basement_upper_stairs"]):
            xmin = stair.start[0]-stair.width/2
            ymin, ymax = sorted((stair.start[1], stair.end[1]))
            flight = box(xmin, ymin, xmin+stair.width, ymax)
            self.assertLess(flight.intersection(Polygon(slab.footprint)).area, 1e-9)
            self.assertLess(flight.intersection(box(lo[0], lo[1], hi[0], hi[1])).area, 1e-9)

    def test_common_space_fcu_fits_below_basement_upper_flight(self):
        v = self.v
        unit = v["hallway_fan_coil"]
        self.assertEqual(element.get_container(unit), v["basement"].element)
        lo, hi = self.bounds(unit)
        np.testing.assert_allclose(hi-lo, (.129, 1.135, .659))
        self.assertAlmostEqual(lo[2], v["BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS"]["S.05"])
        self.assertAlmostEqual(lo[0]-v["basement_stair_left_x"], .05)
        self.assertAlmostEqual(v["basement_upper_end_y"]-hi[1], .05)
        footprint = box(lo[0], lo[1], hi[0], hi[1])
        self.assertTrue(v["basement_finished_room_regions"]["S.05"].covers(footprint))
        self.assertLess(footprint.intersection(v["basement_recuperation_service_region"]).area, 1e-9)
        door_lo, _ = self.bounds(v["basement_stairway_opening"])
        self.assertLess(hi[1], door_lo[1])
        # Ray-test the actual tread/stringer underside over the complete casing.
        shape = self.geometry(v["basement_upper_stairs"].flight)
        vertices = np.asarray(shape.geometry.verts).reshape(-1, 3)
        tri = vertices[np.asarray(shape.geometry.faces).reshape(-1, 3)]
        a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
        u, w = b[:, :2]-a[:, :2], c[:, :2]-a[:, :2]
        det = u[:, 0]*w[:, 1]-u[:, 1]*w[:, 0]
        valid = np.abs(det)>1e-12
        gaps = []
        for x in np.linspace(lo[0]+1e-5, hi[0]-1e-5, 3):
            for y in np.linspace(lo[1]+1e-5, hi[1]-1e-5, 51):
                q = np.array((x, y))-a[:, :2]
                p, r = np.zeros(len(det)), np.zeros(len(det))
                p[valid] = (q[valid, 0]*w[valid, 1]-q[valid, 1]*w[valid, 0])/det[valid]
                r[valid] = (u[valid, 0]*q[valid, 1]-u[valid, 1]*q[valid, 0])/det[valid]
                mask = valid & (p>=-1e-8) & (r>=-1e-8) & (p+r<=1+1e-8)
                self.assertTrue(mask.any())
                z = a[mask, 2]+p[mask]*(b[mask, 2]-a[mask, 2])+r[mask]*(c[mask, 2]-a[mask, 2])
                gaps.append(float(z.min()-hi[2]))
        self.assertGreater(min(gaps), .30)

    def test_s04_side_doors_align_and_keep_chimney_clearance(self):
        v = self.v
        garage = v["basement_garage_opening"]
        self.assertTrue(garage.is_a("IfcOpeningElement"))
        self.assertFalse(garage.HasFillings)
        self.assertFalse(any(door.Name == "Basement door S.03 - S.04"
                             for door in v["house"].model.by_type("IfcDoor")))
        a_lo, a_hi = self.bounds(garage)
        b_lo, b_hi = self.bounds(v["basement_stairway_opening"])
        np.testing.assert_allclose((a_lo[1], a_hi[1]), (b_lo[1], b_hi[1]))
        np.testing.assert_allclose((a_lo[1], a_hi[1]), (3.22, 4.22))
        self.assertAlmostEqual(a_hi[1]-a_lo[1], 1.)
        chimney_lo, chimney_hi = self.bounds(v["chimney"])
        self.assertAlmostEqual(chimney_lo[1]-a_hi[1], .55)
        self.assertGreater(box(*a_lo[:2], *a_hi[:2]).distance(
            box(*chimney_lo[:2], *chimney_hi[:2])), .50)

    def test_water_meter_clears_the_front_door_swing_and_finished_lining(self):
        v = self.v
        lo, hi = self.bounds(v["basement_water_meter"])
        room = v["basement_finished_room_regions"]["S.04"]
        self.assertTrue(room.covers(box(*lo[:2], *hi[:2])))
        self.assertAlmostEqual(room.bounds[2]-hi[0], .05)
        door = v["basement_s05_front_door"]
        plan = ifcopenshell.util.representation.resolve_representation(
            ifcopenshell.util.representation.get_representation(door, "Plan", "Body", "PLAN_VIEW"))
        placement = ifcopenshell.util.placement.get_local_placement(door.ObjectPlacement)
        points = np.array([(placement @ np.array((float(q[0]), float(q[1]), 0., 1.)))[:2]
                           for item in plan.Items if item.is_a("IfcIndexedPolyCurve")
                           for q in item.Points.CoordList])
        self.assertGreaterEqual(lo[1]-points[:, 1].max(), .10)

    def test_fireboard_boxes_are_four_sided_touch_the_landing_and_clear_basement(self):
        v = self.v
        self.assertEqual(len(v["stair_landing_fireboards"]), 8)
        for index, beam in enumerate(v["stair_landing_girders"]):
            lo, hi = self.bounds(beam)
            board_bounds = [self.bounds(board) for board in v["stair_landing_fireboards"][4*index:4*index+4]]
            for board in v["stair_landing_fireboards"][4*index:4*index+4]:
                self.assertTrue(board.is_a("IfcCovering"))
                self.assertEqual(element.get_material(board).Name, "PROMATECT-200")
            top, bottom, street, garden = board_bounds
            self.assertAlmostEqual(top[0][2], hi[2])
            self.assertAlmostEqual(top[1][2], v["landing_underside_z"])
            self.assertAlmostEqual(bottom[1][2], lo[2])
            self.assertAlmostEqual(street[1][1], lo[1])
            self.assertAlmostEqual(garden[0][1], hi[1])
            for first, last in board_bounds:
                self.assertAlmostEqual(first[0], v["GROUND_STAIR_LEFT_X"])
                self.assertAlmostEqual(last[0], v["STAIR_RIGHT_X"])
            landing_top = v["basement"].elevation+v["basement_lower_stairs"].end_height
            self.assertAlmostEqual(bottom[0][2]-landing_top, v["landing_girder_clearance"])
            self.assertGreater(v["landing_girder_clearance"], 2.5)
        self.assertIsNone(v["ground_stair_opening_board"])
        self.assertIsNone(v["basement_stair_opening_plasterboard"])


if __name__ == "__main__":
    unittest.main()
