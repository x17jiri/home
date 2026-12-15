"""200x500 RC lintel under P1: 100kN design force, IFC roof-space check.

Read-only house check. No automatic official report or geometry changes.
"""
from pathlib import Path
import hashlib,json,math
import numpy as np
import ifcopenshell, ifcopenshell.geom
from roof_frame_3d_house2 import House2Inputs
from garage_rc_lintel_check import capacity
from roof_heb_check import beam_effects
from ground_rc_lintel_check import cracked_section,displacement
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/house2/purlin_rc_lintel_check'
sha=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

def geometry_check(d):
    m=ifcopenshell.open(str(ROOT/'house2.ifc'))
    settings=ifcopenshell.geom.settings();settings.set(settings.USE_WORLD_COORDS,True)
    wall=next(w for w in m.by_type('IfcWall') if (w.Name or '').startswith('Upper load-bearing wall -'))
    shape=ifcopenshell.geom.create_shape(settings,wall)
    vv=np.array(shape.geometry.verts).reshape(-1,3);ff=np.array(shape.geometry.faces).reshape(-1,3)
    def top_at(x,y):
        heights=[]
        for face in ff:
            triangle=vv[face]
            matrix=np.vstack([triangle[:,:2].T,np.ones(3)])
            if abs(np.linalg.det(matrix))<1e-10:continue
            bary=np.linalg.solve(matrix,np.array([x,y,1]))
            if min(bary)>=-1e-8:heights.append(float(bary@triangle[:,2]))
        if not heights:raise ValueError(('No wall surface at',x,y))
        return max(heights)
    opening=next(o for o in m.by_type('IfcOpeningElement') if o.Name=='Living room - kitchen opening')
    opening_shape=ifcopenshell.geom.create_shape(settings,opening)
    ov=np.array(opening_shape.geometry.verts).reshape(-1,3)
    left=float(ov[:,0].min());right=float(ov[:,0].max());bottom=float(ov[:,2].max())
    assert math.isclose(right-left,d.get('LIVING_ROOM_OPENING_WIDTH'),abs_tol=1e-8)
    assert math.isclose(bottom,d.get('UPPER_FLOOR_START')+d.get('UPPER_DOOR_TOP_HEIGHT'),abs_tol=1e-8)
    x0=left-.25;x1=right+.25;y=(vv[:,1].min()+vv[:,1].max())/2
    top=bottom+.5
    checks=[dict(x_m=x,wall_top_z_m=top_at(x,y),gap_above_beam_mm=(top_at(x,y)-top)*1000)
            for x in [x0,left,d.get('PURLIN_X_POSITIONS')[0],right,x1]]
    # The upper envelope is piecewise linear; include every mesh vertex X
    # inside the beam length, plus both Y faces and all beam corners.
    xx=sorted(set([x0,x1,*[float(x) for x in vv[:,0] if x0<=x<=x1]]))
    minimum=min(top_at(x,yy)-top for x in xx for yy in [y-.1,y,y+.1])
    box0=np.array([x0,y-.1,bottom]);box1=np.array([x1,y+.1,top])
    roof_collisions=[]
    for member in m.by_type('IfcBeam'):
        if not (member.Name or '').startswith(('Krokev ','Vaznice ','Spojovací trám mezi vaznicemi')):continue
        sh=ifcopenshell.geom.create_shape(settings,member)
        vertices=np.array(sh.geometry.verts).reshape(-1,3)
        overlap=np.minimum(vertices.max(0),box1)-np.maximum(vertices.min(0),box0)
        if np.all(overlap>1e-7):roof_collisions.append(member.Name)
    assert minimum>0 and not roof_collisions
    return dict(opening_left_x_m=left,opening_right_x_m=right,beam_x_extent_m=[x0,x1],wall_center_y_m=y,
                beam_bottom_z_m=bottom,beam_top_z_m=top,
                opening_height_above_finished_floor_mm=(bottom-d.get('UPPER_FINISHED_FLOOR_HEIGHT'))*1000,
                wall_top_checks=checks,minimum_wall_top_gap_mm=minimum*1000,
                roof_structural_member_bbox_collisions=roof_collisions,
                method='Actual IFC wall top triangles, including complete bearing length and beam width. Beam replaces masonry below this existing envelope; no roof raised or opening lowered.')

def calculate():
    d=House2Inputs(ROOT/'house2.py');geo=geometry_check(d)
    clear=d.get('LIVING_ROOM_OPENING_WIDTH');bearing=.25;L=clear+bearing;total=clear+2*bearing
    a=d.get('PURLIN_X_POSITIONS')[0]-(geo['opening_left_x_m']-bearing/2)
    height=d.get('PURLIN_Z')-d.get('PURLIN_SIZE')[1]/2-geo['beam_bottom_z_m']
    gwall=.3*height*6+2*.01*height*18
    gbeam=.2*.5*25;g=(gwall+gbeam)*total/L
    r=capacity(500,25,3,20,2,16,width=200,links=8,cover=35,spacing=100,cot_theta=1)
    e=beam_effects(L,a,100,1.35*g)
    # Only use steel-independent force effects from this helper, not its default steel-EI displacement.
    forces={key:e[key] for key in ['M_kNm','V_kN','RA_kN','RB_kN']}
    tension=(e['M_kNm']*1000/r['lever_arm_mm']+.5*e['V_kN'])/r['tension_force_kN']
    assert r['bottom_clear_spacing_mm']>=max(20,16+5,20)
    assert r['link_spacing_mm']<=r['link_max_spacing_mm']
    assert r['x_over_d']<.45 and r['tension_strain']>r['yield_strain']
    assert max(e['M_kNm']/r['MRd_kNm'],e['V_kN']/r['VRd_kN'],tension)<1
    long=cracked_section(r,31000/4)
    # Full prescribed design point force retained and all treated as sustained:
    # useful conservative creep sensitivity, NOT a derived actual SLS combination.
    u=displacement([a],[100],0,L,[0,L],g,long['E_MPa']*1000*long['I_mm4']*1e-12)
    return dict(source_hashes={p:sha(ROOT/p) for p in ['house2.py','house2.ifc','purlin_rc_lintel_check.py','garage_rc_lintel_check.py','roof_heb_check.py','ground_rc_lintel_check.py']},
        geometry=geo,clear_span_m=clear,bearing_m=bearing,support_span_m=L,total_length_m=total,
        prescribed_design_point_kN=100.,point_a_from_support_m=a,full_masonry_height_bound_m=height,
        g_masonry_kN_m=gwall,g_beam_kN_m=gbeam,g_redistributed_kN_m=g,section=r,ULS=forces,
        bending_utilisation=e['M_kNm']/r['MRd_kNm'],shear_utilisation=e['V_kN']/r['VRd_kN'],
        tension_with_shear_shift_utilisation=tension,
        cracked_long_term_deflection_with_full_design_force_mm=u,comparison_L300_mm=L*1000/300,
        contact_pressure_on_200x250_bearing_MPa=e['V_kN']/(.2*.25)/1000,
        scope='200x500 feasible in longitudinal ULS and current roof envelope. Full 100kN already design, no extra point-load factor. Own weight and full bounding masonry factored 1.35; beam/masonry volume deliberately double counted. Anchorage, Porfix bearings, purlin load introduction/spreaders, lateral restraint, shrinkage, full SLS and fire not fully designed.')

if __name__=='__main__':
    r=calculate();OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'results.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:v for k,v in r.items() if k not in ['source_hashes']},indent=2))
