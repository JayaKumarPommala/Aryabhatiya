"""Join existing sealed reference-only experiments; no model fitting or new predictions."""
import hashlib,json
from collections import Counter
from pathlib import Path
from diagnostics import investigation
from swiss_full_scale import frozen

BASE=Path(__file__).resolve().parent
NAMES=('swiss_eclipse_trace','swiss_ujjain_audit','swiss_karna_apex','swiss_node_factors','swiss_parallax_plane','swiss_pata_epoch')
def run(log):
    paths={n:BASE/'validation'/f'{n}.json' for n in NAMES}
    hashes={n:hashlib.sha256(p.read_bytes()).hexdigest() for n,p in paths.items()}
    data={n:json.loads(p.read_text()) for n,p in paths.items()}
    indices={n:{r['k']:r for r in d['phase_results']} for n,d in data.items()}
    ids=set(indices[NAMES[0]])
    assert len(ids)==668 and all(set(v)==ids for v in indices.values())
    rows=[]
    for k in sorted(ids):
        t,u,ka,n,p,pa=(indices[x][k] for x in NAMES)
        assert all(r['reference_ut']==t['reference_ut'] and r['rtu']==t['rtu'] and r['ayana']==t['ayana'] for r in (u,ka,n,p,pa))
        row=dict(k=k,reference_ut=t['reference_ut'],phase=t['phase'],rtu=t['rtu'],ayana=t['ayana'],
          expected_global=u['expected_global'],baseline_global=u['previous_mean'],expected_local=u['reference_local'],baseline_local=u['local_types']['mean'],
          phase_error_min=t['mean_error_min'],latitude_factors=n['contributions_deg'],latitude_masks=n['masks'],
          node_common=pa['common']['mean'],gati=p['gati'],karna_global=ka['global_types'],karna_local=ka['local_types'],
          plane_global=p['global_types'],plane_local=p['local_types'],other_global=u['global_types'],other_local=u['local_types'],
          latitude_class_masks=n.get('latitude_only_class_masks'))
        rows.append(row);log('phase_join',**row,source_native_seasonal_context='see sealed source audits',interpretation='reference-only controls; not independent constants')
    assert all(hashlib.sha256(paths[n].read_bytes()).hexdigest()==h for n,h in hashes.items())
    return dict(definition={'profile':'historically trained mean overlay; Swiss comparisons at reference time where source specifies','warning':'Integrated record of prior experiments; not full factorial attribution of all parameters. Class masks computed only for 17 residuals. Comparators have different interventions; attribution is not causal proof.','missing':['independent clock versus frame intervention','independent solar and lunar phase and mandocca interventions for every phase','all-parameter interaction and uncertainty analysis','independent observations with measurement uncertainty for every phase'],'sources':['Āryabhaṭīya I.4, I.6–8, III.2–5, III.18–21, IV.3, IV.33–34, IV.38–42, IV.48; source passages linked in component audits'],'source_hashes':hashes,'constants':frozen()},summary=dict(phases=len(rows),season_counts=dict(Counter(r['rtu'] for r in rows)),ayana_counts=dict(Counter(r['ayana'] for r in rows)),latitude_residual_masks=sum(r['latitude_class_masks'] is not None for r in rows),forecast_sha256=data['swiss_parallax_plane']['summary']['forecast_sha256'],latitude_case_matches=data['swiss_node_factors']['summary']['case_matches']),rows=rows)
if __name__=='__main__':
    with investigation('parameter_attribution_join',question='Which existing tests constrain eclipse parameter attribution?',sources=['I.4','I.6–8','III.2–5','III.18–21','IV.3','IV.33–34','IV.38–42','IV.48'],units='UT, degrees, minutes',backend='sealed historical mean overlay; Swiss reference controls') as log:
        out=run(log);(BASE/'validation/parameter_attribution_audit.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n');log('result',summary=out['summary'],limitations=out['definition']['missing'])
