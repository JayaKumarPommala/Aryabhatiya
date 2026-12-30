"""I.4–5 / III.3 relative revolution counts and IV.39–42 shadow transfer.

All 74 anchor oppositions and their source-derived recurrence neighbours
are computed before the catalogue opens. The 30-lunar-year scan is
diagnostic, not a new predictive formula or a claim of an ancient Saros text.
"""
import csv,hashlib,json,math
from fractions import Fraction as F
from functools import lru_cache
from statistics import mean
import canon as c
from aryabhatiya import calendar_jd,delta,circle
from diagnostics import investigation
from eclipse_pipeline_audit import signed_cone,cls,literal_state
from first_sphuta_audit import FirstClock,triangle
from kali_state_audit import ROOT,Clock,source_counts
from lunar_coupling_audit import frozen as old_frozen
from lunar_projection_audit import get_gap,reduction
from evection_audit import at,second
from pattern_audit import QS,QM,SR,MR,correction,karna
from gola import root
from pata_audit import minimize
from solar_manda_audit import START,END
from recent_eclipses import ut
from tithi_clock_audit import fingerprint
from reverse_samskara_audit import PARAMESVARA

GRETIL='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'
NASA='https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html'
SOURCES=[
 ['I.4, Bhāskara','yaḥ eva karaṇāgatapātaḥ candramasi kṣipyate',
  'Add the positive retrograde arc directly to the true Moon; subtracting the eastward node is equivalent. No sign choice remains.',GRETIL],
 ['I.5, Bhāskara','śaśyuccasya rāśitrayam; pātasya ṣaḍrāśayaḥ',
  'Three-sign apsidal and six-sign nodal residues at Kali start, independently recovered from three equal yuga quarters.',GRETIL],
 ['III.3, Bhāskara','bhagaṇāḥ dvayoḥ dvayoḥ ye viśeṣaśeṣāḥ',
  'Difference in revolution counts gives pair conjunctions; relative angles can be calculated directly by the remainder.',GRETIL],
 ['IV.3, Bhāskara','sphuṭacandramasaḥ pātaḥ viśodhyate',
  'The nodal argument uses the corrected Moon. Pair-count arithmetic alone gives mean relative angles, not eclipse positions.',GRETIL],
 ['IV.39–42, Someśvara','chāyāgracandravivaram',
  'Shadow taper from true distances, then sum/difference of radii and moving contact states.',GRETIL],
]

def frozen():
    h=old_frozen()
    h['lunar_coupling_audit.py']=hashlib.sha256((ROOT/'lunar_coupling_audit.py').read_bytes()).hexdigest()
    return h

def wrap(x,m=360):return (x+F(m,2))%m-F(m,2)

def recurrence(counts,log):
    b=Clock(counts);N=b.m-b.s
    rates={'solar':b.s,'node':b.s-b.p,'anomaly':b.m-b.a}
    rec=[];best=None
    # Predeclared scan: 30 mean lunar years; minimize the maximum absolute
    # wrapped axis and apsidal errors, in the same degrees. No NASA input.
    for j in range(1,361):
        a=wrap(F(360*j*rates['node'],N),180)
        m=wrap(F(360*j*rates['anomaly'],N))
        s=wrap(F(360*j*rates['solar'],N))
        score=max(abs(a),abs(m))
        if best is None or score<best:
            best=score
            q=dict(lunations=j,days=float(F(j*b.D,N)),node_axis_deg=float(a),
                   signed_node_deg=float(wrap(F(360*j*rates['node'],N))),
                   lunar_anomaly_deg=float(m),solar_mean_deg=float(s),score_deg=float(score),
                   exact_error=[str(a),str(m),str(s)])
            rec.append(q);log('source_recurrence_record',**q)
    periods={k: str(F(b.D,abs(v))) for k,v in (('synodic',N),('draconic',b.m-b.p),
                        ('anomalistic',b.m-b.a),('eclipse_year',b.s-b.p),('apsis',b.a),('pata',b.p))}
    # The joint congruences are N | 2j(S-P), N | j(M-A).
    # Taking the LCM of the two reduced denominator periods proves their
    # first exact repeat; the factor 2 is axis symmetry only.
    axis=N//math.gcd(N,2*rates['node']);anomaly=N//math.gcd(N,rates['anomaly'])
    joint=math.lcm(axis,anomaly)
    ans=dict(records=rec,chosen=rec[-1],scan_lunations=360,period_days_exact=periods,
             counts=rates,synodic_count=N,axis_exact_lunations=axis,
             anomaly_exact_lunations=anomaly,joint_exact_lunations=joint,
             joint_exact_days=str(F(b.D*joint,N)),yearly_terms_arcmin=[str(x) for x in PARAMESVARA])
    log('source_recurrence',**ans)
    return ans

def pair_state(b,t,historical=None):
    """Reconstruct means from pair remainders rather than subtract tracks.

    Historic terms, if used, are the pre-existing exact annual terms;
    apply their differences to the relative counts, preserving signs.
    """
    z=F(t)/b.D+F(b.q,4)
    def angle(n):return (z*n%1)*360
    terms=(F(0),)*3 if historical is None else historical.correction_terms(t)[1]
    dm,da,dp=terms
    sm=angle(b.s);rel=(angle(b.m-b.s)+dm)%360
    mm=(sm+rel)%360
    anomaly=(angle(b.m-b.a)+dm-da)%360
    A=(mm-anomaly)%360
    # I.4 positive retrograde arc (source shortcut); eastward node is
    # its negative. The historic correction applies in east coordinates.
    retro=(angle(-b.p)-dp)%360
    P=(-retro)%360
    node_arg=(angle(b.m-b.p)+dm-dp)%360
    assert (mm+retro)%360==node_arg==(mm-P)%360
    n=dict(day=t,sun_mean=float(sm),moon_mean=float(mm),mandocca=float(A),pata=float(P),
           sun_anomaly=delta(float(sm)-c.APOGEE[0]),moon_anomaly=float(wrap(anomaly)))
    for key,q,r in [('sun',QS,SR),('moon',QM,MR)]:
        k=n[key+'_anomaly']
        if historical is None:e,K=correction(k,q),karna(k,q)
        else:e,K,_,_=triangle(k,q,'direct')
        n[key+'_manda']=e;n[key]=circle(n[key+'_mean']+e)
        n[key+'_distance']=float(r)*K/c.R
    if historical is not None:
        n['moon']=circle(n['moon']+reduction(n,'acyuta'))
    n['retrograde_arc']=float(retro);n['mean_node_arg']=float(node_arg)
    n['true_node_arg_from_add']=delta(n['moon']+float(retro))
    return n

def evaluate(b,cl,k,log):
    mid=float(k*b.H)
    t=root(lambda x:get_gap(cl,x,180,True),mid-1.5,mid+1.5)
    n=cl.state(t,'direct');A=second(n)['amplitude_yojana']
    @lru_cache(None)
    def sig(d):return signed_cone(cl.state(d,'direct'),A)
    @lru_cache(None)
    def literal(d):return literal_state(cl.state(d,'direct'),A)
    def pair_gap(d):return signed_cone(pair_state(b,d,cl),A)
    pair_t=root(lambda d:delta(pair_state(b,d,cl)['moon']+
               second(pair_state(b,d,cl))['longitude_correction_deg']-
               pair_state(b,d,cl)['sun']-180),mid-1.5,mid+1.5)
    assert abs(t-pair_t)<1e-8
    edges={};lit={};checks=[]
    for edge in ('penumbra','outer','inner'):
        gap,d=minimize(lambda x:sig(x)[edge],t)
        g=sig(d);alt=pair_gap(d)
        v=at(cl.state(d,'direct'),False,'full',A)
        result=dict(gap=gap,day=d,axis=g['axis'],axial=g['x'],
                    moon_distance=g['M'],sun_distance=g['S'],beta_deg=g['beta'],
                    shadow_diameter=v['shadow_diameter_yojana'],signed_magnitude=-gap/c.MOON_D)
        if gap<0:
            left=root(lambda x:sig(x)[edge],t-.35,d);right=root(lambda x:sig(x)[edge],d,t+.35)
            result.update(first=left,last=right,duration_min=(right-left)*1440)
        edges[edge]=result
        p=pair_state(b,d,cl);n_d=cl.state(d,'direct')
        angles=max(abs(delta(p[key]-n_d[key])) for key in ('sun_mean','moon_mean','mandocca','pata','sun','moon','moon_anomaly'))
        add=abs(delta(p['true_node_arg_from_add']-(n_d['moon']-n_d['pata'])))
        dist=max(abs(p[key]-n_d[key]) for key in ('sun_distance','moon_distance'))
        err=abs(g[edge]-alt[edge])
        taper=abs(v['shadow_diameter_yojana']-(c.EARTH_D-(c.SUN_D-c.EARTH_D)*g['M']/g['S']))
        assert angles<1e-9 and add<1e-9 and err<1e-7 and dist<1e-7 and taper<1e-8
        checks.append(dict(edge=edge,day=d,angle_closure_deg=angles,add_sub_closure_deg=add,
                     distance_closure=dist,gap_closure=err,shadow_closure=taper,
                     pair_state=p,direct_state=n_d))
        if edge!='penumbra':
            u,day=minimize(lambda x:literal(x)[edge],t);lit[edge]=dict(gap=u,day=day)
    ts,_=b.phase(k,'direct')
    # Reconstruct strict root shadow contacts as a separately labelled
    # umbral-only source rule. No later correction or penumbral relabel.
    @lru_cache(None)
    def strict(d):return literal_state(b.state(d,'direct'),0.,True)
    strict_edges={}
    for edge in ('outer','inner'):
        gap,d=minimize(lambda x:strict(x)[edge],ts);strict_edges[edge]=dict(gap=gap,day=d)
        p=pair_state(b,d);s=b.state(d,'direct')
        assert max(abs(delta(p[z]-s[z])) for z in ('sun','moon','mandocca','pata','moon_anomaly'))<1e-9
    v=at(n,False,'full',A);saka,terms=cl.correction_terms(t)
    r=dict(k=k,day=t,ut=ut(t),strict_day=ts,strict_ut=ut(ts),kind=cls(edges),
        literal_kind=cls(lit,False),strict_kind=cls(strict_edges,False),
        phase_shift_from_mean_min=(t-mid)*1440,pair_phase_difference_s=(pair_t-t)*86400,
        node_arg_deg=delta(n['moon']-n['pata']),mean_node_arg_deg=delta(n['moon_mean']-n['pata']),
        mean_solar_node_deg=delta(n['sun_mean']-n['pata']),moon_anomaly_deg=n['moon_anomaly'],
        sun_mean=n['sun_mean'],sun=n['sun'],moon=n['moon'],mandocca=n['mandocca'],pata=n['pata'],
        beta_deg=v['beta_deg'],first_distance=n['moon_distance'],second_distance=v['moon_distance'],
        sun_distance=v['sun_distance'],shadow_diameter=v['shadow_diameter_yojana'],
        correction_deg=list(map(float,terms)),saka=saka,edges=edges,literal=lit,strict=strict_edges,checks=checks)
    log('native_revolution_shadow',**r);return r

def native(log,only=None):
    counts=source_counts();before=frozen();b=Clock(counts);cl=FirstClock(counts,'full')
    rec=recurrence(counts,log);step=rec['chosen']['lunations']*2
    lo,hi=(calendar_jd(x)-c.EPOCH_UT for x in (START,END));rows=[]
    for k in range(int(lo/float(b.H))-2,int(hi/float(b.H))+3):
        if k%2==0 or only is not None and k not in only:continue
        t,_=b.phase(k,'direct')
        if not lo<=t<hi:continue
        fam={}
        for j in (-1,0,1):fam[str(j)]=evaluate(b,cl,k+j*step,log)
        transitions=[]
        for a,z in (('-1','0'),('0','1')):
            x,y=fam[a],fam[z];dt=y['day']-x['day'];md=rec['chosen']['days']
            # Actual relative mean clock transfer: fixed root advance
            # plus exact inherited annual correction difference and
            # change of physical instant relative to the mean interval.
            node=delta(y['mean_solar_node_deg']-x['mean_solar_node_deg'])
            anom=delta(y['moon_anomaly_deg']-x['moon_anomaly_deg'])
            pn=delta(rec['chosen']['signed_node_deg']+360*(b.s-b.p)/b.D*(dt-md)-
                            (y['correction_deg'][2]-x['correction_deg'][2]))
            pa=delta(rec['chosen']['lunar_anomaly_deg']+360*(b.m-b.a)/b.D*(dt-md)+
                    (y['correction_deg'][0]-x['correction_deg'][0])-
                    (y['correction_deg'][1]-x['correction_deg'][1]))
            nc=delta(node-pn);ac=delta(anom-pa)
            assert abs(nc)<1e-8 and abs(ac)<1e-8
            q=dict(from_cycle=int(a),to_cycle=int(z),actual_days=dt,
                phase_interval_minus_mean_min=(dt-md)*1440,mean_solar_node_shift_deg=node,
                anomaly_shift_deg=anom,true_node_shift_deg=delta(y['node_arg_deg']-x['node_arg_deg']),
                node_recurrence_closure_deg=nc,anomaly_recurrence_closure_deg=ac,
                shadow_diameter_delta=y['shadow_diameter']-x['shadow_diameter'],
                beta_delta_deg=y['beta_deg']-x['beta_deg'],
                gap_deltas={e:y['edges'][e]['gap']-x['edges'][e]['gap'] for e in y['edges']})
            transitions.append(q);log('native_recurrence_transfer',anchor=k,**q)
        rows.append(dict(k=k,cycles=fam,transitions=transitions))
    assert len(rows)==(74 if only is None else len(only)) and before==frozen()
    return dict(rows=rows,sources=SOURCES,recurrence=rec,frozen_sha256=before,constants_changed=False,
                baseline_changed=False,reference_before_prediction=False)

def compare(p,log):
    prev=json.loads((ROOT/'validation/eclipse_pipeline.json').read_text())
    refs={x['k']:x for x in prev['comparisons']};old={x['k']:x for x in prev['rows']}
    cat=list(csv.DictReader((ROOT/'evidence/nasa_lunar_recurrence.csv').read_text().splitlines()))
    for e in cat:
        e['day']=calendar_jd(e['td'])-int(e['delta_t'])/86400-c.EPOCH_UT
    by={str(j):[] for j in (-1,0,1)};cases=[];matched=[]
    for r in p['rows']:
        k=r['k'];f=refs[k];oldr=old[k];fam={}
        for j,v in r['cycles'].items():
            events=[x for x in cat if abs(x['day']-v['day'])<1]
            assert len(events)<=1
            e=events[0] if events else None
            expected=e['kind'] if e else 'none'
            if e:matched.append(e['id'])
            q=dict(k=v['k'],date=v['ut'][:10],id=e['id'] if e else '',expected=expected,
                   historical=v['kind'],literal=v['literal_kind'],strict=v['strict_kind'],
                   nasa_saros=int(e['saros']) if e else None,umbral_magnitude_ref=float(e['umbral_magnitude']) if e else None,
                   penumbral_magnitude_ref=float(e['penumbral_magnitude']) if e else None,
                   umbral_signed_cone_magnitude=v['edges']['outer']['signed_magnitude'],
                   penumbral_signed_cone_magnitude=v['edges']['penumbra']['signed_magnitude'],
                   gaps={a:g['gap'] for a,g in v['edges'].items()},node_arg_deg=v['node_arg_deg'],
                   moon_anomaly_deg=v['moon_anomaly_deg'],shadow_diameter=v['shadow_diameter'])
            if j=='0':
                assert expected==f['expected'] and v['kind']==f['baseline'] and abs(v['day']-oldr['day'])<1e-9
                assert all(abs(v['edges'][a]['gap']-oldr['signed'][a]['gap'])<1e-7 for a in ('penumbra','outer','inner'))
                q['date']=f['date']
            by[j].append(q);fam[j]=q;log('reference_recurrence',anchor=k,cycle=j,**q)
        if fam['0']['expected']!=fam['0']['historical']:
            cases.append(dict(k=k,cycles=fam,transitions=r['transitions']))
    assert sorted(matched)==sorted(e['id'] for e in cat)
    summaries={}
    for j,rs in by.items():
        def umb(x):return 'none' if x=='penumbral' else x
        summaries[j]=dict(phases=len(rs),nasa_events=sum(bool(q['id']) for q in rs),
            historical_matches=sum(q['historical']==q['expected'] for q in rs),
            historical_umbral_matches=sum(umb(q['historical'])==umb(q['expected']) for q in rs),
            literal_matches=sum(q['literal']==umb(q['expected']) for q in rs),
            strict_matches=sum(q['strict']==umb(q['expected']) for q in rs),
            extras=sum(q['expected']=='none' and q['historical']!='none' for q in rs),
            misses=sum(q['expected']!='none' and q['historical']=='none' for q in rs),
            wrong_types=sum(q['expected']!='none' and q['historical']!='none' and q['historical']!=q['expected'] for q in rs))
        events=[q for q in rs if q['id']]
        for e in ('penumbral','umbral'):
            # Descriptive difference only: finite-cone normal clearance vs
            # catalogue greatest-eclipse magnitude with its own geometry.
            errors=[q[e+'_signed_cone_magnitude']-q[e+'_magnitude_ref'] for q in events]
            summaries[j][e+'_magnitude_comparison']=dict(count=len(errors),mean=mean(errors),
                mae=mean(map(abs,errors)),minimum=min(errors),maximum=max(errors))
        log('window_magnitude_comparison',cycle=j,summary=summaries[j])
    summary=dict(cycles=summaries,max_pair_time_difference_s=max(abs(v['pair_phase_difference_s']) for r in p['rows'] for v in r['cycles'].values()),
        total_phases=sum(len(x) for x in by.values()),
        source_catalogue=NASA,matched_catalogue_events=len(matched),
        max_transfer_closure_deg=max(abs(t[a]) for r in p['rows'] for t in r['transitions'] for a in ('node_recurrence_closure_deg','anomaly_recurrence_closure_deg')))
    checks=[q for r in p['rows'] for v in r['cycles'].values() for q in v['checks']]
    for key in ('angle_closure_deg','add_sub_closure_deg','distance_closure','gap_closure','shadow_closure'):
        summary['max_'+key]=max(q[key] for q in checks)
    log('revolution_summary',summary=summary,cases=cases)
    return dict(summary=summary,cases=cases,comparisons=by)

def run(log):
    p=native(log);h=fingerprint(p);log('predictions_frozen',sha256=h)
    z=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
    return dict(p,predictions_sha256=h,**z)

if __name__=='__main__':
    with investigation('lunar_revolution_shadow_transfer',question='Can the transmitted pair revolution rules or source shadow geometry resolve remaining lunar boundary discrepancies?',
        verses=['I.4–5','III.3','IV.3','IV.39–42'],units='Kali days, degrees, arcminutes, yojanas; NASA TD converted downstream',
        backend='independent exact pair-count reconstruction, frozen strict and historical combined geometry') as log:
        print(json.dumps(run(log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
