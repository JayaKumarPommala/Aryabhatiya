"""Reference-only decomposition of the lunar latitude residual.
Use the exact same Sun-centred frame as relative_reference. No reference
value feeds a native prediction or changes frozen inclination or pāta.
"""
import argparse,json,math as m,itertools
from collections import defaultdict,Counter
from statistics import mean
from functools import lru_cache
from pathlib import Path
import canon as c
from aryabhatiya import delta,calendar_jd
from diagnostics import investigation
from swiss_full_scale import Swiss,Clock,H,BASE,seal,frozen,hash_file,jdut
from swiss_eclipse_trace import phase_root,extrema
from swiss_ujjain_audit import state,global_geometry,relative_reference,exact_cone,SITE
from lunar_observer_audit import unit,cross,dot,clamp
from kali_drift_forecast import error_metrics
from swiss_karna_apex_audit import OLD,TRACE,PRIOR
LAST=BASE/"validation/swiss_karna_apex.json"

def plane_beta(lon,node,i):
    return m.degrees(m.atan(m.tan(m.radians(i))*m.sin(m.radians(delta(lon-node)))))

def reference_plane(sw,j):
    S=sw.calc(j,0);M=sw.calc(j,1);E=sw.calc(j,14,True)
    emb=[a+b/(1+81.30056907419062) for a,b in zip(E,M)]
    pole=unit(cross(emb[:3],emb[3:]));xx=unit(S[:3]);yy=unit(cross(pole,xx));zz=cross(xx,yy)
    lunar_pole=unit(cross(M[:3],M[3:]));n=unit(cross(zz,lunar_pole))
    lon=m.degrees(m.atan2(dot(M[:3],yy),dot(M[:3],xx)))
    node=m.degrees(m.atan2(dot(n,yy),dot(n,xx)))
    inc=m.degrees(m.acos(clamp(dot(zz,lunar_pole))))
    b=m.degrees(m.asin(clamp(dot(unit(M[:3]),zz))))
    return dict(lon=lon,node=node,inclination=inc,beta=b,closure=plane_beta(lon,node,inc)-b)

def native_plane(z):
    return dict(lon=delta(z['moon']-z['sun']),node=delta(z['tr']['MoonNode']-z['sun']),inclination=c.INCL[1],beta=z['beta'])

def factorial(n,r):
    return {str(k):plane_beta(r['lon'] if k&1 else n['lon'],r['node'] if k&2 else n['node'],
                             r['inclination'] if k&4 else n['inclination']) for k in range(8)}

def shapley(v):
    # Order-independent average marginal contributions, exact sum of all
    # three effects for the chosen finite substitutions, not causal proof.
    out={str(b):0. for b in (1,2,4)}
    for p in itertools.permutations((1,2,4)):
        k=0
        for b in p:
            out[str(b)]+=(v[str(k|b)]-v[str(k)])/6;k|=b
    return out

def run(sw,log):
    d=json.loads(OLD.read_text());t=json.loads(TRACE.read_text());h=frozen()
    assert h==d['frozen'] and sw.files==d['ephe']['files']
    hashes={p.name:hash_file(p) for p in (OLD,TRACE,PRIOR,LAST)}
    cl=Clock(t['epoch']['mean_seed'],d['rotation'],dict(d['models'],**t['mean_models']))
    ks=sorted(r['k'] for r in d['phase_rows']);native=[]
    for k in ks:
        j=phase_root(cl,c.EPOCH_UT+k*H,0 if k%2==0 else 180)
        z=state(cl,j);native.append((k,j,z));log('native_phase',k=k,source=z,plane=native_plane(z))
    log('predictions_sealed',sha256=seal(native),n=len(native),reference_used=False)
    labels={r['k']:r for r in json.loads(PRIOR.read_text())['phase_results']}
    rows=[];cases=[];metrics=defaultdict(list)
    for k,j,z in native:
        r=labels[k];ref_j=calendar_jd(r['reference_ut']);n=native_plane(state(cl,ref_j));ref=reference_plane(sw,ref_j)
        v=factorial(n,ref);s=shapley(v)
        assert abs(v['7']-ref['beta'])<1e-10 and abs(sum(s.values())-(v['7']-v['0']))<1e-10
        row=dict(k=k,reference_ut=r['reference_ut'],phase=r['phase'],rtu=r['rtu'],ayana=r['ayana'],
            expected_global=r['expected_global'],mean_global=r['previous_mean'],native=n,reference=ref,
            masks=v,contributions_deg=s,native_plane_approximation_deg=v['0']-n['beta'])
        for group in ('all',r['phase'],r['rtu'],r['ayana']):
            for key,value in [('actual_beta_error',n['beta']-ref['beta']),('plane_approximation',v['0']-n['beta']),
                ('phase',s['1']),('node',s['2']),('inclination',s['4'])]:
                metrics[group+'_'+key].append(value)
        if r['previous_mean']!=r['expected_global']:
            solar=k%2==0;st=lru_cache(None)(lambda x:state(cl,x));rf=lru_cache(None)(lambda x:reference_plane(sw,x))
            result={}
            # All eight masks are latitude-only counterfactuals. The changing
            # native relative longitude, ray lengths and physical radii are retained.
            for mask in range(8):
                def f(x):
                    a=st(x);b=native_plane(a);v=factorial(b,rf(x))[str(mask)]
                    return global_geometry(dict(a,beta=v),solar,'mean')
                gf=lru_cache(None)(f)
                w=extrema(gf,j,solar,lambda x:dict(source=st(x),reference=rf(x),geometry=gf(x)))
                result[str(mask)]=w['type']
                log('reference_only_mask',k=k,mask=mask,result=w)
            row['latitude_only_class_masks']=result;cases.append(row)
        rows.append(row);log('latitude_decomposition',**row)
    cts=Counter();lookup={r['k']:r for r in rows}
    for r in rows:
        for n in (6,12,24):
            b=lookup.get(r['k']+2*n)
            if b:
                o=r['ayana']!=b['ayana'];cts[n,o]+=1
                log('season_transfer',lunations=n,opposite_ayana=o,first=r,second=b)
    inc=[r['reference']['inclination'] for r in rows]
    outside=[r for r in rows if abs(r['reference']['beta'])>c.INCL[1]]
    summary=dict(n=len(rows),cases=len(cases),reference_inclination_range_deg=[min(inc),max(inc)],
        reference_inclination_mean_deg=mean(inc),reference_beta_outside_source_bound=len(outside),
        outside_by_phase=dict(Counter(r['phase'] for r in outside)),outside_by_rtu=dict(Counter(r['rtu'] for r in outside)),
        max_reference_abs_beta=max(abs(r['reference']['beta']) for r in rows),
        case_contribution_mae_deg={k:mean(abs(r['contributions_deg'][k]) for r in cases) for k in ('1','2','4')},frozen_artifacts=hashes,forecast_sha256=seal([d['future_daily'],d['future_phases']]),
        metrics={k:error_metrics(v) for k,v in metrics.items()},max_reference_plane_closure=max(abs(r['reference']['closure']) for r in rows),
        case_matches={str(i):sum(r['latitude_only_class_masks'][str(i)]==r['expected_global'] for r in cases) for i in range(8)},
        season_pairs=[dict(lunations=n,opposite_ayana=o,count=k) for (n,o),k in sorted(cts.items())],
        constants_changed=False,baseline_changed=False,forecast_changed=False,future_reference_rows_used=0)
    assert frozen()==h and all(hash_file(p)==hashes[p.name] for p in (OLD,TRACE,PRIOR,LAST))
    log('decision',**summary)
    return dict(site=SITE,summary=summary,cases=cases,phase_results=rows,
        definitions=dict(bits={'1':'reference relative lunar longitude in latitude argument only','2':'reference instantaneous node relative to Sun','4':'reference instantaneous inclination in same Sun-centred plane'},
        attribution='six-order average marginal finite substitutions of the three latitude arguments; not a fitted correction or causal identification',
        reference='instantaneous angular-momentum plane from Swiss geometric position and velocity, in the same Sun-centred reference frame; no observed initialization',
        native='source longitude and moving pāta, fixed 4.5 degree inclination, exact inclined-plane geometry comparator'))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    with investigation('swiss_node_factors',question='IV.3, IV.48 inverse latitude factor attribution',sources=['I.4','I.8','IV.3','IV.48'],site=SITE,
        units='degrees, UT JD',backend='unchanged historical mean profile; Swiss reference-only masks') as log:
        out=run(Swiss(a.lib,a.ephe),log);Path(a.out).write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
