"""Two straight basement flights and a one-rise split landing, study only.

Read the current IFC; remove the existing basement stair/landing bodies from
the obstruction query virtually. Keep all ground-floor stairs, HEBs and their
fire protection in place. Do not execute house2, write IFC or official plans.
"""
from __future__ import annotations

from dataclasses import dataclass,asdict
import hashlib
import json
import math
from pathlib import Path

import ifcopenshell
import ifcopenshell.geom
import ifcopenshell.util.element
import ifcopenshell.util.placement
import numpy as np

from stair_headroom import vertical_hits,within_headroom_region

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT/'build/house2/basement_split_landing_experiment'


@dataclass(frozen=True)
class Geometry:
    x0: float
    x1: float
    front_y: float
    landing_end_y: float
    tread_width: float
    going: float
    rise: float
    floor_z: float
    upper_landing_z: float
    top_z: float
    upper_rises: int

    @property
    def split_x(self): return (self.x0+self.x1)/2

    @property
    def left_x(self): return self.x0+self.tread_width/2

    @property
    def right_x(self): return self.x1-self.tread_width/2

    @property
    def lower_landing_z(self): return self.upper_landing_z-self.rise


def load_geometry(model,settings):
    upper = next(e for e in model.by_type('IfcStairFlight') if e.Name == 'Basement upper stair flight Flight')
    lower = next(e for e in model.by_type('IfcStairFlight') if e.Name == 'Basement lower stair flight Flight')
    props = ifcopenshell.util.element.get_pset(upper,'Pset_StairFlightCommon')
    matrix = ifcopenshell.util.placement.get_local_placement(upper.ObjectPlacement)
    shape = ifcopenshell.geom.create_shape(settings,upper)
    v = np.array(shape.geometry.verts).reshape(-1,3)
    width = float(v[:,0].max()-v[:,0].min())
    landing = next(e for e in model.by_type('IfcSlab') if e.Name == 'Basement middle stair landing')
    sh = ifcopenshell.geom.create_shape(settings,landing)
    lv = np.array(sh.geometry.verts).reshape(-1,3)
    floor = float(ifcopenshell.util.placement.get_local_placement(lower.ObjectPlacement)[2,3])
    gap = .24  # Retain the current flight spacing, rather than a new width change.
    x0 = float(v[:,0].min())
    n = int(props['NumberOfRiser'])
    h = float(props['RiserHeight'])
    g = Geometry(x0=x0,x1=x0+2*width+gap,front_y=float(lv[:,1].min()),
        landing_end_y=float(matrix[1,3]),tread_width=width,going=float(props['TreadLength']),
        rise=h,floor_z=floor,upper_landing_z=float(matrix[2,3]),
        top_z=float(matrix[2,3]+n*h),upper_rises=n)
    if not math.isclose((g.upper_landing_z-g.floor_z)/h,7.,abs_tol=1e-8):
        raise ValueError('Study expects the current 7+8-rise stair geometry')
    return g


def obstruction_meshes(model,settings,g):
    meshes = []
    for e in model.by_type('IfcElement'):
        name = e.Name or ''
        if (name.startswith(('Basement lower stair flight','Basement upper stair flight',
                             'Basement lower flight','Basement upper flight','Basement middle',
                             'Basement retained landing support'))
                or not e.Representation):
            continue
        if not e.is_a() in {'IfcSlab','IfcBeam','IfcCovering','IfcBuildingElementPart','IfcStairFlight'}:
            continue
        if all(r.RepresentationType in {'Curve2D','GeometricCurveSet','Annotation2D'}
               for r in e.Representation.Representations):
            continue
        sh = ifcopenshell.geom.create_shape(settings,e)
        v = np.asarray(sh.geometry.verts).reshape(-1,3)
        if not within_headroom_region(v,(g.x0,g.front_y,g.x1,g.landing_end_y+7*g.going)):
            continue
        faces = np.asarray(sh.geometry.faces).reshape(-1,3)
        meshes.append((name,v[faces].copy()))
    return meshes


def flight_samples(g,*,lower,lower_rises=6,across_count=35,along_count=601):
    count = lower_rises if lower else g.upper_rises
    length = (count-1)*g.going
    along = np.linspace(.001,length-.001,along_count)
    across = np.unique(np.r_[np.linspace(-g.tread_width/2+.02,g.tread_width/2-.02,across_count),0.])
    a,b = np.meshgrid(along,across)
    if lower:
        x = g.right_x+b
        y = g.landing_end_y+length-a
        z = g.floor_z+g.rise+a*g.rise/g.going
        sign = -1.
    else:
        x = g.left_x+b
        y = g.landing_end_y+a
        z = g.upper_landing_z+g.rise+a*g.rise/g.going
        sign = 1.
    points = np.column_stack((x.ravel(),y.ravel(),z.ravel()))
    angle = math.atan(g.rise/g.going)
    # Rows are coordinates of world vectors in the inclined flight basis.
    basis = np.array([[0,sign*math.cos(angle),math.sin(angle)],
                      [1,0,0],[0,-sign*math.sin(angle),math.cos(angle)]])
    return points,np.isclose(b.ravel(),0.),basis


def minimum(clear,names,points,mask):
    indices = np.flatnonzero(mask)
    i = indices[np.argmin(clear[indices])]
    return dict(distance_mm=float(clear[i]*1000),point_m=points[i].tolist(),obstruction=str(names[i]))


def check_flight(g,meshes,*,lower,lower_rises=6):
    points,centre,basis = flight_samples(g,lower=lower,lower_rises=lower_rises)
    vertical,vnames = vertical_hits(points,meshes)
    normal,nnames = vertical_hits(points@basis.T,[(name,triangles@basis.T) for name,triangles in meshes])
    result = {}
    for label,mask in [('centreline',centre),('sampled_tread_width',np.ones(len(points),bool))]:
        result[label] = dict(vertical=minimum(vertical,vnames,points,mask),
                             perpendicular=minimum(normal,nnames,points,mask))
    result.update(slope_degrees=math.degrees(math.atan(g.rise/g.going)),
                  sample_count=len(points),edge_offset_mm=20,
                  normal_vector=basis[2].tolist())
    return result


def check_landing(g,meshes,*,lower):
    x0,x1 = (g.split_x,g.x1) if lower else (g.x0,g.split_x)
    xs = np.linspace(x0+.02,x1-.02,45)
    ys = np.linspace(g.front_y+.02,g.landing_end_y-.02,45)
    x,y = np.meshgrid(xs,ys)
    points = np.column_stack((x.ravel(),y.ravel(),np.full(x.size,g.lower_landing_z if lower else g.upper_landing_z)))
    clear,names = vertical_hits(points,meshes)
    return minimum(clear,names,points,np.ones(len(points),bool))


def section_segments(meshes,x):
    lines = []
    for name,triangles in meshes:
        for tri in triangles:
            hits = []
            for a,b in zip(tri,np.roll(tri,-1,axis=0)):
                if abs(a[0]-x) < 1e-9: hits.append(a[1:])
                if (a[0]-x)*(b[0]-x) < 0:
                    p = a+(x-a[0])/(b[0]-a[0])*(b-a)
                    hits.append(p[1:])
            if len(hits) >= 2 and np.linalg.norm(hits[0]-hits[1]) > 1e-9:
                lines.append((name,np.array(hits[:2])))
    return lines


def drawing(g,meshes,result):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    from matplotlib.backends.backend_pdf import PdfPages
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    plt.rcParams.update({'font.size':10,'svg.fonttype':'none'})
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    svg_dir = OUTPUT.parent/'src';svg_dir.mkdir(exist_ok=True)
    def dimension(ax,a,b,label,offset=(0,0)):
        a,b = np.array(a),np.array(b)
        ax.annotate('',a,b,arrowprops=dict(arrowstyle='<->',color='#444',lw=.8))
        mid=(a+b)/2+offset
        ax.text(*mid,label,ha='center',va='center',fontsize=8,bbox=dict(fc='white',ec='none',pad=.3))
    with PdfPages(OUTPUT.with_suffix('.pdf')) as pdf:
        fig = plt.figure(figsize=(16.54,11.69),layout='constrained')
        fig.get_layout_engine().set(rect=(0,.065,1,.935))
        ax = fig.add_subplot(1,2,1)
        ax3 = fig.add_subplot(1,2,2,projection='3d')
        ax.set_title('Půdorys – dvě přímá ramena a dělená podesta',fontsize=14)
        offset = g.floor_z
        colors = ('#d4e5cf','#b9d1af')
        for lower,color in zip((True,False),colors):
            xa,xb = (g.split_x,g.x1) if lower else (g.x0,g.split_x)
            z = g.lower_landing_z if lower else g.upper_landing_z
            ax.add_patch(Rectangle((xa,g.front_y),xb-xa,g.landing_end_y-g.front_y,fc=color,ec='black',lw=1.5))
            ax.text((xa+xb)/2,g.front_y+.25,
                    f'{6 if lower else 7}. výška\n+{(z-offset)*1000:.0f} mm',ha='center',va='center')
            top = [(xa,g.front_y,z),(xb,g.front_y,z),(xb,g.landing_end_y,z),(xa,g.landing_end_y,z)]
            ax3.add_collection3d(Poly3DCollection([top],facecolor=color,edgecolor='black',alpha=1.))
            # Illustrative 150 mm landing thickness, not a support design.
            for a,b in zip(top,top[1:]+top[:1]):
                ax3.add_collection3d(Poly3DCollection([[a,b,(b[0],b[1],z-.15),(a[0],a[1],z-.15)]],
                    facecolor=color,edgecolor='#555',linewidth=.5))
        ax.plot([g.split_x]*2,[g.front_y,g.landing_end_y],color='#b52d36',lw=3)
        ax.annotate(f'1 stupeň\n{g.rise*1000:.1f} mm',
                    xy=(g.split_x,(g.front_y+g.landing_end_y)/2),
                    xytext=(g.split_x+.10,g.landing_end_y-.20),
                    fontsize=8,color='#a02028',ha='left',va='center',
                    arrowprops=dict(arrowstyle='-',color='#a02028',lw=.8))
        ax3.add_collection3d(Poly3DCollection([[(g.split_x,g.front_y,g.lower_landing_z),
            (g.split_x,g.landing_end_y,g.lower_landing_z),
            (g.split_x,g.landing_end_y,g.upper_landing_z),
            (g.split_x,g.front_y,g.upper_landing_z)]],facecolor='#b52d36',edgecolor='black'))
        for lower,n in ((True,6),(False,g.upper_rises)):
            xc = g.right_x if lower else g.left_x
            for i in range(n-1):
                if lower:
                    ya = g.landing_end_y+(n-2-i)*g.going
                    z = g.floor_z+(i+1)*g.rise
                    label = str(i+1)
                else:
                    ya = g.landing_end_y+i*g.going
                    z = g.upper_landing_z+(i+1)*g.rise
                    label = str(8+i)
                xa,xb = xc-g.tread_width/2,xc+g.tread_width/2
                ax.add_patch(Rectangle((xa,ya),g.tread_width,g.going,facecolor='#f4ddaa',edgecolor='black',lw=.9))
                ax.text(xc,ya+g.going/2,label,ha='center',va='center',fontsize=9)
                top=[(xa,ya,z),(xb,ya,z),(xb,ya+g.going,z),(xa,ya+g.going,z)]
                ax3.add_collection3d(Poly3DCollection([top],facecolor='#f4ddaa',edgecolor='#333',linewidth=.6))
                for a,b in zip(top,top[1:]+top[:1]):
                    ax3.add_collection3d(Poly3DCollection([[a,b,(b[0],b[1],z-.06),(a[0],a[1],z-.06)]],
                        facecolor='#cfb27a',edgecolor='#555',linewidth=.4))
        yc = (g.front_y+g.landing_end_y)/2
        route=[(g.right_x,g.landing_end_y+5*g.going+.12),(g.right_x,yc),
               (g.left_x,yc),(g.left_x,g.landing_end_y+7*g.going+.12)]
        ax.plot(*np.array(route).T,color='#176eb2',lw=1.7)
        for a,b in zip(route,route[1:]):
            mid=(np.array(a)+b)/2
            ax.annotate('',mid+.06*(np.array(b)-a),mid-.06*(np.array(b)-a),
                        arrowprops=dict(arrowstyle='->',color='#176eb2',lw=1.5))
        ax.text(g.left_x,g.landing_end_y+7*g.going+.28,'15. výška → podlaha 1.NP',ha='center',fontsize=8)
        ax.text(g.right_x,g.landing_end_y+5*g.going+.25,'Podlaha S.05',ha='center',fontsize=8)
        dimension(ax,(g.x0,g.front_y-.18),(g.x1,g.front_y-.18),f'{(g.x1-g.x0)*1000:.0f} mm')
        dimension(ax,(g.x1+.16,g.front_y),(g.x1+.16,g.landing_end_y),
                  f'{(g.landing_end_y-g.front_y)*1000:.0f} mm',offset=(.12,0))
        for xc in (g.left_x,g.right_x):
            dimension(ax,(xc-g.tread_width/2,g.landing_end_y+.11),
                      (xc+g.tread_width/2,g.landing_end_y+.11),f'{g.tread_width*1000:.0f}')
        ax.set_aspect('equal');ax.set_xlim(g.x0-.30,g.x1+.53)
        ax.set_ylim(g.front_y-.35,g.landing_end_y+7*g.going+.50)
        ax.set_xlabel('X [m] – východ → západ');ax.set_ylabel('Y [m] – ulice → zahrada');ax.grid(alpha=.12)
        ax3.set(xlim=(g.x0-.1,g.x1+.1),ylim=(g.front_y-.1,g.landing_end_y+7*g.going+.15),
                zlim=(g.floor_z-.1,g.top_z+.1),xlabel='X [m]',ylabel='Y [m]',zlabel='Modelové Z [m]')
        ax3.set_box_aspect((g.x1-g.x0,3.,2.8));ax3.view_init(elev=27,azim=40)
        ax3.set_title('Prostorové schéma stupnic a podest\nNosné rámy a zábradlí zde nejsou navrženy',fontsize=12)
        fig.suptitle(f'Suterénní schodiště – experiment 6 + 1 + 8\n'
                     f'15 výšek × {g.rise*1000:.2f} mm; nášlap {g.going*1000:.0f} mm; '
                     'model a HEB beze změny',fontsize=17)
        fig.text(.5,.015,'Geometrický experiment, nikoli potvrzení přípustnosti stupně v mezipodestě. '
                 '980 mm je šířka stupnice před zohledněním madel a povrchů.',ha='center',fontsize=10)
        fig.savefig(svg_dir/f'{OUTPUT.name}-plan.svg');fig.savefig(OUTPUT.with_suffix('.png'),dpi=140)
        pdf.savefig(fig);plt.close(fig)

        fig,axes = plt.subplots(1,2,figsize=(16.54,11.69),layout='constrained')
        fig.get_layout_engine().set(rect=(0,.085,1,.915))
        for lower,ax in zip((True,False),axes):
            xc=g.right_x if lower else g.left_x
            stats=result['trial']['lower_flight' if lower else 'upper_flight']
            for name,line in section_segments(meshes,xc):
                if line[:,1].max()<g.floor_z-.1 or line[:,1].min()>2.2: continue
                heb='HEB180' in name
                ax.plot(line[:,0],line[:,1],color='#a73387' if heb else '#888',lw=1.2 if heb else .6,alpha=.8)
            n=6 if lower else g.upper_rises
            bottom=g.floor_z if lower else g.upper_landing_z
            for i in range(n-1):
                ya=g.landing_end_y+(n-2-i)*g.going if lower else g.landing_end_y+i*g.going
                z=bottom+(i+1)*g.rise
                ax.add_patch(Rectangle((ya,z-.06),g.going,.06,facecolor='#f4ddaa',edgecolor='black',lw=1.1))
            landing_z=g.lower_landing_z if lower else g.upper_landing_z
            ax.add_patch(Rectangle((g.front_y,landing_z-.15),g.landing_end_y-g.front_y,.15,
                                  facecolor='#d4e5cf',edgecolor='black',lw=1.1))
            points,centre,basis=flight_samples(g,lower=lower)
            cp=points[centre]
            ax.plot(cp[:,1],cp[:,2],color='#e09516',ls='--',lw=1.,label='Výstupní čára')
            for key,color,label in [('vertical','#176eb2','Svisle'),('perpendicular','#b32658','Kolmo k výstupní čáře')]:
                record=stats['centreline'][key]
                p=np.array(record['point_m']);direction=np.array((0,0,1.)) if key=='vertical' else basis[2]
                q=p+direction*record['distance_mm']/1000
                ax.annotate('',q[[1,2]],p[[1,2]],arrowprops=dict(arrowstyle='<->',color=color,lw=1.7))
                mid=(p+q)/2
                ax.text(mid[1]+.06,mid[2],f'{record["distance_mm"]:.0f} mm',color=color,fontsize=11,
                        bbox=dict(fc='white',ec='none',alpha=.9))
            ax.set(xlim=(g.front_y-.15,g.landing_end_y+7*g.going+.65),ylim=(g.floor_z-.2,2.1),
                   xlabel='Y [m] – ulice → zahrada',ylabel='Modelové Z [m]')
            ax.set_aspect('equal');ax.grid(alpha=.15)
            heading='Dolní přímé rameno – 6 výšek' if lower else 'Horní přímé rameno – 8 výšek, původní poloha'
            whole=stats['sampled_tread_width']
            ax.set_title(heading+'\n'+f'Min. přes vzorkovanou šířku: svisle {whole["vertical"]["distance_mm"]:.0f} mm; '
                         f'kolmo {whole["perpendicular"]["distance_mm"]:.0f} mm',fontsize=12)
        fig.suptitle('Kontrola podchodné a průchodné výšky proti stávající konstrukci\n'
                     'Šedá: skutečné řezy konstrukcí z IFC · purpurová: HEB a jejich ochrana',fontsize=16)
        lines=[]
        for key,label in [('lower_flight','Dolní rameno'),('upper_flight','Horní rameno')]:
            now=result['trial'][key]['sampled_tread_width'];old=result['straight_7_8_reference'][key]['sampled_tread_width']
            lines.append(f'{label}: svisle {old["vertical"]["distance_mm"]:.0f} → {now["vertical"]["distance_mm"]:.0f} mm; '
                         f'kolmo {old["perpendicular"]["distance_mm"]:.0f} → {now["perpendicular"]["distance_mm"]:.0f} mm (7+8 → 6+1+8).')
        fig.text(.5,.025,'\n'.join(lines)+'\nKóty v řezech jsou na osách ramen; minima přes šířku jsou v titulcích. '
                 'Bez normového závěru, kontroly spojů, madel a podpěr.',ha='center',fontsize=10)
        fig.savefig(svg_dir/f'{OUTPUT.name}-sections.svg')
        fig.savefig(OUTPUT.parent/f'{OUTPUT.name}-sections.png',dpi=140)
        pdf.savefig(fig);plt.close(fig)


def write_notes(g,result):
    rows=[]
    for key,label in [('lower_flight','Dolní přímé rameno'),('upper_flight','Horní přímé rameno')]:
        old=result['straight_7_8_reference'][key]['sampled_tread_width']
        new=result['trial'][key]['sampled_tread_width']
        rows.append(f'| {label} | {old["vertical"]["distance_mm"]:.0f} → {new["vertical"]["distance_mm"]:.0f} | '
                    f'{old["perpendicular"]["distance_mm"]:.0f} → {new["perpendicular"]["distance_mm"]:.0f} |')
    text=['# Suterénní schodiště – experiment 6 + 1 + 8','',
          '**12. 12. 2026. Geometrická studie, nezapracována do domu.**','',
          '[PDF – půdorys, prostorové schéma a dva řezy](build/house2/basement_split_landing_experiment.pdf).','',
          f'Zachováno 15 výšek po {g.rise*1000:.3f} mm a celkový rozdíl podlah {(g.top_z-g.floor_z)*1000:.0f} mm. '
          f'Dolní přímé rameno má 6 výšek a 5 nášlapů, mezi dvěma vodorovnými plochami podesty je jeden stupeň, '
          f'horní přímé rameno má 8 výšek a 7 nášlapů. Nášlap {g.going*1000:.0f} mm.', '',
          f'Stupnice jsou {g.tread_width*1000:.0f} mm široké, mezera mezi rameny zůstává 240 mm. '
          f'Dvě poloviny podesty mají každá {(g.x1-g.x0)*500:.0f} × {(g.landing_end_y-g.front_y)*1000:.0f} mm. '
          'Jde o geometrické rozměry před odečtením madel a povrchů.', '',
          f'Pravá dolní plocha: +{(g.lower_landing_z-g.floor_z)*1000:.0f} mm nad podlahou S.05. '
          f'Levá horní plocha: +{(g.upper_landing_z-g.floor_z)*1000:.0f} mm. '
          'Horní rameno zůstává v původní poloze; všechny HEB nad schody i jejich obklady se nemění.', '',
          '## Kontrola výšek', '',
          'Pro srovnání je virtuálně obnoveno také původní přímé řešení 7+8. '
          'Níže jsou minima nad průběžnou spojnicí hran stupňů přes vzorkovanou šířku, '
          'nikoli jen svislá výška nad jednotlivými stupnicemi. Nejde o celkové normové posouzení.', '',
          '| Část | Svisle [mm], 7+8 → 6+1+8 | Kolmo k výstupní čáře [mm], 7+8 → 6+1+8 |',
          '|---|---:|---:|',*rows,'',
          f'Svisle nad pravou dolní plochou podesty: {result["landing_clearance"]["lower"]["distance_mm"]:.0f} mm; '
          f'nad levou horní plochou: {result["landing_clearance"]["upper"]["distance_mm"]:.0f} mm.', '',
          'Rozhodující pro kolmou výšku dolního ramene je HEB na hraně otvoru stropu S.05; '
          'pro horní rameno zahradní HEB pod přízemní mezipodestou včetně požárního obkladu.', '',
          '## Rozsah a omezení', '',
          '- Prostor se zjišťuje z aktuálního IFC, bez regenerace modelu a výkresů.',
          '- Stará suterénní ramena, podesta a její původní podpěra jsou pro tuto náhradu virtuálně vynechány. '
          'Nové nosné rámy a podpěry podesty je třeba navrhnout; obrázek je neřeší.',
          '- Přízemní schodiště, HEB, betonové výplně a požární obklady zůstávají překážkami v testu.',
          '- Ramena: 601 podélných stanic a 35 příčných stanic, 20 mm od krajů. Podesty: síť 45 × 45 bodů.',
          '- Test neověřuje přípustnost jednoho stupně mezi mezipodestami, průchod mezi madly, '
          'výrobní tolerance, dveře, nové spoje ani požární odolnost.',
          '- Údaje z JSON uvádějí místa a názvy rozhodujících překážek; při změně domu studii obnovit.', '',
          '```bash',
          'MPLCONFIGDIR=/tmp/stair-split-matplotlib OPENBLAS_NUM_THREADS=1 .venv-pdf/bin/python basement_split_landing_experiment.py',
          '.venv-pdf/bin/python -m unittest test_basement_split_landing_experiment test_stair_headroom',
          '```','']
    (ROOT/'basement_split_landing_experiment.md').write_text('\n'.join(text))


def main():
    path=ROOT/'house2.ifc'
    before=hashlib.sha256(path.read_bytes()).hexdigest()
    model=ifcopenshell.open(str(path));settings=ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS,True)
    g=load_geometry(model,settings)
    meshes=obstruction_meshes(model,settings,g)
    print('Geometry:',json.dumps(asdict(g)), 'obstructions',len(meshes),flush=True)
    reference={key:check_flight(g,meshes,lower=lower,lower_rises=7)
               for key,lower in [('lower_flight',True),('upper_flight',False)]}
    trial={key:check_flight(g,meshes,lower=lower)
           for key,lower in [('lower_flight',True),('upper_flight',False)]}
    result=dict(status='geometry experiment only; not applied to the model',geometry=asdict(g),
        rises=[6,1,8],height_sum_m=15*g.rise,
        lower_landing_drop_mm=g.rise*1000,
        straight_7_8_reference=reference,trial=trial,
        landing_clearance={key:check_landing(g,meshes,lower=lower)
                           for key,lower in [('lower',True),('upper',False)]},
        model_sha256=before,source_sha256=hashlib.sha256((ROOT/'house2.py').read_bytes()).hexdigest(),
        scope=['Current IFC structural bodies; original basement stairs, landing and retained-landing support omitted virtually.',
               'Continuous nosing lines; 601 stations and 35 across-width samples, 20 mm inside tread edges.',
               'Existing ground-floor stairs, HEBs, concrete infill and fireboard stay in place.',
               'No classification of split landing, clear width between handrails, supports or joints.'])
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    OUTPUT.with_suffix('.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    drawing(g,meshes,result)
    write_notes(g,result)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==before
    for key in ('lower_flight','upper_flight'):
        print(key,json.dumps(trial[key]['sampled_tread_width'],ensure_ascii=False),flush=True)
    print('Landings:',json.dumps(result['landing_clearance'],ensure_ascii=False))
    print('PDF:',OUTPUT.with_suffix('.pdf'))


if __name__=='__main__': main()
