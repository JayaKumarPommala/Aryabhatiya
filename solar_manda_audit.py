"""Solar-only source audit. All reference access downstream of the native hash.

ABH_ROOT and the combined historical profile stay immutable. A traditional
muktaka is reconstructed separately, not activated in the engine. A literal
fixed-offset circle is a geometric interpretation control, not an assertion
that all of Nilakantha's commentary prescribes that algorithm.
"""
from fractions import Fraction as F
from functools import lru_cache
from statistics import mean
import hashlib, json, math
import canon as c
from aryabhatiya import calendar_jd, circle, delta
from diagnostics import investigation
from eclipse_residual_audit import scan
from gola import root
from kali_state_audit import Clock, ROOT, source_counts
from lunar_projection_audit import ProjectionClock, govinda, govinda_inverse, manda, get_gap
from mean_clock_audit import frozen as previous_frozen, START, END
from pattern_audit import QS, R, SR
from recent_eclipses import ut
from tithi_clock_audit import fingerprint

GRETIL='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'
MB='https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/'
NIL='https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_dvitIyo_bhAgaH/'
SOURCES=[
 ['AB I.9–10; Bhāskara, cached 919–955','savituḥ dvā aṣṭasaptatibhāgāḥ; sūkṣmatvāt ācāryasya na atra ādaraḥ','78° stated; very slow apsidal motion discussed separately. The supplementary muktaka is not a root revolution count.',GRETIL],
 ['Bhāskara I on I.9, cached 941–952','aṣṭikṛtādryaṣṭinavājaiḥ … daśaghanaguṇitaiḥ … viśvān … bhagaṇān','Printed Shukla Table 8 reads 119167416000 years and 13 turns; kalpa-year count explicitly 1986123730. Reconstruct historically; no apsis motion installed.',GRETIL],
 ['MB IV.4–6,9–12; Govindasvāmin','स्वपरिध्याहताऽशीत्या भक्ता क्षयधनं फलम्','Direct signed jyā /80 proportion in arcminutes; scale epicycle components with karṇa until agreement.',MB],
 ['AB III.18–19; Nīlakaṇṭha, TSS 110','प्रतिमण्डलभूविवरं व्यासार्धं स्वोच्चनीचवृत्तस्य','Literal equal-radius fixed-offset construction as a separate geometry reading. The commentary also explains variable manda circumference; do not conflate them.',NIL],
 ['Govindasvāmin, MB IV.19–22','चापीकरणदोषादेवान्तरं भवति','The commentary explicitly discusses differences from the arc conversion and the subsequent interpolation refinement.',MB],
]
# From the transmitted muktaka, not a fit or a change to canon.py.
MUKTAKA_YEARS=119167416000
MUKTAKA_TURNS=13
PROFILES=('combined','raw_arc','fixed_circle','muktaka_control')

def frozen():
    h=previous_frozen()
    h['mean_clock_audit.py']=hashlib.sha256((ROOT/'mean_clock_audit.py').read_bytes()).hexdigest()
    return h

def muktaka_angle(d):
    years=F(c.KALI_YEARS)+F(d)*c.SUN/c.DAYS
    return (years*MUKTAKA_TURNS*360/MUKTAKA_YEARS)%360

def solar(a,profile):
    """All equations in degrees, karṇa in jyā units. Same original QS and table."""
    q=float(QS)
    e,K=manda(a,QS,govinda,govinda_inverse)
    if profile=='raw_arc':
        e=-q*govinda(a)/60
    elif profile=='fixed_circle':
        # AB III.18–19 literal equal circles, fixed offset qR; vector
        # components in the local mean radial frame, not a modern orbital fit.
        x=R+q*govinda(90-a); y=q*govinda(a)
        K=math.hypot(x,y)
        e=-govinda_inverse(R*y/K)
    return e,K

class SolarClock(ProjectionClock):
    def __init__(self,counts,variant):
        super().__init__(counts,'both');self.variant=variant
    @lru_cache(maxsize=32768)
    def state(self,t,mode):
        n=super().state(t,mode)
        if self.variant=='combined':return n
        n=n.copy()
        a=n['sun_anomaly']
        if self.variant=='muktaka_control':
            a=delta(n['sun_mean']-float(muktaka_angle(t)))
        e,K=solar(a,self.variant)
        n.update(sun_anomaly=a,sun_manda=e,sun=circle(n['sun_mean']+e),
                 sun_distance=float(SR)*K/R)
        return n

def stats(v):
    return dict(mean=mean(v),mae=mean(map(abs,v)),min=min(v),max=max(v))

def source_boundary():
    # 499 epoch is the 3600 elapsed Kali-year checkpoint, not a JPL fit.
    dates={'kali_zero':0,'year_3600':F(3600*c.DAYS,c.SUN),
           'commentary_1986123730':F((1986123730-c.KALI_YEARS)*c.DAYS,c.SUN),
           'today':calendar_jd('2026-12-29T12:00:00')-c.EPOCH_UT}
    vals={k:dict(deg=float(muktaka_angle(d)),offset_arcsec=float((muktaka_angle(d)-78)*3600)) for k,d in dates.items()}
    assert c.APOGEE[0]==78 and QS==F(3,80) and muktaka_angle(dates['year_3600'])==78
    assert MUKTAKA_YEARS==60*(c.KALI_YEARS+3600)
    return dict(years=MUKTAKA_YEARS,turns=MUKTAKA_TURNS,kalpa_start_years=c.KALI_YEARS,
                rate_deg_year=str(F(360*MUKTAKA_TURNS,MUKTAKA_YEARS)),
                period_is_60_times_499_kalpa_year=True,checkpoints=vals,
                installed=False,table_witness='K. S. Shukla, Aryabhatiya (1976), Gitika section, Table 8')

def grid(log):
    q=float(QS);g=[]
    for i in range(2881):
        a=i/8
        values={n:solar(a,n) for n in PROFILES[:3]}
        # Literal repeatedly scaled epicycle: only compare converged karṇa.
        b=q*govinda(a)/R;u=q*govinda(90-a)/R;K=R;steps=0
        for _ in range(64):
            nxt=math.hypot(b*K,R+u*K);steps+=1
            if abs(nxt-K)<1e-10:break
            K=nxt
        else:raise ArithmeticError(a)
        g.append((a,values,nxt,steps))
        if i%120==0:log('solar_grid_witness',anomaly=a,variants=values,iterated_karna=nxt,steps=steps)
    out=dict(samples=len(g),solar_paridhi_deg=float(QS*360),ratio=str(QS),fixed_apsis_deg=c.APOGEE[0],
             amplitudes_arcmin={p:max(abs(r[1][p][0])*60 for r in g) for p in PROFILES[:3]},
             max_eq_shift_arcmin={p:max(abs(r[1][p][0]-r[1]['combined'][0])*60 for r in g) for p in PROFILES[:3]},
             max_karna_shift={p:max(abs(r[1][p][1]-r[1]['combined'][1]) for r in g) for p in PROFILES[:3]},
             max_iterated_karna_difference=max(abs(r[2]-r[1]['combined'][1]) for r in g),
             max_iterations=max(r[3] for r in g),
             combined_half_turn_symmetry_arcsec=max(abs(g[i][1]['combined'][0]+g[i+1440][1]['combined'][0])*3600 for i in range(1440)))
    return out

def note(cl,d):
    n=cl.state(d,'direct')
    return dict(anomaly=n['sun_anomaly'],sun_mean=n['sun_mean'],sun_manda=n['sun_manda'],
                sun_distance=n['sun_distance'],sun=n['sun'])

def native(log):
    before=frozen();counts=source_counts();cl=Clock(counts)
    boundary=source_boundary();log('muktaka_source_reconstruction',**boundary)
    g=grid(log);log('solar_full_cycle',**g)
    clocks={n:SolarClock(counts,n) for n in PROFILES}
    a,b=(calendar_jd(x)-c.EPOCH_UT for x in (START,END));rows=[]
    for k in range(int(a/float(cl.H))-2,int(b/float(cl.H))+3):
        t0,_=cl.phase(k,'direct')
        if not a<=t0<b:continue
        angle=180*(k%2);center=float(k*cl.H);p={}
        for n,clock in clocks.items():
            t=root(lambda x:get_gap(clock,x,angle,True),center-1.5,center+1.5)
            gap=get_gap(clock,t,angle,True);assert abs(gap)<1e-7
            geo=scan(clock,k,t,'full','tangent',True)
            s=note(clock,t)
            p[n]=dict(day=t,ut=ut(t),gap_deg=gap,kind=geo['kind'],peak=geo['peak'],
                      durations={e:v.get('duration',0.) for e,v in geo['edges'].items()},
                      solar=s)
            log('native_solar_phase',k=k,angle=angle,profile=n,**p[n],geometry=geo)
        rows.append(dict(k=k,angle=angle,root=t0,profiles=p))
    # Reproduce the fixed calendar sampling schedule from the previous drift
    # audit without loading its vectors or reference times in the forward pass.
    windows={}
    for y in [-3101,*range(-3000,401,200),499,*range(600,2001,200),2026]:
        start=(c.EPOCH_UT if y==-3101 else calendar_jd('499-03-21T12:00:00') if y==499 else
               calendar_jd('2026-12-29T12:00:00')-360 if y==2026 else calendar_jd(f'{y}-01-01T12:00:00'))
        w=[]
        for i in range(16):
            jd=start+24*i;d=jd-c.EPOCH_UT
            # The solar model is independent of lunar historical corrections.
            sm=float(cl.angle(d,cl.s));A=delta(sm-c.APOGEE[0])
            r=dict(jd=jd,sun_mean=sm,anomaly=A,sun_manda=solar(A,'combined')[0])
            w.append(r);log('native_epoch_solar',year=y,**r)
        windows[str(y)]=w
    assert len(rows)==148 and len(windows)==29 and before==frozen()
    return dict(rows=rows,windows=windows,grid=g,source_boundary=boundary,sources=SOURCES,
                profiles=list(PROFILES),frozen_sha256=before,constants_changed=False,
                controls_installed=False,reference_before_predictions=False)

def decomposition(n,b):
    """Reference-only counterfactual at its anomaly; never passed to a solver.
    First harmonic -2e sin(A) is a descriptive modern reference approximation,
    not an engine formula. The three terms telescope exactly.
    """
    ar=delta(b['sun_mean']-b['sun_apsis'])
    E=n['sun_manda'];same=solar(ar,'combined')[0]
    first=math.degrees(-2*b['sun_ecc']*math.sin(math.radians(ar)))
    r=dict(native_anomaly_deg=n['anomaly'],reference_anomaly_deg=ar,
           anomaly_difference_deg=delta(n['anomaly']-ar),
           native_eq_arcmin=60*E,reference_eq_arcmin=60*b['sun_eq'],
           reference_first_harmonic_amplitude_arcmin=60*math.degrees(2*b['sun_ecc']),
           orientation_arcmin=60*(E-same),amplitude_and_native_shape_arcmin=60*(same-first),
           reference_higher_order_arcmin=60*(first-b['sun_eq']),
           residual_arcmin=60*(E-b['sun_eq']))
    r['closure_arcmin']=r['residual_arcmin']-sum(r[k] for k in
           ('orientation_arcmin','amplitude_and_native_shape_arcmin','reference_higher_order_arcmin'))
    assert abs(r['closure_arcmin'])<1e-9
    return r

def compare(p,log):
    from drift_audit import reference
    qs=json.loads((ROOT/'evidence/nasa_quarter_phases_2021_26.json').read_text())['phases']
    syz=[r for r in qs if r['angle']%180==0]
    prior=json.loads((ROOT/'validation/lunar_projection.json').read_text())
    prior={q['date']:q for q in prior['rows'] if q['angle']%180==0}
    evidence=json.loads((ROOT/'evidence/de441_drift.json').read_text());assert evidence['model']=='DE441'
    vectors={round(v[0],8):v for v in evidence['rows']}
    def ref(jd):
        v=min(evidence['rows'],key=lambda r:abs(r[0]-jd))
        assert abs(v[0]-jd)<2e-8,(jd,v[0])
        return reference(v)
    rows=[];recent=[];clocks={n:SolarClock(source_counts(),n) for n in PROFILES}
    for q,b in zip(p['rows'],syz,strict=True):
        jd=calendar_jd(b['ut']);d=jd-c.EPOCH_UT;assert abs(q['root']-d)<1 and q['angle']==b['angle']
        old=prior[b['ut']]
        v=q['profiles'];base=v['combined']
        r=dict(k=q['k'],angle=q['angle'],ut=b['ut'],period=old['period'],id=old['id'],expected=old['expected'],
               errors_min={n:(x['day']-d)*1440 for n,x in v.items()},
               shifts_seconds={n:(x['day']-base['day'])*86400 for n,x in v.items()},
               kinds={n:x['kind'] for n,x in v.items()})
        assert base['kind']==old['profiles']['both']['kind'] and abs(r['errors_min']['combined']-old['profiles']['both']['visual_error_min'])<1e-5
        if r['period']=='recent':
            rb=ref(jd);de=decomposition(note(clocks['combined'],d),rb)
            de.update(ut=r['ut'],equation_residuals_arcmin={n:60*(note(clock,d)['sun_manda']-rb['sun_eq']) for n,clock in clocks.items()})
            recent.append(de);log('same_clock_solar_decomposition',**de)
        rows.append(r);log('phase_comparison',**r)
    summary={}
    for win in ('all','recent'):
        rs=[r for r in rows if win=='all' or r['period']=='recent']
        summary[win]=dict(count=len(rs),profiles={n:dict(**stats([r['errors_min'][n] for r in rs]),
            max_shift_seconds=max(abs(r['shifts_seconds'][n]) for r in rs),
            class_matches=sum(r['kinds'][n]==r['expected'] for r in rs),
            changed_classes=sum(r['kinds'][n]!=r['kinds']['combined'] for r in rs)) for n in PROFILES})
    epochs=[]
    for y,ww in p['windows'].items():
        rr=[]
        for n in ww:
            b=ref(n['jd']);de=decomposition(n,b);rr.append(de)
            log('epoch_solar_decomposition',year=y,jd=n['jd'],**de)
        epochs.append(dict(year=int(y),count=len(rr),
             **{k:stats([r[k] for r in rr]) for k in ('anomaly_difference_deg','reference_first_harmonic_amplitude_arcmin','orientation_arcmin','amplitude_and_native_shape_arcmin','reference_higher_order_arcmin','residual_arcmin')}))
    keys=('anomaly_difference_deg','reference_first_harmonic_amplitude_arcmin','orientation_arcmin','amplitude_and_native_shape_arcmin','reference_higher_order_arcmin','residual_arcmin','closure_arcmin')
    assert len(recent)==49
    return dict(phase_comparison=rows,summary=summary,reference_samples=recent,
          reference_summary={k:stats([r[k] for r in recent]) for k in keys},
          reference_variants={n:stats([r['equation_residuals_arcmin'][n] for r in recent]) for n in PROFILES},epochs=epochs,
          reference_caveat='Instantaneous EMB osculating proxy decomposition, not independently determined mean elements. No substitution is used for prediction.')

if __name__=='__main__':
    with investigation('solar_manda_frozen',verses=['1.9','1.10','1.12','3.18','3.19','3.21','3.22','3.25'],
                       units='civil days from existing Kali; degrees; arcminutes; jyā; UT; no reference input',
                       question='Can source geometry or the traditional solar mandocca motion resolve the residual?') as log:
        p=native(log);h=fingerprint(p);log('predictions_frozen',sha256=h)
        q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
        print(json.dumps(dict(p,**q,predictions_sha256=h),ensure_ascii=False,allow_nan=False,separators=(',',':')))
