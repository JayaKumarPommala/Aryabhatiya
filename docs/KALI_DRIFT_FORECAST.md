# Kali epoch drift · historical experiment through 1900 / validation 2000–2026

**Disposition:** research experiment only. The original ABH_ROOT Kali epoch,
integer revolutions, source jyā, physical diameters, geometric formulas and
the historical combined baseline remain byte-frozen. No empirical time or
state overlay is installed in the source engine. We use an independently
scheduled DE441 reconstructed state, not raw instruments or verified ancient
observations. Today is a specified epoch **2026-12-31 12:00 UT** (06:00 CST).
The traditional Kali 3102 BCE epoch is an input, not established by this test.

## Protocol and dates

1. Āryabhaṭīya I.3–5 and Bhāskara's exposition supply the exact uniform
   Sun/Moon/mandocca/pāta integer counts and starting quarter. III.2–5 supplies
   season/ayana context, III.10 the 499 CE checkpoint (not a reset);
   III.17–21 and IV.3 provide native sphuṭa/karṇa/latitude. IV.48 and
   Someśvara/Sūryadeva explain observational determination and verification,
   not a polynomial drift formula. [Original and commentaries](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm).
2. Train **52 fixed windows, 832 positional samples**: Kali zero, each
   astronomical century -3000 through 1900 inclusive, and 499. Sixteen
   samples separated by 24 civil days per window. No 1901–1999 samples
   enter the model; 1900 means the whole final training year.
3. Holdout **27 annual windows, 432 positional samples**, 2000–2026 inclusive,
   and the separate December 31 2026 snapshot (433 in total). A fresh set of
   DE441 Sun (10)/Moon (301) relative to Earth and EMB (3) relative to Sun,
   geometric J2000 ecliptic, KM-S, labeled JDUT. Old exact-date reference
   samples reused (432 train, 16 holdout); 400/417 new state triplets.
   [JPL API](https://ssd-api.jpl.nasa.gov/doc/horizons.html). DE441 is an
   ephemeris derived from measurements/dynamics, not direct dated raw
   measurements; the ancient state and ΔT are model reconstructions.
4. Compare **668 new/full moons** (334 each) from NASA GSFC's
   [1901–2000](https://eclipse.gsfc.nasa.gov/phase/phases1901.html) and
   [2001–2100](https://eclipse.gsfc.nasa.gov/phase/phases2001.html) minute UT
   tables; first 2000-01-06, last 2026-12-24. Cross-check the 2021–26 subset
   against the existing phase cache. These apparent phases are not eclipse
   greatest times or contact clocks. No target phase clock, eclipse flag or
   heldout position enters forecast fitting. Generate all native roots and
   empirical predictions from the fixed half-lunation index, seal their hash,
   then read the separate holdout vector and NASA phase files.

## Two fixed-rate initializations

Native literal Kali state: 0° Sun mean, 0° Moon mean, 90° lunar mandocca,
180° ascending pāta. Separate single Kali-proxy state: reconstruct
osculating means and orbital geometry at the same date from DE441 and
apply one common longitude rotation (-8.879065°) to retain the native
fixed solar apogee 78°. The seeded means/nodal/apsidal coordinates are
4.347847°, 12.740027°, 124.085489°, 207.521796°. These are **not** observed
3102 BCE coordinates or an alternative claimed textual epoch. Preserve
the four frozen rates and all forward formulas thereafter. The
mean elongation residual is zero at this reconstructed seed, but by today's
snapshot it is +9.794°, pāta relative to mean Sun +33.876° and lunar
apsis relative to mean Sun +60.789°. A one-time seed cannot cancel the
millennia-scale differential rate.

Reference osculating node/apsis/mean proxies are noisy on short intervals.
Absolute zodiac errors compare native zero to a projected J2000-reference
zero; these are **not** a determined physical ayanāṃśa. Relative to mean
Sun eliminates the arbitrary common longitude-origin offset; seasonal
labels continue to use the source zodiac and fixed 24° apakrama. Lunar
inclination 4½° remains frozen.

## Historical-only residual forecast

Define signed angular error E = source − projected DE441, reduced to [-180°,180°).
Take circular means per 16-sample window, unwrap across chronological
windows. Fit three declared competitors to each window residual:
persistence, linear, quadratic in Julian centuries from 1900-07-01 12 UT.
Select solely by ten expanding historical hindcasts (training cuts
900, 1100, 1300, 1500, 1700; next +100 and +200 years). Refit selected
model using all windows through 1900, equally weighting windows. For
mean elongation, hindcast MAE 0.1725° persistence / 0.8812° linear /
0.0510° quadratic. The curvature is empirical evidence of nonconstant
residual drift; it is not proof of a traditional correction or fitted
source revolution count. No holdout labels determine model choices.

| Metric (native minus reference) | Kali first-window ° | 1900 window ° | 2000 window ° | 2026 window ° | Historical-fit slope at 2026 (°/Julian century) | Heldout annual-window forecast MAE ° |
|---|---:|---:|---:|---:|---:|---:|
| Mean Sun | -13.2272 | -23.7949 | -24.0215 | -24.0813 | -0.2298 | 0.0013 |
| Mean Moon | -22.2276 | -22.0373 | -22.1773 | -22.2094 | -0.1332 | 0.0535 |
| Mean Moon − Sun | -9.0004 | +1.7576 | +1.8442 | +1.8719 | +0.0965 | 0.0547 |
| Pāta − mean Sun | -24.2868 | +8.5042 | +9.2257 | +9.4661 | +0.5951 | 0.0903 |
| Lunar mandocca − mean Sun | -11.2413 | +10.8155 | +12.0810 | +12.9965 | +0.9971 | 0.5676 |
| Solar mandocca − mean Sun | +4.3312 | -0.7992 | -0.9268 | -0.9327 | -0.0941 | 0.0433 |

Annual-window MAEs measure secular residual forecasts, not instantaneous
orbital accuracy. At 2026-12-31 12 UT the instantaneous errors are
-24.0843° mean Sun, -22.6824° mean Moon, +1.4018° mean elongation,
+10.7024° pāta relative to mean Sun, +31.0518° lunar mandocca relative to
mean Sun. The last value shows the large short-period osculating apsis
variation, not a sudden secular acceleration. In particular the annualized
nodal and lunar apsidal rate errors are much larger than the mean
synodic phase rate error. Around 2026, +0.0965° per century corresponds
to about 11.4 minutes per century in the mean synodic clock, separate from
the accumulated ~1.9° residual.

## Predicting dates: independent phase test and follow-on state experiment

First sealed forecast: do not apply a constant offset at the date; solve
the native true elongation minus the historical-only predicted mean elongation
error to find an experimental phase clock. No change to original rate,
phase solver or constants. First pass prediction SHA-256
a6b423f06c14824083370b8b4fdad9f24b85ec2ab008186e0fd539aaf0dbb3f1.

After inspecting that first holdout result, run one additional pre-specified
state-decomposition candidate using the previously established Sun/Moon
relative anomaly and pāta geometry. Every residual model/choice is still
estimated using only through-1900 training, but this second structural
candidate is **not a second untouched holdout**; a new prospective 2027+
dataset is required to independently confirm it. For native solar mean s,
lunar mean m, lunar apogee A, node P, let f_k(t) be the historical-only
residual forecast for each labeled relative metric:

    s' = s + f_(solar apsis − mean Sun)
    m' = s' + (m − s) − f_(mean elongation)
    A' = s' + (A − s) − f_(lunar apsis − mean Sun)
    P' = s' + (P − s) − f_(node − mean Sun)

Reduce modulo 360°. Evaluate existing native jyā manda, karṇa,
latitude and shadow geometry using those date-dependent *experimental*
states, with solar apsis still 78°. This is an empirical state overlay,
effectively a time-dependent coordinate adjustment, not a different
transmitted Āryabhaṭīya algorithm. No overlay is installed in the engine.

| Clock | NASA phase MAE (minutes) | Bias (model minus NASA minutes) | Maximum absolute (minutes) |
|---|---:|---:|---:|
| Frozen native | 218.44 | -218.44 | 390.68 |
| Kali reconstructed state only | 1209.74 | -1209.74 | 1715.11 |
| Historical mean-elongation residual forecast | 72.57 | +7.12 | 144.14 |
| Historical state overlay + native forward equations | 12.25 | +7.10 | 40.05 |

At arbitrary heldout instants (432 paired samples), state overlay angular
MAE falls from 9.2122° to 0.9586° for node relative to mean Sun, from
15.1306° to 10.8760° for instantaneous osculating lunar apsis relative
to mean Sun, and from 0.5769° to 0.4237° for lunar ecliptic latitude.
True Sun–Moon elongation sample MAE still 1.0634° (native 2.1137°).
Phase clocks can be much closer than instantaneous state residuals at
all arbitrary dates. No eclipse category, precise observer contact or
duration validation is claimed in this experiment. Geometry scale,
inclination and the four historical eclipse discrepancies remain separate.

All 668 phases have native seasonal context and optimistic geometry screen
minimum, ingress/egress where bracketed, with explicit caveats on global
solar parallax screening. Log 1920 six-, twelve- and twenty-four-lunation
recurrence pairs. For the experimental overlay, state and same-clock phase
geometry are logged, not a claim of source-authorized contacts or types.
No season-dependent fit or rule switch.

## Direction for future dates (not independently validated)

The chosen historical-only forecast gives these **mean residuals** in degrees
at the middle of each future year, not observations or guaranteed predictions:

| Metric | 2027 | 2050 | 2100 |
|---|---:|---:|---:|
| Mean elongation | +1.9231 | +1.9452 | +1.9923 |
| Pāta − Sun mean | +9.3150 | +9.4518 | +9.7487 |
| Lunar mandocca − Sun mean | +12.9908 | +13.2206 | +13.7240 |

The right next validation is prospective phase/latitude forecasts and
independent dated observations, with 1900-estimated coefficients locked
and no 2000–2026 recalibration. Do not use the overlay as a silent baseline
replacement or claim it solves eclipse types. The physics and limitations
of the historical shadow scale remain unchanged.

## Reproduce

```sh
# Re-fetch only if needed; parsed vetted references are committed.
PYTHONPATH=. python evidence/fetch_drift_split.py
# NASA raw pages from phases1901.html and phases2001.html in local cache:
PYTHONPATH=. python evidence/extract_drift_phases.py
python kali_drift_forecast.py > validation/kali_drift_forecast.json
python -m unittest discover -s tests -p test_kali_drift_forecast.py -v
python reader/refresh_commentaries.py HEAD
python reader/check.py
```

[Reviewed JSON](../validation/kali_drift_forecast.json) includes every 668
phase comparison, dated window, fit coefficients, historical hindcasts,
season grouping, forecast error, frozen and reference SHA-256 digests.
Diagnostic JSONL logs and raw acquisition responses are local only.
