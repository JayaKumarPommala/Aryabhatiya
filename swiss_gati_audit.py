"""Frozen mean-overlay sphuṭa-bhukti and later second-sphuṭa investigation.
Native predictions precede reference comparisons; no fitted rates or constants.
"""
import argparse,json,math as m
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
import canon as c
from aryabhatiya import jya,arc,circle,delta,calendar_jd
from gola import root
from diagnostics import investigation
from swiss_full_scale import Swiss,Clock,BASE,H,frozen,hash_file,seal,jdut
from swiss_eclipse_trace import phase_root,extrema
from swiss_ujjain_audit import state,global_geometry,local_state,local_solution,compact,relative_reference,SITE
from swiss_karna_apex_audit import bounds,OLD,TRACE,PRIOR
from swiss_parallax_plane_audit import sources,rates
from lunar_seasonal_audit import context
from kali_drift_forecast import error_metrics
from evection_audit import WITNESSES

PROFILES=('second_longitude','second_full')
ARTIFACTS=(OLD,TRACE,PRIOR,BASE/'validation/swiss_karna_apex.json',BASE/'validation/swiss_parallax_plane.json',BASE/'validation/swiss_node_factors.json')

def second(z):
    D=delta(z['moon']-z['sun']);U=delta(z['sun']-z['tr']['MoonApsis'])
    A=jya(90-U)/2;B=A*jya(D)/c.R;C=A*jya(90-D)/c.R
    K=m.hypot(z['mo']+C,B)
    return dict(D=D,U=U,A=A,B=B,C=C,K1=z['mo'],K2=K,e=-c.R*B/(60*K),ratio=z['mo']/K)

def recontext(z):
    z['context']=context(dict(sun=z['sun'],moon=z['moon'],sun_mean=z['tr']['Sun'],
        moon_mean=z['tr']['Moon'],pata=z['tr']['MoonNode'],mandocca=z['tr']['MoonApsis']))
    return z

def project(z,profile,A):
    q=second(z);p=dict(z,dvitiyasphuta=q,first_moon=z['moon'],first_beta=z['beta'])
    p['moon']=circle(z['moon']+q['e'])
    if profile=='second_full':p.update(s=z['s']+A,mo=q['K2'],beta=z['beta']*q['ratio'])
    return recontext(p)

def jslope(a):
    a=a%360;lo=m.floor(a/c.STEP)*c.STEP
    return (jya(lo+c.STEP)-jya(lo))/c.STEP

def gati(f,j,h=0.5/1440):
    z=f(j);l,r=f(j-h),f(j+h);dt=r['jd']-l['jd']
    result=[]
    for i,name in enumerate(('Sun','Moon')):
        t=z['source_sun_moon'][i];a=l['source_sun_moon'][i];b=r['source_sun_moon'][i]
        n=delta(b['mean']-a['mean'])/dt;u=delta(b['apsis']-a['apsis'])/dt
        x=delta(t['manda_input']-t['apsis']);q=c.MANDA[i][0]/360;K=t['manda_karna']
        # Exact derivative of native piecewise jyā + inverse-jyā. At a knot
        # this is a right derivative; finite difference may straddle the knot.
        inv=abs(arc(q*jya(x)));cell=min(90-c.STEP,m.floor(inv/c.STEP)*c.STEP)
        vi=jslope(cell);assert vi>0
        exact=n-(n-u)*q*jslope(x)/vi
        nil=n-(n-u)*q*jya(90-x)/m.sqrt(c.R*c.R-(q*jya(x))**2)
        v=delta(r[name.lower()]-l[name.lower()])/dt
        result.append(dict(body=name,mean=n,apsis=u,anomaly=x,manda=delta(b['manda']-a['manda'])/dt,
            finite=v,table_derivative=exact,nil_jya=nil,karna=n*c.R/K,karna_apsis=u+(n-u)*c.R/K,
            jy_slope=jslope(x),inverse_slope=vi,karna_jya=K))
    rel=lambda p:delta(p['moon']-p['sun'])
    return dict(bodies=result,relative=delta(rel(r)-rel(l))/dt,
        latitude=(r['beta']-l['beta'])/dt,moon_distance=(r['mo']-l['mo'])/dt,
        sun_distance=(r['s']-l['s'])/dt,relative_mean=result[1]['mean']-result[0]['mean'],
        lunar_manda=result[1]['manda'],negative_solar_manda=-result[0]['manda'])

def solve(f,j,target,method):
    # Same phase function, varying Newton derivative only. A derivative
    # cannot move the fixed point of an unchanged phase equation.
    x=j-.1
    for i in range(16):
        p=f(x);g=delta(p['moon']-p['sun']-target)
        if abs(g)<1e-7:return dict(shift_min=(x-j)*1440,iterations=i,residual_deg=g)
        rate=gati(f,x)
        v=rate['relative'] if method=='finite' else rate['bodies'][1][method]-rate['bodies'][0][method]
        nxt=x-g/v
        if nxt==x:return dict(shift_min=(x-j)*1440,iterations=i+1,residual_deg=g)
        x=nxt
    raise RuntimeError((j,target,method,x,g))

def predict(f,j,solar,log,k,p):
    gg=lru_cache(None)(lambda x:global_geometry(f(x),solar,'mean'))
    g=extrema(gg,j,solar,lambda x:dict(state=f(x),geometry=gg(x),gati=gati(f,x)))
    ls=lru_cache(None)(lambda x:local_state(f(x),solar,'mean'))
    loc=local_solution(ls,j,solar)
    for ck,v in loc['checkpoints'].items():
        # Both state and seasonal context are already retained by local_state.
        v['gati']=gati(f,v['source']['jd'])
    log('phase_geometry',k=k,profile=p,phase=jdut(j),state=f(j),gati=gati(f,j),global_result=g,local_result=loc)
    return dict(global_type=g['type'],global_minima={n:{x:v[x] for x in ('gap','ut','ingress','egress','duration_min')} for n,v in g['minima'].items()},local=compact(loc))

def rate_ref(swiss,j,h=.5/1440):
    a,b=relative_reference(swiss,j-h),relative_reference(swiss,j+h)
    dt=(j+h)-(j-h)
    return dict(relative=delta(b['el']-a['el'])/dt,latitude=(b['beta']-a['beta'])/dt)

def classify(counter,p,v,exp,base):
    counter[p+'_match' if v==exp else p+'_miss' if v=='none' else p+'_false_positive' if exp=='none' else p+'_type_mismatch']+=1
    counter[p+'_recovered']+=v==exp and base!=exp
    counter[p+'_regression']+=v!=exp and base==exp

def contact(metrics,p,phase,loc,ref):
    for edge in ('outer','inner','total','annular'):
        x=ref['visible_contacts'].get(edge,[]);y=loc['visible_contacts'].get(edge,[])
        if not x or not y:continue
        v=[(calendar_jd(y[i][e])-calendar_jd(x[i][e]))*1440 for i,e in [(0,'first'),(-1,'last')]]
        for name,u in [('first',v[0]),('last',v[1]),('midpoint',sum(v)/2),('duration',sum(q['duration_min'] for q in y)-sum(q['duration_min'] for q in x))]:
            metrics[p+'_'+phase+'_'+edge+'_'+name].append(u)

def run(swiss,log):
    d=json.loads(OLD.read_text());t=json.loads(TRACE.read_text());hashes=frozen()
    assert hashes==d['frozen'] and swiss.files==d['ephe']['files']
    artifacts={p.name:hash_file(p) for p in ARTIFACTS};forecast=seal([d['future_daily'],d['future_phases']])
    src=sources();cl=Clock(t['epoch']['mean_seed'],d['rotation'],dict(d['models'],**t['mean_models']))
    slope=max(c.DIFF)/c.STEP;lower=bounds(1)[0]-c.R/2;bound=slope*c.R/2/(60*lower);assert 0<bound<1
    log('source_ranges',sources=src,later_witnesses=WITNESSES,phase_ratio_bound=bound,site=SITE)
    native=[]
    for k in sorted(r['k'] for r in d['phase_rows']):
        solar=k%2==0;target=0 if solar else 180
        f=lru_cache(None)(lambda x:state(cl,x));j=phase_root(cl,c.EPOCH_UT+k*H,target);A=second(f(j))['A']
        a=dict(k=k,jd=j,phase='new' if solar else 'full',state=f(j),gati=gati(f,j),
            fine_gati=gati(f,j,.25/1440),solvers={p:solve(f,j,target,p) for p in ('finite','table_derivative','nil_jya','karna','karna_apsis')},profiles={})
        for p in PROFILES:
            ff=lru_cache(None)(lambda x:project(f(x),p,A))
            jj=root(lambda x:delta(ff(x)['moon']-ff(x)['sun']-target),j-.1,j+.1)
            a['profiles'][p]=dict(predict(ff,jj,solar,log,k,p),shift_min=(jj-j)*1440,phase_gati=gati(ff,jj))
        log('native_gati',**a);native.append(a)
        if len(native)%50==0:log('progress',completed=len(native));print('native',len(native),flush=True)
    native_seal=seal(native);log('predictions_sealed',sha256=native_seal,n=len(native),reference_used=False)
    prior=json.loads(PRIOR.read_text());refrows={r['k']:r for r in prior['phase_results']}
    rows=[];cases=[];control=[];groups=defaultdict(Counter);metrics=defaultdict(list);timing=defaultdict(list)
    for a in native:
        k=a['k'];r=refrows[k];solar=a['phase']=='new';j=a['jd'];jr=calendar_jd(r['reference_ut']);f=lru_cache(None)(lambda x:state(cl,x))
        rr=rate_ref(swiss,jr);b=gati(f,jr);A=second(f(j))['A']
        rates_={'mean':b,**{p:gati(lambda x:project(f(x),p,A),jr) for p in PROFILES}}
        gexp,lexp=r['expected_global'],r['reference_local'];baseg,basel=r['previous_mean'],r['local_types']['mean']
        row=dict(k=k,phase=a['phase'],reference_ut=r['reference_ut'],rtu=r['rtu'],ayana=r['ayana'],expected_global=gexp,reference_local=lexp,
            mean_global=baseg,mean_local=basel,global_types={p:a['profiles'][p]['global_type'] for p in PROFILES},
            local_types={p:a['profiles'][p]['local']['type'] for p in PROFILES},shift_min={p:a['profiles'][p]['shift_min'] for p in PROFILES},
            common_rates=rates_,reference_rates=rr,phase_error_min=(j-jr)*1440,solvers=a['solvers'],native_gati=a['gati'])
        for group in ('all',a['phase'],r['rtu'],r['ayana']):
            for p in PROFILES:
                classify(groups[group],p+'_global',row['global_types'][p],gexp,baseg)
                classify(groups[group],p+'_local',row['local_types'][p],lexp,basel)
            for p,v in rates_.items():
                for n in rr:timing[group+'_'+p+'_'+n].append(v[n]-rr[n])
            for body,fin,fine in zip(('Sun','Moon'),a['gati']['bodies'],a['fine_gati']['bodies']):
                for method in ('table_derivative','nil_jya','karna','karna_apsis'):
                    timing[group+'_'+body+'_'+method].append(fin[method]-fin['finite'])
                timing[group+'_'+body+'_step_convergence'].append(fin['finite']-fine['finite'])
        if r.get('reference_site') and lexp!='none':
            for p in ('mean',)+PROFILES:
                loc=r['local']['mean'] if p=='mean' else a['profiles'][p]['local']
                if loc['type']!='none':contact(metrics,p,a['phase'],loc,r['reference_site'])
        if gexp!=baseg or lexp!=basel:cases.append(row)
        # Targeted reference-rate control: anchor the Swiss change in phase
        # to the *native* phase, leaving all native latitude/distance/clock.
        # Not a prediction and never used in the production profile.
        if gexp!=baseg or lexp!='none':
            e0=relative_reference(swiss,j)['el'];n0=delta(f(j)['moon']-f(j)['sun'])
            @lru_cache(None)
            def cf(x):
                z=f(x);return recontext(dict(z,moon=circle(z['sun']+n0+delta(relative_reference(swiss,x)['el']-e0))))
            q=predict(cf,j,solar,log,k,'reference_rate_control')
            c0=dict(k=k,phase=a['phase'],rtu=r['rtu'],ayana=r['ayana'],global_type=q['global_type'],local_type=q['local']['type'],
                expected_global=gexp,reference_local=lexp,mean_global=baseg,mean_local=basel,global_minima=q['global_minima'])
            control.append(c0)
            if r.get('reference_site') and lexp!='none' and q['local']['type']!='none':
                contact(metrics,'reference_rate_control',a['phase'],q['local'],r['reference_site'])
        log('reference_comparison',**row);rows.append(row)
    lookup={r['k']:r for r in rows};cnt=Counter()
    for r in rows:
        for n in (6,12,24):
            b=lookup.get(r['k']+2*n)
            if b:
                o=r['ayana']!=b['ayana'];cnt[n,o]+=1
                log('season_transfer',lunations=n,opposite_ayana=o,first=r,second=b)
    summary=dict(phase_count=len(rows),groups={k:dict(v) for k,v in groups.items()},gati_metrics={k:error_metrics(v) for k,v in timing.items()},
        paired_visible_contacts={k:error_metrics(v) for k,v in metrics.items()},native_seal=native_seal,
        frozen_artifacts=artifacts,forecast_sha256=forecast,phase_ratio_bound=bound,
        max_phase_shift_min={p:max(abs(r['shift_min'][p]) for r in rows) for p in PROFILES},
        max_solver_shift_min={p:max(abs(r['solvers'][p]['shift_min']) for r in rows) for p in native[0]['solvers']},
        solver_iterations={p:max(r['solvers'][p]['iterations'] for r in rows) for p in native[0]['solvers']},
        season_transfers=[dict(lunations=n,opposite_ayana=o,count=v) for (n,o),v in sorted(cnt.items())],
        control_cases=len(control),baseline_changed=False,constants_changed=False,forecast_changed=False,future_reference_rows_used=0)
    assert len(rows)==668 and frozen()==hashes and all(hash_file(p)==artifacts[p.name] for p in ARTIFACTS)
    log('decision',**summary)
    return dict(site=SITE,sources=src,later_witnesses=WITNESSES,summary=summary,phase_results=rows,cases=cases,reference_rate_control=control)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    with investigation('swiss_gati',site=SITE,question='Sphuta-bhukti, manda-karna, second sphuta and contact duration',units='UT JD, degrees/day, native yojanas',backend='frozen mean profile; Swiss after predictive seal') as log:
        out=run(Swiss(a.lib,a.ephe),log)
        Path(a.out).write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
