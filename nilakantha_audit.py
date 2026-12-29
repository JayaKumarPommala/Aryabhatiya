"""Nīlakaṇṭha's instantaneous motion and geocentric centre separation.

Re-express his jyā proportions, without changing a single mean track or
source constant. Reference files are opened only after the native hash.
The full spherical separation is a geometric control of his bimbāntara
construction, not a new dynamical equation. Solar cone stays unchanged.
"""
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
from statistics import mean

import canon as c
from aryabhatiya import calendar_jd, delta
from combined_audit import digest
from diagnostics import investigation
from gola import root
from intersection_audit import kind
from kali_state_audit import ROOT, source_counts
from mahabhaskariya_audit import MBClock, MEAN_RATES, APSIS_RATE, karna_rates, phase_gap, geometry
from pattern_audit import jy, aj, QS, QM, latitude
from pata_audit import minimize
from recent_eclipses import ut
from season_clock_audit import AUDIT_PERIODS

BASE='https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/'
KALA=BASE+'AryabhaTIyam_dvitIyo_bhAgaH/'
GOLA=BASE+'AryabhaTIyam_golapAdaH_saTIkaH/'
WITNESSES=[
 ('Kālakriyā, III.22–25 commentary, transcription lines 765–779','जीवाभुक्तिरेव वास्तवी','Instantaneous true motion comprises constant mean motion and the changing arc of bhujāphala. Distance-only karṇabhukti is approximate.',KALA),
 ('III.22–25 commentary, lines 766–779','चन्द्रबाहुफलवर्गशोधित','Divide centre motion times koṭiphala by the square root of the radius-square less the bhujāphala-square; sign from anomaly quadrant.',KALA),
 ('III.22–25 commentary, lines 765–797','एषा गतिः प्रतिक्षणं भिन्नैव','A momentary rate differs from a daily average; interpolation of a chord table is approximate.',KALA),
 ('III.25 closing discussion, line 801','तात्कालिकीकरणेषु वास्तवी भुक्तिरेव ग्राह्या','Use real instantaneous motion for time interpolation, but retain karṇabhukti for disc size and parallax shortcuts.',KALA),
 ('Golapāda, IV.43–44, lines 678–685','शशिग्रहणमध्यस्य पक्षान्ताच्चलनम्','Eclipse middle can depart from exact opposition. The quoted Grahaṇanirṇaya gives a quadrant-signed correction. Its literal multi-step reading remains unverified; test closest approach directly instead.',GOLA),
 ('IV.46 commentary, lines 721–727','अपक्रममण्डलगतिरेव स्फुटगतिः','The true longitude is ecliptic motion already; do not project it a second time from the inclined circle.',GOLA),
 ('IV, subsequent illumination discussion, lines 821–823','बिम्बान्तरसमस्तज्या','Geocentric centre-to-centre chord via the jyā and śara of the longitude separation and latitude; spherical control uses the same native angles.',GOLA),
]
METHODS=('karna','nil_jya','table_slope')
GEOMETRIES=('cone','planar','spherical')
WINDOW=.35

def nil_rate(n):
    """III.22–25 instantaneous bhujāphala arc rate (R-units cancel)."""
    out=[]
    for name,v,g,q in zip(('sun','moon'),MEAN_RATES,
                        (MEAN_RATES[0],MEAN_RATES[1]-APSIS_RATE),(QS,QM)):
        a=n[name+'_anomaly'];b=float(q)*jy(a);k=float(q)*jy(90-a)
        out.append(v-g*k/math.sqrt(c.R*c.R-b*b))
    return tuple(out)

def signed_slope(a):
    """Derivative of the exact inherited piecewise-linear signed jyā table.
    At a table knot take the outgoing cell, not a fictitious smooth derivative."""
    x=math.floor((a%360)/c.STEP)*c.STEP
    return (jy(x+c.STEP)-jy(x))/c.STEP

def table_rate(n):
    out=[]
    for name,v,g,q in zip(('sun','moon'),MEAN_RATES,
                        (MEAN_RATES[0],MEAN_RATES[1]-APSIS_RATE),(QS,QM)):
        a=n[name+'_anomaly'];b=float(q)*jy(a)
        # Select the inverse-jyā cell with direction of motion of |bhujā|.
        # At an exact knot the forward slope is the relevant one.
        direction=math.copysign(1,b or 1)*signed_slope(a)
        inv=abs(aj(b))
        cell=min(90-c.STEP,max(0,math.floor(inv/c.STEP)*c.STEP))
        if direction<0 and inv==cell and cell>0:cell-=c.STEP
        out.append(v-g*float(q)*signed_slope(a)/signed_slope(cell))
    return tuple(out)

def numeric_rate(clock,t):
    # Actual representable day separation avoids an artificial floating error.
    a,b=t-1e-5,t+1e-5
    x,y=clock.state(a,'direct'),clock.state(b,'direct')
    return tuple(delta(y[k]-x[k])/(b-a) for k in ('sun','moon'))

def get_rate(n,method):
    return {'karna':karna_rates,'nil_jya':nil_rate,'table_slope':table_rate}[method](n)

def iterate(clock,k,method,t):
    steps=[];start=t
    for _ in range(32):
        n=clock.state(t,'direct');s,m=get_rate(n,method)
        e=phase_gap(clock,t,k,'direct');nxt=t-e/(m-s)
        steps.append(dict(day=t,gap_deg=e,sun_deg_day=s,moon_deg_day=m,shift_min=(nxt-t)*1440))
        if abs(nxt-t)<1e-9:return dict(day=nxt,steps=steps,one_step_day=start+steps[0]['shift_min']/1440)
        t=nxt
    raise ArithmeticError(('no convergence',k,method,steps))

def spherical(x,b):
    """Stable full chord on a unit sphere, from jyā and śara components.
    Exact trig represents geometry only; J-table remains in planetary state.
    Both b and x are already ecliptic angular coordinates, in degrees.
    """
    x,b=map(math.radians,(x,b))
    y=math.sin(b);z=2*math.sin(b/2)**2+2*math.cos(b)*math.sin(x/2)**2
    X=math.cos(b)*math.sin(x)
    chord=math.hypot(X,y,z)
    return math.degrees(2*math.asin(min(1,chord/2)))*60

def metrics(n,solar,method):
    if solar or method=='cone':
        return geometry(n,solar,'fixed','cone')['gaps']
    q=geometry(n,False,'fixed','chord')
    if method=='planar':return q['gaps']
    sz=q['disc_arcmin'];x=delta(n['moon']-n['sun']-180)
    y=q['beta_deg'];sep=spherical(x,y)
    return dict(outer=sep-(sz['moon']+sz['shadow'])/2,inner=sep-(sz['shadow']-sz['moon'])/2)

def classify(clock,k,t,method):
    solar=k%2==0
    @lru_cache(None)
    def q(d):return metrics(clock.state(d,'direct'),solar,method)
    minima={}
    for edge in q(t):
        g,v=minimize(lambda day:q(day)[edge],t)
        r=dict(gap=g,day=v,shift_min=(v-t)*1440)
        if not solar and g<0:
            a=root(lambda day:q(day)[edge],t-WINDOW,v)
            b=root(lambda day:q(day)[edge],v,t+WINDOW)
            r.update(first_day=a,last_day=b,duration_min=(b-a)*1440)
        minima[edge]=r
    return dict(kind=kind({e:v['gap'] for e,v in minima.items()},solar),
                units='yojana' if solar or method=='cone' else 'arcmin',minima=minima)

def native(clock,log):
    periods={}
    for period,(start,end) in AUDIT_PERIODS.items():
        lo,hi=(calendar_jd(v)-c.EPOCH_UT for v in (start,end))
        ks=[k for k in range(int(lo/float(clock.H))-1,int(hi/float(clock.H))+2)
            if lo<=clock.phase(k,'direct')[0]<hi]
        rows=[]
        for k in ks:
            t,err=clock.phase(k,'direct');n=clock.state(t,'direct')
            nr=numeric_rate(clock,t)
            rr={}
            for method in METHODS:
                rate=get_rate(n,method);q=iterate(clock,k,method,math.floor(float(k*clock.H)))
                q.update(rate_deg_day=rate,numeric_error_deg_day=[a-b for a,b in zip(rate,nr)],
                         root_error_s=(q['day']-t)*86400,one_step_error_min=(q['one_step_day']-t)*1440)
                rr[method]=q
            gg={method:classify(clock,k,t,method) for method in GEOMETRIES}
            r=dict(k=k,body='LE' if k%2 else 'SE',day=t,ut=ut(t),phase_error_deg=err,
                   state=n,numeric_rate_deg_day=nr,rates=rr,geometry=gg)
            # Centre separation minimum: independent of disc-radius variation.
            # For lunar eclipses only; solar greatest is a global cone result.
            if k%2:
                def sep(d,method):
                    s=clock.state(d,'direct');x=delta(s['moon']-s['sun']-180);b=latitude(s['moon']-s['pata'],'inverse')
                    return spherical(x,b) if method=='spherical' else math.hypot(x,b)*60
                r['centre_minima']={}
                for method in ('planar','spherical'):
                    sep0,v=minimize(lambda d:sep(d,method),t)
                    r['centre_minima'][method]=dict(separation_arcmin=sep0,day=v,shift_min=(v-t)*1440)
            log('native_phase',period=period,**r);rows.append(r)
        periods[period]=rows
    return periods

def compare(periods,log):
    cases=[];summaries={}
    for period,rows in periods.items():
        data=json.loads((ROOT/('evidence/nasa_'+period+'.json')).read_text())
        for r,p in zip(rows,data['phases'],strict=True):
            day=calendar_jd(p['ut'])-c.EPOCH_UT
            assert r['body']==p['body'] and abs(day-r['day'])<1
            n=p.get('nasa') or next((e for e in data['eclipses'] if e['id'][:2]==r['body']
                                      and abs(calendar_jd(e['td'])-calendar_jd(p['ut']))<1),None)
            r.update(period=period,reference_phase=p['ut'],reference_id=n['id'] if n else '',
                     expected=n['kind'] if n else 'none',phase_residual_min=(r['day']-day)*1440)
            if r['geometry']['cone']['kind']!=r['expected'] or any(g['kind']!=r['geometry']['cone']['kind'] for g in r['geometry'].values()):
                cases.append(r)
            log('reference_comparison',period=period,k=r['k'],expected=r['expected'],id=r['reference_id'],
                phase_residual_min=r['phase_residual_min'],classes={k:v['kind'] for k,v in r['geometry'].items()})
    all_rows=[r for rows in periods.values() for r in rows]
    for p,rows in (*periods.items(),('all',all_rows)):
        s={}
        for method in GEOMETRIES:
            x=Counter('match' if r['geometry'][method]['kind']==r['expected'] else
                'miss' if r['geometry'][method]['kind']=='none' else 'extra' if r['expected']=='none' else 'type' for r in rows)
            s[method]=dict(count=len(rows),matches=x['match'],miss=x['miss'],extra=x['extra'],wrong_type=x['type'],
                changed=sum(r['geometry'][method]['kind']!=r['geometry']['cone']['kind'] for r in rows))
        lunar=[r for r in rows if r['body']=='LE']
        contacts=[(r['geometry']['planar']['minima'][e],r['geometry']['spherical']['minima'][e]) for r in lunar for e in ('outer','inner')]
        s['rate']={m:dict(max_error_deg_day=max(abs(v) for r in rows for v in r['rates'][m]['numeric_error_deg_day']),
                          max_root_error_s=max(abs(r['rates'][m]['root_error_s']) for r in rows),
                          max_one_step_error_min=max(abs(r['rates'][m]['one_step_error_min']) for r in rows),
                          max_iterations=max(len(r['rates'][m]['steps']) for r in rows)) for m in METHODS}
        s['lunar']=dict(count=len(lunar),
            max_min_gap_difference_arcmin=max(abs(a['gap']-b['gap']) for a,b in contacts),
            max_duration_difference_s=max((abs(a['duration_min']-b['duration_min'])*60 for a,b in contacts if 'duration_min' in a and 'duration_min' in b),default=0),
            max_peak_shift_min=max(abs(r['centre_minima']['spherical']['shift_min']) for r in lunar),
            max_peak_shift_eclipse_min=max((abs(r['centre_minima']['spherical']['shift_min']) for r in lunar if r['geometry']['spherical']['kind']!='none'),default=0))
        s['phase']=dict(early=sum(r['phase_residual_min']<0 for r in rows),mae_min=mean(abs(r['phase_residual_min']) for r in rows))
        summaries[p]=s
    log('summary',summaries=summaries)
    return dict(periods=periods,cases=cases,summaries=summaries)

def cycle_closure(log):
    """Integrate the actual table derivative of the manda equation over
    every linear interpolation interval, including inverse-jyā cell breaks.
    Source's two components: mean advance and bounded equation. No fit.
    """
    checks=[]
    for name,v,g,q in zip(('sun','moon'),MEAN_RATES,
                        (MEAN_RATES[0],MEAN_RATES[1]-APSIS_RATE),(QS,QM)):
        q=float(q);breaks=[i*c.STEP for i in range(round(360/c.STEP)+1)]
        knots=[jy(i*c.STEP) for i in range(round(90/c.STEP)+1)]
        knots=sorted(set(knots+[-v for v in knots]))
        points=set(breaks)
        for a,b in zip(breaks,breaks[1:]):
            y,z=q*jy(a),q*jy(b)
            if y==z:continue
            for n in knots:
                if min(y,z)<n<max(y,z):points.add(a+(b-a)*(n-y)/(z-y))
        points=sorted(points)
        terms=[]
        for a,b in zip(points,points[1:]):
            k=(a+b)/2
            st={name+'_anomaly':k,('moon' if name=='sun' else 'sun')+'_anomaly':0.0}
            r=table_rate(st)[name=='moon']
            dt=(b-a)/g
            terms.append((r-v)*dt)
        residual=math.fsum(terms)
        actual=-aj(q*jy(360))+aj(q*jy(0))
        row=dict(body=name,intervals=len(terms),anomaly_period_days=360/g,
                 signed_integral_deg=residual,endpoint_difference_deg=actual,closure_deg=residual-actual,
                 positive_integral_deg=math.fsum(x for x in terms if x>0),
                 negative_integral_deg=math.fsum(x for x in terms if x<0))
        assert abs(residual-actual)<1e-10
        log('manda_cycle_closure',**row);checks.append(row)
    return checks

def run(log):
    freeze=digest();clock=MBClock(source_counts())
    rows=native(clock,log)
    closures=cycle_closure(log)
    sha=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
    log('prediction_freeze',sha256=sha,phases=sum(map(len,rows.values())))
    result=compare(rows,log)
    assert freeze==digest()
    return dict(source=dict(witnesses=WITNESSES),methods=METHODS,geometries=GEOMETRIES,
                cycle_closure=closures,frozen_sha256=freeze,predictions_sha256=sha,constants_unchanged=True,
                observational_initialization=False,observer_locations=False,
                reference_used_before_predictions=False,**result)

if __name__=='__main__':
    with investigation('nilakantha_instantaneous_gati_bimbantara',
        question='Can instantaneous rate and spherical centre separation repair the frozen eclipse model?',
        verses=['AB III.22–25, IV.43–44, IV.46','Nīlakaṇṭha Kālakriyā and Golapāda'],
        units='Kali civil days; degrees/day; arcminutes; yojanas; frozen UT conversion',
        model='direct ABH_ROOT, exact table derivative control, spherical centre geometry; no modern initialization') as log:
        print(json.dumps(run(log),ensure_ascii=False,allow_nan=False,separators=(',',':')))
