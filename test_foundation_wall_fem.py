"""Independent numerical checks of the exploratory 2D wall solver."""
import unittest

import numpy as np
from scipy.sparse.linalg import spsolve
from shapely.geometry import box

from foundation_wall_fem import (Mesh, assemble, contact_edges, mesh_regions,
    place_vertical_load, rolling_pressure, solve_contact, triangle_matrix, wall_section)


def region(poly, material='concrete', thickness=.3, tag='wall'):
    return dict(name=tag, poly=poly, material=material, thickness=thickness,
                gamma=25., material_tag=tag)


class ElementTests(unittest.TestCase):
    def test_rigid_motion_has_no_strain_or_energy(self):
        xy=np.array([[0.,0.],[2.,0.],[.3,1.]])
        K,DB,_=triangle_matrix(xy,30e6,.2,.3)
        for u in (np.tile([1.,0.],3),np.tile([0.,1.],3),
                  np.column_stack((-xy[:,1],xy[:,0])).ravel()):
            np.testing.assert_allclose(DB@u,0,atol=1e-8)
            np.testing.assert_allclose(K@u,0,atol=1e-8)

    def test_constant_strain_patch_matches_hookes_law(self):
        xy=np.array([[.2,.1],[2.,.3],[.4,1.]])
        _,DB,_=triangle_matrix(xy,30e6,.2,.3)
        u=np.column_stack((.003*xy[:,0]+.004*xy[:,1]+1,
                           -.002*xy[:,0]+.001*xy[:,1]-2)).ravel()
        D=30e6/(1-.2**2)*np.array([[1,.2,0],[.2,1,0],[0,0,.4]])
        np.testing.assert_allclose(DB@u,D@np.array([.003,.001,.002]),rtol=1e-11)

    def test_mesh_keeps_hole_and_material_interface(self):
        wall=box(0,0,2,2).difference(box(.7,.5,1.3,1.5))
        mesh=mesh_regions([region(wall),region(box(0,-.3,2,0),tag='footing')],.23)
        area=sum(triangle_matrix(mesh.nodes[t],1.,.2,1.)[2] for t in mesh.elements)
        self.assertAlmostEqual(area,wall.area+.6,places=7)
        K,_,_=assemble(mesh,{'concrete':30e6})
        np.testing.assert_allclose((K-K.T).data,0,atol=1e-7)

    def test_cantilever_deflection_matches_beam_theory(self):
        length,depth,thickness,E,P=3.,.5,.3,30e6,10.
        def displacement(step):
            mesh=mesh_regions([region(box(0,0,length,depth),thickness=thickness)],step)
            K,_,_=assemble(mesh,{'concrete':E})
            F=np.zeros(2*len(mesh.nodes));ends=np.flatnonzero(abs(mesh.nodes[:,0]-length)<1e-8)
            F[2*ends+1]=-P/len(ends)
            fixednodes=np.flatnonzero(abs(mesh.nodes[:,0])<1e-8)
            fixed=np.r_[2*fixednodes,2*fixednodes+1]
            free=np.setdiff1d(np.arange(len(F)),fixed)
            u=np.zeros(len(F));u[free]=spsolve(K[free][:,free],F[free])
            return -u[2*ends+1].mean()
        exact=P*length**3/(3*E*(thickness*depth**3/12))
        coarse,fine=displacement(.10),displacement(.05)
        self.assertLess(abs(fine/exact-1),.05)
        self.assertLess(abs(fine-exact),abs(coarse-exact))


class ContactAndLoadTests(unittest.TestCase):
    def test_uniform_compression_conserves_force_moment_and_pressure(self):
        mesh=mesh_regions([region(box(0,0,2,.6),thickness=.8,tag='footing')],.15)
        K,_,_=assemble(mesh,{'concrete':30e6})
        F=np.zeros(2*len(mesh.nodes));ledger=[]
        # A uniform traction on the upper edge, with trapezoidal end weights.
        top=np.flatnonzero(abs(mesh.nodes[:,1]-.6)<1e-8)
        top=top[np.argsort(mesh.nodes[top,0])]
        for a,b in zip(top,top[1:]):
            f=(mesh.nodes[b,0]-mesh.nodes[a,0])*40/2
            F[2*a+1]-=f;F[2*b+1]-=f
        solved=solve_contact(K,F,mesh.nodes,contact_edges(mesh),.8,20000.)
        self.assertAlmostEqual(solved['reaction'][1::2].sum(),80.,places=6)
        np.testing.assert_allclose(solved['balance'],0,atol=1e-6)
        pressure=solved['pressure'][solved['spring_nodes']]
        np.testing.assert_allclose(pressure,50.,rtol=.02)

    def test_soil_cannot_take_tension(self):
        mesh=mesh_regions([region(box(0,0,2,.6),thickness=.8,tag='footing')],.1)
        K,_,_=assemble(mesh,{'concrete':30e6})
        F=np.zeros(2*len(mesh.nodes));ledger=[]
        place_vertical_load(F,mesh,1.8,.6,80.,ledger,'eccentric compression')
        solved=solve_contact(K,F,mesh.nodes,contact_edges(mesh),.8,20000.)
        self.assertGreaterEqual(solved['pressure'].min(),0.)
        self.assertGreater(solved['u'][1::2].max(),0.)
        self.assertGreater(solved['iterations'],1)

    def test_load_interpolation_preserves_eccentricity(self):
        mesh=Mesh(np.array([[0.,1.],[.2,1.]]),np.empty((0,3),int),[],np.empty(0,int))
        F=np.zeros(4);ledger=[]
        place_vertical_load(F,mesh,.075,1.,10.,ledger,'point')
        self.assertAlmostEqual(F[1::2].sum(),-10.)
        self.assertAlmostEqual(mesh.nodes[:,0]@F[1::2],-.75)

    def test_rolling_average_finds_interior_optimum(self):
        r=rolling_pressure([0.,1.,2.],[0.,100.,0.],1.)
        self.assertAlmostEqual(r['start_m'],.5)
        self.assertAlmostEqual(r['pressure_kPa'],75.)

    def test_horizontal_section_integrates_known_stress_around_hole(self):
        poly=box(0,-2,2,0).difference(box(.75,-1.5,1.25,-.5))
        mesh=mesh_regions([region(poly,material='basement',tag='basement')],.17)
        stress=np.tile([0.,-100.,0.],(len(mesh.elements),1))
        cut=wall_section(mesh,stress,z=-1.037)
        self.assertAlmostEqual(cut['total_kN'],1.5*.3*100,places=6)
        self.assertAlmostEqual(cut['max_025m_kN_m'],.3*100,places=6)


if __name__=='__main__':unittest.main()
