"""Bounded, predeclared observational regression, not a calibrated model."""
import argparse,json
from collections import Counter
from functools import lru_cache
from pathlib import Path
import canon as c
from aryabhatiya import calendar_jd
from diagnostics import investigation
from swiss_full_scale import Swiss,Clock,BASE,frozen,hash_file,seal
from swiss_gati_audit import OLD,TRACE
from swiss_pata_epoch_audit import site_state
from swiss_ujjain_audit import state,local_solution,compact,global_geometry
PROTOCOL=BASE/'evidence/finite_acceptance_protocol.json'
PRIOR=BASE/'validation/observed_clock_apsis_audit.json'
PHASES=BASE/'validation/swiss_pata_epoch.json'

def classify_type(actual,expected):return 'pass' if actual==expected else 'fail'
def classify_duration(intervals,seconds,uncertainty):
 if not intervals:return ('fail',None)
 actual=sum(v['duration_min'] for v in intervals)*60
 return ('conditional_pass' if abs(actual-seconds)<=uncertainty else 'conditional_fail',actual)
def run(sw,log):
 old=json.loads(OLD.read_text());t=json.loads(TRACE.read_text());data=json.loads(PRIOR.read_text());phase=json.loads(PHASES.read_text());protocol=json.loads(PROTOCOL.read_text());original=frozen();assert original==old['frozen'] and sw.files==old['ephe']['files'];
 files=(OLD,TRACE,PRIOR,PHASES,PROTOCOL); hashes={str(p.relative_to(BASE)):hash_file(p) for p in files};clock=Clock(t['epoch']['mean_seed'],old['rotation'],dict(old['models'],**t['mean_models']))
 native={}
 for r in phase['phase_results']:
  z=state(clock,r['native_phase']['jd']);geometry=global_geometry(z,r['k']%2==0,'mean');native[r['k']]=dict(jd=z['jd'],context=z['context'],geometry=geometry);log('native_phase',k=r['k'],state=z,geometry=geometry)
 assert len(native)==668
 recurrence=0
 for k,a in native.items():
  for lunations in (6,12,24):
   b=native.get(k+2*lunations)
   if b:recurrence+=1;log('seasonal_recurrence',k=k,lunations=lunations,first=a,second=b,opposite_ayana=a['context']['ayana']!=b['context']['ayana'])
 sites={s['site']:s for s in data['sites']};observations={s['id']:s for s in protocol['observation_sources']};records=[]
 for name in ('hays','legend','discoverer'):
  site=sites[name];loc=site['location'];solar=name!='hays';j=loc['jd'];pred={}
  for profile in ('historical_overlay','native'):
   f=lru_cache(None)(lambda x:site_state(state(clock,x,profile),solar,loc));v=local_solution(f,j,solar)
   pred[profile]=compact(v);log('site_prediction_before_scoring',site=name,profile=profile,phase=state(clock,j,profile),solution=v)
  records.append(dict(site=name,location=loc,predictions=pred))
 log('predictions_sealed',sha256=seal(records),observation_protocol_sha256=hashes[str(PROTOCOL.relative_to(BASE))],count=len(records))
 for record in records:
  name=record['site'];o=observations[name];pred=record['predictions'];pred['swiss']=sites[name]['reference'];checks=[]
  checks.append(dict(id=name+':type',kind='type',expected=o['type'],outcomes={p:classify_type(v['extended_type'],o['type']) for p,v in pred.items()},actual={p:v['extended_type'] for p,v in pred.items()}))
  if 'duration_seconds' in o:
   res={p:classify_duration(v['contacts'].get('total',[]),o['duration_seconds'],o['duration_uncertainty_seconds']) for p,v in pred.items()}
   checks.append(dict(id=name+':duration',kind='duration',expected_seconds=o['duration_seconds'],reported_uncertainty_seconds=o['duration_uncertainty_seconds'],outcomes={p:x[0] for p,x in res.items()},actual_seconds={p:x[1] for p,x in res.items()}))
  for contact in o.get('contacts',[]):
   rec=dict(id=name+':'+contact['edge']+':'+contact['side'],kind='contact',observed_utc=contact['utc'],outcomes={},residual_minutes={})
   for p,v in pred.items():
    segments=v['contacts'].get(contact['edge'],[])
    if not segments:rec['outcomes'][p]='fail';rec['residual_minutes'][p]=None;continue
    tm=segments[0 if contact['side']=='first' else -1][contact['side']];rec['outcomes'][p]='inconclusive';rec['residual_minutes'][p]=(calendar_jd(tm)-calendar_jd(contact['utc']))*1440
   checks.append(rec)
  record['checks']=checks
  for check in checks:log('observed_acceptance',site=name,check=check,source=o['reference'])
 counts={p:dict(Counter(check['outcomes'][p] for record in records for check in record['checks'])) for p in ('historical_overlay','native','swiss')}
 assert sum(counts['historical_overlay'].values())==9 and original==frozen() and all(hash_file(BASE/p)==h for p,h in hashes.items())
 out=dict(protocol=protocol,summary=dict(sites=3,checks=9,phase_count=len(native),recurrence_count=recurrence,counts=counts,forecast_sha256=data['summary']['forecast_sha256'],source_hashes=hashes),records=records)
 log('decision',summary=out['summary'],caveats=protocol['rules']);return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 with investigation('finite_acceptance',question='Does the frozen Arya profile meet a fixed observation-based eclipse regression?',sources=['Āryabhaṭīya I.4–8, III.2–5, III.10, III.18–24, IV.3, IV.33–34, IV.38–42, IV.48','Bhāskara I and Someśvara GRETIL','Pasachoff 2006','Hays 2025 ALPO'],units='UT Julian days, degrees, minutes, seconds',backend='unchanged root and calibrated overlay; Swiss comparison') as log:
  x=run(Swiss(a.lib,a.ephe),log);Path(a.out).write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
