"""Use railing drawing geometry consistently for lines and surface visibility."""

import ifcopenshell.util.element
import ifcopenshell.util.representation
import ifcopenshell.util.placement
import ifcopenshell.util.unit
import ifcopenshell.api.pset
import numpy as np


def clip_polyline_to_halfspace(points, origin, normal, tolerance=1e-9):
    """Keep the pieces at/beyond a cut, where (point-origin)·normal <= 0.

    Return separate polylines when a bent curve leaves and re-enters the
    visible half-space. Never bridge the removed portion of a curve.
    """
    points=np.asarray(points,dtype=float)
    origin=np.asarray(origin,dtype=float);normal=np.asarray(normal,dtype=float)
    pieces=[];current=[]
    for a,b in zip(points,points[1:]):
        da,db=(float((p-origin)@normal) for p in (a,b))
        if abs(da)<tolerance:da=0.
        if abs(db)<tolerance:db=0.
        inside_a,inside_b=da<=0,db<=0
        if inside_a and inside_b:
            segment=(a,b)
        elif inside_a!=inside_b:
            crossing=a+(b-a)*da/(da-db)
            segment=(a,crossing) if inside_a else (crossing,b)
        else:segment=None
        if segment is not None and np.linalg.norm(segment[1]-segment[0])>tolerance:
            if current and np.linalg.norm(current[-1]-segment[0])>tolerance:
                pieces.append(current);current=[]
            if not current:current.append(segment[0])
            current.append(segment[1])
        elif current:
            pieces.append(current);current=[]
        if not inside_b and current:
            pieces.append(current);current=[]
    if current:pieces.append(current)
    return [[[float(x) for x in p] for p in piece] for piece in pieces]


def projection_polylines(representation):
    """Resolve mapped/mirrored wires into the product's local coordinates."""
    def walk(items,transform):
        for item in items:
            if item.is_a('IfcMappedItem'):
                matrix=transform@ifcopenshell.util.placement.get_mappeditem_transformation(item)
                yield from walk(item.MappingSource.MappedRepresentation.Items,matrix)
            elif item.is_a('IfcGeometricCurveSet'):
                for curve in item.Elements:
                    if not curve.is_a('IfcPolyline'):
                        raise ValueError('Railing wire representation must contain polylines')
                    yield [(transform@np.r_[p.Coordinates,1.])[:3] for p in curve.Points]
            else:raise ValueError('Railing wire representation must contain curve sets or mapped wires')
    return list(walk(representation.Items,np.eye(4)))


def clip_railing_projection_wires(model,drawing,camera_matrix):
    """Clip only this renderer's temporary IFC wires to the camera cut plane.

    Native SVG projection handles solid cuts, but projects complete loose
    curves even on the discarded camera side. Physical bodies, plan
    representations and the persisted source IFC remain unchanged.
    """
    target=ifcopenshell.util.element.get_pset(drawing,'EPset_Drawing','TargetView')
    if target not in ('ELEVATION_VIEW','SECTION_VIEW'):return 0
    camera=np.asarray(camera_matrix,dtype=float)
    origin,normal=camera[:3,3],camera[:3,2]
    scale=ifcopenshell.util.unit.calculate_unit_scale(model)
    changed=0;excluded=[]
    for railing in model.by_type('IfcRailing'):
        if not ifcopenshell.util.element.get_pset(railing,'BBIM_Railing','ProjectionWireframe'):continue
        representation=ifcopenshell.util.representation.get_representation(railing,'Model','Body',target)
        if representation is None:continue
        placement=ifcopenshell.util.placement.get_local_placement(railing.ObjectPlacement)
        # Convert the SI camera plane to local IFC length units. This also
        # covers rotated placements and X-mirrored drawing exports.
        local_origin=(np.linalg.inv(placement)@np.r_[origin/scale,1.])[:3]
        local_normal=placement[:3,:3].T@normal
        curves=[];was_clipped=False
        for points in projection_polylines(representation):
            if any(np.dot(np.array(p)-local_origin,local_normal)>1e-9 for p in points):was_clipped=True
            for piece in clip_polyline_to_halfspace(points,local_origin,local_normal):
                curves.append(model.createIfcPolyline([model.createIfcCartesianPoint(p) for p in piece]))
        if not was_clipped:continue
        changed+=1
        if curves:
            representation.Items=(model.createIfcGeometricCurveSet(curves),)
            representation.RepresentationType='GeometricCurveSet'
        else:
            # Keep IFC representations valid; hide a wholly discarded guard
            # in this drawing instead of making an empty curve set.
            excluded.append(railing.GlobalId)
    if excluded:
        props=ifcopenshell.util.element.get_pset(drawing,'EPset_Drawing')
        selectors=[props.get('Exclude') or '',*excluded]
        ifcopenshell.api.pset.edit_pset(model,pset=model.by_id(props['id']),
                                      properties={'Exclude':' + '.join(s for s in selectors if s)})
    return changed


def activate_railing_drawing_bodies(tool, drawing):
    """Switch only the temporary Blender meshes, retaining the physical IFC body.

    The SVG serializer already selects target-view representations. Bonsai's
    surface-fill raycasts also need drawing geometry rather than model posts.
    Wire-only elevation guards have no faces and therefore do not hide objects.
    """
    from bonsai.core.geometry import switch_representation
    import bpy

    clip_railing_projection_wires(tool.Ifc.get(),drawing,bpy.context.scene.camera.matrix_world)

    target = ifcopenshell.util.element.get_pset(drawing, "EPset_Drawing", "TargetView")
    context_type = "Plan" if target == "PLAN_VIEW" else "Model"
    count = 0
    for railing in tool.Ifc.get().by_type("IfcRailing"):
        obj = tool.Ifc.get_object(railing)
        representation = ifcopenshell.util.representation.get_representation(
            railing, context_type, "Body", target,
        )
        if obj is not None and representation is not None:
            switch_representation(tool.Ifc, tool.Geometry, obj, representation)
            count += 1
    return count
