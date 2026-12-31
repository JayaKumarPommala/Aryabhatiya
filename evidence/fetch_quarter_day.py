"""Regular quarter-day data for the causal lead-time test. No target dates."""
import hashlib,json,re,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode
from aryabhatiya import calendar_jd
from diagnostics import investigation

ROOT=Path(__file__).resolve().parents[1]
SOURCE='https://ssd.jpl.nasa.gov/api/horizons.api'
SCHEDULES={'recent':('2024-11-01','2026-12-29'),
           'transfer':('2020-11-01','2022-12-31'),
           'middle':('2022-11-01','2025-01-01')}

def fetch_one(body,start,stop):
    params=dict(format='text',COMMAND=f"'{body}'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",
                EPHEM_TYPE="'VECTORS'",CENTER="'500@399'",START_TIME=f"'{start}'",
                STOP_TIME=f"'{stop}'",STEP_SIZE="'6 h'",TIME_TYPE="'UT'",
                OUT_UNITS="'KM-S'",REF_PLANE="'ECLIPTIC'",CSV_FORMAT="'YES'",VEC_TABLE="'1'")
    url=SOURCE+'?'+urlencode(params)
    raw=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','120',url],text=True)
    assert re.search(rf'Target body name: .*\({body}\).*source: DE441',raw)
    assert re.search(r'Center body name: .*\(399\).*source: DE441',raw)
    assert all(s in raw for s in ['Ecliptic of J2000.0','KM-S','JDUT','$$SOE','$$EOE'])
    rows=[]
    for line in raw.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines():
        v=line.split(',');rows.append([float(v[0]),*[float(x) for x in v[2:5]]])
    first,last=calendar_jd(start),calendar_jd(stop)
    assert len(rows)==int((last-first)*4)+1 and all(r[0]==first+i/4 for i,r in enumerate(rows))
    return body,url,rows,hashlib.sha256(raw.encode()).hexdigest()

if __name__=='__main__':
    for name,(start,stop) in SCHEDULES.items():
        with investigation('quarter_day_position_inputs',source=SOURCE,profile=name,schedule=[start,stop],
                           center='500@399 Earth centre',units='UT JD, J2000 ecliptic positions km',cadence_days=.25) as log:
            with ThreadPoolExecutor(max_workers=2) as pool:
                data=list(pool.map(lambda b:fetch_one(b,start,stop),('10','301')))
            for body,url,rows,sha in data:log('reference_fetch',body=body,url=url,rows=len(rows),raw_sha256=sha)
            result=dict(source=SOURCE,model='DE441',frame='geometric J2000 ecliptic KM positions',
                        center='500@399 Earth center',time='UT',schedule=[start,stop],cadence_days=.25,
                        queries=[dict(body=b,url=u,raw_sha256=h) for b,u,r,h in data],
                        rows=[[a[0],a[1:],b[1:]] for a,b in zip(data[0][2],data[1][2])])
            (ROOT/f'evidence/geocentric_quarter_{name}.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
            print(name,len(result['rows']),flush=True)
