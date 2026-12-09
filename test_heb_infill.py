"""HEB channel infill: no downstand, no steel loss, no double-counted volume."""
import unittest

import ifcopenshell.geom
import ifcopenshell.util.element
import ifcopenshell.util.representation
import ifcopenshell.util.shape
import numpy as np

from ifc_utils import House
from steel_profiles import add_heb_concrete_infill, heb_profile, heb_section


def mesh(element):
    settings=ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS,True)
    return ifcopenshell.geom.create_shape(settings,element)


class HEBInfillTests(unittest.TestCase):
    def test_channels_preserve_section_and_length_for_either_span_direction(self):
        for start,end in [((1,2,3),(5,2,3)),((5,2,3),(1,2,3))]:
            with self.subTest(start=start):
                house=House('HEB channel test');storey=house.storey('Ceiling',elevation=0)
                section=heb_section(180)
                steel=storey.beam('HEB180',start=start,end=end,size=(.18,.18),material='Structural steel')
                body=ifcopenshell.util.representation.get_representation(steel,'Model','Body','MODEL_VIEW')
                body.Items[0].SweptArea=heb_profile(house.model,section)
                before=mesh(steel)
                infill=add_heb_concrete_infill(storey,steel,section)
                after,concrete=mesh(steel),mesh(infill)
                self.assertAlmostEqual(ifcopenshell.util.shape.get_volume(before.geometry),
                                       ifcopenshell.util.shape.get_volume(after.geometry))
                total=sum(ifcopenshell.util.shape.get_volume(s.geometry) for s in (after,concrete))
                self.assertAlmostEqual(total,4*.18*.18,places=7)
                points=np.asarray(concrete.geometry.verts).reshape(-1,3)
                np.testing.assert_allclose(points.min(axis=0),(1,2-.09,3-.09+.014),atol=1e-8)
                np.testing.assert_allclose(points.max(axis=0),(5,2+.09,3+.09-.014),atol=1e-8)
                self.assertFalse(ifcopenshell.util.element.get_pset(infill,'Pset_BeamCommon','LoadBearing'))
                self.assertEqual(ifcopenshell.util.element.get_pset(steel,'Pset_BeamCommon','FireRating'),'R30')


if __name__=='__main__':
    unittest.main()
