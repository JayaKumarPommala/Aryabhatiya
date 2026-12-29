"""Independent day-count test. No imports of the engine, epoch or JD adapter."""
import csv
import json
from pathlib import Path
from collections import Counter

# Parameśvara, Siddhāntadīpikā. Input excludes all published CE conversions.
SOLAR = (1643524,1647156,1648722,1652000,1653387,1655130,1655484,1655662)
LUNAR = (1652694,1653403,1654614,1655293,1655647)


def julian_day_number(text):
    y,m,d = map(int,text.split("-"))
    if m <= 2:
        y -= 1
        m += 12
    return 365*y + y//4 + (153*(m-3)+2)//5 + d + 1721117


def julian_date(number):
    c = number + 32082
    y = (4*c+3)//1461
    e = c-(1461*y)//4
    p = (5*e+2)//153
    return (y-4800+p//10, p+3-12*(p//10), e-(153*p+2)//5+1)


def read_catalogue():
    result = {'SE':{},'LE':{}}
    with Path(__file__).with_name("evidence").joinpath("catalogue.csv").open() as f:
        for row in csv.DictReader(f):
            h,m,s = map(int,row['greatest_td'].split(':'))
            sec = 3600*h+60*m+s-int(row['delta_t_s'])
            jdn = julian_day_number(row['julian']) + sec//86400
            result[row['series']][jdn] = dict(id=row['series']+row['number'],
                date_td=row['julian'], ut_seconds=sec%86400, type=row['type'])
    return result


def audit():
    cat = read_catalogue()
    # Gītikāpāda 3–5 and Kālakriyāpāda 5. Monday has index 0.
    period = 1582237500-4320000
    elapsed = 3*period//4
    weekday = (2+elapsed)%7
    scores = Counter(jdn-k for k in SOLAR for jdn in cat['SE'])
    full = sorted(base for base,n in scores.items() if n == len(SOLAR))
    friday = [base for base in full if base%7 == weekday]
    def daylight(base,lon,margin):
        hours = [((cat['SE'][base+k]['ut_seconds']/3600+lon/15)%24) for k in SOLAR]
        return sum(6-margin <= h <= 18+margin for h in hours)
    checks = [dict(jdn=b,julian=list(julian_date(b)),
                   daylight_hits=daylight(b,75,0),
                   broad_daylight_hits=daylight(b,75,2)) for b in friday]
    possible = [row['jdn'] for row in checks if row['daylight_hits']==len(SOLAR)]
    if len(possible) != 1:
        raise ValueError(f"Daylight test inconclusive: {possible}")
    base, = possible
    year,month,day = julian_date(base)
    residuals = []
    for kind,days in (('SE',SOLAR),('LE',LUNAR)):
        for k in days:
            j = min(cat[kind],key=lambda x:abs(x-base-k))
            residuals.append(dict(kali=k, **cat[kind][j], catalogue_minus_record_days=j-base-k))
    # Aihole synchronism, explicitly conditional on Bhārata being Kali.
    era_year = 78+556-3735
    holdout = cat['SE'].get(base+1668478)
    return dict(nilakantha_day_1668478=holdout,catalogue_scope="1301–1500 CE",catalogue_counts={k:len(v) for k,v in cat.items()},
                elapsed_before_kali=elapsed,weekday_index_monday_zero=weekday,
                all_solar_candidates=full,weekday_candidates=checks,
                single_daylight_candidate=base,proleptic_julian=[year,month,day],
                year_bce=1-year,ahargana_zero_jd_local_midnight=base-0.5,
                aihole_conditional_astronomical_year=era_year,
                age_23_year_from_selected_epoch=year+60*60,
                shifted_origin_if_days_one_based=base+1,
                comparisons=residuals)


if __name__=="__main__":
    from diagnostics import investigation
    with investigation("epoch", evidence="evidence/catalogue.csv", solar=SOLAR, lunar=LUNAR,
                       verses=["1.3","1.4","1.5","3.5","3.10"], calendar="Julian", east=75) as event:
        report = audit()
        event("calendar_and_residuals", **report)
        print(json.dumps(report,ensure_ascii=False,indent=2))
