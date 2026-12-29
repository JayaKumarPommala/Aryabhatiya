"""Independent Āryabhaṭīya solar-size pattern, pāta and manda constraint loop.

Native phases, exact count residues, and the source inverse closure are
computed before reference labels/clocks are read. The later inverse sets
are conditional constraints, never applied to the frozen predictor.
No observer or modern positions are used.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import accumulate
import json
import math as m
from pathlib import Path
import canon as c
from aryabhatiya import calendar_jd, delta, circle
from combined_audit import digest, state
from diagnostics import investigation
from intersection_audit import (cone_geometry, kind, bands, allowed_shifts,
                                interval_intersection, RE, RS, RM, MODES)
from kali_transit import START, END
from pata_audit import minimize
from recent_eclipses import ut

ROOT=Path(__file__).parent
# Independently reduce the actual I.3–4 integer counts and I.5 quarter.
REV_S,REV_M,REV_A,REV_P=c.SUN,c.MOON,c.APSIS,-c.NODE
T=c.DAYS
H=F(T,2*(REV_M-REV_S))
QS,QM=(F(c.MANDA[i][0])/360 for i in (0,1))
J=(0,*accumulate(c.DIFF))
R=J[-1]
STEP=F(90,len(J)-1)
# I.6 circumference and II.10 circumference-to-diameter ratio.
MR=F(21600*10*10000,62832)
SR=MR*F(REV_M,REV_S)
I=c.INCL[1]

def read(f):return json.loads((ROOT/f).read_text())

def count_angle(t,n):
    # Rational day remainder before converting to float (not track()).
    return float(((F(t)+F(c.QUARTERS*T,4))*n % T)*360/T)

def jy(a):
    a=a%360
    sign=-1 if a>180 else 1
    a=a%180
    x=min(a,180-a)/float(STEP)
    i=min(int(x),len(J)-2)
    return sign*(J[i]+(J[i+1]-J[i])*(x-i))

def aj(y):
    s=m.copysign(1,y);z=abs(y)
    if z>R+1e-8:raise ValueError('no real jyā')
    z=min(z,R)
    i=next(i for i in range(len(J)-1) if J[i+1]>=z)
    return s*float(STEP)*(i+(z-J[i])/(J[i+1]-J[i]))

def correction(k,q):return -aj(float(q)*jy(k))

def karna(k,q):
    # Algebraic positive root of Bhāskara III.21's repeated right triangle.
    q=float(q);b,a=jy(k),jy(90-k)
    z=(q*a+m.sqrt(a*a+(1-q*q)*b*b))/(1-q*q)
    return z

@lru_cache(maxsize=16384)
def native(t):
    sm,mm,A,P=(count_angle(t,n) for n in (REV_S,REV_M,REV_A,REV_P))
    sa,ma=delta(sm-c.APOGEE[0]),delta(mm-A)
    se,me=correction(sa,QS),correction(ma,QM)
    K,L=karna(sa,QS),karna(ma,QM)
    return dict(day=t,mean_sun=sm,mean_moon=mm,apsis=A,node=P,
                sun_anomaly=sa,moon_anomaly=ma,sun_manda=se,moon_manda=me,
                sun=circle(sm+se),moon=circle(mm+me),s=float(SR)*K/R,mo=float(MR)*L/R,
                sun_karna=K,moon_karna=L)

def root(k):
    center=float(k*H);a,b=center-1,center+1
    def f(t):
        n=native(t);return delta(n['moon']-n['sun']-180*(k%2))
    assert f(a)<0<f(b)
    for _ in range(52):
        p=(a+b)/2
        if p==a or p==b:break
        if f(p)<0:a=p
        else:b=p
    return min([a,b],key=lambda t:abs(f(t)))

def latitude(arg,mode):
    return float(I)*jy(arg)/R if mode=='linear' else aj(jy(I)*jy(arg)/R)

def inv_lat(beta,mode):
    y=R*(beta/I if mode=='linear' else jy(beta)/jy(I))
    return aj(y)

def two_anomalies(e):
    z=-jy(e)/float(QM)
    if abs(z)>R+1e-8:return []
    a=aj(z)
    return [circle(a),circle(180-a)]

def synthetic_inverse(n,mode):
    """IV.48 geometry inverse on synthetic native state, not observations.
    Signed latitude trend selects the quadrant; synthetic karṇa chooses
    manda branch. Both are independent native inputs; neither is a modern
    or independent observational anchor.
    """
    t=n['day'];u=n['moon']-n['node'];b=latitude(u,mode)
    q=inv_lat(b,mode)
    before=native(t-.01);after=native(t+.01)
    trend=latitude(after['moon']-after['node'],mode)-latitude(before['moon']-before['node'],mode)
    cand=[circle(q),circle(180-q)]
    # u advances; jyā increasing on the first/fourth quadrants.
    u0=cand[0] if trend>=0 else cand[1]
    recovered_node=circle(n['moon']-u0)
    an=two_anomalies(n['moon_manda'])
    rec=min(an,key=lambda k:abs(karna(k,QM)-n['moon_karna']))
    recovered_apsis=circle(n['mean_moon']-rec)
    return dict(beta=b,trend=trend,node_candidates=[circle(n['moon']-x) for x in cand],
                recovered_node=recovered_node,node_error=delta(recovered_node-n['node']),
                anomaly_candidates=an,recovered_apsis=recovered_apsis,
                apsis_error=delta(recovered_apsis-n['apsis']),
                manda_closure=correction(rec,QM)-n['moon_manda'])

def solar_size(n):
    """At exact central axis beta=0. I.7 diameters + IV.39 similar triangles."""
    s,mo=n['s'],n['mo']
    threshold=RS/RM
    z=(RM*s-RS*mo)/(RS-RM)
    separate=cone_geometry(s,mo,0.,0.,True)
    classification='total' if z>RE else 'annular' if z<-RE else 'both'
    assert classification==kind(separate['gaps'],True)
    return dict(distance_ratio=s/mo,diameter_ratio=threshold,
                apparent_moon_sun_ratio=(RM/mo)/(RS/s),apex_from_earth_centre=z,
                near_threshold=threshold+(RS-RM)*RE/(RM*mo),
                far_threshold=threshold-(RS-RM)*RE/(RM*mo),
                central_type=classification,apex_closure=z-separate['apex_from_target_plane'])

def native_record(k,t):
    n=native(t);solar=k%2==0
    S,M,P,D=state(t,'direct','refined')
    rec=dict(k=k,body='SE' if solar else 'LE',native_ut=ut(t),**n,
             phase_residual=delta(n['moon']-n['sun']-(0 if solar else 180)),
             replay=dict(sun_deg=delta(n['sun']-S),moon_deg=delta(n['moon']-M),
                         node_deg=delta(n['node']-P),sun_yojana=n['s']-D['sun_distance'],
                         moon_yojana=n['mo']-D['moon_distance']))
    u=delta(n['moon']-n['node'])
    offset=(u+90)%180-90
    rec['node_arc']=offset
    rec['size']=solar_size(n) if solar else None
    rec['models']={}
    for mode in MODES:
        @lru_cache(None)
        def geo(x):
            v=native(x)
            return cone_geometry(v['s'],v['mo'],delta(v['moon']-v['sun']),
                                 latitude(v['moon']-v['node'],mode),solar)
        minima={}
        for name in geo(t)['gaps']:
            v,x=minimize(lambda x:geo(x)['gaps'][name],t)
            minima[name]=dict(gap=v,ut=ut(x))
        rec['models'][mode]=dict(native_type=kind({n:q['gap'] for n,q in minima.items()},solar),
                                 closest=minima,at_phase_bands=bands(n['s'],n['mo'],solar,mode),
                                 synthetic=synthetic_inverse(n,mode))
    return rec

def merged(ss):
    out=[]
    for a,b in sorted(ss):
        if out and a<=out[-1][1]+1e-10:out[-1][1]=max(out[-1][1],b)
        else:out.append([a,b])
    return out

def wrap_range(a,b,period=360.):
    """Represent a small unwrapped interval on [-period/2,+period/2]."""
    out=[]
    for j in (-1,0,1):
        l=max(-period/2,a+j*period);h=min(period/2,b+j*period)
        if l<h:out.append([l,h])
    return out

def allowed(row,mode,typ):
    return allowed_shifts(row['models'][mode]['at_phase_bands'],typ,row['node_arc'])

def possible_types(row,mode,prior):
    return [typ for typ in sorted({b['kind'] for b in row['models'][mode]['at_phase_bands']['intervals']})
            if interval_intersection(prior,allowed(row,mode,typ))]

def clock_req(t,solar):
    n=native(t)
    return delta(n['sun']+(0 if solar else 180)-n['mean_moon']),n

def inverse_clock(row):
    """Reference phase clocks only; invert manda and both node branches.
    ±30 s envelopes use a conservative piecewise-jyā rate bound for the
    minute tabulation, not observed node/apsis or new constants.
    """
    solar=row['body']=='SE';expected=row['expected']
    t=calendar_jd(row['reference_phase'],'gregorian')-c.EPOCH_UT
    e,n=clock_req(t,solar);limit=aj(float(QM)*R)
    aa=two_anomalies(e)
    target=circle(n['sun']+(0 if solar else 180))
    offset=(delta(target-n['node'])+90)%180-90
    # Bound the entire +/-30 s interval without just sampling it.
    # Sun manda never leaves the first inverse-jyā segment (q_s R < J[1]).
    assert float(QS)*R<J[1]
    jmax=max((b-a)/float(STEP) for a,b in zip(J,J[1:]))
    solar_rate=float(F(REV_S*360,T))
    mean_relative_rate=float(F((REV_M-REV_S)*360,T))
    e_rate=mean_relative_rate+float(QS)*jmax*solar_rate/(J[1]/float(STEP))
    radius=e_rate*(30/86400)
    e_bounds=(e-radius,e+radius)
    # Unwrap only small, local intervals; no inverse root is extrapolated.
    assert max(map(abs,e_bounds))<180
    anomaly_radius=float(F((REV_M-REV_A)*360,T))*(30/86400)
    checks=[]
    for i in range(-6,7):
        x=t+i*(5/86400)
        v,p=clock_req(x,solar)
        checks.append((v,p,two_anomalies(v)))
    r=dict(required_manda=e,native_manda=n['moon_manda'],limit=limit,
           phase_error_min=(row['day']-t)*1440,reference_phase=row['reference_phase'],
           required_manda_minmax=list(e_bounds),sampled_manda_minmax=[min(z[0] for z in checks),max(z[0] for z in checks)],
           clock_rounding_bound_deg=radius,impossible_entire_rounding_interval=(e_bounds[0]>limit or e_bounds[1]<-limit),
           minimum_epicycle_circumference_deg=360*abs(jy(e))/R,
           actual_epicycle_circumference_deg=float(QM*360),
           target_node_arc=offset,candidates=[],apsis_intervals=[],mode_unions={k:[] for k in MODES})
    for i,a in enumerate(aa):
        A=circle(n['mean_moon']-a);dA=delta(A-n['apsis'])
        # Keep both roots, compare with unchanged apsis and distance.
        ae=[two_anomalies(max(-limit,min(limit,v)))[i] for v in e_bounds]
        diffs=[dA-delta(x-a) for x in ae]
        ranges=wrap_range(min(diffs)-anomaly_radius,max(diffs)+anomaly_radius)
        for _,p,v in checks:
            if len(v)==2:
                z=delta(p['mean_moon']-v[i]-p['apsis'])
                assert any(lo-1e-9<=z<=hi+1e-9 for lo,hi in ranges)
        mo=float(MR)*karna(a,QM)/R
        v=dict(anomaly=a,required_apsis=A,apsis_difference=dA,
               apsis_shift_rounded_clock_ranges=ranges,moon_distance=mo,
               manda_closure=correction(a,QM)-e,models={})
        v['size']=solar_size({'s':n['s'],'mo':mo}) if solar else None
        for mode in MODES:
            b=latitude(target-n['node'],mode)
            cone=cone_geometry(n['s'],mo,0 if solar else 180,b,solar)
            band=bands(n['s'],mo,solar,mode)
            shifts=allowed_shifts(band,expected,offset)
            v['models'][mode]=dict(frozen_node_type=kind(cone['gaps'],solar),
                                  required_node_shift=shifts,
                                  central_type=band['central_kind'])
            r['mode_unions'][mode]+=shifts
        r['apsis_intervals']+=ranges
        r['candidates'].append(v)
    r['apsis_intervals']=merged(r['apsis_intervals'])
    r['mode_unions']={k:merged(v) for k,v in r['mode_unions'].items()}
    r['real_at_all_sampled_clocks']=all(len(v)==2 for _,p,v in checks)
    r['no_real_at_any_sampled_clock']=all(not v for _,p,v in checks)
    return r

def cycles():
    syn=F(T,REV_M-REV_S);dra=F(T,REV_M-REV_P);ano=F(T,REV_M-REV_A)
    def advance(count):
        t=count*syn
        return dict(lunations=count,days=float(t),
                    anomalistic_turns=float(t/ano),anomaly_advance_deg=float((t/ano%1)*360),
                    draconic_turns=float(t/dra),node_argument_advance_deg=float((t/dra%1)*360),
                    node_argument_mod180_deg=float((t/dra%F(1,2))*360))
    return dict(synodic=float(syn),draconic=float(dra),anomalistic=float(ano),
                eclipse_year=float(F(T,REV_S-REV_P)),node_rate_deg_day=float(F(REV_P*360,T)),
                apsis_rate_deg_day=float(F(REV_A*360,T)),steps=[advance(i) for i in (1,5,6,12,223)])

def run(log):
    frozen=digest();C=cycles();log('rational_cycles',**C)
    rows=[]
    for k in range(int(START/float(H))-1,int(END/float(H))+2):
        t=root(k)
        if START<=t<END:
            r=native_record(k,t);rows.append(r);log('native_independent',**r)
    assert len(rows)==49
    # The source-only inversion recovers the original count rates, not a reset.
    recovered={}
    for mode in MODES:
        n=[r['models'][mode]['synthetic'] for r in rows]
        span=rows[-1]['day']-rows[0]['day']
        node_rate=sum(delta(y['recovered_node']-x['recovered_node']) for x,y in zip(n,n[1:]))/span
        apsis_rate=sum(delta(y['recovered_apsis']-x['recovered_apsis']) for x,y in zip(n,n[1:]))/span
        recovered[mode]=dict(node_max_error=max(abs(q['node_error']) for q in n),
                             apsis_max_error=max(abs(q['apsis_error']) for q in n),
                             node_rate=node_rate,apsis_rate=apsis_rate,
                             recovered_node_count=abs(node_rate)*T/360,
                             recovered_apsis_count=apsis_rate*T/360)
    log('source_inverse_closure',**recovered)
    ref={q['k']:q for q in read('validation/recent.json')['rows']}
    for q in rows:
        p=ref[q['k']]
        q.update(expected=p['nasa']['kind'] if p['nasa'] else 'none',
                 id=p['nasa']['id'] if p['nasa'] else ('extra-'+q['native_ut'][:10] if p['kind'] else str(q['k'])),
                 date=(p['nasa']['maximum_ut'] if p['nasa'] else q['native_ut'])[:10],
                 reference_phase=p['nasa_phase'])
        q['clock_inverse']=inverse_clock(q)
        log('reference_clock_inverse',case=q['id'],**q['clock_inverse'])
    cases=[q for q in rows if any(q['models'][mode]['native_type']!=q['expected'] for mode in MODES)]
    assert len(cases)==10
    # Chronological intersection propagates full sets, never picks a value.
    # Held-out labels enter only to score the resulting allowed types.
    profiles={}
    for mode in MODES:
        all_set=[[-90.,90.]];ten_set=[[-90.,90.]];train=[[-90.,90.]]
        trajectory=[]
        for row in rows:
            shifts=allowed(row,mode,row['expected'])
            all_set=interval_intersection(all_set,shifts)
            if row in cases:ten_set=interval_intersection(ten_set,shifts)
            if row['reference_phase'].startswith('2025'):train=interval_intersection(train,shifts)
            trajectory.append(dict(k=row['k'],case=row['id'],required=shifts,all_so_far=all_set,ten_so_far=ten_set))
            log('chronological_interval_step',mode=mode,**trajectory[-1])
        held=[];loo=[]
        for r in rows:
            if r['reference_phase'].startswith('2026'):
                types=possible_types(r,mode,train)
                held.append(dict(case=r['id'],k=r['k'],expected=r['expected'],possible_types=types,
                                 outcome='forced' if types==[r['expected']] else 'possible' if r['expected'] in types else 'excluded'))
            if r in cases:
                q=[[-90.,90.]]
                for x in rows:
                    if x['k']!=r['k']:q=interval_intersection(q,allowed(x,mode,x['expected']))
                types=possible_types(r,mode,q)
                loo.append(dict(case=r['id'],expected=r['expected'],possible_types=types,prior=q,
                                outcome='forced' if types==[r['expected']] else 'possible' if r['expected'] in types else 'excluded'))
        # Independently infer the allowed apsis shifts at reference phase clocks.
        # For each feasible case take the union of both branch-specific node sets.
        apsis=[[-180.,180.]];node=[[-90.,90.]]
        feasible=[r for r in cases if r['clock_inverse']['candidates']]
        for r in feasible:
            z=r['clock_inverse']
            apsis=interval_intersection(apsis,z['apsis_intervals'])
            node=interval_intersection(node,z['mode_unions'][mode])
            log('reference_constraint_step',mode=mode,case=r['id'],apsis_remaining=apsis,node_remaining=node,
                apsis_candidates=z['apsis_intervals'],node_candidates=z['mode_unions'][mode])
        profiles[mode]=dict(ten_set=ten_set,all_set=all_set,train_2025=train,held_2026=held,
                            held_count=dict(Counter(r['outcome'] for r in held)),leave_one_out=loo,
                            loo_count=dict(Counter(r['outcome'] for r in loo)),
                            trajectory=trajectory,feasible_reference_cases=len(feasible),
                            shared_apsis_shift=apsis,shared_node_shift_at_reference=node,
                            feasible_types_with_free_node=sum(bool(r['clock_inverse']['mode_unions'][mode]) for r in feasible),
                            native_match=sum(r['models'][mode]['native_type']==r['expected'] for r in rows))
    # Pattern of actual catalogued solar events and interval lengths; no
    # catalogue eclipse type or clock used to calculate native central type.
    solar=[]
    for r in [x for x in cases if x['body']=='SE']:
        z=dict(id=r['id'],k=r['k'],date=r['date'],expected=r['expected'],native=r['models']['inverse']['native_type'],
               moon_anomaly=r['moon_anomaly'],**r['size'])
        solar.append(z)
    cat_solar=[r for r in solar if r['expected']!='none']
    sequences=[dict(from_id=a['id'],to_id=b['id'],
                    lunations=(b['k']-a['k'])//2,
                    native_anomaly_change_deg=(b['moon_anomaly']-a['moon_anomaly'])%360)
               for a,b in zip(cat_solar,cat_solar[1:])]
    # Quantify how unlike a common epoch displacement the inverse node band is.
    equivalent={mode:[v/C['node_rate_deg_day'] for v in profiles[mode]['all_set'][0]]
                for mode in MODES if profiles[mode]['all_set']}
    q=dict(profile='ABH_ROOT frozen / independent source reduction and conditional constraints',
           freeze=frozen,phase_count=len(rows),case_count=len(cases),no_observer=True,
           cycles=C,source_inverse=recovered,
           max_replay={k:max(abs(r['replay'][k]) for r in rows) for k in rows[0]['replay']},
           max_phase_residual=max(abs(r['phase_residual']) for r in rows),
           solar_pattern=solar,solar_sequence=sequences,profiles=profiles,
           equivalent_node_clock_displacement_days=equivalent,
           impossible_reference_cases=[r['id'] for r in cases if not r['clock_inverse']['candidates']],
           impossible_all_reference_phases=sum(not r['clock_inverse']['candidates'] for r in rows),
           references_sampled_no_real=sum(r['clock_inverse']['no_real_at_any_sampled_clock'] for r in rows),
           impossible_entire_rounding_interval=sum(r['clock_inverse']['impossible_entire_rounding_interval'] for r in rows),
           cases=cases,rows=[dict(k=r['k'],date=r['date'],reference_phase=r['reference_phase'],expected=r['expected'],
                                native_ut=r['native_ut'],size=r['size'],node_arc=r['node_arc'],
                                types={mode:r['models'][mode]['native_type'] for mode in MODES},
                                clock_inverse=r['clock_inverse']) for r in rows])
    assert digest()==frozen
    log('pattern_summary',**{k:v for k,v in q.items() if k not in ('cases','rows','profiles')},
        profiles={k:{s:v[s] for s in ('native_match','ten_set','all_set','train_2025','held_count','loo_count','shared_apsis_shift','shared_node_shift_at_reference','feasible_types_with_free_node')} for k,v in profiles.items()})
    return q

if __name__=='__main__':
    with investigation('solar_pattern_joint_inverse',profile='ABH_ROOT frozen',
        verses=['1.3','1.4','1.5','1.6','1.7','1.8','1.10','1.12','2.10','3.21','4.3','4.34','4.37','4.38','4.39','4.40','4.41','4.42','4.48'],
        units='Kali days UT, degrees, yojanas; no observer',
        expected='native source-only replay first; reference-conditioned intervals and held-out control second; no shifts applied') as log:
        print(json.dumps(run(log),indent=2,allow_nan=False))
