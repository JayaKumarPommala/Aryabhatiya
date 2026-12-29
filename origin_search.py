"""Date the transmitted solar day numbers without a stored civil epoch or 499 CE."""
import csv
from pathlib import Path

from epoch_audit import SOLAR, LUNAR, julian_day_number, julian_date
from diagnostics import investigation

SPAN = Path(__file__).parent / 'evidence/eclipse_span.csv'
HOLDOUT = 1668478


def catalogue(east):
    tables = {'SE': {}, 'LE': {}}
    with SPAN.open() as f:
        for row in csv.DictReader(f):
            n = row['catalogue']
            carry, seconds = divmod(int(row['seconds_td'])-int(row['delta_t'])+240*east, 86400)
            jdn = julian_day_number(row['julian_td'])+carry
            tables[n[:2]][jdn] = (n, seconds)
    return tables['SE'], tables['LE']


def origins(solar, days):
    return sorted(set.intersection(*({j-k for j in solar} for k in days)))


def in_window(solar, b, days, width):
    return all(abs(solar[b+k][1]-43200) <= width*3600 for k in days)


def solve(event, east=75):
    solar, lunar = catalogue(east)
    # I.3–5. Monday = 0. Wednesday advances by three equal quarters.
    weekday = (2+3*((1582237500-4320000)//4)) % 7
    all_dates = origins(solar, SOLAR)
    fridays = [b for b in all_dates if b%7 == weekday]
    event('intersections', east=east, days=SOLAR, weekday=weekday,
          all_dates=all_dates, compatible=fridays)
    rows = []
    for b in fridays:
        times = [solar[b+k][1] for k in SOLAR]
        rows.append(dict(jdn=b, julian=list(julian_date(b)), local_seconds=times,
                         hits=[sum(abs(t-43200)<=w*3600 for t in times) for w in (6,8)]))
    strict = [r['jdn'] for r in rows if r['hits'][0]==len(SOLAR)]
    broad = [r['jdn'] for r in rows if r['hits'][1]==len(SOLAR)]
    event('solar_screens', candidates=rows, strict=strict, broad=broad)
    if len(strict)!=1:
        raise ValueError(f'Inconclusive solar screen {strict}')
    b, = strict
    # No lunar labels or ninth solar day participate in the selection.
    for r in rows:
        j = r['jdn']
        r['holdout'] = solar.get(j+HOLDOUT, (None,))[0]
        r['lunar_local_date'] = sum(j+k in lunar for k in LUNAR)
        r['lunar_night_ending'] = sum(j+k-shift in lunar and
            18*3600 <= lunar[j+k-shift][1]+(1-shift)*86400 < 30*3600
            for k in LUNAR for shift in (0,1))
    nights = [r['jdn'] for r in rows if r['lunar_night_ending']==len(LUNAR)]
    omissions = []
    for k in SOLAR:
        subset = tuple(x for x in SOLAR if x!=k)
        omissions.append([j for j in origins(solar,subset)
                          if j%7==weekday and in_window(solar,j,subset,6)])
    utc = catalogue(0)[1]
    result = dict(east=east, solar_events=len(solar), lunar_events=len(lunar),
                  matches=len(all_dates), friday=rows, strict=strict, broad=broad, nights=nights,
                  omitted_one=omissions, zero=b, julian=list(julian_date(b)),
                  solar_pairs=[[k,*solar[b+k]] for k in SOLAR+(HOLDOUT,) if b+k in solar],
                  lunar_ut_offsets=[next((d for d in (-1,0,1) if b+k+d in utc), None)
                                    for k in LUNAR])
    event('controls', **result)
    return result


def run(event):
    result = solve(event)
    result['sensitivity'] = [{k:r[k] for k in ('east','matches','strict','broad','nights')}
                             for r in (solve(event,73),solve(event,77))]
    return result


if __name__=='__main__':
    import json
    with investigation('independent_calendar',source='Siddhāntadīpikā, I.3–5, III.5, NASA 1–1500 CE',
                       calendar='Julian, mean solar seconds since midnight',backend='integer set intersection',
                       expected='all eight dates, weekday and 06–18 local hours') as log:
        print(json.dumps(run(log),indent=2))
