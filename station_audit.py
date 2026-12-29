"""Proleptic Julian 1 CE through 2026 CE. Compare raw and grouped crossings."""
import json
from aryabhatiya import Engine, PLANETS, calendar_jd, EPOCH_UT, group_stations


def scan(engine, body, start, end, step):
    raw = list(engine.events(start-6, end+6, planet=body, step=step, raw=True))
    grouped = [ev for ev in group_stations(raw) if start <= ev["ahargana"] < end]
    direct = sum(ev["direction"] == "R2D" for ev in grouped)
    return dict(raw=sum(start <= ev["ahargana"] < end for ev in raw),
                D2R=len(grouped)-direct, R2D=direct,
                alternating=all(a["direction"] != b["direction"] for a,b in zip(grouped,grouped[1:])),
                shortest_gap_days=min(b["ahargana"]-a["ahargana"] for a,b in zip(grouped,grouped[1:])),
                largest_cluster=max(ev["crossing_count"] for ev in grouped))


if __name__ == "__main__":
    from diagnostics import investigation
    with investigation("stations", backend="native", calendar="Julian",
                       years=[1,2026], steps_days=[1,.125]) as event:
        native = Engine(native=True)
        start = calendar_jd("1-01-01","julian")-EPOCH_UT
        end = calendar_jd("2027-01-01","julian")-EPOCH_UT
        report = {}
        for body in PLANETS:
            report[body] = {step:scan(native,body,start,end,step) for step in (1.0,0.125)}
            event("crossings", planet=body, start_day=start, end_day=end, results=report[body])
        print(json.dumps(report,indent=2))
