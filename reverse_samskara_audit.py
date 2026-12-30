"""Reverse eclipse error using independently transmitted historical saṃskāras.

This is a separate, opt-in historical diagnostic. It does NOT modify the
strict ABH_ROOT predictor. Historical corrections change effective mean
longitudes/rates, even while every original constant file remains frozen.
No present-day ephemeris, NASA-derived parameter, or observer enters the
forward stage. Replay all phases, including non-eclipse controls.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from statistics import mean
import json, math
import canon as c
from aryabhatiya import calendar_jd, circle, delta
from combined_audit import digest
from diagnostics import investigation
from kali_state_audit import Clock, ROOT, source_counts
from pattern_audit import correction, karna, QM, MR
from evection_audit import search, second, at
from samskara_audit import historical, kata, WITNESSES
from season_clock_audit import AUDIT_PERIODS
from tithi_clock_audit import fingerprint
from recent_eclipses import ut

# Independent previously checked Sanskrit kāṭapayādi values.
ANCHOR=kata('v bh v')
HARIDATTA=tuple(F(-kata(n),kata(d)) for n,d in (
    ('dh n','m d'),('ś t','v l y'),('l y','r g')))
PARAMESVARA=tuple(a*b for a,b in zip(HARIDATTA,(F(4,5),F(1),F(11,12))))
RATES={'root':(F(0),)*3,'haridatta':HARIDATTA,'paramesvara':PARAMESVARA}
GEOMS=('baseline','full','literal_latitude')
PROFILES=tuple(f'{name}/{g}' for name in RATES for g in GEOMS)
MASKS=tuple(range(1,7))
TERMS=('moon_mean','mandocca','pata')

class HistoricalClock(Clock):
    def __init__(self,counts,family,mask=7):
        super().__init__(counts);self.family=family;self.mask=mask
    def correction_terms(self,t):
        # Source completed years, not Gregorian year switch; use exact
        # mean solar clock just as in the historical 1421 checkpoint.
        saka=F(t)*self.s//self.D-3179
        return saka,tuple(rate*(saka-ANCHOR)/60 if self.mask&(1<<i) else F(0)
                          for i,rate in enumerate(RATES[self.family]))
    @lru_cache(maxsize=16384)
    def state(self,t,mode):
        assert mode=='direct'
        n=super().state(t,mode)
        if self.family=='root' or self.mask==0:return n
        saka,e=self.correction_terms(t)
        mm,A,P=(circle(n[key]+float(dx)) for key,dx in zip(TERMS,e))
        # Recompute anomaly, manda and karṇa from corrected MEAN state.
        # Never add a historical correction after true longitude evaluation.
        k=delta(mm-A); ph=correction(k,QM)
        return dict(n,moon_mean=mm,mandocca=A,pata=P,moon_anomaly=k,
                    moon_manda=ph,moon=circle(mm+ph),
                    moon_distance=float(MR)*karna(k,QM)/c.R)

def state_summary(cl,t):
    n=cl.state(t,'direct');saka,e=cl.correction_terms(t)
    return dict(saka=saka,correction_deg=[float(x) for x in e],
                sun=n['sun'],moon=n['moon'],moon_mean=n['moon_mean'],
                mandocca=n['mandocca'],pata=n['pata'],
                sun_manda=n['sun_manda'],moon_manda=n['moon_manda'],
                moon_anomaly=n['moon_anomaly'])

def compact(cl,k,t,g,log,period):
    n=cl.state(t,'direct');amp=second(n)['amplitude_yojana']
    r=search(cl,k,t,g,amp);a=r['at_phase'];m=r['minima']
    # Rate under this source profile, derived at the independently
    # predicted instant; finite difference is a diagnostic, not dynamics.
    solar=k%2==0
    rel=None
    if not solar:
        def sep(d):
            x=at(cl.state(d,'direct'),False,g,amp)
            return delta(x['moon_longitude']-cl.state(d,'direct')['sun']-180)
        lo,hi=t-.001,t+.001
        rel=delta(sep(hi)-sep(lo))*60/(hi-lo)/1440
    row=dict(kind=r['kind'],gaps={e:v['gap'] for e,v in m.items()},
             duration_min={e:v.get('duration_min',0.) for e,v in m.items()} if not solar else {},
             outer_middle_day=m['penumbra' if solar else 'outer']['day'],
             beta_arcmin=a['beta_deg']*60,disc_arcmin=a['disc_arcmin'],
             relative_arcmin_min=rel,ratio=a['sun_distance']/a['moon_distance'])
    log('native_geometry',period=period,k=k,source=cl.family,mask=cl.mask,
        geometry=g,phase_day=t,state=n,full_geometry=r,**row)
    return row

def native(log):
    before=digest();counts=source_counts()
    clocks={f:HistoricalClock(counts,f) for f in RATES}
    roots=clocks['root'];ab={m:HistoricalClock(counts,'paramesvara',m) for m in MASKS}
    # Same historical checkpoint is a source-side independent control, NOT
    # a modern initialization. We use the day-derived annual rule directly.
    check=historical(roots,log)
    assert check['years'][1]['rounded_matches']==4
    periods={}
    for period,(start,end) in AUDIT_PERIODS.items():
        lo,hi=(calendar_jd(x)-c.EPOCH_UT for x in (start,end))
        ks=[k for k in range(int(lo/float(roots.H))-1,int(hi/float(roots.H))+2)
            if lo<=roots.phase(k,'direct')[0]<hi]
        rows=[]
        for k in ks:
            tracks={};profiles={};ablation={}
            for family,cl in clocks.items():
                t,err=cl.phase(k,'direct')
                assert abs(err)<1e-7
                tracks[family]=dict(day=t,ut=ut(t),phase_gap_deg=err,**state_summary(cl,t))
                log('native_phase',period=period,k=k,family=family,**tracks[family])
                for g in GEOMS:profiles[f'{family}/{g}']=compact(cl,k,t,g,log,period)
            if period=='recent':
                for mask,cl in ab.items():
                    t,err=cl.phase(k,'direct');assert abs(err)<1e-7
                    q=compact(cl,k,t,'full',log,period)
                    ablation[str(mask)]=dict(kind=q['kind'],day=t,**state_summary(cl,t))
                    log('source_ablation',period=period,k=k,mask=mask,**ablation[str(mask)])
            rows.append(dict(k=k,body='LE' if k%2 else 'SE',tracks=tracks,profiles=profiles,ablation=ablation))
        periods[period]=rows
    assert digest()==before
    return dict(periods=periods,source=dict(witnesses=WITNESSES,anchor_saka=ANCHOR,saka_origin_kali=3179,
                annual_arcmin={f:[str(x) for x in vs] for f,vs in RATES.items()},
                terms=TERMS,checkpoint=check['years'][1]),profiles=PROFILES,
                frozen_sha256=before,original_constants_unchanged=True,
                historical_correction_changes_effective_mean_rates=True,
                observational_initialization=False,observer_locations=False,reference_used_before_predictions=False)

def inverse_duration(prof,ref):
    """IV.41 and IV.48: eliminate latitude from both constant-speed chords.

    H_o²=(rU+rM)²−β², H_i²=(rU−rM)²−β², H=B*T/2.
    Their difference = 4*rU*rM. This is NOT a fitted size correction and
    cannot imply an exact bound for the moving geometry.
    """
    B=prof['relative_arcmin_min'];m=prof['disc_arcmin']['moon']/2
    u=prof['disc_arcmin']['shadow']/2
    T=ref['umbral_minutes'];T2=ref['total_minutes']
    r=dict(rate_arcmin_min=B,moon_radius_arcmin=m,shadow_radius_arcmin=u,
           observed_umbral_min=T,observed_total_min=T2,
           beta_sq_outer=(u+m)**2-(B*T/2)**2)
    if T2 is not None:
        p=B*B*(T*T-T2*T2)/16
        r.update(required_radius_product=p,native_radius_product=u*m,
                 product_residual_pct=(p/(u*m)-1)*100,
                 beta_sq_inner=(u-m)**2-(B*T2/2)**2)
    return r

def compare(p,log):
    durations=json.loads((ROOT/'evidence/nasa_umbral_durations.json').read_text())
    out=[];cases=[];inverse=[];summaries={}
    for per,rs in p['periods'].items():
        ref=json.loads((ROOT/('evidence/nasa_'+per+'.json')).read_text())
        for r,b in zip(rs,ref['phases'],strict=True):
            d=calendar_jd(b['ut'])-c.EPOCH_UT
            assert r['body']==b['body'] and abs(r['tracks']['root']['day']-d)<1
            n=b.get('nasa') or next((e for e in ref['eclipses'] if e['id'][:2]==r['body'] and
                                    abs(calendar_jd(e['td'])-calendar_jd(b['ut']))<1),None)
            expected=n['kind'] if n else 'none'
            q=dict(period=per,k=r['k'],ut=b['ut'],id=n['id'] if n else '',expected=expected,
                   timing_min={f:(v['day']-d)*1440 for f,v in r['tracks'].items()},
                   kinds={m:g['kind'] for m,g in r['profiles'].items()},
                   ablation={m:g['kind'] for m,g in r['ablation'].items()})
            if q['id'] in durations:
                dr=durations[q['id']];q['durations']={}
                for m,v in r['profiles'].items():
                    q['durations'][m]={e:dict(native_min=v['duration_min'][e],
                         reference_min=dr[key] or 0.,residual_min=v['duration_min'][e]-(dr[key] or 0.))
                         for e,key in [('outer','umbral_minutes'),('inner','total_minutes')]}
                    inv=inverse_duration(v,dr)
                    inverse.append(dict(id=q['id'],profile=m,**inv));log('two_chord_inverse',id=q['id'],profile=m,**inv)
            if per=='recent' and q['kinds']['root/baseline']!=expected:cases.append(q)
            out.append(q);log('reference_comparison',**q)
    for per in (*p['periods'],'all'):
        rs=[q for q in out if per=='all' or q['period']==per];events=[q for q in rs if q['id']]
        gs={}
        for m in PROFILES:
            f=m.split('/')[0];cnt=Counter('match' if q['kinds'][m]==q['expected'] else 'miss' if q['kinds'][m]=='none'
                else 'extra' if q['expected']=='none' else 'type' for q in rs)
            gs[m]=dict(matches=cnt['match'],miss=cnt['miss'],extra=cnt['extra'],wrong_type=cnt['type'],
                phase_mae_min=mean(abs(q['timing_min'][f]) for q in rs),
                eclipse_phase_mae_min=mean(abs(q['timing_min'][f]) for q in events),
                original_errors_resolved=sum(q['kinds']['root/baseline']!=q['expected'] and q['kinds'][m]==q['expected'] for q in rs),
                regressions=sum(q['kinds']['root/baseline']==q['expected'] and q['kinds'][m]!=q['expected'] for q in rs))
        summaries[per]=dict(phases=len(rs),reported_eclipses=len(events),profiles=gs)
    ablation={}
    for mask in range(8):
        rs=[q for q in out if q['period']=='recent']
        def key(q):return q['kinds']['root/full'] if mask==0 else q['kinds']['paramesvara/full'] if mask==7 else q['ablation'][str(mask)]
        ablation[str(mask)]=dict(terms=[n for i,n in enumerate(TERMS) if mask&(1<<i)],
            matches=sum(key(q)==q['expected'] for q in rs),resolved=sum(key(q)==q['expected'] and q['kinds']['root/baseline']!=q['expected'] for q in rs),
            regressions=sum(key(q)!=q['expected'] and q['kinds']['root/baseline']==q['expected'] for q in rs))
    assert len(cases)==10
    log('summary',summaries=summaries,ablation=ablation)
    return dict(comparisons=out,cases=cases,inverse_durations=inverse,summaries=summaries,ablation=ablation)

def run(log):
    p=native(log);h=fingerprint(p);log('prediction_freeze',sha256=h)
    r=compare(p,log)
    assert fingerprint(p)==h and digest()==p['frozen_sha256']
    return dict(p,predictions_sha256=h,**r)

def predict_window(start,end,profile,log):
    """Standalone opt-in historical prediction; no reference file access."""
    family,geom=profile.split('/')
    counts=source_counts();cl=HistoricalClock(counts,family);before=digest()
    lo,hi=(calendar_jd(v)-c.EPOCH_UT for v in (start,end))
    if not hi>lo:raise ValueError('end must follow start')
    if family!='root' and F(lo)*cl.s//cl.D-3179<ANCHOR:
        raise ValueError('historical correction profile is only defined from elapsed Śaka 444 onward')
    rows=[]
    for k in range(int(lo/float(cl.H))-2,int(hi/float(cl.H))+3):
        t,err=cl.phase(k,'direct')
        if lo<=t<hi:
            assert abs(err)<1e-7
            rows.append(dict(k=k,body='LE' if k%2 else 'SE',day=t,ut=ut(t),
                             **state_summary(cl,t),geometry=compact(cl,k,t,geom,log,'user_window')))
    assert digest()==before
    return dict(profile=profile,start=start,end=end,phases=rows,constants_unchanged=True,
                historical_correction_changes_effective_mean_rates=family!='root',
                predictions_sha256=fingerprint(rows),reference_access=False,
                warning='Later historical extrapolation; not the frozen ABH_ROOT, and not an exact modern ephemeris.' if family!='root' else 'Frozen original profile.')

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--predict',nargs=2,metavar=('START','END'),help='Independent prediction window, end exclusive')
    ap.add_argument('--profile',choices=PROFILES,default='root/baseline',help='Explicit opt-in to a historical profile')
    args=ap.parse_args()
    with investigation('reverse_transmitted_samskara',question='Do the independently transmitted historical corrections resolve eclipse residuals?',
                       verses=['MB IV.1 Haridatta quote','Siddhāntadīpikā after V.77 vv.4–7,87–95','AB IV.41,48','TS IV.12–17,VIII.1–7'],
                       units='civil days, longitude degrees, angular arcminutes, yojanas, NASA UT downstream',
                       backend='exact annual source terms, native jyā and cone, later geometry separate') as log:
        result=predict_window(*args.predict,args.profile,log) if args.predict else run(log)
        print(json.dumps(result,ensure_ascii=False,separators=(',',':'),allow_nan=False))
