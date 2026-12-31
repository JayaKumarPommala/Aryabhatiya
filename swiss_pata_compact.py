"""Loss-conscious reviewed reader payload; full reviewed ledger remains in evidence."""
import argparse,json
from pathlib import Path
from swiss_full_scale import hash_file
from diagnostics import investigation

MILESTONES=('0499','1000','1500','1900','2000','2026')
def compact_data(d,full_hash):
    # All annual drift measurements are retained, with full vectors at
    # milestones and endpoints. Detailed annual / phase vectors remain in
    # the full repo ledger (and the diagnostic logger).
    d['summary']['full_ledger_sha256']=full_hash
    d['summary']['full_ledger_path']='evidence/swiss_pata_epoch_full.json'
    annual=d['annual']
    d['annual']=[v if i==0 or i==len(annual)-1 or v['ut'].startswith(MILESTONES) else
        {k:v[k] for k in ('jd','ut','drift_mean_deg','drift_osculating_deg')} for i,v in enumerate(annual)]
    casekeys={r['k'] for r in d['cases']}
    for r in d['phase_results']:
        r['native_phase']={k:r['native_phase'][k] for k in ('jd','node','moon','u','axis','beta')}
        r['reference']={k:r['reference'][k] for k in ('mean','node','u_mean','u','beta','inclination','mean_rate','node_rate')}
        r['common']={p:{k:v[k] for k in ('node_projected','u','beta','projected_rate','node_error_mean','node_error_osculating','u_error_mean','u_error_osculating','beta_error')} for p,v in r['common'].items()}
    d['cases']=[r for r in d['phase_results'] if r['k'] in casekeys]
    return d

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('full');p.add_argument('out');a=p.parse_args()
    with investigation('swiss_pata_compact',question='Reviewed site payload; preserve complete separate repository ledger') as log:
        d=json.loads(Path(a.full).read_text());h=hash_file(a.full)
        v=compact_data(d,h);Path(a.out).write_text(json.dumps(v,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
        log('compact_payload',full_sha256=h,phases=len(v['phase_results']),annual=len(v['annual']),observations=len(v['observations']))
