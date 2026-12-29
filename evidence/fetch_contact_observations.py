"""Two pre-2025 USNO/HMNAO predicted lunar eclipse contact surrogates.
JPL geometric positions supply signed latitude and relative true motion only.
No target eclipse or surface observation is used.
"""
import json, re, subprocess, hashlib
from urllib.parse import urlencode
from pathlib import Path
from diagnostics import investigation
from aryabhatiya import calendar_jd
ROOT=Path(__file__).resolve().parents[1]
SOURCE='https://ssd.jpl.nasa.gov/api/horizons.api'
EVENTS=[
 dict(date='2023-10-28',u1='19:34:30',mid='20:14:06',u4='20:53:36',phase='20:24:00',
     contacts='https://aa.usno.navy.mil/downloads/eclipses/eclipse_moon_2023_10.pdf',
     phase_source='https://aa.usno.navy.mil/calculated/moon/phases?date=2023-03-07&format=p&nump=50&submit=Get+Data'),
 dict(date='2024-09-18',u1='02:11:48',mid='02:44:18',u4='03:16:48',phase='02:34:00',
     contacts='https://aa.usno.navy.mil/downloads/eclipses/eclipse_moon_2024_09.pdf',
     phase_source='https://aa.usno.navy.mil/calculated/moon/phases?date=2024-08-31&format=p&nump=8&submit=Get+Data')]
if __name__=='__main__':
    with investigation('somesvara_pre2025_contacts',source='USNO/HMNAO predicted contact tables and JPL DE441',
                       note='predicted times, not measured contact times',verses=['4.48'],center='500@399') as log:
        dates=sorted({round(calendar_jd(e['date']+'T'+e[k])+d,9)
                      for e in EVENTS for k in ('mid','phase') for d in (-.5,0,.5)})
        result={}
        for name,body in [('sun','10'),('moon','301')]:
            params=dict(format='text',COMMAND=f"'{body}'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",
                EPHEM_TYPE="'VECTORS'",CENTER="'500@399'",TLIST="'"+' '.join(f'{x:.9f}' for x in dates)+"'",
                TLIST_TYPE="'JD'",TIME_TYPE="'UT'",OUT_UNITS="'KM-S'",REF_PLANE="'ECLIPTIC'",CSV_FORMAT="'YES'",VEC_TABLE="'1'")
            url=SOURCE+'?'+urlencode(params)
            raw=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','60',url],text=True)
            assert re.search(rf'Target body name: .*\({body}\).*source: DE441',raw)
            assert re.search(r'Center body name: .*\(399\).*source: DE441',raw)
            assert all(s in raw for s in ['Ecliptic of J2000.0','KM-S','JDUT','$$SOE','$$EOE'])
            rows=[]
            for line in raw.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines():
                v=line.split(',');rows.append([float(v[0]),*[float(x) for x in v[2:5]]])
            assert len(rows)==len(dates) and all(abs(r[0]-x)<2e-8 for r,x in zip(rows,dates))
            result[name]=rows
            log('query',body=body,url=url,rows=len(rows),sha256=hashlib.sha256(raw.encode()).hexdigest())
        out=dict(events=EVENTS,model='DE441',source=SOURCE,center='500@399',time='UT',
                 frame='geometric J2000 ecliptic',rows=[[a[0],a[1:],b[1:]] for a,b in zip(result['sun'],result['moon'])])
        (ROOT/'evidence/pre2025_contacts.json').write_text(json.dumps(out,indent=2)+'\n')
        log('complete',samples=len(dates))
