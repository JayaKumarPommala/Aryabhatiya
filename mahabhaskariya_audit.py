"""MB IV.1–30,64 / V.2–7,30–31,71–76: frozen Kali eclipse experiment.

Source-alternative rules and numerical controls remain separate from ABH_ROOT.
No modern state, fit, observer or astronomical constant changes. All predictions
finish before NASA catalogue files are opened. Chapter V's local solar parallax
is deliberately not used in a site-free global-type calculation.
"""
from collections import Counter
from functools import lru_cache
from itertools import product
from fractions import Fraction
import hashlib
import json
import math
from statistics import mean

import canon as c
from aryabhatiya import calendar_jd, circle, delta
from combined_audit import digest
from diagnostics import investigation
from gola import root
from intersection_audit import cone_geometry, kind
from kali_state_audit import Clock, ROOT, source_counts
from pattern_audit import jy, aj, karna, latitude, QS, QM, MR, SR
from pata_audit import minimize
from recent_eclipses import ut
from season_clock_audit import AUDIT_PERIODS

MB='https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/'
ROOT_TEXT='https://sa.wikisource.org/wiki/महाभास्करीयम्'
SOURCE=[
    ('Bhāskara I','IV.1–6, 9–24, 29–32, 64; V.2–7, 30–31, 71–76',ROOT_TEXT),
    ('Govindasvāmin','IV.1–24; inverse proportion, aviseṣa, jyā segments',MB+'08/'),
    ('Govindasvāmin','IV.24–36; bhujāntara, tithi and vyatīpāta',MB+'09/'),
    ('Govindasvāmin','IV.64 (numbered 11.63 in this transcription)',MB+'11/'),
    ('Govindasvāmin / Siddhāntadīpikā','V.30–31; inverse true-distance proportion',MB+'12/'),
    ('Govindasvāmin / Siddhāntadīpikā','V.6–7, 30–31, 71–76: discs, shadow, chord',MB+'13/'),
]
# Sanskrit passages manually checked against printed-edition electronic witnesses.
# The source record is not a new manuscript collation or an automatic OCR proof.
WITNESSES=[
    ('IV.4–6','स्वपरिध्याहतेऽशीत्या','jyā multiplied by epicycle /80, arcminutes'),
    ('IV.9–12','यावत्तुल्यो भवेत्कर्णः','repeat karṇa until successive values agree'),
    ('IV.13','स्वेनाविशेषकर्णेन','divide mean daily motion by own final karṇa, times R'),
    ('IV.18','ह्यस्तनाद्यतनयोर्यो विशेषो','elapsed vs following daily advance'),
    ('IV.64','गन्तव्ययाततिथिशेषहते रवीन्द्वोः','parva remainder times daily motion / relative motion'),
    ('V.30–31','ज्यां खसप्ताश्विभिः क्षुण्णां कलाकर्णेन संहरेत्','latitude in arcminutes, 270 times jyā / lunar karṇa'),
    ('V.73','भूव्यासगुणिते शेषे छायादैर्घ्यहृते फलम्','shadow section by similar triangles'),
    ('V.74–76','समलिप्तेन्दुविक्षेपस्थित्यर्धकालादमुपातेन','commentary: repeat chord with changed lunar latitude'),
]
# Distinguish alternative longitudinal methods from the ABH_ROOT fixed inverse
# latitude; all combinations of these three longitudes and two latitude readings.
# Full factorial; "epicycle" uses the literal IV.9–12 iteration for K
# with the IV.4–6 longitude. Every combination is a sensitivity audit, not
# a license to select values from NASA outcomes.
PROFILES={}
for lon,lat,geo in product(('direct','jya','eccentric','epicycle'),
                           ('fixed','distance'),('cone','chord','shortcut')):
    name='baseline' if (lon,lat,geo)==('direct','fixed','cone') else '/'.join((lon,lat,geo))
    PROFILES[name]=(lon,lat,geo)
RATES=('karna','jiva','daily')
WINDOW=.35
MEAN_RATES=(360*c.SUN/c.DAYS,360*c.MOON/c.DAYS)
APSIS_RATE=360*c.APSIS/c.DAYS

def source_karna(anomaly,q,method):
    """IV.9–12: epicycle components; IV.19–20: eccentric component.
    Iterate the original triangle in jyā units, retaining every step.
    """
    q=float(q); b,k=jy(anomaly),jy(90-anomaly)
    K=c.R; steps=[]
    for _ in range(64):
        nxt=(math.hypot(q*b*K/c.R,c.R+q*k*K/c.R) if method=='epicycle'
             else math.hypot(b,k+q*K))
        steps.append(nxt)
        if abs(nxt-K)<1e-9:
            return nxt,steps
        K=nxt
    raise ArithmeticError(('karna failed',anomaly,q,method))

class MBClock(Clock):
    @lru_cache(maxsize=65536)
    def state(self,t,mode):
        if mode not in ('jya','epicycle'):return super().state(t,mode)
        n=super().state(t,'direct').copy()
        # MB IV.4–6 direct bhujāphala given as arcminutes (not inverse jyā).
        for name,a,q in [('sun',n['sun_anomaly'],QS),('moon',n['moon_anomaly'],QM)]:
            e=-float(q)*jy(a)/60
            n[name+'_manda']=e
            n[name]=circle(n[name+'_mean']+e)
            if mode=='epicycle':
                K,_=source_karna(a,q,'epicycle')
                n[name+'_distance']=float(SR if name=='sun' else MR)*K/c.R
        return n

def karna_rates(n):
    return tuple(rate*float(radius)/n[name+'_distance']
                 for name,radius,rate in zip(('sun','moon'),(SR,MR),MEAN_RATES))

def jiva_rates(n):
    # IV.14 solar current cell; IV.15–17 Moon uses the sum of signed
    # interpolated jyā pieces over the *elapsed* anomaly advance, incl. apsis.
    s,m=n['sun_anomaly'],n['moon_anomaly']
    dS,dM=MEAN_RATES
    # For a crossed quadrant use a signed table derivative; no observed speed.
    i=math.floor((s%360)/c.STEP)
    a=i*c.STEP
    sun=dS-float(QS)*(jy(a+c.STEP)-jy(a))*dS/(60*c.STEP)
    moon=dM-float(QM)*(jy(m)-jy(m-(dM-APSIS_RATE)))/60
    return sun,moon

def daily_rates(clock,t,mode,direction):
    a,b=(t-1,t) if direction=='backward' else (t,t+1)
    p,q=clock.state(a,mode),clock.state(b,mode)
    return tuple(delta(q[name]-p[name]) for name in ('sun','moon'))

def rates(clock,t,mode,method,direction):
    n=clock.state(t,mode)
    if method=='karna':return karna_rates(n)
    if method=='jiva':return jiva_rates(n)
    return daily_rates(clock,t,mode,direction)

def phase_gap(clock,t,k,mode):
    n=clock.state(t,mode)
    return delta(n['moon']-n['sun']-180*(k%2))

def parva_iteration(clock,k,mode,method,anchor,direction):
    """IV.64 single day-proportion, then repeat as numerical control."""
    t=anchor; steps=[]
    for i in range(40):
        e=phase_gap(clock,t,k,mode); S,M=rates(clock,t,mode,method,direction)
        v=t-e/(M-S)
        steps.append(dict(day=t,phase_gap_deg=e,sun_rate_deg_day=S,moon_rate_deg_day=M,
                          shift_nadi=(v-t)*60))
        if abs(v-t)<1e-9:
            return dict(day=v,steps=steps,residual_deg=phase_gap(clock,v,k,mode))
        t=v
    raise ArithmeticError(('IV.64 iteration failed',k,mode,method,direction,steps))

def beta(n,mode):
    u=n['moon']-n['pata']
    if mode=='fixed':return latitude(u,'inverse')
    K=n['moon_distance']*c.R/float(MR)
    return (60*c.INCL[1])*jy(u)/K/60

def geometry(n,solar,lat,method):
    b=beta(n,lat)
    S,M=n['sun_distance'],n['moon_distance']
    # MB V.2's printed mean distances round the exact distances already frozen.
    # No replacement. V.5 angular disc and V.71–73 geometric shadow.
    Ds,Dm=c.R*c.SUN_D/S,c.R*c.MOON_D/M
    L=S*c.EARTH_D/(c.SUN_D-c.EARTH_D)
    shadow=c.EARTH_D*(L-M)/L
    Dsh=c.R*shadow/M
    bs,bm=(x*60 for x in karna_rates(n))
    # V.6–7: coefficients given by the source, including seconds terms.
    shortS=5*bs/9*(1+1/240)
    shortM=bm/25*(1-1/240)
    shortSh=bm*(1/10+1/(16*60))
    # No observer position. Solar geometry is the existing spatial cone,
    # explicitly an extension (not MB's local lambana/nati).
    if solar or method=='cone':
        q=cone_geometry(S,M,delta(n['moon']-n['sun']),b,solar)
        gaps=q['gaps']; units='yojana'
    else:
        d1,d2=(Dm,Dsh) if method=='chord' else (shortM,shortSh)
        x=60*delta(n['moon']-n['sun']-180)
        sep=math.hypot(x,60*b)
        gaps=dict(outer=sep-(d1+d2)/2,inner=sep-(d2-d1)/2)
        units='arcmin'
    return dict(beta_deg=b,gaps=gaps,units=units,shadow_diameter_yojana=shadow,
                disc_arcmin=dict(sun=Ds,moon=Dm,shadow=Dsh),
                shortcut_arcmin=dict(sun=shortS,moon=shortM,shadow=shortSh))

def predict(clock,k,profile,t,err):
    mode,lat,method=PROFILES[profile];solar=k%2==0
    @lru_cache(None)
    def q(t):return geometry(clock.state(t,mode),solar,lat,method)
    p=q(t); minima={}
    for name in p['gaps']:
        gap,day=minimize(lambda x:q(x)['gaps'][name],t)
        minima[name]=dict(gap=gap,day=day,beta_deg=q(day)['beta_deg'])
    n=clock.state(t,mode)
    return dict(day=t,ut=ut(t),phase_residual_deg=err,kind=kind({n:v['gap'] for n,v in minima.items()},solar),
                sun=n['sun'],moon=n['moon'],pata=n['pata'],mandocca=n['mandocca'],
                sun_distance=n['sun_distance'],moon_distance=n['moon_distance'],
                sun_manda=n['sun_manda'],moon_manda=n['moon_manda'],
                minima=minima,**p)

def lunar_contact(clock,k,phase,lat,geometry_mode,rate_mode,log,period):
    """V.74–76: repeatedly displace Moon from parva by estimated half-chord.
    For this literal approximate local calculation hold node, distance,
    diameters and daily motions at phase. Compare a separate moving-chord
    search with all quantities recomputed, not an observer prediction.
    """
    n=clock.state(phase,'jya'); q=geometry(n,False,lat,geometry_mode)
    S,M=rates(clock,phase,'jya',rate_mode,'backward')
    sizes=q['disc_arcmin' if geometry_mode=='chord' else 'shortcut_arcmin']
    dr=dict(outer=(sizes['shadow']+sizes['moon'])/2,
            inner=(sizes['shadow']-sizes['moon'])/2)
    @lru_cache(None)
    def moving(t):return geometry(clock.state(t,'jya'),False,lat,geometry_mode)['gaps']
    result={}
    for name,R0 in dr.items():
        min_gap,peak=minimize(lambda t:moving(t)[name],phase)
        row=dict(min_geometry_gap_arcmin=min_gap)
        if min_gap<0:
            a=root(lambda t:moving(t)[name],phase-WINDOW,peak)
            b=root(lambda t:moving(t)[name],peak,phase+WINDOW)
            row['moving_duration_min']=(b-a)*1440
        for direction,side in (('first',-1),('last',1)):
            t=phase;steps=[];status='not_converged'
            for i in range(64):
                p=n|dict(moon=circle(n['moon']+M*(t-phase)))
                b=beta(p,lat)*60
                rad=R0*R0-b*b
                if rad<=0:
                    status='no_initial_chord' if i==0 else 'lost_chord'
                    steps.append(dict(day=t,radius_arcmin=R0,beta_arcmin=b,radicand=rad));break
                nxt=phase+side*math.sqrt(rad)/(60*(M-S))
                steps.append(dict(day=t,beta_arcmin=b,radicand=rad,next_day=nxt,
                                  shift_nadi=(nxt-phase)*60))
                if abs(nxt-t)<1e-9:
                    t=nxt;status='converged';break
                t=nxt
            row[direction]=dict(status=status,iterations=len(steps))
            if status=='converged':
                row[direction].update(day=t,ut=ut(t),moving_gap_arcmin=moving(t)[name])
            log('lunar_chord_iteration',period=period,k=k,latitude=lat,diameters=geometry_mode,
                rate=rate_mode,sun_motion_deg_day=S,moon_motion_deg_day=M,contact=name,
                side=direction,status=status,steps=steps,moving_min_gap=min_gap)
        if row['first']['status']==row['last']['status']=='converged':
            row['literal_duration_min']=(row['last']['day']-row['first']['day'])*1440
            if 'moving_duration_min' in row:
                row['duration_delta_min']=row['literal_duration_min']-row['moving_duration_min']
        result[name]=row
    return result

def native(clock,log):
    runs={}
    maxK=0.; maxpasses=0; maxround=0.; max_height_error=0.; max_lat_difference=0.; max_shortcut_shadow=0.
    for period,(start,end) in AUDIT_PERIODS.items():
        lo,hi=(calendar_jd(x)-c.EPOCH_UT for x in (start,end))
        ks=[k for k in range(int(lo/float(clock.H))-1,int(hi/float(clock.H))+2)
            if lo<=clock.phase(k,'direct')[0]<hi]
        runs[period]=[]
        for k in ks:
            phases={mode:clock.phase(k,mode) for mode in ('direct','jya','eccentric','epicycle')}
            row=dict(k=k,body='LE' if k%2 else 'SE',profiles={},rates={},contacts={})
            for mode,(phase,err) in phases.items():
                n=clock.state(phase,mode)
                # Search a source-only dawn bracket using daily states.
                d=math.floor(float(k*clock.H))
                while phase_gap(clock,d,k,mode)>0:d-=1
                while phase_gap(clock,d+1,k,mode)<0:d+=1
                for method in RATES:
                    for anchor,dir in ((d,'forward'),(d+1,'backward')):
                        r=parva_iteration(clock,k,mode,method,anchor,dir)
                        first=anchor+r['steps'][0]['shift_nadi']/60
                        summary=dict(first_error_min=(first-phase)*1440,
                                     iter_error_s=(r['day']-phase)*86400,
                                     residual_deg=r['residual_deg'],iterations=len(r['steps']),
                                     first_rates=[r['steps'][0][x] for x in ('sun_rate_deg_day','moon_rate_deg_day')])
                        row['rates'][mode+'/'+method+'/'+dir]=summary
                        log('parva_iteration',period=period,k=k,mode=mode,method=method,anchor=anchor,
                            direction=dir,phase=phase,**r)
                for body,qq,rad in (('sun',QS,SR),('moon',QM,MR)):
                    a=n[body+'_anomaly']
                    ep,e=source_karna(a,qq,'epicycle');ec,f=source_karna(a,qq,'eccentric')
                    prior=karna(a,qq)
                    # Due to interpolated jyā, b²+k² can differ slightly from R².
                    # Log BOTH literal constructions, not an empirical correction.
                    maxK=max(maxK,abs(ec-prior));maxround=max(maxround,abs(ep-ec))
                    maxpasses=max(maxpasses,len(e),len(f))
                    assert abs(ec-prior)<1e-8
                    log('karna',period=period,k=k,mode=mode,body=body,anomaly=a,
                        epicycle=e,eccentric=f,analytic=prior,residual=ec-prior,
                        tabular_closure=ep-ec)
            for p,(mode,lat,geo) in PROFILES.items():
                row['profiles'][p]=predict(clock,k,p,*phases[mode])
            a=row['profiles']['baseline']
            v=row['profiles']['direct/distance/cone']
            max_lat_difference=max(max_lat_difference,abs(a['beta_deg']-v['beta_deg'])*60)
            n=clock.state(phases['direct'][0],'direct')
            projected_linear=n['moon_distance']*math.radians(v['beta_deg'])
            expected_linear=float(MR)*math.radians(c.INCL[1]*jy(n['moon']-n['pata'])/c.R)
            max_height_error=max(max_height_error,abs(projected_linear-expected_linear))
            max_shortcut_shadow=max(max_shortcut_shadow,abs(v['disc_arcmin']['shadow']-v['shortcut_arcmin']['shadow']))
            log('viksepa_distance_cancellation',k=k,period=period,projected_linear_yojana=projected_linear,
                expected_linear_yojana=expected_linear,residual_yojana=projected_linear-expected_linear)

            if k%2:
                for lat,geo,rate in product(('fixed','distance'),('chord','shortcut'),RATES):
                    row['contacts']['/'.join((lat,geo,rate))]=lunar_contact(
                        clock,k,phases['jya'][0],lat,geo,rate,log,period)
            runs[period].append(row)
            log('native_phase',period=period,**row)
    return runs,dict(max_eccentric_analytic_delta_arcmin=maxK,
                     max_epicycle_eccentric_delta_arcmin=maxround,max_karna_iterations=maxpasses,
                     max_viksepa_change_arcmin=max_lat_difference,max_linear_height_closure_yojana=max_height_error,
                     max_shadow_shortcut_delta_arcmin=max_shortcut_shadow,
                     latitude_mean_slope=str(Fraction(270,c.R)))

def compare(runs,log):
    summaries={};cases=[];rows=[]
    for period,rr in runs.items():
        data=json.loads((ROOT/('evidence/nasa_'+period+'.json')).read_text())
        for r,p in zip(rr,data['phases'],strict=True):
            day=calendar_jd(p['ut'])-c.EPOCH_UT
            assert r['body']==p['body'] and abs(day-r['profiles']['baseline']['day'])<1
            n=p.get('nasa') or next((x for x in data['eclipses'] if x['id'][:2]==r['body'] and abs(calendar_jd(x['td'])-calendar_jd(p['ut']))<1),None)
            r.update(period=period,reference_phase=p['ut'],reference_id=n['id'] if n else '',expected=n['kind'] if n else 'none')
            for q in r['profiles'].values():
                q['residual_min']=(q['day']-day)*1440
                q['match']=q['kind']==r['expected']
            r['baseline_discrepancy']=not r['profiles']['baseline']['match']
            # Every baseline discrepancy plus any altered classification.
            if r['baseline_discrepancy'] or any(q['kind']!=r['profiles']['baseline']['kind'] for q in r['profiles'].values()):cases.append(r)
            rows.append(r)
            log('comparison',**r)
    for p in (*runs,'all'):
        rr=rows if p=='all' else runs[p]
        summaries[p]={}
        for profile in PROFILES:
            status=Counter('match' if r['profiles'][profile]['match'] else
                           'extra' if r['expected']=='none' else 'miss' if r['profiles'][profile]['kind']=='none' else 'type' for r in rr)
            pp=[r['profiles'][profile] for r in rr]
            summaries[p][profile]=dict(count=len(rr),matches=status['match'],miss=status['miss'],
                extra=status['extra'],wrong_type=status['type'],
                improved=sum(r['baseline_discrepancy'] and q['match'] for r,q in zip(rr,pp)),
                regressed=sum(not r['baseline_discrepancy'] and not q['match'] for r,q in zip(rr,pp)),
                early=sum(q['residual_min']<0 for q in pp),
                phase_mae_min=mean(abs(q['residual_min']) for q in pp),
                max_phase_shift_min=max(abs(q['day']-r['profiles']['baseline']['day'])*1440 for r,q in zip(rr,pp)),
                matched_eclipse_types=sum(r['expected']!='none' and q['match'] for r,q in zip(rr,pp)))
    rate_summary={}
    for key in rows[0]['rates']:
        rr=[r['rates'][key] for r in rows]
        rate_summary[key]=dict(max_single_step_error_min=max(abs(r['first_error_min']) for r in rr),
                               max_iter_error_s=max(abs(r['iter_error_s']) for r in rr),
                               max_iterations=max(r['iterations'] for r in rr))
    contact_summary={}
    for key in next(r['contacts'] for r in rows if r['contacts']):
        vals=[v for r in rows if r['contacts'] for v in r['contacts'][key].values()]
        statuses=Counter(v[side]['status'] for v in vals for side in ('first','last'))
        ds=[abs(v['duration_delta_min']) for v in vals if 'duration_delta_min' in v]
        contact_summary[key]=dict(statuses=dict(statuses),pairs=len(vals),duration_comparisons=len(ds),
          max_duration_delta_min=max(ds,default=0),max_iterations=max(v[s]['iterations'] for v in vals for s in ('first','last')))
    log('summary',periods=summaries,rates=rate_summary,contacts=contact_summary)
    # Full vectors were hashed/logged. Keep complete detailed cases, but compress
    # the 148 phase control ledger to type / phase / residual / min gaps.
    compact={p:[dict(k=r['k'],body=r['body'],reference_id=r['reference_id'],
                     reference_phase=r['reference_phase'],expected=r['expected'],
                     profiles={k:dict(kind=v['kind'],day=v['day'],residual_min=v['residual_min'],
                                      min_gaps={n:g['gap'] for n,g in v['minima'].items()},
                                      units=v['units']) for k,v in r['profiles'].items()})
                for r in rr] for p,rr in runs.items()}
    return dict(periods=compact,cases=cases,summaries=summaries,rate_summary=rate_summary,contact_summary=contact_summary)

def run(log):
    frozen=digest();counts=source_counts();clock=MBClock(counts)
    log('sources',references=SOURCE,witnesses=WITNESSES,counts=counts)
    log('distance_ledger',derived_mean_sun_yojana=str(SR),derived_mean_moon_yojana=str(MR),
        rounded_mb_sun=459585,rounded_mb_moon=34377,rounded_equal=[round(SR)==459585,round(MR)==34377])
    pred,checks=native(clock,log)
    sha=hashlib.sha256(json.dumps(pred,sort_keys=True).encode()).hexdigest()
    log('prediction_frozen',sha256=sha,checks=checks,phases=sum(map(len,pred.values())),
        profiles=PROFILES)
    out=compare(pred,log)
    assert frozen==digest()
    return dict(source=dict(links=[dict(author=a,work=b,url=u) for a,b,u in SOURCE],witnesses=WITNESSES),
                frozen_sha256=frozen,predictions_sha256=sha,checks=checks,profiles=PROFILES,
                constants_unchanged=True,observer_locations=False,observational_initialization=False,
                reference_used_before_predictions=False,**out)

if __name__=='__main__':
    with investigation('mahabhaskariya_chapters_iv_v',question='Source-only longitude, rate, viksepa, shadow and eclipse discrepancies',
        verses=['MB IV.1–32,64','MB V.2–7,30–31,71–76','AB I.3–12','AB II.31','AB III.17–25','AB IV.34–44'],
        units='Kali civil days, UT, degrees, arcminutes, yojanas; signed phase and contact gaps',
        model='all 24 declared profiles, 3 rates at adjacent dawns, no reference before freeze') as log:
        print(json.dumps(run(log),ensure_ascii=False,allow_nan=False,separators=(',',':')))
