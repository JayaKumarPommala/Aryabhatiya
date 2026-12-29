"""III.2–5 seasonal and revolution audit, fixed Kali clock.
Reference clocks and DE441 vectors are opened only after native predictions
are frozen. No fit, new astronomical law, observer, or observed initial state.
"""
from fractions import Fraction as F
import base64
import gzip
import hashlib
import json
import math
import re
from statistics import mean

import canon as c
from aryabhatiya import calendar_jd, delta, arc, jya, SIGNS
from combined_audit import digest
from contact_clock_audit import angular_search
from diagnostics import investigation
from drift_audit import reference, average
from gola import root
from kali_state_audit import Clock, ROOT, PERIODS, SOURCE_SHA, source_counts
from recent_eclipses import ut

AUDIT_PERIODS = {**PERIODS, 'season_holdout': ('2023-01-01','2025-01-01')}
SEASONS = ('Śiśira','Vasanta','Grīṣma','Varṣā','Śarad','Hemanta')
WITNESSES = [(4370,4372,'ṛtutrayam ayanam'),(4383,4386,'viśeṣaśeṣāḥ'),
 (4500,4505,'ravibhūyogāḥ divasāḥ'),(4513,4518,'makarakarkaṭāditaḥ'),
 (4538,4542,'na ayanasya gatiḥ'),(4546,4548,'makarāt rāśidvayagatadinakarabhogasthitisamānāḥ'),
 (4574,4576,'madhyamagatyā sphuṭagatyā ca'),(4588,4590,'raveḥ ardhodayāt'),
 (4975,4985,'śaśyuccapātayoḥ'),(5051,5056,'caitraśuklādeḥ'),
 (6974,6986,'na madhyāhnārdharātrayoḥ')]
YEARS = [-3101,*range(-3000,401,200),499,*range(600,2001,200),2026]
# Date-only schedule of the existing historical reference cache, declared before
# loading positions. 499 window begins March 21 noon; 2026 Jan 3 noon.
ANCHORS = [(y,c.EPOCH_UT if y==-3101 else
            calendar_jd(f'{y:05d}-01-01' if y<0 else f'{y:04d}-01-01')+
            (79.5 if y==499 else 2.5 if y==2026 else .5)) for y in YEARS]


def source_check():
    page=(ROOT/'index.html').read_text()
    d=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',page)[1])))
    lines='\n'.join(v[1] for v in d.values()).splitlines()
    sha=hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
    assert sha==SOURCE_SHA and len(lines)==7296
    for a,b,p in WITNESSES:
        assert p in ' '.join(lines[a-1:b]),(a,b,p)
    return dict(sha256=sha,lines=len(lines),ranges=[[a,b] for a,b,_ in WITNESSES])


def seasonal(lon):
    a=(lon-270)%360
    # Bhāskara III.5 cites Laṭadeva: six signs per ayana, two per ṛtu from Makara.
    return dict(sun_lon=lon,sign=SIGNS[int(lon//30)],ayana='Uttarāyaṇa' if a<180 else 'Dakṣiṇāyana',
                rtu=SEASONS[int(a//60)],rtu_elapsed_deg=a%60,
                declination_deg=arc(jya(c.OBLIQUITY)*jya(lon)/c.R))


def axis(x): return (x+90)%180-90


def units(clock,t):
    """III.1–5: exactly equivalent solar, lunar, civil and sidereal measures."""
    q=F(t); Y=clock.s; N=clock.m-Y; D=clock.D; E=clock.data['earth']
    civil=q
    measures=dict(civil=(civil,F(1,D)),sidereal=(q*E/D,F(1,E)),
                  solar_days=(q*360*Y/D,F(1,360*Y)),
                  lunar_tithis=(q*30*N/D,F(1,30*N)))
    # Return exact identity and civil-day conversion, not an alternative clock.
    turns={k:v*f*N for k,(v,f) in measures.items()}
    assert len(set(turns.values()))==1
    return dict(civil_day=float(q),solar_day_count=float(measures['solar_days'][0]),
                sidereal_day_count=float(measures['sidereal'][0]),lunar_tithi_count=float(measures['lunar_tithis'][0]),
                relative_turns_exact=str(turns['civil']),closure_exact=True)


def ingress(clock,year):
    a,b=(calendar_jd(f'{x}-01-01')-c.EPOCH_UT for x in (year,year+1))
    Y=F(clock.D,clock.s)
    start=math.floor(a/float(Y))-1
    values=[]
    for n in range(start,start+4):
        for angle in (270,330,30,90,150,210):
            center=float((F(n)+F(angle,360))*Y)
            if not a-4<=center<b+4: continue
            t=root(lambda d:delta(clock.state(d,'direct')['sun']-angle),center-4,center+4)
            if a<=t<b:
                # exact boundary is labeled by its target angle, not rounded root.
                values.append(dict(year=year,day=t,ut=ut(t),**seasonal(angle)))
    assert len(values)==6
    return sorted(values,key=lambda x:x['day'])


def native(clock,log):
    phases={}
    for period,(a,b) in AUDIT_PERIODS.items():
        start,end=(calendar_jd(x)-c.EPOCH_UT for x in (a,b))
        rr=[]
        for k in range(int(start/float(clock.H))-1,int(end/float(clock.H))+2):
            phase,err=clock.phase(k,'direct')
            if not start<=phase<end: continue
            q=clock.state(phase,'direct'); mean_day=float(k*clock.H)
            r=dict(k=k,body='LE' if k%2 else 'SE',day=phase,ut=ut(phase),mean_day=mean_day,
                   phase_clock_arcmin=err*60,**seasonal(q['sun']),mean_season=seasonal(q['sun_mean']),
                   sun_mean=q['sun_mean'],moon=q['moon'],moon_mean=q['moon_mean'],pata=q['pata'],
                   mandocca=q['mandocca'],node_axis_deg=axis(q['moon']-q['pata']),
                   moon_node_deg=delta(q['moon']-q['pata']),moon_anomaly=q['moon_anomaly'],
                   sun_manda=q['sun_manda'],moon_manda=q['moon_manda'],
                   mean_moon_node_axis_deg=axis(clock.state(mean_day,'direct')['moon_mean']-clock.state(mean_day,'direct')['pata']),
                   time_units=units(clock,phase))
            if k%2:
                g=angular_search(clock,phase,'inverse')
                r.update(native_kind=g['kind'],outer_gap_arcmin=g['outer']['min_gap_arcmin'],
                         inner_gap_arcmin=g['inner']['min_gap_arcmin'])
            log('native_phase',period=period,**r);rr.append(r)
        phases[period]=rr
    boundaries=sum((ingress(clock,y) for y in (2021,2022,2023,2024,2025,2026)),[])
    historical=[]
    for year,jd in ANCHORS:
        samples=[]
        for i in range(16):
            at=jd+24*i; t=at-c.EPOCH_UT
            q=clock.state(t,'direct')
            samples.append(dict(jd=at,state=q))
        historical.append(dict(year=year,jd=jd,samples=samples))
    zero=clock.state(0,'direct')
    return dict(phases=phases,boundaries=boundaries,historical=historical,zero=zero)


def summarize(rows):
    if not rows:return dict(count=0)
    rr=[r['time_error_min'] for r in rows]
    return dict(count=len(rows),early=sum(x<0 for x in rr),mean_min=mean(rr),min_min=min(rr),max_min=max(rr),
                max_abs_axis_deg=max(abs(r['node_axis_deg']) for r in rows),
                reported_lunar=sum(r.get('reference_id','').startswith('LE') for r in rows),
                native_lunar=sum(r.get('native_kind','none')!='none' for r in rows))


def compare(clock,pred,log):
    phases={}; events=[]; holdout_events=[]
    # Reference data come only here. A reported phase is not a model input.
    for period,rows in pred['phases'].items():
        data=json.loads((ROOT/('evidence/nasa_'+period+'.json')).read_text())
        result=[]
        for r,p in zip(rows,data['phases'],strict=True):
            t=calendar_jd(p['ut'])-c.EPOCH_UT
            assert p['body']==r['body'] and abs(t-r['day'])<1
            q=clock.state(t,'direct'); target=180*(r['k']%2)
            mean_gap=delta(q['moon_mean']-q['sun_mean']-target)
            true_gap=delta(q['moon']-q['sun']-target)
            closure=delta(mean_gap+q['moon_manda']-q['sun_manda']-true_gap)
            n=p.get('nasa') or next((x for x in data['eclipses'] if x['id'][:2]==r['body'] and abs(calendar_jd(x['td'])-calendar_jd(p['ut']))<1),None)
            v=dict(r,reference_phase=p['ut'],reference_id=n['id'] if n else '',
                   expected=n['kind'] if n else 'none',time_error_min=(r['day']-t)*1440,
                   mean_time_error_min=(r['mean_day']-t)*1440,
                   same_clock_mean_gap_deg=mean_gap,same_clock_sun_manda_deg=q['sun_manda'],
                   same_clock_moon_manda_deg=q['moon_manda'],same_clock_true_gap_deg=true_gap,
                   angular_closure_deg=closure)
            result.append(v);log('phase_reference_comparison',period=period,**v)
            if n and r['body']=='LE':
                (holdout_events if period=='season_holdout' else events).append(v)
        phases[period]=result
    events.sort(key=lambda r:r['k'])
    pairs=[]
    for a,b in zip(events[::2],events[1::2],strict=True):
        assert b['k']-a['k']==12
        pairs.append(dict(year=int(a['reference_phase'][:4]),first=a['reference_id'],second=b['reference_id'],
                          civil_days=b['day']-a['day'],lunations=(b['k']-a['k'])//2,
                          solar_advance_deg=(b['sun_lon']-a['sun_lon'])%360,
                          node_axis_advance_deg=axis(b['node_axis_deg']-a['node_axis_deg']),
                          moon_anomaly_advance_deg=delta(b['moon_anomaly']-a['moon_anomaly']),
                          opposite_ayana=a['ayana']!=b['ayana'],
                          first_axis=a['node_axis_deg'],second_axis=b['node_axis_deg'],
                          first_gap=a['outer_gap_arcmin'],second_gap=b['outer_gap_arcmin'],
                          first_rtu=a['rtu'],second_rtu=b['rtu']))
    transfers=[]
    for a,b in [(events[0],events[2]),(events[1],events[3]),(events[4],events[6]),(events[5],events[7])]:
        assert b['k']-a['k']==24
        transfers.append(dict(first=a['reference_id'],second=b['reference_id'],lunations=12,
              solar_advance_deg=delta(b['sun_lon']-a['sun_lon']),
              node_axis_advance_deg=axis(b['node_axis_deg']-a['node_axis_deg']),
              first_axis_deg=a['node_axis_deg'],second_axis_deg=b['node_axis_deg'],
              first_gap_arcmin=a['outer_gap_arcmin'],second_gap_arcmin=b['outer_gap_arcmin']))
    # Prior DE441 cache: osculating mean longitude proxy, not a refitted mean theory.
    evidence=json.loads((ROOT/'evidence/de441_drift.json').read_text())
    assert evidence['anchors']==[list(x) for x in ANCHORS] and evidence['samples_per_anchor']==16 and evidence['spacing_days']==24
    samples={round(r[0],8):r for r in evidence['rows']}
    windows=[]
    def residual(q,b):
        mn=delta(delta(q['moon_mean']-q['sun_mean'])-delta(b['moon_mean']-b['sun_mean']))
        sun=delta(q['sun_manda']-b['sun_eq']);moon=delta(q['moon_manda']-b['moon_eq'])
        true=delta(delta(q['moon']-q['sun'])-delta(b['moon']-b['sun']))
        return dict(mean_elongation_deg=mn,solar_manda_residual_deg=sun,lunar_manda_residual_deg=moon,true_elongation_deg=true,
                    closure_deg=delta(mn+moon-sun-true))
    for w in pred['historical']:
        rows=[]
        for r in w['samples']:
            b=reference(samples[round(r['jd'],8)])
            v=residual(r['state'],b);rows.append(v)
            log('historical_sample',year=w['year'],jd=r['jd'],**v)
        metrics={k:average([v[k] for v in rows]) for k in rows[0]}
        v=dict(year=w['year'],jd=w['jd'],count=len(rows),**metrics,
               mean_proxy_min=min(v['mean_elongation_deg'] for v in rows),mean_proxy_max=max(v['mean_elongation_deg'] for v in rows),
               max_closure_deg=max(abs(v['closure_deg']) for v in rows))
        windows.append(v);log('historical_window',**v)
    recent_proxy=[]
    for r in phases['recent']:
        jd=calendar_jd(r['reference_phase'])
        near=samples.get(round(jd,8)) or min(samples.values(),key=lambda x:abs(x[0]-jd))
        assert abs(near[0]-jd)<2e-8
        # Historical predictions and phase list already frozen; same-clock state is a diagnostic.
        a=clock.state(jd-c.EPOCH_UT,'direct')
        v=dict(k=r['k'],date=r['reference_phase'],**residual(a,reference(near)))
        recent_proxy.append(v);log('recent_osculating_proxy',**v)
    flat=phases['transfer']+phases['recent']
    holdout=phases['season_holdout']
    groups=dict(ayana={s:summarize([r for r in flat if r['ayana']==s]) for s in ('Uttarāyaṇa','Dakṣiṇāyana')},
                rtu={s:summarize([r for r in flat if r['rtu']==s]) for s in SEASONS},
                body={s:summarize([r for r in flat if r['body']==s]) for s in ('SE','LE')},
                period={s:summarize(v) for s,v in phases.items()})
    eclipse=events
    near_cases=[r for r in flat if r['body']=='LE' and r['reference_id']]
    controls=[r for r in flat if r['body']=='LE' and not r['reference_id']]
    timing=dict(all=summarize(flat),min_same_clock_true_gap_deg=min(r['same_clock_true_gap_deg'] for r in flat),
        max_same_clock_true_gap_deg=max(r['same_clock_true_gap_deg'] for r in flat),
        max_angular_closure_deg=max(abs(r['angular_closure_deg']) for r in flat),
        mean_proxy_recent_min=min(r['mean_elongation_deg'] for r in recent_proxy),
        mean_proxy_recent_max=max(r['mean_elongation_deg'] for r in recent_proxy),
        all_recent_mean_proxy_positive=all(r['mean_elongation_deg']>0 for r in recent_proxy),
        constant_shift_minimax_bound_min=(max(r['time_error_min'] for r in flat)-min(r['time_error_min'] for r in flat))/2,
        native_event_abs_axis_max_deg=max(abs(r['node_axis_deg']) for r in near_cases),
        native_control_abs_axis_min_deg=min(abs(r['node_axis_deg']) for r in controls),
        paired_lunar=sum(r['native_kind']!='none' for r in eclipse),
        missed_lunar=sum(r['native_kind']=='none' for r in eclipse))
    combined_rows=flat+holdout
    combined_groups=dict(ayana={s:summarize([r for r in combined_rows if r['ayana']==s]) for s in ('Uttarāyaṇa','Dakṣiṇāyana')},
        rtu={s:summarize([r for r in combined_rows if r['rtu']==s]) for s in SEASONS})
    holdout_extras=[r for r in holdout if r.get('native_kind','none')!='none' and not r['reference_id']]
    holdout_pairs=[]
    for a,b in zip(holdout_events[::2],holdout_events[1::2],strict=True):
        holdout_pairs.append(dict(year=int(a['reference_phase'][:4]),first=a['reference_id'],second=b['reference_id'],
             lunations=(b['k']-a['k'])//2,opposite_ayana=a['ayana']!=b['ayana'],
             first_axis=a['node_axis_deg'],second_axis=b['node_axis_deg'],
             first_gap=a['outer_gap_arcmin'],second_gap=b['outer_gap_arcmin']))
    return dict(periods=phases,lunar_events=events,holdout_events=holdout_events,holdout_pairs=holdout_pairs,
                holdout_summary=summarize(holdout),holdout_extras=holdout_extras,combined_summary=summarize(combined_rows),combined_groups=combined_groups,pairs=pairs,year_transfers=transfers,groups=groups,
                timing=timing,historical_windows=windows,recent_mean_proxy=recent_proxy)


def run(log):
    before=digest();src=source_check();clock=Clock(source_counts())
    pred=native(clock,log)
    sha=hashlib.sha256(json.dumps(pred,sort_keys=True).encode()).hexdigest()
    log('prediction_frozen',sha256=sha,phases=sum(map(len,pred['phases'].values())),historical_samples=16*len(ANCHORS))
    result=compare(clock,pred,log)
    assert before==digest()
    out=dict(source=src,frozen_sha256=before,predictions_sha256=sha,boundaries=pred['boundaries'],
       zero=pred['zero'],ledger=clock.ledger(),periods_exact=clock.periodicities(),
       time_basis=dict(civil_days=clock.D,stellar_turns=clock.data['earth'],solar_years=clock.s,
           synodic_months=clock.m-clock.s,solar_year_days=float(F(clock.D,clock.s)),
           synodic_days_exact=str(F(clock.D,clock.m-clock.s)),
           civil_hours_per_sidereal_day=float(F(24*clock.D,clock.data['earth'])),
           mean_tithi_days_exact=str(F(clock.D,30*(clock.m-clock.s)))),
       observational_initialization=False,observer_locations=False,reference_used_before_predictions=False,**result)
    log('summary',timing=out['timing'],groups=out['groups'],pairs=out['pairs'],year_transfers=out['year_transfers'])
    return out


if __name__=='__main__':
    with investigation('season_revolution_clock',question='Seasonal alignment versus accumulated Sun–Moon phase lead',
                       verses=['1.3','1.4','1.5','3.1','3.2','3.3','3.5','3.6','3.10','3.11','4.1','4.2','4.34','4.36','4.41','4.45'],
                       units='Kali days, angles degrees, minutes, UT presentation',
                       model='frozen source clock; no observer/observational initialization; DE441 and NASA reference only') as log:
        print(json.dumps(run(log),indent=2,ensure_ascii=False,allow_nan=False))
