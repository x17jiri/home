"""Independent checks of the calculation reproduced by the editable workbook."""
import math
import unittest

import numpy as np
from scipy.integrate import dblquad

from pbr_overhangs import surface,vertical_bound
from pbr_review import clip_edges,edge_moment,sampled_factor


class ReviewChecks(unittest.TestCase):
    def test_clipped_edge_sum_matches_independent_area_quadrature(self):
        # A near receiver clips the long source: the closure edge is necessary.
        v = ((0.,-2.,-1.),(0.,2.,-1.),(0.,2.,1.),(0.,-2.,1.))
        p = (.25,1.8,.3)
        for theta in (.6,1.8,2.6,math.pi):
            moments = [edge_moment(r[4],r[5]) for r in clip_edges(v,p,theta)]
            actual = max(0.,math.cos(theta)*sum(m[-2] for m in moments)+
                         math.sin(theta)*sum(m[-1] for m in moments))
            expected = dblquad(lambda z,y:p[0]*max(0.,-p[0]*math.cos(theta)+(y-p[1])*math.sin(theta))/
                (math.pi*(p[0]**2+(y-p[1])**2+(z-p[2])**2)**2),
                -2.,2.,lambda y:-1.,lambda y:1.,epsabs=1e-8)[0]
            self.assertAlmostEqual(actual,expected,delta=2e-7)

    def test_angular_sampling_bounds_analytic_maximum(self):
        sources = [
            surface('horizontal','roof',((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)),(0,0,-1),1.),
            surface('sloped','roof',((-1,-1,-.5),(1,-1,.5),(1,1,.5),(-1,1,-.5)),(.5,0,-1),1.),
            surface('vertical','windows',((0,-2,-1),(0,2,-1),(0,2,1),(0,-2,1)),(1,0,0),1.)]
        for s in sources:
            for p in ((2.,.4,-1.5),(.25,1.8,.3),(-3.,.5,2.)):
                actual = sampled_factor(s,p)
                reference = vertical_bound(s,np.array([p[0]]),np.array([p[1]]),p[2])[0]
                self.assertGreaterEqual(actual+1e-12,reference)
                self.assertLessEqual(actual,reference/math.cos(math.radians(5))+1e-12)


if __name__ == '__main__':
    unittest.main()
