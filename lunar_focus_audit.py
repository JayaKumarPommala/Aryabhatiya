"""Final focused four-case decision audit.

Native source profiles and contacts are frozen before any references are loaded.
DE441 and all counterfactual inverses are diagnostics, never model inputs.
No new predictive formula, constants, initialized state or observer.
"""
import hashlib,json,math
from functools import lru_cache
from statistics import mean
from math import sin,cos,sqrt,hypot,atan2,asin,acos,radians,degrees,factorial
import canon as c
from aryabhatiya import delta,circle
from diagnostics import investigation
from eclipse_pipeline_audit import signed_cone,literal_state,edge_result,independent_min,cls
from evection_audit import at,second
from lunar_displacement_audit import Reference,frozen as prev_frozen
from lunar_manuscript_audit import WitnessClock,PROFILES,run_phase,margins,SOURCES,frozen as ms_frozen
from lunar_gati_audit import source as gati_source
from first_sphuta_audit import source as first_source,triangle,QM,MR,R,reduction
from kaksa_karna_audit import source as scale_source
from lunar_observer_audit import ROOT,day,ut,source_counts
from lunar_seasonal_audit import context
from season_clock_audit import SEASONS
from kali_state_audit import Clock
from tithi_clock_audit import fingerprint,source_check
from pattern_audit import latitude,inv_lat
from drift_audit import RE as RRE,RM as RRM,RS as RRS,dot,norm,scale,sub,unit,cross,elements,GM_EM
from intersection_audit import RE,RM,RS

EDGES=('penumbra','outer','inner')
GROUPS=(*SEASONS,'Uttarāyaṇa','Dakṣiṇāyana')
KEYS=('longitude','latitude','moon_karna','sun_karna','sun_radius','moon_radius')
MASKS={'native':0,**{k:1<<i for i,k in enumerate(KEYS)},'angular_path':3,'distances':12,'disc_radii':48,'all_reference':63}
def frozen():
    h={**prev_frozen(),**ms_frozen()}
    for p in ('lunar_displacement_audit.py','lunar_manuscript_audit.py','lunar_inverse_geometry_audit.py','lunar_coupling_audit.py'):
        h[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    return h

def native_point(cl,t,amp,name):
    n=cl.state(t,'direct')
    q=margins(n,name,amp)
    return dict(day=t,**context(n),moon_manda=n['moon_manda'],sun_manda=n['sun_manda'],
        beta=q['beta'],first_moon_distance=n['moon_distance'],first_sun_distance=n['sun_distance'],
        second_moon_distance=q['M'],second_sun_distance=q['S'],
        shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*q['M']/q['S'],
        margins={e:q[e] for e in EDGES if e in q})

def native(log):
    h=frozen();counts=source_counts();base=Clock(counts)
    _,first=first_source()
    source=dict(tithi=source_check(),first=first,gola=gati_source(),scale=scale_source(),manuscript=SOURCES,counts=counts)
    log('source_ranges',**source)
    cs={p:WitnessClock(counts,p) for p in PROFILES}
    lo,hi=day('2021-01-01'),day('2027-01-01');rows=[]
    for k in range(int(lo/float(base.H))-3,int(hi/float(base.H))+4):
        if k%2==0:continue
        t,_=base.phase(k,'direct')
        if not lo<=t<hi:continue
        profiles={}
        for p,cl in cs.items():
            r=run_phase(cl,k,log);amp=r['phase_amplitude']
            ps=native_point(cl,r['day'],amp,p)
            probes={e+'_'+side:native_point(cl,z[side],amp,p) for e,z in r['edges'].items() for side in ('day','first','last') if side in z}
            r.update(rtu=ps['rtu'],ayana=ps['ayana'])
            profiles[p]=r
            log('native_profile_checkpoints',k=k,profile=p,phase=ps,checkpoints=probes)
        b=profiles['baseline'];t=b['day'];A=b['phase_amplitude']
        hcl=cs['baseline']
        @lru_cache(None)
        def lit(d):return literal_state(hcl.state(d,'direct'),A)
        literal={e:edge_result(lambda d:lit(d)[e],t) for e in EDGES[1:]}
        @lru_cache(None)
        def strict(d):return literal_state(base.state(d,'direct'),0,True)
        st,_=base.phase(k,'direct')
        strict_edges={e:edge_result(lambda d:strict(d)[e],st) for e in EDGES[1:]}
        for key,cl,f,g,center,amp in (('literal_combined',hcl,lit,literal,t,A),('strict_original',base,strict,strict_edges,st,0)):
            points={}
            for e,z in g.items():
                for side in ('day','first','last'):
                    if side not in z:continue
                    d=z[side];n=cl.state(d,'direct');v=f(d)
                    points[e+'_'+side]=dict(day=d,**context(n),state=v)
            log('native_literal',k=k,profile=key,day=center,context=context(cl.state(center,'direct')),edges=g,points=points)
        rows.append(dict(k=k,date=b['ut'][:10],rtu=b['rtu'],ayana=b['ayana'],profiles=profiles,
                 literal=dict(kind=cls(literal,False),edges=literal),strict=dict(kind=cls(strict_edges,False),day=st,edges=strict_edges)))
        if len(rows)%12==0: print('native',len(rows),flush=True,file=__import__('sys').stderr)
    assert len(rows)==74 and h==frozen()
    return dict(rows=rows,sources=source,frozen_sha256=h)

def primitive(cl,row,t):
    n=cl.state(t,'direct');v=at(n,False,'full',row['phase_amplitude'])
    return (radians(delta(v['moon_longitude']-n['sun']-180)),radians(v['beta_deg']),
            v['moon_distance']/RE,v['sun_distance']/RE,RS/RE,RM/RE)

def ref_primitive(ref,t,order=6):
    s,m=ref.vectors(t,order);S,M=norm(s),norm(m)
    w=scale(s,-1/S);east=unit((-w[1],w[0],0));north=cross(w,east)
    # Shadow-centred basis: coordinates normalized by each model's Earth radius.
    e=atan2(dot(m,east),dot(m,w));b=asin(dot(m,north)/M)
    return (e,b,M/RRE,S/RRE,RRS/RRE,RRM/RRE)

def gap(v,edge,earth_factor=1.):
    e,b,M,S,rs,rm=v
    x=M*cos(b)*cos(e);h=M*hypot(cos(b)*sin(e),sin(b))
    q=-(rs+earth_factor)/S if edge=='penumbra' else (rs-earth_factor)/S
    return h*sqrt(1-q*q)+q*x-earth_factor+(rm if edge=='inner' else -rm)

def swap(a,b,mask):
    return tuple(y if mask&(1<<i) else x for i,(x,y) in enumerate(zip(a,b)))

RATIO_KEYS=('longitude','latitude','moon_karna','solar_radius_over_distance','earth_radius_over_solar_distance','moon_radius')
RATIO_MASKS={'solar_angular_ratio':8,'solar_earth_ratio':16,'solar_joint':24,'latitude_solar_joint':26,'latitude_solar_earth_ratio':18,'angles_solar_joint':27}
def ratio(v):
    e,b,M,S,rs,rm=v
    return (e,b,M,rs/S,1/S,rm)
def unratio(v):
    e,b,M,a,p,rm=v
    return (e,b,M,1/p,a/p,rm)
def ratio_swap(a,b,mask):return unratio(swap(ratio(a),ratio(b),mask))

def attribution(a,b,edge,ratio_mode=False):
    # All 64 algebraic combinations at each model's independent minimum.
    # Average marginal contributions over all 6! coordinate orders.
    values=[gap((ratio_swap if ratio_mode else swap)(a,b,m),edge) for m in range(64)]
    out={k:sum(factorial(m.bit_count())*factorial(5-m.bit_count())/factorial(6)*
            (values[m|(1<<i)]-values[m]) for m in range(64) if not m&(1<<i))
         for i,k in enumerate(RATIO_KEYS if ratio_mode else KEYS)}
    change=values[-1]-values[0];closure=sum(out.values())-change
    assert abs(closure)<1e-10
    return dict(native=values[0],reference=values[-1],change=change,parts=out,closure=closure)

def min_relative(f):
    # A fixed grid selects bracket, then golden minimization on the same
    # interval. Designed for continuous diagnostic curves, not contacts.
    grid=[-.35+.7*i/32 for i in range(33)];v=[f(x) for x in grid];i=min(range(33),key=v.__getitem__)
    if i==0 or i==32:return v[i],grid[i]
    a,b=grid[i-1],grid[i+1];r=(sqrt(5)-1)/2
    x=b-r*(b-a);y=a+r*(b-a);u,w=f(x),f(y)
    for _ in range(34):
        if u<=w:b,y,w=y,x,u;x=b-r*(b-a);u=f(x)
        else:a,x,u=x,y,w;y=a+r*(b-a);w=f(y)
    return min((u,x),(w,y),(v[i],grid[i]))

def required(cl,row,edge,t):
    # Necessary one-coordinate zero clearances at the actual native
    # moving minimum. These do NOT guarantee absence across the path.
    n=cl.state(t,'direct');a=at(n,False,'full',row['phase_amplitude'])
    v=primitive(cl,row,t);e,b,M,S,rs,rm=v
    g=gap(v,edge);assert g<0
    theta=acos(max(-1.,min(1.,cos(b)*cos(e))))
    q=-(rs+1)/S if edge=='penumbra' else (rs-1)/S
    C=1+rm if edge!='inner' else 1-rm
    target=asin(C/M)-asin(q)
    assert target>theta
    bc=acos(max(-1.,min(1.,cos(target)/cos(e))))
    ec=acos(max(-1.,min(1.,cos(target)/cos(b))))
    nb=math.copysign(bc,b);ne=math.copysign(ec,e or 1)
    assert abs(gap((e,nb,*v[2:]),edge))<1e-10
    assert abs(gap((ne,b,*v[2:]),edge))<1e-10
    ratio=second(n)['distance_ratio'];arg=a['node_argument_deg'];target_b0=degrees(nb)/ratio
    node_delta=None;node_closure=None
    if abs(target_b0)<=c.INCL[1]:
        ac=inv_lat(target_b0,'inverse')
        argcrit=min([ac,delta(180-ac)],key=lambda x:abs(delta(x-arg)))
        node_delta=delta(arg-argcrit)
        z=n.copy();z['pata']=circle(n['pata']+node_delta)
        node_closure=signed_cone(z,row['phase_amplitude'])[edge]/RE
        assert abs(node_closure)<1e-8
    Mcrit=C/math.sin(theta+asin(q))
    # Solve solar distance directly from requested tangent.
    qa=sin(asin(C/M)-theta)
    Scrit=(-(rs+1) if edge=='penumbra' else rs-1)/qa if qa*q>0 else None
    if Scrit:assert abs(gap((e,b,M,Scrit,rs,rm),edge))<1e-9
    assert abs(gap((e,b,Mcrit,S,rs,rm),edge))<1e-9
    # Required change in apparent Moon size at the minimum, with the
    # angular and distance state unchanged. Only external cone diagnostic.
    return dict(day=t,gap=g,native_beta_arcmin=degrees(b)*60,native_lon_arcmin=degrees(e)*60,
        required_axis_increase_arcmin=degrees(target-theta)*60,
        one_coordinate_beta_delta_arcmin=degrees(nb-b)*60,one_coordinate_longitude_delta_arcmin=degrees(ne-e)*60,
        one_coordinate_pata_delta_deg=node_delta,node_closure=node_closure,
        moon_karna_factor=Mcrit/M,sun_karna_factor=Scrit/S if Scrit else None,
        moon_radius_delta_earth_radii=g,source_node_argument_deg=arg,source_mandocca=n['mandocca'])

def apsis_inverse(cl,row,ref,t):
    # Diagnostic at the same native instant: allow a hypothetical apsis
    # angle only, keep mean Moon, Sun and node unchanged, and recompute the
    # existing first manda/karna, projection and second state. Distance and
    # phase must both agree; these angles are never applied to a predictor.
    n=cl.state(t,'direct');target=ref_primitive(ref,t);amp=row['phase_amplitude']
    def eval_at(A):
        z=n.copy();z['mandocca']=circle(A);z['moon_anomaly']=delta(z['moon_mean']-z['mandocca'])
        e,K,*_=triangle(z['moon_anomaly'],QM,'direct')
        z['moon_manda']=e;z['moon_distance']=float(MR)*K/R
        z['moon']=circle(z['moon_mean']+e);z['projection_deg']=reduction(z,'acyuta')
        z['moon']=circle(z['moon']+z['projection_deg'])
        v=at(z,False,'full',amp)
        return dict(A=circle(A),first_manda_deg=e,first_karna=z['moon_distance']/RE,second_karna=v['moon_distance']/RE,
            phase_gap_deg=delta(v['moon_longitude']-z['sun']-180),beta_deg=v['beta_deg'])
    v0=eval_at(n['mandocca']);actual=primitive(cl,row,t)
    assert abs(v0['second_karna']-actual[2])<1e-10 and abs(v0['phase_gap_deg']-degrees(actual[0]))<1e-9
    grid=[eval_at(i/2) for i in range(721)];roots=[]
    for a,b in zip(grid,grid[1:]):
        fa=a['second_karna']-target[2];fb=b['second_karna']-target[2]
        if fa*fb>0:continue
        lo=a['A'];hi=lo+.5
        for _ in range(50):
            mid=(lo+hi)/2;fm=eval_at(mid)['second_karna']-target[2]
            if fa*fm<=0:hi=mid
            else:lo=mid;fa=fm
        q=eval_at((lo+hi)/2)
        if not any(abs(delta(q['A']-z['A']))<1e-7 for z in roots):
            q.update(apsis_delta_deg=delta(q['A']-n['mandocca']),distance_residual=q['second_karna']-target[2],
                longitude_residual_arcmin=(q['phase_gap_deg']-degrees(target[0]))*60,
                latitude_residual_arcmin=(q['beta_deg']-degrees(target[1]))*60)
            roots.append(q)
    return dict(native=v0,reference_moon_karna=target[2],reference_phase_gap_deg=degrees(target[0]),
        sampled_range=[min(z['second_karna'] for z in grid),max(z['second_karna'] for z in grid)],bracketed_roots=roots,
        sample_spacing_deg=.5,scope='Conditional apsis-only inversion at the same clock; no root promoted. Sampled range, not a proof of global extremum.')

def ref_elements(ref,t,dt=.5/24):
    s,m=ref.vectors(t);_,a=ref.vectors(t-dt);_,b=ref.vectors(t+dt)
    v=scale(sub(b,a),1/(2*dt*86400));h,e,_,ecc=elements([*m,*v],GM_EM)
    lon=lambda v:degrees(atan2(v[1],v[0]))
    sun=lon(s);node=lon(cross((0,0,1),h));apsis=lon(scale(e,-1))
    return dict(node_minus_sun_axis_deg=(node-sun+90)%180-90,apogee_minus_sun_deg=delta(apsis-sun),
                inclination_deg=degrees(acos(h[2])),eccentricity=ecc)
def elem_comparison(cl,row,ref,t):
    n=cl.state(t,'direct');v=ref_elements(ref,t);w=ref_elements(ref,t,.25/24)
    return dict(native_node_minus_sun_axis_deg=(n['pata']-n['sun']+90)%180-90,
      native_apogee_minus_sun_deg=delta(n['mandocca']-n['sun']),native_inclination_deg=c.INCL[1],
      reference_osculating=v,reference_step_sensitivity={k:abs(v[k]-w[k]) for k in v},
      note='Reference instantaneous two-body osculating elements; not comparable as a unique modern mean node/apsis or an initialization.')

def compare(p,log):
    # Open reference labels and vector caches only after complete native seal.
    prior=json.loads((ROOT/'validation/eclipse_pipeline.json').read_text())
    labels={r['k']:r for r in prior['comparisons'] if r['k']%2}
    ms=json.loads((ROOT/'validation/lunar_manuscript.json').read_text())
    assert ms['frozen_sha256']==ms_frozen()
    old={r['k']:r for r in ms['comparisons'] if r['cycle']==0}
    refs={key:Reference(ROOT/f'evidence/geocentric_quarter_{key}.json') for key in ('transfer','middle','recent')}
    # Use overlapping regular grids to check data continuity, independently of eclipse labels.
    overlaps=[]
    for aa,bb in (('transfer','middle'),('middle','recent')):
        a,b=refs[aa],refs[bb];q={r[0]:r[1:] for r in a.rows};over=[(r[0],r[1:],q[r[0]]) for r in b.rows if r[0] in q]
        assert over
        diff=max(abs(v-w) for _,x,y in over for xs,ys in zip(x,y) for v,w in zip(xs,ys))
        assert diff<1e-5
        overlaps.append(dict(a=aa,b=bb,rows=len(over),max_km=diff))
    log('reference_cache_overlap',overlaps=overlaps)
    cl=WitnessClock(source_counts(),'baseline');rows=[];cases=[]
    for r in p['rows']:
        k=r['k'];b=r['profiles']['baseline'];label=labels[k]
        assert label['baseline']==b['kind']
        for name,z in r['profiles'].items():
            o=old[k]['profiles'][name]
            assert z['kind']==o['kind'] and abs(z['day']-o['day'])<1e-8,(r['date'],name)
        key='transfer' if r['date']<'2023' else 'middle' if r['date']<'2025' else 'recent'
        ref=refs[key];t=b['day']
        geom=ref.event(t);small=ref.event(t,4);enlarged=ref.event(t,6,1+1/85)
        rt=geom['day'];expected=label['expected'];bad=b['kind']!=expected
        @lru_cache(None)
        def na(u):return primitive(cl,b,t+u)
        @lru_cache(None)
        def ra(u):return ref_primitive(ref,rt+u)
        # Reference geometry and native geometry each at their own clock.
        # Uniform time translation cannot change a minimum. Replacing
        # relative paths or sizes is a counterfactual calculation only.
        profiles={}
        for name,mask in MASKS.items():
            if mask in (0,63):
                z=b['edges'] if mask==0 else geom['edges'];den=RE if mask==0 else 1.
                minima={e:dict(gap=z[e]['gap']/den,offset=z[e]['day']-(t if mask==0 else rt)) for e in EDGES}
            else:
                minima={}
                for e in EDGES:
                    val,off=min_relative(lambda u:gap(swap(na(u),ra(u),mask),e))
                    minima[e]=dict(gap=val,offset=off)
            profiles[name]=dict(kind=cls(minima),minima=minima)
        for name,mask in RATIO_MASKS.items():
            minima={}
            for e in EDGES:
                val,off=min_relative(lambda u:gap(ratio_swap(na(u),ra(u),mask),e))
                minima[e]=dict(gap=val,offset=off)
            profiles[name]=dict(kind=cls(minima),minima=minima)
        attrib={};ratio_attrib={}
        for e in EDGES:
            a=primitive(cl,b,b['edges'][e]['day']);z=ref_primitive(ref,geom['edges'][e]['day'])
            q=attribution(a,z,e)
            assert abs(q['native']-b['edges'][e]['gap']/RE)<1e-10
            assert abs(q['reference']-geom['edges'][e]['gap'])<1e-10
            attrib[e]=q;ratio_attrib[e]=attribution(a,z,e,True)
        # The same-clock and own-opposition decomposition makes phase
        # displacement visible without treating it as a new node epoch.
        a=primitive(cl,b,t);s=primitive(cl,b,rt);z=ref_primitive(ref,rt)
        q=dict(k=k,date=r['date'],rtu=r['rtu'],ayana=r['ayana'],id=label['id'],expected=expected,native=b['kind'],
            geometric=geom['kind'],enlarged=enlarged['kind'],phase_delay_min=(t-rt)*1440,
            native_phase=list(a),native_same_clock=list(s),reference_phase=list(z),
            reference_source=key,profile_controls=profiles,attribution=attrib,ratio_attribution=ratio_attrib,
            source_profiles={name:v['kind'] for name,v in r['profiles'].items()},
            literal=r['literal']['kind'],strict=r['strict']['kind'],
            max_phase_order_difference_sec=abs(rt-small['day'])*86400)
        rows.append(q);log('all_phase_reference_partition',**q)
        if bad:
            edge='penumbra' if expected=='none' else 'outer'
            nt=b['edges'][edge]['day'];gt=geom['edges'][edge]['day']
            inv=required(cl,b,edge,nt)
            el=elem_comparison(cl,b,ref,rt)
            # Additional same-clock vs phase-aligned comparisons of the
            # exact margin at reference geometric minimum.
            n0=primitive(cl,b,gt);n1=primitive(cl,b,t+gt-rt);r0=ref_primitive(ref,gt)
            time_budget=dict(same_clock_native=gap(n0,edge),aligned_native=gap(n1,edge),
                reference=gap(r0,edge),time_only=gap(n1,edge)-gap(n0,edge),
                state_after_alignment=gap(r0,edge)-gap(n1,edge))
            # Counterfactual true node required for reference phase latitude
            # under unchanged native first/second latitude transfer, not an
            # observational initialization.
            n=cl.state(t,'direct');aa=at(n,False,'full',b['phase_amplitude'])
            b0=degrees(z[1])/second(n)['distance_ratio']
            inferred=None
            if abs(b0)<=c.INCL[1]:
                ac=inv_lat(b0,'inverse');arg=aa['node_argument_deg']
                argcrit=min([ac,delta(180-ac)],key=lambda x:abs(delta(x-arg)))
                inferred=delta(arg-argcrit)
            ap=apsis_inverse(cl,b,ref,t)
            ca=dict(**q,edge=edge,mandocca_inverse=ap,required=inv,reference_min_gap=geom['edges'][edge]['gap'],
                enlarged_min_gap=enlarged['edges'][edge]['gap'],native_min_gap=b['edges'][edge]['gap']/RE,
                time_budget=time_budget,element_comparison=el,conditional_pata_for_reference_beta_deg=inferred,
                native_min_state=native_point(cl,nt,b['phase_amplitude'],'baseline'),
                native_same_reference_clock=native_point(cl,rt,b['phase_amplitude'],'baseline'),
                reference_min_utc=ut(gt),native_min_utc=ut(nt))
            cases.append(ca);log('focused_case_decision',**ca)
        if len(rows)%12==0: print('reference',len(rows),flush=True,file=__import__('sys').stderr)
    assert len(rows)==74 and len(cases)==4
    umb=lambda x:'none' if x=='penumbral' else x
    def results(name,predict,umb_only=False):
        target=lambda r:umb(r['expected']) if umb_only else r['expected']
        baseline=lambda r:umb(r['native']) if umb_only else r['native']
        return dict(name=name,taxonomy='umbral only' if umb_only else 'extended',matches=sum(predict(r)==target(r) for r in rows),
            repairs=[r['date'] for r in rows if baseline(r)!=target(r) and predict(r)==target(r)],
            regressions=[r['date'] for r in rows if baseline(r)==target(r) and predict(r)!=target(r)])
    source_results=[results(p,lambda r,p=p:r['source_profiles'][p],p=='strict_suryadeva') for p in PROFILES]+[
        results('historical_literal',lambda r:r['literal'],True),results('strict_original',lambda r:r['strict'],True)]
    controls=[results(name,lambda r,n=name:r['profile_controls'][n]['kind']) for name in (*MASKS,*RATIO_MASKS)]
    controls.extend([results('reference_enlarged',lambda r:r['enlarged'])])
    groups={}
    for g in GROUPS:
        a=[r for r in rows if g in (r['rtu'],r['ayana'])]
        groups[g]=dict(count=len(a),matches=sum(r['native']==r['expected'] for r in a),reference_matches=sum(r['geometric']==r['expected'] for r in a),
            enlarged_matches=sum(r['enlarged']==r['expected'] for r in a),mean_delay_min=mean(r['phase_delay_min'] for r in a))
    by={r['k']:r for r in rows};transfers=[]
    for r in rows:
        for lun in (6,12,24):
            z=by.get(r['k']+2*lun)
            if z:
                v=dict(lunations=lun,dates=[r['date'],z['date']],opposite_ayana=r['ayana']!=z['ayana'],
                    native=[r['native'],z['native']],reference=[r['geometric'],z['geometric']],catalogue=[r['expected'],z['expected']],
                    delay_change_min=z['phase_delay_min']-r['phase_delay_min'])
                transfers.append(v);log('seasonal_transfer',**v)
    summary=dict(phases=len(rows),cases=len(cases),source_profiles=len(source_results),source_profile_evaluations=len(rows)*len(source_results),
      native_matches=sum(r['native']==r['expected'] for r in rows),native_umbral_matches=sum(umb(r['native'])==umb(r['expected']) for r in rows),
      geometric_matches=sum(r['geometric']==r['expected'] for r in rows),enlarged_matches=sum(r['enlarged']==r['expected'] for r in rows),
      geometric_cases_agree=sum(r['geometric']==r['expected'] for r in cases),
      max_partition_closure=max(abs(x['closure']) for r in rows for x in (*r['attribution'].values(),*r['ratio_attribution'].values())),
      max_phase_order_difference_sec=max(r['max_phase_order_difference_sec'] for r in rows),
      transfers=len(transfers),promoted=False)
    log('decision',summary=summary,source_results=source_results,controls=controls,groups=groups)
    return dict(summary=summary,source_results=source_results,reference_controls=controls,season_groups=groups,
        transfers=transfers,overlaps=overlaps,rows=rows,cases=cases,
        data_sha256={key:hashlib.sha256((ROOT/f'evidence/geocentric_quarter_{key}.json').read_bytes()).hexdigest() for key in refs})

if __name__=='__main__':
    with investigation('lunar_focus',question='Four cases: source/contact implementation or frozen model limits?',verses=['I.3–9','III.5–6','III.18–21','IV.3','IV.39–44'],units='Kali UT day; radians in primitive vectors; respective Earth radii; degrees/arcminutes in inverse; minutes',backend='frozen baseline; seven independent source/control witnesses; reference only after native seal') as log:
        p=native(log);h=fingerprint(p);log('native_frozen',sha256=h,phases=len(p['rows']))
        q=compare(p,log);assert frozen()==p['frozen_sha256'] and fingerprint(p)==h
        print(json.dumps(dict(native_prediction_sha256=h,frozen_sha256=p['frozen_sha256'],sources=p['sources'],
            constants_changed=False,baseline_changed=False,reference_before_prediction=False,repair_installed=False,**q),ensure_ascii=False,separators=(',',':'),allow_nan=False))
