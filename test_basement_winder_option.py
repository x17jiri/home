import math
import unittest
import numpy as np
from shapely.geometry import box, LineString, Point
from shapely.ops import unary_union
from basement_winder_option import layout, rays
from stair_components import rounded_winder_layout,ellipse_winder_layout,reshape_stair_landing
from basement_landing_option import softened_landing_corner


class WinderOptionTests(unittest.TestCase):
    def test_polygonal_landing_has_an_explicitly_closed_ifc_profile(self):
        import ifcopenshell.geom
        import ifcopenshell.util.representation
        import ifcopenshell.util.shape
        from ifc_utils import House
        from shapely.geometry import Polygon
        house=House('Elliptical landing test')
        storey=house.storey('Basement',elevation=-2.5)
        landing=storey.stair_landing((6.27,.27),(7.27,1.32),height=1.3,thickness=.15)
        outline=Polygon(((6.27,.27),(7.45,.29),(7.27,1.27),(7.27,1.32),(6.27,1.32)))
        reshape_stair_landing(landing,outline)
        body=ifcopenshell.util.representation.get_representation(landing,'Model','Body','MODEL_VIEW')
        coords=body.Items[0].SweptArea.OuterCurve.Points.CoordList
        self.assertEqual(coords[0],coords[-1])
        self.assertTrue(all(math.dist(a,b)>1e-8 for a,b in zip(coords,coords[1:])))
        shape=ifcopenshell.geom.create_shape(ifcopenshell.geom.settings(),landing)
        self.assertAlmostEqual(ifcopenshell.util.shape.get_volume(shape.geometry),outline.area*.15,places=8)

    def test_accepted_ellipse_matches_study_and_meets_the_unchanged_upper_landing(self):
        room=box(6.27,.27,8.47,5.22)
        v=dict(basement_stair_room=room,basement_landing_end_y=1.32,
               BASEMENT_STAIR_LOWER_RISERS=7,STAIR_TREAD_LENGTH=.27,
               BASEMENT_STAIR_RISER_HEIGHT=2.695/15,
               BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS={'S.05':-2.475})
        trial=ellipse_winder_layout(v)
        self.assertEqual(len(trial['polygons']),6)
        np.testing.assert_allclose(trial['minimum_nose_distances'],.14,atol=1e-8)
        np.testing.assert_allclose(np.linalg.norm(np.diff(trial['walk_noses'],axis=0),axis=1),.28,atol=1e-10)
        np.testing.assert_allclose(trial['nosing_lengths'][:-1],1.,atol=1e-10)
        self.assertGreater(trial['nosing_lengths'][-1],.996)
        self.assertLess(trial['nosing_lengths'][-1],.998)
        np.testing.assert_allclose(trial['main_axes'],[.8,1.4],atol=1e-10)
        self.assertEqual(trial['main_lead_deg'],4)
        treads=unary_union(trial['polygons'])
        self.assertAlmostEqual(sum(p.area for p in trial['polygons']),treads.area)
        self.assertAlmostEqual(treads.intersection(trial['retained']).area,0)
        self.assertLess(treads.union(trial['retained']).difference(room).area,1e-10)
        # The existing 980 mm upper flight still starts along Y=1.32.
        self.assertTrue(trial['retained'].covers(LineString(((6.27,1.32),(7.25,1.32)))))
        for polygon,first,last in zip(trial['polygons'],trial['boundaries'],trial['boundaries'][1:]):
            for boundary in (first,last):
                self.assertLess(LineString(boundary).difference(polygon.buffer(1e-8)).length,1e-6)
        for s,point in zip(trial['walking_stations'],trial['walk_noses']):
            np.testing.assert_allclose(trial['point_and_tangent'](s)[0],point,atol=1e-6)
        self.assertTrue(np.all(np.diff(trial['walking_stations'])<0))
        self.assertGreater(trial['clear_width'],.915)
        self.assertLess(trial['clear_width'],.917)
        self.assertEqual(trial['guard_mounting'],'side-fixed outside tread edges')
        np.testing.assert_allclose(np.linalg.norm(trial['normals'],axis=1),1.,atol=1e-10)
        np.testing.assert_allclose(trial['xyz'][[0,-1],2],[-2.475+2.695/15,-2.475+7*2.695/15])
        for guard in (trial['inner_guard_path'],trial['outer_guard_path']):
            self.assertTrue(np.isfinite(guard).all())
            self.assertTrue(np.all(np.diff(guard[:,2])>=-1e-8))

    def test_rounding_the_landing_notch_avoids_the_upper_flight_and_preserves_a_turning_route(self):
        v=dict(basement_stair_room=box(6.27,.27,8.47,5.22),basement_landing_end_y=1.32,
               BASEMENT_STAIR_LOWER_RISERS=7,STAIR_TREAD_LENGTH=.27,
               BASEMENT_STAIR_RISER_HEIGHT=2.695/15,
               BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS={'S.05':-2.475})
        trial=rounded_winder_layout(v,landing_steps=2,minimum_nose_distance=.15)
        corner=softened_landing_corner(trial,7.25,6.76)
        self.assertAlmostEqual(corner['radius'],.10)
        self.assertAlmostEqual(corner['upper_flight_gap'],.02)
        self.assertAlmostEqual(corner['fill'].intersection(corner['upper_footprint']).area,0)
        self.assertLess(trial['retained'].difference(corner['landing']).area,1e-10)
        self.assertLess(corner['corridor_outside_walkable_m2'],1e-10)
        self.assertGreater(corner['corridor_to_guard_mm'],150)
        self.assertTrue(corner['landing'].covers(LineString(corner['route'])))
        self.assertLess(corner['early_turn_to_sharp_guard_mm'],150)

    def test_two_tread_landing_option_balances_shortest_nose_gaps(self):
        room=box(6.27,.27,8.47,5.22)
        v=dict(basement_stair_room=room,basement_landing_end_y=1.32,
               BASEMENT_STAIR_LOWER_RISERS=7,STAIR_TREAD_LENGTH=.27,
               BASEMENT_STAIR_RISER_HEIGHT=2.695/15,
               BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS={'S.05':-2.475})
        current=rounded_winder_layout(v)
        trial=rounded_winder_layout(v,landing_steps=2,minimum_nose_distance=.15)
        self.assertEqual(len(trial['polygons']),6)
        np.testing.assert_allclose(trial['minimum_nose_distances'],.15,atol=1e-10)
        np.testing.assert_allclose(np.linalg.norm(np.diff(trial['walk_noses'],axis=0),axis=1),.27,atol=1e-10)
        np.testing.assert_allclose(trial['xyz'][[0,-1],2],current['xyz'][[0,-1],2])
        self.assertAlmostEqual(trial['xyz'][0,1]-current['xyz'][0,1],.54)
        self.assertLess(unary_union(current['polygons'][-2:]).difference(trial['retained']).area,1e-10)
        self.assertLess(current['retained'].difference(trial['retained']).area,1e-10)
        treads=unary_union(trial['polygons'])
        self.assertAlmostEqual(sum(p.area for p in trial['polygons']),treads.area)
        self.assertAlmostEqual(treads.intersection(trial['retained']).area,0)
        self.assertLess(treads.union(trial['retained']).difference(room).area,1e-10)
        self.assertLess(max(p.bounds[3] for p in trial['polygons']),3.22)  # S.05 door starts here.
        guard=LineString(trial['outer_guard_path'][:,:2])
        offsets=[guard.distance(Point(point[:2]))-.03 for point in trial['xyz']]
        np.testing.assert_allclose(offsets,trial['walking_offset'],atol=.0011)

    def test_rounded_winders_set_walk_from_guard_before_equal_chord_goings(self):
        room = box(6.27, .27, 8.47, 5.22)
        v = dict(basement_stair_room=room, basement_landing_end_y=1.32,
                 BASEMENT_STAIR_LOWER_RISERS=7, STAIR_TREAD_LENGTH=.27,
                 BASEMENT_STAIR_RISER_HEIGHT=2.695/15,
                 BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS={'S.05':-2.475})
        trial = rounded_winder_layout(v)
        self.assertAlmostEqual(trial['clear_width'], .98)
        self.assertAlmostEqual(trial['walking_offset'], .98/3)
        np.testing.assert_allclose(np.linalg.norm(np.diff(trial['walk_noses'],axis=0),axis=1), .27,
                                   atol=1e-10)
        guard = LineString(trial['outer_guard_path'][:,:2])
        # Faceted curved railing differs by at most 1 mm from the ideal arc.
        offsets = np.array([guard.distance(Point(point[:2]))-.03 for point in trial['xyz']])
        np.testing.assert_allclose(offsets, trial['walking_offset'], atol=.0011)
        for nose, boundary in zip(trial['walk_noses'], trial['boundaries']):
            self.assertLess(LineString(boundary).distance(Point(nose)), 1e-10)
        np.testing.assert_allclose([np.linalg.norm(b[0]-a[0]) for a,b in
            zip(trial['boundaries'],trial['boundaries'][1:])], .15)
        treads = unary_union(trial['polygons'])
        self.assertAlmostEqual(sum(p.area for p in trial['polygons']), treads.area)
        self.assertLess(treads.difference(room).area,1e-10)
        self.assertAlmostEqual(treads.intersection(trial['retained']).area,0)
        self.assertFalse(treads.covers(Point(8.46,.28)))  # Square outer corner removed.
        np.testing.assert_allclose(trial['xyz'][[0,-1],2],[-2.475+2.695/15,-2.475+7*2.695/15])

    def test_treads_fit_retained_landing_and_preserve_goings(self):
        v = dict(basement_stair_room=box(6.27,.27,8.47,5.22),
                 basement_landing_end_y=1.32, BASEMENT_STAIR_LOWER_RISERS=7,
                 STAIR_TREAD_LENGTH=.27, BASEMENT_STAIR_RISER_HEIGHT=.1796666666666667,
                 BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS={'S.05':-2.475})
        for angle in (30,45):
            trial=layout(v,angle)
            self.assertEqual(len(trial['polygons']),6)
            united=unary_union(trial['polygons'])
            self.assertAlmostEqual(sum(p.area for p in trial['polygons']),united.area)
            self.assertAlmostEqual(united.intersection(trial['retained']).area,0)
            self.assertLess(united.difference(v['basement_stair_room']).area,1e-10)
            np.testing.assert_allclose(np.linalg.norm(np.diff(trial['walk_noses'],axis=0),axis=1),.27)
            for point,boundary in zip(trial['walk_noses'],trial['boundaries']):
                self.assertLess(LineString(boundary).distance(Point(point)),1e-9)
            np.testing.assert_allclose(trial['xyz'][[0,-1],2],[-2.475+.1796666666666667,-2.475+7*.1796666666666667])

    def test_slanted_ray_hits_wall_and_finds_nearest_object(self):
        points=np.array([[0.,0.,0.]])
        directions=np.array([[1.,0.,1.]])/math.sqrt(2)
        wall=np.array([[[1.,-2.,-2.],[1.,2.,-2.],[1.,0.,4.]]])
        heights,names=rays(points,directions,[('far wall',wall+[1,0,0]),('wall',wall)])
        self.assertAlmostEqual(heights[0],math.sqrt(2))
        self.assertEqual(names[0],'wall')


if __name__ == '__main__':
    unittest.main()
