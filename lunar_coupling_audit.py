"""Source-only phase/node/karna coupling. Eight earlier masks are controls.

No reference labels until the native ledger is hashed. All decompositions
are algebra of unchanged calculators, not additional forward rules.
"""
from fractions import Fraction
from functools import lru_cache
from math import radians,sin,cos,sqrt,hypot,factorial
import hashlib,json
import canon as c
from aryabhatiya import calendar_jd,delta
from diagnostics import investigation
from eclipse_pipeline_audit import frozen as old_frozen,signed_cone,cls
from first_sphuta_audit import FirstClock
from kali_state_audit import ROOT,Clock,source_counts
from lunar_projection_audit import get_gap
from evection_audit import at,second
from intersection_audit import RE,RM,RS
from gola import root
from pata_audit import minimize
from solar_manda_audit import START,END
from tithi_clock_audit import fingerprint
from reverse_samskara_audit import TERMS

SOURCES=[
 ['AB IV.3, Bhāskara I','sphuṭacandramasaḥ pātaḥ viśodhyate',
  'Subtract pāta from the first true Moon; at opposition the first true Moon equals the true Sun plus 180°.',
  'https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'],
 ['Mahābhāskarīya IV.1 commentary','चन्द्रतच्चुङ्गपाताः',
  'Historical correction distinguishes Moon, lunar apsis and node; not a single time displacement.',
  'https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/'],
 ['Siddhāntadīpikā after MB V.77, 5, 93','राहोर्द्वादशांशहीनास्तुङ्गस्य केवलः',
  'Eleven twelfths of nodal correction and full apsidal correction; later reconsideration explicitly cautioned.',
  'https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/13/'],
 ['TS VIII.6–7','द्वितीयस्फुटं विना',
  'Use first nodal argument and first/second karṇa ratio; this preserves the linear latitude height.',
  'https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/08/'],
 ['AB IV.39–42, Someśvara','chāyāgracandravivaram',
  'True distances determine shadow taper, then sums and differences of radii determine contacts.',
  'https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'],
]

def frozen():
    p=old_frozen()
    for name in ('eclipse_pipeline_audit.py','eclipse_term_trace.py'):
        p[name]=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
    return p

def components(n,A):
    """Exact signed-cone terms at any native state, and IV.41 phase chord."""
    v=at(n,False,'full',A);M,S=v['moon_distance'],v['sun_distance']
    lon=delta(v['moon_longitude']-n['sun']-180)
    b=radians(v['beta_deg']);e=radians(lon)
    x=M*cos(b)*cos(e);h=M*hypot(cos(b)*sin(e),sin(b))
    edges={}
    for edge,q,sgn in [('penumbra',(RS+RE)/S,-1),('outer',(RS-RE)/S,1),('inner',(RS-RE)/S,1)]:
        axial=sgn*q*x;radial=h*sqrt(1-q*q);constant=-RE+(RM if edge=='inner' else -RM)
        gap=radial+axial+constant
        edges[edge]=dict(radial=radial,axial=axial,constant=constant,gap=gap)
    sig=signed_cone(n,A)
    assert all(abs(v['gap']-sig[k])<1e-9 for k,v in edges.items())
    b1=v['latitude_before_scale_deg'];b2=v['beta_deg']
    # Convert the literal linear angular chord at opposition to yojanas.
    first_height=n['moon_distance']*b1*60/c.R
    second_height=M*b2*60/c.R
    shadow_radius=v['shadow_diameter_yojana']/2
    assert abs(first_height-second_height)<1e-9
    return dict(node_arg=delta(n['moon']-n['pata']),solar_node_arg=delta(n['sun']+180-n['pata']),
                longitude_gap=lon,mean_moon=n['moon_mean'],mandocca=n['mandocca'],pata=n['pata'],
                sun=n['sun'],moon=n['moon'],anomaly=n['moon_anomaly'],moon_manda=n['moon_manda'],
                first_distance=n['moon_distance'],second_distance=M,sun_distance=S,
                beta1=b1,beta2=b2,first_height=first_height,second_height=second_height,
                shadow_radius=shadow_radius,phase_chord_margin=abs(first_height)-shadow_radius-RM,
                edges=edges)

def attribution(values):
    """Exact three-term average marginal contributions, not fitted weights."""
    a={}
    for i,term in enumerate(TERMS):
        bit=1<<i
        a[term]=sum(Fraction(factorial(m.bit_count())*factorial(2-m.bit_count()),6)*
                    (values[m|bit]-values[m]) for m in range(8) if not m&bit)
    a={k:float(v) for k,v in a.items()}
    closure=sum(a.values())-(values[7]-values[0])
    assert abs(closure)<1e-8
    return dict(terms=a,closure=closure,total=values[7]-values[0])

def native(log,only=None):
    before=frozen();counts=source_counts();base=Clock(counts)
    clocks={m:FirstClock(counts,'full') for m in range(8)}
    for m,cl in clocks.items():cl.mask=m
    lo,hi=(calendar_jd(d)-c.EPOCH_UT for d in (START,END))
    rows=[]
    for k in range(int(lo/float(base.H))-2,int(hi/float(base.H))+3):
        if k%2==0 or only is not None and k not in only:continue
        t0,_=base.phase(k,'direct')
        if not lo<=t0<hi:continue
        centre=float(k*base.H);profiles={}
        for m,cl in clocks.items():
            t=root(lambda d:get_gap(cl,d,180,True),centre-1.5,centre+1.5)
            n=cl.state(t,'direct');A=second(n)['amplitude_yojana']
            p=components(n,A)
            assert abs(delta(p['node_arg']-p['solar_node_arg']))<1e-7
            saka,terms=cl.correction_terms(t)
            @lru_cache(None)
            def comp(d):return components(cl.state(d,'direct'),A)
            edges={}
            for e in ('penumbra','outer','inner'):
                g,d=minimize(lambda d:comp(d)['edges'][e]['gap'],t)
                edges[e]=dict(day=d,**comp(d)['edges'][e])
            # At the same physical instant, correct the node only. The
            # remaining shift is due to re-solving the phase, not a change
            # to the true solar state or a direct lunar longitude term.
            zero=clocks[0].state(t,'direct')
            direct=delta(zero['pata']-n['pata'])
            p.update(day=t,saka=saka,corrections_deg=list(map(float,terms)),
                     kind=cls(edges),minima=edges,direct_node_change_deg=direct,
                     uncorrected_solar_node_arg=delta(zero['sun']+180-zero['pata']))
            profiles[m]=p;log('native_coupled_phase',k=k,mask=m,**p)
        x,y=profiles[0],profiles[7];refarg=x['solar_node_arg']
        for m,p in profiles.items():
            time_change=delta(p['uncorrected_solar_node_arg']-refarg)
            total=delta(p['solar_node_arg']-refarg)
            residual=delta(total-time_change-p['direct_node_change_deg'])
            assert abs(residual)<1e-10
            p.update(time_node_change_deg=time_change,total_node_change_deg=total,
                     node_closure_deg=residual)
        attr={}
        for e in ('penumbra','outer','inner'):
            attr[e]=dict(margin=attribution({m:p['minima'][e]['gap'] for m,p in profiles.items()}),
                         radial=attribution({m:p['minima'][e]['radial'] for m,p in profiles.items()}),
                         axial=attribution({m:p['minima'][e]['axial'] for m,p in profiles.items()}))
            for term in TERMS:
                a=attr[e]
                assert abs(a['margin']['terms'][term]-a['radial']['terms'][term]-a['axial']['terms'][term])<1e-8
        # The local solar-node clock moves slowly at phase. Compute native
        # rate using symmetric difference with no reference time.
        cl=clocks[7];t=y['day']
        def arg(d):
            n=cl.state(d,'direct');return delta(n['sun']+180-n['pata'])
        rate=delta(arg(t+.01)-arg(t-.01))/.02
        r=dict(k=k,profiles={str(m):p for m,p in profiles.items()},attribution=attr,
               solar_node_rate_deg_day=rate)
        rows.append(r);log('coupled_attribution',k=k,node_rate=rate,attribution=attr,
                            node_time=y['time_node_change_deg'],node_direct=y['direct_node_change_deg'])
    assert len(rows)==(74 if only is None else len(only)) and before==frozen()
    return dict(rows=rows,sources=SOURCES,frozen_sha256=before,constants_changed=False,
                baseline_changed=False,reference_before_prediction=False)

def compare(p,log):
    prev=json.loads((ROOT/'validation/eclipse_pipeline.json').read_text())
    inverse=json.loads((ROOT/'validation/lunar_boundary.json').read_text())
    refs={x['k']:x for x in prev['comparisons']};old={x['k']:x for x in prev['term_rows']}
    # Older inverse rows are diagnostics, not forward inputs.
    bounds={x['reference_ut'][:10]:x for x in inverse['cases']}
    rows=[];cases=[]
    for r in p['rows']:
        k=r['k'];f=refs[k];v=r['profiles'];z=v['7']
        for m,a in v.items():
            q=old[k]['profiles'][m]
            assert a['kind']==q['kind'] and abs(a['day']-q['phase'])<1e-9
            assert all(abs(g['gap']-q['edges'][e]['gap'])<1e-7 for e,g in a['minima'].items())
        y=dict(k=k,date=f['date'],id=f['id'],expected=f['expected'],baseline=z['kind'],
               phase_error_minutes=f['phase_error_minutes'],node_direct_deg=z['direct_node_change_deg'],
               node_rephase_deg=z['time_node_change_deg'])
        if y['expected']!=y['baseline']:
            b=bounds[y['date']];edge=b['edge'];g=z['minima'][edge]
            req=b['nearest_node_displacement_deg']
            # Reference time is only a downstream scale comparison, not
            # an evaluation or reinitialization at the reference instant.
            rate=r['solar_node_rate_deg_day']
            clock_equiv=req/(-rate)*1440
            phase_lever=abs(rate*y['phase_error_minutes']/1440)
            y.update(edge=edge,gap_yojana=g['gap'],phase_gap_yojana=z['edges'][edge]['gap'],
                     phase_height_yojana=z['first_height'],shadow_radius_yojana=z['shadow_radius'],
                     minimum_radial_yojana=g['radial'],minimum_axial_yojana=g['axial'],
                     minimum_constant_yojana=g['constant'],required_node_deg=req,
                     native_solar_node_rate_deg_day=rate,
                     equivalent_clock_minutes=clock_equiv,phase_error_node_scale_deg=phase_lever,
                     required_to_phase_scale_ratio=abs(req)/phase_lever,
                     attribution=r['attribution'][edge])
            cases.append(y)
        rows.append(y);log('reference_coupling',**y)
    ps=[r['profiles']['7'] for r in p['rows']]
    summary=dict(lunar_phases=len(rows),matches=sum(x['expected']==x['baseline'] for x in rows),
        max_node_closure_deg=max(abs(v['node_closure_deg']) for r in p['rows'] for v in r['profiles'].values()),
        max_height_closure_yojana=max(abs(v['first_height']-v['second_height']) for r in p['rows'] for v in r['profiles'].values()),
        max_attr_closure_yojana=max(abs(v['closure']) for r in p['rows'] for a in r['attribution'].values() for v in a.values()),
        max_rephase_node_deg=max(abs(v['time_node_change_deg']) for v in ps),
        min_direct_node_deg=min(abs(v['direct_node_change_deg']) for v in ps),
        max_direct_node_deg=max(abs(v['direct_node_change_deg']) for v in ps),
        max_full_phase_shift_min=max(abs(r['profiles']['7']['day']-r['profiles']['0']['day'])*1440 for r in p['rows']))
    log('coupling_summary',summary=summary,cases=cases)
    return dict(comparisons=rows,cases=cases,summary=summary)

def run(log):
    p=native(log);h=fingerprint(p);log('predictions_frozen',sha256=h)
    q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
    return dict(p,predictions_sha256=h,**q)

if __name__=='__main__':
    with investigation('lunar_node_apsis_clock_coupling',
        question='Separate mean Moon, apsis, node, rephasing, first height and shadow aperture at native lunar phases',
        verses=['AB IV.3,39–42','MB IV.1 commentary','Siddhāntadīpikā 5,93','TS VIII.6–7'],
        units='Kali civil days, degrees, arcminutes, yojanas; NASA reference only',
        backend='frozen historical combined Python; all 8 masks diagnostic only') as log:
        print(json.dumps(run(log),separators=(',',':'),ensure_ascii=False,allow_nan=False))
