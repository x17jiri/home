"""Independent checks of the tank placement and separated collection/overflow."""
import ast
from pathlib import Path
import unittest

from shapely.geometry import Polygon, Point, LineString

from cadastral_situation import DEFAULT_CADASTRE, NorthUpFrame, cadastral_parcel_area
from rainwater_design import layout
from roof_frame_3d import HouseInputs
from site_plan_annotations import SITE_PARCELS, model_map_point
from survey_points import named_survey_groups, read_survey_groups, SurveyAxes
import cov_design

ROOT=Path(__file__).resolve().parent


class RainwaterDesignTests(unittest.TestCase):
    def setUp(self):
        self.house=HouseInputs(ROOT/'house2.py')
        self.design=layout(self.house)
        self.tank=Polygon(self.design['corners_model_m'])

    def test_tank_and_working_pit_stay_on_owned_parcels(self):
        groups=named_survey_groups(read_survey_groups(ROOT/'points.txt'))
        axes=SurveyAxes.from_polylines(groups['street'],groups['neighbour'])
        frame=NorthUpFrame(-588800,-1144300,.106)
        site=cadastral_parcel_area(DEFAULT_CADASTRE,SITE_PARCELS,frame)
        pit=self.tank.buffer(.5,join_style=2)
        w,d=self.house.get('HOUSE_WIDTH'),self.house.get('HOUSE_DEPTH')
        for footprint in (self.tank,pit):
            placed=Polygon([model_map_point(x,y,axes,frame,w,d) for x,y in footprint.exterior.coords])
            self.assertTrue(site.covers(placed))

    def test_manufacturer_plan_clearances_from_wwtp_and_foundations(self):
        h=self.house.get
        cov=Point(cov_design.model_position(h('HOUSE_WIDTH'),
            h('FACADE_INSULATION_THICKNESS')+h('FACADE_THICKNESS'))).buffer(cov_design.DIAMETER/2)
        self.assertGreaterEqual(self.tank.distance(cov),1)
        # Extract the current per-wall footing override, without resolving
        # any IFC wall objects or running the house generator.
        assignment=next(node for node in self.house.tree.body if isinstance(node,ast.Assign)
                        and any(isinstance(t,ast.Name) and t.id=='foundation_footing_dimensions'
                                for t in node.targets))
        width=next(ast.literal_eval(value)[0] for key,value in
                   zip(assignment.value.keys,assignment.value.values)
                   if isinstance(key,ast.Name) and key.id=='wall_basement_front')
        footing_street_edge=h('BWT')/2-width/2
        clearance=footing_street_edge-self.tank.bounds[3]
        self.assertGreaterEqual(clearance,2.2)

    def test_collection_and_overflow_do_not_run_through_tank_body(self):
        for route in [*self.design['collection_routes_model_m'],self.design['overflow_route_model_m']]:
            self.assertAlmostEqual(LineString(route).intersection(self.tank).length,0)
        self.assertEqual(self.design['collection_routes_model_m'][0][-1],
                         self.design['collection_routes_model_m'][1][-1])
        self.assertEqual(self.design['collection_routes_model_m'][2][0],
                         self.design['collection_routes_model_m'][0][-1])
        self.assertEqual(self.design['collection_routes_model_m'][2][-1],self.design['inlet_model_m'])
        self.assertNotEqual(self.design['inlet_model_m'],self.design['overflow_model_m'])

    def test_layout_follows_house_width_and_keeps_street_view_order(self):
        class WiderHouse:
            def get(inner,name):
                return self.house.get(name)+(1 if name=='HOUSE_WIDTH' else 0)
        wider=layout(WiderHouse())
        self.assertAlmostEqual(wider['centre_model_m'][0]-self.design['centre_model_m'][0],1)
        cov_x,_=cov_design.model_position(self.house.get('HOUSE_WIDTH'),.21)
        self.assertLess(self.design['centre_model_m'][0],cov_x)
        self.assertEqual(self.design['usable_volume_m3'],7)


if __name__=='__main__':unittest.main()
