"""Check real removal of material and the gap constraint after clipping."""
import unittest
import numpy as np
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
from basement_ellipse_study import solve,shortest_gaps
from basement_ellipse_clipping_study import trimmed_ends,clip_layout,rebalance,landing_extension


class EllipseClippingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original=solve(1.5,mode='inner_chord')
        cls.clipped=clip_layout(cls.original)
        strict=solve(1.5,mode='shortest_nose')
        cls.guide,cls.balanced=rebalance(strict)
        cls.strict=strict

    def test_trimming_shortens_segments_without_moving_outer_or_walking_points(self):
        case=self.clipped
        for original_inner,new_inner,outer,main in zip(case['guide_inner_points_m'],case['inner_points_m'],
                case['outer_points_m'],case['main_points_m']):
            from shapely.geometry import Point
            original=LineString((original_inner,outer));trimmed=LineString((new_inner,outer))
            self.assertLess(original.distance(Point(new_inner)),1e-10)
            self.assertLess(trimmed.distance(Point(main)),1e-10)
            self.assertAlmostEqual(trimmed.length,1.)
        np.testing.assert_allclose(case['outer_points_m'],self.original['outer_points_m'])
        np.testing.assert_allclose(case['main_points_m'],self.original['main_points_m'])

    def test_the_gap_cannot_decrease_but_trimming_alone_is_not_enough(self):
        np.testing.assert_array_less(np.array(self.clipped['original_nose_gaps_mm'])-1e-7,
                                    self.clipped['shortest_nose_gaps_mm'])
        self.assertGreater(self.clipped['minimum_nose_gap_mm'],114)
        self.assertLess(self.clipped['minimum_nose_gap_mm'],115)
        # The global minimum can stay unchanged if its closest points remain.
        clipped_strict=clip_layout(self.strict)
        self.assertAlmostEqual(clipped_strict['minimum_nose_gap_mm'],130,places=5)

    def test_tread_clipping_only_removes_material_and_keeps_shared_noses(self):
        for case in (self.clipped,self.balanced):
            original=[Polygon(coords) for coords in case['original_tread_polygons_m']]
            clipped=[Polygon(coords) for coords in case['tread_polygons_m']]
            for i,(before,after) in enumerate(zip(original,clipped)):
                self.assertLess(after.difference(before).area,1e-10)
                self.assertTrue(after.is_valid)
                for j in (i,i+1):
                    segment=LineString((case['inner_points_m'][j],case['outer_points_m'][j]))
                    self.assertLess(segment.difference(after.buffer(1e-9)).length,1e-8)
            self.assertAlmostEqual(sum(p.area for p in clipped),unary_union(clipped).area,places=9)
            self.assertGreater(case['removed_area_m2'],0)

    def test_rebalancing_checks_the_final_clipped_geometry(self):
        case=self.balanced
        np.testing.assert_allclose(case['clipped_nose_widths_mm'],1000,atol=1e-6)
        gaps=shortest_gaps(np.array(case['inner_points_m']),np.array(case['outer_points_m']))
        self.assertGreaterEqual(gaps.min(),.13-1e-8)
        self.assertLess(case['max_guide_angle_drift_deg'],self.strict['max_angle_drift_deg'])
        main=np.array(case['main_points_m'])
        np.testing.assert_allclose(np.linalg.norm(np.diff(main,axis=0),axis=1),.29,atol=1e-10)

    def test_narrower_segments_are_never_extended(self):
        inner=np.array([[0.,0.],[0.,.5]])
        outer=np.array([[.9,0.],[1.2,.5]])
        trimmed=trimmed_ends(inner,outer)
        np.testing.assert_allclose(np.linalg.norm(trimmed-outer,axis=1),[.9,1.])

    def test_40cm_middle_axis_reduction_and_280mm_goings(self):
        strict=solve(1.8,going=.28,main_axis_reduction=.40,
                     mode='shortest_nose',minimum_inner=.14,main_lead_deg=5)
        self.assertTrue(strict['feasible'])
        _,case=rebalance(strict,minimum_gap=.14,equal_gaps=True,minimum_nose_length=.94)
        np.testing.assert_allclose(case['main_axes_m'],[.80,1.40],atol=1e-10)
        np.testing.assert_allclose(case['outer_axes_m'],[1.20,1.80],atol=1e-10)
        np.testing.assert_allclose(case['inner_axes_m'],[.20,.80],atol=1e-10)
        np.testing.assert_allclose(case['shortest_nose_gaps_mm'],140,atol=1e-5)
        np.testing.assert_allclose(np.linalg.norm(np.diff(case['main_points_m'],axis=0),axis=1),.28,atol=1e-10)
        self.assertAlmostEqual(case['main_angles_deg'][-1],85)
        self.assertGreater(min(case['clipped_nose_widths_mm']),995)
        self.assertLessEqual(max(case['clipped_nose_widths_mm']),1000+1e-6)
        polygons=[Polygon(p) for p in case['tread_polygons_m']]+[landing_extension(case)]
        self.assertTrue(all(p.is_valid for p in polygons))
        self.assertAlmostEqual(sum(p.area for p in polygons),unary_union(polygons).area,places=9)

    def test_middle_curve_lead_keeps_inner_anchor_and_connects_to_level_landing(self):
        strict=solve(1.8,mode='shortest_nose',minimum_inner=.14,main_lead_deg=20)
        self.assertTrue(strict['feasible'])
        guide,case=rebalance(strict,minimum_gap=.14)
        self.assertAlmostEqual(case['main_angles_deg'][-1],70.)
        self.assertAlmostEqual(case['guide_inner_angles_deg'][-1],90.)
        np.testing.assert_allclose(case['inner_points_m'][-1],[1.,1.],atol=1e-10)
        main=np.array(case['main_points_m'])
        np.testing.assert_allclose(np.linalg.norm(np.diff(main,axis=0),axis=1),.29,atol=1e-10)
        np.testing.assert_allclose(case['clipped_nose_widths_mm'][:-1],1000,atol=1e-6)
        self.assertAlmostEqual(case['clipped_nose_widths_mm'][-1],963.7611986708041)
        self.assertGreaterEqual(case['minimum_nose_gap_mm'],140-1e-5)
        treads=[Polygon(p) for p in case['tread_polygons_m']]
        landing=landing_extension(case)
        self.assertTrue(landing.is_valid)
        self.assertGreater(landing.area,0)
        self.assertTrue(all(p.is_valid for p in treads))
        all_polys=treads+[landing]
        self.assertAlmostEqual(sum(p.area for p in all_polys),unary_union(all_polys).area,places=9)
        shared=LineString((case['inner_points_m'][-1],case['outer_points_m'][-1]))
        for polygon in (treads[-1],landing):
            self.assertLess(shared.difference(polygon.buffer(1e-9)).length,1e-8)

    def test_equal_gap_variant_avoids_the_oversized_step_at_rotated_landing(self):
        strict=solve(1.8,mode='shortest_nose',minimum_inner=.14,main_lead_deg=20)
        guide,case=rebalance(strict,minimum_gap=.14,equal_gaps=True,minimum_nose_length=.94)
        np.testing.assert_allclose(case['shortest_nose_gaps_mm'],140,atol=1e-5)
        main=np.array(case['main_points_m'])
        np.testing.assert_allclose(np.linalg.norm(np.diff(main,axis=0),axis=1),.29,atol=1e-10)
        widths=np.array(case['clipped_nose_widths_mm'])
        self.assertGreaterEqual(widths.min(),940-1e-5)
        self.assertLess(widths.min(),942)
        self.assertLessEqual(widths.max(),1000+1e-5)
        np.testing.assert_allclose(case['inner_points_m'][-1],[1.,1.],atol=1e-10)
        # Starting at the landing, the inner bearings must not immediately
        # overtake the middle curve's angular advance (the previous artifact).
        theta=np.array(case['guide_inner_angles_deg'])
        phi=np.array(case['main_angles_deg'])
        self.assertTrue(np.all(90-theta[-3:-1] < 70-phi[-3:-1]))
        polygons=[Polygon(p) for p in case['tread_polygons_m']]
        landing=landing_extension(case)
        self.assertTrue(all(p.is_valid for p in polygons+[landing]))
        self.assertAlmostEqual(sum(p.area for p in polygons+[landing]),
                               unary_union(polygons+[landing]).area,places=9)
        for i,polygon in enumerate(polygons):
            self.assertLess(polygon.difference(Polygon(case['original_tread_polygons_m'][i])).area,1e-10)
            for j in (i,i+1):
                nose=LineString((case['inner_points_m'][j],case['outer_points_m'][j]))
                self.assertLess(nose.difference(polygon.buffer(1e-9)).length,1e-8)


if __name__=='__main__':unittest.main()
