"""Geocentric Sun–Moon–pāta intersection and inverse constraints.

IV.37–44 supplies the obscuration and similar-triangle shadow/chord rules;
IV.48 supplies the inverse jyā. The solar cone is a labelled geometric
extension of IV.39–40, not a claim of another transmitted solar formula.
No terrestrial coordinates, observer vectors, angles of visibility or
reference data enter the native search. No astronomical constants are fitted.
"""
from collections import Counter
from functools import lru_cache
import json
import math as m
from pathlib import Path
import canon as c
from aryabhatiya import Engine, arc, calendar_jd, circle, delta, jya, track
import gola as g
from kali_transit import START, END, HALF, phase
from pata_audit import minimize, exact_node, linear_beta
from combined_audit import digest, karna_trace, state
from recent_eclipses import ut
from diagnostics import investigation

ROOT=Path(__file__).parent
E=Engine()
RE,RS,RM=c.EARTH_D/2,c.SUN_D/2,c.MOON_D/2
I=c.INCL[1]
BODIES=('direct','refined')
MODES=('inverse','linear')

def read(p): return json.loads((ROOT/p).read_text())

def distance_line(x,h,x0,h0,dx,dh,limit=None):
    """Distance to segment/ray in the axial meridian; parameter is in yojanas."""
    a=((x-x0)*dx+(h-h0)*dh)/(dx*dx+dh*dh)
    a=max(0.,a)
    if limit is not None:a=min(limit,a)
    return m.hypot(x-x0-a*dx,h-h0-a*dh)

def cone_distance(x,h,r,k,kind):
    """Point-to-solid-cone distance in 2D axial section (h>=0).
    IV.39–40-style straight cone with centre-plane source/occulter radii.
    k positive; finite umbra and unbounded antumbra/penumbra.
    """
    L=r/k
    if kind=='umbra':
        w=r-k*x
        if 0<=x<=L and h<=w:return 0.
        return min(distance_line(x,h,0,r,1,-k,L),
                   m.hypot(x,max(0.,h-r)))
    if kind=='antumbra':
        if x>=L and h<=k*(x-L):return 0.
        return distance_line(x,h,L,0,1,k)
    if kind=='penumbra':
        if x>=0 and h<=r+k*x:return 0.
        return min(distance_line(x,h,0,r,1,k),m.hypot(x,max(0.,h-r)))
    raise ValueError(kind)

def beta_from_arg(arg,mode):
    if mode=='linear':return linear_beta(arg)
    return arc(jya(I)*jya(arg)/c.R)

def arg_from_beta(beta,mode):
    """IV.48 direct proportion; corresponding inverse for baseline jyā rule."""
    b=abs(beta)
    v=c.R*(b/I if mode=='linear' else jya(b)/jya(I))
    return arc(min(c.R,v))

def cone_geometry(s,mo,elong,beta,solar):
    """Source triangle + Euclidean spatial intersection. All lengths yojanas.
    Exact trig here ONLY converts already-computed native angular coordinates
    to a Euclidean projection, not to derive planetary positions.
    """
    be,el=map(m.radians,(beta,elong))
    xm=mo*m.cos(be)*m.cos(el)
    h0=mo*m.hypot(m.cos(be)*m.sin(el),m.sin(be))
    if solar:
        d=m.hypot(s-xm,h0)
        x=(s*xm-mo*mo)/d
        h=s*h0/d
        k=(RS-RM)/d; kp=(RS+RM)/d
        L=RM/k
        gaps={name:cone_distance(x,h,RM,kp if name=='penumbra' else k,name)-RE
              for name in ('penumbra','umbra','antumbra')}
        return dict(axis_x=x,axis_offset=h,apex=L,apex_from_target_plane=L-x,
                    signed_umbra_radius=RM-k*x,penumbral_radius=RM+kp*x,
                    central_axis_gap=h-RE,sun_moon_distance=d,gaps=gaps,
                    target_radius=RE,occulter_radius=RM,cone_slope=k)
    # Sun -> Earth umbra; Moon is the target sphere, not an Earth observer.
    x=-xm;h=h0;k=(RS-RE)/s;L=RE/k
    w=RE-k*x
    outer=cone_distance(x,h,RE,k,'umbra')-RM
    # Full containment: perpendicular margin to sloping side and base.
    # Negative margin for a target centre outside the solid cone.
    inside_margin=min(x,(w-h)/m.sqrt(1+k*k))
    inner=RM-inside_margin
    return dict(axis_x=x,axis_offset=h,apex=L,apex_from_target_plane=L-x,
                signed_umbra_radius=w,central_axis_gap=h-RM,
                gaps=dict(outer=outer,inner=inner),target_radius=RM,
                occulter_radius=RE,cone_slope=k)

def kind(gaps,solar):
    if solar:
        if gaps['penumbra']>0:return 'none'
        u=gaps['umbra']<=0;a=gaps['antumbra']<=0
        return 'both' if u and a else 'total' if u else 'annular' if a else 'partial'
    return 'none' if gaps['outer']>0 else 'total' if gaps['inner']<=0 else 'partial'

@lru_cache(maxsize=8192)
def native(t):
    S,M,N,d=state(t,*BODIES)
    return S,M,N,d['sun_distance'],d['moon_distance']

def at(t,solar,mode):
    S,M,N,s,mo=native(t)
    elong=delta(M-S);u=delta(M-N);B=beta_from_arg(u,mode)
    q=cone_geometry(s,mo,elong,B,solar)
    separation=m.hypot(60*delta(M-S-(0 if solar else 180)),60*B)
    # Original IV.39–44 straight angular chord (no parallax, no surface observer).
    a=c.R*RS/s if solar else c.R*RM/mo
    b=c.R*RM/mo if solar else c.R*(RE-(RS-RE)*mo/s)/mo
    if solar and b<a:central='annular'
    else:central='total'
    disc_kind='none' if separation>a+b else central if separation<=abs(a-b) else 'partial'
    return dict(day=t,sun=S,moon=M,node=N,elongation=elong,arg=u,beta=B,
                sun_distance=s,moon_distance=mo,distance_ratio=s/mo,
                centre_angular_gap=separation-a-b,centre_angular_inner=separation-abs(a-b),
                centre_disc_kind=disc_kind,cone_kind=kind(q['gaps'],solar),**q)

def minimum_intersections(t,solar,mode):
    @lru_cache(None)
    def q(x):return at(x,solar,mode)
    results={}
    for name in q(t)['gaps']:
        v,x=minimize(lambda x:q(x)['gaps'][name],t)
        results[name]=dict(gap=v,day=x,ut=ut(x),axis_offset=q(x)['axis_offset'],
                           latitude=q(x)['beta'],arg=q(x)['arg'])
    value={n:v['gap'] for n,v in results.items()}
    return dict(kind=kind(value,solar),minima=results)

def crossing(t,body,branch,opposition):
    # Track the SAME ascending/descending node; search in the direction
    # dictated by the sign of the relative angle (both relative rates >0).
    def q(x):
        S,M,N,*_=native(x)
        return delta((M if body=='Moon' else S+opposition)-N-branch)
    v=q(t);span=9 if body=='Moon' else 100
    a,b=(t-span,t) if v>=0 else (t,t+span)
    x=g.root(q,a,b)
    S,M,N,*_=native(x)
    return dict(day=x,ut=ut(x),hours_from_phase=(x-t)*24,
                residual_deg=q(x),syzygy_residual_deg=delta(M-S-opposition),
                moon_minus_node=delta(M-N),alignment_minus_node=delta(S+opposition-N))

def nodal(t,solar):
    S,M,N,*_=native(t);op=0 if solar else 180
    u=delta(M-N);branch=0 if abs(u)<=90 else 180
    a=delta(M-N-branch);s=delta(S+op-N-branch)
    n0,retro=exact_node(t)
    return dict(branch='ascending' if branch==0 else 'descending',
                branch_deg=branch,offset=a,alignment_offset=s,
                node_exact_error=delta(N-n0),phase_residual_deg=delta(M-S-op),
                lunar_crossing=crossing(t,'Moon',branch,op),
                solar_axis_crossing=crossing(t,'Sun',branch,op))

def bands(s,mo,solar,mode):
    """Inverse intervals at exact longitude alignment with native distances.
    Find all roots of individual cone gaps on [0,I], then classify each open
    band. Values at endpoints are limiting tangencies, not strict interiors.
    """
    el=0 if solar else 180
    def gaps(b):return cone_geometry(s,mo,el,b,solar)['gaps']
    grid=[I*i/128 for i in range(129)]
    samples=[gaps(x) for x in grid]
    roots=[]
    for name in samples[0]:
        for a,b,ga,gb in zip(grid,grid[1:],samples,samples[1:]):
            v,w=ga[name],gb[name]
            if v==0:roots.append((a,name))
            if v*w<0:
                x=g.root(lambda z:gaps(z)[name],a,b)
                roots.append((x,name))
        if samples[-1][name]==0:roots.append((I,name))
    bp=sorted(set([0.,I]+[x for x,_ in roots]))
    out=[]
    for a,b in zip(bp,bp[1:]):
        if b-a<1e-8:continue
        status=kind(gaps((a+b)/2),solar)
        interval=dict(kind=status,beta_min_arcmin=a*60,beta_max_arcmin=b*60,
                      arg_min_deg=arg_from_beta(a,mode),arg_max_deg=arg_from_beta(b,mode))
        if out and out[-1]['kind']==status:
            out[-1].update(beta_max_arcmin=b*60,arg_max_deg=interval['arg_max_deg'])
        else:out.append(interval)
    # A nonzero-width interval is required; tangent at boundary is not an event.
    return dict(intervals=out,roots=[dict(beta_arcmin=x*60,boundary=n,gap=gaps(x)[n]) for x,n in roots],
                central_kind=kind(gaps(0),solar),max_latitude_kind=kind(gaps(I),solar))

def allowed_shifts(band,expected,offset):
    """All signed node displacements modulo 180°, for this frozen syzygy.
    An offset is a diagnostic unknown, not an input to the native model.
    Include both sides of both nodes; do not select a best offset.
    """
    out=[]
    for r in band['intervals']:
        if r['kind']!=expected:continue
        lo,hi=r['arg_min_deg'],r['arg_max_deg']
        for a,b in ((lo,hi),(-hi,-lo)):
            for k in (-1,0,1):
                L=max(-90.,offset-b+180*k);H=min(90.,offset-a+180*k)
                if L<H:out.append([L,H])
    merged=[]
    for a,b in sorted(out):
        if merged and a<=merged[-1][1]+1e-9:merged[-1][1]=max(merged[-1][1],b)
        else:merged.append([a,b])
    return merged

def interval_intersection(a,b):
    return [[max(x[0],y[0]),min(x[1],y[1])] for x in a for y in b
            if max(x[0],y[0])<min(x[1],y[1])]

def needed(band,expected,offset):
    a=abs(offset)
    possible=[r for r in band['intervals'] if r['kind']==expected]
    if not possible:return dict(feasible=False,reason='No such type at these distances for any nodal arc')
    candidates=[]
    for r in possible:
        lo,hi=r['arg_min_deg'],r['arg_max_deg']
        target=min(hi,max(lo,a))
        # Smallest signed displacement in the same half of the nodal cycle.
        shift=(a-target)*(1 if offset>=0 else -1)
        candidates.append(dict(feasible=True,abs_arc_limit_deg=target,
                      change_abs_arc_deg=target-a,limiting_node_shift_deg=shift,
                      same_branch_offset_deg=offset,interval=r))
    return min(candidates,key=lambda v:abs(v['change_abs_arc_deg']))|dict(allowed_shifts_deg=allowed_shifts(band,expected,offset))

def phase_inverse(t,solar,expected,mode):
    """Constraint solve at independent reference clock, not a new predictor.
    Force true Moon longitude = Sun (+180) and invert the native manda equation.
    Both possible anomalies are retained; no new apsis/offset is propagated.
    """
    S,M,N,s,mo=native(t);target=circle(S+(0 if solar else 180))
    mean=track('Moon',t);apsis=track('MoonApsis',t)
    q=c.MANDA[1][0]/360
    req=delta(target-mean);actual=delta(M-mean)
    z=-jya(req)/q
    branch=0 if abs(delta(target-N))<=90 else 180
    offset=delta(target-N-branch)
    B=beta_from_arg(target-N,mode)
    def result_for_distance(md):
        geo=cone_geometry(s,md,0 if solar else 180,B,solar)
        band=bands(s,md,solar,mode)
        return dict(moon_distance=md,kind=kind(geo['gaps'],solar),gaps=geo['gaps'],
                    required=needed(band,expected,offset))
    result=dict(day=t,ut=ut(t),native_phase_residual_deg=delta(M-target),
                actual_manda_deg=actual,required_manda_deg=req,required_minus_actual_deg=delta(req-actual),
                manda_limit_deg=arc(c.R*q),node=N,target_longitude=target,
                native_node_offset_deg=offset,forced_beta_arcmin=B*60,
                native_distance_constraint=result_for_distance(mo),candidates=[])
    if abs(req)>arc(c.R*q)+1e-10 or abs(z)>c.R+1e-8:
        result['reason']='Required manda exceeds the frozen epicycle maximum';return result
    a=arc(max(-c.R,min(c.R,z)))
    # J(k) same on k and 180-k, restore both possibilities.
    for k in (a,circle(180-a)):
        u=circle(mean-k)
        K=g.karna(k,c.MANDA[1])
        native_K=karna_trace('Moon',t)['refined']
        md=mo*K/native_K
        closure=delta(mean-arc(q*jya(k))-target)
        result['candidates'].append(dict(anomaly_deg=circle(k),required_apsis_deg=u,
                        frozen_apsis_deg=apsis,apsis_difference_deg=delta(u-apsis),karna=K,
                        closure_deg=closure,**result_for_distance(md)))
    return result

def run(log):
    frozen=digest()
    records=[]
    # No catalogue data in this stage, including native phase selection.
    for k in range(int(START/HALF)-1,int(END/HALF)+2):
        t=phase(E,k)
        if not START<=t<END:continue
        solar=k%2==0
        nd=nodal(t,solar)
        rec=dict(k=k,body='SE' if solar else 'LE',day=t,phase_ut=ut(t),nodes=nd,models={})
        for mode in MODES:
            q=at(t,solar,mode)
            b=bands(q['sun_distance'],q['moon_distance'],solar,mode)
            rec['models'][mode]=dict(at_phase=q,refined=minimum_intersections(t,solar,mode),bands=b)
        records.append(rec)
        log('native_intersection',**rec)
    assert len(records)==49
    # Catalogue association only AFTER native computations.
    ref=read('validation/recent.json');previous={r['k']:r for r in ref['rows']}
    dr=read('validation/drift.json');reference_by_date={r['model_phase']:r for r in dr['cases']}
    counts={mode:Counter() for mode in MODES};cases=[];rows=[]
    common={mode:{'ten_cases':[[-90.,90.]],'all_phases':[[-90.,90.]]} for mode in MODES}
    for rec in records:
        r=previous[rec['k']];expected=r['nasa']['kind'] if r['nasa'] else 'none'
        native_kind=r['kind'] or 'none'
        for mode,v in rec['models'].items():
            typ=v['refined']['kind']
            counts[mode]['match' if typ==expected else 'miss' if typ=='none' else 'extra' if expected=='none' else 'type']+=1
        row=dict(k=rec['k'],body=rec['body'],phase_ut=rec['phase_ut'],expected=expected,
                 native_prior=native_kind,
                 types={mode:v['refined']['kind'] for mode,v in rec['models'].items()},
                 central_discs={mode:v['at_phase']['centre_disc_kind'] for mode,v in rec['models'].items()},
                 lunar_node_hours=rec['nodes']['lunar_crossing']['hours_from_phase'],
                 solar_axis_node_days=rec['nodes']['solar_axis_crossing']['hours_from_phase']/24)
        rows.append(row)
        for mode in MODES:
            shifts=allowed_shifts(rec['models'][mode]['bands'],expected,rec['nodes']['offset'])
            common[mode]['all_phases']=interval_intersection(common[mode]['all_phases'],shifts)
            if r['status']!='neither' or any(v!=expected for v in row['types'].values()):
                common[mode]['ten_cases']=interval_intersection(common[mode]['ten_cases'],shifts)
            log('inverse_shift_constraint',k=rec['k'],mode=mode,expected=expected,
                allowed_deg=shifts,intersection_so_far=common[mode]['all_phases'])
        if r['status']=='neither' and all(v==expected for v in row['types'].values()):continue
        d=reference_by_date.get(rec['phase_ut'])
        t_ref=calendar_jd(r['nasa_phase'],'gregorian')-c.EPOCH_UT
        record=dict(**rec,id=r['nasa']['id'] if r['nasa'] else 'extra-'+r['phase_ut'][:10],
                    date=(r['nasa']['maximum_ut'] if r['nasa'] else r['phase_ut'])[:10],
                    expected=expected,native_prior=native_kind,reference_phase=r['nasa_phase'],
                    phase_error_minutes=(rec['day']-t_ref)*1440,
                    reverse={mode:needed(rec['models'][mode]['bands'],expected,rec['nodes']['offset']) for mode in MODES},
                    reference_clock_inverse={mode:phase_inverse(t_ref,rec['body']=='SE',expected,mode) for mode in MODES})
        if d:
            q=d['same_clock']['ref'];native_q=d['same_clock']['arya']
            record['reference_geometry']=dict(relative_reference_node=delta(q['node']-q['sun']),
                relative_native_node=delta(native_q['node']-native_q['sun']),
                relative_node_error=d['same_clock']['errors']['node_sun'],
                reference_signed_beta_arcmin=q['moon_beta']*60,
                reference_elongation_deg=delta(q['moon']-q['sun']),
                reference_distance_ratio=q['sun_dist']/q['moon_dist'])
        cases.append(record)
        log('reverse_case',**record)
    # Fixed-count node initialization and quadrants independently close.
    closure=max(abs(r['nodes']['node_exact_error']) for r in records)
    root_closure=max(max(abs(r['nodes'][name]['residual_deg']) for name in ('lunar_crossing','solar_axis_crossing')) for r in records)
    assert frozen==digest()
    summary=dict(profile='ABH_ROOT frozen; inverse constraints only',models=list(MODES),
        phase_count=len(records),case_count=len(cases),freeze=frozen,counts={k:{s:v[s] for s in ('match','miss','extra','type')} for k,v in counts.items()},
        no_observer=True,common_shift_constraints=common,independent_node_closure_deg=closure,node_crossing_closure_deg=root_closure,
        cases=cases,rows=rows,
        full_circle_inverse_check_deg=max(abs(arg_from_beta(beta_from_arg(i/10,mode),mode)-i/10)
            for mode in MODES for i in range(901)))
    log('intersection_summary',**{k:v for k,v in summary.items() if k not in ('cases','rows')})
    return summary

if __name__=='__main__':
    with investigation('reverse_intersection',profile='ABH_ROOT frozen',
      verses=['1.3','1.4','1.5','1.6','1.7','1.8','1.10','1.12','2.10','3.21','3.25','4.2','4.3','4.37','4.38','4.39','4.40','4.41','4.42','4.43','4.44','4.48'],
      units='Kali days UT, degree, arcminute, yojana; no terrestrial locations',
      expected='independent native intersections then catalogue contrast; reverse limiting bands and two manda branches, no fitting') as log:
        print(json.dumps(run(log),indent=2,allow_nan=False))
