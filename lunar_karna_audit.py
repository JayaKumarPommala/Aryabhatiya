"""Conditional karṇa envelope and source contact-threshold audit.

The upper bounds are diagnostics, not replacement ephemerides. Native
oppositions, moving minima and every bound precede any reference read.
"""
import hashlib
import json
import math
from functools import lru_cache
from statistics import mean

import canon as c
from aryabhatiya import calendar_jd, delta
from diagnostics import investigation
from eclipse_pipeline_audit import (
    signed_cone, literal_state, edge_result, cls, witnesses,
)
from first_sphuta_audit import FirstClock, triangle
from kali_state_audit import ROOT, Clock, source_counts
from lunar_projection_audit import get_gap
from lunar_revolution_audit import frozen as previous_frozen
from evection_audit import second
from eclipse_residual_audit import geometry
from pata_audit import minimize
from pattern_audit import QS, QM, SR, MR, latitude
from intersection_audit import RE, RS, RM
from gola import root
from solar_manda_audit import START, END
from tithi_clock_audit import fingerprint
from recent_eclipses import ut

GRETIL='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'
PARAM='https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.4'
SOURCES=[
    ['AB I.6; Bhāskara I','sphuṭayojanakarṇaḥ','Scale mean yojana distance by the settled karṇa divided by the jyā radius.',GRETIL],
    ['AB IV.3; Bhāskara I','sphuṭacandramasaḥ pātaḥ viśodhyate','Corrected longitude minus pāta determines lunar latitude, not mean longitude.',GRETIL],
    ['Bhaṭadīpikā IV.39','bhūgolasya madhyātprabhṛti','Shadow length starts at the centre of Earth; use corrected solar yojana distance.',PARAM],
    ['Bhaṭadīpikā IV.40','candrasya sphuṭayojanakarṇena','Subtract true lunar distance from shadow length; convert physical diameters using the corresponding true distance.',PARAM],
    ['Bhaṭadīpikā IV.41–43','kevalasya candravikṣepasya','Lunar contact uses lunar latitude alone and the sum/difference of radii. Uncovered diameter follows the same geometry.',PARAM],
    ['AB IV.42; Someśvara','yāvat aviśeṣam','Recompute Sun, Moon, pāta and latitude separately at entry/exit until unchanged.',GRETIL],
    ['Historical TS VIII.1–7','dvitīyasphuṭaṃ vinā','Previously implemented half-jyā displacement and first-to-second distance ratio; not a new ABH rule.','https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/08/'],
]
EDGES=('penumbra','outer','inner')
# Every combination of these already-audited first constructions and
# latitude rules is applied uniformly. MB is a later witness, not ABH.
FIRST=('full','triangle_bhuja','triangle_stable','fixed_lunar','fixed_both','source_ecliptic')
LATITUDE=('full','literal_latitude','mb_latitude')


def frozen():
    h=previous_frozen()
    h['lunar_revolution_audit.py']=hashlib.sha256((ROOT/'lunar_revolution_audit.py').read_bytes()).hexdigest()
    return h

def envelope(n, broad=False, source_amplitude=False):
    """Upper bound at unchanged first opposition, with no selected offset.

    Loosen the actual *signed* second correction to independent +/- R/2
    in both distances. Preserve first-height transfer even under this
    deliberate over-allowance. Broader control also allows every distance
    between fixed and iterated first-ellipse constructions, and both
    transmitted latitude readings, holding the first longitude fixed.
    """
    d={}
    for key,q,rad in (('sun',QS,SR),('moon',QM,MR)):
        v=n[key+'_distance']
        fixed=float(rad)*triangle(n[key+'_anomaly'],q,'fixed')[1]/c.R
        d[key]=[min(v,fixed),max(v,fixed)] if broad else [v,v]
    beta=abs(latitude(n['moon']-n['pata'],'inverse'))
    linear=abs(latitude(n['moon']-n['pata'],'linear'))
    beta_max=max(beta,linear) if broad else beta
    beta_min=min(beta,linear) if broad else beta
    a=c.R/2
    sec=second(n)
    if source_amplitude:
        # At the fixed first state, VIII.1–3 gives the already transmitted
        # signed B and C uniquely. Vary only first karna within the bracket.
        # The second norm is increasing for M1+C>0.
        def lunar_range(lo,hi):
            return tuple(math.hypot(m+sec['radial_yojana'],sec['transverse_yojana']) for m in (lo,hi))
        sl,sh=(s+sec['amplitude_yojana'] for s in d['sun'])
    else:
        def lunar_range(lo,hi):return lo-a,hi+a
        sl,sh=d['sun'][0]-a,d['sun'][1]+a
    ml,mh=lunar_range(*d['moon'])
    # Second longitude correction is < first elongation residual in
    # absolute value near opposition (see evection_audit.phase_bound).
    eps=2*math.radians(abs(delta(n['moon']-n['sun']-180)))
    assert eps<1e-7 and 0<=math.radians(beta_max)*d['moon'][1]/ml<.2
    # Partition the first-distance bracket, so H and the shifted M2
    # cannot independently take contradictory extrema. Each subinterval
    # is enclosed analytically; 64 is a numerical partition, not a fit.
    cells=64 if broad else 1
    parts=[]
    for i in range(cells):
        f0,f1=(d['moon'][0]+(d['moon'][1]-d['moon'][0])*j/cells for j in (i,i+1))
        mlo,mhi=lunar_range(f0,f1)
        H=math.radians(beta_max)*f1
        Hmin=math.radians(beta_min)*f0
        hhi=H+mhi*eps  # |sin b| <= |b|; triangle inequality for off-axis e
        hlo=mlo*math.sin(Hmin/mlo) # M sin(Hmin/M) increasing on this range
        xlo=mlo*math.cos(H/mlo)*math.cos(eps)
        xhi=mhi
        bounds={}
        linear_height_lo=f0*beta_min*60/c.R
        linear_height_hi=f1*beta_max*60/c.R
        for edge,s,sgn in [('penumbra',RS+RE,-1),('outer',RS-RE,1),('inner',RS-RE,1)]:
            qlo,qhi=s/sh,s/sl
            base=-RE+(RM if edge=='inner' else -RM)
            if sgn<0:
                gap_hi=hhi*math.sqrt(1-qlo*qlo)-qlo*xlo+base
                gap_lo=hlo*math.sqrt(1-qhi*qhi)-qhi*xhi+base
                chord_hi=linear_height_hi-qlo*mlo+base
                chord_lo=linear_height_lo-qhi*mhi+base
            else:
                gap_hi=hhi*math.sqrt(1-qlo*qlo)+qhi*xhi+base
                gap_lo=hlo*math.sqrt(1-qhi*qhi)+qlo*xlo+base
                chord_hi=linear_height_hi+qhi*mhi+base
                chord_lo=linear_height_lo+qlo*mlo+base
            bounds[edge]=dict(lower=gap_lo,upper=gap_hi,angular_opposition_lower=chord_lo,
                             angular_opposition_upper=chord_hi)
        parts.append(bounds)
    bounds={e:{k:(min if 'lower' in k else max)(p[e][k] for p in parts) for k in parts[0][e]} for e in EDGES}
    return dict(first_sun=d['sun'],first_moon=d['moon'],second_sun=[sl,sh],
                second_moon=[ml,mh],first_latitude_deg=[beta_min,beta_max],
                source_amplitude=source_amplitude,amplitude_yojana=sec['amplitude_yojana'],
                transverse_yojana=sec['transverse_yojana'],radial_yojana=sec['radial_yojana'],
                partition_cells=cells,longitude_bound_rad=eps,edges=bounds)

def chord_iteration(cl,phase,amp,edge,sign,mode,log,k):
    """IV.41–42 ratio iteration on the same historical corrected state.

    Daily rate uses second Moon and first Sun at integer-day boundaries.
    Source also asks repeated endpoint correction. A secant control uses
    the actual accumulated longitude from opposition, not a new rate rule.
    Do not force a negative radicand or select an eclipse from iteration.
    """
    @lru_cache(None)
    def state(t):return literal_state(cl.state(t,'direct'),amp)
    def daily(t):
        day=math.floor(t)
        return delta((state(day+1)['L']-state(day)['L']) -
                     (cl.state(day+1,'direct')['sun']-cl.state(day,'direct')['sun']))*60
    t=phase;steps=[]
    for i in range(64):
        q=state(t);rad=q[edge+'_radicand']
        st=dict(i=i,day=t,radicand_arcmin2=rad,latitude_arcmin=q['latitude_arcmin'],
                sun_karna=q['S'],moon_karna=q['M'],shadow_diameter=q['shadow_diameter'],
                longitude_arcmin=q['relative_arcmin'])
        if rad<0:
            steps.append(st);status='no_initial_chord' if not i else 'lost_chord';break
        rate=daily(phase if mode=='phase_daily' else t)
        if mode=='secant' and abs(t-phase)>1e-8:
            rate=(q['relative_arcmin']-state(phase)['relative_arcmin'])/(t-phase)
        assert rate>0
        nxt=phase+sign*math.sqrt(rad)/rate
        st.update(rate_arcmin_day=rate,next_day=nxt,step_seconds=(nxt-t)*86400)
        steps.append(st)
        if abs(nxt-t)<1e-9:
            t=nxt;status='converged';break
        t=nxt
    else:status='iteration_limit'
    r=dict(status=status,day=t if status=='converged' else None,steps=steps,
           gap_arcmin=state(t)[edge] if status=='converged' else None)
    log('source_contact_iteration',k=k,edge=edge,side=sign,method=mode,**r)
    return r

def native(log,only=None):
    before=frozen();counts=source_counts();base=Clock(counts);cl=FirstClock(counts,'full')
    clocks={mode:FirstClock(counts,mode) for mode in FIRST}
    w=witnesses();log('source_witness',sources=SOURCES,cached_ranges=w)
    lo,hi=(calendar_jd(d)-c.EPOCH_UT for d in (START,END))
    rows=[]
    for k in range(int(lo/float(base.H))-2,int(hi/float(base.H))+3):
        if k%2==0 or only is not None and k not in only:continue
        t0,_=base.phase(k,'direct')
        if not lo<=t0<hi:continue
        t=root(lambda d:get_gap(cl,d,180,True),float(k*base.H)-1.5,float(k*base.H)+1.5)
        n=cl.state(t,'direct');amp=second(n)['amplitude_yojana']
        @lru_cache(None)
        def sig(d):return signed_cone(cl.state(d,'direct'),amp)
        @lru_cache(None)
        def lit(d):return literal_state(cl.state(d,'direct'),amp)
        a=sig(t);l=lit(t)
        bounds={str(i):envelope(n,i) for i in (False,True)}
        bounds['signed_source']=envelope(n,True,True)
        for b in bounds.values():
            for e,lim in b['edges'].items():
                assert lim['lower']-1e-8<=a[e]<=lim['upper']+1e-8,(k,e,a[e],lim)
        signed={e:edge_result(lambda d:sig(d)[e],t) for e in EDGES}
        literal={e:edge_result(lambda d:lit(d)[e],t) for e in ('outer','inner')}
        # Source IV.43 uncovered lunar diameter at phase; clamp only for
        # reporting physical coverage, never for a contact decision.
        uncovered=abs(l['latitude_arcmin'])-(l['umbra_radius']-l['moon_radius'])
        covered=max(0.,min(1.,1-uncovered/(2*l['moon_radius'])))
        assert abs((l['umbra_radius']+l['moon_radius']-abs(l['latitude_arcmin']))/(2*l['moon_radius'])-(1-uncovered/(2*l['moon_radius'])))<1e-10
        iterations={}
        for e in ('outer','inner'):
            iterations[e]={}
            for method in ('phase_daily','contact_daily','secant'):
                # Negative initial radicands logged even for non-eclipses.
                ends=[chord_iteration(cl,t,amp,e,s,method,log,k) for s in (-1,1)]
                z=dict(status=[x['status'] for x in ends])
                if all(x['status']=='converged' for x in ends):
                    left,right=[x['day'] for x in ends]
                    z.update(first=left,last=right,duration=(right-left)*1440,
                        max_abs_gap_arcmin=max(abs(x['gap_arcmin']) for x in ends))
                    if 'first' in literal[e]:
                        z.update(duration_delta=z['duration']-literal[e]['duration'],
                                 contact_delta_seconds=[(left-literal[e]['first'])*86400,(right-literal[e]['last'])*86400])
                iterations[e][method]=z
        variants={}
        for mode,clock in clocks.items():
            phase=root(lambda d:get_gap(clock,d,180,True),float(k*clock.H)-1.5,float(k*clock.H)+1.5)
            A=second(clock.state(phase,'direct'))['amplitude_yojana']
            for lat in LATITUDE:
                @lru_cache(None)
                def g(d):
                    v=geometry(clock.state(d,'direct'),k,lat,A,'tangent')
                    return dict(penumbra=v['penumbral_signed_clearance'],outer=v['umbral_signed_clearance'],
                                inner=v['umbral_signed_clearance']+2*RM)
                edges={}
                for e in EDGES:
                    gap,day=minimize(lambda d:g(d)[e],phase)
                    edges[e]=dict(gap=gap,day=day)
                key=mode+'/'+lat
                variants[key]=dict(day=phase,kind=cls(edges),edges=edges)
                log('joint_source_variant',k=k,first=mode,latitude=lat,**variants[key])
        for e in EDGES:assert abs(variants['full/full']['edges'][e]['gap']-signed[e]['gap'])<1e-6
        r=dict(k=k,day=t,ut=ut(t),phase=a,literal_phase=l,variants=variants,
               first_sun=n['sun_distance'],first_moon=n['moon_distance'],
               first_latitude=latitude(n['moon']-n['pata'],'inverse'),
               node_argument=delta(n['moon']-n['pata']),amp=amp,
               signed=signed,literal=literal,kind=cls(signed),literal_kind=cls(literal,False),
               uncovered_arcmin=uncovered,covered_diameter_fraction=covered,bounds=bounds,
               iterations=iterations)
        log('native_contact_threshold',**r);rows.append(r)
    assert len(rows)==(74 if only is None else len(only)) and before==frozen()
    return dict(sources=SOURCES,rows=rows,first_profiles=list(FIRST),latitude_profiles=list(LATITUDE),frozen_sha256=before,constants_changed=False,
                baseline_changed=False,reference_before_prediction=False)

def compare(p,log):
    old=json.loads((ROOT/'validation/lunar_revolution.json').read_text())
    # Use the earlier one-to-one catalogue match, never as forward input.
    comps={r['k']:r for r in old['comparisons']['0']}
    pipeline=json.loads((ROOT/'validation/eclipse_pipeline.json').read_text())
    timing={r['k']:r['phase_error_minutes'] for r in pipeline['comparisons']}
    out=[];cases=[]
    for r in p['rows']:
        k=r['k'];q=comps[k]
        assert r['kind']==q['historical']
        # Reference audit's independently solved moving minima.
        for e in EDGES:
            assert abs(r['signed'][e]['gap']-q['gaps'][e])<1e-6
        row=dict(k=k,date=q['date'],id=q['id'],expected=q['expected'],native=r['kind'],
                 literal=r['literal_kind'],variants={key:dict(kind=v['kind'],phase_error_min=timing[k]+(v['day']-r['day'])*1440) for key,v in r['variants'].items()})
        if r['kind']!=q['expected']:
            edge='penumbra' if q['expected']=='none' else 'outer'
            row.update(edge=edge,phase_gap=r['phase'][edge],moving_gap=r['signed'][edge]['gap'],
                second_only_upper=r['bounds']['False']['edges'][edge]['upper'],
                broad_upper=r['bounds']['True']['edges'][edge]['upper'],
                signed_source_upper=r['bounds']['signed_source']['edges'][edge]['upper'],
                second_only_chord_upper=r['bounds']['False']['edges'][edge]['angular_opposition_upper'],
                broad_chord_upper=r['bounds']['True']['edges'][edge]['angular_opposition_upper'])
            row['second_only_blocked']=row['second_only_upper']<0
            row['broad_blocked']=row['broad_upper']<0
            row['signed_source_blocked']=row['signed_source_upper']<0
            cases.append(row)
        out.append(row);log('reference_threshold_comparison',**row)
    summary=dict(phases=len(out),matches=sum(r['native']==r['expected'] for r in out),
        historical_umbral_matches=sum(r['literal']==('none' if r['expected']=='penumbral' else r['expected']) for r in out),
        second_only_blocked=sum(r['second_only_blocked'] for r in cases),
        broad_blocked=sum(r['broad_blocked'] for r in cases),
        signed_source_blocked=sum(r['signed_source_blocked'] for r in cases),iterations={})
    for method in ('phase_daily','contact_daily','secant'):
        zs=[r['iterations'][e][method] for r in p['rows'] for e in ('outer','inner')]
        ds=[z['duration_delta'] for z in zs if 'duration_delta' in z]
        summary['iterations'][method]=dict(pairs=len(zs),converged=sum(z['status']==['converged']*2 for z in zs),
          no_initial=sum(z['status']==['no_initial_chord']*2 for z in zs),
          other=sum(z['status'] not in (['converged']*2,['no_initial_chord']*2) for z in zs),
          max_duration_delta_min=max(map(abs,ds),default=0.),
          mean_duration_delta_min=mean(map(abs,ds)) if ds else None)
    variants={}
    for key in out[0]['variants']:
        repairs=[r['date'] for r in out if r['native']!=r['expected'] and r['variants'][key]['kind']==r['expected']]
        regressions=[r['date'] for r in out if r['native']==r['expected'] and r['variants'][key]['kind']!=r['expected']]
        variants[key]=dict(matches=sum(r['variants'][key]['kind']==r['expected'] for r in out),
              repairs=repairs,regressions=regressions,
              phase_mae_min=mean(abs(r['variants'][key]['phase_error_min']) for r in out))
    summary['variants']=variants
    log('threshold_summary',summary=summary,cases=cases)
    return dict(comparisons=out,cases=cases,summary=summary)

def run(log):
    p=native(log);h=fingerprint(p);log('predictions_frozen',sha256=h)
    q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
    return dict(p,predictions_sha256=h,**q)

if __name__=='__main__':
    with investigation('karna_sphuta_viksepa_threshold',
      question='Can second-karna changes alone clear forbidden contacts at the frozen opposition? Verify literal chord iterations and broader first-distance controls.',
      verses=['AB I.6, III.21, IV.3,39–43','Bhaṭadīpikā IV.39–43','TS VIII.1–7 historical only'],
      units='Kali civil days, degrees, arcminutes, yojanas; NASA reference only',
      backend='Frozen historical combined Python; exact signed cone and source angular chord, interval diagnostics only') as log:
        print(json.dumps(run(log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
