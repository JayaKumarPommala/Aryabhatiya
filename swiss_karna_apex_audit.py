"""III.21 triangle and dimensionless karna/apex audit; no forecast mutation."""
import argparse, hashlib, json, math as m
from functools import lru_cache
from pathlib import Path
from collections import Counter, defaultdict
import canon as c
from aryabhatiya import arc,jya,delta,circle,calendar_jd
from gola import karna,root
from diagnostics import investigation
from swiss_full_scale import Swiss,Clock,BASE,ORBITAL,H,frozen,hash_file,seal,jdut
from swiss_eclipse_trace import PROFILE,RE,RS,RM,phase_root,extrema
from swiss_ujjain_audit import (state,global_geometry,local_state,local_solution,compact,
    source_ranges,relative_reference,REFERENCE,SITE)
from lunar_seasonal_audit import context
from kali_drift_forecast import error_metrics

OLD=BASE/'validation/swiss_full_scale.json'
TRACE=BASE/'validation/swiss_eclipse_trace.json'
PRIOR=BASE/'validation/swiss_ujjain_audit.json'
PROFILES=('literal_bhuja','complementary')
GRETIL='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'

def triangle(t,i,method):
    a=delta(t['manda_input']-t['apsis']);b=jya(a);co=jya(90-a)
    pair=c.MANDA[i];q=(pair[0]+(pair[1]-pair[0])*abs(b)/c.R)/360
    K=t['manda_karna'];x=co+q*K
    inv=lambda v:arc(max(-c.R,min(c.R,v)))
    if method=='complementary' and abs(x)<abs(b):
        u=m.copysign(90-inv(c.R*x/K),b)
    else:
        v=inv(c.R*b/K);u=delta(v if x>=0 else 180-v)
    eq=delta(u-a)
    return dict(anomaly=a,bhuja=b,koti=co,q=q,karna=K,corrected_koti=x,
        triangle_closure=m.hypot(b,x)-K,source_manda=t['manda'],inverted_manda=eq,
        delta_arcmin=60*delta(eq-t['manda']))

def candidate(z,method):
    z=dict(z);tr=z['tr'];s,mo=[triangle(t,i,method) for i,t in enumerate(z['source_sun_moon'])]
    z['sun']=circle(tr['Sun']+s['inverted_manda']);z['moon']=circle(tr['Moon']+mo['inverted_manda'])
    u=delta(z['moon']-tr['MoonNode'])
    z['beta']=arc(jya(c.INCL[1])*jya(u)/c.R);z['direct_beta']=c.INCL[1]*jya(u)/c.R
    z['triangle']=[s,mo]
    z['context']=context(dict(sun=z['sun'],moon=z['moon'],sun_mean=tr['Sun'],moon_mean=tr['Moon'],
        pata=tr['MoonNode'],mandocca=tr['MoonApsis']))
    return z

def bounds(i):
    # Norm of two piecewise-linear jyā legs: max at a segment endpoint;
    # min at an endpoint or orthogonal projection of the origin.
    points=[(jya(a*3.75),jya(90-a*3.75)) for a in range(25)]
    vals=[m.hypot(*p) for p in points]
    for (x,y),(u,v) in zip(points,points[1:]):
        dx,dy=u-x,v-y;f=max(0,min(1,-(x*dx+y*dy)/(dx*dx+dy*dy)))
        vals.append(m.hypot(x+f*dx,y+f*dy))
    q=max(c.MANDA[i])/360;scale=ORBITAL*(c.MOON/c.SUN if i==0 else 1)/c.R
    # |norm(B,C)-qK| <= K <= norm(B,C)+qK.
    return [min(vals)/(1+q)*scale,max(vals)/(1-q)*scale]

def distance_constraints(z,ref,bs,bm):
    rows={}
    for n,d,p,r,si,refd,bd in [('Sun',z['s'],RS/RE,RS,ref['sin_s'],ref['s'],bs),
                                  ('Moon',z['mo'],RM/RE,RM,ref['sin_m'],ref['mo'],bm)]:
        da=r/si;dp=RE*refd
        rows[n]=dict(native=d,required_angular=da,required_parallax=dp,
            angular_to_parallax=da/dp,ratio_source=p,ratio_reference=si*refd,
            angular_in_bound=bd[0]<=da<=bd[1],parallax_in_bound=bd[0]<=dp<=bd[1],
            native_angular_arcmin=m.degrees(m.asin(r/d))*60,
            reference_angular_arcmin=m.degrees(m.asin(si))*60,
            native_parallax_arcmin=m.degrees(m.asin(RE/d))*60,
            reference_parallax_arcmin=m.degrees(m.asin(1/refd))*60,
            bound=bd)
    return rows

def apex(z):
    s,mo=z['s'],z['mo']
    threshold=(RM*s+(RS-RM)*RE)/RS
    return dict(source_moon=mo,source_sun=s,axis_total_moon_max=threshold,
        axis_moon_excess=mo-threshold,axis_apex_minus_near_surface=RM*(s-mo)/(RS-RM)-(mo-RE),
        max_disc_ratio_bound=(RM/(mo-RE))/(RS/(s+RE)))

def run(swiss,log):
    d=json.loads(OLD.read_text());t=json.loads(TRACE.read_text());old=json.loads(PRIOR.read_text())
    hashes=frozen();assert hashes==d['frozen'] and swiss.files==d['ephe']['files']
    seals={p.name:hash_file(p) for p in (OLD,TRACE,PRIOR)}
    forecast=seal([d['future_daily'],d['future_phases']])
    sources=source_ranges()
    # Source witness verifications in the prior first-sphuta audit.
    import first_sphuta_audit
    _,sr=first_sphuta_audit.source()
    log('source_ranges',sources=sources+sr,source=GRETIL,site=SITE)
    bs,bm=bounds(0),bounds(1)
    log('analytic_bounds',sun=bs,moon=bm,source_radius_ratios=[RS/RE,RM/RE])
    cl=Clock(t['epoch']['mean_seed'],d['rotation'],dict(d['models'],**t['mean_models']))
    ks=sorted(r['k'] for r in d['phase_rows']);assert len(ks)==668
    native=[]
    for k in ks:
        solar=k%2==0;target=0 if solar else 180;center=c.EPOCH_UT+k*H
        st=lru_cache(None)(lambda x:state(cl,x))
        jt=phase_root(cl,center,target);profiles={}
        for p in PROFILES:
            f=lru_cache(None)(lambda x:candidate(st(x),p))
            j=root(lambda x:delta(f(x)['moon']-f(x)['sun']-target),jt-.1,jt+.1)
            gg=lru_cache(None)(lambda x:global_geometry(f(x),solar,'mean'))
            g=extrema(gg,j,solar,lambda x:dict(state=f(x),geometry=gg(x)))
            ls=lru_cache(None)(lambda x:local_state(f(x),solar,'mean'))
            loc=local_solution(ls,j,solar)
            log('predicted_phase',k=k,profile=p,phase=jdut(j),state=f(j),global_result=g,local_result=loc)
            profiles[p]=dict(phase_ut=jdut(j),shift_min=(j-jt)*1440,global_type=g['type'],
                global_minima={n:{x:v[x] for x in ('gap','ut','ingress','egress','duration_min')} for n,v in g['minima'].items()},
                local=compact(loc),triangle=f(j)['triangle'])
        native.append(dict(k=k,jd=jt,phase='new' if solar else 'full',source=st(jt),profiles=profiles))
        if len(native)%100==0:log('progress',completed=len(native))
    native_seal=seal(native);log('predictions_sealed',sha256=native_seal,n=len(native),reference_used=False)
    refrows={r['k']:r for r in old['phase_results']};rows=[];cases=[];metrics=defaultdict(list)
    totals=defaultdict(Counter)
    for a in native:
        r=refrows[a['k']];gexp=r['expected_global'];lexp=r['reference_local']
        ptypes={p:v['global_type'] for p,v in a['profiles'].items()}
        ltypes={p:v['local']['type'] for p,v in a['profiles'].items()}
        row=dict(k=a['k'],phase=a['phase'],reference_ut=r['reference_ut'],rtu=r['rtu'],ayana=r['ayana'],
            expected_global=gexp,reference_local=lexp,mean_global=r['previous_mean'],mean_local=r['local_types']['mean'],
            global_types=ptypes,local_types=ltypes,phase_shifts_min={p:v['shift_min'] for p,v in a['profiles'].items()})
        for group in ('all',a['phase'],r['rtu'],r['ayana']):
            for p in PROFILES:
                for key,v,expected,base in [('global',ptypes[p],gexp,r['previous_mean']),('local',ltypes[p],lexp,r['local_types']['mean'])]:
                    outcome='match' if v==expected else 'miss' if v=='none' else 'false_positive' if expected=='none' else 'type_mismatch'
                    totals[group][p+'_'+key+'_'+outcome]+=1
                    totals[group][p+'_'+key+'_recovered']+=base!=expected and v==expected
                    totals[group][p+'_'+key+'_regression']+=base==expected and v!=expected
        if r.get('reference_site'):
            for p,v in a['profiles'].items():
                ref=r['reference_site'];loc=v['local']
                if lexp!='none' and loc['type']!='none':
                    x=ref['visible_contacts'].get('outer',[]);y=loc['visible_contacts'].get('outer',[])
                    if x and y:
                        for edge,i in [('first',0),('last',-1)]:
                            metrics[p+'_'+a['phase']+'_'+edge].append((calendar_jd(y[i][edge])-calendar_jd(x[i][edge]))*1440)
                        metrics[p+'_'+a['phase']+'_duration'].append(sum(q['duration_min'] for q in y)-sum(q['duration_min'] for q in x))
        if gexp!=r['previous_mean']:
            j=calendar_jd(r['reference_ut']);z=state(cl,j);ref=relative_reference(swiss,j)
            row['distance_constraints']=distance_constraints(z,ref,bs,bm)
            row['reference_only']=ref;row['common_clock']=dict(jd=j,source=z)
            row['native_candidate_minima']={p:v['global_minima'] for p,v in a['profiles'].items()}
            if a['phase']=='new':
                ap=apex(z);samples=[apex(state(cl,a['jd']-.5+i/288)) for i in range(289)]
                ap['one_day_samples']=len(samples);ap['minimum_axis_excess']=min(v['axis_moon_excess'] for v in samples)
                ap['maximum_disc_ratio_bound']=max(v['max_disc_ratio_bound'] for v in samples)
                row['apex']=ap
            cases.append(row)
        rows.append(row);log('reference_comparison',**row)
    assert len(cases)==17
    cnt=Counter();lookup={r['k']:r for r in rows}
    for r in rows:
        for n in (6,12,24):
            b=lookup.get(r['k']+2*n)
            if b:
                o=r['ayana']!=b['ayana'];cnt[n,o]+=1
                log('season_transfer',lunations=n,opposite_ayana=o,first=r,second=b)
    summary=dict(phase_count=len(rows),remaining_global=len(cases),groups={k:dict(v) for k,v in totals.items()},
        paired_visible_contacts={p:error_metrics(v) for p,v in metrics.items()},
        source_distance_bounds=dict(Sun=bs,Moon=bm),source_radius_ratios=dict(Sun=RS/RE,Moon=RM/RE),
        reference_radius_ratios=dict(Sun=REFERENCE[1]/REFERENCE[0],Moon=REFERENCE[2]/REFERENCE[0]),
        incompatible_independent_distance_cases={n:sum(abs(r['distance_constraints'][n]['angular_to_parallax']-1)>1e-9 for r in cases) for n in ('Sun','Moon')},
        season_transfers=[dict(lunations=n,opposite_ayana=o,count=v) for (n,o),v in sorted(cnt.items())],
        max_triangle_closure=max(abs(t['triangle_closure']) for a in native for v in a['profiles'].values() for t in v['triangle']),
        max_phase_shift_min={p:max(abs(r['phase_shifts_min'][p]) for r in rows) for p in PROFILES},
        native_seal=native_seal,frozen_artifacts=seals,forecast_sha256=forecast,baseline_changed=False,
        constants_changed=False,forecast_changed=False,future_reference_rows_used=0)
    assert frozen()==hashes and all(hash_file(p)==seals[p.name] for p in (OLD,TRACE,PRIOR))
    log('decision',**summary)
    return dict(site=SITE,sources=sources+sr,summary=summary,cases=cases,phase_results=rows,definitions=dict(
        literal_bhuja='III.21 literal inverse of R times bhujā / settled karṇa, corrected koṭi quadrant',
        complementary='Same triangle; use smaller absolute leg for inversion; numerical control, not independent source rule',
        bound='Conservative analytic inequality from piecewise-linear jyā knots and maximum frozen manda circumference',
        ratio='Independent geometric identity sin angular radius / sin horizontal parallax = body radius / Earth radius',
        apex='Exact axial necessary condition for centered alignment; sampled over one day; conservative angular disc ratio bound uses both extreme observer distances; not a continuous proof across time',
        reference='Swiss reference only, after prediction seal; no observational parameters imported'))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    with investigation('swiss_karna_apex',site=SITE,question='III.21 inverse triangle, sphuta yojana karna, dimensionless angular/parallax and apex constraints',
        units='UT JD, degrees, arcminutes, native yojana, radii ratios',backend='unchanged historical experimental mean overlay + Swiss reference only') as log:
        out=run(Swiss(a.lib,a.ephe),log)
        Path(a.out).write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
