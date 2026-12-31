# Mean pāta and mandocca: drift rates in the Swiss Lahiri comparison

This audit uses the existing `mean_seed_drift_trace.py` 668-phase ledger and five-Julian-year mean-element trace. It changes no Arya constant, epoch, baseline, model or sealed 2027 forecast. The only initialization in the separate research profiles is the one-time Swiss Lahiri mean-node / mean-apogee seed at the project's Kali zero. The Sun and mean Moon remain original Arya tracks.

**Sign and units:** unwrapped (seeded Arya minus Swiss), degrees per Julian century of 36,525 days. A positive rate means the signed residual grows. This is a difference between model conventions, not a directly measured physical drift or a newly fitted constant.

| Interval | Mean pāta drift, deg/century | Mean mandocca drift, deg/century |
|---|---:|---:|
| Kali zero → 499 CE | +0.46844 | +0.13684 |
| 499 → 1900 CE | +0.39002 | +0.60872 |
| 1900 → end 2026 | +0.36385 | +0.63555 |
| 2000 → end 2026 | +0.36206 | +0.78254 |
| Kali zero → end 2026 | +0.44442 | +0.27812 |

The endpoint for years before 2026 is 1 January 12:00 UT, and the final endpoint is 31 December 2026 12:00 UT. Five-year unwrapping had a maximum step below 0.220°, well below 180°. Both seeded residuals are zero at Kali zero by construction; by the final endpoint they are +22.78926° (node) and +14.26133° (mean apogee). Native-minus-Swiss residuals differ from the seeded values by the respective fixed seed offsets.

The apogee difference is not well represented by one short rate: 2000–2010, 2010–2020 and 2020–end 2026 produce approximately +2.63, +0.52 and −1.48 degrees per century respectively. These are endpoint slopes over short intervals, including variation in Swiss's mean element, not three constant secular rates to extrapolate. They help explain why a single modern instantaneous derivative is inadequate.

## 668 phase and latitude checks

All 334 new and 334 full moons in 2000–2026 are compared with Swiss geometric phase roots. Mean absolute timing error is 219.095 min for the strict native and node-only profiles; it is 219.092 min for apogee-only and both seeds. Mean lunar latitude error rises from 0.50375° native to 1.15094° node-only and 1.15124° for both seeds. Node-only leaves longitude phase unchanged by construction. All six native ṛtus and both ayanas are represented, with 1,300 six- and twelve-lunation control pairs logged.

These results compare the strict model, not the historically calibrated overlay reported elsewhere. They do not resolve eclipse classifications, shadow geometry, local contacts or observer timing. No calibrated TMC or INSAT eclipse frames were obtained; the 2009 and 2020 comparison remains model-to-model.

## Source and reference boundaries

Āryabhaṭīya Gītikāpāda I.4–8, Kālakriyāpāda III.2–5 and Golapāda IV.3, IV.33–42 supply the frozen model; Bhāskara I and Someśvara's published commentary is at [GRETIL](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm). No claim is made that the original text uses the Lahiri frame. Swiss 2.10.03 uses Moshier `MEAN_NODE` and `MEAN_APOG`, `SIDM_LAHIRI`, geocentric geometric ecliptic of date and no nutation. Swiss notes that its mean lunar routine was adjusted over approximately 3000 BCE–3000 CE: the 3102 BCE seed is an extrapolation. [Swiss documentation](https://www.astro.com/swisseph/swisseph.htm). This experiment assumes Arya native sidereal longitudes and Swiss Lahiri are aligned; mean-element definitions are not necessarily identical.

Run `python mean_drift_rates_audit.py` with `mean_seed_drift_results.json` produced by `python mean_seed_drift_trace.py > mean_seed_drift_results.json`. Alternatively, decompress the committed `validation/mean_seed_drift.json.gz` to that filename. Private trace output is written through `diagnostics.investigation`. The output `validation/mean_drift_rates.json` records the reference ledger SHA-256, all checkpoints, interval rates, seasons and ayanas. Replayed output was byte-identical. From the repository root, run the new focused tests with `python -m unittest discover -s tests -p 'test_mean_drift_rates_audit.py' -v`.
