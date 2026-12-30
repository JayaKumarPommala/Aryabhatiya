"""Trace and cross-check the untouched strict Python and C11 eclipse backends.

Independent native calendar sweep; no NASA or validation input.
The compiled C arithmetic is a black box at the Python call boundary.
"""
import json
from math import isclose
from aryabhatiya import Engine, calendar_jd, delta, track, longitude
import canon as c
from kali_state_audit import Clock,source_counts
from solar_manda_audit import START,END
from gola import eclipse,discs
from diagnostics import investigation
from calculation_trace import trace_calculations

def backend_trace(log,only=None):
    cl=Clock(source_counts());py=Engine();native=Engine(native=True)
    a,b=(calendar_jd(d)-c.EPOCH_UT for d in (START,END))
    rows=[]
    with trace_calculations(log,label='strict ABH_ROOT Python and C11 boundary',samples=1) as coverage:
        for k in range(int(a/float(cl.H))-2,int(b/float(cl.H))+3):
            t,_=cl.phase(k,'direct')
            if not a<=t<b or only is not None and k not in only:continue
            n=cl.state(t,'direct')
            data={}
            for body in ('Sun','Moon','Rahu','Ketu'):
                v,w=py.longitude(body,t),native.longitude(body,t)
                x,y=py.latitude(body,t),native.latitude(body,t)
                u,z=py.speed(body,t),native.speed(body,t)
                data[body]=dict(python_lon=v,c11_lon=w,longitude_delta=delta(v-w),
                    python_lat=x,c11_lat=y,latitude_delta=x-y,
                    python_speed=u,c11_speed=z,speed_delta=u-z)
            s=discs(t)
            r=dict(k=k,angle=180*(k%2),day=t,state=n,bodies=data,discs=s,
                   phase_gap=delta(py.phase(t)-native.phase(t)),
                   exact_count_moon_delta=delta(n['moon']-data['Moon']['python_lon']),
                   exact_count_sun_delta=delta(n['sun']-data['Sun']['python_lon']))
            if k%2:
                # The public ABH_ROOT CLI is umbral-only; compare both actual
                # entry points on the same native phase, with no location.
                x,y=eclipse(py,t,False,None),eclipse(native,t,False,None)
                assert (x is None)==(y is None)
                r['python_kind']=x['kind'] if x else 'none'
                r['c11_kind']=y['kind'] if y else 'none'
                assert r['python_kind']==r['c11_kind']
                r['contacts_delta_s']=[(j['ahargana']-l['ahargana'])*86400 for j,l in zip(x['contacts'],y['contacts'],strict=True)] if x else []
            log('strict_backend_checkpoint',**r);rows.append(r)
    def largest(key):return max(abs(t[key]) for r in rows for t in r['bodies'].values())
    result=dict(count=len(rows),lunar_count=sum(r['angle']==180 for r in rows),rows=rows,
                coverage=dict(sorted(coverage.items())),max_longitude_delta_deg=largest('longitude_delta'),
                max_latitude_delta_deg=largest('latitude_delta'),max_speed_delta_deg_day=largest('speed_delta'),
                max_contact_delta_s=max((abs(v) for r in rows for v in r.get('contacts_delta_s',[])),default=0.),
                max_count_clock_delta_deg=max(abs(r[k]) for r in rows for k in ('exact_count_moon_delta','exact_count_sun_delta')))
    log('backend_summary',**{k:v for k,v in result.items() if k!='rows'})
    return result

if __name__=='__main__':
    with investigation('strict_backend_trace',convention='native elapsed Kali days; no reference data',question='Strict ABH_ROOT backend parity') as log:
        print(json.dumps(backend_trace(log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
