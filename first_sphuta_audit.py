"""First manda triangle + reference-plane audit, with unchanged canon.

The literal equal-radius construction and exact reference-plane embedding
are independently labelled geometry controls, not newly attested rules.
The native ledger is hashed before opening any reference or validation.
"""
import base64, gzip, hashlib, json, math, re
from functools import lru_cache
from statistics import mean
from aryabhatiya import calendar_jd, circle, delta
import canon as c
from diagnostics import investigation
from kali_state_audit import ROOT, Clock
from joint_sphuta_audit import frozen as previous_frozen, translate
from lunar_boundary_audit import source as previous_source
from lunar_projection_audit import ProjectionClock, govinda, govinda_inverse, manda, reduction, get_gap
from pattern_audit import QS, QM, SR, MR, R, jy, latitude
from evection_audit import at, second
from eclipse_residual_audit import scan
from obliquity_audit import geometry_vector, rotated_scan
from solar_manda_audit import START, END
from gola import root
from recent_eclipses import ut
from tithi_clock_audit import fingerprint

GRETIL='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'
PARAM='https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.'
SOURCES=[
 ['AB III.18–19; Bhāskara I 5395–5432','pratimaṇḍalabhūvivaram vyāsārdham','Equal radii, eccentric centre offset by epicycle radius; 31½° lunar circumference. Literal fixed offset isolated from iterative construction.',GRETIL],
 ['AB III.21; Bhāskara I 5493–5532','yāvat aviśeṣaḥ; vyāsārdham guṇakāraḥ, karṇaḥ bhāgahāraḥ','Repeat offset using current karṇa, then invert R times bhujā divided by settled karṇa. Use signed corrected koṭi for geometry; compare complementary inversion separately.',GRETIL],
 ['AB IV.3; Bhāskara I 6085–6114','sphuṭacandramasaḥ pātaḥ viśodhyate','Moving nodal diameter; subtract pāta from first corrected Moon, not mean Moon. The 4½° is from the ecliptic.',GRETIL],
 ['Bhaṭadīpikā III.18–21 (1906)','pratimaṇḍale ... sākṣādgrahaścarati','Equal-radius mean and eccentric circles; one manda correction for Sun and Moon. No new rate or distance.',PARAM+'3'],
 ['Bhaṭadīpikā IV.3 (1906)','sphuṭacandro yadāpamaṇḍalasthapātasamo bhavati','The corrected Moon is at the ecliptic when it reaches pāta; maximum latitude a quadrant from node. This is not an explicit modern inverse-plane equation.',PARAM+'4'],
 ['Bhaṭadīpikā I, commentary to AB I.8 (1906)','apamaṇḍalācchaśinaḥ paramavikṣepaḥ','Maximum lunar latitude 4½° from ecliptic; commentary numbering differs from Shukla. No statement to rescale that maximum as a mean-circle angle.',PARAM+'1'],
]
# All branches declared before reference use. The source triangle (bhuja)
# and its two numerical controls share the very same corrected triangle.
# Acyuta means retain the historical baseline's reduction, not an AB claim.
PROFILES={
 'full':('direct','direct','acyuta','historical'),
 'triangle_bhuja':('bhuja','bhuja','acyuta','historical'),
 'triangle_stable':('stable','stable','acyuta','historical'),
 'triangle_angle_control':('angle','angle','acyuta','historical'),
 'fixed_lunar':('direct','fixed','acyuta','historical'),
 'fixed_both':('fixed','fixed','acyuta','historical'),
 'source_ecliptic':('stable','stable','ecliptic','historical'),
 'plane_ecliptic':('direct','direct','ecliptic','plane'),
 'plane_orbit':('direct','direct','orbit','plane'),
 'triangle_plane_ecliptic':('stable','stable','ecliptic','plane'),
 'triangle_plane_orbit':('stable','stable','orbit','plane'),
 'fixed_plane_orbit':('fixed','fixed','orbit','plane'),
}
LABELS={
 'full':'Frozen historical combined',
 'triangle_bhuja':'III.21 settled bhujā inverse; Acyuta',
 'triangle_stable':'III.21 complementary inverse control; Acyuta',
 'triangle_angle_control':'III.21 exact triangle angle control; Acyuta',
 'fixed_lunar':'III.18–19 literal fixed lunar centre; Acyuta',
 'fixed_both':'III.18–19 literal fixed centres; Acyuta',
 'source_ecliptic':'III.21 stable triangle; first sphuṭa already ecliptic',
 'plane_ecliptic':'Direct manda; exact plane from ecliptic first longitude',
 'plane_orbit':'Direct manda; exact plane from orbital first longitude',
 'triangle_plane_ecliptic':'III.21 triangle + exact plane, ecliptic argument',
 'triangle_plane_orbit':'III.21 triangle + exact plane, orbital argument',
 'fixed_plane_orbit':'Fixed eccentric centres + exact plane rotation',
}

def frozen():
    h=previous_frozen()
    for p in ('joint_sphuta_audit.py','combined_audit.py','reverse_samskara_audit.py'):
        h[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    return h

def source():
    counts,w=previous_source()
    s=(ROOT/'index.html').read_text()
    data=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',s)[1])))
    lines='\n'.join(v[1] for v in data.values()).splitlines()
    for verse,a,b,cue in [('III.18–19',5395,5432,'pratimaṇḍalabhūvivaram vyāsārdham'),
                          ('III.21',5493,5532,'yāvat aviśeṣaḥ'),
                          ('III.21 inverse',5523,5532,'vyāsārdham guṇakāraḥ, karṇaḥ bhāgahāraḥ'),
                          ('IV.3',6085,6114,'sphuṭacandramasaḥ pātaḥ viśodhyate')]:
        text='\n'.join(lines[a-1:b]);assert cue in ' '.join(text.split()),(verse,cue)
        w.append(dict(verse=verse,start=a,end=b,cue=cue,sha256=hashlib.sha256(text.encode()).hexdigest()))
    return counts,w

def inverse_triangle(b,x,K,kind):
    """Recover the corrected direction, never the old mean quadrant."""
    def inv(y):return govinda_inverse(max(-R,min(R,y)))
    if kind=='angle':return math.degrees(math.atan2(b,x))
    if kind in ('stable','fixed') and abs(x)<abs(b):
        return math.copysign(90-inv(R*x/K),b)
    z=inv(R*b/K)
    return delta(z if x>=0 else 180-z)

def triangle(a,q,kind):
    # III.21: K=sqrt(B²+(C+qK)²); same positive solution as prior manda.
    B,C=govinda(a),govinda(90-a);q=float(q)
    e,K=manda(a,q,govinda,govinda_inverse)
    if kind=='fixed':
        # Literal III.18–19: centre displacement qR, not qK.
        X=C+q*R;K=math.hypot(B,X)
    else:X=C+q*K
    if kind!='direct':e=delta(inverse_triangle(B,X,K,kind)-a)
    return e,K,B,X

def plane_coords(lon,node,mode):
    """Exact geometric witnesses, not additional Sanskrit algorithms.

    If lon already ecliptic, inverse the inclined-plane equation.
    Otherwise rotate the orbit-circle coordinate once into ecliptic frame.
    """
    u=math.radians(delta(lon-node));i=math.radians(c.INCL[1])
    if mode=='ecliptic':
        b=math.atan(math.tan(i)*math.sin(u))
        return lon,math.degrees(b)
    x,y,z=math.cos(u),math.cos(i)*math.sin(u),math.sin(i)*math.sin(u)
    return circle(node+math.degrees(math.atan2(y,x))),math.degrees(math.atan2(z,math.hypot(x,y)))

def plane_residual(lon,beta,node):
    # Signed projection onto the unit normal to the inclined great circle.
    u,b,i=map(math.radians,(delta(lon-node),beta,c.INCL[1]))
    return math.sin(b)*math.cos(i)-math.cos(b)*math.sin(u)*math.sin(i)

class FirstClock(ProjectionClock):
    def __init__(self,counts,name):
        super().__init__(counts,'both');self.profile=name
    @lru_cache(maxsize=32768)
    def state(self,t,mode):
        n=super().state(t,mode).copy()
        s,m,frame,geom=PROFILES[self.profile]
        for body,q,rad,kind in (('sun',QS,SR,s),('moon',QM,MR,m)):
            e,K,B,X=triangle(n[body+'_anomaly'],q,kind)
            n.update({body+'_manda':e,body:circle(n[body+'_mean']+e),body+'_distance':float(rad)*K/R,
                      body+'_bhuja':B,body+'_koti':X,body+'_karna':K})
        n['moon_orbit_longitude']=n['moon']
        n['projection_deg']=0.
        if frame=='acyuta':
            n['projection_deg']=reduction(n,'acyuta')
            n['moon']=circle(n['moon']+n['projection_deg'])
        if geom=='plane':
            n['moon'],n['first_beta']=plane_coords(n['moon'],n['pata'],frame)
            n['projection_deg']=delta(n['moon']-n['moon_orbit_longitude'])
        else:n['first_beta']=latitude(n['moon']-n['pata'],'inverse')
        n['plane_normal']=plane_residual(n['moon'],n['first_beta'],n['pata'])
        return n

def state_summary(n,profile,phase_amp):
    if PROFILES[profile][3]=='plane':
        A=jy(90-delta(n['sun']-n['mandocca']))/2
        v=translate(n,n['first_beta'],A)
        b2,M2,S2,L2=v['beta'],v['M'],v['S'],v['moon']
        zerr=v['second_z']-v['first_z']
    else:
        v=at(n,False,'full',phase_amp)
        b2,M2,S2,L2=v['beta_deg'],v['moon_distance'],v['sun_distance'],v['moon_longitude']
        zerr=M2*math.sin(math.radians(b2))-n['moon_distance']*math.sin(math.radians(n['first_beta']))
    return dict(sun_mean=n['sun_mean'],moon_mean=n['moon_mean'],pata=n['pata'],mandocca=n['mandocca'],
        sun_anomaly=n['sun_anomaly'],moon_anomaly=n['moon_anomaly'],sun_manda=n['sun_manda'],moon_manda=n['moon_manda'],
        sun=n['sun'],first_moon=n['moon'],orbit_moon=n['moon_orbit_longitude'],projection_deg=n['projection_deg'],
        first_sun_karna=n['sun_distance'],first_moon_karna=n['moon_distance'],first_beta=n['first_beta'],
        second_moon=L2,second_sun_karna=S2,second_moon_karna=M2,second_beta=b2,
        plane_normal_height=n['moon_distance']*n['plane_normal'],height_transfer_error=zerr,
        moon_triangle_koti=n['moon_koti'],moon_triangle_bhuja=n['moon_bhuja'])

def grid(log):
    result={}
    for body,q in [('sun',QS),('moon',QM)]:
        rows=[];q=float(q)
        for j in range(2881):
            a=j/8
            p={kind:triangle(a,q,kind) for kind in ('direct','bhuja','stable','angle','fixed')}
            e,K,B,X=p['direct'];C=govinda(90-a)
            k=R;steps=0
            for _ in range(64):
                h=math.hypot(B,C+q*k);steps+=1
                if abs(h-k)<1e-10:break
                k=h
            assert steps<64
            # Triangle direction error against exact rotation of its two
            # tabulated legs. Distinguish inversion from the model itself.
            rows.append(dict(a=a,steps=steps,karna_closure=abs(h-K),
                      direct_bhuja=abs(delta(p['bhuja'][0]-e))*60,
                      direct_stable=abs(delta(p['stable'][0]-e))*60,
                      direct_angle=abs(delta(p['angle'][0]-e))*60,
                      stable_angle=abs(delta(p['stable'][0]-p['angle'][0]))*60,
                      fixed_angle=abs(delta(p['fixed'][0]-e))*60,
                      fixed_karna=abs(p['fixed'][1]-K)))
        result[body]=dict(samples=len(rows),max_steps=max(r['steps'] for r in rows),
            max_iterative_closure=max(r['karna_closure'] for r in rows),
            maxima={k:max(rows,key=lambda r:r[k]) for k in ('direct_bhuja','direct_stable','direct_angle','stable_angle','fixed_angle','fixed_karna')},
            apsis=[dict(a=a,scaled=triangle(a,q,'direct')[1],fixed=triangle(a,q,'fixed')[1]) for a in (0,180)])
        log('native_triangle_grid',body=body,**result[body])
    for frame in ('ecliptic','orbit'):
        z=[abs(plane_residual(*plane_coords(a,17,frame),17)) for a in range(360)]
        assert max(z)<1e-14
    return result

def native(log,only=None):
    before=frozen();counts,w=source();log('source_boundary',counts=counts,witnesses=w,later_sources=SOURCES)
    g=grid(log);base=Clock(counts);clocks={p:FirstClock(counts,p) for p in PROFILES}
    lo,hi=(calendar_jd(x)-c.EPOCH_UT for x in (START,END));rows=[]
    for k in range(int(lo/float(base.H))-2,int(hi/float(base.H))+3):
        t0,_=base.phase(k,'direct')
        if not lo<=t0<hi or only is not None and k not in only:continue
        angle=180*(k%2);center=float(k*base.H);profiles={}
        for name,cl in clocks.items():
            t=root(lambda d:get_gap(cl,d,angle,True),center-1.5,center+1.5)
            n=cl.state(t,'direct');amp=second(n)['amplitude_yojana']
            if PROFILES[name][3]=='plane':
                @lru_cache(None)
                def vec(d):
                    x=cl.state(d,'direct')
                    a=jy(90-delta(x['sun']-x['mandocca']))/2
                    v=translate(x,x['first_beta'],a)
                    return geometry_vector(v['S'],v['M'],x['sun'],v['moon'],v['beta'],k,0)
                phase=root(lambda d:delta(translate(cl.state(d,'direct'),cl.state(d,'direct')['first_beta'],
                    jy(90-delta(cl.state(d,'direct')['sun']-cl.state(d,'direct')['mandocca']))/2)['moon']-
                    cl.state(d,'direct')['sun']-angle),center-1.5,center+1.5)
                assert abs(phase-t)<1e-7
                v=rotated_scan(vec,k,t)
            else:v=scan(cl,k,t,'full','tangent',True)
            phase=state_summary(n,name,amp)
            edges={e:dict(z,state=state_summary(cl.state(z['day'],'direct'),name,amp)) for e,z in v['edges'].items()}
            profiles[name]=dict(kind=v['kind'],phase=t,peak=v['peak'],state=phase,edges=edges)
        row=dict(k=k,angle=angle,profiles=profiles)
        rows.append(row);log('native_first_sphuta',**row)
    assert len(rows)==(148 if only is None else len(only)) and frozen()==before
    return dict(rows=rows,counts=counts,witnesses=w,later_sources=SOURCES,grid=g,frozen_sha256=before,
        constants_changed=False,controls_installed=False,reference_before_predictions=False)

def compare(p,log):
    prev=json.loads((ROOT/'validation/joint_sphuta.json').read_text())
    refs={r['k']:r for r in prev['comparisons']};rows=[];bad=[]
    for q in p['rows']:
        ref=refs[q['k']];v=q['profiles'];old=v['full']
        assert old['kind']==ref['kinds']['full']
        row=dict(k=q['k'],angle=q['angle'],ut=ref['ut'],id=ref['id'],period=ref['period'],expected=ref['expected'],
             kinds={n:s['kind'] for n,s in v.items()},
             phase_delta_min={n:(s['phase']-old['phase'])*1440 for n,s in v.items()},
             gaps={n:{e:r['gap'] for e,r in s['edges'].items()} for n,s in v.items()})
        rows.append(row);log('reference_compare',**row)
        if old['kind']!=ref['expected']:
            edge='penumbra' if ref['expected']=='none' else 'outer'
            bad.append(dict(**row,edge=edge,edge_states={n:s['edges'][edge]['state'] for n,s in v.items()}))
            log('remaining_boundary',**bad[-1])
    summary={}
    for n in PROFILES:
        def acc(r):return r['kinds'][n]==r['expected']
        repaired=[r['ut'][:10] for r in rows if r['kinds']['full']!=r['expected'] and acc(r)]
        regressions=[dict(date=r['ut'][:10],expected=r['expected'],predicted=r['kinds'][n]) for r in rows if r['kinds']['full']==r['expected'] and not acc(r)]
        states=[q['profiles'][n]['state'] for q in p['rows']]
        summary[n]=dict(all_matches=sum(acc(r) for r in rows),solar_matches=sum(acc(r) for r in rows if not r['angle']),
               lunar_matches=sum(acc(r) for r in rows if r['angle']),recent_matches=sum(acc(r) for r in rows if r['period']=='recent'),
               repaired=repaired,regressions=regressions,max_phase_shift_min=max(abs(r['phase_delta_min'][n]) for r in rows),
               max_plane_normal_height=max(abs(s['plane_normal_height']) for s in states),
               max_latitude_transfer_closure=max(abs(s['height_transfer_error']) for s in states))
    result=dict(summary=summary,comparisons=rows,cases=bad)
    log('comparison_summary',summary=summary)
    return result

def plane_bound(log):
    """Exact maximum difference of the two ideal latitude arguments.
    This is NOT a bound on the full inherited table or moving phase.
    """
    i=math.radians(c.INCL[1]);a=math.sin(i)**2
    u=2*(1-a)/(3*(1-a)+math.sqrt(9*(1-a)**2+4*a*(1-a)))
    v=math.sqrt(u);angle=math.atan(math.tan(i)*v)-math.asin(math.sin(i)*v)
    assert 0<u<1 and abs(a*u*u+3*(1-a)*u-(1-a))<1e-14
    out=dict(inclination_deg=c.INCL[1],arg_deg=math.degrees(math.asin(v)),
        max_difference_arcmin=math.degrees(angle)*60,
        ideal_karna_upper=float(MR)/(1-float(QM)),
        ideal_height_difference_upper=float(MR)/(1-float(QM))*angle,
        proof='At fixed argument s=sin u, differentiate atan(tan i*s)-asin(sin i*s); positive stationary root of a*w²+3(1-a)*w-(1-a)=0, a=sin² i, w=s². Both endpoints are zero. Height bound uses exact ideal circle, not the tabulated state.')
    log('ideal_reference_plane_bound',**out)
    return out

def reference_residuals(p,comparisons,log):
    """Post-freeze NASA timing, duration and matched-contact checks."""
    detail=json.loads((ROOT/'evidence/nasa_eclipse_residual_contacts.json').read_text())['events']
    rows=[]
    for n,ref in zip(p['rows'],comparisons,strict=True):
        assert n['k']==ref['k']
        day=calendar_jd(ref['ut'])-c.EPOCH_UT
        ev=detail.get(ref['id']);r=dict(k=n['k'],date=ref['ut'],id=ref['id'],period=ref['period'],profiles={})
        for name,v in n['profiles'].items():
            x=dict(phase_error_min=(v['phase']-day)*1440)
            if ev:
                peak=calendar_jd(ev['td'])-c.EPOCH_UT-ev['dt']/86400
                x['peak_error_min']=(v['peak']-peak)*1440
                if n['angle']:
                    x['duration_error_min']={e:v['edges'][e].get('duration',0.)-ev['duration'][e] for e in ('penumbra','outer','inner')}
                    x['contact_error_min']={}
                    for e,labels in [('penumbra',('P1','P4')),('outer',('U1','U4')),('inner',('U2','U3'))]:
                        if 'first' not in v['edges'][e] or not all(z in ev.get('contacts',{}) for z in labels):continue
                        for label,key in zip(labels,('first','last')):
                            d=calendar_jd(ev['date']+'T'+ev['contacts'][label])-c.EPOCH_UT
                            d=min((d-1,d,d+1),key=lambda y:abs(y-peak))
                            x['contact_error_min'][label]=(v['edges'][e][key]-d)*1440
            r['profiles'][name]=x
        rows.append(r);log('reference_timing_duration',**r)
    summary={}
    def stat(vals):return mean(vals) if vals else None
    for period in ('all','recent'):
        rr=[r for r in rows if period=='all' or r['period']=='recent'];s={}
        for name in PROFILES:
            v=[r['profiles'][name] for r in rr];errs=[x['phase_error_min'] for x in v]
            dur=[x['duration_error_min'] for x in v if 'duration_error_min' in x]
            co=[a for x in v for a in x.get('contact_error_min',{}).values()]
            peaks=[x['peak_error_min'] for x in v if 'peak_error_min' in x]
            s[name]=dict(phases=len(v),phase_mae_min=mean(map(abs,errs)),phase_bias_min=mean(errs),
                phase_range_min=[min(errs),max(errs)],peaks=len(peaks),peak_mae_min=stat(list(map(abs,peaks))),
                lunar_events=len(dur),duration_mae_min={e:stat([abs(x[e]) for x in dur]) for e in ('penumbra','outer','inner')},
                contacts=len(co),matched_contact_mae_min=stat(list(map(abs,co))))
        summary[period]=s
    log('reference_timing_summary',summary=summary)
    return dict(rows=rows,summary=summary,reference='NASA quarter phases from reviewed phase register; catalogue greatest converted TD to UT by published delta-T; historical contact-detail subset only. Missing predicted contact edges carry zero duration; contact timing MAE only matched edges, so counts must be shown.')

def run(log):
    p=native(log);h=fingerprint(p);log('predictions_frozen',sha256=h)
    v=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
    return dict(**p,**v,predictions_sha256=h,profiles=LABELS,profile_definitions=PROFILES,plane_bound=plane_bound(log),timing=reference_residuals(p,v['comparisons'],log))

if __name__=='__main__':
    with investigation('first_sphuta_reference_circle',verses=['1.8','1.10','3.17','3.18','3.19','3.21','4.3','4.38','4.40'],
        question='Does the first manda triangle and coherent reference circle resolve the four remaining lunar boundaries?',
        units='days from frozen Kali epoch; degrees, arcminutes, jyā units, yojana; no observer; NASA reference after native hash') as log:
        print(json.dumps(run(log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
