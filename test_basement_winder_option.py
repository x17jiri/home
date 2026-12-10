import math
import unittest
import numpy as np
from shapely.geometry import box, LineString, Point
from shapely.ops import unary_union
from basement_winder_option import layout, rays


class WinderOptionTests(unittest.TestCase):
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
