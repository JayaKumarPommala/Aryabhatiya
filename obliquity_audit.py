"""Frozen apakrama / lunar orbital-plane investigation.

Predict in the established ecliptic frame before reading reference files.
Exact vector rotations and synthetic meridian inversions are *diagnostics*,
not new predictive formulas. Modern precession functions are comparison only.
"""
from fractions import Fraction as F
from functools import lru_cache
from statistics import mean
from math import sin,cos,asin,acos,atan2,pi,radians,degrees,sqrt,hypot
import base64,gzip,re,hashlib,json
import canon as c
from aryabhatiya import calendar_jd,circle,delta,jya,arc
from diagnostics import investigation
from kali_state_audit import Clock,ROOT,source_counts,SOURCE_SHA
from lunar_projection_audit import ProjectionClock,get_gap
from eclipse_residual_audit import scan,geometry,bounds,cone_parameters,cone_distance,RE,RM,RS
from evection_audit import at,second
from gola import root
from pata_audit import minimize
from pattern_audit import latitude
from solar_manda_audit import frozen as previous_frozen,START,END
from recent_eclipses import ut
from tithi_clock_audit import fingerprint

GRETIL='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'
NIL='https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_golapAdaH_saTIkaH/'
PARAM='https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya%21paramesvara%2Asingh1906.1.6'
SURYA='https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya%21suryadeva.1.8'
SOURCES=[
 ['I.8; Bhāskara, 809–837','bha caturviṃśatiḥ; ardhonapañcabhāgāḥ','24° maximum ecliptic declination, distinct from 4½° deviation of lunar circle north or south of ecliptic.',GRETIL],
 ['I.8; Parameśvara (Singh 1906, I.6), Sūryadeva','paramāpakrama ityarthaḥ; apakramaḥ apayānam','Greatest separation of equator and ecliptic; both commentaries distinguish latitude. No secular solar obliquity rule identified.',PARAM],
 ['I.4–5; Bhāskara, 548–556, 630–643','pātasya vilomā; pātasya ṣaḍrāśayaḥ','Retrograde node; six signs at Kali origin (lunar apogee three).',GRETIL],
 ['IV.2–3; Bhāskara, 6066–6114','vikṣepāpakramamaṇḍalayoḥ saṃyogaḥ','The node is the intersection of distinct great circles. Shadow opposite Sun. Commentary describes signed declination/latitude sum and difference in its spherical construction.',GRETIL],
 ['IV.30; Someśvara, 6843–6849','paramāpakramajyā caturviṃśatibhāgajyā 1397','1397 is the interpolated jyā of the same 24°, not an independent precision measurement.',GRETIL],
 ['IV.35–36; Someśvara, 6965–6986','vikṣepaḥ tātkālikaḥ ... apakramaḥ ca paramāpakramaḥ','Akṣa/ayana dṛkkarma is for rising/setting, explicitly not noon or midnight. Not a global eclipse longitude correction.',GRETIL],
 ['IV.46; Nīlakaṇṭha, extended Gola discussion, online lines 740–759','चन्द्रस्य प्रतिक्षणं परमापक्रमभेदेऽपि सायनपातात्','Lunar maximum equatorial declination varies with tropical node; pole-circle construction and signed jyā products. True longitude belongs to the ecliptic.',NIL],
 ['IV.46; Nīlakaṇṭha, online line 828','भगोलस्य अयनचलनवशात् ... विक्षेपः सर्वदापि नियत एव','Distinguishes changing stellar declination under ayana motion from fixed latitude in that construction. Not a solar-obliquity secular rate.',NIL],
 ['IV.48; Someśvara, 7240–7252','dinārdhacchāyayā krāntim ... vikṣepaḥ','Eclipse-chord inversion and an alternative meridian-shadow subtraction. Test synthetic ordinary declination difference; no observer or observation used.',GRETIL],
 ['I.8; Sūryadeva Yajvan','bha caturviṃśatiḥ; apakramaḥ apayānam','24° north/south from equatorial circle; nodal latitude has its own direction.',SURYA],
]
WITNESSES=[(818,837,'bha caturviṃśatiḥ'),(548,556,'pātasya vilomā'),(636,642,'pātasya ṣaḍrāśayaḥ'),
           (6066,6084,'arkāt maṇḍalārdhe'),(6085,6114,'vikṣepāpakramamaṇḍalayoḥ saṃyogaḥ'),
           (6843,6849,'caturviṃśatibhāgajyā 1397'),(6965,6986,'na madhyāhnārdharātrayoḥ'),
           (7240,7252,'dinārdhacchāyayā krāntim')]
EPS=c.OBLIQUITY
INC=c.INCL[1]

def frozen():
    d=previous_frozen()
    for f in ('solar_manda_audit.py','gola.py','aryabhatiya.py','canon.py','lunar_projection_audit.py'):
        d[f]=hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
    return d

def source_boundary():
    counts=source_counts()
    page=(ROOT/'index.html').read_text()
    payload=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',page)[1])))
    ll='\n'.join(v[1] for v in payload.values()).splitlines()
    rows=[]
    for a,b,cue in WITNESSES:
        s='\n'.join(ll[a-1:b])
        assert cue in s,(a,cue)
        rows.append(dict(start=a,end=b,cue=cue,sha256=hashlib.sha256(s.encode()).hexdigest()))
    assert EPS==24 and INC==4.5 and counts['pata']==-232226
    assert jya(EPS)==1397 and arc(1397)==24
    cl=Clock(counts);day499=F(3600*cl.D,cl.s)
    return counts,dict(verses=rows,commentary_sha256=SOURCE_SHA,commentary_lines=len(ll),
       obliquity_deg=EPS,inclination_deg=INC,solar_jya=jya(EPS),inverse_table_deg=arc(1397),
       modern_inverse_of_table_deg=degrees(asin(1397/c.R)),
       node_revs=counts['pata'],node_period_days=str(F(cl.D,-cl.p)),
       node_period_days_float=float(F(cl.D,-cl.p)),kali_node=float(cl.angle(0,cl.p)),
       checkpoint_node=float(cl.angle(day499,cl.p)),checkpoint_days=str(day499),
       no_secular_solar_rule_found_in_passages=True)

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return sqrt(dot(a,a))
def scale(a,k):return tuple(x*k for x in a)
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def xyz(l,b):
    l,b=map(radians,(l,b));return (cos(b)*cos(l),cos(b)*sin(l),sin(b))
def rot(p,eps):
    # Change axes for both bodies; does not change physical configuration.
    e=radians(eps);x,y,z=p
    return (x,cos(e)*y-sin(e)*z,sin(e)*y+cos(e)*z)
def lonlat(v):return (circle(degrees(atan2(v[1],v[0]))),degrees(atan2(v[2],hypot(v[0],v[1]))))
def decl_difference(l,b):
    d=lonlat(rot(xyz(l,b),EPS))[1];d0=lonlat(rot(xyz(l,0),EPS))[1]
    return d,d0,d-d0

def pole(n,table):
    # Nilakantha IV.46: centre height A, signed nodal koti B,
    # transverse nodal bahu C; root-sum-square gives the maximum jyā.
    if table:
        A=jya(EPS)*jya(90-INC)/c.R
        B=jya(90-EPS)*jya(INC)*jya(90-n)/c.R**2
        C=jya(INC)*jya(n)/c.R
        K=hypot(A+B,C)
        return arc(K),arc(c.R*C/K),A,B,C,K
    e,i,o=map(radians,(EPS,INC,n))
    A=sin(e)*cos(i);B=cos(e)*sin(i)*cos(o);C=sin(i)*sin(o)
    K=hypot(A+B,C);return degrees(asin(K)),degrees(atan2(C,A+B)),A,B,C,K

def grid(log):
    rows=[];roundtrip=0;max_decl_diff=0;max_node=0;max_pole=0
    for n in range(361):
        # Independent great-circle normal calculation.
        e,i,o=map(radians,(EPS,INC,n))
        normal=(sin(i)*sin(o),-sin(i)*cos(o),cos(i))
        actual=degrees(acos(max(-1,min(1,rot(normal,EPS)[2]))))
        ep,shift,*_=pole(n,False);tab,ts,A,B,C,K=pole(n,True)
        max_pole=max(max_pole,abs(actual-ep))
        rr=dict(node=n,exact_max_declination_deg=ep,table_max_declination_deg=tab,
                exact_orbit_phase_offset_deg=shift,table_phase_offset_deg=ts,
                table_A=A,table_B=B,table_C=C,table_K=K)
        rows.append(rr)
        log('nodal_pole',**rr)
        for u in range(0,360,5):
            # Native 4½° fixed-circle witness; not a replacement state.
            u0=radians(u)
            p=(cos(o)*cos(u0)-sin(o)*cos(i)*sin(u0),
               sin(o)*cos(u0)+cos(o)*cos(i)*sin(u0),sin(i)*sin(u0))
            l,b=lonlat(p);q=rot(p,EPS);back=rot(q,-EPS)
            roundtrip=max(roundtrip,norm(sub(p,back)))
            d0,d1,diff=decl_difference(l,b)
            max_decl_diff=max(max_decl_diff,abs(diff-b)*60)
            # Exact nodal normal dot product independently certifies inclined circle.
            max_node=max(max_node,abs(dot(p,normal)))
    assert max_pole<1e-10 and roundtrip<1e-14 and max_node<1e-14
    out=dict(rows=rows,samples=361*72,exact_min=min(r['exact_max_declination_deg'] for r in rows),
         exact_max=max(r['exact_max_declination_deg'] for r in rows),
         max_table_difference_arcmin=max(abs(r['table_max_declination_deg']-r['exact_max_declination_deg'])*60 for r in rows),
         max_orbit_phase_offset_deg=max(abs(r['exact_orbit_phase_offset_deg']) for r in rows),
         max_declination_subtraction_error_arcmin=max_decl_diff,
         max_vector_roundtrip=roundtrip,max_pole_closure_deg=max_pole,max_plane_dot=max_node)
    log('grid_complete',**{k:v for k,v in out.items() if k!='rows'})
    return out

def geometry_vector(S,M,sun,moon,b,k,eps=EPS,subtract_decl=False):
    # Exact rotation of native vectors, or explicitly invalid meridian-control
    # beta. All cone dimensions, original lengths and contacts remain unchanged.
    if subtract_decl:b=decl_difference(moon,b)[2]
    sv=rot(xyz(sun,0),eps);mv=rot(xyz(moon,b),eps)
    xm=M*dot(sv,mv);h0=M*norm(cross(sv,mv))
    if k%2==0:
        d=hypot(S-xm,h0);x=(S*xm-M*M)/d;h=S*h0/d
        r,sk=cone_parameters(RM,RS,d,False,'tangent');pr,pk=cone_parameters(RM,RS,d,True,'tangent')
        return dict(axis=h,x=x,apex=r/sk,beta=b,gaps={q:cone_distance(x,h,pr if q=='penumbra' else r,pk if q=='penumbra' else sk,q)-RE for q in ('penumbra','umbra','antumbra')})
    x=-xm;h=h0
    r,sk=cone_parameters(RE,RS,S,False,'tangent');pr,pk=cone_parameters(RE,RS,S,True,'tangent')
    w=r-sk*x
    return dict(axis=h,x=x,beta=b,gaps=dict(penumbra=cone_distance(x,h,pr,pk,'penumbra')-RM,
                 outer=cone_distance(x,h,r,sk,'umbra')-RM,inner=RM-min(x,(w-h)/sqrt(1+sk*sk))))

def rotated_scan(vector,k,t):
    """Repeat finite-cone minima and contact brackets in the rotated frame."""
    @lru_cache(None)
    def q(d):return vector(d)
    edges={e:bounds(lambda d:q(d)['gaps'][e],t) for e in q(t)['gaps']}
    _,peak=minimize(lambda d:q(d)['axis'],t)
    if k%2:
        kind='total' if edges['inner']['gap']<=0 else 'partial' if edges['outer']['gap']<=0 else 'penumbral' if edges['penumbra']['gap']<=0 else 'none'
    else:
        u,v=edges['umbra']['gap']<=0,edges['antumbra']['gap']<=0
        kind='none' if edges['penumbra']['gap']>0 else 'both' if u and v else 'total' if u else 'annular' if v else 'partial'
        if kind=='both':
            center=bounds(lambda d:q(d)['axis']-RE,t)
            if 'first' in center:
                lo,hi=center['first'],center['last']
                def z(d):
                    r=q(d);return r['x']-sqrt(max(0.,RE*RE-r['axis']**2))-r['apex']
                vals=[z(lo+(hi-lo)*i/64) for i in range(65)]
                if min(vals)<0<max(vals):kind='hybrid'
    return dict(kind=kind,edges=edges,peak=peak)

def epoch_schedule():
    for y in [-3101,*range(-3000,401,200),499,*range(600,2001,200),2026]:
        start=(c.EPOCH_UT if y==-3101 else calendar_jd('499-03-21T12:00:00') if y==499 else
               calendar_jd('2026-12-29T12:00:00')-360 if y==2026 else calendar_jd(f'{y}-01-01T12:00:00'))
        yield y,[start+24*i for i in range(16)]

def native(log):
    before=frozen();counts,boundary=source_boundary();log('source_boundary',**boundary)
    gg=grid(log);cl=Clock(counts);clock=ProjectionClock(counts,'both')
    a,b=(calendar_jd(x)-c.EPOCH_UT for x in (START,END));rows=[]
    for k in range(int(a/float(cl.H))-2,int(b/float(cl.H))+3):
        t0,_=cl.phase(k,'direct')
        if not a<=t0<b:continue
        angle=180*(k%2);center=float(k*cl.H)
        t=root(lambda x:get_gap(clock,x,angle,True),center-1.5,center+1.5)
        baseline=scan(clock,k,t,'full','tangent',True)
        amp=second(clock.state(t,'direct'))['amplitude_yojana']
        @lru_cache(None)
        def state(d):
            n=clock.state(d,'direct');v=at(n,k%2==0,'full',amp)
            return n,v
        def vector(d,eps=EPS,naive=False,override=None):
            n,v=state(d);return geometry_vector(v['sun_distance'],v['moon_distance'],n['sun'],v['moon_longitude'],
                v['beta_deg'] if override is None else override,k,eps,naive)
        # All baseline minima/contact endpoints, phase, greatest and hybrid sign crossings.
        times={t,baseline['peak']}
        for v in baseline['edges'].values():times.update(v[q] for q in ('day','first','last') if q in v)
        if baseline['hybrid']:times.update(baseline['hybrid']['crossings'])
        worst=0;checks=[]
        for d in sorted(times):
            n,v=state(d);g0=geometry(n,k,'full',amp,'tangent')
            g1=vector(d);g2=vector(d,0) # unrotated native frame, not changed physical epsilon
            err=max(abs(g0['axis']-g1['axis']),abs(g1['axis']-g2['axis']),
                *(abs(g0['gaps'][q]-g1['gaps'][q]) for q in g0['gaps']),
                *(abs(g1['gaps'][q]-g2['gaps'][q]) for q in g0['gaps']))
            worst=max(worst,err)
            checks.append(dict(day=d,axis=g0['axis'],gaps=g0['gaps'],max_rotation_error_yojana=err))
        assert worst<1e-8
        rotcheck=rotated_scan(vector,k,t)
        assert rotcheck['kind']==baseline['kind']
        shifts=[]
        for edge,br in baseline['edges'].items():
            rr=rotcheck['edges'][edge]
            assert ('first' in br)==('first' in rr)
            for key in ('first','last'):
                if key in br:shifts.append(abs(rr[key]-br[key])*86400)
        rotcheck['max_contact_shift_seconds']=max(shifts,default=0.)
        assert rotcheck['max_contact_shift_seconds']<.1
        n,v=state(t);dmoon,declip,diff=decl_difference(v['moon_longitude'],v['beta_deg'])
        r=dict(k=k,angle=angle,day=t,ut=ut(t),kind=baseline['kind'],peak=baseline['peak'],sun=n['sun'],
               moon=v['moon_longitude'],pata=n['pata'],beta_arcmin=v['beta_deg']*60,
               declination_moon_deg=dmoon,declination_ecliptic_deg=declip,
               meridian_difference_arcmin=diff*60,meridian_error_arcmin=(diff-v['beta_deg'])*60,
               edges=baseline['edges'],rotated=rotcheck,max_rotation_error_yojana=worst,rotation_checks=len(checks))
        if k%2:
            inv={};naive={}
            for edge in ('penumbra','outer','inner'):
                d=baseline['edges'][edge]['day'];nn,vv=state(d);beta=vv['beta_deg']
                # Minimum-edge geometry at frozen instant. Required |beta| for
                # a tangency; not propagated to any clock. No reference conditioning.
                f=lambda z:vector(d,override=z)['gaps'][edge]
                if f(0)*f(10)<=0:
                    target=root(f,0,10)
                    inv[edge]=dict(day=d,baseline_gap_yojana=baseline['edges'][edge]['gap'],
                        beta_arcmin=beta*60,target_abs_beta_arcmin=target*60,
                        increase_abs_beta_to_boundary_arcmin=(target-abs(beta))*60,
                        sun_deg=nn['sun'],node_deg=nn['pata'],moon_deg=vv['moon_longitude'])
                else:inv[edge]=dict(day=d,baseline_gap_yojana=baseline['edges'][edge]['gap'],target_abs_beta_arcmin=None)
                val,when=minimize(lambda d:vector(d,naive=True)['gaps'][edge],t)
                naive[edge]=dict(gap=val,day=when)
            r.update(boundaries=inv,meridian_control_edges=naive,
                     meridian_control_kind='total' if naive['inner']['gap']<=0 else 'partial' if naive['outer']['gap']<=0 else 'penumbral' if naive['penumbra']['gap']<=0 else 'none')
        rows.append(r);log('phase_native',**r,rotation_witnesses=checks)
    assert len(rows)==148 and sum(bool(r['angle']) for r in rows)==74
    epochs=[]
    for year,jds in epoch_schedule():
        ss=[]
        for jd in jds:
            d=jd-c.EPOCH_UT;n=cl.state(d,'direct')
            # Strict root clock, original vikshepa and true nodal argument.
            beta=latitude(n['moon']-n['pata'],'inverse')
            v=dict(jd=jd,sun=n['sun'],moon=n['moon'],pata=n['pata'],beta_deg=beta,
                   maximum_lunar_declination_deg=pole(n['pata'],False)[0])
            ss.append(v);log('native_epoch',year=year,**v)
        epochs.append(dict(year=year,samples=ss))
    assert before==frozen()
    # Predeclared independent epoch-search interval (astronomical year numbering),
    # NOT a condition in the native planetary model.
    return dict(sources=SOURCES,boundary=boundary,grid=gg,rows=rows,epochs=epochs,
                year_scan=[-5000,2026],frozen_sha256=before,constants_changed=False,
                controls_installed=False,reference_before_predictions=False)

# Downstream only. Vondrák, Capitaine, Wallace 2011, Eq. 10/Table 3
# (the printed paper has -110e-9 T^3, confirmed visually).
VCW=((409.90,753.872780,-1704.720302),(396.15,-247.805823,-862.308358),
     (537.22,379.471484,447.832178),(402.90,-53.880558,-889.571909),
     (417.15,-90.109153,190.402846),(288.92,-353.600190,-56.564991),
     (4043.00,-63.115353,-296.222622),(306.00,-28.248187,-75.859952),
     (277.00,17.703387,67.473503),(203.00,38.911307,3.014055))
LASKAR=(84381.448,-4680.93,-1.55,1999.25,-51.38,-249.67,-39.05,7.12,27.87,5.79,2.45)
def vcw(y):
    T=(y-2000)/100
    return (84028.206305+.3624445*T-.00004039*T*T-110e-9*T**3+
            sum(A*cos(2*pi*T/P)+B*sin(2*pi*T/P) for P,A,B in VCW))/3600
def laskar(y):
    U=(y-2000)/10000
    return sum(v*U**i for i,v in enumerate(LASKAR))/3600

def stats(xs):return dict(mean=mean(xs),mae=mean(map(abs,xs)),min=min(xs),max=max(xs))
def compare(p,log):
    from drift_audit import reference
    # no file from evidence/validation touched before native hash.
    assert abs(vcw(2000)-84381.406/3600)<1e-6
    chronology=[];models={'laskar':laskar,'vcw':vcw};a,b=p['year_scan']
    def crossings(fn,target):
        out=[]
        for y in range(a,b):
            if (fn(y)-target)*(fn(y+1)-target)<=0:out.append(root(lambda t:fn(t)-target,y,y+1))
        return out
    for name,fn in models.items():
        whole=[y for y in range(a,b+1) if abs(fn(y)-24)<=.5]
        one=[y for y in range(a,b+1) if abs(fn(y)-24)<=1/120]
        res=dict(model=name,exact_crossings=crossings(fn,24),degree_rounding_years=[min(whole),max(whole)],
            degree_rounding_count=len(whole),minute_rounding_years=[min(one),max(one)],minute_rounding_count=len(one),
            kali_error_arcmin=(fn(-3101)-24)*60,year499_error_arcmin=(fn(499)-24)*60,
            kali_matches_whole_degree=-3101 in whole,kali_matches_nearest_minute=-3101 in one)
        chronology.append(res);log('reference_epoch_search',**res)
    epoch_refs=[]
    ev=json.loads((ROOT/'evidence/de441_drift.json').read_text());assert ev['model']=='DE441'
    for w in p['epochs']:
        rr=[];y=w['year']
        for v in w['samples']:
            raw=min(ev['rows'],key=lambda r:abs(r[0]-v['jd']));assert abs(raw[0]-v['jd'])<2e-8
            ref=reference(raw)
            r=dict(jd=v['jd'],pata_sun_residual_deg=delta(delta(v['pata']-v['sun'])-delta(ref['node']-ref['sun'])),
                   moon_sun_residual_deg=delta(delta(v['moon']-v['sun'])-delta(ref['moon']-ref['sun'])),
                   native_beta_deg=v['beta_deg'],reference_beta_deg=ref['moon_beta'],reference_inclination_deg=ref['incl'])
            r['beta_residual_arcmin']=(r['native_beta_deg']-r['reference_beta_deg'])*60
            rr.append(r);log('reference_epoch_plane',year=y,**r)
        # Annual epoch arguments (year fractions unnecessary for rounded comparison);
        # BCE -3101 astronomical = 3102 BCE.
        e=dict(year=y,count=len(rr),laskar_deg=laskar(y),vcw_deg=vcw(y),
               laskar_offset_arcmin=(laskar(y)-24)*60,vcw_offset_arcmin=(vcw(y)-24)*60,
               **{k:stats([r[k] for r in rr]) for k in ('pata_sun_residual_deg','moon_sun_residual_deg','beta_residual_arcmin','reference_inclination_deg')})
        epoch_refs.append(e);log('epoch_reference_summary',**e)
    qs=json.loads((ROOT/'evidence/nasa_quarter_phases_2021_26.json').read_text())['phases']
    syz=[r for r in qs if r['angle']%180==0]
    previous=json.loads((ROOT/'validation/solar_manda.json').read_text())
    prev={r['k']:r for r in previous['phase_comparison']}
    comp=[]
    for q,r in zip(syz,p['rows'],strict=True):
        old=prev[r['k']];day=calendar_jd(q['ut'])-c.EPOCH_UT
        assert q['ut']==old['ut'] and q['angle']==r['angle'] and r['kind']==old['kinds']['combined']
        err=(r['day']-day)*1440;assert abs(err-old['errors_min']['combined'])<1e-5
        z=dict(k=r['k'],ut=q['ut'],period=old['period'],id=old['id'],angle=r['angle'],
            expected=old['expected'],kind=r['kind'],rotated_kind=r['rotated']['kind'],timing_min=err,
            meridian_control_kind=r.get('meridian_control_kind',r['kind']),
            meridian_error_arcmin=r['meridian_error_arcmin'],beta_arcmin=r['beta_arcmin'],
            sun=r['sun'],pata=r['pata'],max_rotation_error_yojana=r['max_rotation_error_yojana'],
            max_contact_shift_seconds=r['rotated']['max_contact_shift_seconds'],
            native_equinox_distance_deg=min(abs(delta(r['sun'])),abs(delta(r['sun']-180))))
        if r['angle']:z['boundaries']=r['boundaries']
        comp.append(z);log('reference_phase_compare',**z)
    summary={}
    for name in ('all','recent'):
        rows=[r for r in comp if name=='all' or r['period']=='recent'];lunar=[r for r in rows if r['angle']]
        summary[name]=dict(count=len(rows),lunar_count=len(lunar),baseline_matches=sum(r['kind']==r['expected'] for r in rows),
          rotated_matches=sum(r['rotated_kind']==r['expected'] for r in rows),
          lunar_meridian_control_matches=sum(r['meridian_control_kind']==r['expected'] for r in lunar),
          lunar_baseline_matches=sum(r['kind']==r['expected'] for r in lunar),
          lunar_meridian_control_changes=sum(r['meridian_control_kind']!=r['kind'] for r in lunar),
          lunar_meridian_error_arcmin=stats([r['meridian_error_arcmin'] for r in lunar]),
          timing_mae_min=mean(abs(r['timing_min']) for r in rows))
    unresolved=[r for r in comp if r['kind']!=r['expected']]
    assert len(unresolved)==4 and all(r['angle'] for r in unresolved)
    # Descriptive predeclared 30-degree sectors in the native longitude convention.
    # No physical season dating or model modification; all lunar controls counted.
    lunar=[r for r in comp if r['angle']]
    near=[r for r in lunar if r['native_equinox_distance_deg']<=30]
    pattern=dict(sector_half_width_deg=30,total_lunar=len(lunar),near_count=len(near),
        near_mismatches=sum(r['kind']!=r['expected'] for r in near),
        outside_mismatches=sum(r['kind']!=r['expected'] for r in lunar if r not in near),
        caveat='Native longitude sectors only, not independently dated tropical seasons. Descriptive, not a fitted correction.')
    log('season_pattern',**pattern)
    return dict(chronology=chronology,epoch_reference=epoch_refs,phase_comparison=comp,summary=summary,
                unresolved=unresolved,season_pattern=pattern,max_contact_shift_seconds=max(r['max_contact_shift_seconds'] for r in comp),max_rotation_error_yojana=max(r['max_rotation_error_yojana'] for r in comp),
                rotation_checks=sum(r['rotation_checks'] for r in p['rows']),
                reference_caveat='Modern mean obliquity chronology is a consistency test, not native dating; osculating node references use the same-clock ecliptic plane and common-origin-invariant differences. No observer or reference initialization.')

if __name__=='__main__':
    with investigation('obliquity_apakrama_frozen',verses=['1.4','1.5','1.8','4.2','4.3','4.30','4.35','4.36','4.38','4.39','4.40','4.46','4.48'],
        question='Can the source obliquity and nodal plane explain BCE chronology or the remaining lunar discrepancies?',
        units='native elapsed civil days, degrees, arcminutes, yojana, jyā; no observer; reference UT only downstream') as log:
        p=native(log);h=fingerprint(p);log('predictions_frozen',sha256=h)
        q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
        log('comparison_summary',summary=q['summary'],chronology=q['chronology'],unresolved=q['unresolved'],max_rotation_error_yojana=q['max_rotation_error_yojana'])
        print(json.dumps(dict(p,**q,predictions_sha256=h),ensure_ascii=False,allow_nan=False,separators=(',',':')))
