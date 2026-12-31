"""III.10 / IV.48 dated-state workflow; independent rolling forecast.

Only dated position proxies preceding the prediction anchor enter the
initialized state. Original revolution counts, epicycle amplitudes, distance
scale, inclination, calendar and all other predictors are unchanged.
NASA phase/eclipse catalogues are downstream validation only.
"""
from collections import Counter
import csv
from fractions import Fraction as F
from functools import lru_cache
import hashlib
import json
from math import asin, atan2, cos, degrees, hypot, radians, sin, sqrt, tan
from statistics import mean
import canon as c
from aryabhatiya import arc, calendar_jd, circle, delta, jya
from diagnostics import investigation
from eclipse_pipeline_audit import cls, edge_result, literal_state
from epoch_499_audit import sources as epoch_sources
from kali_state_audit import Clock, ROOT, source_counts
from lunar_focus_audit import frozen as prior_frozen, EDGES
from lunar_seasonal_audit import context, SEASONS
from obliquity_audit import vcw
from recent_eclipses import ut
from somesvara_audit import initialize, propagate, observations, contact_inverse, RATES, estimate_anomaly, QS, NS
from tithi_clock_audit import fingerprint
from gola import root as zero
from intersection_audit import RE, RS, RM

SOURCES = {
    'III.10': 'Sūryadeva, K. V. Sarma ed. (1976), Sanskrit p.94: ग्रहोच्चपातमध्यमाः शुद्धाः; traditional subsequent kṣepaśodhana, including both ayanas.',
    'IV.48': 'Sūryadeva, Sanskrit pp.182–183: solar gnomon, sunrise/sunset, noon and repeated observations for two or three years; Moon and planet conjunction verification.',
    'Someśvara IV.48': 'GRETIL lines 7231–7252: true/mean difference from successive moonrises, eclipse chord, quadrant, meridian-shadow alternative.',
    'edition': 'https://www.ebharatisampat.in/pdfs/ebharati-pdf-1644218746AryabhatiyaofAryabhata-Commentary-SuryadevYajan-KVSharma-Vol-3.pdf#page=35',
    'gretil': 'https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm',
}
FILES = ('geocentric_quarter_transfer.json','geocentric_quarter_middle.json','geocentric_quarter_recent.json')
ORIGIN = calendar_jd('2020-12-01')
WINDOW, REFRESH, LEAD = 28, 7, 5
GROUPS = (*SEASONS,'Uttarāyaṇa','Dakṣiṇāyana')

def frozen():
    return {**prior_frozen(), **{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
        for n in ('canon.py','aryabhatiya.py','gola.py','somesvara_audit.py','epoch_499_audit.py',
                  'lunar_focus_audit.py','lunar_obliquity_focus.py','validation/lunar_focus.json',
                  'validation/lunar_obliquity_focus.json')}}

def read(name):
    return json.loads((ROOT/name).read_text())

def load_positions():
    daily, hashes = {}, {}
    for f in FILES:
        path='evidence/'+f
        d=read(path)
        assert d['model']=='DE441' and d['cadence_days']==.25
        hashes[path]=hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
        for t,s,m in d['rows']:
            if t%1!=.5:continue  # 00:00 UT, independent regular grid
            if t in daily:assert daily[t]==(s,m)
            daily[t]=(s,m)
    assert sorted(daily)==[min(daily)+i for i in range(len(daily))]
    obs=observations({'rows':[[t,*v] for t,v in sorted(daily.items())]})
    return obs,daily,hashes

def checkpoint(clock,log):
    t=F(3600*clock.D,clock.s)
    counts=(clock.s,clock.m,clock.a,clock.p)
    values=[clock.angle(t,n) for n in counts]
    q=dict(kali_solar_year=3600,day_exact=str(t),day=float(t),ut=ut(float(t)),
        tracks=dict(zip(('sun_mean','moon_mean','apsis','node'),map(float,values))),
        exact_angles=list(map(str,values)),rate_deg_day=list(RATES))
    log('source_epoch_checkpoint',**q)
    return t,values,q

def rebased(clock,t,checkpoint_day,angles):
    ns=(clock.s,clock.m,clock.a,clock.p)
    out=[(a+F(360*n,clock.D)*(F(t)-checkpoint_day))%360 for a,n in zip(angles,ns)]
    assert out==[clock.angle(t,n) for n in ns]
    return list(map(float,out))

def long_solar_initializer(obs,anchor):
    """Sūryadeva's longer solar observing interval, capped at 730 days.
    Solar state inference uses Someśvara's true/mean difference principle,
    not a new annual rate or a fitted obliquity. Earlier dates use all
    available past observations, explicitly short of the requested interval.
    """
    z=initialize(obs,anchor,WINDOW)
    lo=max(min(obs),anchor-729)
    days=int(anchor-lo)+1
    solar=estimate_anomaly([obs[lo+i][0] for i in range(days)],NS,0,QS)
    sm=circle(c.APOGEE[0]+solar['anomaly'])
    rot=delta(sm+solar['correction']-obs[anchor][0])
    shift=delta(rot-z['rotation_deg'])
    z.update(sun_fit=solar,sun_mean=sm,rotation_deg=rot,
        short_window_rotation_deg=z['rotation_deg'],solar_window_days=days,
        solar_window_complete=days==730)
    for key in ('moon_mean','apsis','node'):z[key]=circle(z[key]+shift)
    # Keep relative state fields consistent with the rotated ecliptic.
    s=circle(sm+solar['correction'])
    z['inferred_relative_apsis']=delta(z['apsis']-s)
    z['inferred_relative_node']=delta(z['node']-s)
    # Common-frame shift leaves the relative node/apsis-to-true-Sun unchanged.
    return z

def native_schema(p):
    return dict(p,pata=p['node'],mandocca=p['apsis'])

def geom(p):
    # Same signed finite-cone geometry as the historical audit, here using
    # the IV.48 initialized strict first-state distances and lunar latitude.
    S,M=p['sun_distance'],p['moon_distance']
    e,b=map(radians,(delta(p['moon']-p['sun']),p['beta']))
    x=-M*cos(b)*cos(e);h=M*hypot(cos(b)*sin(e),sin(b))
    q=(RS+RE)/S;z=(RS-RE)/S
    pen=h*sqrt(1-q*q)-q*x-RE-RM
    umb=h*sqrt(1-z*z)+z*x-RE-RM
    return dict(penumbra=pen,outer=umb,inner=umb+2*RM,
            axis=h,x=x,shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*M/S)

def forecast(k,anchor,clock,log,profile):
    center=float(k*clock.H)
    @lru_cache(None)
    def state(t):
        return propagate(anchor,t+c.EPOCH_UT)
    t=zero(lambda d:delta(state(d)['moon']-state(d)['sun']-180),center-3,center+3)
    assert c.EPOCH_UT+t>anchor['anchor_jd']
    edges={e:edge_result(lambda d:geom(state(d))[e],t) for e in EDGES}
    literal={e:edge_result(lambda d:literal_state(native_schema(state(d)),0,True)[e],t) for e in EDGES[1:]}
    def point(d):
        z=state(d)
        return dict(day=d,**context(native_schema(z)),beta=z['beta'],
            sun_manda=z['sun_manda'],moon_manda=z['moon_manda'],
            sun_distance=z['sun_distance'],moon_distance=z['moon_distance'],**geom(z))
    p=point(t);points={e+'_'+s:point(z[s]) for e,z in edges.items() for s in ('day','first','last') if s in z}
    lpoints={e+'_'+s:point(z[s]) for e,z in literal.items() for s in ('day','first','last') if s in z}
    out=dict(day=t,ut=ut(t),lead_days=t+c.EPOCH_UT-anchor['anchor_jd'],kind=cls(edges),
        literal_kind=cls(literal,False),edges=edges,literal_edges=literal,phase=p)
    log('prediction',k=k,profile=profile,anchor=anchor['anchor_jd'],**out,checkpoints=points,literal_checkpoints=lpoints)
    return out

def shadow(dec,lat=24.):
    """Unit śaṅku, signed midday shadow and ideal horizon sunrise amplitude.
    Latitude is Sūryadeva's textual Ujjayinī convention, not a real station.
    Spherical geometry is a synthetic observing-bench check, not input to
    the ecliptic predictor. No refraction, parallax, or clock correction.
    """
    q=tan(radians(lat-dec))
    amp=degrees(asin(sin(radians(dec))/cos(radians(lat))))
    return dict(dec_deg=dec,shadow_height_ratio=q,sunrise_north_of_east_deg=amp,
            sunset_north_of_west_deg=amp,inverse_declination_deg=meridian_shadow_inverse(q,lat))

def meridian_shadow_inverse(shadow_ratio,latitude_deg):
    """Signed noon/meridian gnomon ratio -> declination, no fitted tilt."""
    return latitude_deg-degrees(atan2(shadow_ratio,1))

def meridian_witness(anchor,obs):
    """Someśvara IV.48 alternative: difference of lunar declinations.
    Synthetic independent J2000 meridian observations only; actual
    topocentric corrections would require timestamped site measurements.
    Report the approximation, rather than silently substituting it for beta.
    """
    _,lon,beta=obs[anchor];eps=radians(vcw(2000))
    l,b=map(radians,(lon,beta))
    dec=degrees(asin(sin(b)*cos(eps)+cos(b)*sin(l)*sin(eps)))
    on=degrees(asin(sin(l)*sin(eps)))
    ratio=tan(radians(24-dec))
    recovered=meridian_shadow_inverse(ratio,24)
    v=recovered-on
    return dict(bench_latitude_deg=24,shadow_ratio=ratio,declination_deg=recovered,
        ecliptic_declination_deg=on,declination_difference_deg=v,
        coordinate_beta_deg=beta,error_arcmin=60*(v-beta),raw_measurement=False,
        valid_frozen_inclination=abs(v)<=c.INCL[1])

def sun_declination(lon,eps):
    return degrees(asin(sin(radians(eps))*sin(radians(lon))))

def verification(anchor,obs,log):
    """Sūryadeva IV.48 daily verification, previous 730 civil days if available.
    Back-propagation from the anchor is a retrospective check, not a forecast
    or a fit. Both same-native-frame and independent J2000 frame witnesses.
    """
    t=anchor['anchor_jd'];lo=max(min(obs),t-729)
    samples=[]
    eps=vcw(2000) # J2000 frame of input vectors; diagnostic only
    for d in range(int(lo-.5),int(t-.5)+1):
        jd=d+.5
        p=propagate(anchor,jd);solar=obs[jd][0]
        pred=shadow(context(native_schema(p))['declination_deg'])
        common=shadow(sun_declination(circle(solar+anchor['rotation_deg']),c.OBLIQUITY))
        ref=shadow(sun_declination(solar,eps))
        assert abs(ref['inverse_declination_deg']-ref['dec_deg'])<1e-10
        samples.append(dict(jd=jd,rtu=context(native_schema(p))['rtu'],ayana=context(native_schema(p))['ayana'],
            sun_native=p['sun'],sun_proxy_j2000=solar,predicted=pred,common_frame_proxy=common,reference_j2000=ref))
    def mae(k):return mean(abs(x['predicted']['dec_deg']-x[k]['dec_deg']) for x in samples)*60
    ans=dict(days=len(samples),first_jd=lo,last_jd=t,full_two_year_window=len(samples)==730,
        native_frame_declination_mae_arcmin=mae('common_frame_proxy'),j2000_declination_mae_arcmin=mae('reference_j2000'),
        native_min_declination_deg=min(x['predicted']['dec_deg'] for x in samples),
        native_max_declination_deg=max(x['predicted']['dec_deg'] for x in samples),
        proxy_min_declination_deg=min(x['reference_j2000']['dec_deg'] for x in samples),
        proxy_max_declination_deg=max(x['reference_j2000']['dec_deg'] for x in samples))
    log('suryadeva_synthetic_shadow_verification',anchor=t,bench_latitude_deg=24,
        measured=False,**ans,samples=samples)
    return ans

def actual_contact_probe(clock,anchors,rows,log):
    """Someśvara IV.48 with actual independently timed ALPO U1 and U4.
    No measured center or latitude sign exists in these records. The
    contact midpoint is an explicitly conditional surrogate and all four
    branches are preserved. Only the following full moon is forecast.
    """
    data=read('evidence/lunar_contact_observations.json')
    rs=[r for r in data['contacts'] if r['source']=='hays' and r['edge']=='outer']
    assert len(rs)==2
    first,last=sorted(calendar_jd(r['utc']) for r in rs)
    mid=(first+last)/2;half=(last-first)*720
    a=max((v for v in anchors.values() if v['anchor_jd']<first),key=lambda v:v['anchor_jd'])
    p=propagate(a,mid)
    step=1/1440
    q1,q2=propagate(a,mid-step),propagate(a,mid+step)
    rate=delta((q2['moon']-q2['sun'])-(q1['moon']-q1['sun']))/(2*step)
    width=literal_state(native_schema(p),0,True)
    radius=width['moon_radius']+width['umbra_radius']
    chord=rate*60*half/1440;radicand=radius**2-chord**2
    probe=dict(source=data['sources']['hays'],first=rs[0],last=rs[1],midpoint_jd=mid,
        midpoint_measured=False,latitude_sign_measured=False,relative_rate_deg_day=rate,
        contact_radius_arcmin=radius,chord_arcmin=chord,radicand=radicand,branches=[])
    if radicand>=0 and sqrt(radicand)<=270:
        b=sqrt(radicand);u=arc(c.R*b/270)
        k=next(r['k'] for r in rows if c.EPOCH_UT+float(r['k']*clock.H)>last+10)
        for arg in (u,180-u,180+u,360-u):
            node=circle(p['moon']-arg)
            seed=dict(anchor_jd=mid,sun_mean=p['sun_mean'],moon_mean=p['moon_mean'],apsis=p['apsis'],node=node)
            out=forecast(k,seed,clock,log,'actual_contact_candidate')
            probe['branches'].append(dict(argument_deg=arg,node_deg=node,k=k,forecast=out))
    log('actual_contact_inversion',**probe)
    return probe

def run(log):
    before=frozen(); sc=source_counts();source=epoch_sources();clock=Clock(sc)
    cp,angles,epoch=checkpoint(clock,log)
    obs,raw,hashes=load_positions()
    log('source_and_input_boundary',source=SOURCES,source_check=source,counts=sc,positions=hashes,
        first_jd=min(obs),last_jd=max(obs),daily_samples=len(obs),input='JPL DE441 geometric J2000 positional proxies, not raw observations')
    anchors={}; long_anchors={}; rows=[]
    lo,hi=(calendar_jd(d)-c.EPOCH_UT for d in ('2021-01-01','2027-01-01'))
    for k in range(int(lo/float(clock.H))-3,int(hi/float(clock.H))+4):
        if k%2==0:continue
        d,_=clock.phase(k,'direct')
        if not lo<=d<hi:continue
        mean_jd=c.EPOCH_UT+float(k*clock.H)
        anchor=ORIGIN+REFRESH*int((mean_jd-LEAD-ORIGIN)//REFRESH)
        for a in (ORIGIN,anchor):
            if a in anchors:continue
            z=initialize(obs,a,WINDOW)
            exact=rebased(clock,F(a)-F(c.EPOCH_UT),cp,angles)
            offsets=[delta(z[k]-v) for k,v in zip(('sun_mean','moon_mean','apsis','node'),exact)]
            z.update(native_499_rebased_angles_deg=exact,observation_state_offsets_deg=offsets)
            z['meridian_witness']=meridian_witness(a,obs)
            z['solar_verification']=verification(z,obs,log)
            log('dated_state_initialization',**z)
            anchors[a]=z
        if anchor not in long_anchors:
            z=long_solar_initializer(obs,anchor)
            exact=rebased(clock,F(anchor)-F(c.EPOCH_UT),cp,angles)
            z.update(native_499_rebased_angles_deg=exact,observation_state_offsets_deg=[
                delta(z[key]-v) for key,v in zip(('sun_mean','moon_mean','apsis','node'),exact)])
            z['meridian_witness']=meridian_witness(anchor,obs)
            z['solar_verification']=verification(z,obs,log)
            log('long_solar_initialization',**z)
            long_anchors[anchor]=z
        profiles={name:forecast(k,a,clock,log,name) for name,a in [
            ('weekly_28',anchors[anchor]),('single_28',anchors[ORIGIN]),('suryadeva_long',long_anchors[anchor]),
            ('frozen_first_state',dict(anchor_jd=c.EPOCH_UT,sun_mean=0.,moon_mean=0.,apsis=90.,node=180.))]}
        rows.append(dict(k=k,anchor_jd=anchor,profiles=profiles))
        if len(rows)%12==0:print('forecast',len(rows),file=__import__('sys').stderr,flush=True)
    assert len(rows)==74 and frozen()==before
    # Published immutable prediction digest before any NASA event/phase table
    # (including historical baseline labels) is loaded.
    actual=actual_contact_probe(clock,anchors,rows,log)
    prediction=dict(epoch=epoch,anchors=list(anchors.values()),long_anchors=list(long_anchors.values()),rows=rows,positions=hashes,actual_contact=actual)
    seal=fingerprint(prediction);log('predictions_frozen',sha256=seal,phases=len(rows))
    # Literal eclipse inverse on existing USNO pre-2025 predictions, solely
    # as an ambiguity diagnostic. No candidate is chosen using NASA labels or
    # inserted retroactively into the forecasts (both dates are in this test set).
    inv=contact_inverse(read('evidence/pre2025_contacts.json'),log)
    ref=read('validation/lunar_focus.json')
    baseline={r['k']:r for r in ref['rows']}
    ph=[dict(jd=calendar_jd(r['ut']),**r) for r in read('evidence/nasa_quarter_phases_2021_26.json')['phases'] if r['angle']==180]
    cat=[dict(jd=calendar_jd(r['td'])-int(r['delta_t'])/86400,**r) for r in csv.DictReader((ROOT/'evidence/nasa_lunar_century.csv').read_text().splitlines()) if '2021'<=r['td'][:4]<='2026']
    durations=read('evidence/nasa_eclipse_residual_contacts.json')['events']
    assert len(ph)==74
    compared=[];ids=[]
    for r in rows:
        k=r['k'];p=r['profiles']['suryadeva_long'];center=c.EPOCH_UT+float(k*clock.H)
        matches=[x for x in ph if abs(x['jd']-center)<3];assert len(matches)==1
        n=matches[0];events=[x for x in cat if abs(x['jd']-n['jd'])<1];assert len(events)<=1
        e=events[0] if events else None
        if e:ids.append(e['id'])
        expected=e['kind'] if e else 'none'
        b=baseline[k];assert b['expected']==expected
        profiles={}
        for name,q in r['profiles'].items():
            v=dict(kind=q['kind'],literal_kind=q['literal_kind'],phase_error_min=(q['day']+c.EPOCH_UT-n['jd'])*1440)
            if e:
                a=durations.get(e['id'],{}).get('duration',{})
                v['duration_error_min']={ed:q['edges'][ed].get('duration',0)-a[ed] for ed in EDGES if ed in a}
            profiles[name]=v
        x=dict(k=k,date=n['ut'][:10],reference_id=e['id'] if e else '',expected=expected,
            native=b['native'],strict=b['strict'],native_rtu=b['rtu'],native_ayana=b['ayana'],
            rtu=p['phase']['rtu'],ayana=p['phase']['ayana'],profiles=profiles,
            native_phase_error_min=b['phase_delay_min'])
        compared.append(x);log('nasa_heldout_comparison',**x)
    assert len(set(ids))==len(ids)==len(cat)
    # Phase delay for historical native is to JPL geometric root, not NASA
    # rounded phase: separate benchmark, no false same-clock comparison.
    summaries={}
    for name in ('weekly_28','single_28','suryadeva_long','frozen_first_state'):
        fail=[r for r in compared if r['profiles'][name]['kind']!=r['expected']]
        errs=[r['profiles'][name]['phase_error_min'] for r in compared]
        summaries[name]=dict(matches=74-len(fail),literal_matches=sum(r['profiles'][name]['literal_kind']==('none' if r['expected']=='penumbral' else r['expected']) for r in compared),
            phase_mae_min=mean(map(abs,errs)),phase_max_abs_min=max(map(abs,errs)),
            original_repairs=[r['date'] for r in compared if r['native']!=r['expected'] and r not in fail],
            regressions=[r['date'] for r in fail if r['native']==r['expected']],mismatches=[r['date'] for r in fail])
    groups={}
    for g in GROUPS:
        rs=[r for r in compared if g in (r['rtu'],r['ayana'])]
        ns=[r for r in compared if g in (r['native_rtu'],r['native_ayana'])]
        groups[g]=dict(count=len(rs),native_count=len(ns),native_matches=sum(r['native']==r['expected'] for r in ns),
           long_matches=sum(r['profiles']['suryadeva_long']['kind']==r['expected'] for r in rs))
    by={r['k']:r for r in compared};transfers=[]
    for r in compared:
        for lun in (6,12,24):
            if r['k']+2*lun not in by:continue
            q=by[r['k']+2*lun]
            transfers.append(dict(lunations=lun,dates=[r['date'],q['date']],opposite_ayana=r['ayana']!=q['ayana'],
                rtu=[r['rtu'],q['rtu']],ayana=[r['ayana'],q['ayana']],native=[r['native'],q['native']],
                long=[r['profiles']['suryadeva_long']['kind'],q['profiles']['suryadeva_long']['kind']],expected=[r['expected'],q['expected']]))
    assert len(transfers)==180
    actual_results=[dict(argument_deg=b['argument_deg'],class_predicted=b['forecast']['kind'],
        expected=by[b['k']]['expected'],date=by[b['k']]['date']) for b in actual['branches']]
    log('actual_contact_heldout_branches',rows=actual_results)
    log('seasonal_comparison',groups=groups,transfers=transfers)
    assert fingerprint(prediction)==seal and frozen()==before
    summary=dict(phases=74,native_matches=sum(r['native']==r['expected'] for r in compared),profiles=summaries,
        anchor_count=len(anchors),long_anchor_count=len(long_anchors),two_year_windows=sum(a['solar_window_complete'] for a in long_anchors.values()),
        min_lead_days=min(r['profiles']['suryadeva_long']['lead_days'] for r in rows),max_lead_days=max(r['profiles']['suryadeva_long']['lead_days'] for r in rows),
        reference_eclipses=len(ids),recurrence_pairs=len(transfers))
    log('decision',**summary)
    return dict(constants_changed=False,baseline_changed=False,nasa_labels_before_prediction=False,inputs_are_raw_observations=False,
        source=SOURCES,source_check=source,frozen_sha256=before,prediction_sha256=seal,summary=summary,
        **prediction,comparisons=compared,groups=groups,transfers=transfers,contact_inverse=inv,actual_contact_comparison=actual_results)

if __name__=='__main__':
    with investigation('suryadeva_epoch_observation_74',question='III.10 epoch rebase and IV.48 prior-observation initialization for all 74 lunar phases',
        units='UT JD / Kali civil day; degrees and arcmin; yojanas; minutes',backend='unchanged source first-state and finite-cone extension; separate initialized profile',
        verses=['I.3–8','III.2–6','III.10','III.18–21','IV.3','IV.39–44','IV.48']) as log:
        print(json.dumps(run(log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
