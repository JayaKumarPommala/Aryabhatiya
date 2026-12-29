"""Commentarial śakābda/dhruva and recurrent bhujāntara.

Original ABH_ROOT remains unchanged. Historical coefficients are evaluated
only to explain a transmitted checkpoint, never to initialize a prediction.
No observer. Native numerical controls invert a time *coordinate*, not
perform a local horizon calculation. NASA comparison follows native hash.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import hashlib
import json
import math
from statistics import mean
from collections import Counter

import canon as c
from aryabhatiya import calendar_jd, delta
from combined_audit import digest
from diagnostics import investigation
from kali_state_audit import ROOT, source_counts
from mahabhaskariya_audit import MBClock, geometry, phase_gap
from intersection_audit import kind
from pata_audit import minimize
from recent_eclipses import ut
from season_clock_audit import AUDIT_PERIODS

BASE='https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/'
WITNESSES=[
    ('IV.1 commentary, prak. 08.11–14, 80–82','दृष्ट्या भिद्यन्ते','Computed and observed positions differ even after ordinary corrections; further saṃskāras are quoted.',BASE+'08/'),
    ('Haridatta, quoted in IV.1 commentary','वाग्भावोनाच्छकाब्दाद्','Compute differences from elapsed Śaka 444; this is a later secular correction, not an ABH_ROOT constant.', 'https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/ocr/1621529/199'),
    ('IV.7 commentary (08 lines 35–40)','अतोऽत्राविशेषकर्म कार्यम्','Repeat bhujāntara until no difference; the omitted repetition was considered small.',BASE+'08/'),
    ('Siddhāntadīpikā, after V.77, v.3','प्रत्यक्षकालस्तेषु प्राग्गणितानीतकालतः','Observed times were earlier than computed times in the author’s own historical calculation.',BASE+'13/'),
    ('Siddhāntadīpikā vv.5–7','विशेषोऽयं दृष्टिसाम्यसिद्ध्ये','Moon retains 4/5 of śāka correction, node 11/12, apogee the whole; Sun excluded. For agreement with observation.',BASE+'13/'),
    ('Siddhāntadīpikā vv.87–91','द्युगणे व्योमशून्याद्रिचन्द्रेषुरसभूमिते','Day 1,651,700: Aries Sun 15′, Aquarius Moon 4°6′, Cancer apsis 9°57′, Leo node 23°55′.',BASE+'13/'),
    ('Siddhāntadīpikā vv.93–95','कालान्तरे तु संस्कारश्चिन्त्यताम्','Reconsider the correction at later times; no universal assurance.',BASE+'13/')
]
# Independent kāṭapayādi decoding: only pronounced consonant-vowel syllables.
# A conjunct contributes the last consonant that bears the vowel.
KA=dict(zip('k kh g gh ṅ c ch j jh ñ'.split(),(1,2,3,4,5,6,7,8,9,0)))
KA.update(zip('ṭ ṭh ḍ ḍh ṇ t th d dh n'.split(),(1,2,3,4,5,6,7,8,9,0)))
KA.update(zip('p ph b bh m'.split(),(1,2,3,4,5)))
KA.update(zip('y r l v ś ṣ s h'.split(),(1,2,3,4,5,6,7,8)))
def kata(s):
    return sum(KA[x]*10**i for i,x in enumerate(s.split()))

def historical(clock,log):
    # Translated source-book and independent Shukla apparatus support these
    # segmentations; the Sanskrit edition transcription has OCR defects.
    anchor=kata('v bh v')
    words=(('dh n','m d'),('ś t','v l y'),('l y','r g'))
    ratios=[F(-kata(n),kata(d)) for n,d in words]
    factors=[F(4,5),F(1),F(11,12)]
    readings=[F(15,60),F(300+4)+F(6,60),F(90+9)+F(57,60),F(120+23)+F(55,60)]
    day=1651700
    solar_years=F(day*clock.s,clock.D)
    # Elapsed Śaka begins at Kali 3179; retain the neighboring label as a
    # calendar-convention control, not as an optimized historical parameter.
    elapsed_saka=solar_years//1-3179
    assert elapsed_saka==1343
    rows=[]
    for name,n,read,rate,factor in zip(('Sun','Moon','MoonApsis','MoonNode'),
        (clock.s,clock.m,clock.a,clock.p),readings,[F(0)]+ratios,[F(1)]+factors):
        native=clock.angle(day,n)
        dx=(read-native+180)%360-180
        a=[]
        for saka in (1342,1343):
            old=rate*(saka-anchor)
            new=old*factor
            err=dx*60-new
            a.append(dict(saka=saka,years_from_anchor=saka-anchor,haridatta_arcmin=float(old),
                paramesvara_arcmin=float(new),witness_minus_haridatta_arcsec=float((dx*60-old)*60),
                reconstructed_deg=float((native+new/60)%360),witness_minus_arithmetic_arcsec=float(err*60),
                rounded_match=abs(err)<=F(1,2)))
        # Independent clock-only hypothesis: a common time translation would
        # have to give the same equivalent residual for EVERY mean track.
        equivalent_days=dx/F(360*n,clock.D)
        r=dict(body=name,native_deg=float(native),witness_deg=float(read),
            required_arcmin=float(dx*60),annual_arcmin=str(rate),factor=str(factor),
            effective_delta_revolutions_per_yuga=str(rate*factor*F(c.SUN,21600)),
            equivalent_time_days=float(equivalent_days),years=a)
        log('historical_checkpoint_comparison',day=day,**r)
        rows.append(r)
    # Historical arithmetic only; not installed into any phase/geometry call.
    dated=dict(day=day,ut=ut(day),anchor_saka=anchor,solar_years_exact=str(solar_years),
        elapsed_saka=elapsed_saka,saka_origin_kali_year=3179,rows=rows,
        years=[dict(saka=y,rounded_matches=sum(r['years'][i]['rounded_match'] for r in rows),
            max_abs_arcsec=max(abs(r['years'][i]['witness_minus_arithmetic_arcsec']) for r in rows))
            for i,y in enumerate((1342,1343))],
        equivalent_days_spread=max(r['equivalent_time_days'] for r in rows)-min(r['equivalent_time_days'] for r in rows))
    log('historical_checkpoint_summary',**dated)
    return dated

CLOCKS=('mean','once_civil','repeat_civil','once_star','repeat_star')
MODES=('direct','jya')
PROFILES=tuple(a+'/'+b for a,b in product(MODES,CLOCKS))

def clock_map(clock,x,mode,method,trace=False):
    """Read IV.7 as fractional mean-day change common to every mean track.
    Source main denominator = 360 deg (21600 prāṇas). Its discussion of
    sidereal-circle vs ahorātra allows the 360+nSun sensitivity comparator.
    This is a coordinate map, NOT a claim to compute physical sunrise.
    """
    if method=='mean':return x,[]
    divisor=F(360) if method.endswith('civil') else F(360*clock.data['earth'],clock.D)
    t=x;steps=[]
    for i in range(16):
        e=clock.state(t,mode)['sun_manda']
        nxt=x+e/float(divisor)
        if trace:steps.append(dict(step=i,at_day=t,solar_manda_deg=e,divisor_deg_day=float(divisor),next_day=nxt))
        if method.startswith('once') or abs(nxt-t)<1e-9:
            return nxt,steps
        t=nxt
    raise ArithmeticError((x,mode,method,'bhujāntara not converged'))

def transformed_phase(clock,k,mode,method):
    center=float(k*clock.H)
    def f(x):return phase_gap(clock,clock_map(clock,x,mode,method)[0],k,mode)
    a,b=center-1.5,center+1.5
    assert f(a)<0<f(b)
    for _ in range(52):
        mid=(a+b)/2
        if mid==a or mid==b:break
        if f(mid)<0:a=mid
        else:b=mid
    x=min((a,b),key=lambda v:abs(f(v)))
    t,steps=clock_map(clock,x,mode,method,True)
    return x,t,steps

def prediction(clock,k,mode,method,log,period):
    x,t,steps=transformed_phase(clock,k,mode,method)
    native,err=clock.phase(k,mode)
    solar=k%2==0
    # Same source trajectory, evaluate the full existing cone gaps in the
    # new coordinate, not simply re-label previous classes.
    @lru_cache(None)
    def q(u):
        v=clock_map(clock,u,mode,method)[0]
        return geometry(clock.state(v,mode),solar,'fixed','cone')
    gaps={}
    for edge in q(x)['gaps']:
        g,u=minimize(lambda u:q(u)['gaps'][edge],x)
        gaps[edge]=g
    n=clock.state(t,mode)
    row=dict(nominal_day=x,day=t,ut=ut(t),kind=kind(gaps,solar),gaps=gaps,
        phase_residual_deg=phase_gap(clock,t,k,mode),physical_root_error_s=(t-native)*86400,
        coordinate_shift_min=(t-x)*1440,sun_manda_deg=n['sun_manda'],
        node_deg=n['pata'],apsis_deg=n['mandocca'])
    log('bhujantara_phase',period=period,k=k,mode=mode,method=method,steps=steps,**row)
    return row

def native(clock,log):
    out={}
    for period,(start,end) in AUDIT_PERIODS.items():
        lo,hi=(calendar_jd(d)-c.EPOCH_UT for d in (start,end))
        ks=[k for k in range(int(lo/float(clock.H))-1,int(hi/float(clock.H))+2)
            if lo<=clock.phase(k,'direct')[0]<hi]
        rows=[]
        for k in ks:
            p={mode+'/'+method:prediction(clock,k,mode,method,log,period)
                for mode,method in product(MODES,CLOCKS)}
            rows.append(dict(k=k,body='LE' if k%2 else 'SE',profiles=p))
        out[period]=rows
    # Directly telescope the finite-difference day-length correction from
    # Kali zero to endpoints; for any daily increment, only boundary values
    # survive, not accumulated per-day E. Numerical long loop for a full year.
    closures=[]
    for mode,method in product(MODES,CLOCKS[1:]):
        for start in (0,1651700,1872224):
            d=[clock_map(clock,t,mode,method)[0]-t for t in range(start,start+367)]
            residual=math.fsum(b-a for a,b in zip(d,d[1:]))-(d[-1]-d[0])
            r=dict(mode=mode,method=method,start=start,days=366,
                cumulative_min=(d[-1]-d[0])*1440,max_daily_delta_min=max(abs(b-a)*1440 for a,b in zip(d,d[1:])),
                closure_s=residual*86400)
            log('dawn_telescoping',**r);closures.append(r)
    return out,closures

def compare(rows,log):
    cases=[];summaries={};all_rows=[]
    for period,rr in rows.items():
        data=json.loads((ROOT/('evidence/nasa_'+period+'.json')).read_text())
        for r,p in zip(rr,data['phases'],strict=True):
            day=calendar_jd(p['ut'])-c.EPOCH_UT
            assert r['body']==p['body'] and abs(day-r['profiles']['direct/mean']['day'])<1
            n=p.get('nasa') or next((e for e in data['eclipses'] if e['id'][:2]==r['body']
                                      and abs(calendar_jd(e['td'])-calendar_jd(p['ut']))<1),None)
            r.update(period=period,reference_phase=p['ut'],reference_id=n['id'] if n else '',expected=n['kind'] if n else 'none')
            for q in r['profiles'].values():
                q['residual_min']=(q['day']-day)*1440
                q['match']=q['kind']==r['expected']
            if not r['profiles']['direct/mean']['match'] or any(q['kind']!=r['profiles']['direct/mean']['kind'] for q in r['profiles'].values()):
                cases.append(r)
            log('reference_comparison',**r);all_rows.append(r)
    for period,rr in (*rows.items(),('all',all_rows)):
        summaries[period]={}
        for profile in PROFILES:
            ps=[r['profiles'][profile] for r in rr]
            s=Counter('match' if q['match'] else 'miss' if q['kind']=='none' else 'extra' if r['expected']=='none' else 'type' for r,q in zip(rr,ps))
            summaries[period][profile]=dict(count=len(rr),matches=s['match'],miss=s['miss'],extra=s['extra'],wrong_type=s['type'],
                phase_mae_min=mean(abs(q['residual_min']) for q in ps),early=sum(q['residual_min']<0 for q in ps),
                max_coordinate_shift_min=max(abs(q['coordinate_shift_min']) for q in ps),
                max_physical_error_s=max(abs(q['physical_root_error_s']) for q in ps),
                improved=sum(not r['profiles']['direct/mean']['match'] and q['match'] for r,q in zip(rr,ps)),
                regressed=sum(r['profiles']['direct/mean']['match'] and not q['match'] for r,q in zip(rr,ps)))
    log('summary',summaries=summaries)
    return dict(periods=rows,cases=cases,summaries=summaries)

def run(log):
    freeze=digest();clock=MBClock(source_counts())
    rows,closure=native(clock,log)
    sha=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
    log('prediction_freeze',sha256=sha,profiles=PROFILES,phases=sum(map(len,rows.values())))
    historical_comparison=historical(clock,log)
    report=compare(rows,log)
    assert freeze==digest()
    return dict(source=dict(witnesses=WITNESSES),profiles=PROFILES,
                historical=historical_comparison,clock_closure=closure,predictions_sha256=sha,
                frozen_sha256=freeze,constants_unchanged=True,observer_locations=False,
                observational_initialization=False,historical_correction_applied=False,
                reference_used_before_predictions=False,**report)

if __name__=='__main__':
    with investigation('govindasvamin_samskara_dhruva_bhujantara',
        question='Can source-only corrections eliminate remaining eclipse discrepancies?',
        verses=['MB IV.1,7 commentary','Siddhāntadīpikā after V.77 vv.2–7,87–95','AB I.3–5, III.25'],
        units='Kali civil day, arcminute, arcsecond, yojana; UT from frozen origin',
        model='historical arithmetic witness only; independent coordinate replay, no modern initialization') as log:
        print(json.dumps(run(log),ensure_ascii=False,allow_nan=False,separators=(',',':')))
