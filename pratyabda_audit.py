"""Bhāskara I's pratyabdaśodhana, with Govindasvāmin's fractions.

All calendrical arithmetic is rational; the same jyā/manda/geometry kernels
are inherited. No observational state, new rate, epoch change or fit.
The mean Caitra boundary is an arithmetic convention, not a modern pañcāṅga.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import ceil
import base64
import gzip
import hashlib
import json
import re
from statistics import mean

import canon as c
from aryabhatiya import calendar_jd, delta
from combined_audit import digest
from diagnostics import investigation
from kali_state_audit import Clock, ROOT, SOURCE_SHA, source_counts
from recent_eclipses import ut
from season_clock_audit import AUDIT_PERIODS

SOURCE = 'https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'
MB = 'https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/01/'
LB = 'https://sa.wikisource.org/wiki/लघुभास्करीयम्_(शङ्करनारायणकृतविवरणेन_समलङ्कृतम्)'
WITNESSES = [(4986,4989,'pratyabdaśodhanam hi nāma'),
 (4989,4995,'ravibhagaṇasamāptikālāvadheḥ'),
 (4996,5001,'gatagantavyam'),
 (5002,5009,'randhravasuvahni'),
 (5010,5017,'kṣepyam eva'),
 (5018,5027,'mahābhāskarīyam'),
 (5028,5036,'dvāsaptatiḥ sahasrāṇi'),
 (5037,5046,'candramasaḥ liptāḥ dvāviṃśatiḥ')]
# Source arithmetic, not new orbital constants. Units: degrees per solar day.
MB_RATIOS = dict(Sun=F(1), Moon=13+F(83,225)-F(11,50*3600),
                mandocca=F(1,10)+F(7,9*60)+F(11,60*3600)-F(1,20*216000),
                pata=-(F(1,20)+F(1,270)+F(113,600*3600)))
MB_SOLAR = 1-F(1,70)-F(2,5*3600)
YEARS=range(5130)
PROFILE='direct/inverse'
PROFILES=('baseline','exact','mb31')

def source_check():
    page=(ROOT/'index.html').read_text()
    d=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',page)[1])))
    lines='\n'.join(v[1] for v in d.values()).splitlines()
    sha=hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
    assert sha==SOURCE_SHA
    for a,b,p in WITNESSES:
        assert p in ' '.join(lines[a-1:b]),(a,b,p)
    return dict(sha256=sha,ranges=[[a,b] for a,b,_ in WITNESSES],links=[
        dict(author='Bhāskara I',work='Āryabhaṭīyabhāṣya III.10',url=SOURCE),
        dict(author='Bhāskara I',work='Mahābhāskarīya I.22–35, 40',url=MB),
        dict(author='Govindasvāmin',work='Mahābhāskarīyabhāṣya, I.22–35, 40',url=MB),
        dict(author='Parameśvara',work='Siddhāntadīpikā, notes accompanying I.22–35, 40',url=MB),
        dict(author='Śaṅkaranārāyaṇa',work='Laghubhāskarīya I.4–8, 12–15 vivaraṇa',url=LB)])

class AnnualClock(Clock):
    def __init__(self,counts,shortcut=False):
        super().__init__(counts)
        self.N=self.m-self.s
        self.T=30*self.N
        self.A=self.N-12*self.s
        self.V=self.T-self.D
        self.Y=F(self.D,self.s)
        self.solar_ratio=F(360*self.s,self.D)
        self.shortcut=shortcut
        self.tracks=dict(Sun=self.s,Moon=self.m,mandocca=self.a,pata=self.p)
        self.coeff={n:MB_RATIOS[k] for k,n in self.tracks.items()}
        assert all(self.coeff[n]==F(n,self.s) for n in self.tracks.values())
        # MB I.22–28, exact source counts verified before use.
        assert F(30*self.A,self.s)==11+F(389,6000)
        assert F(self.V,self.s)==5+F(29,36)+F(43,72000)
        assert self.Y-360==5+F(149,576)
        assert F(self.T,self.V)==F(26716668,418043)

    @lru_cache(maxsize=8192)
    def annual(self,y):
        # Mean lunar month containing the solar return. First mean civil dawn
        # on/after conjunction, even where pratipad is omitted at that dawn.
        R=y*self.Y
        excess=y*(11+F(389,6000))
        m,excess_tithi=divmod(excess,30)
        L=360*y+30*m
        B=F(L*self.D,self.T)
        C=ceil(B)
        # MB I.23 quotient/remainder expressed in two smaller divisions.
        q,r=divmod(29*y,36)
        q2,r2=divmod(2000*r+43*y,72000)
        vwhole=5*y+q+q2
        vfrac=F(r2,72000)
        assert vwhole+vfrac==F(y*self.V,self.s)
        since=vfrac*F(self.T,self.V)
        since64=vfrac*64
        # I.24: crossing the last avama between Phālguna end and solar return.
        borrow=int(since<excess_tithi)
        borrow64=int(since64<excess_tithi)
        avama=vwhole-borrow
        avama64=vwhole-borrow64
        assert avama==L*self.V//self.T
        assert L-avama==C
        # I.27–28 split solar-civil and lunar-civil difference; the five
        # whole omitted tithis and five excess civil days are 10*y.
        Q=10*y+F(149*y,576)+q+q2-borrow-30*m
        Q64=Q+borrow-borrow64
        assert Q==R-C
        assert Q64==R-(L-avama64)
        tithi_at_dawn=C*self.T//self.D
        return dict(year=y,solar_return=R,caitra_dawn=C,mean_new_moon=B,
            tithi_count=L,adhimasa=m,excess_tithi=excess_tithi,completed_avama_return=vwhole,
            avama_fraction=vfrac,since_avama=since,since_avama64=since64,borrow=borrow,borrow64=borrow64,
            avama_at_caitra=avama,correction=Q,correction64=Q64,weekday_index=(C+4)%7,
            omitted_pratipad=tithi_at_dawn>L,mean_tithi_at_dawn=tithi_at_dawn-L+1)

    def year_at(self,t):
        t=F(t); y=t//self.Y
        if t<self.annual(y)['caitra_dawn']: y-=1
        elif t>=self.annual(y+1)['caitra_dawn']:y+=1
        assert self.annual(y)['caitra_dawn']<=t<self.annual(y+1)['caitra_dawn']
        return y

    @lru_cache(maxsize=32768)
    def solar_total(self,t):
        t=F(t)
        y=self.year_at(t)
        a=self.annual(y)
        g=t-a['caitra_dawn']
        u=g-a['correction']
        # MB I.29–31: 360y is retained; the correction is signed.
        return 360*y+u*(MB_SOLAR if self.shortcut else self.solar_ratio)

    def angle(self,t,n):
        # I.32–34 / 35: grahadeha with accumulated solar dhruva, not a reset.
        return (F(self.q*n,4)*360+self.solar_total(t)*self.coeff[n])%360

def serial(a):
    return {k:str(v) if isinstance(v,F) else v for k,v in a.items()}

def sweep(clock,base,log):
    indices=[];negative=[];omitted=[];mismatches=[];closure=0
    for y in YEARS:
        a=clock.annual(y)
        # Exact track closure at each of two native time boundaries.
        for t in (a['solar_return'],a['caitra_dawn']):
            for n in clock.tracks.values():
                assert clock.angle(t,n)==base.angle(t,n),(y,t,n)
                closure+=1
        b=serial(a)
        log('annual_checkpoint',**b)
        if a['correction']<0:negative.append(y)
        if a['omitted_pratipad']:omitted.append(y)
        if a['correction64']!=a['correction']:mismatches.append(b)
        if y in (0,1,19,41,813,2764,3577,3600,5122,5123,5124,5125,5126,5127,5128,5129):
            if y>=3577:
                b.update(solar_return_ut=ut(float(a['solar_return'])),caitra_dawn_ut=ut(a['caitra_dawn']))
            indices.append(b)
    return dict(year_count=len(YEARS),track_closure_checks=closure,track_closure_exact='0',
       signed_add_years=len(negative),signed_add_examples=negative[:12],
       omitted_mean_pratipad_years=len(omitted),omitted_examples=omitted[:12],
       shortcut64_errors=mismatches,checkpoints=indices,
       avama_spacing_tithis_exact=str(F(clock.T,clock.V)),
       avama_spacing_tithis=float(F(clock.T,clock.V)),
       solar_days_per_civil_exact=str(clock.solar_ratio),
       solar_days_per_civil_mb31=str(MB_SOLAR),
       solar_conversion_difference_exact=str(MB_SOLAR-clock.solar_ratio),
       ratio_ledger={k:dict(source_exact=str(MB_RATIOS[k]),revolution_exact=str(F(n,clock.s)),
                             residual_exact=str(MB_RATIOS[k]-F(n,clock.s))) for k,n in clock.tracks.items()})

def native(clocks,log):
    runs={}
    for name,(a,b) in AUDIT_PERIODS.items():
        lo,hi=(calendar_jd(x)-c.EPOCH_UT for x in (a,b))
        base=clocks['baseline']; ks=[k for k in range(int(lo/float(base.H))-1,int(hi/float(base.H))+2)
            if lo<=base.phase(k,'direct')[0]<hi]
        runs[name]=[]
        for k in ks:
            row=dict(k=k,body='LE' if k%2 else 'SE',profiles={})
            for name2,clock in clocks.items():
                p=clock.predict(k,PROFILE)
                st=p['state']
                row['profiles'][name2]=dict(day=st['day'],ut=p['phase_ut'],kind=p['model'],
                    sun=st['sun'],moon=st['moon'],pata=st['pata'],mandocca=st['mandocca'],
                    beta_deg=p['beta_deg'],gaps={n:v['gap'] for n,v in p['minima'].items()},
                    phase_residual_deg=p['phase_residual_deg'])
            a,b=row['profiles']['baseline'],row['profiles']['exact']
            assert a==b,(k,a,b)
            t=F(a['day']);cl=clocks['exact'];year=cl.year_at(t)
            yr=cl.annual(year)
            row['annual']=dict(year=year,caitra_dawn=yr['caitra_dawn'],correction_exact=str(yr['correction']),
                               local_days_exact=str(t-yr['solar_return']))
            assert cl.solar_total(t)==t*cl.solar_ratio
            row['shortcut_delta_s']=(row['profiles']['mb31']['day']-a['day'])*86400
            row['max_shortcut_gap_delta_yojana']=max(abs(row['profiles']['mb31']['gaps'][n]-v) for n,v in a['gaps'].items())
            log('native_phase',period=name,**row)
            runs[name].append(row)
    return runs

def compare(runs,log):
    summaries={};cases=[];allrows=[]
    for period,rows in runs.items():
        data=json.loads((ROOT/('evidence/nasa_'+period+'.json')).read_text())
        for r,p in zip(rows,data['phases'],strict=True):
            day=calendar_jd(p['ut'])-c.EPOCH_UT
            assert p['body']==r['body'] and abs(day-r['profiles']['baseline']['day'])<1
            n=p.get('nasa') or next((x for x in data['eclipses'] if x['id'][:2]==r['body'] and abs(calendar_jd(x['td'])-calendar_jd(p['ut']))<1),None)
            r.update(reference_phase=p['ut'],reference_id=n['id'] if n else '',expected=n['kind'] if n else 'none',period=period)
            for q in r['profiles'].values():
                q['residual_min']=(q['day']-day)*1440
                q['match']=q['kind']==r['expected']
            if n or any(q['kind']!='none' for q in r['profiles'].values()):cases.append(r)
            allrows.append(r);log('comparison',**r)
    for p in (*runs,'all'):
        rr=allrows if p=='all' else runs[p]
        summaries[p]={}
        for profile in PROFILES:
            status=Counter('match' if r['profiles'][profile]['match'] else
                           'extra' if r['expected']=='none' else 'miss' if r['profiles'][profile]['kind']=='none' else 'type' for r in rr)
            phases=[r['profiles'][profile]['residual_min'] for r in rr]
            summaries[p][profile]=dict(count=len(rr),matches=status['match'],miss=status['miss'],
                extra=status['extra'],wrong_type=status['type'],early=sum(x<0 for x in phases),
                phase_mae_min=mean(abs(x) for x in phases),min_min=min(phases),max_min=max(phases),
                reference_eclipses=sum(r['expected']!='none' for r in rr),
                matched_eclipse_types=sum(r['expected']!='none' and r['profiles'][profile]['match'] for r in rr))
    summary=dict(max_shortcut_shift_s=max(abs(r['shortcut_delta_s']) for r in allrows),
         min_shortcut_shift_s=min(r['shortcut_delta_s'] for r in allrows),max_signed_shortcut_shift_s=max(r['shortcut_delta_s'] for r in allrows),
         max_shortcut_gap_delta_yojana=max(r['max_shortcut_gap_delta_yojana'] for r in allrows),
         exact_changed_classes=sum(r['profiles']['exact']['kind']!=r['profiles']['baseline']['kind'] for r in allrows),
         shortcut_changed_classes=sum(r['profiles']['mb31']['kind']!=r['profiles']['baseline']['kind'] for r in allrows),
         exact_changed_phase_times=sum(r['profiles']['exact']['day']!=r['profiles']['baseline']['day'] for r in allrows))
    log('summary',**summary,periods=summaries)
    return dict(periods=runs,summaries=summaries,cases=cases,summary=summary)

def run(log):
    frozen=digest()
    src=source_check();counts=source_counts()
    clocks=dict(baseline=Clock(counts),exact=AnnualClock(counts),mb31=AnnualClock(counts,True))
    annual=sweep(clocks['exact'],clocks['baseline'],log)
    pred=native(clocks,log)
    sha=hashlib.sha256(json.dumps(pred,sort_keys=True).encode()).hexdigest()
    log('prediction_frozen',sha256=sha,phase_count=sum(map(len,pred.values())),profiles=PROFILES)
    out=compare(pred,log)
    assert digest()==frozen
    return dict(source=src,frozen_sha256=frozen,predictions_sha256=sha,annual=annual,
                reference_used_before_predictions=False,observational_initialization=False,
                observer_locations=False,epoch_unchanged=True,**out)

if __name__=='__main__':
    with investigation('pratyabda_annual_reduction',question='I.22–35 annual correction versus remaining eclipse discrepancies',
                       verses=['1.3','1.4','1.5','3.3','3.5','3.10','3.11','3.21','4.34','4.39','4.41','4.42'],
                       model='source mean Caitra boundary, exact mixed fractions, MB I.31 shortcut isolated; frozen direct/inverse',
                       units='civil days, lunar tithis, solar days, degrees, yojanas and seconds; reference NASA only') as log:
        print(json.dumps(run(log),indent=2,ensure_ascii=False,allow_nan=False))
