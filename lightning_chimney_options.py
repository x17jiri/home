"""Preliminary chimney options; length-proportional resistor screen, not LPS certification.

No house/model imports or drawing changes. Read the last generated LPS geometry.
Conductor impedance is approximated by length, all foundation terminals share
one ideal reference, and mutual inductance/transient propagation are omitted.
The resulting current fractions are sensitivity estimates, not verified IEC
partition coefficients. Geometry uses the existing conservative R45 envelope.
"""
import json
import hashlib
import math
from pathlib import Path
from project_documents import WORK_DIR

import numpy as np


def solve(edges, source):
    nodes = sorted({n for a, b, _ in edges for n in (a, b)} - {'earth'})
    indices = {n: i for i, n in enumerate(nodes)}
    matrix = np.zeros((len(nodes), len(nodes)))
    for a, b, length in edges:
        assert length > 0
        for u, v in ((a, b), (b, a)):
            if u == 'earth':
                continue
            matrix[indices[u], indices[u]] += 1 / length
            if v != 'earth':
                matrix[indices[u], indices[v]] -= 1 / length
    injection = np.zeros(len(nodes)); injection[indices[source]] = 1.
    values = np.linalg.solve(matrix, injection)
    potential = {'earth': 0., **dict(zip(nodes, values))}
    currents = [(a, b, (potential[a]-potential[b])/length, length) for a,b,length in edges]
    ground_total = sum(current if b == 'earth' else -current if a == 'earth' else 0.
                       for a,b,current,_ in currents)
    assert abs(ground_total-1) < 1e-12
    assert max(abs(matrix@values-injection)) < 1e-12
    assert abs(sum(current**2*length for _,_,current,length in currents)-potential[source]) < 1e-10
    return potential, currents


def screen(g, gap, direct):
    x0,y0,x1,y1 = g['roof_bounds']
    ridge = g['width']/2
    cx,cy = g['chimney_center']; w,d = g['chimney_size']
    tx = cx-w/2-gap
    low, high = cy-d/2-gap, cy+d/2+gap
    roof = lambda x: g['ridge_z']-g['slope']*abs(x-ridge)
    points = {'C0':(x0,y0), 'C1':(x1,y0), 'C2':(x1,y1), 'C3':(x0,y1),
              'RF':(ridge,y0), 'RB':(ridge,y1), 'P1':(ridge,low),
              'P2':(tx,low), 'T':(tx,cy), 'P3':(tx,high), 'P4':(ridge,high),
              'E':(x0,cy)}
    edges = []
    def roof_edge(a,b):
        p,q=points[a],points[b]
        length=math.dist((*p,roof(p[0])),(*q,roof(q[0])))
        edges.append((a,b,length))
    for a,b in [('C0','RF'),('RF','C1'),('C3','RB'),('RB','C2'),('C1','C2'),
                ('RF','P1'),('P1','P2'),('P2','T'),('T','P3'),('P3','P4'),('P4','RB')]:
        roof_edge(a,b)
    if direct:
        roof_edge('C0','E'); roof_edge('E','C3'); roof_edge('T','E')
    else:
        roof_edge('C0','C3')
    for i in range(4):
        p=points[f'C{i}']; test=g['test_points'][i]; earth=g['earth_corners'][i]
        length=roof(p[0])-g['earth_z']+math.dist(p,test)+math.dist(test,earth)
        edges.append((f'C{i}','earth',length))
    if direct:
        # Match existing side offsets, with a new foundation exit at chimney y.
        side_x=g['test_points'][0][0]; earth_x=g['earth_corners'][0][0]
        direct_drop=roof(x0)-g['earth_z']+abs(x0-side_x)+abs(side_x-earth_x)
        edges.append(('E','earth',direct_drop))
    voltage,currents=solve(edges,'T')
    stem=g['chimney_top_z']-roof(tx)
    result={'casing_to_rod_gap_m':gap,'direct_side_downconductor':direct,
        'common_rod_length_below_crown_m':stem,
        'roof_network_equivalent_length_m':float(voltage['T']),
        'indicative_air_s_at_crown_m':.04*(stem+float(voltage['T'])),
        'indicative_air_s_at_roof_join_m':.04*float(voltage['T']),
        'earth_current_fractions':{a:float(i) for a,b,i,_ in currents if b=='earth'},
        'outgoing_current_fractions_at_rod_roof_join':{
            b if a=='T' else a:float(i if a=='T' else -i)
            for a,b,i,_ in currents if a=='T' or b=='T'},
        'network_edges_m':[dict(start=a,end=b,length=length) for a,b,length in edges]}
    R=45.; h=g['chimney_top_z']-g['earth_z']; reach0=math.sqrt(2*R*h-h*h)
    heights=[]
    for cap in (0.,.1):
        reach=math.hypot(w+gap+cap,d/2+cap)
        H=R-math.sqrt(R*R-(reach0+reach)**2)
        heights.append({'assumed_cap_overhang_each_side_m':cap,
            'required_horizontal_reach_m':reach,
            'minimum_tip_rise_above_crown_m':H-h,
            'minimum_rod_length_from_local_roof_m':stem+H-h})
    result['local_rolling_sphere_geometry']=heights
    if direct:
        direct_roof=next(length for a,b,length in edges if (a,b)==('T','E'))
        full=stem+direct_roof+direct_drop
        result['direct_route_from_crown_to_lowest_earth_m']=full
        result['standalone_direct_route_full_current_air_s_m']=.04*full
    return result


if __name__ == '__main__':
    # Independent elementary parallel-path check, followed by conservation in
    # every actual network solve. Length units represent impedance ratios.
    p,_=solve([('A','earth',10.),('A','earth',10.)],'A')
    assert abs(p['A']-5.)<1e-12
    path=WORK_DIR/'cache/hromosvod_geometry.json'
    geometry=json.loads(path.read_text())
    results=[]
    for gap in (.4,.5,.69,1.03):
        before=screen(geometry,gap,False);after=screen(geometry,gap,True)
        assert after['roof_network_equivalent_length_m']<before['roof_network_equivalent_length_m']
        results.extend([before,after])
    report={'date':'2026-12-04','scope':'Preliminary option comparison only. No official drawing or house model changes.',
        'method':'Length-proportional resistive network, 1A injected at rod/roof junction; ideal common earth. Add full-current rod segment to crown, multiply by project ki=.04, km_air=1.',
        'limitations':'Not a validated IEC 62305 separation-distance implementation. No mutual inductance, transient propagation, electrode impedance differences, strike propagation model, actual chimney steel/bonding topology, mixed-material spark path, bracket design or wind-load check. Current fractions are illustrative sensitivity estimates.',
        'coverage_method':'Same project R45 rolling-sphere section with lowest foundation reference plane. Chimney crown only; cap overhang0/100mm sensitivities, with no added cap height.',
        'geometry_source':str(path),
        'geometry_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'geometry_snapshot':geometry,
        'sources':['https://blitzplaner.dehn.de/en-EN/calculation-separation-distance-using-nodal-analysis',
                   'https://www.dehn-international.com/cs-CZ/store/f/295531/distan-n-dr-ky-dehniso-7f114bc6'],
        'cases':results}
    target=Path('cache/lightning_chimney_options_20261204.json')
    target.write_text(json.dumps(report,indent=2)+'\n')
    for r in results:
        print(f"gap {r['casing_to_rod_gap_m']:.2f}m, extra down {r['direct_side_downconductor']}: "
              f"indicative air s={r['indicative_air_s_at_crown_m']:.3f}m, roof branches="
              f"{r['outgoing_current_fractions_at_rod_roof_join']}, earth fractions={r['earth_current_fractions']}")
    print(target)
