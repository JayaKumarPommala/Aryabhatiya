"""Audit the frozen mean-relative clock, not a fitted lunar correction.

Exact integer calendar closure at every elapsed dawn; a source-derived
sub-year sensitivity control for the existing historical (not ABH_ROOT)
profile; reference-blind native phase and eclipse predictions.  The
Dṛggaṇita's new rates and dhruvas are documented but never propagated.
"""
from fractions import Fraction as F
from statistics import mean
from pathlib import Path
from collections import Counter
import hashlib, json, math
import canon as c
from aryabhatiya import calendar_jd, delta
from diagnostics import investigation
from kali_state_audit import ROOT, source_counts, Clock
from reverse_samskara_audit import ANCHOR, PARAMESVARA
from lunar_projection_audit import ProjectionClock, get_gap, frozen as prior_frozen, scan
from gola import root
from tithi_clock_audit import fingerprint
from recent_eclipses import ut

START, END = '2021-01-01','2026-12-29'
SOURCES = [
    ['AB I.3–5; III.3,5–6,10; Bhāskara I', 'viśeṣaśeṣāḥ; adhikavarṣāṇi; ekopāyatā',
     'Pair-revolution differences, elapsed days, excess lunar months and omitted tithis are equivalent with the remainders retained (cached lines 4383–86, 4688–4737).',
     'https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'],
    ['Parameśvara, Siddhāntadīpikā after MB V.77, vv.5–7,93–94',
     'राहोर्द्वादशांशहीनास्तुङ्गस्य केवलः; कालान्तरे तु संस्कारश्चिन्त्यताम्',
     'Historical correction to the Moon, apsis and node, excluding the Sun; reconsider at later times, including different civil-day counts. Not permission to alter frozen rates.',
     'https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/13/'],
    ['Dṛggaṇita I.i.10–12,22–24; I.ii.1–2, K. V. Sarma (1963), pp.2–5',
     'निजगुणनिघ्नं द्युगणं स्वहरेण हरेत्; कल्यादिध्रुवसहितम्',
     'New multipliers, divisors and Kali-zero dhruvas; distinct observational canon, not an omitted step of AB. Page image p.5 confirms dhruvas.',
     'https://exhibits.cooponscitech.in/files/original/38994/Drgganita_of_Paramesvara.pdf'],
]

def frozen():
    h=prior_frozen()
    h['lunar_projection_audit.py']=hashlib.sha256((ROOT/'lunar_projection_audit.py').read_bytes()).hexdigest()
    return h

def dawn(d,D,S,M):
    # Integer civil day d. Each quotient/remainder comes from the same d,
    # not from the floor of a preceding quantity with its residue lost.
    N,T=M-S,30*(M-S)
    sm,sr=divmod(12*S*d,D)
    ad,ar=divmod((N-12*S)*d,D)
    lm,lr=divmod(N*d,D)
    ti,tr=divmod(T*d,D)
    av,vr=divmod((T-D)*d,D)
    # Both carries follow from Euclidean division; omitted-tithi count
    # is already exactly the gap between completed tithis and dawns.
    carry=(sr+ar)//D
    assert lm==sm+ad+carry and lr==(sr+ar)%D
    assert ti-av==d and tr==vr
    back=ti-ti*(T-D)//T
    assert back==d
    return sm,sr,ad,ar,lm,lr,ti,tr,av,vr,carry,back

def calendar_audit(cl,log):
    D,S,M=cl.D,cl.s,cl.m;N=M-S;T=30*N
    today=int(calendar_jd('2026-12-29T12:00:00')-c.EPOCH_UT)
    carries=0; first={}; trace=[]
    # Source-derived year boundaries, rather than Gregorian New Year.
    nextyear=0
    for d in range(today+1):
        sm,sr,ad,ar,lm,lr,ti,tr,av,vr,carry,back=dawn(d,D,S,M)
        carries+=carry
        if carry not in first:first[carry]=d
        if d==nextyear or d==today or d==1651700 or d==first[carry]:
            year=d*S//D
            row=dict(day=d,solar_year=year,solar_months=sm,solar_remainder=sr,
                     adhikamasa=ad,adhika_remainder=ar,lunar_months=lm,lunar_remainder=lr,
                     tithis=ti,tithi_remainder=tr,avama=av,avama_remainder=vr,
                     month_carry=carry,reconstructed_day=back)
            log('calendar_quotient_remainder',**row)
            if d in (0,first[carry],1651700,today):trace.append(row)
            if d==nextyear:nextyear=((year+1)*D+S-1)//S
    out=dict(civil_days=D,solar_revolutions=S,lunar_revolutions=M,synodic_months=N,
             tithis=T,adhikamasa=N-12*S,avama=T-D,source_year_days=str(F(D,S)),
             source_month_days=str(F(D,N)),source_tithi_days=str(F(D,T)),
             last_day=today,dawns_checked=today+1,omitted_tithi_closure_failures=0,
             reconstructed_day_failures=0,month_carry_failures=0,month_carry_days=carries,
             first_carry_day=first[1],trace=trace)
    log('calendar_exact_summary',**out)
    return out

class FractionalClock(ProjectionClock):
    """Sub-year sensitivity ONLY: extend the transmitted completed-year rate
    to the elapsed fraction of a solar year. No fitted term or rate change.
    Not asserted as a textually authorized replacement."""
    def correction_terms(self,t):
        saka=F(t)*self.s/self.D-3179
        return saka,tuple(rate*(saka-ANCHOR)/60 for rate in PARAMESVARA)

def mean_motion_note(cl,log):
    # These source numbers are not used by any clock.  Compare even the
    # leading ratios before the Dṛggaṇita's further periodic corrections.
    ratios={'sun':F(116,42370),'moon':F(143,3907),'mandocca':F(74,239171),'pata':-F(29,197041)}
    canon=dict(sun=F(cl.s,cl.D),moon=F(cl.m,cl.D),mandocca=F(cl.a,cl.D),pata=F(cl.p,cl.D))
    rows=[dict(body=k,arya_turns_day=str(canon[k]),drgganita_leading_turns_day=str(v),
               difference_arcmin_day=float((v-canon[k])*21600),
               difference_exact=str((v-canon[k])*21600)) for k,v in ratios.items()]
    # Page image, Sarma p.5, I.ii.1 explicitly gives these two additive
    # zero positions, so their relative difference cannot be a common yaw.
    sun=20*60+22;moon=3*3600+15*60+2
    out=dict(leading_ratios=rows,zero_sun_arcsec=sun,zero_moon_arcsec=moon,
             zero_relative_arcsec=moon-sun,arya_zero_relative_arcsec=0,
             periodic_corrections_excluded=True,installed=False,
             annual_phase_step_arcmin=str(PARAMESVARA[0]),
             annual_steps_arcmin=[str(x) for x in PARAMESVARA],
             max_unfinished_year_mean_relative_arcsec=float(abs(PARAMESVARA[0])*60))
    assert all(v!=canon[k] for k,v in ratios.items())
    log('distinct_observational_canon',**out)
    return out

def native(log):
    before=frozen();counts=source_counts();cl=Clock(counts)
    cal=calendar_audit(cl,log);note=mean_motion_note(cl,log)
    # Existing combined historical profile vs non-adopted within-year
    # sensitivity. Use the exact same geometry and root selection.
    annual=ProjectionClock(counts,'both');fractional=FractionalClock(counts,'both')
    a,b=(calendar_jd(x)-c.EPOCH_UT for x in (START,END));rows=[]
    for k in range(int(a/float(cl.H))-2,int(b/float(cl.H))+3):
        t0,err=cl.phase(k,'direct')
        if not a<=t0<b:continue
        angle=180*(k%2);center=float(k*cl.H);p={}
        for name,clock in [('annual',annual),('fractional_control',fractional)]:
            t=root(lambda x:get_gap(clock,x,angle,True),center-1.5,center+1.5)
            gap=get_gap(clock,t,angle,True);assert abs(gap)<1e-7
            v=scan(clock,k,t,'full','tangent',True)
            s=clock.state(t,'direct');year,terms=clock.correction_terms(t)
            p[name]=dict(day=t,ut=ut(t),gap_deg=gap,kind=v['kind'],saka=str(year),
                         correction_arcmin=[float(x*60) for x in terms],
                         mean_elongation_deg=delta(s['moon_mean']-s['sun_mean']))
            log('native_phase',k=k,angle=angle,profile=name,state=s,geometry=v,**p[name])
        p['root']=dict(day=t0,ut=ut(t0))
        rows.append(dict(k=k,angle=angle,profiles=p))
    # Independent, fixed observation-free solar-year sampling grid matches
    # the previous JPL epoch-window request dates. No vectors here.
    years=range(600,2001,200)
    windows={}
    for year in (*years,2026):
        start=calendar_jd(f'{year}-01-01T12:00:00') if year!=2026 else calendar_jd('2026-12-29T12:00:00')-360
        records=[]
        for i in range(16):
            jd=start+24*i;d=jd-c.EPOCH_UT
            r=dict(jd=jd,root_deg=float((cl.angle(d,cl.m-cl.s))%360),
                   historical_deg=delta(annual.state(d,'direct')['moon_mean']-annual.state(d,'direct')['sun_mean']),
                   correction_arcmin=float(annual.correction_terms(d)[1][0]*60))
            records.append(r);log('native_epoch_mean_elongation',year=year,**r)
        windows[str(year)]=records
    assert len(rows)==148 and frozen()==before
    return dict(calendar=cal,source_boundary=note,rows=rows,windows=windows,
                historical_checkpoint=dict(day=1651700,saka=1343,
                    annual_correction_arcmin=[float(x*60) for x in annual.correction_terms(1651700)[1]]),
                sources=SOURCES,frozen_sha256=before,constants_changed=False,
                observational_initialization=False,reference_before_predictions=False,
                fractional_control_adopted=False)

def compare(p,log):
    from drift_audit import reference, average
    qs=json.loads((ROOT/'evidence/nasa_quarter_phases_2021_26.json').read_text())['phases']
    syz=[r for r in qs if r['angle']%180==0]
    previous=json.loads((ROOT/'validation/lunar_projection.json').read_text())
    previous={q['date']:q for q in previous['rows'] if q['angle']%180==0}
    out=[]
    for q,b in zip(p['rows'],syz,strict=True):
        jd=calendar_jd(b['ut']);d=jd-c.EPOCH_UT
        assert q['angle']==b['angle'] and abs(q['profiles']['root']['day']-d)<1
        prior=previous[b['ut']];v=prior['profiles']['both']
        errors={name:(r['day']-d)*1440 for name,r in q['profiles'].items()}
        assert abs(errors['annual']-v['visual_error_min'])<1e-5
        assert q['profiles']['annual']['kind']==v['kind']
        row=dict(k=q['k'],angle=q['angle'],ut=b['ut'],period=prior['period'],id=prior['id'],
                 expected=prior['expected'],errors_min=errors,
                 kinds={k:v['kind'] for k,v in q['profiles'].items() if k!='root'},
                 fractional_shift_seconds=(q['profiles']['fractional_control']['day']-q['profiles']['annual']['day'])*86400)
        out.append(row);log('phase_reference',**row)
    summary={}
    for name in ('all','recent'):
        r=[q for q in out if name=='all' or q['period']=='recent']
        summary[name]=dict(count=len(r),max_shift_seconds=max(abs(q['fractional_shift_seconds']) for q in r),
            changed_classes=sum(q['kinds']['annual']!=q['kinds']['fractional_control'] for q in r),
            profiles={k:dict(mae_min=mean(abs(q['errors_min'][k]) for q in r),bias_min=mean(q['errors_min'][k] for q in r),
                class_matches=sum(q['kinds'].get(k)==q['expected'] for q in r) if k!='root' else None)
                for k in ('root','annual','fractional_control')})
    ev=json.loads((ROOT/'evidence/de441_drift.json').read_text());assert ev['model']=='DE441'
    w=[];vectors={round(v[0],8):v for v in ev['rows']}
    for year,rs in p['windows'].items():
        rows=[]
        for r in rs:
            v=vectors[round(r['jd'],8)];assert abs(v[0]-r['jd'])<2e-8
            b=reference(v);ref=delta(b['moon_mean']-b['sun_mean'])
            row=dict(**r,reference_proxy_deg=ref,root_residual_arcmin=60*delta(r['root_deg']-ref),
                       historical_residual_arcmin=60*delta(r['historical_deg']-ref))
            assert abs(delta((row['historical_residual_arcmin']-row['root_residual_arcmin']-r['correction_arcmin'])/60))<1e-8
            rows.append(row);log('epoch_reference_proxy',year=year,**row)
        w.append(dict(year=int(year),count=len(rows),rows=rows,
                      root_circular_mean_arcmin=60*average([r['root_residual_arcmin']/60 for r in rows]),
                      historical_circular_mean_arcmin=60*average([r['historical_residual_arcmin']/60 for r in rows]),
                      mean_correction_arcmin=mean(r['correction_arcmin'] for r in rows),
                      root_spread_arcmin=max(r['root_residual_arcmin'] for r in rows)-min(r['root_residual_arcmin'] for r in rows)))
    log('downstream_summary',summary=summary,windows=[{k:v for k,v in r.items() if k!='rows'} for r in w])
    return dict(phase_comparison=out,summary=summary,epoch_comparison=w,
                epoch_reference='NASA JPL DE441 instantaneous two-body osculating proxy, not unique mean orbital elements',
                phase_reference='NASA GSFC phase and eclipse catalogues (cached, minute precision)')

def run(log):
    p=native(log);h=fingerprint(p);log('prediction_freeze',sha256=h)
    r=compare(p,log);assert fingerprint(p)==h and p['frozen_sha256']==frozen()
    return dict(p,predictions_sha256=h,**r)

if __name__=='__main__':
    with investigation('mean_relative_calendar_clock',question='Can omitted-tithi/intercalary carries or the historical elapsed-year scale explain the remaining eclipse timing bias?',
                       sources=SOURCES,units='elapsed civil days, exact integer remainder, degrees, arcminutes, arcseconds, UT',backend='frozen counts, existing combined source profile; Dṛggaṇita excluded; reference downstream') as log:
        print(json.dumps(run(log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
