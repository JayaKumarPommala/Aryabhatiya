"""2005 local eclipse factorial sensitivity: no production or constants changes."""
import argparse,json
from functools import lru_cache
from pathlib import Path
from collections import Counter
from aryabhatiya import calendar_jd
from diagnostics import investigation
from swiss_full_scale import Swiss,Clock,BASE,frozen,hash_file,seal
from swiss_gati_audit import OLD,TRACE
from swiss_pata_epoch_audit import site_state,reference_site
from swiss_ujjain_audit import state,local_solution,compact,global_geometry
ACCEPT=BASE/'validation/finite_acceptance_audit.json'
PHASES=BASE/'validation/swiss_pata_epoch.json'

def gaps(sep,sun,moon):
 return dict(outer=sep-sun-moon,total=sep+sun-moon,annular=sep+moon-sun)
def mix(n,r,mask):
 # Factor interventions are apparent values at a shared UT, not dynamical inputs.
 vals={k:r[k] if mask&bit else n[k] for k,bit in [('separation_deg',1),('sun_radius_deg',2),('moon_radius_deg',4),('altitude',8)]}
 return dict(vals,gaps=gaps(vals['separation_deg'],vals['sun_radius_deg'],vals['moon_radius_deg']))

def run(sw,log):
 old=json.loads(OLD.read_text());t=json.loads(TRACE.read_text());ac=json.loads(ACCEPT.read_text());ph=json.loads(PHASES.read_text());before=frozen();assert before==old['frozen'] and sw.files==old['ephe']['files'];files=(OLD,TRACE,ACCEPT,PHASES);hs={str(p.relative_to(BASE)):hash_file(p) for p in files};clock=Clock(t['epoch']['mean_seed'],old['rotation'],dict(old['models'],**t['mean_models']))
 native={}
 for row in ph['phase_results']:
  z=state(clock,row['native_phase']['jd']);g=global_geometry(z,row['k']%2==0,'mean');native[row['k']]=dict(jd=z['jd'],context=z['context'],geometry=g);log('native_phase',k=row['k'],state=z,geometry=g)
 assert len(native)==668;recurrences=0
 for k,a in native.items():
  for n in (6,12,24):
   b=native.get(k+2*n)
   if b:recurrences+=1;log('seasonal_recurrence',k=k,lunations=n,first=a,second=b,opposite_ayana=a['context']['ayana']!=b['context']['ayana'])
 rec={s['site']:s for s in ac['records']};sealed=[]
 for name in ('legend','discoverer'):
  source=rec[name];loc=source['location'];j=loc['jd'];nf=lru_cache(None)(lambda x:site_state(state(clock,x),True,loc));baseline=local_solution(nf,j,True);cmp=compact(baseline)
  assert cmp['type']==source['predictions']['historical_overlay']['type']
  n0=nf(j);assert max(abs(n0['gaps'][k]-gaps(n0['separation_deg'],n0['sun_radius_deg'],n0['moon_radius_deg'])[k]) for k in ('outer','total','annular'))<1e-12
  sealed.append(dict(site=name,location=loc,jd=j,baseline=cmp));log('native_local_baseline',site=name,phase=state(clock,j),result=baseline)
 log('sealed_baseline',sha256=seal(sealed),count=len(sealed))
 results=[]
 for case in sealed:
  name=case['site'];loc=case['location'];j=case['jd'];rsite=reference_site(sw,loc);nf=lru_cache(None)(lambda x:site_state(state(clock,x),True,loc));rf=lru_cache(None)(rsite.solar);runs={}
  for mask in range(16):
   ff=lru_cache(None)(lambda x:mix(nf(x),rf(x),mask));sol=local_solution(ff,j,True)
   log('factorial_local_solution',site=name,mask=mask,control=sol)
   v=compact(sol);runs[str(mask)]=dict(type=v['type'],visible_contacts=v['visible_contacts'],contacts=v['contacts'])
  # Full replacement should reproduce the separately computed smooth-disc reference.
  assert runs['0']['type']==case['baseline']['type'] and runs['15']['type']==rec[name]['predictions']['swiss']['type']
  checks={r['kind']:r for r in rec[name]['checks']};sample_t=calendar_jd(next(x['utc'] for x in json.loads((BASE/'validation/observed_clock_apsis_audit.json').read_text())['sites'] if x['site']==name for x in x['observations'] if x['kind']=='duration'))
  n= nf(sample_t);r=rf(sample_t);snapshot=dict(utc_label='reported-context midpoint, not independently measured contact',native={k:n[k] for k in ('separation_deg','sun_radius_deg','moon_radius_deg','altitude','gaps')},swiss={k:r[k] for k in ('separation_deg','sun_radius_deg','moon_radius_deg','altitude','gaps')},context=state(clock,sample_t)['context'])
  result=dict(site=name,location=loc,observed_duration_seconds=checks['duration']['expected_seconds'],observed_uncertainty_seconds=checks['duration']['reported_uncertainty_seconds'],baseline=case['baseline'],reference=rec[name]['predictions']['swiss'],controls=runs,snapshot=snapshot)
  results.append(result);log('observed_comparison',site=name,snapshot=snapshot,controls=runs,reported=checks)
 assert before==frozen() and all(hash_file(BASE/p)==v for p,v in hs.items())
 summary=dict(phase_count=len(native),recurrence_count=recurrences,sites=len(results),forecast_sha256=ac['summary']['forecast_sha256'],source_hashes=hs,mask_types={r['site']:{k:v['type'] for k,v in r['controls'].items()} for r in results})
 log('source_witness',verse='I.7',source='GRETIL Bhaskara I after Shukla 1976',wording='catuścatvāriṃśacchatāni daśottarāṇi',bracketed=4490,worded_arithmetic=4410,note='inconsistency in electronic text, not established manuscript variant; constant unchanged')
 log('decision',summary=summary,limitations=['factorial mixes reference apparent scalars and is nonphysical as an independent predictive model','reference controls are not historically attested procedures','frozen profile is historically calibrated overlay','fixed reported ship coordinate and zero-height source convention, moving ship and timing systematics not fully quantified','smooth disc versus lunar limb topography differ; observed uncertainty is measurement-only','all four failures are two eclipse observations with duplicate type/duration dependencies'])
 return dict(source_witness_note=dict(verse='I.7',gretil='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm',wording='catuścatvāriṃśacchatāni daśottarāṇi',bracketed_gretil=4490,worded_arithmetic=4410,corroboration='https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya%21bhaskara1',status='GRETIL bracketed numeral conflicts with its verbal wording; digital text inconsistency, not evidence of a manuscript variant; source constant unchanged'),definitions=dict(sources=['I.6–8','III.18–24','IV.3','IV.33–34','IV.38–42','IV.48'],factors={'1':'Swiss apparent center separation','2':'Swiss apparent solar radius','4':'Swiss apparent lunar radius','8':'Swiss geometric solar altitude'},protocol='16 reference-only moving-time counterfactuals, all other scalars native; ±0.5 day window, fixed reported ship position. Resulting mixed scalars do not prove a unique causal parameter or represent an original-text prediction.',profiles='primary frozen historical overlay and separate Swiss; constants unchanged',observations='Pasachoff 2006 durations 29.5±1s and 33±1s; published 2005 contact context is not used as independently measured limb time',season='native textual zodiac; no seasonal switching',limitations=['Reported duration uncertainty is not full model error','Counterfactual factors interact and changing one cannot prove causation','The four checks are two independent site observations, not four eclipse events']),summary=summary,sites=results)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 with investigation('four_failed_acceptance',question='Which moving local eclipse geometry components constrain the 2005 shipboard failures?',sources=['Āryabhaṭīya I.6–8, III.18–24, IV.3, IV.33–34, IV.38–42, IV.48','Bhāskara I and Someśvara GRETIL','Pasachoff et al. Solar Physics 2006'],units='UT JD, degrees, seconds; fixed east longitude and geodetic latitude',backend='unchanged native overlay, Swiss geometric topocentric reference, 16 nonpredictive masks') as log:
  v=run(Swiss(a.lib,a.ephe),log);Path(a.out).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
