"""Recorded eclipse controls. Swiss apsis is a reference-only intervention."""
import argparse,json,math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import canon as c
from aryabhatiya import calendar_jd,circle,delta
from swiss_full_scale import Swiss,Clock,BASE,ORBITAL,calculate,frozen,seal,hash_file
from swiss_gati_audit import OLD,TRACE,recontext
from swiss_pata_epoch_audit import site_state,source_ledger
from swiss_eclipse_trace import mean_elements
from swiss_ujjain_audit import state,local_solution,compact
from diagnostics import investigation
LEDGER=BASE/'evidence/swiss_pata_epoch_full.json'
OBS=BASE/'evidence/lunar_contact_observations.json'
def run(sw,log):
 old=json.loads(OLD.read_text());tr=json.loads(TRACE.read_text());prior=json.loads(LEDGER.read_text());obs=json.loads(OBS.read_text());before=frozen(); assert before==old['frozen'] and sw.files==old['ephe']['files']
 hashes={str(p.relative_to(BASE)):hash_file(p) for p in (LEDGER,OBS,OLD,TRACE)}
 cl=Clock(tr['epoch']['mean_seed'],old['rotation'],dict(old['models'],**tr['mean_models']));sites=prior['observations']; prepared=[]
 for item in sites:
  site=item['location'];j=site['jd'];solar=site['k']%2==0
  f=lru_cache(None)(lambda t:site_state(state(cl,t),solar,site))
  native=local_solution(f,j,solar);prepared.append(dict(site=item['site'],location=site,solar=solar,jd=j,baseline=compact(native)))
  log('native_sealed_site',site=item['site'],location=site,phase=state(cl,j),local=native)
 log('baseline_sealed',sha256=seal(prepared),count=len(prepared))
 byname={o['site']:o for o in sites};results=[]
 for record in prepared:
  name=record['site'];site=record['location'];solar=record['solar'];item=byname[name];j=record['jd']
  @lru_cache(None)
  def cf(t):
   z=state(cl,t); mean=mean_elements(sw,t)['MoonApsis'];tr=dict(z['tr'],MoonApsis=circle(mean+z['rotation']));moon=calculate(tr,True)['Moon'];p=recontext(dict(z,tr=tr,moon=moon[0],beta=moon[1],mo=ORBITAL*moon[2]/c.R));return site_state(p,solar,site)
  full=local_solution(cf,j,solar);log('reference_apsis_moving_geometry',site=name,phase=cf(j),local=full)
  cases=[]
  for entry in item.get('evidence',[]):
   k=entry['kind'];tm=calendar_jd(entry['utc']);r=dict(kind=k,utc=entry['utc'],edge=entry['edge'],note=entry.get('note'),reference_only_apsis_gap=cf(tm)['gaps'].get(entry['edge']))
   if k=='contact':
    edge=entry['edge'];side=entry['side'];r['observed_utc']=entry['utc']
    for p,v in [('baseline',record['baseline']),('swiss',item['reference']),('apsis',compact(full))]:
     contacts=v['contacts'].get(edge,[]);time=contacts[0 if side=='first' else -1][side] if contacts else None
     r[p+'_contact_utc']=time;r[p+'_residual_minutes']=(calendar_jd(time)-tm)*1440 if time else None
   elif k=='duration':
    r.update(observed_seconds=entry['seconds'],uncertainty_seconds=entry['uncertainty_seconds'])
    for p,v in [('baseline',record['baseline']),('swiss',item['reference']),('apsis',compact(full))]:
     intervals=v['contacts'].get(entry['edge'],[]);r[p+'_duration_seconds']=sum(x['duration_min']*60 for x in intervals) if intervals else 0
   cases.append(r);log('observation_compare',site=name,observation=r)
  results.append(dict(site=name,location=site,baseline=record['baseline'],reference=item['reference'],reference_apsis=compact(full),observations=cases))
 h=next(o for o in results if o['site']=='hays');v=[e['baseline_residual_minutes'] for e in h['observations'] if e['kind']=='contact'];assert len(v)==4
 # Shift values are descriptive only: a constant time relabelling cannot affect duration.
 mean=sum(v)/len(v); corrected=[x-mean for x in v];groups=defaultdict(list)
 for x in results:
  ct=state(cl,x['location']['jd'])['context'];groups[ct['rtu']].append(x['site'])
 assert frozen()==before and all(hash_file(BASE/p)==v for p,v in hashes.items())
 summary=dict(sites=len(results),hays_contact_residual_minutes=v,hays_uniform_shift_mean_minutes=mean,hays_after_mean_shift_minutes=corrected,hays_baseline_spread_minutes=max(v)-min(v),seasons=dict(groups),forecast_sha256=prior['summary']['forecast_sha256'],source_hashes=hashes)
 log('decision',summary=summary,limitations=['Observed times rounded to five seconds, actual uncertainty uncalibrated','uniform residual shift is descriptive not a correction','solar published contact timestamps may be predicted context; observed totality duration is independent','apsis is Swiss reference substitution, not historical initialization','common longitude-origin rotation cannot isolate observer clock, tilt or actual historical epoch'])
 return dict(definitions=dict(historical='Āryabhaṭīya I.4–8, III.2–5, III.10, III.18–24, IV.3, IV.33–34, IV.38–42, IV.48; Bhāskara I and Someśvara GRETIL edition',profile='frozen historical mean overlay; not strict unadjusted original',swiss_apsis='reference-only mean lunar apogee interpolated at every geometry evaluation, never applied to engine',clock='residual mean is a descriptive post-hoc diagnostic, not an estimated time correction',frame='geocentric relative phase invariant under common origin rotations; not a local reference-plane tilt test',time='proleptic Gregorian UTC as reported; unknown calibration kept unknown',sources=source_ledger()),summary=summary,sites=results)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 with investigation('observed_clock_apsis',question='Do independent eclipse contacts identify clock or mandocca discrepancies?',sources=['I.4–8','III.2–5','III.10','III.18–24','IV.3','IV.33–34','IV.38–42','IV.48','Hays 2025 ALPO','Pasachoff et al 2006'],units='UT JD, degrees, yojana, minutes, seconds',backend='frozen mean overlay; Swiss reference-only controls') as log:
  result=run(Swiss(a.lib,a.ephe),log);Path(a.out).write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
