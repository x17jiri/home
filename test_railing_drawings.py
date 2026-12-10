"""Cut-plane clipping of transparent railing projection wires."""
import unittest
import numpy as np
import ifcopenshell.util.element
import ifcopenshell.util.placement
import ifcopenshell.util.representation
import ifcopenshell.util.selector
import ifcopenshell.api.geometry
from ifc_utils import House
from bonsai_scripts.railing_drawings import clip_polyline_to_halfspace,clip_railing_projection_wires,projection_polylines


def coordinates(representation):
    return [[list(p) for p in curve] for curve in projection_polylines(representation)]


class RailingDrawingTests(unittest.TestCase):
    def test_clipping_splits_reentry_and_keeps_intersections_on_the_plane(self):
        pieces=clip_polyline_to_halfspace([(-2,0,0),(2,0,0),(-2,2,0)],(0,0,0),(1,0,0))
        self.assertEqual(len(pieces),2)
        np.testing.assert_allclose(pieces[0],[(-2,0,0),(0,0,0)])
        np.testing.assert_allclose(pieces[1],[(0,1,0),(-2,2,0)])
        self.assertEqual(clip_polyline_to_halfspace([(1,0,0),(2,0,0)],(0,0,0),(1,0,0)),[])
        np.testing.assert_allclose(clip_polyline_to_halfspace([(0,0,0),(0,1,0)],(0,0,0),(1,0,0)),
                                   [[(0,0,0),(0,1,0)]])

    def test_only_discarded_projection_wires_are_removed_and_bodies_are_preserved(self):
        house=House('Wire clipping');storey=house.storey('Ground',elevation=0)
        partial=storey.railing('Crossing',path=[(0,0,1),(2,0,1)])
        front=storey.railing('Discarded',path=[(2,2,1),(3,2,1)])
        inside=storey.railing('Retained',path=[(-2,3,1),(0,3,1)])
        drawing=house.add_drawing('cc',x=1,y=0,z=2,radius=4,view='elevation',direction=(-1,0,0))
        model=house.model
        rep=lambda r,t:ifcopenshell.util.representation.get_representation(r,'Model','Body',t)
        body=rep(partial,'MODEL_VIEW').to_string()
        section=coordinates(rep(partial,'SECTION_VIEW'))
        plan=ifcopenshell.util.representation.get_representation(partial,'Plan','Body','PLAN_VIEW').to_string()
        old_inside=coordinates(rep(inside,'ELEVATION_VIEW'))
        camera=np.eye(4);camera[:3,:3]=np.array(((0,0,1),(1,0,0),(0,1,0)));camera[0,3]=1
        self.assertEqual(clip_railing_projection_wires(model,drawing.element,camera),2)
        new=coordinates(rep(partial,'ELEVATION_VIEW'))
        self.assertLessEqual(max(p[0] for curve in new for p in curve),1+1e-9)
        self.assertTrue(any(abs(p[0]-1)<1e-9 for curve in new for p in curve))
        self.assertEqual(rep(partial,'MODEL_VIEW').to_string(),body)
        self.assertEqual(coordinates(rep(partial,'SECTION_VIEW')),section)
        self.assertEqual(ifcopenshell.util.representation.get_representation(partial,'Plan','Body','PLAN_VIEW').to_string(),plan)
        self.assertEqual(coordinates(rep(inside,'ELEVATION_VIEW')),old_inside)
        exclude=ifcopenshell.util.element.get_pset(drawing.element,'EPset_Drawing','Exclude')
        self.assertIn(front,ifcopenshell.util.selector.filter_elements(model,exclude))

    def test_rotated_and_mirrored_coordinates_use_the_correct_cut_halfspace(self):
        for mirrored in (False,True):
            with self.subTest(mirrored=mirrored):
                house=House('Placed wires');storey=house.storey('Ground',elevation=0)
                railing=storey.railing('Rotated',path=[(0,0,1),(0,2,1)])
                placement=np.eye(4);placement[:3,:3]=((0,-1,0),(1,0,0),(0,0,1));placement[0,3]=2
                ifcopenshell.api.geometry.edit_object_placement(house.model,product=railing,matrix=placement,is_si=True)
                drawing=house.add_drawing('cc',x=1,y=0,z=2,radius=4,view='elevation',direction=(-1,0,0))
                model=house.model
                sign=-1 if mirrored else 1
                if mirrored:
                    house.mirror_x=True
                    model=house._export_model()
                    railing=model.by_guid(railing.GlobalId)
                camera=np.eye(4);camera[:3,2]=(sign,0,0);camera[0,3]=sign
                clip_railing_projection_wires(model,model.by_guid(drawing.element.GlobalId),camera)
                rep=ifcopenshell.util.representation.get_representation(railing,'Model','Body','ELEVATION_VIEW')
                transform=ifcopenshell.util.placement.get_local_placement(railing.ObjectPlacement)
                points=np.array([(transform@np.r_[p,1.])[:3] for curve in coordinates(rep) for p in curve])
                self.assertLessEqual(np.max(sign*(points[:,0]-sign)),1e-9)
                self.assertTrue(np.any(np.isclose(points[:,0],sign)))


if __name__=='__main__':unittest.main()
