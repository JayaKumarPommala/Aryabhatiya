"""Kali epoch drift: train through 1900, strictly held-out 2000–2026.

A statistical residual forecast is research only, not new siddhānta
constants or a source-authorized correction. Native and single Kali-proxy
initialized clocks retain the original four rates and jyā geometry.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from statistics import mean
import hashlib,json,math
import numpy as np
import canon as c
from aryabhatiya import Engine,calendar_jd,circle,delta
from diagnostics import investigation
from drift_audit import reference,residuals,snapshot,average
from evidence.fetch_drift_split import schedules,dates,TODAY
from gola import discs,root
from kali_state_audit import Clock,source_counts
from kali_transit import geometry,closest
from lunar_seasonal_audit import context,SEASONS
from recent_eclipses import ut
from somesvara_audit import propagate
from suryadeva_epoch_audit import frozen as previous_frozen
from tithi_clock_audit import fingerprint

ROOT=Path(__file__).resolve().parent
TRAIN='evidence/de441_drift_train_1900.json'
HOLDOUT='evidence/de441_drift_holdout_1900.json'
PHASES='evidence/nasa_phases_holdout_2000_26.json'
X0=calendar_jd('1900-07-01T12:00:00')
CENTURY=36525.
KEYS=('sun_mean','moon_mean','mean_elongation','node_mean_sun','moon_apsis_mean_sun','sun_apsis_mean_sun',
      'moon_sun','sun_eq','moon_eq','node','moon_apsis')
GROUPS=(*SEASONS,'Uttarāyaṇa','Dakṣiṇāyana')
FIRST_PASS_SHA='a6b423f06c14824083370b8b4fdad9f24b85ec2ab008186e0fd539aaf0dbb3f1'
PHASE_MODELS=('native','kali_proxy','residual_forecast','state_overlay')
CUTS=(900,1100,1300,1500,1700)

def digest(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def frozen():
    return {**previous_frozen(),**{p:digest(p) for p in ('drift_audit.py','kali_state_audit.py','suryadeva_epoch_audit.py',
        'validation/suryadeva_epoch.json','reader/atlas.js')}}
def read(path):return json.loads((ROOT/path).read_text())
def x(jd):return (jd-X0)/CENTURY
def forecast_fit(f,jd):
    z=x(jd);return sum(a*z**i for i,a in enumerate(f['coefficients']))
def derivative(f,jd):
    z=x(jd);return sum(i*a*z**(i-1) for i,a in enumerate(f['coefficients']) if i)
def error_metrics(v):
    return dict(n=len(v),bias=mean(v),mae=mean(map(abs,v)),rmse=math.sqrt(mean(q*q for q in v)),max_abs=max(map(abs,v)))

def errors(a,b):
    d=residuals(a,b)
    for key in ('node','moon_apsis','sun_apsis'):
        d[key]=delta(a[key]-b[key])
        d[key+'_mean_sun']=delta((a[key]-a['sun_mean'])-(b[key]-b['sun_mean']))
    return d

def source_context(a):
    n=dict(a,pata=a['node'],mandocca=a['moon_apsis'])
    return dict(**context(n),beta=a['moon_beta'],sun_manda=a['sun_eq'],moon_manda=a['moon_eq'])

def seed_from_epoch(b):
    # one reconstructed (not observed) modern-orbital-elements state at Kali.
    # Rotate the whole projected ecliptic to preserve frozen solar apogee.
    r=delta(c.APOGEE[0]-b['sun_apsis'])
    return dict(anchor_jd=c.EPOCH_UT,rotation_deg=r,sun_mean=circle(b['sun_mean']+r),
                moon_mean=circle(b['moon_mean']+r),apsis=circle(b['moon_apsis']+r),node=circle(b['node']+r))

def seed_state(seed,jd):
    n=propagate(seed,jd)
    # Native frame for season diagnostics, project back for absolute reference
    # residuals. A common rotation cancels from all relative metrics.
    s=dict(sun=n['sun'],moon=n['moon'],sun_mean=n['sun_mean'],moon_mean=n['moon_mean'],
           sun_eq=n['sun_manda'],moon_eq=n['moon_manda'],moon_apsis=n['apsis'],sun_apsis=c.APOGEE[0],
           node=n['node'],moon_beta=n['beta'],incl=c.INCL[1],sun_distance=n['sun_distance'],moon_distance=n['moon_distance'])
    a=dict(s)
    for k in ('sun','moon','sun_mean','moon_mean','moon_apsis','sun_apsis','node'):a[k]=circle(a[k]-seed['rotation_deg'])
    return a,s

def native_at(engine,seed,jd):
    a=snapshot(engine,jd);s,frame=seed_state(seed,jd);r=discs(jd-c.EPOCH_UT)
    return dict(jd=jd,day=jd-c.EPOCH_UT,arya=a,seed=s,native_context=source_context(a),seed_context=source_context(frame),
        native_shadow=dict(sun_distance=r['sun_yojana'],moon_distance=r['moon_yojana'],
            umbra_diameter_yojana=r['umbra_diameter_yojana']),
        seed_shadow_diameter_yojana=c.EARTH_D-(c.SUN_D-c.EARTH_D)*frame['moon_distance']/frame['sun_distance'],
        shadow_contacts='not applicable to arbitrary fixed-time samples; separate native syzygy screen below')

def join(q,b):
    return dict(q,reference=b,errors=errors(q['arya'],b),seed_errors=errors(q['seed'],b))

def window(yr,start,items):
    out=dict(year=yr,anchor_jd=start,mean_jd=mean(r['jd'] for r in items),count=len(items))
    for src in ('errors','seed_errors'):
        out[src]={k:average([r[src][k] for r in items]) if k not in ('beta','incl') else mean(r[src][k] for r in items) for k in items[0][src]}
        out[src+'_spread']={k:max(abs(delta(r[src][k]-out[src][k])) for r in items) for k in KEYS}
    return out

def native_windows(engine,seed,anchors):
    return [(y,a,[native_at(engine,seed,round(a+24*i,9)) for i in range(16)]) for y,a in anchors]

def checked_reference(path,expected,kind):
    d=read(path);assert d['model']=='DE441' and d['frame']=='geometric J2000 ecliptic KM-S'
    rows={round(r[0],9):r for r in d['rows']}
    assert len(rows)==len(d['rows']) and set(rows)==set(expected)
    if kind=='train':assert max(rows)<calendar_jd('1901-01-01')
    else:assert min(rows)>=calendar_jd('2000-01-01') and max(rows)<=TODAY
    return rows,d

def fit(ws,key,name):
    xx=np.array([x(w['mean_jd']) for w in ws]);raw=[w['errors'][key] for w in ws]
    # Unwrap only between chronological window means, never within a fit
    # selected by holdout; adjacent long-run residuals are all small.
    yy=[raw[0]]
    for r in raw[1:]:
        step=delta(r-yy[-1]);assert abs(step)<90
        yy.append(yy[-1]+step)
    if name=='persistence':coef=[yy[-1]]
    else:
        order={'linear':1,'quadratic':2}[name]
        A=np.column_stack([xx**i for i in range(order+1)])
        coef=np.linalg.lstsq(A,np.array(yy),rcond=None)[0].tolist()
    f=dict(name=name,key=key,coefficients=coef,origin_jd=X0,unit='degrees; t in Julian centuries',train_windows=len(ws))
    f['train_stats']=error_metrics([delta(w['errors'][key]-forecast_fit(f,w['mean_jd'])) for w in ws])
    return f

def models(ws,log):
    out={}
    for key in KEYS:
        candidates={}
        for name in ('persistence','linear','quadratic'):
            cv=[]
            for cut in CUTS:
                base=[w for w in ws if w['year']<=cut]
                f=fit(base,key,name)
                for w in ws:
                    if w['year'] in (cut+100,cut+200):
                        cv.append(dict(cutoff=cut,year=w['year'],prediction=forecast_fit(f,w['mean_jd']),
                                actual=w['errors'][key],error=delta(w['errors'][key]-forecast_fit(f,w['mean_jd']))))
            candidates[name]=dict(**fit(ws,key,name),hindcasts=cv,hindcast_stats=error_metrics([r['error'] for r in cv]))
        winner=min(candidates,key=lambda n:candidates[n]['hindcast_stats']['mae'])
        out[key]=dict(selected=winner,candidates=candidates)
        log('historical_model_selection',metric=key,**out[key])
    return out

def selected(m,key):return m[key]['candidates'][m[key]['selected']]

def state_overlay(engine,m,jd):
    # Follow-on experiment after first holdout inspection. Coefficients all
    # trained before 1901; the structure is the pre-existing four-state
    # decomposition, not a new Sanskrit correction or a fitted source rate.
    a=snapshot(engine,jd)
    f=lambda k:forecast_fit(selected(m,k),jd)
    sm=circle(a['sun_mean']+f('sun_apsis_mean_sun'))
    mm=circle(sm+delta(a['moon_mean']-a['sun_mean'])-f('mean_elongation'))
    aps=circle(sm+delta(a['moon_apsis']-a['sun_mean'])-f('moon_apsis_mean_sun'))
    node=circle(sm+delta(a['node']-a['sun_mean'])-f('node_mean_sun'))
    # The modeled solar apsis stays 78°: absolute forecast zero used only
    # to present the empirical state in the reference longitude frame.
    rot=delta(sm-(a['sun_mean']-f('sun_mean')))
    z,s=seed_state(dict(anchor_jd=jd,sun_mean=sm,moon_mean=mm,apsis=aps,node=node,rotation_deg=rot),jd)
    return z,s

def phase_checkpoint(engine,t,solar):
    a=snapshot(engine,t+c.EPOCH_UT);d=discs(t)
    return dict(day=t,ut=ut(t),**source_context(a),shadow_diameter_yojana=d['umbra_diameter_yojana'],
        sun_distance=d['sun_yojana'],moon_distance=d['moon_yojana'],screen=geometry(engine,t,solar))

def phase_forecasts(engine,seed,m,log):
    # Two boundary buffers; use k and parity for comparing independent times.
    H=c.DAYS/(2*(c.MOON-c.SUN));lo=calendar_jd('2000-01-01')-c.EPOCH_UT;hi=TODAY-c.EPOCH_UT
    ff=selected(m,'mean_elongation')
    rows=[]
    for k in range(int(lo/H)-2,int(hi/H)+3):
        center=k*H;target=180*(k%2);solar=k%2==0
        if center<lo-3 or center>hi+3:continue
        def gap(t):return delta(engine.phase(t)-target)
        t=root(gap,center-3,center+3)
        def seeded(t):
            p=propagate(seed,t+c.EPOCH_UT);return delta(p['moon']-p['sun']-target)
        u=root(seeded,center-3,center+3)
        def empirical(t):return delta(gap(t)-forecast_fit(ff,t+c.EPOCH_UT))
        v=root(empirical,center-3,center+3)
        def overlay_gap(d):
            a,_=state_overlay(engine,m,d+c.EPOCH_UT)
            return delta(a['moon']-a['sun']-target)
        w=root(overlay_gap,center-3,center+3)
        _,overlay_frame=state_overlay(engine,m,w+c.EPOCH_UT)
        from intersection_audit import cone_geometry
        overlay_geometry=cone_geometry(overlay_frame['sun_distance'],overlay_frame['moon_distance'],
            delta(overlay_frame['moon']-overlay_frame['sun']),overlay_frame['moon_beta'],solar)
        p=phase_checkpoint(engine,t,solar)
        tmin,minimum=closest(engine,t,solar)
        screen=dict(minimum=phase_checkpoint(engine,tmin,solar),ingress=None,egress=None)
        if minimum['clearance']<0:
            g=lambda d:geometry(engine,d,solar)['clearance']
            if g(t-.35)>0 and g(t+.35)>0:
                screen.update(ingress=phase_checkpoint(engine,root(g,t-.35,tmin),solar),
                              egress=phase_checkpoint(engine,root(g,tmin,t+.35),solar))
            else:screen['boundary_note']='optimistic screen outside ±0.35-day search; no invented contact'
        z=propagate(seed,u+c.EPOCH_UT)
        _,sf=seed_state(seed,u+c.EPOCH_UT)
        r=dict(k=k,angle=target,native_day=t,seed_day=u,diagnostic_day=v,overlay_day=w,
            native_ut=ut(t),seed_ut=ut(u),diagnostic_ut=ut(v),overlay_ut=ut(w),native_phase=p,overlay_context=source_context(overlay_frame),overlay_phase_geometry=overlay_geometry,
            seed_context=source_context(sf),diagnostic_context=phase_checkpoint(engine,v,solar),
            predicted_mean_elongation_error_deg=forecast_fit(ff,t+c.EPOCH_UT))
        log('sealed_phase_forecast',**r,native_screen=screen,screen_note='optimistic angular screen, not local eclipse contacts or type; empirical clock has no source-authorized geometry')
        rows.append(r)
    return rows

def run(log):
    before=frozen();counts=source_counts();engine=Engine();train_schedule,holdout_schedule=schedules()
    trainrows,data=checked_reference(TRAIN,dates(train_schedule),'train')
    b0=reference(trainrows[round(c.EPOCH_UT,9)]);seed=seed_from_epoch(b0)
    log('epoch_initialization',native=snapshot(engine,c.EPOCH_UT),proxy=b0,seed=seed,
        frozen_rates_deg_day=[360*n/c.DAYS for n in (c.SUN,c.MOON,c.APSIS,-c.NODE)],measurement=False,source_counts=counts)
    train=[]
    for y,a,ss in native_windows(engine,seed,train_schedule):
        rs=[join(q,reference(trainrows[q['jd']])) for q in ss]
        w=window(y,a,rs);train.append(w)
        for r in rs:log('historical_sample',year=y,**r)
        log('historical_window',**w)
    m=models(train,log);epoch=join(native_at(engine,seed,round(c.EPOCH_UT,9)),b0)
    # Dated forecasts, including today, sealed before loading holdout vectors
    # OR phase table. No modern observations update the state.
    test_native=native_windows(engine,seed,holdout_schedule)
    for _,_,rs in test_native:
        for r in rs:
            z,s=state_overlay(engine,m,r['jd'])
            r.update(overlay=z,overlay_context=source_context(s),
                overlay_shadow_diameter_yojana=c.EARTH_D-(c.SUN_D-c.EARTH_D)*s['moon_distance']/s['sun_distance'])
    now_native=native_at(engine,seed,TODAY)
    z,s=state_overlay(engine,m,TODAY);now_native.update(overlay=z,overlay_context=source_context(s))
    holdout_predictions=[dict(year=y,anchor_jd=a,mean_jd=mean(r['jd'] for r in ss),
           predictions={k:{name:forecast_fit(f,mean(r['jd'] for r in ss)) for name,f in m[k]['candidates'].items()} for k in KEYS},
           samples=ss) for y,a,ss in test_native]
    phases=phase_forecasts(engine,seed,m,log)
    prediction=dict(seed=seed,models=m,holdout_predictions=holdout_predictions,phase_forecasts=phases,today_native=now_native)
    seal=fingerprint(prediction);log('predictions_sealed',sha256=seal,training_through=1900,holdout_start=2000,training_windows=len(train),phase_count=len(phases))
    holdrows,_=checked_reference(HOLDOUT,dates(holdout_schedule)+[TODAY],'holdout')
    held=[];all_samples=[];seasons={g:[] for g in GROUPS}
    for q in holdout_predictions:
        rs=[join(r,reference(holdrows[r['jd']])) for r in q['samples']]
        w=window(q['year'],q['anchor_jd'],rs)
        w['predictions']=q['predictions']
        w['forecast_error']={k:delta(w['errors'][k]-q['predictions'][k][m[k]['selected']]) for k in KEYS}
        held.append(w);log('heldout_window',**w)
        for r in rs:
            r['forecast_error']={k:delta(r['errors'][k]-forecast_fit(selected(m,k),r['jd'])) for k in KEYS}
            r['overlay_errors']=errors(r['overlay'],r['reference']);all_samples.append(r)
            for g in (r['native_context']['rtu'],r['native_context']['ayana']):seasons[g].append(r)
            log('heldout_sample',year=q['year'],**r)
    today=join(now_native,reference(holdrows[TODAY]))
    stats={}
    for k in KEYS:
        f=selected(m,k)
        stats[k]=dict(selected=m[k]['selected'],
            training_hindcast_mae=f['hindcast_stats']['mae'],
            train_1900=train[-1]['errors'][k],holdout_2000=held[0]['errors'][k],
            holdout_2026=held[-1]['errors'][k],today=today['errors'][k],
            first_window=train[0]['errors'][k],change_since_first_window=delta(held[-1]['errors'][k]-train[0]['errors'][k]),
            rate_deg_century_1900=derivative(f,X0),rate_deg_century_today=derivative(f,TODAY),
            mean_rate_deg_century=delta(held[-1]['errors'][k]-train[0]['errors'][k])/((held[-1]['mean_jd']-train[0]['mean_jd'])/CENTURY),
            heldout_raw=error_metrics([r['errors'][k] for r in held]),
            heldout_kali_proxy=error_metrics([r['seed_errors'][k] for r in held]),
            heldout_forecast=error_metrics([r['forecast_error'][k] for r in held]),
            alternatives={name:error_metrics([delta(r['errors'][k]-r['predictions'][k][name]) for r in held]) for name in m[k]['candidates']},
            future={str(y):forecast_fit(f,calendar_jd(f'{y}-07-01T12:00:00')) for y in (2027,2050,2100)})
    log('today_snapshot',**today)
    phase_refs=read(PHASES)['phases']
    comparisons=[];used=set()
    for r in phase_refs:
        ref_jd=calendar_jd(r['ut']);td=ref_jd-c.EPOCH_UT
        hits=[q for q in phases if q['angle']==r['angle'] and abs(q['native_day']-td)<4]
        assert len(hits)==1 and hits[0]['k'] not in used
        q=hits[0];used.add(q['k'])
        row=dict(k=q['k'],angle=r['angle'],reference_ut=r['ut'],eclipse_flag=r['eclipse_flag'],
                 native_ut=q['native_ut'],seed_ut=q['seed_ut'],diagnostic_ut=q['diagnostic_ut'],overlay_ut=q['overlay_ut'],
                 native_rtu=q['native_phase']['rtu'],native_ayana=q['native_phase']['ayana'],
                 mean_error_forecast_deg=q['predicted_mean_elongation_error_deg'],
                 errors_min={name:(q[key]-td)*1440 for name,key in [('native','native_day'),('kali_proxy','seed_day'),('residual_forecast','diagnostic_day'),('state_overlay','overlay_day')]})
        comparisons.append(row);log('phase_holdout_reference',**row)
    groups={}
    for name in ('all','new','full',*GROUPS):
        rs=[q for q in comparisons if name=='all' or name=='new' and q['angle']==0 or name=='full' and q['angle']==180 or name in (q['native_rtu'],q['native_ayana'])]
        groups[name]={n:error_metrics([r['errors_min'][n] for r in rs]) for n in PHASE_MODELS}
    transfers=Counter();lookup={q['k']:q for q in comparisons}
    for q in comparisons:
        for n in (6,12,24):
            z=lookup.get(q['k']+2*n)
            if not z:continue
            opposite=q['native_ayana']!=z['native_ayana'];transfers[(n,opposite)]+=1
            log('season_phase_transfer',lunations=n,opposite_ayana=opposite,dates=[q['reference_ut'],z['reference_ut']],
                error_pair=[q['errors_min'],z['errors_min']],season_pair=[q['native_rtu'],z['native_rtu']])
    season_position={g:dict(count=len(rs),metrics={k:error_metrics([r['forecast_error'][k] for r in rs]) for k in ('mean_elongation','node_mean_sun','moon_apsis_mean_sun')}) for g,rs in seasons.items()}
    assert seal==fingerprint(prediction) and before==frozen()
    summary=dict(training_windows=len(train),training_samples=sum(w['count'] for w in train),heldout_windows=len(held),
        holdout_samples=sum(w['count'] for w in held)+1,phase_count=len(comparisons),phase_groups=groups,
        season_position=season_position,
        sampled_state_stats={k:{p:error_metrics([r[v][k] for r in all_samples]) for p,v in [('native','errors'),('kali_proxy','seed_errors'),('state_overlay','overlay_errors')]} for k in ('moon_sun','beta','moon_eq','sun_eq','node_mean_sun','moon_apsis_mean_sun')},
        transfers=[dict(lunations=n,opposite_ayana=o,count=v) for (n,o),v in sorted(transfers.items())],
        native_unchanged=True,constants_changed=False,empirical_overlay_installed=False,raw_measurements=False)
    log('decision',**summary)
    return dict(summary=summary,sources={p:digest(p) for p in (TRAIN,HOLDOUT,PHASES)},frozen_sha256=before,
         prediction_sha256=seal,training_through='1900-12-31',holdout_from='2000-01-01',
         endpoint_utc='2026-12-31T12:00:00',epoch=epoch,seed=seed,training_windows=train,holdout_windows=held,
         models=m,metrics=stats,today=today,phase_comparisons=comparisons,phase_prediction_count=len(phases),
         source_counts=counts,experiment_design=dict(first_pass_prediction_sha256=FIRST_PASS_SHA,
         state_overlay='Added after inspecting first mean-only holdout; all its coefficients and model choices derived only from through-1900 data. No claim of a second untouched holdout; use 2027+ for fresh prospective validation.'),source_note='DE441 state-vector proxies; ancient UT model-dependent; osculating node/apsis/mean proxies are not measured mean elements. Native source zero and projected J2000 zero differ. Statistical overlay is not a transmitted rule.')
if __name__=='__main__':
    with investigation('kali_1900_forecast_holdout',question='From frozen Kali zero, how fast do state residuals grow, and can historical trends predict modern phase dates?',
        source_verses=['I.3–5','I.8–12','III.2–5','III.10','III.17–21','IV.3','IV.39–42','IV.48'],
        time='proleptic Gregorian labels, UT/DE441; astronomical years',units='degrees, Julian centuries, minutes, yojanas',
        backend='ABH_ROOT and separate epoch seed; statistical residual forecast (not source rule)') as log:
        print(json.dumps(run(log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
