"""Quantify unwrapped mean-node/apogee residual rates without changing Arya."""
import bisect, hashlib, json
from pathlib import Path
import swisseph as swe
import canon as c
from aryabhatiya import calendar_jd, delta
from diagnostics import investigation
from lahiri_reference_audit import swiss
from mean_node_apogee_seed_audit import seeds, state

SOURCE=Path('mean_seed_drift_results.json')
POINTS=(('Kali zero',c.EPOCH_UT),('499 CE',calendar_jd('0499-01-01T12:00:00Z')),('1900 CE',calendar_jd('1900-01-01T12:00:00Z')),('2000 CE',calendar_jd('2000-01-01T12:00:00Z')),('2010 CE',calendar_jd('2010-01-01T12:00:00Z')),('2020 CE',calendar_jd('2020-01-01T12:00:00Z')),('2026 CE',calendar_jd('2026-12-31T12:00:00Z')))

def checkpoint(label,jd,seed,trace):
    jds=[r['jd_ut'] for r in trace]
    i=max(0,bisect.bisect_right(jds,jd)-1)
    q=state(jd,'both',seed)
    refnode=swiss(jd,swe.MEAN_NODE,True)[0]; refapog=swiss(jd,swe.MEAN_APOG,True)[0]
    raw_node=delta(q['pata']-refnode);raw_apog=delta(q['mandocca']-refapog)
    unode=trace[i]['node_unwrapped']+delta(raw_node-trace[i]['node_wrapped'])
    uapog=trace[i]['apogee_unwrapped']+delta(raw_apog-trace[i]['apogee_wrapped'])
    return dict(label=label,jd_ut=jd,elapsed_days=jd-c.EPOCH_UT,node_seeded_unwrapped_deg=unode,apogee_seeded_unwrapped_deg=uapog,node_wrapped_deg=raw_node,apogee_wrapped_deg=raw_apog,arya_node_deg=q['pata'],swiss_node_deg=refnode,arya_apogee_deg=q['mandocca'],swiss_apogee_deg=refapog,season=q['season'])

def interval(a,b):
    centuries=(b['jd_ut']-a['jd_ut'])/36525
    return dict(start=a['label'],end=b['label'],centuries=centuries,node_drift_deg=b['node_seeded_unwrapped_deg']-a['node_seeded_unwrapped_deg'],node_deg_century=(b['node_seeded_unwrapped_deg']-a['node_seeded_unwrapped_deg'])/centuries,apogee_drift_deg=b['apogee_seeded_unwrapped_deg']-a['apogee_seeded_unwrapped_deg'],apogee_deg_century=(b['apogee_seeded_unwrapped_deg']-a['apogee_seeded_unwrapped_deg'])/centuries)

def main():
    with investigation('mean_pata_mandocca_drift_rates',question='Measure integrated mean-node and mean-apogee residual rates by epoch without changing Arya',sources=['Aryabhatiya I.4–8 III.2–5 IV.3','Bhaskara I and Somesvara commentaries','Swiss Ephemeris mean node/apogee documentation'],units='UT JD, degrees, Julian centuries',backend='frozen Arya; Swiss 2.10.03 Moshier, Lahiri mode 1') as log:
        raw=SOURCE.read_bytes();data=json.loads(raw);seed=seeds();trace=data['drift']
        if len(data['rows'])!=668:raise AssertionError('incomplete phase sample')
        max_step=max(abs(delta(trace[i][k]-trace[i-1][k])) for i in range(1,len(trace)) for k in ('node_wrapped','apogee_wrapped'))
        if max_step>=90:raise AssertionError('ambiguous residual unwrapping')
        checks=[]
        for label,jd in POINTS:
            q=checkpoint(label,jd,seed,trace);checks.append(q);log('checkpoint',**q)
        rates=[]
        for i,j in ((0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(1,6),(2,6),(3,6)):
            q=interval(checks[i],checks[j]);rates.append(q);log('interval',**q)
        log('decision',source_sha256=hashlib.sha256(raw).hexdigest(),max_sample_step_deg=max_step,phase_count=len(data['rows']),remaining='no model change; eclipse differences not resolved')
        print(json.dumps(dict(source_sha256=hashlib.sha256(raw).hexdigest(),definitions=dict(reference='Swiss 2.10.03 Moshier; mean elements, Lahiri, ecliptic of date, no nutation, UT',sign='seeded Arya minus Swiss, unwrapped using five-Julian-year samples',units='degrees per Julian century (36525 days)',warning='Kali 3102 BCE is beyond the documented 3000 BCE lunar fit; mean-element conventions and native-to-Lahiri alignment are assumptions',scope='phase and lunar latitude only, no global eclipse contacts or satellite-image validation'),max_sample_step_deg=max_step,checkpoints=checks,intervals=rates,phase_summary=data['summary'],seasonal=data['seasonal'],ayanas=data['ayanas'],constants_changed=False,baseline_changed=False,forecast_changed=False),ensure_ascii=False,indent=2,allow_nan=False))

if __name__=='__main__':main()
