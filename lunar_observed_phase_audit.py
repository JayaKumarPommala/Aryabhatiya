"""Reverse actual lunar stage/limb constraints, not catalogue-derived fitting.

Preserve all source constants, native clock and geometry. Native predictions
are hashed before reading the observational or catalogue ledgers. The
inverse angles are necessary fixed-state diagnostic bounds, never inputs.
"""
import hashlib
import base64, gzip, re
import json
from functools import lru_cache
from math import hypot, sqrt
from statistics import mean

import canon as c
from aryabhatiya import delta
from diagnostics import investigation
from eclipse_pipeline_audit import cls, edge_result, independent_min, literal_state, signed_cone, witnesses
from evection_audit import at, second
from first_sphuta_audit import FirstClock, source as first_source
from gola import root
from kali_state_audit import Clock, ROOT, source_counts
from lunar_manuscript_audit import WitnessClock, margins
from lunar_projection_audit import get_gap
from lunar_seasonal_audit import context
from recent_eclipses import ut
from recent_lunar_observation_audit import day, frozen as prior_frozen
from tithi_clock_audit import fingerprint

PROFILES=('combined','literal_combined','strict_original','strict_suryadeva','historical_suryadeva_karna','historical_triangle_literal')
EDGES=('penumbra','outer','inner')
STRICT=('strict_original','strict_suryadeva')
EXTENDED=('combined','historical_suryadeva_karna')

def frozen():
    h=prior_frozen()
    for p in ('recent_lunar_observation_audit.py','lunar_seasonal_audit.py','lunar_projection_audit.py','first_sphuta_audit.py','lunar_manuscript_audit.py'):
        h[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    return h

def clocks(counts):
    b=WitnessClock(counts,'baseline')
    return dict(combined=b,literal_combined=b,strict_original=Clock(counts),
        strict_suryadeva=WitnessClock(counts,'strict_suryadeva'),
        historical_suryadeva_karna=WitnessClock(counts,'suryadeva_quadrant_karna'),
        historical_triangle_literal=FirstClock(counts,'source_ecliptic'))

def geometry(p,n,A):
    if p=='combined':return signed_cone(n,A)
    if p=='strict_suryadeva':return margins(n,'strict_suryadeva',A)
    if p=='historical_suryadeva_karna':return margins(n,'suryadeva_quadrant_karna',A)
    a=literal_state(n,A,p=='strict_original')
    return dict(a,beta=a['beta_deg'],axis=hypot(a['relative_arcmin'],a['latitude_arcmin']))

def phase(p,cl,k):
    centre=float(k*cl.H)
    return root(lambda d:get_gap(cl,d,180,p not in STRICT),centre-1.5,centre+1.5)

def state_point(p,cl,d,A):
    n=cl.state(d,'direct');g=geometry(p,n,A)
    v=second(n) if p not in STRICT else None
    return dict(day=d,**context(n),sun_manda=n['sun_manda'],moon_manda=n['moon_manda'],
                mean_elongation_deg=delta(n['moon_mean']-n['sun_mean']-180),
                first_elongation_deg=delta(n['moon']-n['sun']-180),
                second_correction_deg=v['longitude_correction_deg'] if v else 0.,
                projection_deg=n.get('projection_deg',0.),beta=g['beta'],
                first_sun_karna=n['sun_distance'],first_moon_karna=n['moon_distance'],
                S=g['S'],M=g['M'],shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*g['M']/g['S'],
                signed_margins={e:g[e] for e in EDGES if e in g})

def native(log):
    before=frozen();counts,sources=first_source();cs=clocks(counts);b=cs['combined'];strict=cs['strict_original']
    # IV.44 independently confirms the instantaneous right triangle.
    page=(ROOT/'index.html').read_text()
    cache=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',page)[1])))
    lines='\n'.join(v[1] for v in cache.values()).splitlines()
    for verse,a,z,cue in [('IV.43',7062,7070,'grahaṇamadhye'),('IV.44',7073,7081,'vikṣepasya liptātmakasya varge')]:
        excerpt='\n'.join(lines[a-1:z]);assert cue in ' '.join(excerpt.split())
        sources.append(dict(verse=verse,start=a,end=z,cue=cue,sha256=hashlib.sha256(excerpt.encode()).hexdigest()))
    log('source_rules',sources=sources+witnesses(),counts=counts,profiles=PROFILES)
    lo,hi=day('2023-01-01'),day('2027-01-01');rows=[]
    for k in range(int(lo/float(b.H))-3,int(hi/float(b.H))+4):
        if k%2==0:continue
        ts,_=strict.phase(k,'direct')
        if not lo<=ts<hi:continue
        profiles={}
        for p,cl in cs.items():
            t=phase(p,cl,k);A=second(cl.state(t,'direct'))['amplitude_yojana']
            @lru_cache(None)
            def g(d):return geometry(p,cl.state(d,'direct'),A)
            edges={e:edge_result(lambda d:g(d)[e],t) for e in (EDGES if p in EXTENDED else EDGES[1:])}
            r=dict(day=t,ut=ut(t),phase_amplitude=A,kind=cls(edges,p in EXTENDED),edges=edges)
            if 'axis' in g(t):r['axis_day']=independent_min(lambda d:g(d)['axis'],t)[1]
            r.update(rtu=context(cl.state(t,'direct'))['rtu'],ayana=context(cl.state(t,'direct'))['ayana'])
            probes={'phase':state_point(p,cl,t,A)}
            for e,v in edges.items():
                for side in ('day','first','last'):
                    if side in v:probes[e+'_'+side]=state_point(p,cl,v[side],A)
            if 'axis_day' in r:probes['axis']=state_point(p,cl,r['axis_day'],A)
            log('native_contact_trace',k=k,profile=p,**r,probes=probes)
            profiles[p]=r
        # Independent timing ladder: corrections applied to mean states as
        # historically transmitted; no inferred shifts from observations.
        tm=float(k*b.H)
        th=root(lambda d:delta(b.state(d,'direct')['moon_mean']-b.state(d,'direct')['sun_mean']-180),tm-1.5,tm+1.5)
        tf=root(lambda d:get_gap(b,d,180,False),tm-1.5,tm+1.5)
        t=profiles['combined']['day']
        ladder=dict(strict_mean=tm,strict_true=ts,historical_mean=th,historical_first=tf,historical_second=t,
                    combined_axis=profiles['combined']['axis_day'])
        log('native_phase_ladder',k=k,stages=ladder,utc={key:ut(v) for key,v in ladder.items()})
        rows.append(dict(k=k,date=ut(t)[:10],profiles=profiles,ladder=ladder))
    assert len(rows)==50 and frozen()==before
    return dict(rows=rows,profiles=PROFILES,source_ranges=sources+witnesses(),frozen_sha256=before,
        constants_changed=False,baseline_changed=False,reference_before_prediction=False)

def interval_inverse(lon,beta,r):
    """IV.41–42 chord inversion at a fixed instant in angular minutes.

    A phase-only or nodal-only alteration holds the other coordinate and
    both radii fixed. No such alteration is used in the native run.
    """
    def solve(x,y):
        if abs(y)>r:return None
        h=sqrt(max(0.,r*r-y*y));return [-h-x,h-x]
    return dict(relative_arcmin=lon,latitude_arcmin=beta,contact_radius_arcmin=r,
                clearance_arcmin=hypot(lon,beta)-r,phase_delta_interval_arcmin=solve(lon,beta),
                latitude_delta_interval_arcmin=solve(beta,lon),
                phase_required_abs_arcmin=max(0.,abs(lon)-r))

def snapshot(cl,base,t,A,edge):
    n=cl.state(t,'direct');raw=base.state(t,'direct');x=literal_state(n,A)
    r=x['umbra_radius']+x['moon_radius']*(1 if edge=='outer' else -1)
    s=second(n)
    terms=dict(strict_mean_gap_arcmin=delta(raw['moon_mean']-raw['sun_mean']-180)*60,
      historical_mean_moon_arcmin=delta(n['moon_mean']-raw['moon_mean'])*60,
      historical_mandocca_deg=delta(n['mandocca']-raw['mandocca']),
      historical_pata_deg=delta(n['pata']-raw['pata']),
      strict_moon_manda_arcmin=raw['moon_manda']*60,
      moon_manda_difference_arcmin=(n['moon_manda']-raw['moon_manda'])*60,
      negative_sun_manda_arcmin=-n['sun_manda']*60,
      longitude_projection_arcmin=n.get('projection_deg',0.)*60,
      second_longitude_arcmin=s['longitude_correction_deg']*60)
    keys=('strict_mean_gap_arcmin','historical_mean_moon_arcmin','strict_moon_manda_arcmin',
        'moon_manda_difference_arcmin','negative_sun_manda_arcmin','longitude_projection_arcmin','second_longitude_arcmin')
    total=sum(terms[k] for k in keys);assert abs(delta(total/60-x['relative_arcmin']/60))<1e-8
    a=at(n,False,'full',A)
    m=.001
    rate=delta(literal_state(cl.state(t+m,'direct'),A)['relative_arcmin']/60-
               literal_state(cl.state(t-m,'direct'),A)['relative_arcmin']/60)*60/(2*m*1440)
    return dict(**state_point('combined',cl,t,A),**terms,phase_term_sum_arcmin=total,
         relative_motion_arcmin_per_min=rate,source_grasa_diameter_fraction=max(0.,min(1.,-x['outer']/(2*x['moon_radius']))),
         strict_node_argument_deg=delta(raw['moon']-raw['pata']),
         first_node_argument_deg=delta(n['moon']-n['pata']),
         strict_mandocca=raw['mandocca'],strict_pata=raw['pata'],
         first_beta_arcmin=a['latitude_before_scale_deg']*60,
         literal_inverse=interval_inverse(x['relative_arcmin'],x['latitude_arcmin'],r))

def compare(p,log):
    old=json.loads((ROOT/'validation/recent_lunar_observation.json').read_text())
    by={r['k']:r for r in old['rows']};rows=[]
    for r in p['rows']:
        q=by[r['k']];b=r['profiles']['combined'];assert q['kind']==b['kind']
        assert abs(q['day']-b['day'])<1e-8
        for e,v in b['edges'].items():assert abs(v['gap']-q['edges'][e]['gap'])<1e-7
        rows.append(dict(r,expected=q['expected'],reference_id=q['id']))
    ob=json.loads((ROOT/'evidence/lunar_contact_observations.json').read_text())
    bydate={r['date']:r for r in rows};cs=clocks(source_counts());contacts=[];stages=[]
    # Recorded timestamps are evaluated AFTER the blind prediction freeze.
    for z in ob['contacts']+ob['stages']:
        r=bydate[z['date']];b=r['profiles']['combined'];t=day(z['utc']);edge=z['edge']
        state=snapshot(cs['combined'],cs['strict_original'],t,b['phase_amplitude'],edge)
        q=dict(z,trace=state,profiles={})
        for name,v in r['profiles'].items():
            e=v['edges'][edge];a=e.get('first');f=e.get('last')
            m=geometry(name,cs[name].state(t,'direct'),v['phase_amplitude'])[edge]
            detail=dict(gap=m,units='yojana' if name in EXTENDED else 'arcmin',
                        first_ut=ut(a) if a is not None else None,last_ut=ut(f) if f is not None else None)
            if 'side' in z:
                x=e.get(z['side']);detail.update(contact_ut=ut(x) if x is not None else None,
                    residual_min=(x-t)*1440 if x is not None else None)
            else:
                detail.update(match=m<=0,
                  translation_interval_min=[(t-f)*1440,(t-a)*1440] if a is not None else None)
            q['profiles'][name]=detail
        (contacts if 'side' in z else stages).append(q)
        log('recorded_contact_inverse' if 'side' in z else 'recorded_stage_inverse',**q)
    durations={}
    for name in PROFILES:
        d={}
        for edge in EDGES[1:]:
            a,b=[x for x in contacts if x['edge']==edge]
            obs=(day(b['utc'])-day(a['utc']))*1440
            l,h=(x['profiles'][name]['residual_min'] for x in (a,b))
            d[edge]=dict(observed_duration_min=obs,native_duration_min=obs+h-l if l is not None and h is not None else None,
                midpoint_lag_min=(l+h)/2 if l is not None and h is not None else None,
                duration_residual_min=h-l if l is not None and h is not None else None)
        durations[name]=d
    # Compare all phases, not only the three observed cases. No criterion
    # based on observed data used to change any profile.
    def stats(rs):
        return {name:dict(n=len(rs),matches=sum(r['profiles'][name]['kind']==('none' if name not in EXTENDED and r['expected']=='penumbral' else r['expected']) for r in rs),
                         taxonomy='extended' if name in EXTENDED else 'umbral_only') for name in PROFILES}
    groups={key:stats(rs) for key,rs in [('all',rows),('2025–26',[r for r in rows if r['date']>='2025-01-01'])]+
        [(key,[r for r in rows if r['profiles']['combined']['rtu']==key or r['profiles']['combined']['ayana']==key])
         for key in ('Śiśira','Vasanta','Grīṣma','Varṣā','Śarad','Hemanta','Uttarāyaṇa','Dakṣiṇāyana')]}
    # Ordered transfers for every available pair, not cherry-picked.
    byk={r['k']:r for r in rows};transfers=[]
    for r in rows:
        for lunations in (6,12,24):
            if r['k']+2*lunations not in byk:continue
            q=byk[r['k']+2*lunations];a,b=r['profiles']['combined'],q['profiles']['combined']
            x=dict(lunations=lunations,first=r['date'],last=q['date'],opposite_ayana=a['ayana']!=b['ayana'],
              kinds=[a['kind'],b['kind']],expected=[r['expected'],q['expected']],
              phase_axis_shift_change_min=((b['axis_day']-b['day'])-(a['axis_day']-a['day']))*1440)
            transfers.append(x);log('season_transfer',**x)
    summary={name:dict(stage_matches=sum(z['profiles'][name]['match'] for z in stages),stage_count=len(stages),
        measured_contacts_available=sum(z['profiles'][name]['residual_min'] is not None for z in contacts),
        max_abs_contact_lag_min=max((abs(z['profiles'][name]['residual_min']) for z in contacts if z['profiles'][name]['residual_min'] is not None),default=None)) for name in PROFILES}
    intervals=[z['profiles']['combined']['translation_interval_min'] for z in stages]
    shift=[max(x[0] for x in intervals),min(x[1] for x in intervals)]
    # Contact equality requires one endpoint of the inverted phase interval.
    # For simultaneous agreement with observed U1 and U4, an ingress
    # longitude correction must be at least the lower ingress endpoint,
    # while an egress correction cannot exceed its upper endpoint.
    u1,u2,u3,u4=contacts
    lower=u1['trace']['literal_inverse']['phase_delta_interval_arcmin'][0]
    upper=u4['trace']['literal_inverse']['phase_delta_interval_arcmin'][1]
    residuals=[z['profiles']['combined']['residual_min'] for z in contacts]
    obstructions=dict(u1_phase_lower_arcmin=lower,u4_phase_upper_arcmin=upper,
        common_fixed_phase_feasible=lower<=upper,
        common_clock_minimax_residual_min=(max(residuals)-min(residuals))/2,
        fixed_latitude_only_impossible_contacts=[z['utc'] for z in contacts if z['trace']['literal_inverse']['latitude_delta_interval_arcmin'] is None],
        fixed_latitude_only_impossible_stages=[z['utc'] for z in stages if z['trace']['literal_inverse']['latitude_delta_interval_arcmin'] is None])
    log('summary',profiles=summary,durations=durations,common_stage_translation_min=shift,groups=groups,obstructions=obstructions)
    return dict(rows=rows,contacts=contacts,stages=stages,durations=durations,summary=summary,groups=groups,
          transfers=transfers,observation_sources=ob['sources'],obstructions=obstructions,common_stage_translation_min=shift,
          common_stage_translation_feasible=shift[0]<=shift[1],repair_installed=False)

if __name__=='__main__':
    with investigation('lunar_observed_phase_inverse',question='Reverse reported lunar limb contacts and observed-stage timing constraints',
        verses=['III.6','III.18–21','III.25','IV.3','IV.38–44'],units='Kali days, UT nominally UTC, arcminutes and yojanas',
        backend='strict source clocks and unchanged historical profile; inverse diagnostic only') as log:
        n=native(log);h=fingerprint(n);log('native_frozen',sha256=h,phases=len(n['rows']))
        q=compare(n,log);assert fingerprint(n)==h and frozen()==n['frozen_sha256']
        print(json.dumps(dict({k:v for k,v in n.items() if k!='rows'},predictions_sha256=h,**q),ensure_ascii=False,separators=(',',':'),allow_nan=False))
