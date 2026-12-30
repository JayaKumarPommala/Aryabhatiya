"""Bhāskara I on III.5–6: direct sphuṭatithi without separate longitudes.

Reconstruct the alternate source procedure exactly; preserve all constants, the
Kali calendar mapping and first manda. NASA is read only after native freeze.
The later second longitude is a separately labelled geometric control, never
used for the calendrical tithi or as a correction to the frozen model.
"""
import base64, gzip, hashlib, json, math, re
from fractions import Fraction as F
from statistics import mean
from collections import Counter
from aryabhatiya import calendar_jd, delta, Engine
from combined_audit import digest
from diagnostics import investigation
from kali_state_audit import ROOT, SOURCE_SHA, Clock, source_counts
from pattern_audit import correction, QS, QM
from evection_audit import second
from recent_eclipses import ut
import canon as c

START='2021-01-01'
END='2026-12-29'
SRC='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'
NASA='https://eclipse.gsfc.nasa.gov/phase/phases2001.html'
WITNESSES=[
 (4383,4386,'viśeṣaśeṣāḥ','Differences of revolution counts give pair conjunctions.'),
 (4588,4590,'raveḥ ardhodayāt','Civil days are counted from half-risen Sun to half-risen Sun.'),
 (4679,4687,'sa atītaḥ','Elapsed count versus current day; one addition labels the current integer day.'),
 (4688,4691,'candravarṣāṇi','4,452,778 lunar years; convert remainder into months, days, nāḍīs.'),
 (4691,4696,'trirāśirahitam','Use lunar anomaly revolutions, subtract three signs; divide lunar phala in arcminutes by twelve.'),
 (4697,4704,'ṛṇadhanavyatyāsam','Subtract 132,778 excess years from lunar years for solar years; subtract 2 months 18 solar days; solar phala has reversed sign.'),
 (4705,4715,'madhyamabhuktyantareṇa','Convert tithi residue by mean/true relative daily rate.'),
 (4724,4737,'ekopāyatā','With/without intercalations and omitted tithis are equivalent pathways.'),
 (4975,4985,'kaliyugāhargaṇaḥ','Kali shortcut retains quarter residues and exact revolution remainder.'),
]
PHASE_NAMES=['New Moon','First quarter','Full Moon','Last quarter']

def source_check():
    s=(ROOT/'index.html').read_text()
    d=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',s)[1])))
    lines='\n'.join(v[1] for v in d.values()).splitlines()
    assert hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()==SOURCE_SHA
    assert len(lines)==7296
    for a,b,p,_ in WITNESSES: assert p in ' '.join(lines[a-1:b]),(a,b,p)
    def number(a):return int(re.search(r'\[(\d+)\]',lines[a-1])[1])
    lunar,excess=number(4689),number(4697)
    assert lunar*12==c.MOON-c.SUN and lunar-excess==c.SUN
    return dict(sha256=SOURCE_SHA,lines=7296,lunar_years=lunar,excess_years=excess,
                source=SRC,witnesses=[dict(start=a,end=b,phrase=p,meaning=m) for a,b,p,m in WITNESSES])

class Tithi:
    def __init__(self,clock,source):
        self.clock=clock; self.D=clock.D
        self.L=source['lunar_years']; self.X=source['excess_years']
        self.N=self.L*12; self.T=self.N*30
        self.rate=F(360*self.N,self.D) # degrees/day
        self.mean_daily_arcmin=float(60*self.rate)
        self.day_per_tithi=F(self.D,self.T)

    def state(self,t,target):
        # Direct lunar-year and excess-year fractions; no individual Moon
        # longitude, no calls to the frozen orbital state in this route.
        t=F(t); lunar=t*self.L/self.D; excess=t*self.X/self.D
        n=lunar*360 # completed mean tithis, as a continuous exact number
        solar_year=lunar-excess
        sa=(solar_year*360-78)%360 # 2 signs + 18 degrees
        ma=(t*(self.clock.m-self.clock.a)*360/self.D-90)%360
        sm=correction(float(sa),QS); mm=correction(float(ma),QM)
        # Signed phala (arcmin) / 12 => tithi-nāḍīs; opposite Sun sign.
        mean_nadi=float((n-target)*60)
        moon_nadi=mm*5; sun_nadi=-sm*5
        return dict(mean_tithi_nadi=mean_nadi,lunar_anomaly_deg=float(ma),
                    solar_anomaly_deg=float(sa),lunar_phala_arcmin=mm*60,
                    solar_phala_arcmin=sm*60,lunar_nadi=moon_nadi,solar_nadi=sun_nadi,
                    true_tithi_nadi=mean_nadi+moon_nadi+sun_nadi)

    def civil(self,t):
        # III.5–6: exact proportional tithi day count versus omitted fraction.
        t=F(t); total=t*self.T/self.D; omitted=total*(self.T-self.D)/self.T
        assert total-omitted==t
        current=t//1+1
        return dict(tithi_exact=str(total),omitted_tithi_exact=str(omitted),
                    elapsed_day_exact=str(total-omitted),current_day_label=current)

    def gap(self,t,target):
        return self.state(t,target)['true_tithi_nadi']

    def ratio(self,t,target):
        # Relative true daily motion on the selected native taddina.
        d=math.floor(t)
        g=(self.gap(d+1,target)-self.gap(d,target))*12
        assert g>0
        # The text's two trairāśikas collapse to mean-rate/true-rate.
        # tithi nāḍī residue -> corresponding mean civil nāḍī, then ratio.
        step=-self.gap(t,target)*12/g
        return t+step,g,step

def solve(f,center):
    a,b=center-1.5,center+1.5
    assert f(a)<0<f(b),(center,f(a),f(b))
    for _ in range(52):
        m=(a+b)/2
        if m==a or m==b:break
        if f(m)<0:a=m
        else:b=m
    return min((a,b),key=lambda v:abs(f(v)))

def native(log):
    source=source_check();clock=Clock(source_counts());direct=Tithi(clock,source)
    before=digest(); engine=Engine()
    a,b=(calendar_jd(s)-c.EPOCH_UT for s in (START,END))
    # Units are half-tithis. All 30 tithi boundaries (even) plus two
    # quadratures (15,45 in a 60-half-tithi cycle), including all syzygies.
    indices=[j for j in range(math.floor(a*2/float(direct.day_per_tithi))-4,
                              math.ceil(b*2/float(direct.day_per_tithi))+5)
             if j%2==0 or j%60 in (15,45)]
    out=[]; checks=[]; max_angle=0; max_root=0; max_iter=0; max_single=0
    for j in indices:
        target=F(j,2); center=float(target*direct.day_per_tithi)
        t=solve(lambda u:direct.gap(u,target),center)
        if not a<=t<b:continue
        angle=float((target*12)%360)
        baseline=solve(lambda u:delta(engine.phase(u)-angle),center)
        state=direct.state(t,target); actual=delta(engine.phase(t)-angle)
        max_angle=max(max_angle,abs(actual-state['true_tithi_nadi']/5))
        diff=(t-baseline)*86400; max_root=max(max_root,abs(diff))
        # Form residue after correction, then source mean/true gati conversion.
        first,g,step=direct.ratio(center,target)
        it=first; steps=[dict(day=center,true_daily_relative_arcmin=g,step_day=step)]
        for i in range(16):
            nxt,g,step=direct.ratio(it,target)
            steps.append(dict(day=it,true_daily_relative_arcmin=g,step_day=step))
            if abs(nxt-it)<1e-9:break
            it=nxt
        else:raise ArithmeticError('tithi iteration failed')
        max_iter=max(max_iter,abs(it-t)*86400);max_single=max(max_single,abs(first-t)*1440)
        civil=direct.civil(t)
        q=dict(j=j,target_tithi=str(target),phase_deg=angle,day=t,mean_day=center,
               baseline_day=baseline,root_diff_s=diff,iteration_diff_s=(it-t)*86400,
               first_step_diff_min=(first-t)*1440,first_step_rate_arcmin=steps[0]['true_daily_relative_arcmin'],
               **state)
        log('native_tithi',**q,civil=civil,iteration=steps)
        checks.append((j,diff,q['iteration_diff_s'],q['first_step_diff_min']))
        if j%15==0:
            # Independent later-geometry control only; not used for calendar.
            def visual(u):
                st=clock.state(u,'direct')
                return delta(st['moon']-st['sun']+second(st)['longitude_correction_deg']-angle)
            v=solve(visual,center)
            q.update(ut=ut(t),visual_day=v,visual_ut=ut(v),
                     visual_shift_min=(v-t)*1440,phase_name=PHASE_NAMES[int(angle//90)],
                     visual_longitude_correction_deg=second(clock.state(t,'direct'))['longitude_correction_deg'])
            out.append(q);log('native_quarter',**q)
    assert max_root<.001 and max_iter<.001 and max_angle<1e-6
    # Check inclusive label at exact/near boundary, and no artificial shift.
    edge=[dict(input=str(t),**direct.civil(t)) for t in [F(0),F(1,2),F(1),F(3,2),F(1873000),F(1873000)+F(1,86400)]]
    ledger=dict(lunar_years=direct.L,excess_years=direct.X,solar_years=direct.L-direct.X,
                synodic_months=direct.N,tithis=direct.T,omitted_tithis=direct.T-direct.D,
                civil_days=direct.D,mean_month_exact=str(F(direct.D,direct.N)),
                mean_month_days=float(F(direct.D,direct.N)),mean_tithi_days_exact=str(direct.day_per_tithi),
                mean_relative_arcmin_day=direct.mean_daily_arcmin)
    summary=dict(boundaries=len(checks),integer_tithi_boundaries=sum(j%2==0 for j,*_ in checks),
                 quarter_phases=len(out),max_native_root_diff_s=max_root,max_iteration_diff_s=max_iter,
                 max_single_step_diff_min=max_single,max_angular_closure_deg=max_angle,
                 exact_civil_checks=len(checks)+len(edge),civil_edge=edge,first_last_j=[checks[0][0],checks[-1][0]])
    assert digest()==before
    return dict(source=source,ledger=ledger,native_summary=summary,native_phases=out,
                frozen_sha256=before,constants_unchanged=True,observer_locations=False,
                observational_initialization=False,reference_used_before_predictions=False)

def fingerprint(p):
    return hashlib.sha256(json.dumps(p,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def compare(p,log):
    # Explicit separate phase data file contains all four quarters, NASA UT.
    ref=json.loads((ROOT/'evidence/nasa_quarter_phases_2021_26.json').read_text())
    rows=p['native_phases']; rr=ref['phases']
    assert len(rows)==len(rr),(len(rows),len(rr))
    out=[]
    for a,b in zip(rows,rr,strict=True):
        t=calendar_jd(b['ut'])-c.EPOCH_UT
        assert a['phase_deg']==b['angle'] and abs(a['day']-t)<1,(a,b)
        row=dict(a,reference_ut=b['ut'],reference_day=t,
                 first_error_min=(a['day']-t)*1440,visual_error_min=(a['visual_day']-t)*1440)
        out.append(row);log('reference_phase',**row)
    def summary(rs,key):
        errors=[x[key] for x in rs]
        return dict(count=len(errors),early=sum(x<0 for x in errors),mean_min=mean(errors),
                    mae_min=mean(map(abs,errors)),min_min=min(errors),max_min=max(errors),
                    minimax_constant_shift_lower_bound_min=(max(errors)-min(errors))/2)
    groups={}
    for name,rs in [('all',out),('syzygies',[r for r in out if r['phase_deg']%180==0]),
                    ('quadratures',[r for r in out if r['phase_deg']%180!=0]),
                    *[(n,[r for r in out if r['phase_name']==n]) for n in PHASE_NAMES]]:
        groups[name]={k:summary(rs,k+'_error_min') for k in ('first','visual')}
        groups[name]['improved']=sum(abs(r['visual_error_min'])+1e-6<abs(r['first_error_min']) for r in rs)
        groups[name]['regressed']=sum(abs(r['visual_error_min'])>abs(r['first_error_min'])+1e-6 for r in rs)
    # Epoch translation cancels in differences at the same pair's predicted
    # timestamps. This is an interval diagnostic, not a shifted-orbit fit.
    intervals=[]
    for a,b in zip(out,out[1:]):
        residual=((b['day']-a['day'])-(b['reference_day']-a['reference_day']))*1440
        visual=((b['visual_day']-a['visual_day'])-(b['reference_day']-a['reference_day']))*1440
        intervals.append(dict(from_ut=a['reference_ut'],to_ut=b['reference_ut'],from_angle=a['phase_deg'],
                              interval_residual_min=residual,visual_interval_residual_min=visual))
    def interval_stats(key):
        errors=[r[key] for r in intervals]
        return dict(count=len(errors),min_min=min(errors),max_min=max(errors),
                    mae_min=mean(map(abs,errors)))
    interval_summary=dict(first=interval_stats('interval_residual_min'),visual=interval_stats('visual_interval_residual_min'))
    for r in intervals:log('epoch_free_interval',**r)
    # Existing century reference summaries used only as independent controls.
    historical=json.loads((ROOT/'validation/phases.json').read_text())['controls']
    historical=[dict(first=y,count=sum(r['count'] for r in historical if r['first']==y),
             mean_min=sum(r['count']*r['corrected_min'] for r in historical if r['first']==y)/sum(r['count'] for r in historical if r['first']==y))
                for y in sorted({r['first'] for r in historical})]
    # No fitting: century means cannot be reconciled by a universal translation.
    hist=historical+[dict(first=2021,count=groups['syzygies']['first']['count'],mean_min=groups['syzygies']['first']['mean_min'])]
    hbound=(max(r['mean_min'] for r in hist)-min(r['mean_min'] for r in hist))/2
    log('summary',groups=groups,intervals=interval_summary,historical=hist,historical_bound_min=hbound)
    return dict(reference_source=NASA,rows=out,groups=groups,interval_summary=interval_summary,
                historical=hist,historical_constant_translation_bound_min=hbound)

def run(log,native_only=False):
    p=native(log); h=fingerprint(p)
    log('prediction_freeze',sha256=h)
    if native_only:return dict(p,predictions_sha256=h)
    q=compare(p,log)
    assert fingerprint(p)==h and digest()==p['frozen_sha256']
    return dict(p,predictions_sha256=h,**q)

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--native-only',action='store_true'); args=ap.parse_args()
    with investigation('bhaskara_direct_tithi',question='III.5 direct tithi and epoch-independent phase clock',
                       source=SRC,window=[START,END],time='frozen Kali elapsed civil days; NASA UT downstream',
                       units='degrees, arcminutes, tithi nadi, civil days',backend='exact fractions, native jyā') as log:
        print(json.dumps(run(log,args.native_only),ensure_ascii=False,separators=(',',':')))
