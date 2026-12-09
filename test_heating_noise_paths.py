"""Independent geometric and acoustic checks for the path sensitivity study."""
import unittest

import numpy as np
from shapely.affinity import translate
from shapely.geometry import box

from heating_noise_paths import (Obstacle, Face, blocked, calculate_receiver,
    faces_for, reflection_path, transfer, edge_attenuation, manufacturer_spectra,
    scalar_levels, dbsum, top_path, lateral_path)
from heating_noise_paths import reflected_paths
from heating_noise_paths import terrain_elevation, relocate_source, incident_faces


class NoisePathChecks(unittest.TestCase):
    def setUp(self):
        self.house=Obstacle('house',box(0,0,4,4),5,bottom=0)
        self.faces=faces_for(self.house)

    def test_obstruction_requires_vertical_and_horizontal_intersection(self):
        self.assertTrue(blocked([2,-1,2],[2,5,2],[self.house]))
        self.assertFalse(blocked([2,-1,6],[2,5,6],[self.house]))
        self.assertFalse(blocked([-1,-1,2],[-1,5,2],[self.house]))
        self.assertFalse(blocked([0,-1,2],[0,5,2],[self.house]))

    def test_a_finite_front_wall_does_not_reflect_to_a_receiver_behind_it(self):
        source=np.array([1.,-1.,2.]);receiver=np.array([-10.,3.,2.])
        for face in self.faces:
            self.assertIsNone(reflection_path(source,receiver,[face],[self.house]))
        gains,paths=calculate_receiver(source,receiver,[self.house],self.faces,[125,1000])
        np.testing.assert_allclose(gains,1/(2*np.pi*np.linalg.norm(receiver-source)**2))
        self.assertEqual([p['kind']for p in paths],['direct'])

    def test_visible_mirror_path_matches_independent_inverse_square_sum(self):
        source=np.array([1.,-1.,2.]);receiver=np.array([3.,-1.,2.])
        gains,paths=calculate_receiver(source,receiver,[self.house],self.faces,[125,1000])
        # Direct2m; image path sqrt(2²+2²); reflection coefficient0.9.
        expected=1/(2*np.pi*4)+.9/(2*np.pi*8)
        np.testing.assert_allclose(gains,expected)
        self.assertEqual(len([p for p in paths if p['kind']=='reflection']),1)

    def test_reflection_point_outside_wall_is_rejected(self):
        front=next(f for f in self.faces if np.allclose(f.normal,[0,-1]))
        self.assertIsNone(reflection_path(np.array([-3.,-1.,2.]),
            np.array([-1.,-1.,2.]),[front],[self.house]))

    def test_mirror_is_involution_and_preserves_height(self):
        p=np.array([7.,-4.,2.3])
        for f in self.faces:
            np.testing.assert_allclose(f.mirror(f.mirror(p)),p)
            self.assertEqual(f.mirror(p)[2],p[2])

    def test_screened_source_has_top_and_both_lateral_routes(self):
        source=np.array([2.,-1.,2.]);receiver=np.array([2.,5.,2.])
        gains,paths=transfer(source,receiver,[self.house],[125,500,2000])
        self.assertEqual({p['kind']for p in paths},{'top','side+','side-'})
        self.assertTrue(all(p['excess_m']>0 for p in paths))
        self.assertTrue(np.all(gains<1/(2*np.pi*36)))
        self.assertLess(gains[-1],gains[0])
        for p in paths:
            self.assertTrue(all(not blocked(a,b,[self.house])for a,b in zip(p['points'],p['points'][1:])))

    def test_top_and_lateral_paths_have_independent_expected_lengths(self):
        source=np.array([2.,-1.,2.]);receiver=np.array([2.,5.,2.])
        top=top_path(source,receiver,[self.house])
        top_length=sum(np.linalg.norm(b-a)for a,b in zip(top,top[1:]))
        self.assertAlmostEqual(top_length,2*np.sqrt(10)+4)
        for side in (-1,1):
            pts=lateral_path(source,receiver,[self.house],side)
            length=sum(np.linalg.norm(b-a)for a,b in zip(pts,pts[1:]))
            self.assertAlmostEqual(length,2*np.sqrt(5)+4)

    def test_paths_and_levels_are_invariant_to_coordinate_datum(self):
        source=np.array([2.,-1.,2.]);receiver=np.array([2.,5.,2.])
        gain,_=calculate_receiver(source,receiver,[self.house],self.faces,[125,1000])
        shift=np.array([30.,-20.,418.])
        obj=Obstacle('house',translate(self.house.footprint,shift[0],shift[1]),423,418)
        moved,_=calculate_receiver(source+shift,receiver+shift,[obj],faces_for(obj),[125,1000])
        np.testing.assert_allclose(gain,moved)

    def test_far_small_obstacle_does_not_claim_low_frequency_screening(self):
        obstacle=Obstacle('narrow',box(-.1,0,.1,.1),2,0)
        s,r=np.array([0.,-2.,1.]),np.array([0.,2.,1.])
        gains,_=transfer(s,r,[obstacle],[63,125])
        np.testing.assert_allclose(gains,1/(2*np.pi*16))

    def test_manufacturer_plot_normalisation_preserves_declared_total(self):
        spectra=manufacturer_spectra()
        self.assertAlmostEqual(dbsum(spectra['rated']['weighted_db']),60)
        self.assertAlmostEqual(dbsum(spectra['quiet']['weighted_db']),58)
        gain=np.full(7,1/(2*np.pi*25))
        levels=scalar_levels(gain,spectra)
        self.assertAlmostEqual(levels['rated_db'],60-10*np.log10(2*np.pi*25))
        self.assertAlmostEqual(levels['rated_db']-levels['quiet_db'],2)

    def test_source_on_opposite_side_of_reflector_is_not_mirrored_through_wall(self):
        stone=Obstacle('stone',box(-4,-10,-3.5,10),10,0)
        face=next(f for f in faces_for(stone)if np.allclose(f.normal,[1,0]))
        self.assertIsNone(reflection_path(np.array([0.,-1.,2.]),np.array([-8.,2.,2.]),[face],[stone]))

    def test_parallel_walls_include_higher_order_returns(self):
        left=Obstacle('left',box(-2,-100,-1.5,100),10,0)
        right=Obstacle('right',box(1.5,-100,2,100),10,0)
        faces=faces_for(left)+faces_for(right)
        s,r=np.array([0.,0.,2.]),np.array([0.,5.,2.])
        paths=reflected_paths(s,r,faces,[left,right],max_order=4)
        self.assertEqual(len(paths),8)  # Two images at each of orders1 through4.
        actual=sum(p['reflection_gain']/(2*np.pi*p['length_m']**2)for p in paths)
        expected=sum(2*.9**n/(2*np.pi*((3*n)**2+25))for n in range(1,5))
        self.assertAlmostEqual(actual,expected)

    def test_experimental_position_places_bottom_above_local_terrain(self):
        terrain=dict(width=8.74,depth=8.99,street_east=415.8,street_west=415.3,
            garden_east=416.8,garden_west=416.8)
        low=np.array([0.,-1.,416.]);high=low+np.array([.95,.33,.834])
        window=(np.array([1.,0.,419.]),np.array([2.,.2,420.]))
        g=dict(terrain=terrain,house=self.house,bounds=dict(pump=(low,high),window=window))
        expected=415.8+1/8.99
        self.assertAlmostEqual(terrain_elevation(terrain,-1,1),expected)
        p=relocate_source(g,-1,1,.1)
        self.assertAlmostEqual(p['bottom_bpv'],expected+.1)
        np.testing.assert_allclose(g['source'],[-1,1,expected+.1+.834/2])
        np.testing.assert_allclose(g['bounds']['pump'][1]-g['bounds']['pump'][0],[.95,.33,.834])
        self.assertIs(g['bounds']['window'],window)
        with self.assertRaises(ValueError):relocate_source(g,2,2,.1)
        with self.assertRaises(ValueError):relocate_source(g,-1,1,-.1)

    def test_incident_field_exclusion_retains_other_house_reflections(self):
        s,r=np.array([-1.,1.,2.]),np.array([-1.,3.,2.])
        gain,paths=calculate_receiver(s,r,[self.house],incident_faces(self.faces),[125,1000])
        np.testing.assert_allclose(gain,1/(2*np.pi*4)+.9/(2*np.pi*8))
        self.assertEqual(len([p for p in paths if p['kind']=='reflection']),1)


if __name__=='__main__':
    unittest.main()
