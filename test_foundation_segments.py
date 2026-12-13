"""Checks for local load integration and conservative control windows."""
import unittest
import numpy as np
import ifcopenshell.geom
import ifcopenshell.util.shape
from shapely.geometry import box

from foundation_segments import SegmentLoads, factors, projected_profile, support_integral
from ifc_utils import House


class IntegrationTests(unittest.TestCase):
    def test_uniform_floor_reactions_preserve_force_and_moment(self):
        p=box(0,0,4,1)
        a,b=[support_integral(p,0,0,4,side) for side in (0,1)]
        self.assertAlmostEqual(a,2.)
        self.assertAlmostEqual(a+b,p.area)
        self.assertAlmostEqual(b*4,p.area*p.centroid.x)

    def test_bearing_overhang_keeps_nonnegative_conserved_reactions(self):
        p=box(-.2,0,4.2,1)
        a,b=[support_integral(p,0,0,4,side) for side in (0,1)]
        self.assertGreater(a,0);self.assertGreater(b,0)
        self.assertAlmostEqual(a+b,p.area)
        self.assertAlmostEqual(a,b)

    def test_projected_masonry_does_not_fill_reserved_concrete_band(self):
        verts=np.array([[0,0,0],[4,0,0],[4,0,1],[0,0,1],
                        [0,0,2],[4,0,2],[4,0,3],[0,0,3]])
        faces=np.array([[0,1,2],[0,2,3],[4,5,6],[4,6,7]])
        p=projected_profile(verts,faces,0)
        self.assertAlmostEqual(p.area,8.)
        self.assertAlmostEqual(p.intersection(box(0,1,4,2)).area,0.)

    def test_gross_geometry_counts_window_but_preserves_wall_dimensions(self):
        h=House('Gross wall check');s=h.storey('Ground',elevation=0.)
        t=h.wall_type('Concrete wall',layers=[('Concrete',.3),'axis'])
        wall=s.wall((0,0),(4,0),wall_type=t,height=3.)
        wall.add_opening(at=1.,width=1.,height=2.,sill_height=0.)
        settings=ifcopenshell.geom.settings()
        net=ifcopenshell.geom.create_shape(settings,wall)
        settings.set(settings.DISABLE_OPENING_SUBTRACTIONS,True)
        gross=ifcopenshell.geom.create_shape(settings,wall)
        self.assertAlmostEqual(ifcopenshell.util.shape.get_volume(net.geometry),3.)
        self.assertAlmostEqual(ifcopenshell.util.shape.get_volume(gross.geometry),3.6)


class WindowTests(unittest.TestCase):
    @staticmethod
    def model(values,points=()):
        from types import SimpleNamespace
        from shapely.geometry import LineString
        m=SegmentLoads.__new__(SegmentLoads)
        key='east';item=('item',)
        m.items={item:dict(key=key,label='distributed',case='G',kind='volume',gamma=1.,h=1.,b=1.)}
        m.profiles={key:dict(lo=0.,hi=float(len(values)),edges=np.arange(len(values)+1,dtype=float),
                            items={item:np.asarray(values,dtype=float)})}
        m.points=list(points)
        m.e=SimpleNamespace(footings={key:dict(width=.8,axis=1,line=LineString(((0,0),(0,len(values)))))})
        return m

    def test_governing_window_can_start_between_integration_nodes(self):
        p=dict(key='east',label='roof',force_kN=100.,station=2.5,case='G',variant='fixed',note='')
        m=self.model([10,20,5],[p]);best,_=m.governing('east')
        self.assertEqual(best['variant'],'fixed')
        self.assertAlmostEqual(best['total_kN'],112.5,places=3)
        self.assertAlmostEqual(best['start'],1.5,places=3)

    def test_components_are_not_maximised_at_different_positions(self):
        m=self.model([10,0]);item=('other',)
        m.items[item]=dict(key='east',label='other',case='Q',kind='volume',gamma=1.,h=1.,b=1.)
        m.profiles['east']['items'][item]=np.array([0.,20.])
        best,_=m.governing('east')
        self.assertAlmostEqual(best['total_kN'],20.)

    def test_spreadsheet_products_reproduce_volume_area_soil_and_points(self):
        for row in (dict(kind='volume',h=.21,b=.3,gamma=25.,force_kN=1.575),
                    dict(kind='volume',h=.21,b=.3,gamma=25.,force_kN=1.5),
                    dict(kind='area',h=.06,gamma=22.,force_kN=2.),
                    dict(kind='area',q=3.,force_kN=5.5),dict(kind='soil',gamma=20.,force_kN=2.),
                    dict(kind='point',force_kN=12.)):
            values,_=factors(row)
            self.assertAlmostEqual(float(np.prod(values)),row['force_kN'])


if __name__=='__main__':unittest.main()
