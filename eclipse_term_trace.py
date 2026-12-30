"""Causal removal of existing historical terms, never a tuned replacement.

All eight subsets of Parameśvara's already-transmitted corrections are
tested uniformly on every native lunar opposition. The masks are negative
controls: the source transmits the complete combination, not case-specific
subsets. The original counts and source correction values are unchanged.
"""
from functools import lru_cache
from statistics import mean
import json
import canon as c
from aryabhatiya import calendar_jd
from kali_state_audit import Clock,source_counts,ROOT
from first_sphuta_audit import FirstClock
from lunar_projection_audit import get_gap
from eclipse_pipeline_audit import signed_cone,cls
from evection_audit import second
from gola import root
from pata_audit import minimize
from solar_manda_audit import START,END
from diagnostics import investigation
from tithi_clock_audit import fingerprint

def native_terms(log,only=None):
    counts=source_counts();base=Clock(counts)
    clocks={m:FirstClock(counts,'full') for m in range(8)}
    for m,cl in clocks.items():cl.mask=m
    a,b=(calendar_jd(d)-c.EPOCH_UT for d in (START,END))
    rows=[]
    for k in range(int(a/float(base.H))-2,int(b/float(base.H))+3):
        if k%2==0 or only is not None and k not in only:continue
        t0,_=base.phase(k,'direct')
        if not a<=t0<b:continue
        centre=float(k*base.H);profiles={}
        for m,cl in clocks.items():
            t=root(lambda d:get_gap(cl,d,180,True),centre-1.5,centre+1.5)
            n=cl.state(t,'direct');A=second(n)['amplitude_yojana']
            @lru_cache(None)
            def g(d):return signed_cone(cl.state(d,'direct'),A)
            edges={}
            for e in ('penumbra','outer','inner'):
                gap,day=minimize(lambda d:g(d)[e],t);edges[e]=dict(gap=gap,day=day)
            saka,terms=cl.correction_terms(t)
            q=dict(phase=t,kind=cls(edges),edges=edges,moon_mean=n['moon_mean'],
                   mandocca=n['mandocca'],pata=n['pata'],sun=n['sun'],moon=n['moon'],
                   beta_at_phase=g(t)['beta'],correction_deg=list(map(float,terms)))
            profiles[str(m)]=q;log('native_term_ablation',k=k,mask=m,**q)
        rows.append(dict(k=k,profiles=profiles))
    assert len(rows)==(74 if only is None else len(only))
    return rows

def reference_terms(rows,log):
    prev=json.loads((ROOT/'validation/first_sphuta.json').read_text())
    refs={r['k']:r for r in prev['comparisons']}
    out=[]
    for r in rows:
        x=refs[r['k']]
        p=r['profiles'];assert p['7']['kind']==x['kinds']['full']
        q=dict(k=r['k'],date=x['ut'][:10],period=x['period'],id=x['id'],expected=x['expected'],
            profiles={m:v['kind'] for m,v in p.items()},baseline=p['7']['kind'],
            phase_errors_min={m:(v['phase']-(calendar_jd(x['ut'])-c.EPOCH_UT))*1440 for m,v in p.items()},
            gaps={m:{e:z['gap'] for e,z in v['edges'].items()} for m,v in p.items()})
        out.append(q);log('term_reference',**q)
    matches={}
    for m in map(str,range(8)):
        matches[m]=dict(matches=sum(x['profiles'][m]==x['expected'] for x in out),
            phase_mae_min=mean(abs(x['phase_errors_min'][m]) for x in out),
            repairs=[x['date'] for x in out if x['expected']!=x['baseline'] and x['profiles'][m]==x['expected']],
            regressions=[x['date'] for x in out if x['expected']==x['baseline'] and x['profiles'][m]!=x['expected']],
            umbral_matches=sum(('none' if x['profiles'][m]=='penumbral' else x['profiles'][m])==
                ('none' if x['expected']=='penumbral' else x['expected']) for x in out))
    log('term_summary',matches=matches)
    return dict(term_comparisons=out,term_summary=matches)

if __name__=='__main__':
    with investigation('eclipse_historical_term_trace',verses=['I.3–5','III.21','IV.3','IV.39–42'],
        question='Remove already-transmitted correction terms only as causal controls, no fitted values') as log:
        rows=native_terms(log);h=fingerprint(rows);log('predictions_frozen',sha256=h)
        r=reference_terms(rows,log);assert fingerprint(rows)==h
        print(json.dumps(dict(term_rows=rows,term_prediction_sha256=h,**r),separators=(',',':'),allow_nan=False))
