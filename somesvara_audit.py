"""IV.48 location-free observational-state experiment; frozen forward kernels.

Positions come from regular, independent Earth-centre geometric ephemerides,
not from target eclipse times, classifications, or modern orbital elements.
The numerical inverse is our implementation of the comparison of successive
true/mean motions, not a claim that IV.48 prescribes least-squares.
"""
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math as m
from pathlib import Path
import canon as c
from aryabhatiya import circle, delta, calendar_jd, jya, arc
from pattern_audit import correction, karna, QS, QM, MR, SR, native, root, H, latitude, inv_lat
from kali_transit import START, END
from intersection_audit import cone_geometry, kind, RE, RS, RM
from combined_audit import digest
from diagnostics import investigation
from recent_eclipses import ut
from gola import root as bisect, minimum
ROOT=Path(__file__).parent
RATES=[360*n/c.DAYS for n in (c.SUN,c.MOON,c.APSIS,-c.NODE)]
NS,NM,NA,NP=RATES
# Regular grid fixed before evaluation; 28-day window spans one anomalistic cycle.
# 7-day refresh and a five-day lead before the *native mean* syzygy.
PROFILES=(('weekly_28',7,28),('weekly_14',7,14),('weekly_7',7,7),
          ('daily_28',1,28),('monthly_28',28,28),('single_28',0,28))
PRIMARY='weekly_28'
FIRST=calendar_jd('2024-12-01')
def read(p):return json.loads((ROOT/p).read_text())
def lonlat(v):
    x,y,z=v
    return circle(m.degrees(m.atan2(y,x))),m.degrees(m.atan2(z,m.hypot(x,y)))
def observations(data):
    return {row[0]:(lonlat(row[1])[0],*lonlat(row[2])) for row in data['rows']}
def estimate_anomaly(samples,mean_rate,apsis_rate,q):
    """Compare observed minus uniform mean displacement, anchor-relative.

    Only the anomaly phase is unknown. No zero point, rate or amplitude is
    fitted to eclipse outcomes. Grid search + local bounded minimization of
    native jyā model; keep second separated local minima for identifiability.
    """
    n=len(samples)-1
    steps=[(i-n,delta(s-samples[-1]-mean_rate*(i-n))) for i,s in enumerate(samples)]
    def loss(k):
        e=correction(k,q)
        return sum((delta(correction(k+(mean_rate-apsis_rate)*d,q)-e-r))**2 for d,r in steps)/len(steps)
    grid=list(range(0,360,2)); vals=[loss(k) for k in grid]
    candidates=[]
    for i,k in enumerate(grid):
        if vals[i]<=vals[i-1] and vals[i]<=vals[(i+1)%len(vals)]:
            a=minimum(loss,k-2,k+2)
            candidates.append((loss(a),circle(a)))
    candidates.sort()
    err,k=candidates[0]
    mismatches=[delta(correction(k+(mean_rate-apsis_rate)*d,q)-correction(k,q)-r) for d,r in steps]
    return dict(anomaly=k,rms_deg=m.sqrt(err),max_deg=max(map(abs,mismatches)),
                alternatives=[dict(anomaly=kk,rms_deg=m.sqrt(e)) for e,kk in candidates[:4]],
                correction=correction(k,q),samples=len(samples))

def node_crossings(obs,anchor,window=28):
    """Signed latitude zero, with rising/descending branch; no inclination fit."""
    found=[]
    for day in range(int(anchor-.5)-window+1,int(anchor-.5)+1):
        t=day+.5
        if t-1 not in obs or t not in obs:continue
        _,l0,b0=obs[t-1];_,l1,b1=obs[t]
        if (b0<0<=b1) or (b0>0>=b1):
            f=-b0/(b1-b0);z=t-1+f
            l=circle(l0+f*delta(l1-l0))
            node=circle(l-(0 if b1>b0 else 180))
            found.append(dict(jd=z,node=node,node_at_anchor=circle(node+NP*(anchor-z)),
                              ascending=b1>b0,beta_pair=[b0,b1],lon_pair=[l0,l1]))
    return found

def node_inverse(obs,anchor):
    """IV.48 direct jyā proportion + quadrant from successive signed beta.
    Out-of-range latitudes remain impossible, not clipped.
    """
    _,l,b=obs[anchor];prev=obs[anchor-1][2]
    if abs(b)>c.INCL[1]:
        return dict(valid=False,beta=b,previous_beta=prev,reason='outside frozen maximum latitude')
    a=inv_lat(b,'inverse')
    # Positive latitude trend -> increasing jyā for advancing argument.
    arg=circle(a if b>=prev else 180-a)
    return dict(valid=True,beta=b,previous_beta=prev,arg=arg,node=circle(l-arg))

def initialize(obs,anchor,window):
    arr=[obs[anchor+i] for i in range(-window,1)]
    S=estimate_anomaly([x[0] for x in arr],NS,0,QS)
    M=estimate_anomaly([x[1] for x in arr],NM,NA,QM)
    crossings=node_crossings(obs,anchor)
    if not crossings:raise ArithmeticError('No before-anchor signed latitude zero')
    # Latest zero: unique quadrant without relying on amplitude; not tuned by score.
    node=crossings[-1]['node_at_anchor']
    sl,ml,b=arr[-1]
    # Maintain the original fixed solar apogee; rotate entire observed frame
    # by the same angle, defined by its independently inferred solar anomaly.
    sm=circle(c.APOGEE[0]+S['anomaly'])
    rotation=delta(sm+S['correction']-sl)
    mm=circle(ml+rotation-M['correction'])
    A=circle(mm-M['anomaly']); P=circle(node+rotation)
    t=anchor-c.EPOCH_UT
    n=native(t)
    return dict(anchor_jd=anchor,anchor_ut=ut(t),window_days=window,rotation_deg=rotation,
                sun_mean=sm,moon_mean=mm,apsis=A,node=P,sun_fit=S,moon_fit=M,
                observed_sun=sl,observed_moon=ml,observed_beta=b,
                inferred_relative_apsis=delta(A-sm-S['correction']),
                inferred_relative_node=delta(P-sm-S['correction']),
                node_displacement_relative_sun=delta((P-sm-S['correction'])-(n['node']-n['sun'])),
                apsis_displacement_relative_sun=delta((A-sm-S['correction'])-(n['apsis']-n['sun'])),
                crossings=crossings,direct_inverse=node_inverse(obs,anchor),
                max_three_day_lat_residual=max(abs(obs[anchor-i][2]-latitude(
                    obs[anchor-i][1]-(node-NP*i),'inverse')) for i in range(3)))

def propagate(s,jd):
    d=jd-s['anchor_jd']
    sm,mm,A,P=(circle(s[k]+r*d) for k,r in zip(('sun_mean','moon_mean','apsis','node'),RATES))
    sa,ma=delta(sm-c.APOGEE[0]),delta(mm-A)
    sun,moon=circle(sm+correction(sa,QS)),circle(mm+correction(ma,QM))
    return dict(sun=sun,moon=moon,node=P,apsis=A,sun_mean=sm,moon_mean=mm,
                sun_anomaly=sa,moon_anomaly=ma,sun_manda=correction(sa,QS),moon_manda=correction(ma,QM),
                sun_distance=float(SR)*karna(sa,QS)/c.R,
                moon_distance=float(MR)*karna(ma,QM)/c.R,
                beta=latitude(moon-P,'inverse'))

def predict(k,s):
    solar=k%2==0;center=c.EPOCH_UT+float(k*H)
    def elong(jd):
        p=propagate(s,jd);return delta(p['moon']-p['sun']-(0 if solar else 180))
    t=bisect(elong,center-3,center+3)
    def geom(jd):
        p=propagate(s,jd)
        return cone_geometry(p['sun_distance'],p['moon_distance'],delta(p['moon']-p['sun']),p['beta'],solar)
    # Independent minima, no Earth surface witness or local parallax.
    names=('penumbra','umbra','antumbra') if solar else ('outer','inner')
    minima={}
    for name in names:
        u=minimum(lambda v:geom(v)['gaps'][name],t-.35,t+.35)
        minima[name]=dict(jd=u,gap=geom(u)['gaps'][name])
    gaps={n:v['gap'] for n,v in minima.items()}
    p=propagate(s,t);g=geom(t)
    return dict(k=k,solar=solar,phase_jd=t,phase_ut=ut(t-c.EPOCH_UT),
                model=kind(gaps,solar),phase_error_deg=elong(t),lead_days=t-s['anchor_jd'],
                anchor_jd=s['anchor_jd'],state=p,geometry=g,minima=minima)

def native_control(k):
    t=root(k);n=native(t);solar=k%2==0
    def geom(v):
        p=native(v)
        return cone_geometry(p['s'],p['mo'],delta(p['moon']-p['sun']),latitude(p['moon']-p['node'],'inverse'),solar)
    names=('penumbra','umbra','antumbra') if solar else ('outer','inner')
    gaps={name:geom(minimum(lambda v:geom(v)['gaps'][name],t-.35,t+.35))['gaps'][name] for name in names}
    return dict(k=k,model=kind(gaps,solar),phase_jd=c.EPOCH_UT+t,phase_ut=ut(t))

def contact_inverse(evidence,log):
    """Literal IV.48 two half-duration inverse with pre-2025 USNO surrogates.
    The source trairāśika is 270 arcmin, not a newly estimated inclination.
    MID and ecliptic opposition are both audited; at MID equal halves often
    make the source quadrant unidentifiable. The independent longitude and
    latitude sign are read from geometric JPL vectors, not an observer.
    """
    data=observations(evidence)
    def at(t):return data[min(data,key=lambda x:abs(x-t))]
    records=[]
    for e in evidence['events']:
        clock=lambda key:calendar_jd(e['date']+'T'+e[key])
        for center in ('mid','phase'):
            t=clock(center);sl,ml,beta=at(t)
            us,um,_=at(t+.5);ls,lm,_=at(t-.5)
            rel=delta(um-lm)-delta(us-ls)
            n=native(t-c.EPOCH_UT)
            half=[(t-clock('u1'))*1440,(clock('u4')-t)*1440]
            width=c.R*(RE-(RS-RE)*n['mo']/n['s']+RM)/n['mo']
            chords=[rel*60*h/1440 for h in half]
            squares=[width*width-x*x for x in chords]
            inferred=[m.sqrt(q) if q>=0 else None for q in squares]
            # USNO contacts rounded to 0.1 minute, phase to 1 minute.
            tol=.2 if center=='mid' else 1.1
            diff=half[0]-half[1]
            quadrants=['odd','even'] if abs(diff)<=tol else ['odd' if diff>0 else 'even']
            candidates=[]
            # Each measured half separately recovers |beta|, hence a candidate.
            # Difference is retained, not averaged as if equal.
            for i,b in enumerate(inferred):
                if b is None or b>60*c.INCL[1]:continue
                a=arc(c.R*b/(60*c.INCL[1]))
                for q in quadrants:
                    u=(a if q=='odd' else 180-a) if beta>=0 else (180+a if q=='odd' else 360-a)
                    node=circle(ml-u)
                    candidates.append(dict(half=i+1,quadrant=q,argument=u,node=node,
                        node_at_initial=circle(node+NP*(FIRST-t)),
                        predicted_signed_beta=m.copysign(b/60,beta)))
            rec=dict(date=e['date'],center=center,jd=t,half_minutes=half,true_relative_deg_per_day=rel,
                      contact_radius_arcmin=width,chords_arcmin=chords,radicands=squares,
                      recovered_abs_beta_arcmin=inferred,signed_beta_reference=beta,
                      reference_moon=ml,quadrants=quadrants,candidates=candidates,
                      signs_only_for_inference=True)
            records.append(rec);log('contact_inverse',**rec)
    return records

def contact_forward(anchors,base_rows,contacts,log):
    # All literal candidates from the last pre-holdout eclipse; never choose
    # a candidate by comparing holdout labels. Propagate the fixed node rate.
    results={}
    for rec in contacts:
        if rec['date']!='2024-09-18':continue
        for cand in rec['candidates']:
            name=f"contact_{rec['center']}_{cand['half']}_{cand['quadrant']}"
            rr=[]
            for original in base_rows:
                s=anchors[(original['anchor_jd'],28)].copy()
                s['node']=circle(cand['node']+NP*(s['anchor_jd']-rec['jd'])+s['rotation_deg'])
                p=predict(original['k'],s);rr.append(p)
                log('contact_forward',profile=name,**p)
            results[name]=rr
    return results

def forward(obs,log,contacts=()):
    ks=[k for k in range(int(START/float(H))-1,int(END/float(H))+2) if START<=root(k)<END]
    anchors={};runs={}
    for name,cadence,window in PROFILES:
        results=[]
        for k in ks:
            deadline=c.EPOCH_UT+float(k*H)-5
            anchor=FIRST if cadence==0 else FIRST+int((deadline-FIRST)//cadence)*cadence
            assert anchor<=deadline
            key=(anchor,window)
            if key not in anchors:
                s=anchors[key]=initialize(obs,anchor,window)
                log('initialize',**s)
            p=predict(k,anchors[key]);assert p['lead_days']>0
            results.append(p);log('forward',profile=name,**p)
        runs[name]=results
    runs.update(contact_forward(anchors,runs[PRIMARY],contacts,log))
    baseline=[native_control(k) for k in ks]
    log('predictions_frozen',profiles=list(runs),cases=len(ks),
        sha256=hashlib.sha256(json.dumps([baseline,runs],sort_keys=True).encode()).hexdigest())
    return anchors,runs,baseline

def compare(anchors,runs,baseline,recent,log):
    # No catalogue consulted by forward(). Here labels and clocks are joined.
    labels={r['k']:r for r in recent['rows']}
    base={r['k']:r for r in baseline}
    assert set(labels)==set(base)
    reference=lambda r:r['nasa']['kind'] if r['nasa'] else 'none'
    cases=[k for k,r in base.items() if r['model']!=reference(labels[k])]
    assert len(cases)==10
    profiles={}
    for name,rr in runs.items():
        rows=[]
        for r in rr:
            k=r['k'];l=labels[k];expected=reference(l)
            ref_jd=calendar_jd(l['nasa_phase'])
            p=dict(**r,expected=expected,ref_id=l['nasa']['id'] if l['nasa'] else None,
                   reference_phase=l['nasa_phase'],native=base[k]['model'],
                   native_phase=base[k]['phase_ut'],
                   residual_min=(r['phase_jd']-ref_jd)*1440,
                   native_residual_min=(base[k]['phase_jd']-ref_jd)*1440,
                   original_discrepancy=k in cases,match=r['model']==expected)
            rows.append(p);log('heldout',profile=name,k=k,expected=expected,actual=p['model'],
                              original=p['native'],residual_min=p['residual_min'],match=p['match'])
        profiles[name]=dict(rows=rows,summary=dict(matches=sum(r['match'] for r in rows),
            resolved=sum(r['match'] for r in rows if r['original_discrepancy']),
            new_discrepancies=sum(not r['match'] for r in rows if not r['original_discrepancy']),
            unresolved=sum(not r['match'] for r in rows),
            phase_mae_min=sum(abs(r['residual_min']) for r in rows)/len(rows),
            max_phase_error_min=max(abs(r['residual_min']) for r in rows),
            min_lead_days=min(r['lead_days'] for r in rows),max_lead_days=max(r['lead_days'] for r in rows)))
    return dict(profiles=profiles,cases=cases,native_matches=len(base)-10,
                native_phase_mae_min=sum(abs((x['phase_jd']-calendar_jd(labels[k]['nasa_phase']))*1440)
                    for k,x in base.items())/len(base))

if __name__=='__main__':
    before=digest()
    with investigation('somesvara_observational_state',verses=['1.3','1.4','1.8','1.10','1.12','3.21','4.34','4.38','4.39','4.40','4.41','4.42','4.48'],
                       source='DE441 daily Earth-center surrogate; GRETIL Someśvara IV.48',
                       units='UT JD, degrees, yojanas, arcminutes',no_surface_observer=True,
                       fixed=before,primary=PRIMARY,profiles=PROFILES) as log:
        evidence=read('evidence/geocentric_daily.json')
        contacts=contact_inverse(read('evidence/pre2025_contacts.json'),log)
        anchors,runs,baseline=forward(observations(evidence),log,contacts)
        result=compare(anchors,runs,baseline,read('validation/recent.json'),log)
        pairs=[]
        first_pair=next(r for r in contacts if r['date']=='2023-10-28' and r['center']=='phase')
        last_pair=next(r for r in contacts if r['date']=='2024-09-18' and r['center']=='phase')
        for a in first_pair['candidates']:
            for b in last_pair['candidates']:
                elapsed=last_pair['jd']-first_pair['jd']
                inferred=delta(b['node']-a['node'])/elapsed
                pairs.append(dict(first_half=a['half'],second_half=b['half'],elapsed_days=elapsed,
                    inferred_rate_deg_per_day=inferred,frozen_rate_deg_per_day=NP,
                    residual_deg=delta(b['node']-a['node']-NP*elapsed)))
        log('contact_pair_rate',pairs=pairs)
        result.update(contact_pair_rates=pairs,primary=PRIMARY,profiles_spec=PROFILES,no_observer=True,epoch_unchanged=True,
                      frozen_sha256=before,reference=evidence['source'],sample_count=len(evidence['rows']),
                      anchors=list(anchors.values()),surrogate_not_raw_observation=True,
                      state_only=True,contacts=contacts)
        from drift_audit import reference,reference_geometry
        reference_rows={round(r[0],8):r for r in read('evidence/de441_drift.json')['rows']}
        residual_checks=[]
        for r in result['profiles'][PRIMARY]['rows']:
            if r['match']:continue
            t=calendar_jd(r['reference_phase'])
            ref=reference(reference_rows[round(t,8)])
            refgeo=reference_geometry(ref,r['solar'])
            item=dict(k=r['k'],reference_phase=r['reference_phase'],model_beta=r['state']['beta'],
                      reference_beta=ref['moon_beta'],reference_clearance_arcmin=refgeo['clearance'],
                      reference_distance_ratio=ref['sun_dist']/ref['moon_dist'],
                      native_distance_ratio=r['state']['sun_distance']/r['state']['moon_distance'],
                      minimum_gaps=r['minima'])
            residual_checks.append(item);log('negative_control',**item)
        result['residual_checks']=residual_checks
        assert before==digest()
        log('summary',**{k:x['summary'] for k,x in result['profiles'].items()})
        (ROOT/'validation/somesvara.json').write_text(json.dumps(result,separators=(',',':'),allow_nan=False)+'\n')
        for k,x in result['profiles'].items():print(k,x['summary'])
