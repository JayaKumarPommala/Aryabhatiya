"""Pair grouped roots by chronological order and direction, leaving both grids unchanged."""
import json
from statistics import median
from aryabhatiya import Engine, PLANETS, calendar_jd, EPOCH_UT, group_stations
from diagnostics import investigation


def compare(engine, body, start, end):
    grids = []
    padded = []
    counts = []
    for step in (1., .125):
        raw = list(engine.events(start-6, end+6, planet=body, step=step, raw=True))
        counts.append(sum(start <= r['ahargana'] < end for r in raw))
        padded.append(list(group_stations(raw)))
        grids.append([r for r in padded[-1] if start <= r['ahargana'] < end])
    if len(grids[0]) != len(grids[1]):
        raise ArithmeticError((body, "counts differ", *map(len, grids)))
    before = paired(body, grids)
    def refine(seeds,step):
        return [r for r in engine.refine_stations(body,seeds,step)
                if start <= r['ahargana'] < end]
    corrected = [refine(g,step) for g,step in zip(padded,(1.,.125))]
    # Challenge the local search at twice the resolution in every previously
    # discrepant pair. This tests convergence separately from repeatability.
    changed = [a for a,b in zip(*grids) if abs(a['ahargana']-b['ahargana'])*86400 > 1]
    challenge = paired(body,[refine(changed,step) for step in (1/64,1/128)]) if changed else None
    return dict(raw=counts, grouped=len(grids[0]), before=before,
                refined=paired(body, corrected), challenge=challenge)


def paired(body, grids):
    if len(grids[0]) != len(grids[1]):
        raise ArithmeticError((body, "refined counts differ", *map(len, grids)))
    diffs = []
    for a,b in zip(*grids):
        if a['direction'] != b['direction']:
            raise ArithmeticError((body, 'unmatched directions', a, b))
        diffs.append(abs(a['ahargana']-b['ahargana'])*86400)
    i = diffs.index(max(diffs))
    return dict(over_one_second=sum(d>1 for d in diffs),
                median_seconds=median(diffs), max_seconds=diffs[i],
                worst_pair=[g[i] for g in grids])


if __name__ == "__main__":
    with investigation("paired station roots", verses=["3.20","3.21","3.22","3.23","3.24"],
                       backend="native", years=[1,2026], calendar="Julian UT",
                       grids_days=[1,.125], refinement_days=1/64, challenge_days=1/128, grouping_days=3) as event:
        start = calendar_jd("1-01-01","julian")-EPOCH_UT
        end = calendar_jd("2027-01-01","julian")-EPOCH_UT
        engine = Engine(native=True)
        results = {}
        for body in PLANETS:
            results[body] = compare(engine,body,start,end)
            event("comparison", body=body, **results[body])
        print(json.dumps(results, indent=2))
