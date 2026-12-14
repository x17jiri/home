"""Independent checks of the horizontal two-span beam force transfer."""
import unittest
import numpy as np
from ring_beam_roof_forces import ring_response,simple_comparison


class RingBeamForceTests(unittest.TestCase):
    def test_centre_point_load_simple_span_closed_form(self):
        r=ring_response([2.5],[10.],[0.,5.],1e4,[0.,5.])
        self.assertAlmostEqual(max(r['moment_kNm']),10*5/4,places=9)
        np.testing.assert_allclose(r['support_forces_kN'],[5.,5.],atol=1e-10)
        self.assertAlmostEqual(max(r['elastic_gross_deflection_mm']),10*5**3/(48*1e4)*1000,places=9)

    def test_equal_spans_equal_centre_loads(self):
        # Equal span L=4m, centre load P=10kN on each span. Three-moment
        # equation: Mmiddle=-3PL/16, RA=5P/16, RB=11P/8, RC=5P/16.
        r=ring_response([2.,6.],[10.,10.],[0.,4.,8.],1e4,[0.,8.])
        self.assertAlmostEqual(r['moment_kNm'][r['stations_m'].index(4.)],-7.5,places=9)
        np.testing.assert_allclose(r['support_forces_kN'],[3.125,13.75,3.125],atol=1e-10)

    def test_overhang_load_keeps_moment_at_support(self):
        r=ring_response([-.2],[10.],[0.,5.],1e4,[-.3,5.])
        np.testing.assert_allclose(r['support_forces_kN'],[10.4,-.4],atol=1e-10)
        self.assertAlmostEqual(r['moment_kNm'][r['stations_m'].index(0.)],-2.,places=9)

    def test_interior_release_static_comparison(self):
        spans=simple_comparison([2.,6.],[10.,10.],[0.,4.,8.])
        for span in spans:
            self.assertAlmostEqual(span['M_positive_kNm'],10.,places=9)
            self.assertAlmostEqual(span['V_abs_kN'],5.,places=9)
            np.testing.assert_allclose(span['support_forces_kN'],[5.,5.],atol=1e-10)

    def test_nonuniform_case_matches_independent_pynite(self):
        from Pynite import FEModel3D
        points=[-.11,.89,1.78,2.73,3.68,4.57,5.57,6.24,7.21,8.10,9.10]
        forces=[3.,4.,6.,8.,5.,4.,5.,9.,12.,8.,3.]
        supports=[.12,5.37,8.87];ends=[-.2,9.19];EI=31476000*.33*.24**3/12
        r=ring_response(points,forces,supports,EI,ends)
        m=FEModel3D();E=31.476e9;I=.33*.24**3/12
        m.add_material('C25',E,E/2.4,.2,0);m.add_section('RC',.33*.24,I,I,1e-4)
        for i,x in enumerate(r['stations_m']):
            name=f'N{i}';m.add_node(name,x,0.,0.)
            lateral=x in supports
            m.def_support(name,x==supports[0],lateral,True,True,True,False)
            if i:m.add_member(f'B{i}',f'N{i-1}',name,'C25','RC')
            load=r['point_loads_kN'][i]
            if load:m.add_node_load(name,'FY',load*1000,case='Q')
        m.add_load_combo('Q',{'Q':1});m.analyze_linear(check_stability=True)
        for x,reaction in zip(supports,r['support_forces_kN']):
            node=m.nodes[f'N{r["stations_m"].index(x)}']
            self.assertAlmostEqual(reaction,-node.RxnFY['Q']/1000,places=8)
        for i,u in enumerate(r['elastic_gross_deflection_mm']):
            self.assertAlmostEqual(u,m.nodes[f'N{i}'].DY['Q']*1000,places=8)
        # Uniform scaling of EI cannot change force distribution.
        softer=ring_response(points,forces,supports,EI/4,ends)
        np.testing.assert_allclose(softer['moment_kNm'],r['moment_kNm'],atol=1e-9)


if __name__=='__main__':unittest.main()
