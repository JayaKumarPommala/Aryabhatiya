"""Reference-only paired intervention; preserve frozen production states."""
import argparse,json
from collections import defaultdict,Counter
from pathlib import Path
from aryabhatiya import calendar_jd,delta,circle
from swiss_full_scale import Swiss,Clock,BASE,frozen,hash_file,calculate,seal
from swiss_gati_audit import OLD,TRACE
from swiss_ujjain_audit import state,relative_reference
from swiss_eclipse_trace import mean_elements
from kali_drift_forecast import error_metrics
from diagnostics import investigation

PHASE=BASE/'validation/phase_attribution_audit.json'
def run(sw,log):
 old=json.loads(OLD.read_text());trace=json.loads(TRACE.read_text());prior=json.loads(PHASE.read_text());f=frozen();assert old['frozen']==f and sw.files==old['ephe']['files']
 files=(OLD,TRACE,PHASE); hashes={str(p.relative_to(BASE)):hash_file(p) for p in files}
 clock=Clock(trace['epoch']['mean_seed'],old['rotation'],dict(old['models'],**trace['mean_models']))
 records=[]
 for r in prior['rows']:
  j=calendar_jd(r['reference_ut']);z=state(clock,j);earlier=state(clock,j-1/1440);later=state(clock,j+1/1440)
  tr=z['tr'];m=z['moon'];pa=calculate(dict(tr,MoonApsis=circle(tr['MoonApsis']+1)),True)['Moon'][0];pm=calculate(dict(tr,MoonApsis=circle(tr['MoonApsis']-1)),True)['Moon'][0]
  el=lambda v:delta(v['moon']-v['sun'])
  a=dict(k=r['k'],jd=j,reference_ut=r['reference_ut'],phase=r['phase'],rtu=r['rtu'],ayana=r['ayana'],context=z['context'],moon=m,sun=z['sun'],rotation=z['rotation'],pata=tr['MoonNode'],mandocca=tr['MoonApsis'],moon_mean=tr['Moon'],native_el=el(z),native_beta=z['beta'],native_distance=z['mo'],sun_distance=z['s'],tr=tr,clock_minus_el=el(earlier),clock_plus_el=el(later),apsis_plus_effect=delta(pa-m),apsis_minus_effect=delta(pm-m),frame_rotation_effect=delta(delta(z['moon']+1-(z['sun']+1))-el(z)))
  records.append(a);log('native_controls',**a)
 log('native_sealed',count=len(records),sha256=seal(records))
 rows=[]; group=defaultdict(lambda:defaultdict(list));counts=Counter()
 for a in records:
  j=a['jd'];z=state(clock,j);ref=relative_reference(sw,j);mean=mean_elements(sw,j)['MoonApsis'];apsis=circle(mean+a['rotation']);out=calculate(dict(a['tr'],MoonApsis=apsis),True)['Moon'];new_el=delta(out[0]-a['sun']);original=delta(a['native_el']-ref['el']);after=delta(new_el-ref['el']);apserr=delta((a['mandocca']-a['rotation'])-mean)
  # Current-coordinate rotation equivalence is a symmetry test, not an independent time solution.
  row={k:v for k,v in a.items() if k!='tr'};row.update(ref_el=ref['el'],reference_mean_apsis=mean,mean_apsis_error_deg=apserr,baseline_phase_error_deg=original,ref_apsis_phase_error_deg=after,ref_apsis_phase_change_deg=delta(new_el-a['native_el']),ref_apsis_lunar_latitude_deg=out[1],ref_apsis_karna=out[2],one_minute_clock_effect_deg=delta(a['clock_plus_el']-a['clock_minus_el'])/2,apsis_symmetric_effect_deg=delta(a['apsis_plus_effect']-a['apsis_minus_effect'])/2)
  counts['apsis_improved']+=abs(after)<abs(original);counts['apsis_worsened']+=abs(after)>abs(original);counts['apsis_equal']+=abs(after)==abs(original)
  for label in ('all',a['phase'],a['rtu'],a['ayana']):
   for k in ('baseline_phase_error_deg','ref_apsis_phase_error_deg','ref_apsis_phase_change_deg','mean_apsis_error_deg','one_minute_clock_effect_deg','apsis_symmetric_effect_deg','frame_rotation_effect'):group[label][k].append(row[k])
  rows.append(row);log('reference_mean_apsis_control',**row)
 assert f==frozen() and all(hash_file(BASE/k)==v for k,v in hashes.items())
 summary=dict(count=len(rows),metrics={k:{n:error_metrics(v) for n,v in d.items()} for k,d in group.items()},counts=dict(counts),source_hashes=hashes,forecast_sha256=prior['summary']['forecast_sha256'])
 log('decision',summary=summary,limitations=['Swiss mean apogee is a distinct reference convention, not proof of original historical mandocca','clock offset is confounded with phase and epoch without independent timing anchor','common-frame shift is a coordinate gauge; plane tilt and local rotation are separate effects','the reference-only apsis transplant is not a complete eclipse-contact simulation'])
 return dict(definitions=dict(profile='historically trained mean overlay; strict engine constants unchanged',reference='Swiss mean apogee, projected into same instantaneous plane; UT clock',intervention='replace only mandocca in frozen tracks, recalculate native lunar manda, latitude and karna at common reference UT',controls='symmetric ±1 degree apsis and ±1 minute clock, plus 1-degree common longitude origin rotation',interpretation='point sensitivity, not calibrated prediction, not proof of unique cause; no contact or event re-root'),summary=summary,rows=rows)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 with investigation('clock_frame_mandocca',question='Diagnose clock, coordinate origin and lunar manda sensitivity for all 668 phases',sources=['I.4–5','III.2–5','III.10','III.18–24','IV.3','IV.33–34','IV.41–42','IV.48'],units='UT JD; degrees; minutes; yojana',backend='frozen historical mean overlay, Swiss reference only') as log:
  result=run(Swiss(a.lib,a.ephe),log);Path(a.out).write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
