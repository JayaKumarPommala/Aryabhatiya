"""Date-level observation replay; no pixel, timing or shadow-path inference."""
import argparse,json
from functools import lru_cache
from pathlib import Path
import canon as c
from aryabhatiya import calendar_jd
from diagnostics import investigation
from swiss_full_scale import Swiss,Clock,BASE,H,frozen,hash_file,seal,jdut
from swiss_eclipse_trace import phase_root,extrema
from swiss_ujjain_audit import state,global_geometry
from swiss_gati_audit import OLD,TRACE
SOURCES=BASE/'evidence/isro_eclipse_sources.json'
PRIOR=BASE/'validation/swiss_eclipse_trace.json'
PHASE=BASE/'validation/swiss_pata_epoch.json'
def run(sw,log):
 old=json.loads(OLD.read_text());t=json.loads(TRACE.read_text());earlier=json.loads(PRIOR.read_text());ph=json.loads(PHASE.read_text());original=frozen();assert original==old['frozen'] and sw.files==old['ephe']['files'];hashes={str(p.relative_to(BASE)):hash_file(p) for p in (OLD,TRACE,PRIOR,PHASE,SOURCES)}
 clock=Clock(t['epoch']['mean_seed'],old['rotation'],dict(old['models'],**t['mean_models']));traces={}
 for r in ph['phase_results']:
  z=state(clock,r['native_phase']['jd']);g=global_geometry(z,r['k']%2==0,'mean');traces[r['k']]=dict(jd=z['jd'],context=z['context'],geometry=g);log('native_phase',k=r['k'],state=z,geometry=g)
 assert len(traces)==668;rec=0
 for k,a in traces.items():
  for n in (6,12,24):
   b=traces.get(k+2*n)
   if b:rec+=1;log('season_transfer',k=k,lunations=n,first=a,second=b,opposite_ayana=a['context']['ayana']!=b['context']['ayana'])
 log('native_all_phase_sealed',sha256=seal(traces),n=668)
 # Recompute both profiles before consulting independent observation descriptions.
 calculated=[]
 for k in (126416,126686):
  profiles={}
  for p in ('historical_overlay','native'):
   j=phase_root(clock,c.EPOCH_UT+k*H,0,p);f=lru_cache(None)(lambda x:global_geometry(state(clock,x,p),True,'mean'));g=extrema(f,j,True,lambda x:dict(state=state(clock,x,p),geometry=f(x)))
   log('event_native_geometry',k=k,profile=p,phase=state(clock,j,p),geometry=g)
   profiles[p]=dict(phase_jd=j,phase_ut=jdut(j),global_type=g['type'],minima={n:{q:v[q] for q in ('gap','ut','ingress','egress','duration_min')} for n,v in g['minima'].items()})
  calculated.append(dict(k=k,profiles=profiles))
 log('event_predictions_sealed',sha256=seal(calculated))
 sources=json.loads(SOURCES.read_text());refs={r['k']:r for r in earlier['phase_results']};obs={e['k']:e for e in sources['entries']};results=[]
 for item in calculated:
  k=item['k'];r=refs[k];o=obs[k];p=item['profiles']['historical_overlay'];assert p['global_type']==r['mean']
  row=dict(k=k,source_id=o['id'],observation=o['observation'],independent_observation=o['independent_observation'],source=o['source'],raw_frames_obtained=False,shadow_position_verdict='not evaluated: calibrated georeferenced frames unavailable',contact_timing_verdict='not evaluated: independent observation timestamps unavailable',aryabhata_profiles=item['profiles'],swiss_global_type=r['expected'],swiss_syzygy_ut=r['reference_ut'],overlay_phase_minus_swiss_minutes=(p['phase_jd']-calendar_jd(r['reference_ut']))*1440,overlay_presence_matches_report=p['global_type']!='none',native_presence_matches_report=item['profiles']['native']['global_type']!='none',limitations=o['qualification'])
  results.append(row);log('qualitative_and_reference_comparison',**row)
 assert original==frozen() and all(hash_file(BASE/p)==h for p,h in hashes.items())
 summary=dict(phase_count=len(traces),recurrence_count=rec,events=len(results),quantitative_satellite_validations=0,raw_frame_count=0,forecast_sha256=ph['summary']['forecast_sha256'],source_hashes=hashes)
 log('decision',summary=summary,limitations=sources['decision'])
 return dict(definitions=dict(observation='reported eclipse shadow present on stated calendar date, without frame-level measurement',comparison='model global classification and geocentric syzygy only; Swiss is not an observation',profile='fixed historically calibrated overlay and separate unadjusted native; no recalibration',qualification=sources['decision'],units='UT proleptic Gregorian; minutes; yojana'),summary=summary,results=results,sources=sources)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 with investigation('isro_satellite_availability',question='Are agency eclipse frames quantitatively usable and what do frozen models predict on these two dates?',sources=['Āryabhaṭīya I.4–8, III.2–5, IV.3, IV.33–34, IV.39–42, IV.48','Bhāskara I and Someśvara GRETIL','ESA Chandrayaan-1 mission context','ISRO-affiliated INSAT-3D quicklook'],units='UT JD, degrees, yojana, minutes',backend='frozen historic overlay and strict native; Swiss reference only') as log:
  result=run(Swiss(a.lib,a.ephe),log);Path(a.out).write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
