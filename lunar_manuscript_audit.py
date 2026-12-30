"""Sūryadeva's apparatus, quadrant manda and penumbral taxonomy audit.

All native states and contact minima are frozen before the catalogue opens.
No new rates, epochs, constants, or case-dependent choices are installed.
"""
import csv
import hashlib
import json
import math
from fractions import Fraction as F
from functools import lru_cache
from statistics import mean
import canon as c
from aryabhatiya import calendar_jd, circle, delta
from diagnostics import investigation
from eclipse_pipeline_audit import cls, literal_state, signed_cone, edge_result
from eclipse_residual_audit import geometry
from first_sphuta_audit import FirstClock
from kali_state_audit import ROOT, Clock, source_counts
from lunar_karna_audit import frozen as old_frozen
from lunar_projection_audit import get_gap, reduction
from lunar_revolution_audit import recurrence
from evection_audit import second
from pattern_audit import J, R, STEP, QS, QM, SR, MR
from gola import root
from solar_manda_audit import START, END
from recent_eclipses import ut
from tithi_clock_audit import fingerprint

INTRO='https://sa.wikisource.org/wiki/ARYABHATIYA_OF_ARYABHATA'
PDF='https://www.ebharatisampat.in/pdfs/ebharati-pdf-1644218746AryabhatiyaofAryabhata-Commentary-SuryadevYajan-KVSharma-Vol-3.pdf'
KALA='https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!suryadeva.3'
GOLA='https://sa.wikisource.org/wiki/पृष्ठम्:आर्यभटीयम्.djvu/221'
BL='https://searcharchives.bl.uk/catalog/032-003720634'
NASA='https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html'
MANUSCRIPTS=[
 ['A','C. 224-A','75 folios; Edappally; possible 1753 date from codex','Version I'],
 ['B','5957-B','72 folios; Suchindram; copied from older dated exemplar','Version I'],
 ['C','C. 2320-A','84 folios; Agni Śarman Bhaṭṭatiri collection','Version I'],
 ['D','C. 2475-A','59 folios; Edappally; two revisions','Version II'],
 ['E','C. 2121 C and D','54 folios; Āranmuḷa; astronomical codex','Version II'],
]
# The reported apparatus is not a fresh autopsy or complete collation.
SOURCES=[
 ['Sūryadeva III.6','endu-mandocce rāśitrayaṃ; pāte rāśiṣaṭkam; cakrācchodhyaḥ',
  'Add three signs to the elapsed apsis; add six signs to the accumulated retrograde node, subtract from full circle.',KALA],
 ['Sūryadeva III.21, 24','oje kramajyāḥ, same tūtkramajyāḥ; aśītyā',
  '225-arcminute tabular interpolation; odd-quarter jyā, even-quarter complement; carry preceding quadrant endpoint; arc of scaled jyā.',KALA],
 ['Sūryadeva IV.3, printed p.125','परमविक्षेपो गुणः, कर्णो हारः',
  'First latitude uses maximal deviation times bhujājyā divided by true karṇa, not fixed radius. D/E read चन्द्रभुजज्या; D विक्षेपज्या; E भागहारः. Same numerator and denominator.',PDF],
 ['Sūryadeva IV.37–38, apparatus /221','स्फुटशशिमासान्ते; भूच्छायां पक्षान्ते',
  'Corrected syzygy near the node; Earth shadow covers Moon. Reported variants include prose omissions and synonyms; none supplies independent penumbra formula.',GOLA],
 ['Sūryadeva III.10','sampradāyasiddhaṃ kṣepaśodhanam',
  'Explicit post-3600 corrections quoted from Lalla; 420 vs 421 Śaka acknowledged. Outside frozen effective rates; not imported.',KALA],
 ['Critical edition introduction, pp. xvii–xxiv','A–E',
  'Five Malayalam palm-leaf witnesses, two textual families; shared defective archetype. Apparatus only; no leaf images inspected.',INTRO],
 ['British Library Mackenzie VIII 46','Bhaṭa-prakāśa, fol. 24–38v',
  'Separate palm-leaf witness; catalogue describes poor textual accuracy, onsite consultation. Not collated.',BL],
]
PROFILES=('baseline','suryadeva_direct_inverse','suryadeva_quadrant_inverse',
          'suryadeva_quadrant_karna','suryadeva_unprojected_karna','strict_suryadeva')
EDGES=('penumbra','outer','inner')

def frozen():
    h=old_frozen()
    h['lunar_karna_audit.py']=hashlib.sha256((ROOT/'lunar_karna_audit.py').read_bytes()).hexdigest()
    return h

def jya(x):
    """Independent linear interpolation of the received 225-minute cells."""
    x=x%360
    sign=-1 if x>=180 else 1
    a=x%180
    pos=min(a,180-a)/float(STEP)
    i=min(int(pos),23)
    return sign*(J[i]+(pos-i)*(J[i+1]-J[i]))

def arc(y):
    assert 0<=y<=R
    i=next(i for i in range(24) if J[i+1]>=y)
    return float(STEP)*(i+(y-J[i])/(J[i+1]-J[i]))

def manda(a,q,quadrant=True):
    a=a%360;sgn=-1 if a<180 else 1
    a=a%180;b=abs(jya(a));q=float(q)
    # Odd quadrant: direct arc. Even quadrant: preceding endpoint minus
    # arc of the versed sine, as a literal sequential reading of III.21.
    value=arc(q*b) if not quadrant or a<=90 else arc(q*R)-arc(q*(R-b))
    return sgn*value

def karna(a,q):
    # III.24: rescale the radius by proportion until unchanged.
    b,z=jya(a),jya(90-a);k=R;q=float(q)
    for i in range(64):
        u=math.hypot(b,z+q*k)
        if abs(u-k)<1e-10:return u,i+1
        k=u
    raise ArithmeticError('karna failed to converge')

class WitnessClock(Clock):
    def __init__(self,counts,name):
        super().__init__(counts);self.name=name
        self.hist=FirstClock(counts,'full')
    def mean_angles(self,t):
        a=F(t)/self.D
        angles=[(360*a*n)%360 for n in (self.s,self.m,self.a,-self.p)]
        S,M,A,P=angles
        A=(A+90)%360;P=(-P-180)%360
        exact=(S,M,A,P)
        assert exact==tuple(self.angle(t,n) for n in (self.s,self.m,self.a,self.p))
        if self.name!='strict_suryadeva':
            _,(dm,da,dp)=self.hist.correction_terms(t)
            M,A,P=(x%360 for x in (M+dm,A+da,P+dp))
        return tuple(map(float,(S,M,A,P)))
    @lru_cache(maxsize=32768)
    def state(self,t,mode):
        assert mode=='direct'
        if self.name=='baseline':return self.hist.state(t,mode)
        S,M,A,P=self.mean_angles(t)
        n=dict(day=t,sun_mean=S,moon_mean=M,mandocca=A,pata=P,
               sun_anomaly=delta(S-c.APOGEE[0]),moon_anomaly=delta(M-A))
        for b,q,rad in [('sun',QS,SR),('moon',QM,MR)]:
            a=n[b+'_anomaly'];e=manda(a,q,self.name!='suryadeva_direct_inverse')
            K,it=karna(a,q)
            n.update({b+'_manda':e,b:circle(n[b+'_mean']+e),b+'_distance':float(rad)*K/R,
                      b+'_karna':K,b+'_karna_iterations':it})
        n['moon_orbit_longitude']=n['moon']
        n['projection_deg']=0.
        if self.name not in ('suryadeva_unprojected_karna','strict_suryadeva'):
            n['projection_deg']=reduction(n,'acyuta');n['moon']=circle(n['moon']+n['projection_deg'])
        return n

def margins(n,name,amp):
    if name=='strict_suryadeva':
        # Sūryadeva IV.3 proportion, IV.39–43 literal angular chord.
        s,m=n['sun_distance'],n['moon_distance']
        beta=float(c.INCL[1])*jya(n['moon']-n['pata'])/(m*R/float(MR))
        z=literal_state(n,0.,True)
        sep=math.hypot(z['relative_arcmin'],beta*60)
        return dict(outer=sep-z['umbra_radius']-z['moon_radius'],
                    inner=sep-z['umbra_radius']+z['moon_radius'],beta=beta,S=s,M=m)
    if name.endswith('_karna'):
        # Identical algebra to previously reviewed MB proportional reading,
        # now explicitly independently attested by Sūryadeva IV.3.
        z=geometry(n,1,'mb_latitude',amp,'tangent')
        return dict(penumbra=z['penumbral_signed_clearance'],outer=z['umbral_signed_clearance'],
                    inner=z['umbral_signed_clearance']+c.MOON_D,beta=z['beta'],
                    S=z['sun_distance'],M=z['moon_distance'])
    return signed_cone(n,amp)

def run_phase(cl,k,log):
    name=cl.name;strict=name=='strict_suryadeva'
    t=root(lambda d:get_gap(cl,d,180,not strict),float(k*cl.H)-1.5,float(k*cl.H)+1.5)
    n=cl.state(t,'direct');A=second(n)['amplitude_yojana']
    @lru_cache(None)
    def f(d):return margins(cl.state(d,'direct'),name,A)
    edges={e:edge_result(lambda d:f(d)[e],t) for e in (EDGES[1:] if strict else EDGES)}
    a=f(t)
    r=dict(k=k,day=t,ut=ut(t),kind=cls(edges,not strict),edges=edges,
           sun=n['sun'],moon=n['moon'],sun_mean=n['sun_mean'],moon_mean=n['moon_mean'],
           mandocca=n['mandocca'],pata=n['pata'],sun_manda=n['sun_manda'],moon_manda=n['moon_manda'],
           first_sun_karna=n['sun_distance'],first_moon_karna=n['moon_distance'],
           node_arg=delta(n['moon']-n['pata']),beta=a['beta'],S=a['S'],M=a['M'],
           projection_deg=n.get('projection_deg',0.),phase_amplitude=A)
    log('native_manuscript_phase',profile=name,**r)
    return r

def native(log,only=None):
    before=frozen();counts=source_counts();clocks={x:WitnessClock(counts,x) for x in PROFILES}
    base=Clock(counts);step=2*recurrence(counts,log)['chosen']['lunations']
    log('apparatus_witnesses',manuscripts=MANUSCRIPTS,sources=SOURCES,
        direct_leaf_images=False,limits='critical apparatus only; no physical manuscript collation')
    grids=[]
    for q in (QS,QM):
        z=[abs(manda(j/8,q)-manda(j/8,q,False)) for j in range(2881)]
        grids.append(dict(q=str(q),samples=len(z),max_quadrant_difference_deg=max(z)))
    log('quadrant_complement',grid=grids)
    lo,hi=(calendar_jd(x)-c.EPOCH_UT for x in (START,END));rows=[]
    for k in range(int(lo/float(base.H))-2,int(hi/float(base.H))+3):
        if k%2==0 or only is not None and k not in only:continue
        t,_=base.phase(k,'direct')
        if not lo<=t<hi:continue
        for j in (-1,0,1):
            n=k+j*step
            profiles={p:run_phase(cl,n,log) for p,cl in clocks.items()}
            rows.append(dict(anchor=k,cycle=j,k=n,profiles=profiles))
    assert len(rows)==3*(74 if only is None else len(only)) and before==frozen()
    return dict(rows=rows,profiles=PROFILES,manuscripts=MANUSCRIPTS,sources=SOURCES,
          quadrant_grid=grids,recurrence_step=step,frozen_sha256=before,constants_changed=False,
          baseline_changed=False,reference_before_prediction=False)

def compare(p,log):
    cat=list(csv.DictReader((ROOT/'evidence/nasa_lunar_recurrence.csv').read_text().splitlines()))
    for e in cat:e['day']=calendar_jd(e['td'])-int(e['delta_t'])/86400-c.EPOCH_UT
    matched=[];out=[]
    for r in p['rows']:
        b=r['profiles']['baseline'];events=[e for e in cat if abs(e['day']-b['day'])<1]
        assert len(events)<=1
        e=events[0] if events else None
        if e:matched.append(e['id'])
        q=dict(k=r['k'],cycle=r['cycle'],anchor=r['anchor'],date=b['ut'][:10],
               expected=e['kind'] if e else 'none',id=e['id'] if e else '',
               reference_penumbra=float(e['penumbral_magnitude']) if e else None,
               reference_umbra=float(e['umbral_magnitude']) if e else None,
               profiles={a:dict(kind=v['kind'],day=v['day'],phase_shift_min=(v['day']-b['day'])*1440,
                  gaps={g:x['gap'] for g,x in v['edges'].items()}) for a,v in r['profiles'].items()})
        q['penumbral_magnitude']=-b['edges']['penumbra']['gap']/c.MOON_D
        log('reference_manuscript_comparison',**q);out.append(q)
    assert sorted(matched)==sorted(e['id'] for e in cat)
    summary={}
    umb=lambda x:'none' if x=='penumbral' else x
    for j in (-1,0,1):
        rs=[r for r in out if r['cycle']==j];s={}
        for a in PROFILES:
            literal=a=='strict_suryadeva'
            expected=lambda r:umb(r['expected']) if literal else r['expected']
            baseline=lambda r:umb(r['profiles']['baseline']['kind']) if literal else r['profiles']['baseline']['kind']
            hit=lambda r:r['profiles'][a]['kind']==expected(r)
            s[a]=dict(matches=sum(map(hit,rs)),count=len(rs),taxonomy='umbral-only' if literal else 'extended',
                 repairs=[r['date'] for r in rs if baseline(r)!=expected(r) and hit(r)],
                 regressions=[r['date'] for r in rs if baseline(r)==expected(r) and not hit(r)],
                 max_phase_shift_min=max(abs(r['profiles'][a]['phase_shift_min']) for r in rs))
        summary[str(j)]=s
    # Threshold compatibility, reference diagnostic ONLY. Full class not
    # repaired by suppressing faint penumbral-only events if umbral overlap.
    false=[r for r in out if r['profiles']['baseline']['kind']=='penumbral' and r['expected']=='none']
    true=[r for r in out if r['expected']=='penumbral' and r['profiles']['baseline']['kind']=='penumbral']
    wrong=[r for r in out if r['expected']=='penumbral' and r['profiles']['baseline']['kind'] in ('partial','total')]
    floor=max(r['penumbral_magnitude'] for r in false)
    ceil=min(r['penumbral_magnitude'] for r in true)
    threshold=dict(false_positives=false,true_positives=true,umbral_mismatches=wrong,
                   diagnostic_lower_exclusive=floor,diagnostic_upper_inclusive=ceil,
                   one_eighth_suppressed=sum(r['penumbral_magnitude']<1/8 for r in false),
                   one_eighth_total=len(false),source_authorized=False)
    cases=[r for r in out if r['cycle']==0 and r['profiles']['baseline']['kind']!=r['expected']]
    log('threshold_taxonomy_diagnostic',**threshold)
    log('manuscript_summary',summary=summary,cases=cases,matched_catalogue=len(matched))
    return dict(summary=summary,cases=cases,comparisons=out,threshold=threshold,matched_catalogue=len(matched))

def run(log):
    p=native(log);h=fingerprint(p);log('predictions_frozen',sha256=h)
    q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
    return dict(p,predictions_sha256=h,**q)

if __name__=='__main__':
    with investigation('lunar_manuscript_and_penumbra',
      question='Do the Sūryadeva apparatus and literal quadrant rule independently repair lunar contacts? Can shadow taxonomy account for them?',
      verses=['AB III.6,10,21,24','IV.3,37–43,47','Sūryadeva A–E critical apparatus'],
      units='Kali days, degrees, arcminutes, yojanas; NASA downstream UTC reference',
      backend='Frozen historical mean state, independent table interpolation and iterations; strict witness control') as log:
        print(json.dumps(run(log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
