"""II.31, III.25, IV.41–44: daily-motion and iterative lunar chord audit.

No new astronomical constants, no modern initialization or observer location.
The phase clock and angular chord rules run before opening NASA reference data.
The source's literal iterative chord is retained even when it cannot start.
"""
import base64
import gzip
import hashlib
import json
import math
import re
from functools import lru_cache
from pathlib import Path

import canon as c
from aryabhatiya import calendar_jd, delta
from combined_audit import digest
from diagnostics import investigation
from gola import root
from intersection_audit import cone_geometry, kind
from kali_state_audit import Clock, PERIODS, ROOT, source_counts, SOURCE_SHA
from pattern_audit import latitude
from pata_audit import minimize
from recent_eclipses import ut

LATITUDES=('inverse','linear')
TOL=1e-9
WINDOW=.35
RATE_METHODS=('phase_daily','contact_daily','secant')


def source_check():
    page=(ROOT/'index.html').read_text()
    raw=re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',page)[1]
    data=json.loads(gzip.decompress(base64.b64decode(raw)))
    lines='\n'.join(v[1] for v in data.values()).splitlines()
    sha=hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
    assert sha==SOURCE_SHA and len(lines)==7296
    phrases=[
        (3106,3107,'gatyantareṇa'),
        (3141,3144,'sthūlaḥ kālaḥ'),
        (5923,5924,'sphuṭabhuktyantaraliptābhiḥ'),
        (5873,5874,'savituḥ bhujāphalena'),
        (7035,7036,'śaśivikṣepavargitam'),
        (7049,7051,'yāvat aviśeṣam'),
        (7063,7065,'grahaṇamadhye'),
        (7077,7080,'bhuktyantara')]
    for a,b,p in phrases:
        assert p in ' '.join(lines[a-1:b]),(a,b,p)
    return dict(sha256=sha,lines=len(lines),witness_ranges=[[a,b] for a,b,_ in phrases])


def daily_rate(clock,t):
    """Taddina: actual Sun/Moon advance between integer Kali-day boundaries."""
    d=math.floor(t)
    a,b=(clock.state(x,'direct') for x in (d,d+1))
    S,M=(delta(b[n]-a[n])*60 for n in ('sun','moon'))
    assert M>S>0
    return dict(day=d,sun_arcmin=S,moon_arcmin=M,relative_arcmin=M-S)


def phase_gap(clock,t,k):
    q=clock.state(t,'direct')
    return delta(q['moon']-q['sun']-180*(k%2))*60


def ratio_iteration(clock,k,anchor):
    """II.31 / III.25. Repeat coarse daily ratio to solve the unchanged phase."""
    t=anchor;steps=[]
    for i in range(32):
        gap=phase_gap(clock,t,k); rate=daily_rate(clock,t)
        step=-gap/rate['relative_arcmin'];next_t=t+step
        steps.append(dict(i=i,day=t,gap_arcmin=gap,rate=rate,step_nadi=step*60))
        if abs(next_t-t)<TOL:
            return dict(day=next_t,ut=ut(next_t),steps=steps,residual_arcmin=phase_gap(clock,next_t,k),
                        status='converged')
        t=next_t
    raise ArithmeticError(('phase iteration failed',k,steps))


def phase_row(clock,k):
    mean=float(k*clock.H);anchor=math.floor(mean)
    S=clock.state(anchor,'direct')
    # III.25: solar bhujāphala arcminutes are matched to prāṇas of time;
    # test the apparent-dawn sampling shift, not a change to the origin.
    shift=S['sun_manda']/360
    normal=ratio_iteration(clock,k,anchor)
    shifted=ratio_iteration(clock,k,anchor+shift)
    phase,err=clock.phase(k,'direct')
    mean_state=clock.state(mean,'direct')
    true_state=clock.state(phase,'direct')
    # Negative controls: isolate the two existing manda terms in both orders.
    # These intermediate states are not proposed alternative astronomical models.
    def isolated(moon,sun):
        def gap(t):
            n=clock.state(t,'direct')
            return delta(n['moon' if moon else 'moon_mean']-n['sun' if sun else 'sun_mean']-180*(k%2))
        return root(gap,mean-1.5,mean+1.5)
    m,s=isolated(True,False),isolated(False,True)
    ordered=dict(moon_first_min=(m-mean)*1440,sun_second_min=(phase-m)*1440,
                 sun_first_min=(s-mean)*1440,moon_second_min=(phase-s)*1440,
                 interaction_min=(phase-m-s+mean)*1440,
                 mean_sun_manda_arcmin=mean_state['sun_manda']*60,
                 mean_moon_manda_arcmin=mean_state['moon_manda']*60)
    return dict(ordered_manda=ordered,k=k,body='LE' if k%2 else 'SE',mean_day=mean,mean_ut=ut(mean),
                mean_phase_manda_gap_arcmin=(mean_state['moon_manda']-mean_state['sun_manda'])*60,
                anchor_day=anchor,anchor_ut=ut(anchor),anchor_daily=daily_rate(clock,anchor),
                apparent_dawn_shift_min=shift*1440,phase_day=phase,phase_ut=ut(phase),
                phase_error_arcmin=err*60,phase_minus_mean_min=(phase-mean)*1440,
                ratio=normal,ratio_dawn=shifted,
                one_step_error_min=(anchor+normal['steps'][0]['step_nadi']/60-phase)*1440,
                ratio_error_s=(normal['day']-phase)*86400,
                dawn_ratio_error_s=(shifted['day']-phase)*86400,
                state=true_state)


def angular(clock,t,mode):
    """IV.39–44 yojana shadow triangle converted to angular chord, not cone."""
    n=clock.state(t,'direct')
    S,M=n['sun_distance'],n['moon_distance']
    shadow=c.EARTH_D-(c.SUN_D-c.EARTH_D)*M/S
    a=c.R*c.MOON_D/(2*M); b=c.R*shadow/(2*M)
    beta=latitude(n['moon']-n['pata'],mode)*60
    x=delta(n['moon']-n['sun']-180)*60
    y=beta; sep=math.hypot(x,y)
    assert b>a>0
    return dict(day=t,x=x,y=y,sep=sep,moon_radius=a,umbra_radius=b,
                shadow_diameter_yojana=shadow,outer_radius=a+b,inner_radius=b-a,
                outer_gap=sep-a-b,inner_gap=sep-(b-a),pata=n['pata'],mandocca=n['mandocca'],
                sun=n['sun'],moon=n['moon'])


def chord_iteration(clock,phase,mode,name,side,method):
    t=phase
    R=angular(clock,phase,mode)[name+'_radius']
    initial=R*R-angular(clock,phase,mode)['y']**2
    if initial<0:
        return dict(status='no_initial_chord',initial_radicand=initial,steps=[])
    steps=[]
    for i in range(64):
        q=angular(clock,t,mode)
        rad=q[name+'_radius']**2-q['y']**2
        if rad<0:
            return dict(status='lost_chord',initial_radicand=initial,steps=steps,
                        final_radicand=rad)
        if method=='phase_daily':
            rate=daily_rate(clock,phase)['relative_arcmin']
        elif method=='contact_daily' or t==phase:
            rate=daily_rate(clock,t)['relative_arcmin']
        else:
            # Independent numerical control: average native longitudinal
            # increment over this half-chord. Not a textual alternative.
            rate=q['x']/(t-phase)
        next_t=phase+side*math.sqrt(rad)/rate
        steps.append(dict(i=i,day=t,relative_daily_arcmin=rate,radicand=rad,
                          x=q['x'],y=q['y'],pata=q['pata'],radius=q[name+'_radius'],
                          next_day=next_t,step_nadi=(next_t-t)*60))
        if abs(next_t-phase)>WINDOW:
            return dict(status='outside_window',initial_radicand=initial,steps=steps)
        if abs(next_t-t)<TOL:
            tail=angular(clock,next_t,mode)
            return dict(status='converged',day=next_t,ut=ut(next_t),initial_radicand=initial,
                        gap_arcmin=tail[name+'_gap'],steps=steps)
        t=next_t
    return dict(status='not_converged',initial_radicand=initial,steps=steps)


def angular_search(clock,phase,mode):
    """Independent moving-chord root search, even if the literal iteration fails."""
    @lru_cache(None)
    def q(t):return angular(clock,t,mode)
    res={}
    for name in ('outer','inner'):
        gap,t=minimize(lambda x:q(x)[name+'_gap'],phase)
        r=dict(min_gap_arcmin=gap,peak_day=t,peak_ut=ut(t),geometry=q(t))
        if gap<0:
            a=root(lambda x:q(x)[name+'_gap'],phase-WINDOW,t)
            b=root(lambda x:q(x)[name+'_gap'],t,phase+WINDOW)
            r.update(first_day=a,last_day=b,first_ut=ut(a),last_ut=ut(b),
                     duration_min=(b-a)*1440)
        res[name]=r
    return dict(kind='none' if res['outer']['min_gap_arcmin']>=0 else
                     'partial' if res['inner']['min_gap_arcmin']>=0 else 'total',
                **res)


def cone_search(clock,phase,mode):
    @lru_cache(None)
    def q(t):
        n=clock.state(t,'direct');return cone_geometry(n['sun_distance'],n['moon_distance'],
            delta(n['moon']-n['sun']),latitude(n['moon']-n['pata'],mode),False)
    result={}
    for name in ('outer','inner'):
        gap,t=minimize(lambda x:q(x)['gaps'][name],phase)
        v=dict(gap_yojana=gap,peak_day=t,peak_ut=ut(t))
        if gap<0:
            a=root(lambda x:q(x)['gaps'][name],phase-WINDOW,t)
            b=root(lambda x:q(x)['gaps'][name],t,phase+WINDOW)
            v.update(first_day=a,last_day=b,duration_min=(b-a)*1440)
        result[name]=v
    return dict(kind=kind({x:v['gap_yojana'] for x,v in result.items()},False),**result)


def lunar_row(clock,phase,mode,log,k):
    p=angular(clock,phase,mode)
    plane=angular_search(clock,phase,mode)
    cone=cone_search(clock,phase,mode)
    traces={}
    for method in RATE_METHODS:
        rows={}
        for name in ('outer','inner'):
            a,b=(chord_iteration(clock,phase,mode,name,side,method) for side in (-1,1))
            log('chord_iteration',k=k,latitude_mode=mode,method=method,contact=name,first=a,last=b)
            val=dict(first={x:y for x,y in a.items() if x!='steps'},
                     last={x:y for x,y in b.items() if x!='steps'},
                     first_iterations=len(a['steps']),last_iterations=len(b['steps']))
            if a['status']==b['status']=='converged':
                val['duration_min']=(b['day']-a['day'])*1440
                if 'duration_min' in plane[name]:
                    val['duration_error_min']=val['duration_min']-plane[name]['duration_min']
                    val['first_error_min']=(a['day']-plane[name]['first_day'])*1440
                    val['last_error_min']=(b['day']-plane[name]['last_day'])*1440
            rows[name]=val
        traces[method]=rows
    return dict(k=k,phase_geometry=p,plane=plane,cone=cone,literal=traces)


def forward(clock,log):
    out={}
    for period,(a,b) in PERIODS.items():
        start,end=(calendar_jd(x)-c.EPOCH_UT for x in (a,b))
        ks=[k for k in range(int(start/float(clock.H))-1,int(end/float(clock.H))+2)
            if start<=clock.phase(k,'direct')[0]<end]
        rows=[]
        for k in ks:
            r=phase_row(clock,k)
            log('phase_clock',period=period,**r)
            if k%2:
                r['lunar']={mode:lunar_row(clock,r['phase_day'],mode,log,k) for mode in LATITUDES}
                log('lunar_geometry',period=period,k=k,lunar=r['lunar'])
            rows.append(r)
        out[period]=rows
    return out


def compare(predictions,log):
    extra=json.loads((ROOT/'evidence/nasa_lunar_contacts_transfer.json').read_text())['events']
    extra.update(json.loads((ROOT/'evidence/nasa_umbral_durations.json').read_text()))
    out={};events=[]
    for period,rows in predictions.items():
        catalog=json.loads((ROOT/('evidence/nasa_'+period+'.json')).read_text())
        compared=[]
        for r,p in zip(rows,catalog['phases'],strict=True):
            jd=calendar_jd(p['ut'])
            assert p['body']==r['body'] and abs(c.EPOCH_UT+r['phase_day']-jd)<1
            model_error=(c.EPOCH_UT+r['phase_day']-jd)*1440
            mean_error=(c.EPOCH_UT+r['mean_day']-jd)*1440
            rr=dict(r,reference_phase=p['ut'],phase_residual_min=model_error,
                    mean_residual_min=mean_error,closure_min=model_error-mean_error-r['phase_minus_mean_min'])
            n=p.get('nasa') or next((v for v in catalog['eclipses'] if v['id'][:2]==p['body']
                                    and abs(calendar_jd(v['td'])-jd)<1),None)
            rr['reference_id']=n['id'] if n else None
            if r['body']=='LE':
                rr['expected']=n['kind'] if n else 'none'
                if n:
                    m=rr['lunar']['inverse']['plane'];ref=extra[n['id']]
                    maxjd=calendar_jd(n['td'])-n['delta_t_seconds']/86400
                    e=dict(id=n['id'],period=period,reference_class=n['kind'],
                           reference_phase=p['ut'],reference_greatest_ut=ut(maxjd-c.EPOCH_UT),
                           reference_greatest_minus_phase_min=(maxjd-jd)*1440,
                           nasa_umbra_min=ref['umbral_minutes'],nasa_total_min=ref['total_minutes'],
                           mean_phase_error_min=mean_error,phase_error_min=model_error,
                           manda_clock_min=r['phase_minus_mean_min'],ordered_manda=r['ordered_manda'],dawn_shift_min=r['apparent_dawn_shift_min'],
                           native_class=m['kind'],native_gap_arcmin=m['outer']['min_gap_arcmin'],
                           native_beta_arcmin=rr['lunar']['inverse']['phase_geometry']['y'],
                           native_node=r['state']['pata'],native_apsis=r['state']['mandocca'])
                    if m['kind']!='none':
                        maxoff=(m['outer']['peak_day']-r['phase_day'])*1440
                        e.update(native_max_ut=m['outer']['peak_ut'],native_max_minus_phase_min=maxoff,
                            max_error_min=(c.EPOCH_UT+m['outer']['peak_day']-maxjd)*1440,
                            native_umbra_min=m['outer']['duration_min'],
                            native_total_min=m['inner'].get('duration_min'),
                            umbra_duration_error_min=m['outer']['duration_min']-ref['umbral_minutes'])
                        e['max_error_closure_min']=e['max_error_min']-(model_error+maxoff-e['reference_greatest_minus_phase_min'])
                    rr['eclipse']=e;events.append(e)
                    log('catalogue_lunar_comparison',**e)
            log('phase_comparison',period=period,k=r['k'],reference=p['ut'],phase_residual_min=model_error,
                mean_residual_min=mean_error,manda_clock_min=r['phase_minus_mean_min'],
                closure_min=rr['closure_min'])
            compared.append(rr)
        out[period]=compared
    return out,events


def run(log):
    before=digest();source=source_check();clock=Clock(source_counts())
    log('verified_source',**source)
    pred=forward(clock,log)
    sha=hashlib.sha256(json.dumps(pred,sort_keys=True).encode()).hexdigest()
    log('prediction_frozen',sha256=sha,phases=sum(map(len,pred.values())))
    rows,events=compare(pred,log)
    flat=sum(rows.values(),[])
    lunar=[r for r in flat if 'lunar' in r]
    summary=dict(phases=len(flat),lunar_phases=len(lunar),profiles=len(LATITUDES),
        max_single_step_min=max(abs(r['one_step_error_min']) for r in flat),
        max_refined_seconds=max(abs(r['ratio_error_s']) for r in flat),
        max_dawn_shift_min=max(abs(r['apparent_dawn_shift_min']) for r in flat),
        max_dawn_refined_seconds=max(abs(r['dawn_ratio_error_s']) for r in flat),
        min_abs_phase_residual_min=min(abs(r['phase_residual_min']) for r in flat),
        phase_closure_min=max(abs(r['closure_min']) for r in flat),
        max_mean_phase_error_min=max(abs(r['mean_residual_min']) for r in flat),
        early_phases=sum(r['phase_residual_min']<0 for r in flat),
        max_abs_phase_residual_min=max(abs(r['phase_residual_min']) for r in flat),
        mean_abs_phase_residual_min=sum(abs(r['phase_residual_min']) for r in flat)/len(flat),
        manda_reduces_abs_phase_error=sum(abs(r['phase_residual_min'])<abs(r['mean_residual_min']) for r in flat),
        max_order_interaction_min=max(abs(r['ordered_manda']['interaction_min']) for r in flat),
        max_moon_first_min=max(abs(r['ordered_manda']['moon_first_min']) for r in flat),
        max_sun_second_min=max(abs(r['ordered_manda']['sun_second_min']) for r in flat),
        paired_lunar=sum(e['native_class']!='none' for e in events),
        missed_lunar=sum(e['native_class']=='none' for e in events))
    for mode in LATITUDES:
        values=[r['lunar'][mode] for r in lunar]
        summary[mode]=dict(matches=sum(r['lunar'][mode]['plane']['kind']==r['expected'] for r in lunar),
            cone_differences=sum(v['plane']['kind']!=v['cone']['kind'] for v in values),
            native_lunar_eclipses=sum(v['plane']['kind']!='none' for v in values),contact_results={})
        for method in RATE_METHODS:
            cc=[v['literal'][method][name] for v in values for name in ('outer','inner')]
            err=[abs(x['duration_error_min']) for x in cc if 'duration_error_min' in x]
            summary[mode]['contact_results'][method]=dict(converged=sum('duration_min' in x for x in cc),
                no_initial_chord=sum(x['first']['status']=='no_initial_chord' for x in cc),
                max_duration_error_min=max(err,default=None),
                other_outcomes=sum('duration_min' not in x and x['first']['status']!='no_initial_chord' for x in cc))
    assert before==digest()
    log('summary',**summary)
    return dict(source=source,frozen_sha256=before,predictions_sha256=sha,summary=summary,
                periods=rows,lunar_events=events,observer_locations=False,
                observational_initialization=False,reference_used_before_predictions=False)


if __name__=='__main__':
    with investigation('source_contact_clock',question='Can original daily ratio and refined contact chord remove residuals?',
                       verses=['2.31','3.25','4.38','4.39','4.40','4.41','4.42','4.43','4.44'],
                       units='Kali days, minutes of arc, yojanas, UT presentation',
                       model='unchanged source clock; no observers or observed initialization') as log:
        print(json.dumps(run(log),indent=2))
