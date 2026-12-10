"""Independent checks of the experimental ellipse stair construction."""
import math
import unittest
import numpy as np
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
from basement_ellipse_study import solve


class EllipseStudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chord=solve(1.50,mode='inner_chord')
        cls.strict=solve(1.50,mode='shortest_nose')
        cls.tuned=solve(1.65,mode='shortest_nose')
        cls.long=solve(1.80,mode='shortest_nose')

    def test_three_concentric_ellipses_and_equal_main_chords(self):
        for result in (self.chord,self.strict,self.tuned,self.long):
            self.assertTrue(result['feasible'])
            centre=np.array(result['centre_m'])
            for name in ('inner','main','outer'):
                points=np.array(result[name+'_points_m'])-centre
                axes=np.array(result[name+'_axes_m'])
                np.testing.assert_allclose(np.sum((points/axes)**2,axis=1),1,atol=1e-10)
                np.testing.assert_allclose(np.degrees(np.arctan2(-points[:,1],points[:,0])),
                                           result[name+'_angles_deg'],atol=1e-8)
            main=np.array(result['main_points_m'])
            np.testing.assert_allclose(np.linalg.norm(np.diff(main,axis=0),axis=1),.29,atol=1e-10)
            np.testing.assert_allclose(result['inner_points_m'][-1],[1.,1.],atol=1e-10)
            np.testing.assert_allclose(result['main_points_m'][-1],[1.,.33],atol=1e-10)
            np.testing.assert_allclose(result['outer_points_m'][-1],[1.,0.],atol=1e-10)

    def test_noses_are_straight_and_cross_the_main_points(self):
        for result in (self.chord,self.strict,self.tuned,self.long):
            for inner,main,outer in zip(result['inner_points_m'],result['main_points_m'],result['outer_points_m']):
                segment=LineString((inner,outer))
                from shapely.geometry import Point
                self.assertLess(segment.distance(Point(main)),1e-10)
                fraction=segment.project(Point(main),normalized=True)
                self.assertGreater(fraction,0)
                self.assertLess(fraction,1)

    def test_inner_chord_and_shortest_gap_are_checked_separately(self):
        inner=np.array(self.chord['inner_points_m'])
        self.assertGreaterEqual(np.min(np.linalg.norm(np.diff(inner,axis=0),axis=1)),.13-1e-9)
        self.assertLess(self.chord['minimum_nose_gap_mm'],110)
        for result in (self.strict,self.tuned,self.long):
            inner=result['inner_points_m'];outer=result['outer_points_m']
            gaps=[LineString((a,b)).distance(LineString((c,d))) for a,b,c,d in
                  zip(inner,outer,inner[1:],outer[1:])]
            self.assertGreaterEqual(min(gaps),.13-1e-8)

    def test_treads_fit_the_120cm_band_without_overlap(self):
        for result in (self.chord,self.strict,self.tuned,self.long):
            polygons=[Polygon(coords) for coords in result['tread_polygons_m']]
            self.assertEqual(len(polygons),6)
            self.assertTrue(all(p.is_valid and p.area>0 for p in polygons))
            union=unary_union(polygons)
            self.assertAlmostEqual(sum(p.area for p in polygons),union.area,places=9)
            x0,y0,x1,y1=union.bounds
            self.assertGreaterEqual(x0,1-1e-9)
            self.assertLessEqual(x1,2.2+1e-9)
            self.assertGreaterEqual(y0,-1e-9)
            self.assertLess(y1,3.22)

    def test_long_radius_tuning_reduces_the_required_angle_adjustment(self):
        self.assertLess(self.tuned['max_angle_drift_deg'],self.strict['max_angle_drift_deg'])
        self.assertLess(self.long['max_angle_drift_deg'],self.tuned['max_angle_drift_deg'])
        # Do not silently hide the extra gardenward inner-ellipse segment.
        self.assertLess(self.tuned['inner_angles_deg'][0],0)
        self.assertGreater(self.tuned['inner_quarter_arc_m'],self.strict['inner_quarter_arc_m'])
        self.assertLess(self.long['minimum_used_curve_spacing_mm'],
                        self.tuned['minimum_used_curve_spacing_mm'])


if __name__=='__main__':unittest.main()
