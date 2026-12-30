"""Reverse the frozen eclipse contact geometry, no parameter replacement.

All native inverses are made without reference labels. Exact algebraic
feasibility constraints are diagnostics, never an alternative predictor.
"""
import json
import hashlib
import math
import sys
from itertools import combinations
from functools import lru_cache
from diagnostics import investigation
import canon as c
from eclipse_pipeline_audit import signed_cone, literal_state, independent_root, edge_result, cls
from evection_audit import second
from kali_state_audit import ROOT, source_counts
from lunar_manuscript_audit import WitnessClock
from lunar_seasonal_audit import context, AYANAS
from season_clock_audit import SEASONS
from lunar_season_migration_audit import frozen as migration_frozen
from kaksa_karna_audit import frozen as old_frozen, source as kaksa_source
from lunar_boundary_audit import source as boundary_source
from tithi_clock_audit import fingerprint

EDGES=('penumbra','outer','inner')
RE,RM,RS=c.EARTH_D/2,c.MOON_D/2,c.SUN_D/2
CONTACTS={'none':(), 'penumbral':('penumbra',), 'partial':('penumbra','outer'), 'total':EDGES}

def frozen():
    h=old_frozen()
    for path in ('kaksa_karna_audit.py','lunar_boundary_audit.py'):
        h[path]=hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
    return h

def inverse(g,edge):
    """At the original native minimum, invert the SAME tangent normal.
    With angular position and M fixed, vary S in a hypothetical diagnostic.
    With all angular positions and S fixed, a uniform M multiplier gives
    G' = lambda (G+C)-C at every instant, so preserves the moving minimum.
    """
    S,M=g['S'],g['M'];x,h=g['x'],g['axis']
    assert x>0 and abs(math.hypot(x,h)-M)<1e-7
    theta=math.atan2(h,x)
    pen=edge=='penumbra';sign=-1 if pen else 1
    C=RE-RM if edge=='inner' else RE+RM
    Q=RS+RE if pen else RS-RE
    alpha=math.asin(Q/S)
    gap=M*math.sin(theta+sign*alpha)-C
    assert abs(gap-g[edge])<1e-7
    contact=math.asin(C/M)
    # Angular contact target: theta +/- alpha = asin(C/M).
    crit_alpha=sign*(contact-theta)
    Scrit=Q/math.sin(crit_alpha) if 0<crit_alpha<math.pi/2 else None
    if Scrit is not None:
        q=Q/Scrit
        assert abs(h*math.sqrt(1-q*q)+sign*q*x-C)<1e-7
    # Exact M-only condition, even after re-minimization. If G+C<=0,
    # a positive multiplier cannot remove that overlap.
    den=gap+C
    mcrit=C/den if den>0 else None
    return dict(gap=gap,theta_deg=math.degrees(theta),alpha_deg=math.degrees(alpha),
      contact_theta_deg=math.degrees(contact-sign*alpha),
      theta_deficit_arcmin=60*math.degrees(contact-sign*alpha-theta),
      solar_tangent_distance=Scrit,solar_scale=Scrit/S if Scrit else None,
      moon_scale=mcrit,moon_tangent_distance=M*mcrit if mcrit else None,
      S=S,M=M,C=C,shadow_taper=sign*Q*x/S,normal_height=h*math.sqrt(1-(Q/S)**2),
      max_gap_if_sun_infinite=h-C,moon_coefficient=den,
      normal_offset=-gap)

def point(n,g,d):
    return dict(day=d,**context(n),beta=g['beta'],S=g['S'],M=g['M'],
      shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*g['M']/g['S'],
      gaps={e:g[e] for e in EDGES})

def native(previous,log):
    h=previous['predictions_sha256'];p={k:v for k,v in previous.items() if k!='predictions_sha256'}
    assert fingerprint(p)==h and migration_frozen()==p['frozen_sha256']
    before=frozen();w=kaksa_source()['passages'];_,bw=boundary_source()
    log('source_witnesses',kaksa=w,contact=bw,
        note='Original IV.39–42 umbra; penumbra existing geometric extension; no extra rule.')
    cl=WitnessClock(source_counts(),'baseline');rows=[]
    for r in p['rows']:
        t=r['day'];n=cl.state(t,'direct');amp=second(n)['amplitude_yojana']
        @lru_cache(None)
        def state(d):return cl.state(d,'direct')
        @lru_cache(None)
        def g(d):return signed_cone(state(d),amp)
        @lru_cache(None)
        def lit(d):return literal_state(state(d),amp)
        edges={}
        for e in EDGES:
            tmin=r['edges'][e]['day'];a=g(tmin)
            assert abs(a[e]-r['gaps'][e])<1e-7
            inv=inverse(a,e)
            ed=dict(inv,day=tmin)
            pts={'minimum':point(state(tmin),a,tmin)}
            if a[e]<0:
                left,right=(independent_root(lambda d:g(d)[e],lo,hi) for lo,hi in ((t-.35,tmin),(tmin,t+.35)))
                ed.update(duration_min=(right-left)*1440)
                pts.update(ingress=point(state(left),g(left),left),egress=point(state(right),g(right),right))
            edges[e]=ed
            log('native_edge_inverse',k=r['k'],edge=e,**ed,contexts=pts)
        # Independent source angular chord on the same kinematics, including
        # all non-eclipses. Its angular gap is not a penumbral classifier.
        literal={e:edge_result(lambda d:lit(d)[e],t) for e in ('outer','inner')}
        for e,v in literal.items():
            q=lit(v['day']);z=g(v['day']);C=RE-RM if e=='inner' else RE+RM
            sep=math.hypot(q['relative_arcmin'],q['latitude_arcmin'])
            # IV.39–40 + conversion yields G_arc = sep - R*C/M + R*(RS-RE)/S.
            assert abs(v['gap']-(sep-c.R*C/q['M']+c.R*(RS-RE)/q['S']))<1e-10
            denom=c.R*C/q['M']-sep
            s0=c.R*(RS-RE)/denom if denom>0 else None
            v.update(separation_arcmin=sep,beta_arcmin=q['latitude_arcmin'],shadow_radius_arcmin=q['umbra_radius'],
              moon_radius_arcmin=q['moon_radius'],S=q['S'],M=q['M'],
              solar_tangent_distance=s0,solar_scale=s0/q['S'] if s0 else None)
            pts={k:point(state(v[k]),g(v[k]),v[k]) for k in ('day','first','last') if k in v}
            log('native_literal_contact',k=r['k'],edge=e,**v,contexts=pts)
        row=dict(k=r['k'],date=r['date'],day=t,rtu=r['rtu'],ayana=r['ayana'],kind=r['kind'],
                 edges=edges,literal=literal,literal_kind=cls(literal,False))
        log('native_phase',**row,context=point(n,g(t),t))
        rows.append(row)
    assert frozen()==before
    return dict(rows=rows,source=w,contact_witnesses=bw,prior_native_sha256=h,frozen_sha256=before,
                constants_changed=False,baseline_changed=False,reference_before_prediction=False)

def witness(r,e,value):
    return dict(date=r['date'],k=r['k'],expected=r['expected'],kind=r['kind'],
                rtu=r['rtu'],ayana=r['ayana'],edge=e,value=value)

def interval(rows,edge,mode):
    """All requirements at once. Absent is strict lower bound; present
    inclusive upper. M-scaling is exact over the moving profile, as is
    adding a constant normal clearance (not a physical source proposal)."""
    lower=[];upper=[];impossible=[]
    for r in rows:
        g=r['edges'][edge];present=edge in CONTACTS[r['expected']]
        value=g['moon_scale'] if mode=='moon' else g['normal_offset']
        if value is None:
            if not present:impossible.append(witness(r,edge,None))
            continue
        (upper if present else lower).append(witness(r,edge,value))
    lo=max(lower,key=lambda x:x['value']) if lower else None
    hi=min(upper,key=lambda x:x['value']) if upper else None
    feasible=not impossible and (hi is None or lo is None or lo['value']<hi['value'])
    return dict(lower=lo,upper=hi,feasible=feasible,impossible=impossible)

def combine(intervals):
    los=[x['lower'] for x in intervals if x['lower']]
    his=[x['upper'] for x in intervals if x['upper']]
    impossible=[i for x in intervals for i in x['impossible']]
    lo=max(los,key=lambda x:x['value']) if los else None
    hi=min(his,key=lambda x:x['value']) if his else None
    return dict(lower=lo,upper=hi,feasible=not impossible and (not lo or not hi or lo['value']<hi['value']),
                impossible=impossible)

def reference_partition(cases):
    """Compare geometric clearance at independent native/reference centers.
    Each reference component is an attribution, not a proposed substitution.
    Non-events do not have a catalogue gamma and are never imputed."""
    from lunar_axis_budget_compare import REF_K
    a=next(r for r in cases if r['id']=='LE09702')['reference_budget']
    u=a['u'];gamma=abs(a['gamma_native']);rho=u['native_radius']
    native=(gamma-rho-RM/RE)*RE
    reference=(abs(a['gamma_ref'])-u['ref_radius']-REF_K)*RE
    changes=dict(axis=(abs(a['gamma_ref'])-gamma)*RE,
                 shadow=(rho-u['ref_radius'])*RE,disc=(RM/RE-REF_K)*RE)
    assert abs(native+sum(changes.values())-reference)<1e-10
    combos=[]
    for n in range(1,4):
        for terms in combinations(changes,n):
            shift=sum(changes[k] for k in terms)
            combos.append(dict(terms=list(terms),increase_yojana=shift,remaining_gap_yojana=native+shift,
                               clears=native+shift>0))
    return dict(id=a['id'],native_gap_yojana=native,reference_gap_yojana=reference,
                native_gamma=gamma,reference_gamma=abs(a['gamma_ref']),
                native_umbral_radius=rho,reference_effective_radius=u['ref_radius'],
                native_moon_radius=RM/RE,reference_moon_radius=REF_K,
                contributions_yojana=changes,combinations=combos,
                interpretation='Different independently computed instants; normalized reference radii are descriptive, not source constants or observations.')

def compare(p,log):
    old=json.loads((ROOT/'validation/lunar_season_migration.json').read_text())
    assert old['predictions_sha256']==p['prior_native_sha256']
    by={r['k']:r for r in old['rows']}
    rec=json.loads((ROOT/'validation/lunar_seasonal.json').read_text())
    windows={str(j):{r['k'] for r in rec['rows'] if r['cycle']==j} for j in (-1,0,1)}
    # Reference gamma budget is a separately frozen reference-only computation.
    budget={r['k']:r for r in json.loads((ROOT/'validation/lunar_axis_budget.json').read_text())['rows']}
    rows=[]
    for r in p['rows']:
        v=by[r['k']];assert v['kind']==r['kind']
        z=dict(r,expected=v['expected'],id=v['reference_id'])
        rows.append(z);log('reference_compare',k=r['k'],expected=z['expected'],native=z['kind'],literal_kind=z['literal_kind'])
    def stats(rs):
        m={e:interval(rs,e,'moon') for e in EDGES};o={e:interval(rs,e,'offset') for e in EDGES}
        return dict(phases=len(rs),extended_matches=sum(r['kind']==r['expected'] for r in rs),
          literal_umbral_matches=sum(r['literal_kind']==('none' if r['expected']=='penumbral' else r['expected']) for r in rs),
          baseline_umbral_matches=sum(('none' if r['kind']=='penumbral' else r['kind'])==('none' if r['expected']=='penumbral' else r['expected']) for r in rs),
          moon_intervals=m,common_moon_interval=combine(list(m.values())),normal_offset_intervals=o)
    groups={k:stats(rs) for k,rs in [('century',rows),('2001–2026',[r for r in rows if r['date']<'2027'])]+
      [(k,[r for r in rows if r['rtu']==k or r['ayana']==k]) for k in (*SEASONS,*AYANAS)]+
      [(k,[r for r in rows if r['k'] in ks]) for k,ks in windows.items()]}
    cases=[]
    for r in rows:
        if r['k'] not in windows['0'] or r['kind']==r['expected']:continue
        e='penumbra' if r['expected']=='none' else 'outer'
        q=dict(k=r['k'],date=r['date'],rtu=r['rtu'],ayana=r['ayana'],id=r['id'],expected=r['expected'],
               native=r['kind'],literal_kind=r['literal_kind'],edge=e,inverse=r['edges'][e],
               literal_outer=r['literal']['outer'],reference_budget=budget.get(r['k']))
        cases.append(q)
    # For absence, the original minimum must clear (necessary). Each of
    # three P cases needs S/S0>1; the May U case needs S/S0<1.
    assert len(cases)==4
    ps=[r for r in cases if r['edge']=='penumbra'];us=[r for r in cases if r['edge']=='outer']
    assert all(r['inverse']['solar_scale']>1 for r in ps) and all(r['inverse']['solar_scale']<1 for r in us)
    solar_conflict=dict(lower=max(r['inverse']['solar_scale'] for r in ps),
                        upper=min(r['inverse']['solar_scale'] for r in us),feasible=False,
                        scope='Necessary at original minima with other angular and distance states held fixed')
    # Inverse exact closed form, not chosen using NASA. No fitted values installed.
    partition=reference_partition(cases)
    log('joint_inverse_disposition',groups=groups,cases=cases,solar_conflict=solar_conflict,reference_partition=partition)
    return dict(groups=groups,cases=cases,solar_conflict=solar_conflict,reference_partition=partition,
                rows=[dict(k=r['k'],date=r['date'],rtu=r['rtu'],ayana=r['ayana'],kind=r['kind'],expected=r['expected'],
                      literal_kind=r['literal_kind'],gaps={e:r['edges'][e]['gap'] for e in EDGES},
                      solar_scales={e:r['edges'][e]['solar_scale'] for e in EDGES},
                      moon_scales={e:r['edges'][e]['moon_scale'] for e in EDGES},
                      literal_gaps={e:v['gap'] for e,v in r['literal'].items()}) for r in rows])

if __name__=='__main__':
    with investigation('lunar_joint_contact_inverse',question='What exact inverse distance/shadow thresholds are necessary, and can any uniform change meet the reference classes?',
       verses=['I.6–9','III.2–5','IV.3','IV.39–42','IV.48'],
       units='native yojanas, arcminutes, Kali civil days; independent reference comparison',
       backend='unchanged historical combined, source angular umbra and algebraic inverse only') as log:
        p=native(json.load(open(sys.argv[1])),log);h=fingerprint(p);log('native_inverse_frozen',sha256=h,count=len(p['rows']))
        q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
        print(json.dumps(dict({k:v for k,v in p.items() if k!='rows'},predictions_sha256=h,**q),
          ensure_ascii=False,separators=(',',':'),allow_nan=False))
