"""Load-transfer checks, independently of foundation strength assumptions."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

from shapely.geometry import box

from foundation_loads import Estimate, plan_cells, shared_areas, support_fractions


class AllocationTests(unittest.TestCase):
    def test_point_load_reactions_preserve_force_and_moment(self):
        left,right=1.2,5.7
        for x in (left,1.8,3.2,right):
            a,b=support_fractions(x,left,right)
            self.assertAlmostEqual(a+b,1.)
            self.assertAlmostEqual(a*left+b*right,x)

    def test_crossed_footings_and_chimney_pad_have_no_duplicate_area(self):
        polygons={'a':box(-.4,-3,.4,3),'b':box(-3,-.4,3,.4),
                  'pad':box(-.6,-.6,.6,.6)}
        areas=shared_areas(polygons)
        from shapely.ops import unary_union
        self.assertAlmostEqual(sum(areas.values()),unary_union(list(polygons.values())).area)
        self.assertAlmostEqual(areas['a'],areas['b'])
        self.assertLess(areas['pad'],polygons['pad'].area)

    def test_clipped_cells_preserve_area_and_first_moments(self):
        region=box(.013,.029,2.127,3.151).difference(box(.2,.3,.7,.9))
        cells=list(plan_cells(region,.2))
        self.assertAlmostEqual(sum(a for _,_,a in cells),region.area)
        self.assertAlmostEqual(sum(x*a for x,_,a in cells),region.area*region.centroid.x)
        self.assertAlmostEqual(sum(y*a for _,y,a in cells),region.area*region.centroid.y)


class ModelTransferTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from ifc_utils import House
        source=Path(__file__).with_name('house2.py')
        with patch.object(sys,'argv',[str(source)]),patch.object(House,'write'),redirect_stdout(StringIO()):
            cls.v=runpy.run_path(str(source))
        cls.estimate=Estimate(cls.v)

    def test_actual_floor_orientations_send_garden_loads_to_different_walls(self):
        e=self.estimate
        def find(level,name):return next(b for b in e.bays[level] if b['slab'].Name==name)
        self.assertEqual(find('ground','Basement ceiling - S.01')['supports'],['east','s01_s02'])
        self.assertEqual(find('ground','Basement ceiling - S.02')['supports'],['s01_s02','west'])
        self.assertEqual(find('upper','Ceiling - 0.01 Pokoj 1')['supports'],['garden_rooms','back'])
        self.assertEqual(find('upper','Ceiling - 0.02 Pokoj 2')['supports'],['garden_rooms','back'])

    def test_post_reaction_is_transferred_via_heb_not_nearest_single_wall(self):
        reaction=dict(support='post',kind='post_base',x_m=3.1,y_m=2.855,Fz_kN=-10.,combination='SLS_dead')
        snowy={**reaction,'Fz_kN':-15.,'combination':'SLS_symmetric'}
        result=self.estimate.roof_allocations({'test':dict(reactions=[reaction,snowy])})['test']
        self.assertEqual(set(result),{'east','s03_s04'})
        self.assertAlmostEqual(sum(r['G'] for r in result.values()),10.)
        self.assertAlmostEqual(sum(r['S'] for r in result.values()),5.)
        self.assertGreater(result['s03_s04']['G'],result['east']['G'])

    def test_upper_side_walls_follow_parallel_foundations_at_shared_corners(self):
        e=self.estimate
        e.structural_walls()
        terms={t['source']:t for t in e.terms if t['category']=='Zdivo a povrchové vrstvy'}
        for side in ('east','west','front','back'):
            self.assertEqual(terms['Upper '+side+' wall']['allocation'],{side:1.})

    def test_basement_clear_floor_is_ground_supported_and_strip_intersections_shared(self):
        e=self.estimate
        self.assertEqual(e.ground_allocation((1.5,2.5)),{'ground':1.})
        at_corner=e.ground_allocation((.12,.12))
        self.assertEqual(set(at_corner),{'east','front'})
        self.assertAlmostEqual(sum(at_corner.values()),1.)


if __name__=='__main__':unittest.main()
