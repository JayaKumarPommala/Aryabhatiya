"""Reverse observed contact timing and bounded latitude-only feasibility.
The time relabel and beta sweep are diagnostics, never engine parameters.
"""
import argparse,json,math
from pathlib import Path
from functools import lru_cache
import canon as c
from aryabhatiya import calendar_jd
from diagnostics import investigation
from swiss_full_scale import Swiss,Clock,BASE,frozen,hash_file,seal
from swiss_gati_audit import OLD,TRACE
from swiss_pata_epoch_audit import site_state
from swiss_ujjain_audit import state,global_geometry
from gola import minimum
PREV=BASE/'validation/observed_clock_apsis_audit.json'
PHASES=BASE/'validation/swiss_pata_epoch.json'
def pairs(h):
 out={}
 for name in ('outer','inner'):
  ev=[e for e in h['observations'] if e['edge']==name and e['kind']=='contact'];assert len(ev)==2
  ev.sort(key=lambda e:e['utc']);obs=[calendar_jd(e['utc']) for e in ev]
  out[name]={}
  for profile in ('baseline','swiss','apsis'):
   pred=[calendar_jd(e[profile+'_contact_utc']) for e in ev]
   residual=[(p-o)*1440 for p,o in zip(pred,obs)]
   out[name][profile]=dict(first_error_min=residual[0],last_error_min=residual[1],midpoint_error_min=sum(residual)/2,duration_error_min=residual[1]-residual[0],observed_duration_min=(obs[1]-obs[0])*1440,predicted_duration_min=(pred[1]-pred[0])*1440)
 return out

def beta_min(z,site):
 # Sample and refine every local minimum; still not a proof of global minimum.
 span=c.INCL[1]; grid=[-span+2*span*i/48 for i in range(49)]
 def f(b): return site_state(dict(z,beta=b),True,site)['gaps']['total']
 vals=[f(b) for b in grid];candidates=[(vals[0],grid[0]),(vals[-1],grid[-1])]
 for i in range(1,len(grid)-1):
  if vals[i]<=vals[i-1] and vals[i]<=vals[i+1]:
   b=minimum(f,grid[i-1],grid[i+1]);candidates.append((f(b),b))
 gap,b=min(candidates);v=site_state(dict(z,beta=b),True,site)
 return dict(gap_deg=gap,beta_deg=b,separation_deg=v['separation_deg'],sun_radius_deg=v['sun_radius_deg'],moon_radius_deg=v['moon_radius_deg'],radius_excess_deg=v['moon_radius_deg']-v['sun_radius_deg'],altitude=v['altitude'])

def run(sw,log):
 old=json.loads(OLD.read_text());t=json.loads(TRACE.read_text());prior=json.loads(PREV.read_text());before=frozen();assert before==old['frozen'] and sw.files==old['ephe']['files'];oldhash={str(p.relative_to(BASE)):hash_file(p) for p in (OLD,TRACE,PREV,PHASES)}
 cl=Clock(t['epoch']['mean_seed'],old['rotation'],dict(old['models'],**t['mean_models']));results=[]
 phase_data=json.loads(PHASES.read_text());native_phases={}
 for row in phase_data['phase_results']:
  z=state(cl,row['native_phase']['jd']);geometry=global_geometry(z,row['k']%2==0,'mean');native_phases[row['k']]=dict(context=z['context'],geometry=geometry,jd=z['jd']);log('frozen_native_phase',k=row['k'],state=z,geometry=geometry)
 assert len(native_phases)==668
 log('all_phase_sealed',sha256=seal(native_phases),count=len(native_phases))
 recurrence=0
 for k,one in native_phases.items():
  for lunations in (6,12,24):
   two=native_phases.get(k+2*lunations)
   if two is not None:
    recurrence+=1;log('seasonal_recurrence',k=k,lunations=lunations,first=one,second=two,opposite_ayana=one['context']['ayana']!=two['context']['ayana'])
 for site in prior['sites']:
  if site['site'] not in ('legend','discoverer'):continue
  event=site['observations'][0];center=calendar_jd(event['utc']);place=site['location'];series=[]
  for i in range(121):
   j=center+(i-60)*.5/1440;z=state(cl,j);v=beta_min(z,place);v.update(offset_minutes=(i-60)*.5,context=z['context']);series.append(v);log('latitude_feasibility_sample',site=site['site'],jd=j,state=z,geometry=v,actual_native=site_state(z,True,place))
  q=min(series,key=lambda v:v['gap_deg']);results.append(dict(site=site['site'],center_utc=event['utc'],center_note=event['note'],observed_seconds=event['observed_seconds'],uncertainty_seconds=event['uncertainty_seconds'],baseline_type=site['baseline']['type'],swiss_type=site['reference']['type'],minimum=q,sample_count=len(series),time_window_min=30,step_seconds=30))
  log('sampled_minimum',**results[-1])
 h=next(s for s in prior['sites'] if s['site']=='hays');v=pairs(h);log('contact_midpoint_duration_decomposition',pairs=v,location=h['location'])
 assert before==frozen() and all(hash_file(BASE/k)==h for k,h in oldhash.items())
 summary=dict(hays_pairs=v,solar_sites=results,phase_count=len(native_phases),recurrence_count=recurrence,frozen_artifacts=oldhash,forecast_sha256=prior['summary']['forecast_sha256'])
 log('decision',summary=summary,limitations=['Hays contact accuracy not calibrated','solar predicted contact-context midpoint not an independent measurement','sampled time minima are not continuous infeasibility proofs','free beta is an unphysical sensitivity control, not adopted node formula','clock and reference-plane tilt remain confounded with geometry'])
 return dict(definitions=dict(sources=['I.4–8','III.2–5','III.10','III.18–24','IV.3','IV.33–34','IV.38–42','IV.48','Pasachoff et al. 2006','Hays ALPO 2025'],profile='frozen historical calibrated overlay; not strict native',clock='constant time shift leaves duration unchanged; midpoint and duration computed separately; no fitted model',solar='scan every 30 s over +/-30 min around published context, minimize total-contact gap over frozen 4.5-degree latitude range at each time; relative gaps in degrees; numerical sampled control not a proof',reference='Swiss geometric eclipse reference and independent observed reports; predicted contact contexts not treated as observations'),summary=summary)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 with investigation('observed_inverse_geometry',question='Separate independent observed eclipse midpoint, duration and latitude feasibility',sources=['I.4–8','III.2–5','III.10','III.18–24','IV.3','IV.33–34','IV.38–42','IV.48','2005 Pasachoff','2025 ALPO Hays'],units='UT JD, degrees, minutes, seconds; location longitude east',backend='frozen mean overlay, Swiss reference only') as log:
  out=run(Swiss(a.lib,a.ephe),log);Path(a.out).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
