"""HEB100 through HEB180 alternatives, same long roof-post girder. Internal only.

Does not alter house geometry or the published report.
Section data: Stahlwerk Thueringen SWT-HE-Details.pdf, HE B tables.
"""
from pathlib import Path
import hashlib
import json
import math
from roof_heb_check import ROOT,OUT,sha,checked_roof,beam_effects
from steel_profiles import heb_section,HEB_DESIGN_PROPERTIES

PROPERTIES=HEB_DESIGN_PROPERTIES


def patch(nominal,ss,end=False):
    section=heb_section(nominal)
    E,fy=210000.,235.
    tw,tf,bf=[v*1000 for v in [section.web,section.flange,section.width]]
    hw=(section.height-2*section.flange)*1000
    kF=2.;m1=bf/tw;Fcr=.9*kF*E*tw**3/hw
    le=min(kF*E*tw**2/(2*fy*hw),ss)
    def effective(m2):
        return (min(2*tf*(1+math.sqrt(m1+m2)),le+tf*math.sqrt(m1/2+(le/tf)**2+m2),
                    le+tf*math.sqrt(m1+m2)) if end else ss+2*tf*(1+math.sqrt(m1+m2)))
    ly=effective(0.);lam=math.sqrt(ly*tw*fy/Fcr)
    if lam>.5:ly=effective(.02*(hw/tf)**2);lam=math.sqrt(ly*tw*fy/Fcr)
    chi=min(1.,.5/lam)
    return dict(FRd_kN=chi*ly*tw*fy/1000,chi=chi,lambda_F=lam)


def alternative(base,nominal):
    p=PROPERTIES[nominal];s=heb_section(nominal)
    L,a=base['span_m'],base['post_a_m']
    # Keep the SAME 280mm floor strip, even for the narrower alternatives.
    steel=p['mass']*9.81/1000
    concrete=(s.height*s.width-p['A_cm2']*1e-4)*25
    g=(steel+concrete+base['floor_strip_m']*base['floor_G_kN_m2'])*base['total_length_m']/L
    q=base['q_kN_m'];Pu=base['P_ULS']['F_vertical_kN'];Ps=base['P_SLS']['F_kN']
    args=dict(I=p['Iy_cm4']*1e-8,Av=p['Av_cm2']*1e-4)
    u=beam_effects(L,a,Pu,1.35*g+1.5*q,**args)
    sls=beam_effects(L,a,Ps,g+q,**args)
    MRd=p['Wel_cm3']*1e-6*235000;VRd=p['Av_cm2']*1e-4*235000/math.sqrt(3)
    E=210e6;G=E/2.6;Iz=p['Iz_cm4']*1e-8;It=p['It_cm4']*1e-8;Iw=p['Iw_1e9mm6']*1e-9
    zg=s.height/2;C2=2.
    Mcr=math.pi**2*E*Iz/L**2*(math.sqrt(Iw/Iz+L**2*G*It/(math.pi**2*E*Iz)+(C2*zg)**2)-C2*zg)
    lam=math.sqrt(MRd/Mcr);phi=.5*(1+.34*(lam-.2)+lam*lam)
    chi=min(1.,1/(phi+math.sqrt(phi*phi-lam*lam)))
    bearing=patch(nominal,100,True);internal=patch(nominal,160)
    ratios=dict(bending=u['M_kNm']/MRd,LTB=u['M_kNm']/(chi*MRd),shear=u['V_kN']/VRd,
        patch_support=u['V_kN']/bearing['FRd_kN'],patch_post=Pu/internal['FRd_kN'],
        immediate=sls['deflection_mm']/base['L300_mm'],final=sls['deflection_mm']/base['L250_mm'])
    interaction=max(ratios['patch_support'],ratios['patch_post'])+.8*ratios['bending']
    if u['V_kN']>.5*VRd:raise ValueError('Need shear/bending interaction')
    return dict(section=f'HEB{nominal}',properties=p,g_kN_m=g,ULS=u,SLS=sls,MRd_kNm=MRd,
        VRd_kN=VRd,Mcr_kNm=Mcr,MbRd_kNm=chi*MRd,chi_LT=chi,
        support_patch=bearing,post_patch=internal,utilisations=ratios,
        patch_bending_interaction=interaction,support_pressure_MPa=u['V_kN']/(s.width*base['bearing_m'])/1000,
        steel_mass_kg=p['mass']*base['total_length_m'],
        passes=max(ratios.values())<=1 and interaction<=1.4)


def main():
    checked_roof();cache=json.loads(OUT.read_text())
    for path,digest in cache['source_hashes'].items():
        if sha(ROOT/path)!=digest:raise ValueError('Stale HEB cache: '+path)
    if sha(OUT.parent/'results.json')!=cache['roof_cache_sha256']:raise ValueError('Changed roof reactions')
    base=cache['heb'];sizes=[180,160,140,120,100];cases={str(n):alternative(base,n) for n in sizes}
    # Regression: reproduce the profile currently selected in the report.
    r=cases[base['section'].removeprefix('HEB')]
    for key in ['g_kN_m','MRd_kNm','VRd_kN','support_pressure_MPa']:
        assert math.isclose(r[key],base[key],rel_tol=1e-10),key
    assert math.isclose(r['SLS']['deflection_mm'],base['SLS']['deflection_mm'],rel_tol=1e-10)
    assert math.isclose(r['MbRd_kNm'],base['LTB']['MbRd_kNm'],rel_tol=1e-10)
    for name in ['support','post']:
        old=base['end_patch' if name=='support' else 'internal_patch']['FRd_kN']
        assert math.isclose(r[name+'_patch']['FRd_kN'],old,rel_tol=1e-10)
    result=dict(source_hashes={p:sha(ROOT/p) for p in ['house2.py','roof_heb160_check.py','roof_heb_check.py','steel_profiles.py']},
        base_cache_sha256=sha(OUT),cases=cases)
    path=OUT.parent/'heb160_comparison.json';path.write_text(json.dumps(result,indent=2)+'\n')
    rows=['# Delší HEB pod sloupkem – srovnání HEB100 až HEB180','',
        f"Interní srovnání, 14. 12. 2026. V modelu a oficiální zprávě je zvoleno {base['section']}.",
        '',f"Rozpětí {base['span_m']:.3f} m, poloha sloupku a={base['post_a_m']:.3f} m, uložení 100 mm.",
        f"Reakce sloupku MSÚ {base['P_ULS']['F_vertical_kN']:.3f} kN, MSP {base['P_SLS']['F_kN']:.3f} kN.",
        'S235; stejný konzervativní stropní pás 280 mm a stejné podmínky klopení jako ve zprávě.',
        '', '| Kontrola | '+' | '.join('HEB'+str(n) for n in sizes)+' |',
        '|---|'+'---:|'*len(sizes)]
    for key,label in [('bending','Ohyb'),('LTB','Klopení'),('shear','Smyk'),('patch_support','Místní tlak – podpora'),('patch_post','Místní tlak – sloupek')]:
        rows.append('| '+label+' | '+' | '.join(f"{cases[str(n)]['utilisations'][key]*100:.1f} %" for n in sizes)+' |')
    for key,label in [('deflection_mm','Okamžitý i konečný průhyb [mm]')]:
        rows.append('| '+label+' | '+' | '.join(f"{cases[str(n)]['SLS'][key]:.3f}" for n in sizes)+' |')
    rows.append('| Výsledek uvedených kontrol | '+' | '.join('Vyhovuje' if cases[str(n)]['passes'] else '**NEVYHOVUJE**' for n in sizes)+' |')
    rows.extend(['',f"Limity L/300={base['L300_mm']:.3f} mm, L/250={base['L250_mm']:.3f} mm.",
        f"Průměrný tlak pod HEB160 do zdiva {cases['160']['support_pressure_MPa']:.3f} MPa; zdivo a roznášecí bloky zůstávají samostatným neuzavřeným posouzením.",
        'Sloupek 160×160 mm se rozměrově vejde na 160mm pásnici; jeho celoplošné uložení vyžaduje přesné vystředění nebo širší roznášecí plech.',
        'Při zachování osové výšky HEB je jeho horní pásnice o 10 mm níže; výšku pevné podložky sloupku je třeba přizpůsobit. Požární detail se samostatně koordinuje.',
        f"HEB140: tlak do zdiva {cases['140']['support_pressure_MPa']:.3f} MPa. Pásnice 140 mm je užší než sloupek 160 mm; pro plné podepření paty použít roznášecí ocelovou podložku. Při ponechané ose nosníku je horní pásnice o 20 mm níže než u HEB180.",
        'HEB120 nevyhovuje klopení (126,7 %) a okamžitému průhybu L/300 (12,46 > 11,93 mm); konečný limit L/250 (14,32 mm) ještě splňuje. HEB100 nevyhovuje klopení, samotné pružné ohybové únosnosti ani oběma průhybovým limitům. Únosnost místního styku a smyk nejsou rozhodující.',
        '', 'Výsledky níže se vztahují na únosnost nosníku při běžné teplotě a stejných podporových podmínkách; zdivo a skutečné provedení paty nejsou uzavřeny. Žádný rozměr v modelu nebyl změněn.',
        '', '[Průřezové tabulky výrobce](https://www.stahlwerk-thueringen.de/wp-content/uploads/2025/06/SWT-HE-Details.pdf)',
        '[EN 1994-1-2, čl. 4.2.2(10), tab. 4.3 – R30 s betonem mezi pásnicemi](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1994.1.2.2005.pdf)'])
    (ROOT/'roof_heb160_check.md').write_text('\n'.join(rows)+'\n')
    for n,r in cases.items():
        print(n,json.dumps({k:r[k] for k in ['utilisations','SLS','support_pressure_MPa','steel_mass_kg','passes']}))
    print(base['section']+' reference regression: PASS')


if __name__=='__main__':main()
