"""Fixed daily geocentric geometric DE441 longitude/latitude observations.
These are ephemeris surrogates, not raw instrument measurements. No eclipse
catalogue, target phases, observer location or orbital elements are used.
"""
import json, subprocess, re, hashlib
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from diagnostics import investigation
from aryabhatiya import calendar_jd
ROOT=Path(__file__).resolve().parents[1]
START,STOP='2024-11-01','2026-12-29'
SOURCE='https://ssd.jpl.nasa.gov/api/horizons.api'

def fetch_one(body):
    params=dict(format='text',COMMAND=f"'{body}'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",
                EPHEM_TYPE="'VECTORS'",CENTER="'500@399'",START_TIME=f"'{START}'",
                STOP_TIME=f"'{STOP}'",STEP_SIZE="'1 d'",TIME_TYPE="'UT'",
                OUT_UNITS="'KM-S'",REF_PLANE="'ECLIPTIC'",CSV_FORMAT="'YES'",VEC_TABLE="'1'")
    url=SOURCE+'?'+urlencode(params)
    raw=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','90',url],text=True)
    assert re.search(rf'Target body name: .*\({body}\).*source: DE441',raw)
    assert re.search(r'Center body name: .*\(399\).*source: DE441',raw)
    assert all(s in raw for s in ['Ecliptic of J2000.0','KM-S','JDUT','$$SOE','$$EOE'])
    rows=[]
    for line in raw.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines():
        v=line.split(',');rows.append([float(v[0]),*[float(x) for x in v[2:5]]])
    first,last=calendar_jd(START),calendar_jd(STOP)
    assert len(rows)==int(last-first)+1 and all(r[0]==first+i for i,r in enumerate(rows))
    return body,url,rows,hashlib.sha256(raw.encode()).hexdigest()

if __name__=='__main__':
    with investigation('somesvara_geocentric_observation_inputs',source=SOURCE,
                       center='Earth center 399, not a surface observer',frame='geometric J2000 ecliptic',
                       time='UT daily 00:00',verses=['4.48'],schedule=[START,STOP]) as log:
        with ThreadPoolExecutor(max_workers=2) as pool: data=list(pool.map(fetch_one,('10','301')))
        for body,url,rows,sha in data:log('reference_fetch',body=body,url=url,rows=len(rows),raw_sha256=sha)
        result=dict(source=SOURCE,model='DE441',frame='geometric J2000 ecliptic KM-S position only',
                    center='500@399 Earth center',time='UT',schedule=[START,STOP],cadence_days=1,
                    queries=[dict(body=b,url=u,raw_sha256=h) for b,u,r,h in data],
                    rows=[[a[0],a[1:],b[1:]] for a,b in zip(data[0][2],data[1][2])])
        (ROOT/'evidence/geocentric_daily.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
        log('complete',count=len(result['rows']))
        print(len(result['rows']), 'geocentric daily samples')
