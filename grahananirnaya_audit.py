"""Literal Grahaṇanirṇaya parvānta correction and independent controls.

Only the geocentric midpoint is moved; the frozen longitude roots are not.
No local solar observer, fitted offset, or astronomical constant is introduced.
"""
import hashlib
import json
import math
from collections import Counter
from statistics import mean

import canon as c
from aryabhatiya import calendar_jd, delta
from combined_audit import digest
from diagnostics import investigation
from intersection_audit import kind
from kali_state_audit import ROOT, source_counts
from nilakantha_audit import MBClock, nil_rate, classify, metrics, spherical
from pata_audit import minimize
from pattern_audit import jy, aj, latitude
from recent_eclipses import ut
from season_clock_audit import AUDIT_PERIODS

GOLA='https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_golapAdaH_saTIkaH/'
LV='https://archive.org/details/tantrasangrahagargayanilakanthasomastuvanlaghuvruttisankarwariersuranandkunjanpi_688_g'
TS='https://ganita.souravkulkarni.com/tantrasangraha/content/chapter_04.html'
WITNESSES=[
    ('AB IV.44, Nīlakaṇṭha, TSS185 p.102','परमक्षेपकोटिघ्नः पातोनार्कभुजागुणः','Multiply the folded Sun-minus-node jyā by maximum-latitude koṭi, divide by actual-latitude koṭi; add the squared latitude jyā to the squared quotient, take root and arc.',GOLA),
    ('Same, final two lines','पर्वान्ते युक्पदे क्षेपे शोधयेत् विषमे पदे','Apply the angular-arc difference divided by relative daily motion: add in even quarters, subtract in odd quarters. Sixty nāḍīs per day.',GOLA),
    ('Śaṅkara Vāriyar, Laghuvivṛti IV.27, TSS188 pp.106–107','इष्टविक्षेपकोट्या','The OCR of the printed parallel independently preserves the division, square-root/arc sequence and quadrant direction; it explicitly distinguishes the earlier parvānta from corrected eclipse middle. OCR is noisy; no manuscript collation.',LV),
    ('Tantrasaṅgraha IV.23–27','मध्ये स्यात् परमग्रहः','Refine the two contact half-durations independently; their midpoint is the alternative source-described maximum-grasp time. Not a correction to mean motion.',TS),
]

def j_exact(a):return c.R*math.sin(math.radians(a))
def a_exact(y):return math.degrees(math.asin(y/c.R))

def correction(arg,beta,relative_rate,mode):
    """Interpret iṣṭavikṣepa as the latitude at longitude-equality parva.
    Use the same angular units throughout. An out-of-domain inverse is logged
    and rejected, not clipped into a fabricated eclipse time.
    """
    u=arg%360; q=int(u//90)+1
    b=min(u%180,180-u%180); sign=1 if q%2==0 else -1
    J,A=(jy,aj) if mode=='table' else (j_exact,a_exact)
    # The same frozen latitude inclination, also in the trig control.
    B=J(b);K=J(90-c.INCL[1]);L=J(90-abs(beta));V=J(abs(beta))
    quotient=B*K/L
    radicand=quotient**2+V**2
    chord=math.sqrt(radicand)
    r=dict(argument_deg=u,folded_deg=b,quadrant=q,sign=sign,beta_deg=beta,
           jya=B,parama_koti=K,ishta_koti=L,ishta_jya=V,quotient=quotient,
           radicand=radicand,result_jya=chord,relative_rate_deg_day=relative_rate)
    if chord>c.R+1e-10:
        return dict(r,valid=False,reason='jyā exceeds radius')
    arc=A(min(c.R,chord));raw=arc-b
    shift=sign*abs(raw)/relative_rate
    return dict(r,valid=True,arc_deg=arc,raw_difference_deg=raw,
                difference_deg=abs(raw),nadis=shift*60,shift_min=shift*1440)

def native(clock,log):
    periods={}
    for period,(start,end) in AUDIT_PERIODS.items():
        lo,hi=(calendar_jd(v)-c.EPOCH_UT for v in (start,end))
        ks=[k for k in range(int(lo/float(clock.H))-1,int(hi/float(clock.H))+2)
            if lo<=clock.phase(k,'direct')[0]<hi]
        rows=[]
        for k in ks:
            t,err=clock.phase(k,'direct');n=clock.state(t,'direct');solar=k%2==0
            rate=nil_rate(n);rel=rate[1]-rate[0]
            b=latitude(n['moon']-n['pata'],'inverse')
            shifts={m:correction(n['sun']-n['pata'],b,rel,m) for m in ('table','exact_jya')}
            def sep(d):
                s=clock.state(d,'direct')
                return spherical(delta(s['moon']-s['sun']-(0 if solar else 180)),latitude(s['moon']-s['pata'],'inverse'))
            dmin,middle=minimize(sep,t)
            baseline=classify(clock,k,t,'cone')
            native_geom=baseline if solar else classify(clock,k,t,'spherical')
            profiles={}
            for mode,q in shifts.items():
                if not q['valid']:
                    profiles[mode]=dict(status='domain_rejected',kind=baseline['kind'],recentered=False)
                    continue
                when=t+q['shift_min']/1440
                # Classify via a dynamic full-window search, not a single point.
                g=classify(clock,k,when,'cone')
                q.update(day=when,ut=ut(when),centre_residual_min=(when-middle)*1440,
                         separation_arcmin=sep(when))
                profiles[mode]=dict(status='evaluated',kind=g['kind'],recentered=True,
                    minima=g['minima'],snapshot_kind=kind(
                        metrics(clock.state(when,'direct'),solar,'cone'),solar),
                    max_gap_delta=max(abs(g['minima'][e]['gap']-p['gap']) for e,p in baseline['minima'].items()))
            contact={}
            if not solar:
                for e,p in native_geom['minima'].items():
                    if 'first_day' in p:
                        v=(p['first_day']+p['last_day'])/2
                        contact[e]=dict(first_day=p['first_day'],last_day=p['last_day'],
                            midpoint_day=v,shift_min=(v-t)*1440,centre_residual_min=(v-middle)*1440,
                            before_min=(t-p['first_day'])*1440,after_min=(p['last_day']-t)*1440)
            r=dict(k=k,body='SE' if solar else 'LE',day=t,ut=ut(t),phase_gap_deg=err,
                   state=n,baseline=baseline,profiles=profiles,corrections=shifts,
                   centre=dict(day=middle,shift_min=(middle-t)*1440,separation_arcmin=dmin),
                   contact_midpoint=contact)
            log('native_midpoint',period=period,**r);rows.append(r)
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
            if r['baseline']['kind']!=r['expected'] or any(g['kind']!=r['baseline']['kind'] for g in r['profiles'].values()):
                cases.append(r)
            log('reference_comparison',period=period,k=r['k'],expected=r['expected'],id=r['reference_id'],
                phase_residual_min=r['phase_residual_min'],baseline=r['baseline']['kind'],
                classes={k:v['kind'] for k,v in r['profiles'].items()})
    for p,rows in (*periods.items(),('all',[r for v in periods.values() for r in v])):
        s={}
        for mode in ('baseline','table','exact_jya'):
            key=lambda r:r['baseline']['kind'] if mode=='baseline' else r['profiles'][mode]['kind']
            cnt=Counter('match' if key(r)==r['expected'] else 'miss' if key(r)=='none'
                else 'extra' if r['expected']=='none' else 'type' for r in rows)
            s[mode]=dict(count=len(rows),matches=cnt['match'],miss=cnt['miss'],extra=cnt['extra'],wrong_type=cnt['type'],
                         changed=sum(key(r)!=r['baseline']['kind'] for r in rows))
            if mode=='baseline':continue
            valid=[r for r in rows if r['corrections'][mode]['valid']]
            lunar=[r for r in valid if r['contact_midpoint']]
            eclipses=[r for r in valid if r['baseline']['kind']!='none']
            def maxval(rs,key):return max((abs(r['corrections'][mode][key]) for r in rs),default=0)
            s[mode].update(valid=len(valid),rejected=len(rows)-len(valid),
                max_shift_min=maxval(valid,'shift_min'),max_eclipse_shift_min=maxval(eclipses,'shift_min'),
                max_lunar_eclipse_shift_min=maxval(lunar,'shift_min'),max_lunar_centre_error_min=maxval(lunar,'centre_residual_min'),
                max_gap_delta=max((r['profiles'][mode]['max_gap_delta'] for r in valid),default=0),
                negative_raw=sum(r['corrections'][mode]['raw_difference_deg']<0 for r in valid),
                direction_agrees=sum(r['corrections'][mode]['shift_min']*r['centre']['shift_min']>=0 for r in valid),
                rejected_eclipses=sum(r['baseline']['kind']!='none' for r in rows if not r['corrections'][mode]['valid']),
                snapshot_changed=sum(r['profiles'][mode]['snapshot_kind']!=r['baseline']['kind'] for r in valid))
        lunar=[r for r in rows if 'outer' in r['contact_midpoint']]
        s['contact']=dict(count=len(lunar),max_shift_min=max((abs(r['contact_midpoint']['outer']['shift_min']) for r in lunar),default=0),
            max_centre_error_min=max((abs(r['contact_midpoint']['outer']['centre_residual_min']) for r in lunar),default=0))
        s['phase']=dict(early=sum(r['phase_residual_min']<0 for r in rows),mae_min=mean(abs(r['phase_residual_min']) for r in rows))
        summaries[p]=s
    log('summary',summaries=summaries)
    return dict(periods=periods,cases=cases,summaries=summaries)

def run(log):
    freeze=digest();rows=native(MBClock(source_counts()),log)
    sha=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
    log('prediction_freeze',sha256=sha,phases=sum(map(len,rows.values())))
    result=compare(rows,log)
    assert freeze==digest()
    return dict(source=dict(witnesses=WITNESSES),frozen_sha256=freeze,predictions_sha256=sha,
                constants_unchanged=True,observer_locations=False,observational_initialization=False,
                reference_used_before_predictions=False,**result)

if __name__=='__main__':
    with investigation('grahananirnaya_midpoint',question='Does the transmitted quadrant-signed midpoint correction repair eclipse classification?',
        verses=['AB IV.43–44 Nīlakaṇṭha','Tantrasaṅgraha IV.23–27 Śaṅkara'],
        units='Kali civil days, degrees, jyā R-units, nāḍīs, arcmin, yojana, frozen UT',
        model='literal inherited jyā and exact jyā control; geocentric contact midpoint; untouched native phase and cone') as log:
        print(json.dumps(run(log),ensure_ascii=False,allow_nan=False,separators=(',',':')))
