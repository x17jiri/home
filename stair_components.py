"""Shared stair geometry and model components for the house."""
import math
import numpy as np
from shapely.geometry import Polygon, LineString
import ifcopenshell.api.root
import ifcopenshell.api.spatial
import ifcopenshell.api.geometry
import ifcopenshell.api.material
import ifcopenshell.api.style
import ifcopenshell.api.pset
import ifcopenshell.util.element
import ifcopenshell.util.representation

def ellipse_winder_layout(v):
    """The accepted ellipse: 40 cm main-axis reduction, 4° lead, 280/140 mm.

    Compute from dimensions rather than a generated study file. Nosing
    length is deliberately kept distinct from normal clear passage width.
    The unchanged upper flight meets the left rectangular landing; its
    street edge follows the actual S.05 wall face.
    """
    from shapely.affinity import translate
    from shapely.geometry import box, Point
    from shapely.ops import unary_union
    from basement_ellipse_study import solve, ellipse
    from basement_ellipse_clipping_study import rebalance, landing_extension

    x0,y0,x1,y1=v['basement_stair_room'].bounds
    if not math.isclose(x1-x0,2.20,abs_tol=1e-8):
        raise ValueError('Accepted elliptical stairs require a 2.20 m room width')
    count=v['BASEMENT_STAIR_LOWER_RISERS']-1
    seed=solve(1.8,count=count,going=.28,main_axis_reduction=.40,
               minimum_inner=.14,mode='shortest_nose',main_lead_deg=4)
    if not seed['feasible']:raise ValueError('No feasible elliptical stair layout')
    _,layout=rebalance(seed,minimum_gap=.14,equal_gaps=True,minimum_nose_length=.99)
    origin=np.array((x0,y0))
    # Facet the ellipses to 0.5 mm for the IFC. Simplify between protected
    # nose endpoints, since a nearly tangent inner corner can otherwise go.
    def simplify_with_anchors(polygon,anchors):
        coords=np.array(polygon.exterior.coords)[:-1]
        indices=sorted(set(int(np.argmin(np.linalg.norm(coords-p,axis=1))) for p in anchors))
        points=[]
        for i,j in zip(indices,indices[1:]+[indices[0]+len(coords)]):
            chain=np.array([coords[k%len(coords)] for k in range(i,j+1)])
            points.extend(list(LineString(chain).simplify(.0005).coords)[:-1])
        return Polygon(points)
    polygons=[]
    for k,p in enumerate(layout['tread_polygons_m']):
        anchors=[layout[key][j] for key in ('inner_points_m','outer_points_m') for j in (k,k+1)]
        polygon=simplify_with_anchors(Polygon(p),np.array(anchors))
        polygons.append(translate(polygon,xoff=x0,yoff=y0))
    inner=np.array(layout['inner_points_m'])+origin
    outer=np.array(layout['outer_points_m'])+origin
    boundaries=list(zip(inner,outer))
    original_landing=box(x0,y0,x0+1.,v['basement_landing_end_y'])
    extension=simplify_with_anchors(landing_extension(layout),
        np.array([layout['inner_points_m'][-1],layout['outer_points_m'][-1],[1.,0.]]))
    extension=translate(extension,xoff=x0,yoff=y0)
    retained=original_landing.union(extension)
    # The ellipse tip and rectangle corner coincide mathematically; discard
    # floating-point duplicate vertices before making solids or fireboards.
    outline=[]
    for p in retained.exterior.coords[:-1]:
        if not outline or math.dist(p,outline[-1])>1e-8:outline.append(p)
    if math.dist(outline[-1],outline[0])<1e-8:outline.pop()
    retained=Polygon(outline)
    united=unary_union(polygons)
    if (retained.geom_type!='Polygon' or not retained.is_valid
            or any(not p.is_valid for p in polygons)
            or abs(sum(p.area for p in polygons)-united.area)>1e-8
            or united.intersection(retained).area>1e-8
            or united.union(retained).difference(v['basement_stair_room']).area>1e-8):
        raise ValueError('Elliptical stairs/landing must be valid, disjoint and inside S.05')
    for k,p in enumerate(polygons):
        for j in (k,k+1):
            if LineString(boundaries[j]).difference(p.buffer(1e-8)).length>1e-6:
                raise ValueError('IFC simplification removed a shared stair nose')

    # Station zero is the final nosing at the level landing. Increasing
    # station follows the walking curve down towards the basement floor.
    phi=np.radians(layout['main_angles_deg']);axes=layout['main_axes_m']
    centre=np.array(layout['centre_m'])+origin
    ts=np.linspace(phi[-1],phi[0],4001)
    xy_dense=ellipse(*axes,ts)+centre
    arc_s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy_dense,axis=0),axis=1))]
    stations=np.interp(phi[::-1],ts[::-1],arc_s[::-1])[::-1]
    def point_and_tangent(s):
        s=float(s)
        t=float(np.interp(np.clip(s,0,arc_s[-1]),arc_s,ts))
        point=ellipse(*axes,t)+centre
        tangent=ellipse(*axes,t-1e-6)-ellipse(*axes,t+1e-6)
        tangent=tangent/np.linalg.norm(tangent)
        if s<0:point=point+s*tangent
        if s>arc_s[-1]:point=point+(s-arc_s[-1])*tangent
        return point,tangent
    r=v['BASEMENT_STAIR_RISER_HEIGHT'];z0=v['BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS']['S.05']
    sample_s=np.linspace(stations[0],0.,601)
    xy=np.array([point_and_tangent(s)[0] for s in sample_s])
    tangents=np.array([point_and_tangent(s)[1] for s in sample_s])
    z=np.interp(sample_s,stations[::-1],z0+r*np.arange(count+1,0,-1))
    intervals=np.clip(np.searchsorted(stations[::-1],sample_s,side='right')-1,0,count-1)
    pitches=np.arctan(r/np.diff(stations[::-1])[intervals])
    normals=np.column_stack((tangents*np.sin(pitches)[:,None],np.cos(pitches)))

    def inner_chain(polygon,start,end):
        coords=np.array(polygon.exterior.coords)[:-1]
        i=np.argmin(np.linalg.norm(coords-start,axis=1));j=np.argmin(np.linalg.norm(coords-end,axis=1))
        first=np.array([coords[k%len(coords)] for k in range(i,j+1 if j>=i else j+len(coords)+1)])
        second=np.array([coords[k%len(coords)] for k in range(i,j-1 if j<=i else j-len(coords)-1,-1)])
        return min((first,second),key=lambda path:LineString(path).length)
    inner_edge=np.vstack([inner_chain(p,a[0],b[0])[:-1]
                          for p,a,b in zip(polygons,boundaries,boundaries[1:])]+[inner[-1:]])
    beta=np.radians(layout['outer_angles_deg'])
    outer_edge=ellipse(*layout['outer_axes_m'],np.linspace(beta[0],beta[-1],81))+centre
    # Side-fixed guards keep their inner faces flush with the tread edges.
    # Reusing the old 30 mm inward inset would consume 120 mm of this
    # curved passage after allowing both complete 60 mm rail/post widths.
    def guard(edge):
        line=LineString(edge)
        options=[line.parallel_offset(.03,side,join_style=2) for side in ('left','right')]
        offset=min(options,key=lambda p:p.intersection(united.buffer(.001)).length)
        if offset.geom_type!='LineString':raise ValueError('A stair guard must be continuous')
        pts=np.array(offset.coords)
        if np.linalg.norm(pts[0]-edge[0])>np.linalg.norm(pts[-1]-edge[0]):pts=pts[::-1]
        nose_s=np.array([line.project(Point(p)) for p in edge_noses])
        rail_s=np.array([line.project(Point(p)) for p in pts])
        heights=np.interp(rail_s,nose_s,z0+r*np.arange(1,count+2))
        return np.column_stack((pts,heights))
    edge_noses=inner;inner_guard=guard(inner_edge)
    edge_noses=outer;outer_guard=guard(outer_edge)
    # Diagnostic only: this minimum between edge curves is not a certified
    # full-width passage or the one-third offset of a true parallel curve.
    edge_spacing=LineString(inner_edge).distance(LineString(outer_edge))
    guard_clearance=LineString(inner_guard[:,:2]).distance(LineString(outer_guard[:,:2]))-.06
    return dict(polygons=polygons,boundaries=boundaries,
        walk_noses=np.array(layout['main_points_m'])+origin,
        xyz=np.column_stack((xy,z)),normals=normals,retained=retained,
        original_landing=original_landing,landing_steps=0,
        minimum_nose_distances=np.array(layout['shortest_nose_gaps_mm'])/1000,
        nosing_lengths=np.array(layout['clipped_nose_widths_mm'])/1000,
        going=seed['going_m'],main_lead_deg=seed['main_lead_deg'],outer_axes=np.array(layout['outer_axes_m']),
        main_axes=np.array(axes),inner_axes=np.array(layout['inner_axes_m']),
        main_angles=phi,guide_inner_angles=np.radians(layout['guide_inner_angles_deg']),
        pitch=float(np.max(pitches)),centre=centre,
        clear_width=float(guard_clearance),guard_mounting='side-fixed outside tread edges',
        minimum_edge_spacing=float(edge_spacing),
        walking_stations=stations,point_and_tangent=point_and_tangent,
        inner_guard_path=inner_guard,outer_guard_path=outer_guard,outer_perimeter=outer_edge)


def reshape_stair_landing(landing,polygon):
    """Use a polygonal profile for an existing semantic landing and its annotation."""
    import ifcopenshell.util.placement
    placement=ifcopenshell.util.placement.get_local_placement(landing.ObjectPlacement)
    body=ifcopenshell.util.representation.get_representation(landing,'Model','Body','MODEL_VIEW')
    curve=body.Items[0].SweptArea.OuterCurve
    inverse=np.linalg.inv(placement)
    coords=[tuple(map(float,(inverse@np.array((x,y,placement[2,3],1.)))[:2]))
            for x,y in polygon.exterior.coords[:-1]]
    # IfcArbitraryClosedProfileDef requires a closed curve, including its
    # repeated endpoint (as add_slab_representation originally creates).
    curve.Points.CoordList=[*coords,coords[0]]


def balanced_winder_layout(v, degrees=45):
    x0, y0, x1, y1 = v['basement_stair_room'].bounds
    split = (x0+x1)/2
    width = x1-split
    landing_end = v['basement_landing_end_y']
    exit_y = y0+.40
    count = v['BASEMENT_STAIR_LOWER_RISERS']-1
    angle = math.radians(degrees)
    # Equal chord going on the curved walking line, approximately 270 mm.
    radius = v['STAIR_TREAD_LENGTH']/(2*math.sin(angle/count/2))
    exit_x = split
    start_x = exit_x+radius*(1-math.cos(angle))
    start_y = exit_y+radius*math.sin(angle)
    centre_x = start_x-radius
    boundaries = []
    walk_noses = []
    for i, t in enumerate(np.linspace(0, angle, count+1)):
        walk = np.array((centre_x+radius*math.cos(t), start_y-radius*math.sin(t)))
        inner = np.array((split, landing_end+(count-i)*.15))
        if i == count:
            outer = np.array((split, y0))
        else:
            direction = walk-inner
            candidates = []
            for axis, value in ((0, x1), (1, y0)):
                if abs(direction[axis]) > 1e-10:
                    factor = (value-inner[axis])/direction[axis]
                    p = inner+factor*direction
                    if factor > 0 and split-1e-8 <= p[0] <= x1+1e-8 and p[1] >= y0-1e-8:
                        candidates.append((factor, p))
            outer = min(candidates, key=lambda row: row[0])[1]
        boundaries.append((inner, outer))
        walk_noses.append(walk)
    polygons = []
    for first, last in zip(boundaries, boundaries[1:]):
        points = [first[0], first[1]]
        # A step turning around the outer rectangular corner has five sides.
        if first[1][0] > x1-1e-8 and last[1][1] < y0+1e-8:
            points.append(np.array((x1, y0)))
        points.extend((last[1], last[0]))
        polygon = Polygon(points)
        if not polygon.is_valid or polygon.area <= 0:
            raise ValueError('Invalid balanced tread')
        polygons.append(polygon)
    r = v['BASEMENT_STAIR_RISER_HEIGHT']
    z0 = v['BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS']['S.05']
    t = np.linspace(0, angle, 601)
    xyz = np.column_stack((centre_x+radius*np.cos(t), start_y-radius*np.sin(t),
                           z0+r+count*r*t/angle))
    pitch = math.atan(count*r/(radius*angle))
    normals = np.column_stack((math.sin(pitch)*np.sin(t), math.sin(pitch)*np.cos(t),
                               np.full(len(t), math.cos(pitch))))
    return dict(polygons=polygons, boundaries=boundaries, walk_noses=np.array(walk_noses),
                xyz=xyz, normals=normals, retained=Polygon(((x0,y0),(split,y0),
                    (split,landing_end),(x0,landing_end))),
                pitch=pitch, radius=radius, angle=angle)


def rounded_winder_layout(v, *, landing_steps=0, minimum_nose_distance=None):
    """Set the walking line from the outside guard, then balance the nosings.

    The outer quarter circle is tangent to the west/street walls. The walking
    line is its inward parallel at one third of the minimum clear passage
    width from the guard's inner face. Equal *chords*, not equal arc lengths,
    determine the nose positions. By default the inner 150 mm divisions are
    preserved. ``landing_steps`` absorbs that many original upper treads into
    the level landing and replaces them at the bottom. An optional minimum
    checks the shortest distance between finite nosing segments, rather than
    only the distances along the inner edge.
    """
    from scipy.optimize import brentq
    x0, y0, x1, _ = v['basement_stair_room'].bounds
    split = (x0+x1)/2
    landing_end = v['basement_landing_end_y']
    outer_radius = min(x1-split, landing_end-y0)
    centre = np.array((x1-outer_radius, y0+outer_radius))
    # 30 mm rail inset and a 60 mm post: allow its complete inner face.
    guard_inset, guard_half_width = .03, .03
    guard_inner_radius = outer_radius-guard_inset-guard_half_width
    clear_width = min(x1-split-2*(guard_inset+guard_half_width),
                      landing_end-y0-(guard_inset+guard_half_width))
    offset = clear_width/3
    radius = guard_inner_radius-offset
    horizontal = centre[0]-split
    arc_length = radius*math.pi/2
    count = v['BASEMENT_STAIR_LOWER_RISERS']-1
    going = v['STAIR_TREAD_LENGTH']
    if not isinstance(landing_steps,int) or not 0 <= landing_steps < count:
        raise ValueError('landing_steps must be an integer below the tread count')
    if radius <= 0 or horizontal < -1e-9:
        raise ValueError('Rounded walking line does not fit the retained landing')

    def point_and_tangent(s):
        # Parameter increases from the retained landing towards the bottom.
        if s <= horizontal:
            return np.array((split+s, centre[1]-radius)), np.array((1., 0.))
        if s < horizontal+arc_length:
            angle = math.pi/2-(s-horizontal)/radius
            return (centre+radius*np.array((math.cos(angle), -math.sin(angle))),
                    np.array((math.sin(angle), math.cos(angle))))
        return (np.array((centre[0]+radius, centre[1]+s-horizontal-arc_length)),
                np.array((0., 1.)))

    stations = [0.]
    for _ in range(count+landing_steps):
        previous = point_and_tangent(stations[-1])[0]
        stations.append(brentq(lambda s: np.linalg.norm(point_and_tangent(s)[0]-previous)-going,
                              stations[-1]+1e-9, stations[-1]+2*going, xtol=1e-13))
    all_stations = np.array(stations)
    stations = np.array(stations[landing_steps:][::-1])
    walk_noses = np.array([point_and_tangent(s)[0] for s in stations])

    def outer_parameter(point):
        x,y = point
        if y >= centre[1]-1e-8 and abs(x-x1)<1e-8:
            return centre[1]-y
        if x <= centre[0]+1e-8 and abs(y-y0)<1e-8:
            return outer_radius*math.pi/2+centre[0]-x
        return outer_radius*math.atan2(centre[1]-y, x-centre[0])

    def outer_point(q, inset=0.):
        if q <= 0:
            return np.array((x1-inset, centre[1]-q))
        if q >= outer_radius*math.pi/2:
            return np.array((centre[0]-(q-outer_radius*math.pi/2), y0+inset))
        angle = q/outer_radius
        return centre+(outer_radius-inset)*np.array((math.cos(angle),-math.sin(angle)))

    def boundary_at(walk, inner_y):
        inner = np.array((split, inner_y))
        direction=walk-inner
        candidates=[]
        if abs(direction[0])>1e-10:
            factor=(x1-inner[0])/direction[0]; p=inner+factor*direction
            if factor>0 and p[1]>=centre[1]-1e-8:candidates.append((factor,p))
        if abs(direction[1])>1e-10:
            factor=(y0-inner[1])/direction[1];p=inner+factor*direction
            if factor>0 and split-1e-8<=p[0]<=centre[0]+1e-8:candidates.append((factor,p))
        delta=inner-centre
        roots=np.roots((direction@direction,2*delta@direction,delta@delta-outer_radius**2))
        for root in roots:
            if abs(root.imag)<1e-9 and root.real>0:
                p=inner+root.real*direction
                if p[0]>=centre[0]-1e-8 and p[1]<=centre[1]+1e-8:
                    candidates.append((float(root.real),p))
        factor,outer=min(candidates,key=lambda row:row[0])
        if factor < 1-1e-8:raise ValueError('Walking line lies outside the tread')
        return inner,outer
    if minimum_nose_distance is None:
        boundaries=[boundary_at(walk,landing_end+(count+landing_steps-i)*.15)
                    for i,walk in enumerate(walk_noses)]
    else:
        if minimum_nose_distance <= 0:
            raise ValueError('minimum_nose_distance must be positive')
        boundaries=[boundary_at(walk_noses[-1],landing_end+landing_steps*.15)]
        for walk in walk_noses[-2::-1]:
            following=boundaries[-1]; first_y=following[0][1]+minimum_nose_distance
            def clearance_error(y):
                return (LineString(boundary_at(walk,y)).distance(LineString(following))
                        -minimum_nose_distance)
            samples=np.linspace(first_y,first_y+2.,301)
            previous_y=samples[0]; previous_error=clearance_error(previous_y)
            if abs(previous_error)<1e-10:
                inner_y=previous_y
            else:
                for y in samples[1:]:
                    error=clearance_error(y)
                    if previous_error*error<=0:
                        inner_y=brentq(clearance_error,previous_y,y,xtol=1e-13)
                        break
                    previous_y,previous_error=y,error
                else:
                    raise ValueError('Unable to balance the minimum nosing distance')
            boundaries.append(boundary_at(walk,inner_y))
        boundaries.reverse()
    outer_stations=np.array([outer_parameter(b[1]) for b in boundaries])
    if np.any(np.diff(outer_stations)<=0):
        raise ValueError('Balanced outer noses must remain ordered')
    # One shared faceted perimeter ensures adjacent treads meet exactly.
    arc_knots=np.linspace(0,outer_radius*math.pi/2,19)
    perimeter_stations=np.unique(np.r_[outer_stations,arc_knots])
    perimeter_stations=perimeter_stations[(perimeter_stations>=outer_stations[0]-1e-9)
                                         &(perimeter_stations<=outer_stations[-1]+1e-9)]
    polygons=[]
    for i,(first,last) in enumerate(zip(boundaries,boundaries[1:])):
        qs=perimeter_stations[(perimeter_stations>=outer_stations[i]-1e-9)
                               &(perimeter_stations<=outer_stations[i+1]+1e-9)]
        points=[first[0],*(outer_point(q) for q in qs),last[0]]
        polygon=Polygon(points)
        if not polygon.is_valid or polygon.area<=0:raise ValueError('Invalid rounded tread')
        polygons.append(polygon)
    r=v['BASEMENT_STAIR_RISER_HEIGHT'];z0=v['BASEMENT_ROOM_FINISHED_FLOOR_HEIGHTS']['S.05']
    sample_s=np.linspace(stations[0],stations[-1],601)
    xy=np.array([point_and_tangent(s)[0] for s in sample_s])
    tangent=np.array([point_and_tangent(s)[1] for s in sample_s])
    xyz=np.column_stack((xy,np.interp(sample_s,stations[::-1],z0+r*np.arange(count+1,0,-1))))
    intervals=np.clip(np.searchsorted(stations[::-1],sample_s,side='right')-1,0,count-1)
    ds=np.diff(stations[::-1])[intervals]
    pitches=np.arctan(r/ds)
    normals=np.column_stack((tangent*np.sin(pitches)[:,None],np.cos(pitches)))
    # Level 150 mm handrail extensions also cover the walking-line endpoints
    # where a balanced nose reaches the outside edge obliquely.
    landing_outer_end=outer_radius*math.pi/2+horizontal
    guard_stations=np.unique(np.r_[min(outer_stations[0],centre[1]-walk_noses[0,1]-.15),
        perimeter_stations,arc_knots[arc_knots>outer_stations[-1]],landing_outer_end+.15])
    rail_xy=np.array([outer_point(q,guard_inset) for q in guard_stations])
    rail_z=np.interp(guard_stations,outer_stations,z0+r*np.arange(1,count+2))
    original_landing=Polygon(((x0,y0),(split,y0),(split,landing_end),(x0,landing_end)))
    retained=original_landing
    if landing_steps:
        # Preserve the old facet breakpoints at the absorbed nosings, so
        # the new landing contains those two original tread footprints exactly.
        absorbed_qs=[outer_parameter(boundary_at(point_and_tangent(s)[0],
                     landing_end+j*.15)[1]) for j,s in enumerate(all_stations[:landing_steps+1])]
        tail_qs=np.unique(np.r_[outer_stations[-1],arc_knots[arc_knots>outer_stations[-1]],
                               absorbed_qs,landing_outer_end])
        extension=Polygon([boundaries[-1][0],*(outer_point(q) for q in tail_qs)])
        retained=retained.union(extension)
        if not retained.is_valid or retained.geom_type!='Polygon':
            raise ValueError('Expanded landing must be a connected polygon')
    return dict(polygons=polygons,boundaries=boundaries,walk_noses=walk_noses,
        xyz=xyz,normals=normals,retained=retained,original_landing=original_landing,
        landing_steps=landing_steps,minimum_nose_distances=np.array([
            LineString(a).distance(LineString(b)) for a,b in zip(boundaries,boundaries[1:])]),
        pitch=float(np.max(pitches)),
        radius=radius,angle=math.pi/2,centre=centre,outer_radius=outer_radius,
        guard_inner_radius=guard_inner_radius,walking_offset=offset,clear_width=clear_width,
        walking_stations=stations,point_and_tangent=point_and_tangent,
        outer_guard_path=np.column_stack((rail_xy,rail_z)),
        outer_perimeter=np.array([outer_point(q) for q in perimeter_stations]))


def mesh_component(storey, name, vertices, faces, material, *, covering=False, colour=None):
    model = storey.house.model
    part = ifcopenshell.api.root.create_entity(model,
        ifc_class='IfcCovering' if covering else 'IfcBuildingElementPart',
        predefined_type='CLADDING' if covering else 'USERDEFINED', name=name)
    ifcopenshell.api.spatial.assign_container(model, products=[part], relating_structure=storey.element)
    ifcopenshell.api.geometry.edit_object_placement(model, product=part, matrix=np.eye(4), is_si=True)
    body = ifcopenshell.api.geometry.add_mesh_representation(model,
        context=storey.house._body_context, vertices=[vertices], faces=[faces])
    ifcopenshell.api.geometry.assign_representation(model, product=part, representation=body)
    if material not in storey.house._materials:
        storey.house._materials[material] = ifcopenshell.api.material.add_material(model, name=material)
    ifcopenshell.api.material.assign_material(model, products=[part], type='IfcMaterial',
        material=storey.house._materials[material])
    style = storey.house._surface_style('slab', color=colour or ('#ffffff' if covering else '#C8B090'), transparency=0)
    ifcopenshell.api.style.assign_representation_styles(model, shape_representation=body, styles=[style])
    return part


def prism(storey, name, outline, bottom, top, material, *, covering=False):
    outline = list(outline)
    if top-bottom <= 1e-8:
        raise ValueError('Prism must have positive height')
    n = len(outline)
    vertices = [(x,y,z) for z in (bottom,top) for x,y in outline]
    faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh_component(storey,name,vertices,faces,material,covering=covering)


def framed_cell(storey, name, polygon, floor_z, top_z, *, wearing=.06, board=.015):
    """Closed, floor-supported timber cell; continuous load-spreading base.

    The specified PROMATECT-H enclosure targets R15. This geometry does not
    itself certify the assembly, floor bearing, joints or tread performance.
    """
    coords = tuple(polygon.exterior.coords)[:-1]
    parts = [prism(storey,name+' load-spreading base',coords,floor_z,floor_z+.018,'Wood')]
    parts.append(prism(storey,name+' bottom fireboard',coords,floor_z+.018,
                       floor_z+.018+board,'PROMATECT-H',covering=True))
    deck_top = top_z-wearing-board
    deck_bottom = deck_top-.025
    parts.append(prism(storey,name+' structural deck',coords,deck_bottom,deck_top,'Wood'))
    parts.append(prism(storey,name+' top fireboard',coords,deck_top,top_z-wearing,
                       'PROMATECT-H',covering=True))
    base_top = floor_z+.018+board
    frame = polygon.buffer(-board-.04, join_style=2)
    if frame.is_empty or frame.geom_type != 'Polygon':
        raise ValueError('Insufficient space for the enclosed timber frame')
    perimeter = list(frame.exterior.coords)
    beam_depth = min(.10,deck_bottom-base_top)
    for i,(a,b) in enumerate(zip(perimeter,perimeter[1:]),1):
        axis_z = deck_bottom-beam_depth/2
        parts.append(storey.beam(f'{name} top rail {i}',start=(*a,axis_z),end=(*b,axis_z),
            size=(.06,beam_depth),material='Wood',color='#C8B090'))
        length = math.dist(a,b)
        for j,t in enumerate(np.linspace(0,1,max(2,math.ceil(length/.4)+1))[:-1],1):
            x,y = np.array(a)+t*(np.array(b)-a)
            if axis_z-beam_depth/2 > base_top+.01:
                parts.append(storey.beam(f'{name} post {i}-{j}',start=(x,y,base_top),
                    end=(x,y,axis_z-beam_depth/2),size=(.06,.10),material='Wood',color='#C8B090'))
    # Each step cell is enclosed on every vertical face; adjoining cells
    # therefore also provide continuous closed risers.
    for i,(a,b) in enumerate(zip(coords,coords[1:]+coords[:1]),1):
        panel = LineString((a,b)).buffer(board,cap_style=2).intersection(polygon)
        if panel.area > 1e-9:
            parts.append(prism(storey,f'{name} side fireboard {i}',
                tuple(panel.exterior.coords)[:-1],floor_z+.018,deck_top,
                'PROMATECT-H',covering=True))
    return parts


def add_winder_supports(storey, stair, trial, landing, *, floor_z, board=.015):
    parts=[]
    for i,polygon in enumerate(trial['polygons'],1):
        top = floor_z+i*stair.riser_height
        parts.extend(framed_cell(storey,f'{stair.Name} cell {i}',polygon,floor_z,top,board=board))
    top = storey.elevation+stair.end_height
    parts.extend(framed_cell(storey,'Basement retained landing support',trial['retained'],
                            floor_z,top,wearing=.15,board=board))
    for product in (stair,landing):
        pset=ifcopenshell.api.pset.add_pset(storey.house.model,product=product,name='BBIM_StairProtection')
        ifcopenshell.api.pset.edit_pset(storey.house.model,pset=pset,properties={
            'RequiredFireRating':'R15','Cladding':'PROMATECT-H','Thickness':board,
            'Construction':'Closed timber cells with load-spreading bases; joint and bearing design in D.2'})
    object.__setattr__(stair,'components',(*stair.tread_elements,*parts))
    return tuple(parts)


def add_split_basement_stairs(storey, *, left_x, right_x, front_y, landing_end_y,
                              upper_width, gap, lower_rises, upper_rises, rise,
                              floor_height, going, timber_spec, construction,
                              colour, landing_thickness=.15, railing_height=1.):
    """Two straight flights with one rise between adjacent flat half-landings.

    Floor-supported, enclosed timber cells use the same material specification
    as the former winders. The upper flight receives its protected IPE frame
    through the shared house workflow. No fire classification is inferred.
    """
    from shapely.geometry import box
    lower_left=left_x+upper_width+gap
    lower_width=right_x-lower_left
    if lower_width <= 0 or min(lower_rises,upper_rises) < 3:
        raise ValueError('Split stairs require two positive-width straight flights')
    upper_x=left_x+upper_width/2
    lower_x=(lower_left+right_x)/2
    split_x=left_x+upper_width+gap/2
    lower_end_height=floor_height+lower_rises*rise
    upper_start_height=lower_end_height+rise
    spec=dict(timber_spec,construction=construction,color=colour,
              underside='sloped',waist_thickness=landing_thickness)
    lower=storey.stair((lower_x,landing_end_y+(lower_rises-1)*going),
        (lower_x,landing_end_y),name='Basement lower stair flight',
        width=lower_width,start_height=floor_height,height=lower_rises*rise,
        risers=lower_rises,**spec)
    low_landing=storey.stair_landing((split_x,front_y),(right_x,landing_end_y),
        name='Basement lower middle stair landing',height=lower_end_height,
        thickness=landing_thickness,material='Wood',color=colour)
    high_landing=storey.stair_landing((left_x,front_y),(split_x,landing_end_y),
        name='Basement middle stair landing',height=upper_start_height,
        thickness=landing_thickness,material='Wood',color=colour)
    upper=storey.stair((upper_x,landing_end_y),
        (upper_x,landing_end_y+(upper_rises-1)*going),name='Basement upper stair flight',
        width=upper_width,start_height=upper_start_height,height=upper_rises*rise,
        risers=upper_rises,**spec)
    supports=[]
    floor_z=storey.elevation+floor_height
    for i in range(lower.treads):
        local=((i*going,-lower_width/2,0,1),((i+1)*going,-lower_width/2,0,1),
               ((i+1)*going,lower_width/2,0,1),(i*going,lower_width/2,0,1))
        polygon=Polygon([(lower.placement@np.array(p))[:2] for p in local])
        supports.extend(framed_cell(storey,f'{lower.Name} cell {i+1}',polygon,
            floor_z,floor_z+(i+1)*rise,wearing=lower.tread_thickness))
    for label,landing,polygon,height in (
            ('lower',low_landing,box(split_x,front_y,right_x,landing_end_y),lower_end_height),
            ('upper',high_landing,box(left_x,front_y,split_x,landing_end_y),upper_start_height)):
        supports.extend(framed_cell(storey,f'Basement split {label} landing support',
            polygon,floor_z,storey.elevation+height,wearing=landing_thickness))
        pset=ifcopenshell.api.pset.add_pset(storey.house.model,product=landing,
                                         name='BBIM_SplitStairLanding')
        ifcopenshell.api.pset.edit_pset(storey.house.model,pset=pset,properties={
            'LandingRise':rise,'Part':label,'Arrangement':'Two flat landings with one intervening rise',
            'Support':'Enclosed floor-supported timber cell; connections and bearing detailed in D.2'})
    # Each inward guard fits within its flight; both faces leave the full
    # requested 50 mm gap. The short connector follows the change of level
    # at the garden edge, leaving the turning route through the landing open.
    rails=[]
    for label,flight in (('lower',lower),('upper',upper)):
        rails.append(storey.railing(f'Basement {label} flight railing',
            path=flight.railing_path('right',inset=.03),
            height=railing_height,color=colour))
    high=(left_x+upper_width-.03,landing_end_y-.03,storey.elevation+upper_start_height)
    low=(lower_left+.03,landing_end_y-.03,storey.elevation+lower_end_height)
    connector=storey.railing('Basement middle landing - flight gap railing',
        path=(high,low),height=railing_height,color=colour)
    mid_y=(front_y+landing_end_y)/2
    route=(lower.start,(lower_x,mid_y),(upper_x,mid_y),upper.end)
    lower.Description=('Straight floor-supported flight; enclosed timber cells with '
                       '15 mm PROMATECT-H; tread/seat/bearing design in D.2')
    return dict(lower=lower,upper=upper,landings=(low_landing,high_landing),
                supports=tuple(supports),railings=tuple(rails),connector=connector,
                route=route,split_x=split_x,lower_width=lower_width,upper_width=upper_width)


def clip_floor(profile, floor):
    clipped=[]
    for a,b in zip(profile,profile[1:]+profile[:1]):
        if a[1] >= floor-1e-10:clipped.append(a)
        if (a[1] < floor)!=(b[1] < floor):
            t=(floor-a[1])/(b[1]-a[1]);clipped.append((a[0]+t*(b[0]-a[0]),floor))
    clean=[]
    for p in clipped:
        if not clean or math.dist(p,clean[-1])>1e-9:clean.append(p)
    if len(clean)>1 and math.dist(clean[0],clean[-1])<1e-9:clean.pop()
    return clean


def flight_profile(storey, stair, name, profile, y0, y1, material, *, covering=False):
    profile=clip_floor(profile,stair.slab_height-stair.start_height)
    if len(profile)<3:return None
    n=len(profile)
    local=[(x,y,z,1.) for y in (y0,y1) for x,z in profile]
    vertices=[tuple((stair.placement@p)[:3]) for p in local]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh_component(storey,name,vertices,faces,material,covering=covering)


def add_steel_stair_frame(storey, stair, *, inset=.10, board=.015, gap=.005):
    """Two braced S235 IPE120s, four-sided PROMATECT-200 boxes and protected seats."""
    length=stair.length;slope=stair.riser_height/stair.tread_length
    cs=1/math.hypot(1,slope);sn=slope*cs
    steel_h,steel_w=.120,.064
    outer_h=steel_h+2*(board+gap);outer_w=steel_w+2*(board+gap)
    wood_board=.015
    top0=-stair.tread_thickness-wood_board
    parts=[];steels=[]
    transform=lambda x,y,z:tuple((stair.placement@np.array((x,y,z,1.)))[:3])
    normal=stair.placement[:3,:3]@np.array((-sn,0,cs))
    ends=(-stair.width/2+inset,stair.width/2-inset)
    def profile(top,bottom):return [(0,bottom),(length,slope*length+bottom),
                                  (length,slope*length+top),(0,top)]
    for label,y in zip(('left','right'),ends):
        centre0=top0-outer_h/(2*cs)
        cuts=[(transform(0,-2,-2),transform(0,2,-2),transform(0,0,2)),
              (transform(length,-2,-2),transform(length,2,-2),transform(length,0,2)),
              tuple((stair.placement@np.array((x,yy,stair.slab_height-stair.start_height,1.)))[:3]
                    for x,yy in ((-1,-1),(length+1,-1),(-1,1)))]
        beam=storey.beam(f'{stair.Name} {label} IPE120',
            start=transform(-.2,y,centre0-.2*slope),
            end=transform(length+.2,y,centre0+(length+.2)*slope),
            size=(steel_w,steel_h),material='Structural steel',color='#666666',
            height_axis=tuple(normal),cuts=cuts)
        beam.ObjectType='IPE120'
        body=ifcopenshell.util.representation.get_representation(beam,'Model','Body','MODEL_VIEW')
        solid=body.Items[0]
        while solid.is_a('IfcBooleanResult'):solid=solid.FirstOperand
        old=solid.SweptArea
        solid.SweptArea=storey.house.model.create_entity('IfcIShapeProfileDef',ProfileType='AREA',
            ProfileName='IPE120',OverallWidth=steel_w,OverallDepth=steel_h,
            WebThickness=.0044,FlangeThickness=.0063,FilletRadius=.007)
        ifcopenshell.util.element.remove_deep2(storey.house.model,old)
        parts.append(beam);steels.append(beam)
        for side,top,bottom,first,last in (
            ('top',top0,top0-board/cs,y-outer_w/2,y+outer_w/2),
            ('bottom',top0-(outer_h-board)/cs,top0-outer_h/cs,y-outer_w/2,y+outer_w/2),
            ('left',top0-board/cs,top0-(outer_h-board)/cs,y-outer_w/2,y-outer_w/2+board),
            ('right',top0-board/cs,top0-(outer_h-board)/cs,y+outer_w/2-board,y+outer_w/2)):
            part=flight_profile(storey,stair,f'{beam.Name} fireboard {side}',profile(top,bottom),
                                first,last,'PROMATECT-200',covering=True)
            if part is not None:parts.append(part)
        for i in range(stair.treads):
            a,b=i*stair.tread_length,(i+1)*stair.tread_length
            top=(i+1)*stair.riser_height-stair.tread_thickness-wood_board
            seat=[(a,slope*a+top0),(b,top),(a,top)]
            core=flight_profile(storey,stair,f'{beam.Name} timber seat {i+1}',seat,
                                y-outer_w/2+wood_board,y+outer_w/2-wood_board,'Wood')
            if core is not None:parts.append(core)
            for side,first,last in (('left',y-outer_w/2,y-outer_w/2+wood_board),
                                    ('right',y+outer_w/2-wood_board,y+outer_w/2)):
                part=flight_profile(storey,stair,f'{beam.Name} seat {i+1} {side} fireboard',seat,
                    first,last,'PROMATECT-H',covering=True)
                if part is not None:parts.append(part)
            part=flight_profile(storey,stair,f'{beam.Name} seat {i+1} top fireboard',
                [(a,top),(b,top),(b,top+wood_board),(a,top+wood_board)],
                y-outer_w/2,y+outer_w/2,'PROMATECT-H',covering=True)
            if part is not None:parts.append(part)
            # The front of the triangular seat must also remain enclosed.
            part=flight_profile(storey,stair,f'{beam.Name} seat {i+1} front fireboard',
                [(a,slope*a+top0),(a+wood_board,slope*(a+wood_board)+top0),
                 (a+wood_board,top),(a,top)],y-outer_w/2,y+outer_w/2,'PROMATECT-H',covering=True)
            if part is not None:parts.append(part)
    # Welded transverse ties provide ambient lateral restraint at each tread.
    for i in range(1,stair.treads+1):
        x=i*stair.tread_length-.05
        z=slope*x+top0-(board+gap+.025)/cs
        y0,y1=ends[0]+steel_w/2,ends[1]-steel_w/2
        brace=storey.beam(f'{stair.Name} transverse tie {i}',
            start=transform(x,y0,z),end=transform(x,y1,z),size=(.05,.05),
            material='Structural steel',color='#666666',height_axis=tuple(normal))
        brace.ObjectType='RHS50x50x5'
        body=ifcopenshell.util.representation.get_representation(brace,'Model','Body','MODEL_VIEW')
        solid=body.Items[0];old=solid.SweptArea
        solid.SweptArea=storey.house.model.create_entity('IfcRectangleHollowProfileDef',
            ProfileType='AREA',ProfileName='RHS50x50x5',XDim=.05,YDim=.05,WallThickness=.005,
            InnerFilletRadius=.005,OuterFilletRadius=.01)
        ifcopenshell.util.element.remove_deep2(storey.house.model,old)
        parts.append(brace)
        # Cross-ties are protected by four boards around the rectangular tube.
        m=brace.placement;n0=.025+gap;outer=n0+board
        for side,coords in (
            ('top',[(-outer,n0),(outer,n0),(outer,outer),(-outer,outer)]),
            ('bottom',[(-outer,-outer),(outer,-outer),(outer,-n0),(-outer,-n0)]),
            ('left',[(-outer,-n0),(-n0,-n0),(-n0,n0),(-outer,n0)]),
            ('right',[(n0,-n0),(outer,-n0),(outer,n0),(n0,n0)])):
            verts=[tuple((m@np.array((xx,yy,zz,1.)))[:3]) for xx in (0,brace.length) for yy,zz in coords]
            faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
            parts.append(mesh_component(storey,f'{brace.Name} fireboard {side}',verts,faces,
                                        'PROMATECT-200',covering=True))
    pset=ifcopenshell.api.pset.add_pset(storey.house.model,product=stair,name='BBIM_SteelStairFrame')
    ifcopenshell.api.pset.edit_pset(storey.house.model,pset=pset,properties={
        'Section':'2 x IPE120 S235','RequiredFireRating':'R15','ProtectionSystemTarget':'R30',
        'Cladding':'PROMATECT-200','BoardThickness':board,'Gap':gap,'ProtectedSides':4,
        'BoardTableDesignTemperatureC':450.,'BoxSectionFactorUpperBound':310.,
        'TreadSeatCladding':'PROMATECT-H 15 mm','BoxDepth':outer_h,
        'LateralRestraint':'Transverse RHS50x50x5 ties at each tread; protected connections'})
    object.__setattr__(stair,'components',tuple(parts))
    object.__setattr__(stair,'steel_beams',tuple(steels))
    return tuple(parts)
