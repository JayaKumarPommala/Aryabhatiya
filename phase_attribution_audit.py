"""Common-clock Sun/Moon phase decomposition, reference-only diagnostic."""
import argparse,json,math
from collections import defaultdict
from pathlib import Path
from aryabhatiya import calendar_jd,delta
from swiss_full_scale import Swiss,Clock,BASE,frozen,seal,hash_file
from swiss_ujjain_audit import state,relative_reference
from swiss_gati_audit import OLD,TRACE,gati
from diagnostics import investigation
from intersection_audit import RE
from kali_drift_forecast import error_metrics

INPUT=BASE/'validation/parameter_attribution_audit.json'
def run(sw,log):
 d=json.loads(OLD.read_text()); t=json.loads(TRACE.read_text()); source=json.loads(INPUT.read_text());before=frozen()
 assert before==d['frozen'] and sw.files==d['ephe']['files']
 checks={str(p.relative_to(BASE)):hash_file(p) for p in (OLD,TRACE,INPUT)}
 cl=Clock(t['epoch']['mean_seed'],d['rotation'],dict(d['models'],**t['mean_models']))
 prepared=[]
 for row in source['rows']:
  j=calendar_jd(row['reference_ut']);z=state(cl,j);n=state(cl,j,'native');g=gati(lambda x:state(cl,x),j)
  record=dict(k=row['k'],jd=j,reference_ut=row['reference_ut'],phase=row['phase'],rtu=row['rtu'],ayana=row['ayana'],native=z,strict=n,gati=g)
  prepared.append(record);log('native_before_reference',**record)
 native_seal=seal(prepared);log('native_sealed',sha256=native_seal,count=len(prepared))
 rows=[];groups=defaultdict(lambda:defaultdict(list))
 for a in prepared:
  j=a['jd'];s=sw.state(j); rr=relative_reference(sw,j);z=a['native']; n=a['strict'];g=a['gati'];refsun=s['bodies']['Sun'][0];refmoon=s['bodies']['Moon'][0]
  nsun=(z['sun']-z['rotation'])%360;nmoon=(z['moon']-z['rotation'])%360
  se=delta(nsun-refsun);me=delta(nmoon-refmoon);pe=delta(delta(z['moon']-z['sun'])-rr['el'])
  closure=delta((me-se)-pe);assert abs(closure)<1e-8
  gref=(delta(relative_reference(sw,j+1/1440)['el']-relative_reference(sw,j-1/1440)['el'])/(2/1440))
  row=dict(k=a['k'],reference_ut=a['reference_ut'],phase=a['phase'],rtu=a['rtu'],ayana=a['ayana'],context=z['context'],
     sun_error_deg=se,moon_error_deg=me,relative_phase_error_deg=pe,phase_identity_closure_deg=closure,
     native_relative_speed_deg_day=g['relative'],reference_relative_speed_deg_day=gref,
     phase_equivalent_minutes=pe/g['relative']*1440,
     sun_distance_earth_radii=z['s']/RE,moon_distance_earth_radii=z['mo']/RE,
     sun_distance_error_earth_radii=z['s']/RE-rr['s'],moon_distance_error_earth_radii=z['mo']/RE-rr['mo'],
     reference_sun_distance_earth_radii=rr['s'],reference_moon_distance_earth_radii=rr['mo'],
     mandocca_projected=(z['tr']['MoonApsis']-z['rotation'])%360,reference_osculating_mandocca=s['tracks']['MoonApsis'],
     strict_relative_phase_error_deg=delta(delta(n['moon']-n['sun'])-rr['el']))
  for group in ('all',a['phase'],a['rtu'],a['ayana']):
   for k in ('sun_error_deg','moon_error_deg','relative_phase_error_deg','phase_equivalent_minutes','strict_relative_phase_error_deg','sun_distance_error_earth_radii','moon_distance_error_earth_radii'):groups[group][k].append(row[k])
  log('common_clock_comparison',**row);rows.append(row)
 assert all(hash_file(BASE/p)==h for p,h in checks.items()) and frozen()==before
 summary=dict(count=len(rows),native_seal=native_seal,forecast_sha256=source['summary']['forecast_sha256'],metrics={k:{q:error_metrics(v) for q,v in vs.items()} for k,vs in groups.items()},hashes=checks)
 log('decision',summary=summary,limitations=['individual Sun and Moon projected errors depend on frame alignment','phase-equivalent minutes is not an independently measured clock error','osculating lunar apsis is not identical to a historical mean mandocca','distances use different unit systems until normalized','no all-parameter factorial or timing/contact classification intervention'])
 return dict(definitions=dict(profile='historically calibrated overlay, also strict native relative phase',reference='Swiss geometric projected ecliptic, UT, strict SWIEPH',method='At common clock compare projected longitudes. Subtract individual signed angular errors to close relative phase; reference not fed back to engine.',limitations=['Frame and clock errors remain confounded with individual longitudes','Osculating reference mandocca is not a directly interchangeable mean element','No full factorial all-parameter attribution or new eclipse event prediction']),summary=summary,rows=rows)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 with investigation('phase_attribution',question='Separate Sun and Moon common-clock phase residuals',sources=['I.4','III.2–5','III.18–21','IV.3','IV.34','IV.41–42'],units='UT JD; degrees; yojana and Earth radii; minutes',backend='strict native and fixed historical overlay vs Swiss') as log:
  out=run(Swiss(a.lib,a.ephe),log);Path(a.out).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
