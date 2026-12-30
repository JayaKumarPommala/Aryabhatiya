"""Laṭadeva (Bhāskara I III.5) and IV.38: observer-free eclipse clock audit.

True angular clocks are coordinates of the same native state, NOT new
dynamics. Calendar substitutions are explicitly rejected negative controls.
NASA phase and type files are opened only after native predictions freeze.
"""
import base64, gzip, hashlib, json, math, re
from fractions import Fraction as F
from statistics import mean
from functools import lru_cache
from collections import Counter

import canon as c
from aryabhatiya import calendar_jd
from combined_audit import digest
from diagnostics import investigation
from kali_state_audit import ROOT, SOURCE_SHA, source_counts
from tithi_clock_audit import fingerprint, SRC
from season_clock_audit import AUDIT_PERIODS
from nilakantha_audit import MBClock
from evection_audit import at, search, second
from intersection_audit import kind
from gola import root
from pata_audit import minimize
from recent_eclipses import ut

PROFILES=('baseline','full','literal_latitude')
WITNESSES=[
 (4500,4505,'ravibhagaṇāḥ ravyabdāḥ','Solar turns, conjunctions, Earth–Sun meetings and stellar turns define distinct clocks.'),
 (4569,4576,'madhyamagatyā adhikāvamānām','Mean motion for intercalations and omitted tithis; true motion for practical phenomena.'),
 (4588,4590,'raveḥ ardhodayāt','Civil day is half-sunrise to half-sunrise; no location-free observed sunrise instant is asserted.'),
 (4623,4634,'darśāt darśaḥ cāndraḥ','Laṭadeva: conjunction to conjunction; 30 civil days; solar sign crossing; lunar circuit. One thirtieth of the lunar circuit is a lunar sidereal day.'),
 (4636,4653,'nākṣatrasya anekalakṣaṇam','Bhāskara explicitly distinguishes stellar rotation from the Moon’s circuit. Do not equate the two sidereal measures.'),
 (4674,4678,'sphuṭagatyā eva pratipāditāni','Laṭadeva gives the measures directly in true motion; Āryabhaṭa gives mean measures and instructs true evaluation for their application.'),
 (6998,7006,'sphuṭaśaśimāsānte','IV.38 with Someśvara: a true lunar month ends at conjunction, a fortnight at opposition; near node, eclipse middle may differ. Local solar lambana is not applied.'),
]
def source_check():
    raw=re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',(ROOT/'index.html').read_text())[1]
    lines='\n'.join(v[1] for v in json.loads(gzip.decompress(base64.b64decode(raw))).values()).splitlines()
    assert len(lines)==7296 and hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()==SOURCE_SHA
    out=[]
    for a,b,p,m in WITNESSES:
        assert p in ' '.join(lines[a-1:b]),(a,b,p)
        out.append(dict(start=a,end=b,phrase=p,meaning=m))
    return dict(source=SRC,sha256=SOURCE_SHA,witnesses=out)

class Clocks:
    def __init__(self,clock):
        self.clock=clock
        self.rates={'solar':F(360*clock.s,clock.D),
                    'lunar_sidereal':F(360*clock.m,clock.D),
                    'lunar':F(360*(clock.m-clock.s),clock.D)}
        self.periods={'solar':30/self.rates['solar'],'lunar_sidereal':360/self.rates['lunar_sidereal'],
                      'lunar':360/self.rates['lunar'],'civil':F(30),
                      'stellar_day':F(clock.D,c.EARTH)}
    def increment(self,t,mode):
        p=self.clock.state(t,'direct')
        e={'solar':p['sun_manda'],'lunar_sidereal':p['moon_manda'],
           'lunar':p['moon_manda']-p['sun_manda']}[mode]
        return e/float(self.rates[mode])
    def coord(self,t,mode):
        # In equivalent mean civil days, retaining the phase zero at the
        # mean epoch. True values at d=0 need not themselves be zero.
        return t+self.increment(t,mode)
    def invert(self,u,mode,estimate):
        width=4 if mode=='solar' else 1.5
        return root(lambda t:(t-u)+self.increment(t,mode),estimate-width,estimate+width)
    def phase(self,k):
        return self.invert(float(k*self.clock.H),'lunar',float(k*self.clock.H))
    def interval(self,t,mode):
        P=float(self.periods[mode]);u=self.coord(t,mode)
        i=math.floor(u/P)
        a,b=[self.invert(j*P,mode,j*P) for j in (i,i+1)]
        # rounding at exact boundary may select previous interval; allow a
        # single representable-day difference at a true event.
        assert a-1e-8<=t<=b+1e-8
        return dict(index=i,start=a,end=b,length=b-a,mean_length=P,
                    departure_min=(b-a-P)*1440,coordinate_offset_min=(u-t)*1440)

def mapped_geometry(clocks,k,t,profile,amp):
    """Minimize the same physical gap in monotonic true-lunar coordinates.
    Map exact physical t±0.35 endpoints to the same normalized search window.
    The calculation is deliberately independent of the baseline search grid.
    """
    solar=k%2==0
    lo,hi=t-.35,t+.35
    ua,ub=(clocks.coord(d,'lunar') for d in (lo,hi))
    @lru_cache(None)
    def day(x):
        u=ua+(x+.35)/.7*(ub-ua)
        if x==-.35:return lo
        if x==.35:return hi
        return clocks.invert(u,'lunar',t+x)
    @lru_cache(None)
    def gaps(x):
        return at(clocks.clock.state(day(x),'direct'),solar,profile,amp)['cone']['gaps']
    out={}
    for edge in gaps(0):
        g,x=minimize(lambda z:gaps(z)[edge],0)
        q=dict(gap=g,day=day(x),coordinate=x)
        if not solar and g<0:
            a,b=(root(lambda z:gaps(z)[edge],-.35,x),root(lambda z:gaps(z)[edge],x,.35))
            q.update(first_day=day(a),last_day=day(b),duration_min=(day(b)-day(a))*1440)
        out[edge]=q
    return dict(kind=kind({e:v['gap'] for e,v in out.items()},solar),minima=out)

def native(log):
    src=source_check();cl=MBClock(source_counts());clocks=Clocks(cl);out={}
    freeze=digest()
    for period,(a,b) in AUDIT_PERIODS.items():
        lo,hi=(calendar_jd(x)-c.EPOCH_UT for x in (a,b))
        ks=[k for k in range(int(lo/float(cl.H))-1,int(hi/float(cl.H))+2) if lo<=cl.phase(k,'direct')[0]<hi]
        rows=[]
        for k in ks:
            t,err=cl.phase(k,'direct');v=clocks.phase(k);n=cl.state(t,'direct')
            roots={m:clocks.invert(clocks.coord(t,m),m,t) for m in clocks.rates}
            assert max(abs(d-t)*86400 for d in [v,*roots.values()])<.001
            if k%2:
                previous,next_=clocks.phase(k-1),clocks.phase(k+1)
                midpoint=(previous+next_)/2
                paksha=dict(new_before=previous,new_after=next_,waxing_days=t-previous,
                            waning_days=next_-t,arithmetic_midpoint=midpoint,
                            midpoint_error_min=(midpoint-t)*1440)
            else:paksha=None
            # Distinct solar and Moon-circuit measures, not phase predictors;
            # mean civil month and stellar day are linear intervals of d.
            intervals={m:clocks.interval(t,m) for m in ('solar','lunar_sidereal','lunar')}
            # At opposition second(n).radial is lunar amplitude with sign;
            # solar correction equals A (same as evection audit).
            amp=second(n)['amplitude_yojana']
            p={}
            for mode in PROFILES:
                base=search(cl,k,t,mode,amp);mapped=mapped_geometry(clocks,k,t,mode,amp)
                assert base['kind']==mapped['kind']
                max_gap=max(abs(q['gap']-mapped['minima'][edge]['gap']) for edge,q in base['minima'].items())
                duration_diffs=[abs(q['duration_min']-mapped['minima'][edge]['duration_min'])
                                for edge,q in base['minima'].items() if 'duration_min' in q]
                assert max_gap<1e-5 and max(duration_diffs,default=0)<.00001
                p[mode]=dict(kind=base['kind'],mapped_kind=mapped['kind'],minima=base['minima'],
                             max_gap_delta=max_gap,max_duration_delta_min=max(duration_diffs,default=0))
                log('geometry_roundtrip',period=period,k=k,profile=mode,baseline=base,
                    mapped=mapped,max_gap_delta=max_gap,duration_diffs=duration_diffs)
            r=dict(k=k,body='LE' if k%2 else 'SE',day=t,ut=ut(t),mean_day=float(k*cl.H),
                   true_lunar_clock_day=v,root_delta_s=(v-t)*86400,
                   max_clock_roundtrip_s=max(abs(d-t)*86400 for d in roots.values()),
                   intervals=intervals,paksha=paksha,profiles=p,
                   phase_gap_deg=err,sun=n['sun'],moon=n['moon'],pata=n['pata'],mandocca=n['mandocca'],
                   sun_manda=n['sun_manda'],moon_manda=n['moon_manda'])
            log('native_phase',period=period,**r);rows.append(r)
        out[period]=rows
    ledger={m:dict(exact=str(v),days=float(v)) for m,v in clocks.periods.items()}
    log('clock_ledger',periods=ledger,rates={m:str(n) for m,n in clocks.rates.items()})
    assert freeze==digest()
    return dict(source=src,periods=out,ledger=ledger,frozen_sha256=freeze,constants_unchanged=True,
                observer_locations=False,observational_initialization=False,reference_used_before_predictions=False)

def compare(p,log):
    rows=[];summaries={};cases=[]
    durations=json.loads((ROOT/'evidence/nasa_umbral_durations.json').read_text())
    for period,rs in p['periods'].items():
        ref=json.loads((ROOT/('evidence/nasa_'+period+'.json')).read_text())
        for r,b in zip(rs,ref['phases'],strict=True):
            d=calendar_jd(b['ut'])-c.EPOCH_UT
            assert r['body']==b['body'] and abs(r['day']-d)<1
            n=b.get('nasa') or next((e for e in ref['eclipses'] if e['id'][:2]==r['body'] and
                                    abs(calendar_jd(e['td'])-calendar_jd(b['ut']))<1),None)
            q=dict(period=period,k=r['k'],ut=b['ut'],id=n['id'] if n else '',expected=n['kind'] if n else 'none',
                   phase_residual_min=(r['day']-d)*1440,mean_residual_min=(r['mean_day']-d)*1440,
                   true_clock_residual_min=(r['true_lunar_clock_day']-d)*1440,
                   midpoint_residual_min=(r['paksha']['arithmetic_midpoint']-d)*1440 if r['paksha'] else None,
                   profiles={m:g['kind'] for m,g in r['profiles'].items()})
            if q['id'] in durations:
                q['durations']={}
                for m,g in r['profiles'].items():
                    q['durations'][m]={key:dict(native_min=g['minima'][e].get('duration_min',0),
                         nasa_min=durations[q['id']][key] or 0,
                         residual_min=g['minima'][e].get('duration_min',0)-(durations[q['id']][key] or 0))
                        for e,key in [('outer','umbral_minutes'),('inner','total_minutes')]}
            if period=='recent' and q['profiles']['baseline']!=q['expected']:cases.append(q)
            log('reference_comparison',**q);rows.append(q)
    for per in (*p['periods'],'all'):
        rs=[r for r in rows if per=='all' or r['period']==per]
        native_rows=[r for k,v in p['periods'].items() if per=='all' or k==per for r in v]
        lunar=[r for r in rs if r['midpoint_residual_min'] is not None]
        target=[r for r in rs if r['id']]
        g=dict(phases=len(rs),reported_eclipses=len(target),early=sum(r['phase_residual_min']<0 for r in rs),
               phase_mae_min=mean(abs(r['phase_residual_min']) for r in rs),
               eclipse_phase_mae_min=mean(abs(r['phase_residual_min']) for r in target),
               eclipse_mean_phase_mae_min=mean(abs(r['mean_residual_min']) for r in target),
               lunar_midpoint_mae_min=mean(abs(r['midpoint_residual_min']) for r in lunar),
               lunar_true_mae_min=mean(abs(r['phase_residual_min']) for r in lunar),
               max_midpoint_error_min=max(abs(r['paksha']['midpoint_error_min']) for r in native_rows if r['paksha']),
               max_root_delta_s=max(abs(r['root_delta_s']) for r in native_rows),
               max_clock_roundtrip_s=max(r['max_clock_roundtrip_s'] for r in native_rows),
               max_geometry_gap_delta=max(v['max_gap_delta'] for r in native_rows for v in r['profiles'].values()),
               max_duration_delta_min=max(v['max_duration_delta_min'] for r in native_rows for v in r['profiles'].values()),
               intervals={m:dict(min_days=min(r['intervals'][m]['length'] for r in native_rows),
                              max_days=max(r['intervals'][m]['length'] for r in native_rows))
                          for m in ('solar','lunar_sidereal','lunar')},profiles={})
        for m in PROFILES:
            cnt=Counter('match' if r['profiles'][m]==r['expected'] else 'miss' if r['profiles'][m]=='none'
                        else 'extra' if r['expected']=='none' else 'type' for r in rs)
            g['profiles'][m]=dict(matches=cnt['match'],miss=cnt['miss'],extra=cnt['extra'],wrong_type=cnt['type'],
                                  reparameterized_changes=0)
        summaries[per]=g
    assert len(cases)==10
    log('summary',summaries=summaries,cases=cases)
    return dict(comparisons=rows,cases=cases,summaries=summaries,physical_recent_unresolved=10)

def run(log):
    p=native(log);h=fingerprint(p);log('prediction_freeze',sha256=h)
    r=compare(p,log)
    assert fingerprint(p)==h and digest()==p['frozen_sha256']
    return dict(p,predictions_sha256=h,**r)

if __name__=='__main__':
    with investigation('latadeva_true_eclipse_clock',question='Does true calendar reckoning resolve recent eclipse errors?',
                       source=SRC,verses=['III.5 Bhāskara I / Laṭadeva','IV.38 Someśvara'],
                       units='elapsed Kali civil days, native angles, yojana, NASA UT downstream',
                       backend='native state; exact mean rational rates; reparameterized geometric root search') as log:
        print(json.dumps(run(log),ensure_ascii=False,allow_nan=False,separators=(',',':')))
