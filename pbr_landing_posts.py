"""Conservative axial R15 screening of the six landing posts, using current IFC.

Run with .venv-pdf/bin/python pbr_landing_posts.py. Does not regenerate the
model. C22 minimum, four-sided fire exposure, full pinned buckling length,
and the entire stair/landing vertical fire load assigned to ONE post.
Connections, eccentric bending and overall lateral restraint are separate
detailing requirements; this calculation does not certify those details.
"""
from __future__ import annotations

import json
from math import pi, sqrt
from pathlib import Path

import ifcopenshell
import ifcopenshell.geom
import ifcopenshell.util.element
import ifcopenshell.util.shape
import numpy as np


ROOT=Path(__file__).resolve().parent


def axial_fire_resistance(width, length, minutes=15.):
    # EN 338 C22; EC5 reduced cross-section method and column buckling.
    beta_n=.8/1000  # m/min, unprotected solid softwood
    k0=min(minutes/20.,1.)
    d_eff=beta_n*minutes+k0*.007
    b=width-2*d_eff
    if b<=0:raise ValueError('No effective timber section remains')
    fc0k=20e6;E005=6700e6;kfi=1.25;gamma_m_fi=1.
    slenderness=length/(b/sqrt(12))
    relative=slenderness/pi*sqrt(fc0k/E005)
    imperfection=.2
    k=.5*(1+imperfection*(relative-.3)+relative**2)
    kc=1. if relative<=.3 else 1/(k+sqrt(k*k-relative**2))
    capacity=kc*kfi*fc0k/gamma_m_fi*b*b
    return dict(minutes=minutes,initial_section_m=width,effective_section_m=b,
                effective_char_depth_m=d_eff,pinned_length_m=length,
                relative_slenderness=relative,buckling_reduction=kc,
                axial_resistance_kn=capacity/1000)


def calculate(ifc_path=ROOT/'house2.ifc'):
    model=ifcopenshell.open(str(ifc_path))
    settings=ifcopenshell.geom.settings();settings.set(settings.USE_WORLD_COORDS,True)
    def volume_and_bounds(element):
        shape=ifcopenshell.geom.create_shape(settings,element)
        points=np.asarray(shape.geometry.verts).reshape(-1,3)
        faces=np.asarray(shape.geometry.faces).reshape(-1,3)
        points=points[np.unique(faces)]
        return (ifcopenshell.util.shape.get_volume(shape.geometry),
                points.min(axis=0),points.max(axis=0))
    def product_volume(product):
        if product.Representation:return volume_and_bounds(product)[0]
        children=[c for c in ifcopenshell.util.element.get_decomposition(product) if c.Representation]
        if not children:raise ValueError('No geometry for '+product.Name)
        return sum(volume_and_bounds(c)[0] for c in children)
    posts=[e for e in model.by_type('IfcBeam') if e.Name.startswith('Middle stair landing support post ')]
    assert len(posts)==6,len(posts)
    specs=[]
    for post in posts:
        volume,lo,hi=volume_and_bounds(post)
        assert abs((hi-lo)[0]-.12)<1e-8 and abs((hi-lo)[1]-.12)<1e-8
        specs.append((post,volume,float(hi[2]-lo[2])))
    names=['Lower stair flight','Upper stair flight','Middle stair landing']
    components={name:next(e for e in model.by_type('IfcElement') if e.Name==name) for name in names}
    volumes={name:product_volume(e) for name,e in components.items()}
    # Include the horizontal loaded plan area of both complete stair flights
    # and the landing; no division by six and no credit for other stair supports.
    areas={}
    for name,e in components.items():
        targets=[e] if e.Representation else list(ifcopenshell.util.element.get_decomposition(e))
        boxes=[volume_and_bounds(c)[1:] for c in targets if c.Representation]
        lo=np.min([b[0] for b in boxes],axis=0);hi=np.max([b[1] for b in boxes],axis=0)
        areas[name]=float((hi[0]-lo[0])*(hi[1]-lo[1]))
    timber_unit_weight=5.0  # kN/m³, conservatively above C22 mean density
    permanent=sum(volumes.values())*timber_unit_weight+1.0  # +1kN railings/fixings
    live_area=sum(areas.values())
    qk=4.0;psi2=.3
    live_fire=live_area*qk*psi2
    length=max(s[2] for s in specs)
    post_self_weight=max(s[1] for s in specs)*timber_unit_weight
    demand=permanent+live_fire+post_self_weight
    resistance=axial_fire_resistance(.12,length)
    return dict(status='axial member screening; connection and lateral detailing required',
                grade='C22 minimum',post_count=len(posts),
                fire_exposure='four sides, no wall restraint credited',
                component_volumes_m3=volumes,loaded_plan_areas_m2=areas,
                timber_unit_weight_kn_m3=timber_unit_weight,extra_dead_load_kn=1.,
                live_load_kn_m2=qk,psi2=psi2,
                all_stair_dead_load_kn=permanent,all_stair_fire_live_load_kn=live_fire,
                one_post_self_weight_kn=post_self_weight,
                demand_on_one_post_kn=demand,**resistance,
                axial_utilisation=demand/resistance['axial_resistance_kn'])


if __name__=='__main__':
    result=calculate()
    target=ROOT/'build/house2/pbr_landing_posts.json'
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))
