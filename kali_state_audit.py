"""Source-only Kali state and eclipse transfer audit (no reinitialization).

The forward pass takes just the verified Sanskrit count ledger and fixed
calendar conversion. No modern positions, reference clocks, contact data,
observer coordinates or observational inverse are read by it. Compare only
after the complete prediction ledger is hashed. Preserve every mismatch.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
import base64
import gzip
import hashlib
import json
import math
from pathlib import Path
import re

import canon as c
from aryabhatiya import calendar_jd, circle, delta, track
from combined_audit import angle_from_triangle, digest
from diagnostics import investigation
from intersection_audit import bands, allowed_shifts, cone_geometry, kind
from pattern_audit import jy, aj, correction, karna, latitude, QS, QM, MR, SR
from pata_audit import minimize
from recent_eclipses import ut

ROOT = Path(__file__).resolve().parent
SOURCE_SHA = 'dc8521e85de2afaa39a3cea54a6950cad54a07214f1e0a9afb2dd0ce0c328768'
PERIODS = {'transfer': ('2021-01-01','2023-01-01'),
           'recent': ('2025-01-01','2026-12-29')}
MODES = ('direct/inverse','direct/linear','eccentric/inverse','eccentric/linear')
PRIMARY = MODES[0]


def source_counts():
    """Verify all cached commentary text, then read Bhāskara's explicit numerals."""
    page = (ROOT/'index.html').read_text()
    match = re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>', page)
    data = json.loads(gzip.decompress(base64.b64decode(match[1])))
    lines = '\n'.join(v[1] for v in data.values()).splitlines()
    sha = hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
    assert sha == SOURCE_SHA and len(lines) == 7296
    def span(a,b): return ' '.join(lines[a-1:b])
    def number(a,b):
        nums = re.findall(r'(?<!\d)\d{6,}(?!\d)', span(a,b))
        assert len(nums)==1, (a,b,nums)
        return int(nums[0])
    s,m,e,a,p = (number(x,y) for x,y in ((457,457),(462,462),(464,464),(515,515),(550,550)))
    assert 'śaśyuccasya rāśitrayam' in span(636,639)
    assert 'pātasya ṣaḍrāśayaḥ' in span(636,639)
    assert 'pātasya vilomā' in span(548,552)
    assert 'caturbhiḥ samaiḥ yugapādaiḥ' in span(640,642)
    assert 'kalpādyaharguṇe' in span(634,635)
    assert 'sphuṭacandramasaḥ pātaḥ viśodhyate' in span(6108,6109)
    assert 'ardhapañcamena guṇitā trijyābhaktā vikṣepaḥ' in span(6937,6937)
    assert 'candroccaparidhisādhanam' in span(7231,7238)
    assert 'candrasya pātabhagaṇasādhanam' in span(7240,7250)
    return dict(sun=s, moon=m, earth=e, mandocca=a, pata=-p, civil=e-s, quarters=3,
                commentary_sha256=sha, ranges=[[457,464],[510,515],[548,556],[634,642],
                [6108,6114],[6937,6938],[7231,7238],[7240,7252]])


def wrapped_fraction(day, n, D, quarter):
    return ((F(day)*n/D + F(quarter*n,4)) % 1)*360


class Clock:
    def __init__(self, counts):
        self.data=counts
        self.D=counts['civil']
        self.q=counts['quarters']
        self.s,self.m,self.a,self.p=(counts[k] for k in ('sun','moon','mandocca','pata'))
        self.H=F(self.D,2*(self.m-self.s))

    def angle(self, t, n):
        return wrapped_fraction(t,n,self.D,self.q)

    def ledger(self):
        out={}
        for name,n in (('Sun',self.s),('Moon',self.m),('MoonApsis',self.a),('MoonNode',self.p)):
            turns=F(self.q*n,4); whole=turns//1; part=turns-whole
            rate=F(360*n,self.D)
            out[name]=dict(revolutions=n,quarter_turns=str(turns),whole_turns=whole,
                fractional_turn=str(part),zero_deg=float(part*360),rate_deg_day=float(rate),
                rate_exact=str(rate),period_days=float(F(self.D,abs(n))))
        return out

    def periodicities(self):
        N=self.m-self.s
        def centered(x,mod): return float((x+F(mod,2))%mod-F(mod,2))
        # This is arithmetic on the mean phase lattice, not an eclipse formula.
        steps={name:F(360*n,N) for name,n in (
            ('sun_minus_node',self.s-self.p),('moon_minus_apsis',self.m-self.a),
            ('solar_mean',self.s))}
        repeats=[]
        for k in (1,6,12,223):
            repeats.append(dict(lunations=k,days=float(2*self.H*k),
                node_wrap_deg=centered(k*steps['sun_minus_node'],360),
                node_axis_deg=centered(k*steps['sun_minus_node'],180),
                lunar_anomaly_deg=centered(k*steps['moon_minus_apsis'],360),
                solar_mean_deg=centered(k*steps['solar_mean'],360)))
        return dict(synodic_days=float(2*self.H),draconic_days=float(F(self.D,self.m-self.p)),
                    anomalistic_days=float(F(self.D,self.m-self.a)),
                    eclipse_year_days=float(F(self.D,self.s-self.p)),
                    one_lunation_exact={n:str(x) for n,x in steps.items()},
                    repeats=repeats)

    @lru_cache(maxsize=32768)
    def state(self,t,mode):
        sm,mm,A,P=(float(self.angle(t,n)) for n in (self.s,self.m,self.a,self.p))
        kS,kM=delta(sm-c.APOGEE[0]),delta(mm-A)
        KS,KM=karna(kS,QS),karna(kM,QM)
        if mode=='direct':
            Sun,Moon=circle(sm+correction(kS,QS)),circle(mm+correction(kM,QM))
        else:
            # Previously reviewed equivalent triangle inversion of III.21.
            def x(k,apsis,q,K):
                return angle_from_triangle(dict(bhuja=jy(k),koti=jy(90-k),scale=float(q),apsis=apsis),K,True)
            Sun,Moon=x(kS,c.APOGEE[0],QS,KS),x(kM,A,QM,KM)
        return dict(day=t,sun_mean=sm,moon_mean=mm,mandocca=A,pata=P,
                    sun=Sun,moon=Moon,sun_manda=delta(Sun-sm),moon_manda=delta(Moon-mm),
                    sun_anomaly=kS,moon_anomaly=kM,sun_distance=float(SR)*KS/c.R,
                    moon_distance=float(MR)*KM/c.R)

    def phase(self,k,mode):
        target=180*(k%2)
        def f(t):
            n=self.state(t,mode)
            return delta(n['moon']-n['sun']-target)
        center=float(k*self.H);a,b=center-1.5,center+1.5
        assert f(a)<0<f(b)
        for _ in range(52):
            x=(a+b)/2
            if x==a or x==b:break
            if f(x)<0:a=x
            else:b=x
        t=min((a,b),key=lambda v:abs(f(v)))
        return t,f(t)

    def predict(self,k,profile):
        mode,lat=profile.split('/')
        t,res=self.phase(k,mode);solar=k%2==0
        @lru_cache(None)
        def geometry(day):
            n=self.state(day,mode)
            b=latitude(n['moon']-n['pata'],lat)
            return n,b,cone_geometry(n['sun_distance'],n['moon_distance'],
                                      delta(n['moon']-n['sun']),b,solar)
        n,b,q=geometry(t)
        minima={}
        for key in q['gaps']:
            gap,day=minimize(lambda x:geometry(x)[2]['gaps'][key],t)
            st,bb,g=geometry(day)
            minima[key]=dict(gap=gap,ut=ut(day),day=day,beta_deg=bb,
                             axis_offset=g['axis_offset'],umbra_radius=g['signed_umbra_radius'])
        errors={body:delta(n[name]-track(body,t)) for body,name in (
             ('Sun','sun_mean'),('Moon','moon_mean'),('MoonApsis','mandocca'),('MoonNode','pata'))}
        return dict(k=k,body='SE' if solar else 'LE',phase_ut=ut(t),phase_residual_deg=res,
                    state=n,beta_deg=b,arg_deg=delta(n['moon']-n['pata']),phase_geometry=q,
                    minima=minima,model=kind({k:v['gap'] for k,v in minima.items()},solar),track_errors=errors)


def forward(clock,log):
    runs={}
    for period,(a,b) in PERIODS.items():
        start,end=(calendar_jd(x)-c.EPOCH_UT for x in (a,b))
        ks=[k for k in range(int(start/float(clock.H))-1,int(end/float(clock.H))+2)
            if start<=clock.phase(k,'direct')[0]<end]
        runs[period]={}
        for profile in MODES:
            rows=[]
            for k in ks:
                r=clock.predict(k,profile)
                rows.append(r)
                log('prediction',period=period,profile=profile,**r)
            runs[period][profile]=rows
    return runs


def compare(runs,log):
    out={}
    for period,profiles in runs.items():
        # The only external data reads in this stage are the NASA phase/type labels.
        source=json.loads((ROOT/('evidence/nasa_'+period+'.json')).read_text())
        out[period]={}
        for profile,rows in profiles.items():
            results=[]
            for row,ref in zip(rows,source['phases'],strict=True):
                jd=calendar_jd(ref['ut'])
                assert ref['body']==row['body'] and abs(c.EPOCH_UT+row['state']['day']-jd)<1
                matches=[x for x in source.get('eclipses',[]) if x['id'][:2]==ref['body']
                         and abs(calendar_jd(x['td'])-jd)<1]
                n=ref.get('nasa') or (matches[0] if matches else None)
                expected=n['kind'] if n else 'none'
                residual=(c.EPOCH_UT+row['state']['day']-jd)*1440
                actual=row['model'];match=expected==actual
                status='match' if match else 'extra' if expected=='none' else 'miss' if actual=='none' else 'type'
                r=dict(row,reference_phase=ref['ut'],reference_id=n['id'] if n else None,
                       expected=expected,residual_min=residual,match=match,status=status)
                results.append(r)
                log('comparison',period=period,profile=profile,k=r['k'],reference=expected,
                    actual=actual,reference_id=r['reference_id'],residual_min=residual,status=status)
            counts=Counter(x['status'] for x in results)
            summary=dict(count=len(results),matches=counts['match'],miss=counts['miss'],
                         extra=counts['extra'],wrong_type=counts['type'],
                         eclipse_matches=sum(x['match'] and x['expected']!='none' for x in results),
                         nasa_eclipses=sum(x['expected']!='none' for x in results),
                         phase_mae_min=sum(abs(x['residual_min']) for x in results)/len(results))
            out[period][profile]=dict(rows=results,summary=summary)
    return out


def target_only(out,log):
    target=[]
    for profile,record in out['transfer'].items():
        r,=[x for x in record['rows'] if x['reference_id']=='LE09699']
        n=r['state'];lat=profile.split('/')[1]
        band=bands(n['sun_distance'],n['moon_distance'],False,lat)
        offset=(r['arg_deg']+90)%180-90
        shifts=allowed_shifts(band,r['expected'],offset)
        v=dict(profile=profile,k=r['k'],phase_ut=r['phase_ut'],reference_phase=r['reference_phase'],
               residual_min=r['residual_min'],expected=r['expected'],model=r['model'],
               mandocca=n['mandocca'],pata=n['pata'],moon=n['moon'],sun=n['sun'],
               moon_manda=n['moon_manda'],arg_deg=r['arg_deg'],beta_deg=r['beta_deg'],
               minima=r['minima'],at_syzygy_bands=band['intervals'],conditional_node_shifts_deg=shifts,
               least_abs_shift_deg=min(min(abs(a),abs(b)) if a*b>0 else 0 for a,b in shifts))
        log('target_constraint_not_applied',**v);target.append(v)
    return target


def run(log):
    frozen=digest()
    counts=source_counts()
    assert (counts['sun'],counts['moon'],counts['earth'],counts['mandocca'],counts['pata'],
            counts['civil'],counts['quarters'])==(c.SUN,c.MOON,c.EARTH,c.APSIS,-c.NODE,c.DAYS,c.QUARTERS)
    clock=Clock(counts)
    ledger=clock.ledger();patterns=clock.periodicities()
    log('source_count_closure',counts=counts,ledger=ledger,patterns=patterns)
    runs=forward(clock,log)
    raw_sha=hashlib.sha256(json.dumps(runs,sort_keys=True).encode()).hexdigest()
    log('predictions_frozen',sha256=raw_sha,periods=list(PERIODS),profiles=MODES,
        prediction_count=sum(len(r) for profiles in runs.values() for r in profiles.values()))
    out=compare(runs,log)
    target=target_only(out,log)
    assert digest()==frozen
    worst=max(abs(x) for profiles in runs.values() for rows in profiles.values()
              for r in rows for x in r['track_errors'].values())
    assert worst<1e-9
    log('summary',periods={p:{m:r['summary'] for m,r in ps.items()} for p,ps in out.items()},
        max_track_error_deg=worst,frozen_sha256=frozen)
    return dict(counts=counts,ledger=ledger,patterns=patterns,periods=out,target=target,
                primary=PRIMARY,predictions_sha256=raw_sha,max_track_error_deg=worst,
                frozen_sha256=frozen,observer=False,observational_initialization=False,
                reference_used_before_predictions=False,epoch_unchanged=True)


if __name__=='__main__':
    with investigation('kali_only_mandocca_pata_transfer',verses=['1.3','1.4','1.5','1.8','1.10','3.21','4.3','4.34','4.39','4.40','4.41','4.42','4.48'],
                       source='Verified Bhāskara I and Someśvara cache',
                       units='fractional Kali days, degrees, yojanas; Gregorian UT for presentation',
                       initialization='I.5 equal quarters only',observer=False,
                       reference='NASA phase and class after forward pass') as log:
        print(json.dumps(run(log),indent=2))
