"""Reference-only normalized centre / radius / disc budget, no substitutions."""
import csv
import json
import sys
from statistics import mean, median
from aryabhatiya import calendar_jd
import canon as c
from diagnostics import investigation
from lunar_axis_budget_audit import ROOT, K, frozen
from kali_state_audit import source_counts
from lunar_manuscript_audit import WitnessClock
from lunar_seasonal_audit import context
from season_clock_audit import SEASONS
from lunar_seasonal_audit import AYANAS
from tithi_clock_audit import fingerprint

# NASA's published mean lunar radius convention, not an assertion that
# the five-millennium lunar catalogue used this exact radius.
REF_K=0.2725076
REF_K_MIN=0.272281 # NASA published mean minimum, sensitivity only

def budget(n,gamma,m,edge,ref_k=REF_K):
    # NASA gamma is in equatorial earth radii; use absolute center distance.
    # Effective reference radius reconstructed from catalog magnitude in the
    # declared mean-radius normalization. It is not a direct radius observation.
    radius=gamma+(2*m-1)*ref_k
    radius_n=n['penumbra_radius' if edge=='p' else 'umbra_radius']
    center=gamma-n['gamma'];shadow=radius_n-radius
    disc=(K-ref_k)*(1-2*m)
    dn=n[edge]-m
    assert abs(dn-(center+shadow+disc)/(2*K))<1e-12
    return dict(ref_radius=radius,native_radius=radius_n,center=center/(2*K),
        shadow=shadow/(2*K),disc=disc/(2*K),residual=dn,
        center_earth_radii=center,shadow_earth_radii=shadow)

def stats(rows):
    if not rows:return dict(count=0)
    d=dict(count=len(rows),mean_abs_gamma_delta=mean(r['delta_abs_gamma'] for r in rows),
      median_abs_gamma_delta=median(r['delta_abs_gamma'] for r in rows),
      mean_signed_gamma_delta=mean(r['delta_signed_gamma'] for r in rows),
      native_axis_smaller=sum(r['delta_abs_gamma']<0 for r in rows),
      native_hemisphere_agree=sum(r['signed_agree'] for r in rows))
    d['midpoint_native']=mean((r['p']['native_radius']+r['u']['native_radius'])/2 for r in rows)
    d['midpoint_reference']=mean((r['p']['ref_radius']+r['u']['ref_radius'])/2 for r in rows)
    d['halfwidth_native']=mean((r['p']['native_radius']-r['u']['native_radius'])/2 for r in rows)
    d['halfwidth_reference']=mean((r['p']['ref_radius']-r['u']['ref_radius'])/2 for r in rows)
    d['mean_axial_over_sun']=mean(r['axial_over_sun'] for r in rows)
    d['mean_lunar_over_sun']=mean(r['moon_distance']/r['sun_distance'] for r in rows)
    d['mean_first_distance_ratio']=mean(r['first_distance_ratio'] for r in rows)
    d['mean_first_umbra_radius']=mean(r['first_umbra_radius'] for r in rows)
    d['midpoint_minus_linear']=mean(r['midpoint_minus_linear'] for r in rows)
    d['reference_midpoint_min_radius_sensitivity']=mean(r['ref_midpoint_min_radius'] for r in rows)
    for e in ('p','u'):
        d[e]={k:mean(r[e][k] for r in rows) for k in ('center','shadow','disc','residual')}
    return d

def compare(native,log):
    h=native['predictions_sha256'];p={k:v for k,v in native.items() if k!='predictions_sha256'}
    assert fingerprint(p)==h and frozen()==p['frozen_sha256']
    # Check first versus second karna at every native centre minimum before
    # opening catalogue.  Do not substitute distances into a forecast.
    cl=WitnessClock(source_counts(),'baseline');first={}
    for r in p['rows']:
        n=cl.state(r['axis_day'],'direct');ratio=n['moon_distance']/n['sun_distance']
        z=dict(k=r['k'],day=r['axis_day'],**context(n),first_moon_distance=n['moon_distance'],
            first_sun_distance=n['sun_distance'],first_distance_ratio=ratio,
            first_umbra_radius=1-(c.SUN_D-c.EARTH_D)/c.EARTH_D*ratio)
        first[r['k']]=z;log('native_first_karna_radius',**z)
    first_sha=fingerprint(list(first.values()));log('first_karna_diagnostics_frozen',sha256=first_sha,count=len(first))
    with (ROOT/'evidence/nasa_lunar_gamma.csv').open() as f: cat=list(csv.DictReader(f))
    for e in cat:e['day']=calendar_jd(e['td'])-int(e['delta_t'])/86400-c.EPOCH_UT
    rows=[];non=[];matched=[]
    for r in p['rows']:
        es=[e for e in cat if abs(e['day']-r['phase_day'])<1]
        assert len(es)<=1
        if not es:
            non.append(dict(k=r['k'],date=r['date'],kind=r['kind'],rtu=r['axis']['rtu'],
                ayana=r['axis']['ayana'],gamma=r['axis']['gamma'],gaps=r['gaps']))
            continue
        e=es[0];matched.append(e['id']);n=r['axis'];g=float(e['gamma']);gp=abs(g)
        mP,mU=float(e['penumbral_magnitude']),float(e['umbral_magnitude'])
        bP,bU=budget(n,gp,mP,'p'),budget(n,gp,mU,'u')
        q=dict(k=r['k'],date=r['date'],id=e['id'],kind=r['kind'],expected=e['kind'],
            rtu=n['rtu'],ayana=n['ayana'],gamma_ref=g,gamma_native=n['signed_gamma'],
            delta_abs_gamma=n['gamma']-gp,delta_signed_gamma=n['signed_gamma']-g,
            signed_agree=(n['signed_gamma']*g>=0),beta=n['beta'],
            node_axis=n['moon_node_axis_deg'],sun_lon=n['sun_lon'],mandocca=n['mandocca'],
            moon_distance=n['moon_distance'],sun_distance=n['sun_distance'],
            axis_minus_outer_min=(r['axis_day']-r['outer_day'])*1440,
            axis_minus_native_phase=(r['axis_day']-r['phase_day'])*1440,
            p=bP,u=bU,source_umbra_radius=n['source_umbra_radius'],
            first_distance_ratio=first[r['k']]['first_distance_ratio'],
            first_umbra_radius=first[r['k']]['first_umbra_radius'],
            axial_over_sun=n['axial_yojana']/n['sun_distance'],
            midpoint_minus_linear=(n['penumbra_radius']+n['umbra_radius'])/2-(1+n['axial_yojana']/n['sun_distance']),
            ref_midpoint_min_radius=gp+(mP+mU-1)*REF_K_MIN,
            effective_umbra_minus_source=n['umbra_radius']-n['source_umbra_radius'])
        rows.append(q);log('reference_axis_budget',**q)
    assert sorted(matched)==sorted(e['id'] for e in cat) and len(matched)==228
    groups={k:stats(rs) for k,rs in [('all',rows),('2001–2026',[r for r in rows if r['date']<'2027']),
           ('2027–2100',[r for r in rows if r['date']>='2027'])]+
           [(s,[r for r in rows if r['rtu']==s]) for s in SEASONS]+
           [(a,[r for r in rows if r['ayana']==a]) for a in AYANAS]}
    # Natural reference-gamma intervals in Earth radii, descriptive only.
    bins={f'{a:.1f}–{b:.1f}':stats([r for r in rows if a<=abs(r['gamma_ref'])<b])
          for a,b in ((0,.5),(.5,1),(1,1.5),(1.5,2))}
    # Signed node sides and anomaly quadrants without fitting.
    node_groups={s:stats([r for r in rows if (r['node_axis']>=0)==(s=='positive')])
        for s in ('negative','positive')}
    # A transparent diagnostic partition at the existing native outer threshold
    # and each model's own center minimum—not an alternative classifier.
    acc=dict(events=len(rows),non_events=len(non),correct_events=sum(r['kind']==r['expected'] for r in rows),
      extra_events=sum(r['kind']!='none' for r in non),missing_events=sum(r['kind']=='none' for r in rows))
    result=dict(predictions_sha256=h,prior_native_sha256=p['prior_native_sha256'],
        frozen_sha256=p['frozen_sha256'],first_karna_sha256=first_sha,constants_changed=False,baseline_changed=False,
        native_moon_radius=K,reference_mean_radius=REF_K,reference_min_radius_sensitivity=REF_K_MIN,
        native_mean_orbital_ratio=c.SUN/c.MOON,
        bhaskara_example_ratio=34377/459585,
        groups=groups,gamma_bins=bins,node_groups=node_groups,accuracy=acc,
        max_axis_outer_min_delta=max(abs(r['axis_minus_outer_min']) for r in rows),
        max_finite_vs_source_radius=max(abs(r['effective_umbra_minus_source']) for r in rows),
        rows=rows,non_event_controls=non)
    log('axis_budget_summary',**{k:v for k,v in result.items() if k not in ('rows','non_event_controls')})
    assert fingerprint(p)==h and frozen()==p['frozen_sha256']
    return result

if __name__=='__main__':
    with investigation('reference_axis_radius_budget',question='Separate displacement, effective shadow size and disc-normalization residuals',
      reference='NASA gamma and magnitudes; published IAU lunar mean radius as comparison normalization only',
      units='native/reference Earth radius and normalized magnitude') as log:
        p=json.load(open(sys.argv[1]))
        print(json.dumps(compare(p,log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
