"""Joint first/second sphuta, karna and nodal-plane audit.

No deployed predictor changes. Later source branches and exact geometric
witnesses are separately labelled. All predictions hash before reference.
"""
import json, math, hashlib
from functools import lru_cache
from statistics import mean
from aryabhatiya import calendar_jd,circle,delta
import canon as c
from diagnostics import investigation
from kali_state_audit import ROOT,Clock
from lunar_boundary_audit import source,frozen as previous_frozen
from lunar_projection_audit import ProjectionClock,govinda,govinda_inverse,MR
from pattern_audit import jy,aj,latitude
from eclipse_residual_audit import scan,RE,RM,RS
from obliquity_audit import geometry_vector,rotated_scan
from evection_audit import second
from solar_manda_audit import START,END
from gola import root
from recent_eclipses import ut
from tithi_clock_audit import fingerprint

TS4='https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/07/'
TS8=TS4.replace('/07/','/08/')
MB='https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/'
SOURCES=[
 ['TS IV.12–14; Yuktidīpikā 25–37 (lines 346–360)','इन्दूच्चोनार्ककोटिज्यादल','Common displacement along solar/shadow direction; radial sign at conjunction/opposition. Exact 3D translation is a geometric witness, not a newly attested formula.',TS4],
 ['TS IV.15–17; Laghuvivṛti (658–663)','द्वितीयस्फुटकर्ण','Second Sun/Moon distances in angular diameters and shadow taper; retain AB dimensions.',TS4],
 ['TS IV.18–19; Yuktidīpikā 61–67 (1033–1040)','पठितो ग्रहवृत्ते चेत्','Two explicitly conditional latitude conventions: prescribed on manda circumference (true longitude), or on planet circle (mean longitude and inverse karṇa). Not interchangeable without a source convention.',TS4],
 ['Yuktidīpikā IV.159–163 (2715–2763)','भगोलस्थं हि सर्वत्र','Use ecliptic first longitude for nodal argument before second sphuṭa. Apparent gati scaled from first by distance ratio.',TS4],
 ['TS VIII.1–3; Yuktidīpikā (3917–3919)','चन्द्रोच्चविरहितस्फुटार्ककोटिज्यार्धेन','Half solar-minus-lunar-apsis koṭijyā gives radial and transverse components; combine signed components before deriving longitude.',TS8],
 ['TS VIII.6–7; commentary (4143–4149)','द्वितीयस्फुटं विना','Subtract pāta from first sphuṭa, use maximum latitude times jyā/R, then multiply by first karṇa and divide by second.',TS8],
 ['MB IV.22 Govindasvāmin','गच्छद्यातेत्यादिना','Use the existing higher-order interpolation consistently with the same knots and inverse throughout the composed computation.',MB],
]
PROFILES={
 'full': 'Frozen historical combined profile',
 'uniform_inverse': 'Govinda interpolation throughout; inherited inverse latitude',
 'uniform_literal': 'Govinda throughout; literal TS direct latitude',
 'vector_inverse': 'Exact common-origin translation; inherited latitude',
 'vector_literal': 'Exact common-origin translation; literal TS latitude',
 'vector_uniform': 'Uniform Govinda + exact common-origin translation + literal latitude',
 'orbit_argument_control': 'Inclined orbit argument before Acyuta reduction (geometry control)',
 'mean_circle_conditional': 'YD IV.65 conditional mean-circle latitude convention (not established for AB)',
 'second_argument_negative': 'Second longitude minus pāta (contrary to TS VIII.6–7; negative control)',
}
UNIFORM={'uniform_inverse','uniform_literal','vector_uniform'}
VECTOR={'vector_inverse','vector_literal','vector_uniform','orbit_argument_control','mean_circle_conditional'}
LITERAL={'uniform_literal','vector_literal','vector_uniform'}

def frozen():
    d=previous_frozen()
    for f in ('lunar_boundary_audit.py','lunar_projection_audit.py','evection_audit.py','obliquity_audit.py','eclipse_residual_audit.py','canon.py'):
        d[f]=hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
    return d

class UniformClock(ProjectionClock):
    """Keep all source numerals, original knots, and interpolation algorithm."""
    @lru_cache(maxsize=32768)
    def state(self,t,mode):
        n=super().state(t,mode).copy()
        F=delta(n['moon_orbit_longitude']-n['pata']);I=c.INCL[1]
        beta=govinda_inverse(govinda(I)*govinda(F)/c.R)
        y=govinda(F)*govinda(90-F)*(c.R-govinda(90-I))/(c.R*govinda(90-beta))
        n['projection_deg']=-govinda_inverse(y)
        n['moon']=circle(n['moon_orbit_longitude']+n['projection_deg'])
        return n

def translate(n,beta,A):
    """Common displacement along solar unit vector in solar-centred axes.
    No geographical site. The transverse y,z coordinates do not change.
    Inverse longitude/latitude are derived from the same 3-vector.
    """
    K1=n['moon_distance'];S1=n['sun_distance']
    D,b=map(math.radians,(delta(n['moon']-n['sun']),beta))
    x=K1*math.cos(b)*math.cos(D);y=K1*math.cos(b)*math.sin(D);z=K1*math.sin(b)
    K2=math.sqrt((x+A)**2+y*y+z*z)
    lon=circle(n['sun']+math.degrees(math.atan2(y,x+A)))
    lat=math.degrees(math.atan2(z,math.hypot(x+A,y)))
    D2,b2=map(math.radians,(delta(lon-n['sun']),lat))
    h1=math.hypot(y,z);h2=K2*math.hypot(math.cos(b2)*math.sin(D2),math.sin(b2))
    z2=K2*math.sin(b2)
    assert abs(h2-h1)<1e-7 and abs(z2-z)<1e-7
    return dict(S=S1+A,M=K2,moon=lon,beta=lat,amplitude=A,first_height=h1,
        second_height=h2,first_z=z,second_z=z2,x1=x,x2=x+A)

def terms(n,profile,phase_A):
    J,inv=(govinda,govinda_inverse) if profile in UNIFORM else (jy,aj)
    I=c.INCL[1];R=c.R;K1=n['moon_distance'];D=delta(n['moon']-n['sun'])
    A=J(90-delta(n['sun']-n['mandocca']))/2
    B=A*J(D)/R;C=A*J(90-D)/R;K2=math.hypot(K1+C,B)
    corr=-R*B/(60*K2)
    u=delta(n['moon']-n['pata'])
    if profile=='orbit_argument_control':u=delta(n['moon_orbit_longitude']-n['pata'])
    if profile=='second_argument_negative':u=delta(n['moon']+corr-n['pata'])
    if profile=='mean_circle_conditional':
        u=delta(n['moon_mean']-n['pata'])
        # YD 65–66: mean argument when prescribed inclination belongs to
        # the planet circle; first angle is scaled by mean/first karna.
        b1=I*J(u)/R*float(MR)/K1
    elif profile in LITERAL:b1=I*J(u)/R
    else:b1=inv(J(I)*J(u)/R)
    if profile in VECTOR:
        out=translate(n,b1,A)
    else:
        out=dict(S=n['sun_distance']+phase_A,M=K2,moon=circle(n['moon']+corr),
            beta=b1*K1/K2,amplitude=A)
    out.update(first_moon=n['moon'],first_sun=n['sun'],node=n['pata'],argument=u,
        first_beta=b1,K1=K1,S1=n['sun_distance'],B=B,C=C,planar_K2=K2,
        planar_correction_deg=corr,second_correction_deg=delta(out['moon']-n['moon']))
    return out

def translation_bound(n,beta,k,edge):
    """All allowed amplitudes [-R/2,R/2] at a fixed first state.
    Signed clearance is monotonic there; certify derivative sign by bound.
    This deliberately permits more than the transmitted A, not a fit.
    """
    assert k%2 and edge in ('penumbra','outer')
    a,b=-c.R/2,c.R/2
    q0=translate(n,beta,0);h=q0['first_height'];x=-q0['x1'];S=n['sun_distance']
    C=RS+RE if edge=='penumbra' else RS-RE;s=-1 if edge=='penumbra' else 1
    assert x+b>0 and S+a>C
    # dg/dA = h*C² / ((S+A)^3 sqrt(1-q²)) - s*C*(S+x)/(S+A)^2.
    # For umbra, the bound on the positive term guarantees decreasing.
    assert h*C/((S+a)*math.sqrt(1-(C/(S+a))**2)) < S+x
    def gap(A):
        q=C/(S+A);v=h*math.sqrt(1-q*q)+s*q*(x-A)-RE-RM
        # Check the signed side expression against the existing solid cone.
        t=translate(n,beta,A);g=geometry_vector(t['S'],t['M'],n['sun'],t['moon'],t['beta'],k,0)['gaps'][edge]
        assert abs(max(-RM,v)-g)<1e-7
        return v
    lo,hi=gap(a),gap(b);best=max(lo,hi)
    actual=jy(90-delta(n['sun']-n['mandocca']))/2
    # Endpoint test is conservative even for real A not equal to endpoints.
    assert abs(actual)<=c.R/2+1e-9
    tangency=root(gap,a,b) if lo*hi<0 else None
    return dict(edge=edge,first_height=h,first_axial=x,source_amplitude=actual,
        range_yojana=[a,b],source_gap=gap(actual),gap_at_min_amplitude=lo,
        gap_at_max_amplitude=hi,best_possible_gap=best,
        tangency_amplitude_if_in_range=tangency,obstruction=best<0,
        derivative_sign='increasing' if s==-1 else 'decreasing')

def native(log):
    before=frozen();counts,w=source();log('source_boundary',counts=counts,witnesses=w,later_sources=SOURCES)
    cl=Clock(counts);clock=ProjectionClock(counts,'both');uniform=UniformClock(counts,'both')
    a,b=(calendar_jd(x)-c.EPOCH_UT for x in (START,END));rows=[]
    for k in range(int(a/float(cl.H))-2,int(b/float(cl.H))+3):
        t0,_=cl.phase(k,'direct')
        if not a<=t0<b:continue
        angle=180*(k%2);center=float(k*cl.H)
        t=root(lambda x:delta(clock.state(x,'direct')['moon']-clock.state(x,'direct')['sun']-angle+
            second(clock.state(x,'direct'))['longitude_correction_deg']),center-1.5,center+1.5)
        baseline=scan(clock,k,t,'full','tangent',True)
        profiles={'full':dict(kind=baseline['kind'],phase=t,peak=baseline['peak'],edges=baseline['edges'])}
        # Compute exact phase and all contact brackets under each fixed profile.
        for name in PROFILES:
            if name=='full':continue
            clk=uniform if name in UNIFORM else clock
            J=govinda if name in UNIFORM else jy
            first=root(lambda x:delta(clk.state(x,'direct')['moon']-clk.state(x,'direct')['sun']-angle),center-1.5,center+1.5)
            s=clk.state(first,'direct');amp=J(90-delta(s['sun']-s['mandocca']))/2
            @lru_cache(None)
            def state(d):return terms(clk.state(d,'direct'),name,amp)
            def phasegap(d):r=state(d);return delta(r['moon']-r['first_sun']-angle)
            phase=root(phasegap,center-1.5,center+1.5)
            assert abs(phase-first)<1e-7
            def vector(d):
                r=state(d);return geometry_vector(r['S'],r['M'],r['first_sun'],r['moon'],r['beta'],k,0)
            v=rotated_scan(vector,k,phase)
            # Record phase and relevant edge witnesses; all states evaluated in same profile.
            times={phase,v['peak'],*(r['day'] for r in v['edges'].values())}
            checks=[dict(day=d,**state(d)) for d in sorted(times)]
            v.update(phase=phase,first_phase=first,phase_shift_seconds=(phase-first)*86400,
                     state_at_phase=state(phase),geometry_witnesses=checks)
            profiles[name]=v
        inv={}
        if k%2:
            for edge in ('penumbra','outer'):
                d=baseline['edges'][edge]['day'];n=clock.state(d,'direct')
                beta=latitude(n['moon']-n['pata'],'inverse')
                # Both baseline and literal first latitude: exact translation
                # amplitude bounds under either convention.
                inv[edge]=dict(day=d,ut=ut(d),baseline_gap=baseline['edges'][edge]['gap'],
                    inherited=translation_bound(n,beta,k,edge),
                    literal=translation_bound(n,c.INCL[1]*jy(n['moon']-n['pata'])/c.R,k,edge))
        row=dict(k=k,angle=angle,day=t,ut=ut(t),profiles=profiles,bounds=inv)
        rows.append(row);log('native_joint_sphuta',**row)
    assert len(rows)==148 and frozen()==before
    vec=[v for r in rows for k,p in r['profiles'].items() if k in VECTOR for v in p['geometry_witnesses']]
    return dict(rows=rows,witnesses=w,later_sources=SOURCES,counts=counts,frozen_sha256=before,
        max_transverse_closure=max(abs(v['second_height']-v['first_height']) for v in vec),
        max_z_closure=max(abs(v['second_z']-v['first_z']) for v in vec),vector_witnesses=len(vec),
        constants_changed=False,controls_installed=False,reference_before_predictions=False)

def compare(p,log):
    prior=json.loads((ROOT/'validation/obliquity.json').read_text())
    refs={r['k']:r for r in prior['phase_comparison']}
    rows=[]
    for r in p['rows']:
        ref=refs[r['k']]
        assert r['profiles']['full']['kind']==ref['kind']
        row=dict(k=r['k'],ut=ref['ut'],id=ref['id'],angle=r['angle'],period=ref['period'],expected=ref['expected'],
            kinds={n:v['kind'] for n,v in r['profiles'].items()},
            phase_delta_min={n:(v['phase']-r['day'])*1440 for n,v in r['profiles'].items()},
            edges={n:{e:z['gap'] for e,z in v['edges'].items()} for n,v in r['profiles'].items()})
        rows.append(row);log('reference_compare',**row)
    summary={}
    for name in PROFILES:
        def matches(rs):return sum(r['kinds'][name]==r['expected'] for r in rs)
        summary[name]=dict(all_matches=matches(rows),lunar_matches=matches([r for r in rows if r['angle']]),
            solar_matches=matches([r for r in rows if not r['angle']]),recent_matches=matches([r for r in rows if r['period']=='recent']),
            repaired=sum(r['kinds']['full']!=r['expected']==r['kinds'][name] for r in rows),
            regressed=sum(r['kinds']['full']==r['expected']!=r['kinds'][name] for r in rows),
            max_phase_shift_min=max(abs(r['phase_delta_min'][name]) for r in rows))
    lookup={r['k']:r for r in p['rows']};bad=[]
    for r in rows:
        if r['kinds']['full']==r['expected']:continue
        edge='penumbra' if r['expected']=='none' else 'outer'
        v=lookup[r['k']]['bounds'][edge]
        item=dict(**r,edge=edge,amplitude_bounds=v,profile_gap_changes={n:r['edges'][n][edge]-v['baseline_gap'] for n in PROFILES})
        bad.append(item);log('unresolved_joint_boundary',**item)
    out=dict(summary=summary,comparisons=rows,cases=bad,
        all_obstructions_inherited=sum(r['amplitude_bounds']['inherited']['obstruction'] for r in bad),
        all_obstructions_literal=sum(r['amplitude_bounds']['literal']['obstruction'] for r in bad))
    log('comparison_summary',summary=summary,cases=bad,obstructions=[out['all_obstructions_inherited'],out['all_obstructions_literal']])
    return out

def run(log):
    p=native(log);h=fingerprint(p);log('predictions_frozen',sha256=h)
    q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
    return dict(**p,**q,predictions_sha256=h,profiles=PROFILES)

if __name__=='__main__':
    with investigation('joint_sphuta_karna_pata_viksepa',verses=['4.3','4.34','4.38','4.39','4.40','4.41','4.42','4.48'],
        question='Can source-supported joint sphuta and karna geometry close four lunar discrepancies without constant changes?',
        units='native days, yojana, degrees, arcminutes; reference only after native hash; Earth-centre no site') as log:
        print(json.dumps(run(log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
