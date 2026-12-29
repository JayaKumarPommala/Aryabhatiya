"""III.10–11 checkpoint — exact source chronology, then DE441 comparisons.
No fit, phase reset, observer location, new astronomical law or reference input.
"""
from fractions import Fraction as F
import base64
import gzip
import hashlib
import json
import re
from statistics import mean, median, stdev

import canon as c
from aryabhatiya import calendar_jd, delta
from combined_audit import digest
from diagnostics import investigation
from drift_audit import average, reference, residuals
from kali_state_audit import Clock, ROOT, SOURCE_SHA, source_counts
from pattern_audit import latitude
from recent_eclipses import ut
from season_clock_audit import ANCHORS

WITNESSES = [(634,642,'caturbhiḥ samaiḥ yugapādaiḥ'),
 (4961,4966,'ṣaṣṭyabdānām ṣaṣṭiḥ'),(4971,4972,'3240000'),
 (4975,4982,'śaśyuccapātayoḥ'),(4978,4979,'śukrādidivasavāraḥ'),
 (4983,4985,'śeṣe dvādaśādiguṇite'),(4986,5000,'pratyabdaśodhanam'),
 (5051,5056,'caitraśuklādeḥ')]

def sources():
    page=(ROOT/'index.html').read_text()
    d=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',page)[1])))
    lines='\n'.join(v[1] for v in d.values()).splitlines()
    sha=hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
    assert sha==SOURCE_SHA
    for a,b,p in WITNESSES: assert p in ' '.join(lines[a-1:b]),(a,b,p)
    return dict(sha256=sha,ranges=[[a,b] for a,b,_ in WITNESSES])

def native(clock,log):
    Y=F(clock.D,clock.s)
    t=3600*Y
    tracks=dict(Sun=clock.s,Moon=clock.m,mandocca=clock.a,pata=clock.p)
    def exact(day):
        return {k:str(clock.angle(day,n)) for k,n in tracks.items()}
    def checkpoint(y):
        day=y*Y
        s=clock.state(float(day),'direct')
        return dict(solar_years=y,day_exact=str(day),day=float(day),jd=c.EPOCH_UT+float(day),
                    mean_deg_exact=exact(day),true_sun=s['sun'],true_moon=s['moon'],
                    true_elongation=(s['moon']-s['sun'])%360,
                    mean_elongation=(s['moon_mean']-s['sun_mean'])%360)
    points=[checkpoint(y) for y in (0,3577,3599,3600,3601)]
    # The date is only a conversion from the established conventional Kali origin.
    civil_date=ut(float(t))
    assert abs(calendar_jd('0499-03-21T06:57:08','julian')-(c.EPOCH_UT+float(t)))<1/86400
    turns={k:str(F(3600*n,clock.s)) for k,n in tracks.items()}
    # Retaining the exact 499 coordinates, a change of arithmetic origin closes
    # without any physical reset, at arbitrary historical and contemporary dates.
    closure=[]
    for d in [F(0),3577*Y,t-Y,t,t+Y,*[F(j-c.EPOCH_UT) for _,j in ANCHORS]]:
        for k,n in tracks.items():
            a=clock.angle(d,n)
            b=(clock.angle(t,n)+360*(d-t)*n/clock.D)%360
            assert a==b
            closure.append(dict(day_exact=str(d),track=k,closure_deg_exact=str(a-b)))
    # A counterfactual all-zero reset is quantified, never used for prediction.
    reset={k:str((-clock.angle(t,n)+180)%360-180) for k,n in tracks.items()}
    windows=[]
    for year,jd in ANCHORS:
        samples=[]
        for i in range(16):
            at=jd+24*i
            q=clock.state(at-c.EPOCH_UT,'direct')
            state=dict(sun=q['sun'],moon=q['moon'],sun_mean=q['sun_mean'],moon_mean=q['moon_mean'],
                 sun_eq=q['sun_manda'],moon_eq=q['moon_manda'],moon_apsis=q['mandocca'],
                 sun_apsis=c.APOGEE[0],node=q['pata'],moon_beta=latitude(q['moon']-q['pata'],'inverse'),incl=c.INCL[1])
            samples.append(dict(jd=at,native=state))
        windows.append(dict(year=year,jd=jd,samples=samples))
    chronology=dict(year_days_exact=str(Y),year_days=float(Y),elapsed_days_exact=str(t),
        elapsed_solar_years=3600,age_years=23,birth_year_count=3577,
        completed_yuga_years=3*clock.s//4,total_solar_years=3*clock.s//4+3600,
        gregorian_ut=civil_date,julian_ut='0499-03-21T06:57:08',jd=c.EPOCH_UT+float(t),
        elapsed_turns=turns,quarter_week_remainder=str(F(3*clock.D,4)%7),
        elapsed_week_remainder=str((F(3*clock.D,4)+t)%7),
        checkpoints=points,counterfactual_reset_jump_deg=reset,rebase_checks=len(closure),
        rebase_max_error_exact='0')
    log('source_chronology',**chronology)
    for r in closure: log('exact_rebase',**r)
    return dict(chronology=chronology,windows=windows)

def compare(pred,log):
    ev=json.loads((ROOT/'evidence/de441_drift.json').read_text())
    assert ev['anchors']==[list(x) for x in ANCHORS] and ev['spacing_days']==24 and ev['samples_per_anchor']==16
    cache={round(r[0],8):r for r in ev['rows']}
    out=[]
    for w in pred['windows']:
        rows=[]
        for s in w['samples']:
            b=reference(cache[round(s['jd'],8)])
            d=residuals(s['native'],b)
            r=dict(jd=s['jd'],**d)
            rows.append(r);log('reference_sample',year=w['year'],**r)
        e=[r['mean_elongation'] for r in rows]
        m={k:average([r[k] for r in rows]) for k in ('mean_elongation','moon_sun','sun_eq','moon_eq','node_sun','moon_apsis_sun','sun_apsis_sun','sun_mean','moon_mean')}
        leave=[mean(e[:i]+e[i+1:]) for i in range(len(e))]
        row=dict(year=w['year'],jd=w['jd'],count=len(rows),**m,
            arithmetic_mean=mean(e),median=median(e),sample_sd=stdev(e),
            min=min(e),max=max(e),positive=sum(v>0 for v in e),negative=sum(v<0 for v in e),
            leave_one_out_min=min(leave),leave_one_out_max=max(leave),
            block_means=[mean(e[i:i+4]) for i in range(0,len(e),4)],
            max_closure_deg=max(abs(r['closure']) for r in rows))
        if w['year'] in (400,499,600):row['samples']=rows
        out.append(row);log('reference_window',**row)
    ordered=sorted(out,key=lambda r:abs(r['mean_elongation']))
    for rank,r in enumerate(ordered,1):r['rank']=rank
    center=next(r for r in out if r['year']==499)
    # No interpolation across the unsampled exact instant.
    nearest=min(cache.values(),key=lambda r:abs(r[0]-pred['chronology']['jd']))
    info=dict(window_count=len(out),sample_count=sum(r['count'] for r in out),
       nearest_reference_jd=nearest[0],nearest_offset_days=nearest[0]-pred['chronology']['jd'],
       exact_instant_sampled=abs(nearest[0]-pred['chronology']['jd'])<1e-8,
       rank_499=center['rank'],closest_window=ordered[0]['year'],
       bracketing_windows=[499,600],
       source=ev['source'],reference_model=ev['model'])
    log('reference_summary',**info)
    return dict(windows=out,comparison=info)

def run(log):
    frozen=digest();src=sources();cl=Clock(source_counts());p=native(cl,log)
    sha=hashlib.sha256(json.dumps(p,sort_keys=True).encode()).hexdigest()
    log('prediction_frozen',sha256=sha,chronology=p['chronology'],samples=16*len(ANCHORS))
    r=compare(p,log)
    assert frozen==digest()
    return dict(source=src,frozen_sha256=frozen,predictions_sha256=sha,chronology=p['chronology'],
                reference_used_before_predictions=False,observational_initialization=False,observer_locations=False,**r)

if __name__=='__main__':
    with investigation('epoch_499_checkpoint', question='Does the exact 3600-year checkpoint establish a phase reset or calibration epoch?',
            verses=['1.3','1.4','1.5','3.3','3.5','3.10','3.11'],
            units='civil days, exact rational degrees, conventional UT mapping; DE441 vectors reference only',
            model='source-only direct manda, closed rational clock; no observer, fit or initialization') as log:
        print(json.dumps(run(log),indent=2,ensure_ascii=False,allow_nan=False))
