"""TS IV.12–18 and VIII.1–7: the second sphuṭa, isolated from ABH_ROOT.

The printed later rule is tested as a separate source-derived investigation.
No replacements for Arya's counts, epoch, epicycles, diameters, jyā or nodes.
The global solar cone remains a labelled observer-free geometric extension.
"""
import hashlib
import json
import math
from collections import Counter
from functools import lru_cache
from statistics import mean

import canon as c
from aryabhatiya import calendar_jd, delta, circle
from combined_audit import digest
from diagnostics import investigation
from gola import root
from intersection_audit import cone_geometry, kind
from kali_state_audit import ROOT, source_counts
from nilakantha_audit import MBClock, nil_rate, spherical
from pattern_audit import jy, latitude, MR, QM
from pata_audit import minimize
from recent_eclipses import ut
from season_clock_audit import AUDIT_PERIODS

BASE='https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/'
TS8='https://ganita.souravkulkarni.com/tantrasangraha/content/chapter_08.html'
LV='https://archive.org/details/tantrasangrahagargayanilakanthasomastuvanlaghuvruttisankarwariersuranandkunjanpi_688_g'
WITNESSES=[
 ('TS VIII.1–3; Laghuvivṛti, TSS188 pp.142–143','चन्द्रोच्चविरहितस्फुटार्ककोटिज्यार्धेन','Half the cosine-jyā of true Sun minus lunar apsis; multiply separately by the difference-angle sine and cosine, divide by R. Numerical correction in yojanas.',BASE+'08/'),
 ('VIII.1–3; Laghuvivṛti','अयनैक्ये धनं कुर्यात्','Add the signed radial component in matching half-circles; square both components to find the second distance. Subtract the signed transverse component after conversion to arcminutes.',BASE+'08/'),
 ('VIII.4–5; Laghuvivṛti','प्रथमस्फुटसिद्ध','The first corrected zodiacal Moon governs tithi, nakṣatra and yoga; the second is for sight, eclipse and lunar horns. The rate shortcut is based on the second distance.',BASE+'08/'),
 ('IV.12–14, Laghuvivṛti and Yuktidīpikā','उच्चोनशशिकोटिज्यादलं','At parva add signed half koṭijyā of Moon minus apsis to Moon distance. Sun uses the same sign at conjunction and reverse at opposition; both distances enter apparent diameters.',BASE+'07/'),
 ('IV.14–17 and commentary','स्वभूम्यन्तरकर्णेन','Angular diameter varies inversely with the second distance. Earth-shadow diameter follows the same similar-triangle construction with new distances, original diameters.',BASE+'07/'),
 ('VIII.6–7, Laghuvivṛti and Yuktidīpikā','द्वितीयस्फुटं विना','Subtract pāta from the FIRST true Moon and scale its latitude by first distance divided by second distance. No double correction of nodal argument.',BASE+'08/'),
 ('IV, Yuktidīpikā 159–163','भगोलस्थं हि सर्वत्र पातेन्द्रन्तरमिष्यते','The nodal difference belongs to the zodiacal first longitude. The apparent rate is scaled from the zodiacal rate by the distance ratio.',BASE+'07/'),
]
PROFILES={
 'baseline':(False,False,False,False,'table'),
 'longitude_only':(True,False,False,False,'table'),
 'moon_distance':(False,True,False,False,'table'),
 'both_distances':(False,True,True,False,'table'),
 'scaled_latitude':(False,True,True,True,'table'),
 'full':(True,True,True,True,'table'),
 'literal_latitude':(True,True,True,'linear','table'),
 'exact_jya_control':(True,True,True,True,'exact'),
}

def j_exact(a):return c.R*math.sin(math.radians(a))

def second(n,mode='table'):
    """Signed reading of VIII.1–3; explicit transfer to frozen first distance.

    D = longitude Moon−Sun, U = Sun−lunar apsis.
    A = half koṭi(U) in yojana, C = A koṭi(D)/R, B = A jyā(D)/R.
    K2 = hypot(K1+C, B), second longitude minus R B/K2 arcmin.
    The literal verses use the numeric jyā-to-yojana scale, not a fitted amplitude.
    """
    J=jy if mode=='table' else j_exact
    D=delta(n['moon']-n['sun']);U=delta(n['sun']-n['mandocca'])
    A=J(90-U)/2
    B=A*J(D)/c.R;C=A*J(90-D)/c.R
    m=n['moon_distance'];K=math.hypot(m+C,B)
    e=-c.R*B/K/60
    # VIII.4 literal karṇabhukti; ratio-scaled prior gati is separately logged.
    mrate=360*c.MOON/c.DAYS*10*c.R/K
    return dict(elong_deg=D,sun_apsis_deg=U,amplitude_yojana=A,
                transverse_yojana=B,radial_yojana=C,moon_first=m,moon_second=K,
                longitude_correction_deg=e,moon_second_rate_deg_day=mrate,
                distance_ratio=m/K)

def phase_bound():
    """Global sign-preservation bound for table and exact trig.

    max slope of both J functions, or greater, in jyā units per degree.
    The table's vector norm >= J(45); the manda triangle implies K>=norm/(1+q).
    This yields a conservative positive lower bound on all second distances.
    Therefore |longitude correction| < |first phase gap| for nonzero gap.
    """
    slope=max(max(c.DIFF)/c.STEP,c.R*math.pi/180)
    lower_first=float(MR)*jy(45)/c.R/(1+float(QM))
    lower_second=lower_first-c.R/2
    coefficient=slope*c.R/2/60/lower_second
    assert 0<coefficient<1
    return dict(jya_slope_bound=slope,first_distance_lower_bound=lower_first,
                second_distance_lower_bound=lower_second,phase_ratio_bound=coefficient)

def phase_gap(n,k,mode):
    return delta(n['moon']-n['sun']-180*(k%2)+second(n,mode)['longitude_correction_deg'])

def at(n,solar,profile,phase_amplitude):
    lon,moon,sun,lat,jmode=PROFILES[profile]
    q=second(n,jmode)
    # IV.12–14 speaks explicitly at parva: hold the source-defined solar
    # increment at that phase during the contact window. No arbitrary fit.
    # The lunar part has a continuous VIII.1–3 expression.
    S=n['sun_distance']+(phase_amplitude if sun else 0)
    M=q['moon_second'] if moon else n['moon_distance']
    arg=n['moon']-n['pata']
    b0=float(c.INCL[1])*jy(arg)/c.R if lat=='linear' else latitude(arg,'inverse')
    b=b0*q['distance_ratio'] if lat else b0
    e=q['longitude_correction_deg'] if lon else 0.
    L=S*c.EARTH_D/(c.SUN_D-c.EARTH_D)
    g=cone_geometry(S,M,delta(n['moon']+e-n['sun']),b,solar)
    return dict(sun_distance=S,moon_distance=M,latitude_before_scale_deg=b0,beta_deg=b,
                node_argument_deg=delta(arg),moon_longitude=circle(n['moon']+e),
                longitude_correction_deg=e,shadow_diameter_yojana=c.EARTH_D*(L-M)/L,
                disc_arcmin=dict(sun=c.R*c.SUN_D/S,moon=c.R*c.MOON_D/M,
                                 shadow=c.R*c.EARTH_D*(L-M)/L/M),
                cone=g)

def search(clock,k,t,name,amp):
    solar=k%2==0
    @lru_cache(None)
    def q(d):return at(clock.state(d,'direct'),solar,name,amp)
    centre=q(t);minima={}
    for edge in centre['cone']['gaps']:
        value,d=minimize(lambda x:q(x)['cone']['gaps'][edge],t)
        p=dict(gap=value,day=d,shift_min=(d-t)*1440)
        if not solar and value<0:
            a=root(lambda x:q(x)['cone']['gaps'][edge],t-.35,d)
            b=root(lambda x:q(x)['cone']['gaps'][edge],d,t+.35)
            p.update(first_day=a,last_day=b,duration_min=(b-a)*1440)
        minima[edge]=p
    return dict(kind=kind({v:x['gap'] for v,x in minima.items()},solar),
                at_phase=centre,minima=minima)

def angular_search(clock,k,t,profile,amp,geom):
    """IV.21 contact chord, with spherical separation as geometric control.
    Solar classification remains the previously reviewed site-free cone.
    """
    @lru_cache(None)
    def q(d):
        n=clock.state(d,'direct');a=at(n,False,profile,amp)
        x=delta(a['moon_longitude']-n['sun']-180);b=a['beta_deg']
        sep=math.hypot(x,b)*60 if geom=='planar' else spherical(x,b)
        sizes=a['disc_arcmin']
        return dict(outer=sep-(sizes['shadow']+sizes['moon'])/2,
                    inner=sep-(sizes['shadow']-sizes['moon'])/2)
    minima={}
    for edge in ('outer','inner'):
        gap,d=minimize(lambda x:q(x)[edge],t)
        v=dict(gap=gap,day=d)
        if gap<0:
            a=root(lambda x:q(x)[edge],t-.35,d)
            b=root(lambda x:q(x)[edge],d,t+.35)
            v.update(first_day=a,last_day=b,duration_min=(b-a)*1440)
        minima[edge]=v
    return dict(kind=kind({e:v['gap'] for e,v in minima.items()},False),minima=minima)

def native(clock,log):
    z=phase_bound();log('analytic_phase_bound',**z);periods={}
    for period,(start,end) in AUDIT_PERIODS.items():
        lo,hi=(calendar_jd(v)-c.EPOCH_UT for v in (start,end))
        ks=[k for k in range(int(lo/float(clock.H))-1,int(hi/float(clock.H))+2)
            if lo<=clock.phase(k,'direct')[0]<hi]
        rows=[]
        for k in ks:
            t,err=clock.phase(k,'direct');n=clock.state(t,'direct');solar=k%2==0
            effects={m:second(n,m) for m in ('table','exact')}
            for m,q in effects.items():
                # Test IV.12–14 phase-simplified formula independently.
                J=jy if m=='table' else j_exact
                U=delta(n['moon']-n['mandocca'])
                radial=J(90-U)/2
                solar_radial=radial if solar else -radial
                corrected=root(lambda x:phase_gap(clock.state(x,'direct'),k,m),t-.35,t+.35)
                # Representative samples at first and last quarters around
                # each phase, as well as the intermediate eclipse window.
                samples=[]
                for off in (-float(clock.H)/2,-.35,-.1,0,.1,.35,float(clock.H)/2):
                    d=t+off;x=clock.state(d,'direct');v=second(x,m)
                    gap=delta(x['moon']-x['sun']-180*(k%2))
                    assert abs(v['longitude_correction_deg'])<=z['phase_ratio_bound']*abs(gap)+1e-10
                    samples.append(dict(offset_day=off,first_gap_deg=gap,**v))
                q.update(phase_day=corrected,phase_shift_s=(corrected-t)*86400,
                         phase_gap_deg=phase_gap(n,k,m),iv_moon_radial_yojana=radial,
                         iv_sun_radial_yojana=solar_radial,
                         iv_moon_distance_delta=q['moon_second']-(n['moon_distance']+radial),
                         iv_solar_amplitude_delta=q['amplitude_yojana']-solar_radial,
                         scaled_prior_moon_rate_deg_day=nil_rate(n)[1]*q['distance_ratio'],
                         samples=samples)
            profiles={m:search(clock,k,t,m,effects[spec[-1]]['iv_sun_radial_yojana'])
                      for m,spec in PROFILES.items()}
            angular={}
            if not solar:
                for m in ('baseline','full','literal_latitude','exact_jya_control'):
                    amp=effects[PROFILES[m][-1]]['iv_sun_radial_yojana']
                    angular[m]={g:angular_search(clock,k,t,m,amp,g) for g in ('planar','spherical')}
            r=dict(k=k,body='SE' if solar else 'LE',day=t,ut=ut(t),phase_error_deg=err,
                state=n,effects=effects,profiles=profiles,angular=angular)
            log('native_phase',period=period,**r);rows.append(r)
        periods[period]=rows
    return periods

def compare(periods,log):
    cases=[];summaries={}
    durations=json.loads((ROOT/'evidence/nasa_umbral_durations.json').read_text())
    durations.update(json.loads((ROOT/'evidence/nasa_lunar_contacts_transfer.json').read_text())['events'])
    for period,rows in periods.items():
        data=json.loads((ROOT/('evidence/nasa_'+period+'.json')).read_text())
        for r,p in zip(rows,data['phases'],strict=True):
            day=calendar_jd(p['ut'])-c.EPOCH_UT
            assert r['body']==p['body'] and abs(day-r['day'])<1
            n=p.get('nasa') or next((e for e in data['eclipses'] if e['id'][:2]==r['body']
                                     and abs(calendar_jd(e['td'])-calendar_jd(p['ut']))<1),None)
            r.update(period=period,reference_phase=p['ut'],reference_id=n['id'] if n else '',
                expected=n['kind'] if n else 'none',phase_residual_min=(r['day']-day)*1440)
            if r['reference_id'] in durations:
                ref=durations[r['reference_id']]
                r['reference_durations']={k:ref[k] for k in ('umbral_minutes','total_minutes')}
                r['duration_residuals']={}
                for m,v in r['profiles'].items():
                    z={}
                    for e,k in (('outer','umbral_minutes'),('inner','total_minutes')):
                        actual=v['minima'][e].get('duration_min')
                        expected=ref[k]
                        z[e]=dict(native_min=actual,reference_min=expected,
                                  residual_min=actual-expected if actual is not None and expected is not None else None)
                    r['duration_residuals'][m]=z
            if r['profiles']['baseline']['kind']!=r['expected'] or any(v['kind']!=r['profiles']['baseline']['kind'] for v in r['profiles'].values()):
                cases.append(r)
            log('reference_comparison',period=period,k=r['k'],expected=r['expected'],id=r['reference_id'],
                phase_residual_min=r['phase_residual_min'],classes={m:v['kind'] for m,v in r['profiles'].items()},durations=r.get('duration_residuals'))
    for period,rows in (*periods.items(),('all',[r for rows in periods.values() for r in rows])):
        s={}
        for m in PROFILES:
            cnt=Counter('match' if r['profiles'][m]['kind']==r['expected'] else 'miss'
               if r['profiles'][m]['kind']=='none' else 'extra' if r['expected']=='none' else 'type' for r in rows)
            improved=sum(r['profiles'][m]['kind']==r['expected']!=r['profiles']['baseline']['kind'] for r in rows)
            regressed=sum(r['profiles'][m]['kind']!=r['expected']==r['profiles']['baseline']['kind'] for r in rows)
            s[m]=dict(count=len(rows),matches=cnt['match'],miss=cnt['miss'],extra=cnt['extra'],wrong_type=cnt['type'],
                      improved=improved,regressed=regressed,
                      changed=sum(r['profiles'][m]['kind']!=r['profiles']['baseline']['kind'] for r in rows))
        for mode in ('table','exact'):
            q=[r['effects'][mode] for r in rows]
            s[mode]=dict(max_phase_shift_s=max(abs(v['phase_shift_s']) for v in q),
                max_parva_correction_arcsec=max(abs(v['longitude_correction_deg'])*3600 for v in q),
                max_iv_moon_delta_yojana=max(abs(v['iv_moon_distance_delta']) for v in q),
                max_iv_sun_delta_yojana=max(abs(v['iv_solar_amplitude_delta']) for v in q),
                max_moon_distance_change_pct=max(abs(v['moon_second']/v['moon_first']-1)*100 for v in q),
                max_off_phase_correction_deg=max(abs(x['longitude_correction_deg']) for v in q for x in v['samples']),
                positive_radial=sum(v['radial_yojana']>0 for v in q),negative_radial=sum(v['radial_yojana']<0 for v in q))
        s['angular']=dict(count=sum(bool(r['angular']) for r in rows),
            disagreements={m:{g:sum(r['angular'][m][g]['kind']!=r['profiles'][m]['kind'] for r in rows if r['angular'])
                               for g in ('planar','spherical')}
                           for m in ('baseline','full','literal_latitude','exact_jya_control')})
        s['phase']=dict(early=sum(r['phase_residual_min']<0 for r in rows),mae_min=mean(abs(r['phase_residual_min']) for r in rows))
        summaries[period]=s
    log('summary',summaries=summaries)
    return dict(periods=periods,cases=cases,summaries=summaries)

def run(log):
    freeze=digest();rows=native(MBClock(source_counts()),log)
    sha=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
    log('prediction_freeze',sha256=sha,phases=sum(map(len,rows.values())),profiles=len(PROFILES))
    result=compare(rows,log)
    assert freeze==digest()
    return dict(source=dict(witnesses=WITNESSES,chapter8=TS8,scan=LV),
        methods=list(PROFILES),phase_bound=phase_bound(),frozen_sha256=freeze,predictions_sha256=sha,
        constants_unchanged=True,observer_locations=False,observational_initialization=False,
        reference_used_before_predictions=False,**result)

if __name__=='__main__':
    with investigation('tantrasangraha_dvitiyasphuta',question='Can the second lunar correction change phase, eclipse size or nodal geometry?',
        verses=['TS IV.12–18, Yuktidipika and Laghuvivrti','TS VIII.1–7; IV Yuktidipika 159–163'],
        units='Kali days, degrees, arcminutes, jyā, yojana, frozen UT',
        model='source-law transfer only; frozen first state; eight fixed profiles; dynamic moving cone; no local observer') as log:
        print(json.dumps(run(log),ensure_ascii=False,allow_nan=False,separators=(',',':')))
