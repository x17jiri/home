"""200x250 mm ground-floor lintel feasibility; current IFC, no model mutation.

ULS section and conservative cracked-EI serviceability screens. Not a complete
bearing, anchorage, transverse-transfer or fire design.
"""
from pathlib import Path
import hashlib, json, math
import numpy as np
import ifcopenshell, ifcopenshell.geom, ifcopenshell.util.element as element
from scipy.integrate import cumulative_trapezoid
from scipy.optimize import brentq
from garage_rc_lintel_check import capacity
from ytong_lintel_check import effects
from roof_frame_3d_house2 import House2Inputs
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/ground_rc_lintel_check'
sha=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

def geometry():
    m=ifcopenshell.open(str(ROOT/'house2.ifc'))
    settings=ifcopenshell.geom.settings();settings.set(settings.USE_WORLD_COORDS,True)
    slabs={}
    for name in ['Ceiling - 0.03 Pokoj 3','Ceiling - 0.05 Koupelna a chodba','Ceiling - Schodiště']:
        slab=next(s for s in m.by_type('IfcSlab') if s.Name==name)
        ps=element.get_psets(slab)['BBIM_MiakoSlab']
        ys=[];spans=[]
        for part in element.get_decomposition(slab):
            if not (part.Name or '').endswith('Ceramic U-shell'):continue
            shape=ifcopenshell.geom.create_shape(settings,part)
            v=np.array(shape.geometry.verts).reshape(-1,3)
            ys.append(float((v[:,1].min()+v[:,1].max())/2))
            spans.append(float(np.ptp(v[:,0])))
        assert all(abs(s-ps['SpanLength'])<1e-8 for s in spans)
        ys.sort(); edges=[ys[0]-.08,*[(a+b)/2 for a,b in zip(ys,ys[1:])],ys[-1]+.08]
        widths=[b-a for a,b in zip(edges,edges[1:])]
        assert abs(sum(widths)-ps['OverallWidth'])<1e-8
        slabs[name]=dict(length_m=ps['SpanLength'],y_m=ys,tributary_width_m=widths)
    return slabs

def cracked_section(r,Ec):
    b=r['width_mm'];d=r['d_mm'];dp=r['dp_mm'];As=r['As_mm2'];Asp=r['Asp_mm2'];alpha=200000/Ec
    x=brentq(lambda x:b*x*x/2+(alpha-1)*Asp*(x-dp)-alpha*As*(d-x),dp,d)
    I=b*x**3/3+alpha*As*(d-x)**2+(alpha-1)*Asp*(x-dp)**2
    return dict(x_mm=x,I_mm4=I,E_MPa=Ec)

def displacement(yy,pp,start,end,supports,q,EI):
    # Numerical integration of the exact Macaulay moment over both overhangs.
    a,b=supports
    rb=(sum(P*(y-a) for y,P in zip(yy,pp))+q*(end-start)*((start+end)/2-a))/(b-a)
    ra=sum(pp)+q*(end-start)-rb
    xx=np.unique(np.r_[np.linspace(start,end,40001),yy,a,b])
    mm=ra*np.maximum(0,xx-a)+rb*np.maximum(0,xx-b)-sum((P*np.maximum(0,xx-y) for y,P in zip(yy,pp)),start=np.zeros_like(xx))-q*np.maximum(0,xx-start)**2/2
    slope=cumulative_trapezoid(mm/EI,xx,initial=0)
    u=cumulative_trapezoid(slope,xx,initial=0)
    ua=np.interp(a,xx,u);ub=np.interp(b,xx,u)
    u=u-ua-(ub-ua)/(b-a)*(xx-a)
    active=(xx>=a)&(xx<=b)
    return float(np.max(np.abs(u[active]))*1000)

def calculate():
    data=House2Inputs(ROOT/'house2.py');slabs=geometry()
    lo=data.get('STAIRWAY_OPENING_FRONT_Y');clear=data.get('HALLWAY_OPENING_LENGTH');hi=lo+clear
    bearing=.25;start=lo-bearing;end=hi+bearing;supports=[lo-bearing/2,hi+bearing/2]
    r=capacity(250,25,2,16,2,12,width=200,links=8,cover=35,spacing=100,cot_theta=1.)
    assert r['bottom_clear_spacing_mm']>=max(16,16+5,20)
    assert r['link_spacing_mm']<=r['link_max_spacing_mm']
    assert r['x_over_d']<.45 and r['tension_strain']>r['yield_strain']
    g_area=3.28+.015*18+data.get('CEMFLOW_AND_FINISH_THICKNESS')*22+.03*.6+.5
    q_area=3.;g_line=.3*.21*25+.2*.25*25
    short=cracked_section(r,31000.);long=cracked_section(r,31000./4.) # creep coefficient 3
    cases=[]
    for label,keys in [('room3',['Ceiling - 0.03 Pokoj 3','Ceiling - 0.05 Koupelna a chodba']),('stairs',['Ceiling - 0.05 Koupelna a chodba','Ceiling - Schodiště'])]:
        yy=[];areas=[]
        for key in keys:
            slab=slabs[key]
            for y,width in zip(slab['y_m'],slab['tributary_width_m']):
                if start<=y<=end:
                    yy.append(y);areas.append(slab['length_m']*width/2)
        pp=[(1.35*g_area+1.5*q_area)*a for a in areas];qd=1.35*g_line
        uls=effects(yy,pp,start,end,supports,qd,[lo,hi])
        assert abs(uls['force_residual_kN'])<1e-9
        z=r['lever_arm_mm'];v=uls['VEd_at_or_inside_support_faces_kN'];M=uls['MEd_kNm']
        util=(M*1000/z+.5*v*r['cot_theta'])/r['tension_force_kN']
        # All permanent loads + 0.3 imposed with E/(1+3); remaining 0.7Q at short-term E.
        uq=displacement(yy,[(g_area+.3*q_area)*a for a in areas],start,end,supports,g_line,long['E_MPa']*1000*long['I_mm4']*1e-12)
        ui=displacement(yy,[.7*q_area*a for a in areas],start,end,supports,0.,short['E_MPa']*1000*short['I_mm4']*1e-12)
        sls=effects(yy,[(g_area+.3*q_area)*a for a in areas],start,end,supports,g_line,[lo,hi])
        # Indicative flexural crack check, long-term quasi-permanent stress,
        # conservative fct,eff=0 in strain-difference term (no tension stiffening).
        sigma=(sls['MEd_kNm']*1e6)*200000*(r['d_mm']-long['x_mm'])/(long['E_MPa']*long['I_mm4'])
        hceff=min(2.5*(250-r['d_mm']),(250-long['x_mm'])/3,250/2)
        rho=r['As_mm2']/(200*hceff)
        # c to longitudinal bar surface includes link; k1=.8,k2=.5,k3=3.4,k4=.425.
        sr=3.4*(35+8)+.8*.5*.425*16/rho
        wk=sr*sigma/200000
        cases.append(dict(opening=label,equivalent_ceiling_strip_m=sum(slabs[key]['length_m']/2 for key in keys),
            point_y_m=yy,tributary_areas_m2=areas,point_design_loads_kN=pp,ULS=uls,
            bending_utilisation=M/r['MRd_kNm'],shear_utilisation=v/r['VRd_kN'],
            tension_with_shear_shift_utilisation=util,
            full_cracked_creep_deflection_bound_mm=uq+ui,quasi_permanent_steel_stress_MPa=sigma,
            indicative_crack_width_mm=wk))
    return dict(source_hashes={p:sha(ROOT/p) for p in ['house2.py','house2.ifc','ground_rc_lintel_check.py','garage_rc_lintel_check.py','ytong_lintel_check.py']},
        geometry=dict(clear_span_m=clear,bearing_m=bearing,total_length_m=end-start,support_span_m=supports[1]-supports[0],opening_faces_y_m=[lo,hi],supports_y_m=supports),
        slabs=slabs,section=r,g_area_including_partition_kPa=g_area,q_area_kPa=q_area,g_line_kN_m=g_line,
        short_cracked_section=short,long_cracked_section=long,creep_coefficient_assumed=3.,cases=cases,
        scope='Feasibility only: bending/shear/tension and indicative SLS. No timber-post load onto lintel. Bearing-region roof junction loads, masonry bearing, anchorage, transverse transfer/torsion, shrinkage and fire not fully designed. Full-width 300mm concrete cap required to retain existing beam bearings; its strength not credited to longitudinal section.')

if __name__=='__main__':
    r=calculate();OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'results.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:v for k,v in r.items() if k not in ['source_hashes','slabs']},indent=2))
