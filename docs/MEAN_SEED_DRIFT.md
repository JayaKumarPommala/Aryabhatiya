# Why the Kali-zero mean pāta and mandocca seeds worsen this comparison

This trace continues `MEAN_NODE_APOGEE_KALI.md`. The strict native Arya `ABH_ROOT` baseline is compared with three **separate** experiments: Swiss Lahiri mean ascending-node seed only, mean lunar-apogee seed only, and both seeds. All seeds are taken once at the project's Kali epoch; no solar or lunar mean track, source revolution count, epoch or frozen 2027 prediction is altered. Swiss mean points and Arya's historical parameters are not assumed physically identical: aligning their native sidereal longitude origins is an explicit comparison assumption.

Swiss 2.10.03, Moshier, Lahiri mode 1, geocentric geometric ecliptic of date, no nutation; UT. Swiss's published mean lunar theory is fit over approximately 3000 BCE–3000 CE; the project epoch lies outside that range. The resulting Kali seed is an extrapolation, not an observation. The 2000–2026 reference conjunctions and oppositions are model-generated roots, not observed contacts. No claims about full eclipse geometry or satellite imagery are made here.

## Measured results: 334 new and 334 full moons, 2000–2026

| Profile | Phase timing MAE, min | Latitude MAE, degrees | Mean node MAE, degrees | Mean apogee MAE, degrees |
|---|---:|---:|---:|---:|
| Strict Arya native | 219.0948 | 0.50375 | 9.02608 | 12.66560 |
| Swiss Kali mean node only | 219.0948 | 1.15094 | 22.74039 | 12.66560 |
| Swiss Kali mean apogee only | 219.0920 | 0.50408 | 9.02608 | 14.27015 |
| Both Swiss Kali seeds | 219.0920 | 1.15124 | 22.74039 | 14.27015 |

Timing is each profile's independently solved geometric phase minus Swiss's corresponding phase, in minutes. Angles and latitude are compared at the Swiss phase instant. Node-only cannot change longitude phase in the implemented equations. The apogee seed shifts individual phase roots in either direction, but the aggregate timing error changes by only 0.003 minutes. The latitude discrepancy more than doubles with the node seed in this sample; this does not mean that node error is the sole cause of latitude errors, since inclination and definition of the mean plane also matter.

## One-time offset versus accumulated residual

At Kali zero the native mean node is 180°, and the extrapolated Swiss Lahiri mean node is 193.714313°: native minus Swiss = −13.714313°. With the seed the initial residual is zero. By 2026-12-31, the seeded node residual is +22.78926°, while the native residual is about +9.07494°. The difference is exactly the +13.714313° seed offset. In this convention, the original initial difference partially cancels the accumulated rate/reference-model residual; seeding removes that cancellation. This is an arithmetic explanation, not proof of historical calibration intent.

Using samples spaced at most five Julian years apart, the seeded 2026 wrapped and unwrapped apogee residual is +14.26133°. Sampling exposes the evolution; a wrapped endpoint alone cannot establish a revolution count. Swiss mean apsidal motion includes periodic terms, so a single instantaneous speed cannot safely be projected across five millennia.

Both Uttarāyaṇa (335 events) and Dakṣiṇāyana (333) show the latitude error increase. The logged 1,300 six- and twelve-lunation comparisons preserve seasonal controls; no seasonal parameter switches were introduced.

## Limits and reproduction

The result rules out neither a different epoch convention nor a different frame model. It does not claim observational eclipse accuracy, resolve all eclipse classifications, or establish that any modern solar/lunar constant must replace the original. Because native Sun and mean Moon were intentionally not initialized, it tests only the two requested mean tracks, not a fully Swiss-initialized engine.

Source context: Āryabhaṭīya I.4–8, III.2–5, IV.3 and IV.33–42; Bhāskara I and Someśvara in the [GRETIL commentary](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm). Swiss convention: [Swiss documentation](https://www.astro.com/swisseph/swisseph.htm). No newly authenticated original manuscript reading is asserted.

Run `python mean_seed_drift_trace.py > /tmp/mean_seed_drift.json` after installing PySwissEph and the repository dependencies. Diagnostic logs use `diagnostics.investigation` and remain local. Full 668-event results, 1,027 drift samples and 1,300 recurrence controls are in `validation/mean_seed_drift.json.gz` (decompress with Python's `gzip` or `gzip -dc`). The frozen source, baseline, 2027 files and previous validation JSON remain unchanged.
