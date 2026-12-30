"""Reference-blind recent lunar replay; join photographic/observing records only afterwards."""
import csv
import hashlib
import json
import sys
from functools import lru_cache
from statistics import mean
import canon as c
from diagnostics import investigation
from eclipse_pipeline_audit import signed_cone, edge_result, independent_min, cls
from evection_audit import second
from kali_state_audit import ROOT, source_counts
from lunar_manuscript_audit import WitnessClock
from lunar_seasonal_audit import context
from lunar_season_migration_audit import frozen as migration_frozen
from lunar_inverse_geometry_audit import frozen as prior_frozen
from recent_eclipses import ut
from aryabhatiya import calendar_jd
from tithi_clock_audit import fingerprint

EDGES=('penumbra','outer','inner')
def frozen():
    h=prior_frozen()
    h['lunar_inverse_geometry_audit.py']=hashlib.sha256((ROOT/'lunar_inverse_geometry_audit.py').read_bytes()).hexdigest()
    return h

def day(s):return calendar_jd(s)-c.EPOCH_UT

def native(previous,log):
    h=previous['predictions_sha256'];p={k:v for k,v in previous.items() if k!='predictions_sha256'}
    assert fingerprint(p)==h and p['frozen_sha256']==migration_frozen()
    before=frozen();cl=WitnessClock(source_counts(),'baseline');rows=[]
    for r in p['rows']:
        if not '2023-01-01'<=r['date']<'2027-01-01':continue
        t=r['day'];n=cl.state(t,'direct');amp=second(n)['amplitude_yojana']
        @lru_cache(None)
        def state(d):return cl.state(d,'direct')
        @lru_cache(None)
        def geo(d):return signed_cone(state(d),amp)
        def point(d):
            a=geo(d)
            return dict(day=d,**context(state(d)),beta=a['beta'],S=a['S'],M=a['M'],
                         shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*a['M']/a['S'],
                         gaps={g:a[g] for g in EDGES})
        edges={e:edge_result(lambda d:geo(d)[e],t) for e in EDGES}
        for e,v in edges.items():
            assert abs(v['gap']-r['gaps'][e])<1e-7
            log('native_edge',k=r['k'],edge=e,**v,contexts={z:point(v[z]) for z in ('day','first','last') if z in v})
        _,peak=independent_min(lambda d:geo(d)['axis'],t)
        kind=cls(edges);assert kind==r['kind']
        row=dict(k=r['k'],date=r['date'],day=t,kind=kind,rtu=r['rtu'],ayana=r['ayana'],greatest_day=peak,
                 greatest_ut=ut(peak),edges=edges)
        log('native_phase',**row,phase=point(t),greatest=point(peak));rows.append(row)
    assert len(rows)==50 and before==frozen()
    return dict(rows=rows,prior_native_sha256=h,frozen_sha256=before,constants_changed=False,
                baseline_changed=False,reference_before_prediction=False)

def phase_at(r,t):
    for e,k in [('inner','total'),('outer','partial'),('penumbra','penumbral')]:
        v=r['edges'][e]
        if 'first' in v and v['first']<=t<=v['last']:return k
    return 'none'

def compare(p,log):
    ref=json.loads((ROOT/'validation/lunar_season_migration.json').read_text())
    assert ref['predictions_sha256']==p['prior_native_sha256']
    by={r['k']:r for r in ref['rows']}
    pipe={r['k']:r for r in json.loads((ROOT/'validation/eclipse_pipeline.json').read_text())['comparisons']}
    catalog={r['id']:r for r in csv.DictReader((ROOT/'evidence/nasa_lunar_gamma.csv').open())}
    duration=json.loads((ROOT/'evidence/nasa_eclipse_residual_contacts.json').read_text())['events']
    obs=json.loads((ROOT/'evidence/recent_lunar_observations.json').read_text())
    obsby={r['id']:r for r in obs['events']};rows=[]
    for r in p['rows']:
        q=by[r['k']];ident=q['reference_id'];refkind=q['expected'];strict=pipe[r['k']]['strict'];expected_umbral='none' if refkind=='penumbral' else refkind
        v=dict(r,expected=refkind,id=ident,strict_umbral=strict,expected_umbral=expected_umbral)
        if ident:
            cat=catalog[ident];o=obsby[ident];assert o['kind']==cat['kind']==refkind
            t=day(cat['td'])-float(cat['delta_t'])/86400
            v.update(reference_greatest_ut=ut(t),greatest_residual_min=(r['greatest_day']-t)*1440,
                     observed_kind=o['kind'],observations=o['sources'],
                     reference_duration_min=duration[ident]['duration'],
                     native_duration_min={e:r['edges'][e].get('duration',0.) for e in EDGES})
        log('reference_phase',**v);rows.append(v)
    events=[r for r in rows if r['id']];assert len(events)==8 and {r['id'] for r in events}==set(obsby)
    eventby={r['id']:r for r in events};checks=[];contacts=[]
    for z in obs['timed_stage_checks']:
        r=eventby[z['id']];t=day(z['utc']);k=phase_at(r,t)
        expected=z['stage'];match=(k in ('partial','total') if expected=='umbra_present' else k==expected)
        b=dict(z,native_stage=k,match=match,source=r['observations'][z['source_index']]['url'])
        if expected in ('total','umbra_present'):
            boundary=r['edges']['inner' if expected=='total' else 'outer'].get('first')
            b['native_boundary_ut']=ut(boundary) if boundary else None
            b['boundary_minus_observation_min']=(boundary-t)*1440 if boundary else None
        checks.append(b);log('timed_observation_comparison',check=b)
    for z in obs['reported_contacts']:
        r=eventby[z['id']];b=r['edges']['outer']['first'];v=dict(z,native_contact_ut=ut(b),residual_min=(b-day(z['utc']))*1440)
        contacts.append(v);log('published_contact_report_comparison',**v)
    def stats(rs):
        es=[r for r in rs if r['id']]
        return dict(phases=len(rs),event_count=len(es),native_event_count=sum(r['kind']!='none' for r in rs),
          matched_type=sum(r['kind']==r['expected'] for r in es),
          strict_umbral_matches=sum(r['strict_umbral']==r['expected_umbral'] for r in rs),
          correct_phases=sum(r['kind']==r['expected'] for r in rs),
          false_events=sum(r['kind']!='none' and r['expected']=='none' for r in rs),
          missed_events=sum(r['kind']=='none' and r['expected']!='none' for r in rs),
          mean_greatest_residual_min=mean(r['greatest_residual_min'] for r in es) if es else None)
    groups={k:stats(rs) for k,rs in [('all',rows),('2025–26',[r for r in rows if r['date']>='2025-01-01'])]+
       [(str(y),[r for r in rows if r['date'].startswith(str(y))]) for y in range(2023,2027)]+
       [(k,[r for r in rows if r['rtu']==k or r['ayana']==k]) for k in ('Śiśira','Vasanta','Grīṣma','Varṣā','Śarad','Hemanta','Uttarāyaṇa','Dakṣiṇāyana')]}
    log('recent_observation_summary',groups=groups,checks=checks,reported_contacts=contacts)
    return dict(rows=rows,groups=groups,events=events,negative_controls=[r for r in rows if not r['id'] and r['kind']!='none'],
                timed_stage_checks=checks,reported_contacts=contacts,observation_source='evidence/recent_lunar_observations.json',
                reference_catalogue='https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html')

if __name__=='__main__':
    with investigation('recent_recorded_lunar_eclipses',question='Post-event observational corroboration and timing bounds, 2023–2026',verses=['III.2–5','IV.3','IV.39–42'],units='Kali civil days; native yojana; UTC timestamps (published UT nominally UTC at minute precision)',backend='frozen historical combined, strict prior umbral comparison') as log:
        n=native(json.load(open(sys.argv[1])),log);h=fingerprint(n);log('native_recent_frozen',sha256=h,count=len(n['rows']))
        r=compare(n,log);assert fingerprint(n)==h
        print(json.dumps(dict({k:v for k,v in n.items() if k!='rows'},predictions_sha256=h,**r),ensure_ascii=False,separators=(',',':'),allow_nan=False))
