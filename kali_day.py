"""Carry Nīlakaṇṭha's dated solar record to a Gregorian date, then count back."""
from datetime import date, datetime
import json
import sys
from zoneinfo import ZoneInfo

from diagnostics import investigation
from epoch_audit import audit, julian_date, julian_day_number


def backtrack(day, event):
    # SE08238. This dated pairing supplies a scale origin without reading canon.py.
    jdn = day.toordinal()+1721425
    anchor = julian_day_number('1467-03-06')
    elapsed = 1668478+jdn-anchor
    zero = jdn-elapsed
    event('date_difference', jdn=jdn, anchor_jdn=anchor, elapsed=elapsed,
          weekday=day.weekday(), expected_weekday=(4+elapsed)%7)
    if day.weekday() != (4+elapsed)%7:
        raise ValueError('Friday weekday check failed')
    rows = []
    # Only now consult the other observer's candidate search.
    search = audit()
    for r in search['comparisons']:
        # All matched events have TD and UT maxima on the same civil date.
        source_jdn = julian_day_number(r['date_td'])
        if source_jdn != search['single_daylight_candidate']+r['kali']+r['catalogue_minus_record_days']:
            raise ValueError('Check for midnight rollover')
        interval = jdn-source_jdn
        value = r['kali']+interval
        row = dict(id=r['id'],source_day=r['kali'],source_jdn=source_jdn,
                   interval_days=interval,value=value,residual_days=value-elapsed)
        event('backtrack_control',expected=elapsed,**row)
        rows.append(row)
    return dict(date=day.isoformat(),jdn=jdn,anchor_jdn=anchor,interval_days=jdn-anchor,
                elapsed=elapsed,ordinal_day=elapsed+1,zero_jdn=zero,zero_julian=julian_date(zero),
                weekday_monday_zero=day.weekday(),controls=rows)


if __name__ == '__main__':
    with investigation('kali_date',input=sys.argv[1:],calendar='Gregorian date, Julian eclipse',
                       evidence=['SE08238','Nīlakaṇṭha 1668478','I.5','III.5','Siddhāntadīpikā'],
                       backend='civil dates in days, elapsed count') as log:
        d = (date.fromisoformat(sys.argv[1]) if len(sys.argv)>1
             else datetime.now(ZoneInfo('America/Chicago')).date())
        print(json.dumps(backtrack(d,log),indent=2))
