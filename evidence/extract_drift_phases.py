"""Parse NASA's minute-rounded phases as an independent holdout only."""
from pathlib import Path
import hashlib,json,re
from diagnostics import investigation
from aryabhatiya import calendar_jd
ROOT=Path(__file__).resolve().parents[1]
MONTHS='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
SOURCES={1901:'https://eclipse.gsfc.nasa.gov/phase/phases1901.html',
         2001:'https://eclipse.gsfc.nasa.gov/phase/phases2001.html'}
def extract(log):
    rows=[];hashes={}
    for start,url in SOURCES.items():
        p=ROOT/f'.aryabhatiya/drift_split/phases{start}.html'
        raw=p.read_text();hashes[url]=hashlib.sha256(p.read_bytes()).hexdigest()
        year=None
        for line in raw.splitlines():
            if re.match(r'^ \d{4} +.*\d\dh\d\dm',line):year=int(line[:5])
            if year is None or not (2000<=year<=2026):continue
            for col,angle in ((8,0),(44,180)):
                chunk=line[col:col+13]
                if len(chunk)!=13 or chunk[:3] not in MONTHS:continue
                m,d,t=chunk.split()
                tag=line[col+14:col+15].strip()
                rows.append(dict(angle=angle,ut=f'{year}-{MONTHS.index(m)+1:02d}-{int(d):02d}T{t}:00',eclipse_flag=tag))
    rows.sort(key=lambda x:x['ut'])
    assert len({r['ut'] for r in rows})==len(rows) and 660<len(rows)<680
    assert all(a['angle']!=b['angle'] and 12<calendar_jd(b['ut'])-calendar_jd(a['ut'])<18 for a,b in zip(rows,rows[1:]))
    prior=json.loads((ROOT/'evidence/nasa_quarter_phases_2021_26.json').read_text())
    a={(r['angle'],r['ut']) for r in rows if r['ut'][:4]>='2021'}
    b={(r['angle'],r['ut']) for r in prior['phases'] if r['angle'] in (0,180)}
    assert a==b
    return dict(sources=SOURCES,raw_sha256=hashes,notes='NASA GSFC minute-rounded UT apparent phase clocks; reference only; source eclipse flags not scored as contacts.',phases=rows)
if __name__=='__main__':
    with investigation('drift_split_phase_reference',sources=SOURCES,period='2000–2026',units='UT minute precision') as log:
        q=extract(log);p=ROOT/'evidence/nasa_phases_holdout_2000_26.json'
        p.write_text(json.dumps(q,separators=(',',':'))+'\n');log('sealed',count=len(q['phases']),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
