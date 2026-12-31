"""Swiss Lahiri mean-node/apogee seed experiment. Original mean Sun/Moon stay fixed."""
import json, math
import swisseph as swe
import canon as c
from aryabhatiya import arc, calendar_jd, circle, delta, jya, longitude, track, _equation
from diagnostics import investigation
from gola import karna, shadow_cone, observer_vector, cosine, sine, altitude_sine
from scipy.optimize import minimize_scalar
from lahiri_reference_audit import FLAGS, swiss, syzygy, utc

EVENTS=(('2009-07-22','2009-07-22T00:00:00Z'),('2020-06-21','2020-06-21T00:00:00Z'))
SEASONS=('Śiśira','Vasanta','Grīṣma','Varṣā','Śarad','Hemanta')
PROFILES=('native','node_only','apogee_only','both')

def seeds():
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    node, nf=swe.calc_ut(c.EPOCH_UT,swe.MEAN_NODE,FLAGS|swe.FLG_SIDEREAL)
    apog, af=swe.calc_ut(c.EPOCH_UT,swe.MEAN_APOG,FLAGS|swe.FLG_SIDEREAL)
    if not (nf & swe.FLG_MOSEPH and af & swe.FLG_MOSEPH): raise RuntimeError('unexpected mean element backend')
    return dict(jd_ut=c.EPOCH_UT,swiss_mean_node=node[0],swiss_mean_apogee=apog[0],native_mean_node=track('MoonNode',0),native_mean_apogee=track('MoonApsis',0),node_offset=delta(node[0]-track('MoonNode',0)),apogee_offset=delta(apog[0]-track('MoonApsis',0)),flags_node=nf,flags_apogee=af)

def state(jd, profile, seed):
    t=jd-c.EPOCH_UT
    no=seed['node_offset'] if profile in ('node_only','both') else 0
    ao=seed['apogee_offset'] if profile in ('apogee_only','both') else 0
    sun=longitude('Sun',t); mean_sun=track('Sun',t); mean_moon=track('Moon',t)
    apsis=circle(track('MoonApsis',t)+ao); node=circle(track('MoonNode',t)+no)
    manda=_equation(mean_moon-apsis,c.MANDA[1],False); moon=circle(mean_moon+manda)
    beta=arc(jya(c.INCL[1])*jya(moon-node)/c.R)
    km=karna(mean_moon-apsis,c.MANDA[1]); ks=karna(track('Sun',t)-c.APOGEE[0],c.MANDA[0])
    orbital=21600*10*10000/62832; dm=orbital*km/c.R; ds=orbital*c.MOON/c.SUN*ks/c.R
    length,shadow=shadow_cone(ds,dm)
    diff=delta(moon-sun); lat_min=beta*60
    moonr=c.R*c.MOON_D/(2*dm); sunr=c.R*c.SUN_D/(2*ds)
    a=(sun-270)%360; mean_a=(mean_sun-270)%360
    return dict(jd_ut=jd,ut=utc(jd),profile=profile,ahargana=t,sun=sun,mean_sun=mean_sun,moon=moon,mean_moon=mean_moon,mandocca=apsis,pata=node,manda=manda,moon_node=delta(moon-node),phase=diff,beta=beta,moon_karna=km,sun_karna=ks,moon_distance_yojana=dm,sun_distance_yojana=ds,shadow_length_yojana=length,shadow_diameter_yojana=shadow,solar_geocentric_outer_clearance_arcmin=math.hypot(60*diff,lat_min)-sunr-moonr,season=dict(rtu=SEASONS[int(a//60)],ayana='Uttarāyaṇa' if a<180 else 'Dakṣiṇāyana',mean_rtu=SEASONS[int(mean_a//60)],mean_ayana='Uttarāyaṇa' if mean_a<180 else 'Dakṣiṇāyana',season_boundary_distance_deg=min(a%60,60-a%60),ayana_boundary_distance_deg=min(a%180,180-a%180),declination_deg=math.degrees(math.asin(math.sin(math.radians(c.OBLIQUITY))*math.sin(math.radians(sun)))),declination_direction='increasing' if a<180 else 'decreasing',node_axis= (delta(moon-node)+90)%180-90),clearance_scope='geocentric solar chord at instant; not local, global or observed eclipse classification')

def native_phase(start,profile,seed):
    def f(j): return state(j,profile,seed)['phase']
    a=start; fa=f(a)
    for i in range(1,97):
        b=start+i/24; fb=f(b)
        if fa<=0<=fb and fb-fa<20:
            for _ in range(40):
                m=(a+b)/2
                if f(m)<0: a=m
                else: b=m
            return (a+b)/2
        a,fa=b,fb
    raise ValueError('no conjunction in four-day window')

def ujjain_screen(jd,profile,seed):
    """Existing IV.33–34 tangent-plane convention; geometric horizon."""
    q=state(jd,profile,seed); t=jd-c.EPOCH_UT
    loc=(23.18239,75.77643)
    ox,oy,oz=observer_vector(t,*loc)
    p=c.R*c.EARTH_D/2*(1/q['moon_distance_yojana']-1/q['sun_distance_yojana'])
    x=60*q['phase']-p*(oy*cosine(q['sun'])-ox*sine(q['sun']))
    y=60*q['beta']-p*oz
    sr=c.R*c.SUN_D/(2*q['sun_distance_yojana']);mr=c.R*c.MOON_D/(2*q['moon_distance_yojana'])
    gap=math.hypot(x,y)-sr-mr
    above=altitude_sine(t,loc,q['sun'])>0
    return dict(jd_ut=jd,ut=utc(jd),gap_arcmin=gap,above_geometric_horizon=above,solar_x_arcmin=x,solar_y_arcmin=y,solar_radius_arcmin=sr,moon_radius_arcmin=mr)

def ujjain_minimum(root,profile,seed):
    m=minimize_scalar(lambda offset:ujjain_screen(root+offset,profile,seed)['gap_arcmin'],bounds=(-.35,.35),method='bounded',options={'xatol':1e-8})
    if not m.success: raise ArithmeticError(m.message)
    row=ujjain_screen(root+m.x,profile,seed)
    row['local_screen']='overlap at minimum, above horizon' if row['gap_arcmin']<0 and row['above_geometric_horizon'] else ('overlap at minimum, below horizon' if row['gap_arcmin']<0 else 'no overlap in search window')
    row['qualification']='Screen at minimum only; not a complete horizon-clipped local contact solution.'
    return row

def main():
    with investigation('mean_node_apogee_kali_seed',question='What do Swiss Lahiri mean node and mean apogee seeds alone change?',sources=['Aryabhatiya I.4–8, III.2–5, IV.3, IV.39–42','Bhaskara I commentary','Swiss Ephemeris mean-node and mean-apogee documentation'],units='UT JD, degrees, yojanas, minutes',backend='native ABH_ROOT and isolated seed profiles; Swiss 2.10.03 Moshier') as log:
        seed=seeds();log('kali_seed',**seed); phases=[]; native=[]
        # Seal all native calculations before accessing modern Swiss values.
        for name,date in EVENTS:
            start=calendar_jd(date)
            for p in PROFILES:
                j=native_phase(start,p,seed); row=state(j,p,seed); row['event']=name; row['ujjain_minimum']=ujjain_minimum(j,p,seed);native.append(row);log('profile_conjunction',**row)
            phases.append(dict(event=name,start=start))
        seasonal=[]
        for month in range(1,13):
            j=calendar_jd(f'2025-{month:02d}-15T12:00:00Z')
            for p in PROFILES:
                row=state(j,p,seed);seasonal.append(row);log('seasonal_native_control',**row)
        if {r['season']['rtu'] for r in seasonal}!=set(SEASONS):raise AssertionError('missing native seasonal control')
        epoch_traces=[]
        for year in (499,1000,1500,1900,2009,2020,2026):
            j=calendar_jd(f'{year:04d}-01-01T12:00:00Z')
            refnode=swiss(j,swe.MEAN_NODE,True)[0];refapog=swiss(j,swe.MEAN_APOG,True)[0]
            for p in ('native','both'):
                q=state(j,p,seed)
                row=dict(year=year,profile=p,ut=q['ut'],arya_node=q['pata'],swiss_mean_node=refnode,node_residual=delta(q['pata']-refnode),arya_apogee=q['mandocca'],swiss_mean_apogee=refapog,apogee_residual=delta(q['mandocca']-refapog),season=q['season'])
                epoch_traces.append(row);log('epoch_mean_elements',**row)
        for case in phases:
            j=syzygy(case['start']); case['swiss_conjunction_jd']=j;case['swiss_conjunction_ut']=utc(j)
            case['swiss_lahiri']={key:swiss(j,obj,True)[0] for key,obj in (('sun',swe.SUN),('moon',swe.MOON),('mean_node',swe.MEAN_NODE),('mean_apogee',swe.MEAN_APOG))}
            flags,times,attributes=swe.sol_eclipse_when_loc(case['start']-.5,(75.77643,23.18239,0),swe.FLG_MOSEPH)
            case['swiss_ujjain']=dict(flags=flags,maximum_ut=utc(times[0]),nearest_event_same_date=abs(times[0]-j)<1,magnitude=attributes[0],qualification='Swiss local search; Moshier; geometric location Ujjain city centre, elevation zero; no satellite frame used')
            case['at_reference_time']=[]
            for p in PROFILES:
                row=state(j,p,seed);row['node_minus_swiss']=delta(row['pata']-case['swiss_lahiri']['mean_node']);row['apogee_minus_swiss']=delta(row['mandocca']-case['swiss_lahiri']['mean_apogee']);row['phase_minus_swiss']=row['phase'];case['at_reference_time'].append(row);log('reference_checkpoint',event=case['event'],swiss=case['swiss_lahiri'],**row)
        out=dict(seed=seed,profiles=PROFILES,model_limit='Only mean node and mean apogee initialized; Sun and mean Moon retain original Arya epoch tracks. No observed satellite frames or global eclipse type test. Ujjain local screen is not a complete contact solution. Swiss mean elements at Kali are outside the documented 3000 BCE–3000 CE Moshier fitting interval.',native=native,seasonal=seasonal,epoch_traces=epoch_traces,comparisons=phases,constants_changed=False,baseline_changed=False,forecasts_changed=False)
        print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
