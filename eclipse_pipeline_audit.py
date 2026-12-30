"""Full frozen eclipse pipeline tracing and independent IV.39–42 contact check.

Reference labels opened only after native state and all candidate profiles
are frozen. No modification to strict ABH_ROOT or historical combined.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from math import cos,sin,sqrt,hypot,radians
import base64,gzip,re,hashlib,json
import canon as c
from aryabhatiya import calendar_jd,delta
from diagnostics import investigation
from calculation_trace import trace_calculations
from kali_state_audit import ROOT,Clock,source_counts
from first_sphuta_audit import FirstClock,frozen as old_frozen
from lunar_projection_audit import get_gap
from eclipse_residual_audit import scan,geometry
from evection_audit import at,second
from gola import root,shadow_cone
from intersection_audit import RE,RS,RM
from pattern_audit import latitude
from solar_manda_audit import START,END
from tithi_clock_audit import fingerprint

GRETIL='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'
PARAM='https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.4'
SOURCES=[
 ['IV.38','pātāsannaḥ','Corrected conjunction/opposition near the node; eclipse middle and phase are distinct.',GRETIL,6998,7006],
 ['IV.39','bhūcchāyādīrghatvam','Shadow length from Earth centre by Sun–Earth distance and diameter difference.',GRETIL,7009,7019],
 ['IV.40','chāyāgracandravivaram','Use corrected lunar karṇa, then convert each true diameter to arcminutes.',GRETIL,7022,7032],
 ['IV.41–42','yāvat aviśeṣam','Recompute the Sun, Moon, node and latitude at ingress and egress; sum and difference of radii.',GRETIL,7035,7059],
 ['Bhaṭadīpikā IV.39–42','bhūgolasya madhyātprabhṛti','Earth-centre origin, true yojana distances and pure lunar latitude; no solar observer correction in lunar eclipse.',PARAM,None,None],
]

def frozen():
    h=old_frozen()
    for p in ('first_sphuta_audit.py','diagnostics.py'):
        h[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    return h

def witnesses():
    page=(ROOT/'index.html').read_text()
    bh=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',page)[1])))
    lines='\n'.join(v[1] for v in bh.values()).splitlines()
    result=[]
    for verse,cue,reading,url,a,b in SOURCES:
        rec=dict(verse=verse,cue=cue,reading=reading,url=url)
        if a:
            s='\n'.join(lines[a-1:b]);assert cue in ' '.join(s.split())
            rec.update(start=a,end=b,sha256=hashlib.sha256(s.encode()).hexdigest())
        result.append(rec)
    return result

def independent_root(f,a,b):
    fa,fb=f(a),f(b)
    assert fa*fb<=0,(a,b,fa,fb)
    while b-a>1e-9:
        m=(a+b)/2
        if m in (a,b):break
        fm=f(m)
        if fm==0:return m
        if (fa<0)==(fm<0):a,fa=m,fm
        else:b,fb=m,fm
    return min((a,b),key=lambda v:abs(f(v)))

def independent_min(f,t):
    """Finer grid + golden-section bracket, not the production ternary."""
    g=[t-.35+.7*i/64 for i in range(65)]
    vals=[f(x) for x in g];i=min(range(len(g)),key=vals.__getitem__)
    if i in (0,64):return vals[i],g[i]
    a,b=g[i-1],g[i+1];ratio=(sqrt(5)-1)/2
    x=b-ratio*(b-a);y=a+ratio*(b-a);u,v=f(x),f(y)
    for _ in range(55):
        if b-a<1e-9:break
        if u<=v:b,y,v=y,x,u;x=b-ratio*(b-a);u=f(x)
        else:a,x,u=x,y,v;y=a+ratio*(b-a);v=f(y)
    return min((u,x),(v,y),(vals[i],g[i]))

def edge_result(f,t):
    g,x=independent_min(f,t);r=dict(gap=g,day=x)
    if g<0:
        a,b=independent_root(f,t-.35,x),independent_root(f,x,t+.35)
        r.update(first=a,last=b,duration=(b-a)*1440,root_residual=max(abs(f(a)),abs(f(b))))
    return r

def literal_state(n,amp,strict=False):
    """IV.39–42: use true distances, shadow taper and angular chords.

    Strict profile uses original first Sun/Moon and IV.3 inverse jyā;
    historical profile uses the already-reviewed second-state transfer.
    Neither text explicitly labels a separate penumbral class.
    """
    if strict:
        S,M=n['sun_distance'],n['moon_distance'];L=n['moon']
        b=latitude(L-n['pata'],'inverse')
    else:
        v=at(n,False,'full',amp);S,M,L,b=v['sun_distance'],v['moon_distance'],v['moon_longitude'],v['beta_deg']
    length,D=shadow_cone(S,M)
    m,u=c.R*c.MOON_D/(2*M),c.R*D/(2*M)
    # Someśvara uses bhujā = vikṣepa and koṭi = relative travel.
    lon=delta(L-n['sun']-180)*60;beta=b*60
    sep=hypot(lon,beta)
    return dict(S=S,M=M,L=L,beta_deg=b,relative_arcmin=lon,latitude_arcmin=beta,
                shadow_length=length,shadow_diameter=D,moon_radius=m,umbra_radius=u,
                outer=sep-u-m,inner=sep-u+m,
                outer_radicand=(u+m)**2-beta**2,inner_radicand=(u-m)**2-beta**2)

def signed_cone(n,amp):
    """Existing finite cone, unsaturated exterior signed margin.

    This is a diagnostic representation of the same cone side, not an
    alternative source formula. At lunar phases the projection is onto
    the side; inside the solid the production point-distance is zero.
    """
    a=at(n,False,'full',amp);S,M=a['sun_distance'],a['moon_distance']
    e,b=map(radians,(delta(a['moon_longitude']-n['sun']),a['beta_deg']))
    x=-M*cos(b)*cos(e);h=M*hypot(cos(b)*sin(e),sin(b))
    q=(RS+RE)/S;z=(RS-RE)/S
    # Dot product along the outward normal to the exact tangent.
    p=h*sqrt(1-q*q)-q*x-RE-RM
    u=h*sqrt(1-z*z)+z*x-RE-RM
    # Inner boundary is not clamped; the previous code already does this.
    return dict(penumbra=p,outer=u,inner=u+2*RM,axis=h,x=x,
                beta=a['beta_deg'],S=S,M=M)

def cls(edges,extended=True):
    if edges['inner']['gap']<=0:return 'total'
    if edges['outer']['gap']<=0:return 'partial'
    if extended and edges.get('penumbra',{'gap':1})['gap']<=0:return 'penumbral'
    return 'none'

def trace_phase(cl,k,t,v,log):
    n=cl.state(t,'direct');A=second(n)['amplitude_yojana'];sol=k%2==0
    # Re-evaluate the full semantic path at phase, each minimum and each
    # actual contact, including the exact historical correction terms.
    places={'phase':t,'greatest':v['peak']}
    for edge,z in v['edges'].items():
        places[edge+'_min']=z['day']
        for a in ('first','last'):
            if a in z:places[edge+'_'+a]=z[a]
    probes={}
    for key,d in places.items():
        u=cl.state(d,'direct');saka,cor=cl.correction_terms(d)
        g=geometry(u,k,'full',A,'tangent');s=second(u);a=at(u,sol,'full',A)
        p=dict(day=d,exact_day=str(__import__('fractions').Fraction(d)),saka=saka,
               corrections_deg=list(map(float,cor)),state=u,second=s,
               first_node_argument_deg=delta(u['moon']-u['pata']),
               second_distance=a['moon_distance'],second_beta_deg=a['beta_deg'],
               shadow_diameter_yojana=a['shadow_diameter_yojana'],
               apparent_diameters_arcmin=a['disc_arcmin'],geometry=g)
        probes[key]=p;log('semantic_pipeline_checkpoint',k=k,checkpoint=key,**p)
    return probes

def native(log,only=None):
    before=frozen();sources=witnesses();counts=source_counts()
    log('source_boundary',sources=sources,counts=counts,before=before)
    base=Clock(counts);cl=FirstClock(counts,'full')
    lo,hi=(calendar_jd(x)-c.EPOCH_UT for x in (START,END));rows=[]
    with trace_calculations(log,label='all native phase roots and eclipse calculations',samples=1) as coverage:
        for k in range(int(lo/float(base.H))-2,int(hi/float(base.H))+3):
            ts,_=base.phase(k,'direct')
            if not lo<=ts<hi or only is not None and k not in only:continue
            angle=180*(k%2);centre=float(k*base.H)
            t=root(lambda d:get_gap(cl,d,angle,True),centre-1.5,centre+1.5)
            v=scan(cl,k,t,'full','tangent',True)
            A=second(cl.state(t,'direct'))['amplitude_yojana']
            p=trace_phase(cl,k,t,v,log)
            r=dict(k=k,angle=angle,day=t,kind=v['kind'],edges=v['edges'],peak=v['peak'],probes=p)
            if k%2:
                @lru_cache(None)
                def sig(d):return signed_cone(cl.state(d,'direct'),A)
                @lru_cache(None)
                def lit(d):return literal_state(cl.state(d,'direct'),A)
                @lru_cache(None)
                def strict(d):return literal_state(base.state(d,'direct'),0.,True)
                # Test every lunar phase, not just the four known failures.
                signed={e:edge_result(lambda d:sig(d)[e],t) for e in ('penumbra','outer','inner')}
                literal={e:edge_result(lambda d:lit(d)[e],t) for e in ('outer','inner')}
                ab={e:edge_result(lambda d:strict(d)[e],ts) for e in ('outer','inner')}
                for e,z in signed.items():
                    prod=v['edges'][e]
                    assert (z['gap']<=0)==(prod['gap']<=0)
                    if 'first' in z:
                        assert abs(z['first']-prod['first'])<1e-7 and abs(z['last']-prod['last'])<1e-7
                r.update(signed=signed,signed_kind=cls(signed),literal=literal,literal_kind=cls(literal,False),
                    strict=ab,strict_kind=cls(ab,False),strict_phase=ts,
                    at_phase_literal=lit(t),at_phase_strict=strict(ts),
                    signed_at_frozen_min={e:sig(z['day'])[e] for e,z in v['edges'].items()})
            rows.append(r);log('native_phase_summary',k=k,angle=angle,kind=r['kind'],
                edges=v['edges'],signed=r.get('signed'),literal=r.get('literal'),strict=r.get('strict'))
    assert len(rows)==(148 if only is None else len(only)) and frozen()==before
    return dict(rows=rows,sources=sources,counts=counts,frozen_sha256=before,
                coverage=dict(sorted(coverage.items())),constants_changed=False,baseline_changed=False,
                reference_before_prediction=False)

def compare(p,log):
    prev=json.loads((ROOT/'validation/first_sphuta.json').read_text())
    refs={r['k']:r for r in prev['comparisons']};old={r['k']:r['profiles']['full'] for r in prev['rows']}
    rows=[]
    for r in p['rows']:
        k=r['k'];ref=refs[k];q=old[k]
        assert r['kind']==q['kind'] and abs(r['day']-q['phase'])<1e-9
        assert all(abs(z['gap']-q['edges'][e]['gap'])<1e-7 for e,z in r['edges'].items())
        x=dict(k=k,date=ref['ut'][:10],period=ref['period'],id=ref['id'],expected=ref['expected'],
            baseline=r['kind'],phase_error_minutes=(r['day']-(calendar_jd(ref['ut'])-c.EPOCH_UT))*1440)
        if r['angle']:
            expected='none' if ref['expected']=='penumbral' else ref['expected']
            old_umb='none' if r['kind']=='penumbral' else r['kind']
            x.update(expected_umbral=expected,baseline_umbral=old_umb,signed=r['signed_kind'],
                     literal=r['literal_kind'],strict=r['strict_kind'],
                     margins={e:z['gap'] for e,z in r['edges'].items()},
                     signed_margins={e:z['gap'] for e,z in r['signed'].items()})
        rows.append(x);log('reference_comparison',**x)
    lunar=[x for x in rows if 'signed' in x];recent=[x for x in rows if x['period']=='recent']
    summary=dict(all_count=len(rows),baseline_matches=sum(x['baseline']==x['expected'] for x in rows),
        recent_count=len(recent),recent_matches=sum(x['baseline']==x['expected'] for x in recent),
        lunar_count=len(lunar),lunar_matches=sum(x['baseline']==x['expected'] for x in lunar),
        signed_matches=sum(x['signed']==x['expected'] for x in lunar),
        nasa_umbral_matches={v:sum(x[v]==x['expected_umbral'] for x in lunar)
                          for v in ('baseline_umbral','literal','strict')})
    cases=[x for x in rows if x['baseline']!=x['expected']]
    saturated=[];contact_deltas=[]
    for r in p['rows']:
        if not r['angle']:continue
        for e,z in r['signed'].items():
            a=r['edges'][e]
            if abs(z['gap']-a['gap'])>1e-6:
                saturated.append(dict(k=r['k'],edge=e,old_gap=a['gap'],signed_gap=z['gap'],
                    old_day=a['day'],signed_day=z['day'],shift_min=(z['day']-a['day'])*1440))
            if 'first' in z:
                contact_deltas.extend(abs(z[f]-a[f])*86400 for f in ('first','last'))
    summary.update(saturated_minima=len(saturated),max_saturated_shift_min=max((abs(x['shift_min']) for x in saturated),default=0),
                   max_contact_difference_sec=max(contact_deltas,default=0),contact_roots_checked=len(contact_deltas))
    log('pipeline_summary',summary=summary,unresolved=cases,diagnostic_saturation=saturated)
    return dict(comparisons=rows,summary=summary,cases=cases,saturated=saturated)

def source_contact_checks(p,log):
    """Recompute the actual IV.41–42 radicand and travel at each literal root."""
    cl=FirstClock(p['counts'],'full');base=Clock(p['counts']);out=[]
    for r in p['rows']:
        if not r['angle']:continue
        A=second(cl.state(r['day'],'direct'))['amplitude_yojana']
        for family,clock,amp,phase in [('literal',cl,A,r['day']),('strict',base,0.,r['strict_phase'])]:
            for e,z in r[family].items():
                for side in ('first','last'):
                    if side not in z:continue
                    d=z[side];x=literal_state(clock.state(d,'direct'),amp,family=='strict')
                    rad=x[e+'_radicand'];travel=x['relative_arcmin']
                    error=travel*travel-rad
                    assert rad>=0 and abs(error)<.002,(r['k'],family,e,side,error)
                    rec=dict(k=r['k'],family=family,edge=e,side=side,day=d,
                       radicand_arcmin_sq=rad,relative_travel_arcmin=travel,
                       closure_arcmin_sq=error,duration_since_phase_min=(d-phase)*1440,
                       latitude_arcmin=x['latitude_arcmin'],moon_radius=x['moon_radius'],
                       umbra_radius=x['umbra_radius'],shadow_diameter_yojana=x['shadow_diameter'])
                    out.append(rec);log('source_contact_closure',**rec)
    return dict(checks=out,count=len(out),
        max_closure_arcmin_sq=max((abs(x['closure_arcmin_sq']) for x in out),default=0.))

def run(log):
    from eclipse_backend_trace import backend_trace
    from eclipse_term_trace import native_terms,reference_terms
    p=native(log)
    p['source_contact_checks']=source_contact_checks(p,log)
    p['backend']=backend_trace(log)
    p['term_rows']=native_terms(log)
    p['term_prediction_sha256']=fingerprint(p['term_rows'])
    h=fingerprint(p);log('predictions_frozen',sha256=h)
    r=compare(p,log);r.update(reference_terms(p['term_rows'],log));assert fingerprint(p)==h
    return dict(**p,**r,predictions_sha256=h)

if __name__=='__main__':
    with investigation('eclipse_pipeline_trace',verses=['I.3–12','III.17–25','IV.3','IV.37–44','IV.48'],
        convention='Kali elapsed days, UT, signed yojana / arcminutes, frozen ABH_ROOT and historical combined',
        question='Trace each eclipse kernel, isolate solver/clearance vs source model; NASA comparison downstream') as log:
        d=run(log)
        print(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False))
