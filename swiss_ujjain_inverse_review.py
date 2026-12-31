"""Post-validation reverse constraints for the remaining 17 cases.

The latitude-only interval is an instantaneous exact-alignment diagnostic,
not a new longitude, fitted node, or predictive input. No reference calls.
"""
import argparse, json, math as m
from pathlib import Path
from collections import Counter
import canon as c
from aryabhatiya import arc
from gola import root
from diagnostics import investigation
from swiss_full_scale import seal
from swiss_ujjain_audit import exact_cone, RE, RS, RM
from swiss_eclipse_trace import label

def bands(s,mo,solar):
    I=c.INCL[1];grid=[I*i/256 for i in range(257)]
    def g(b):
        r=exact_cone(s,mo,0 if solar else 180,b,solar)['gaps']
        if not solar:r.pop('penumbra')
        return r
    vals=[g(b) for b in grid];roots=[0.,I]
    for n in vals[0]:
        for a,b,x,y in zip(grid,grid[1:],vals,vals[1:]):
            if x[n]*y[n]<0:roots.append(root(lambda t:g(t)[n],a,b))
            elif x[n]==0:roots.append(a)
    roots=sorted(set(roots));out=[]
    for a,b in zip(roots,roots[1:]):
        if b-a<1e-9:continue
        q=label(g((a+b)/2),solar)
        if out and out[-1]['type']==q:
            out[-1]['max_beta']=b
        else:out.append(dict(type=q,min_beta=a,max_beta=b))
    return out

def node_axis(b):
    return arc(c.R*min(1,max(0,b/c.INCL[1])))
def distance_to_interval(b,a,z):
    return a-b if b<a else z-b if b>z else 0.
def review(d,log):
    impossible=[];possible=[];cases=[]
    for r in d['cases']:
        q=r['common_clock'];z=q['source'];v=q['reference'];solar=r['phase']=='new'
        b=abs(z['direct_beta']);refb=abs(v['beta'])
        limits=bands(z['s'],z['mo'],solar)
        possible_bands=[a for a in limits if a['type']==r['expected_global']]
        best=min((distance_to_interval(b,a['min_beta'],a['max_beta']) for a in possible_bands),key=abs,default=None)
        dx=None if best is None else node_axis(b+best)-node_axis(b)
        if best is None:impossible.append(r['k'])
        else:possible.append(r['k'])
        W=RE-(RS-RE)*z['mo']/z['s']
        # Exact conjunction axial apex distance, for interpreting which
        # central class can physically intersect at frozen distances.
        axial=RM*(z['s']-z['mo'])/(RS-RM)-z['mo'] if solar else None
        row=dict(k=r['k'],date=r['reference_ut'][:10],expected=r['expected_global'],bands=limits,
            source_abs_beta=b,reference_abs_beta=refb,minimum_beta_shift_deg=best,
            minimum_node_axis_shift_deg=dx,source_moon_earth_radii=z['mo']/RE,
            source_sun_earth_radii=z['s']/RE,
            swiss_moon_earth_radii=v['mo'],swiss_sun_earth_radii=v['s'],
            native_lunar_shadow_radius_yojana=W if not solar else None,
            native_solar_apex_from_earth_centre_yojana=axial)
        cases.append(row);log('latitude_only_feasibility',**row)
    d['inverse_constraints']=dict(cases=cases,impossible_ids=impossible,possible_ids=possible,
        definition='At exact alignment, frozen karṇa from common-clock source state; sweep only unsigned beta in 0..4.5 degrees, inverse direct jyā; not an evolving predicted eclipse or permissible offset')
    log('inverse_summary',possible=possible,impossible=impossible)
    return d
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('file');a=p.parse_args()
    f=Path(a.file);d=json.loads(f.read_text())
    with investigation('swiss_ujjain_inverse_constraints',question='Latitude-only contact feasibility at fixed source karna',source_verses=['I.6–8','IV.3','IV.39–42','IV.48'],units='degrees, yojanas, dimensionless Earth radii') as log:
        d=review(d,log)
        f.write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
