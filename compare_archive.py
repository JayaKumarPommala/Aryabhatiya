"""Optional regression against a trusted unpacked ICRE V5.8.5 core_pkg."""
import argparse
import ctypes as ct
import json
import math
from pathlib import Path
import sys
import aryabhatiya as ab


def compare(path):
    sys.path.insert(0, str(path.resolve()))
    from aryabhatiya_core_v5 import production_core
    from legacy_engines import ARYA_KALI_EPOCH_JD
    if ARYA_KALI_EPOCH_JD != ab.EPOCH_UT:
        raise ValueError("Epoch mismatch")
    old = production_core()
    native = ab.Engine(native=True)
    out = (ct.c_double*9)()
    q = (ct.c_uint8*9)()
    report = dict(reference="ICRE V5.8.5 production_core (historical)", epoch_jd_ut=ab.EPOCH_UT,
                  schedule="15th 00 UT every proleptic Julian month, 5000 BCE to 2026 CE inclusive",
                  tolerance_deg=1e-7, epochs=0, comparisons_per_backend=0, maxima_deg={})
    for name in ab.BODIES[:8]:
        report["maxima_deg"][name] = dict(c_vs_archive=0, python_vs_archive=0, c_vs_python=0)
    for y in range(-4999, 2027):
        for m in range(1,13):
            jd = ab.calendar_jd(f"{y}-{m:02d}-15","julian")
            d = jd-ab.EPOCH_UT
            expected = [old.sun(jd),old.moon(jd),*(old.planet(b,jd) for b in ab.PLANETS),old.node(jd)]
            tithi = native.lib.arya_snapshot(d,out,q)
            if tithi != 1+int(ab.circle(expected[1]-expected[0])/12):
                raise ArithmeticError(("tithi",jd))
            if (q[7]+54)%108 != q[8]:
                raise ArithmeticError(("nodes",jd))
            for i, ref in enumerate(expected):
                body = ab.BODIES[i]
                py = ab.longitude(body,d)
                if not (0 <= py < 360 and 0 <= out[i] < 360 and 0 <= q[i] < 108):
                    raise ArithmeticError((jd,body,"range"))
                errors = report["maxima_deg"][body]
                for k, diff in zip(errors, (out[i]-ref,py-ref,out[i]-py)):
                    error = abs(ab.delta(diff))
                    if not math.isfinite(error) or error > report["tolerance_deg"]:
                        raise ArithmeticError((jd,body,k,error))
                    errors[k] = max(errors[k],error)
            report["epochs"] += 1
            report["comparisons_per_backend"] += len(expected)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("core_pkg",type=Path)
    from diagnostics import investigation
    with investigation("archive", profile="ABH_ROOT", backends=["python","native"]) as event:
        report = compare(parser.parse_args().core_pkg)
        event("comparison", **report)
        print(json.dumps(report,indent=2))
