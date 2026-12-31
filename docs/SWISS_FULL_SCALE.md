# Swiss Ephemeris: Kali initialization and 1900 / 2000–2026 / 2027 split

## Design and provenance

This is a **research comparison**, not a change to ABH_ROOT. The single initialization uses Swiss Ephemeris 2.10.04, official [source commit 06678c7](https://github.com/aloistr/swisseph/tree/06678c788c5e944fae05c808113d55b88ece3733), and its consistent twenty .se1 files (ten 600-year blocks, each planetary and lunar). See [Astrodienst documentation](https://www.astro.com/swisseph/swisseph.pdf). Exact SHA-256 values are in the reviewed JSON. No ephemeris binary or third-party software is redistributed. Each geometric position call requires SWIEPH return flag; 209,175 calls passed. Swiss uses DE441 underneath, so it is an independent code/data-access path, **not** an independent dynamical ephemeris or direct ancient measurement. UT at Kali depends on Swiss ΔT. This is not an independent derivation of Kali zero.

- Initialize only once at the frozen JD 588465.539675926 (source epoch convention). Swiss heliocentric osculating mean tracks, geocentric lunar apsis/node and solar mean state are derived from geometric J2000 vectors projected to the instantaneous Earth–Moon barycentric orbital plane, exactly as the preceding DE441 Sun–Moon comparison. Solar apsis sets a common rotation of −8.879086°, not a new ayanāṃśa or a change to fixed solar/planetary apogees. Swiss planetary mass parameters are reference-only. The seed has nonzero true-position residuals because the native geometrical approximation remains frozen. Saturn, Jupiter etc. retain source fixed apsides/nodes. Both node branches stay 180° apart.
- Native track T_i(d) = 360 R_i d / D (mod 360); seeded T'_i(d) = T_i(d) + [Swiss_mean_i(Kali)+rotation−T_i(0)] (mod 360). Same source jyā, manda, śīghra, karṇa, inclination and physical lengths. Direct C11 parity checks for original-source longitude/latitude at five dated epochs before experiment.
- 52 century-spaced historical windows, 16 samples each, including Kali and 499 CE, last window 1900; 1901–1999 deliberately excluded. This is sampled history, not a daily five-millennium scan.
- Three profiles: native, Swiss-seed-only (no later inputs), and separate historical overlay. Fit seeded track residuals relative to mean Sun (absolute mean Sun separately) using persistence, linear and quadratic, chosen on ten expanding chronological hindcasts through 1900. For each dated forecast subtract selected residual trend, preserve solar apsis by common rotation, and run the same stage sequence. Fit coefficients are from 1900 or earlier only. Model form inherits prior DE441 work that had seen 2000–2026, so **not a wholly new blind model-discovery test**. No holdout-specific adjustment.
- Freeze 2027 full daily positions and phase/eclipse forecasts and 2000–2026 phase forecasts with SHA-256 `10941b5a4cba0e4fbee7e5e71a8dae971624198d3faf9681d9536ecdc34c7c18` before modern reference comparison. Daily validation calculates all three profiles before reference each day. No 2027 Swiss position or eclipse reference is retained or used in evaluation; global eclipse enumeration internally searches one discarded post-cutoff sentinel. A software smoke test of the eclipse API predated the freeze but no reference results informed the model.
- 9862 daily noon UT dates (all calendar days 2000–2026, including Dec 31 noon; ephemeris reconstruction, not direct observation). All seven planets, Rahu/Ketu, lunar apsis, angular longitude, latitude, speed, phase, planetary stations (daily interpolation, not exact station roots), eclipse geometry and contacts. At each date log all source contexts; 2027 daily predicted tithi and ṛtu/ayana. Station match uses same direction and fixed 30-day gate, nearest unused candidate; do not interpret timings as precision station predictions. This is a large geocentric test, not every engine API (local sunrise/sunset, visibility paths and observer-specific contacts, nakṣatra/navāṃśa boundary tests not independently validated here).
- Eclipse search: existing global cone extension, IV.39–44 similar triangles and chord, all minima and ingress/egress with source constants. This is a research geometric extension, not a transmitted formula for global solar eclipse types. Swiss global solar and umbral lunar contacts compare external boundaries; lunar penumbral-only events are not native-supported, so retained in reference but treated as outside scope. Misclassification of penumbral as umbral still counts false positive. Phase clock comparison geometric UT vs NASA apparent phase minute rounding. The source's ayana and ṛtu use native solar longitude, not Gregorian month or tropical solstice.

## Results

| Profile | Swiss phase MAE, minutes | NASA phase MAE, minutes | Supported eclipse occurrences found / 100 | Missed | False positives | Type mismatches |
|---|---:|---:|---:|---:|---:|---:|
| Native | 219.09 | 218.44 | 67 | 33 | 42 | 48 |
| Swiss seed only | 1210.39 | 1209.74 | 0 | 100 | 112 | 0 |
| Historical overlay | 12.01 | 12.25 | 100 | 0 | 8 | 12 |

668 phase events; 334 each solar/lunar syzygy, reference 60 solar and 40 umbral lunar eclipses plus 21 penumbral-only lunar events. Exact class match overlay 648/668 including none; 88/100 actual supported eclipse events correctly typed. Solar ten type mismatches (2 total→annular, 3 annular→partial, 3 hybrid→annular, 2 total→hybrid); one false positive. Lunar two total→partial, seven penumbral→partial false positives. Native 100% of constants retained. A single Swiss seed yields markedly worse phase and eclipse results despite smaller mean longitude errors on several planets.

| Body | Native longitude MAE ° | Swiss seed MAE ° | Historical overlay MAE ° |
|---|---:|---:|---:|
| Sun | 24.052 | 10.825 | 0.149 |
| Moon | 22.197 | 2.257 | 1.077 |
| Mercury | 24.079 | 14.096 | 1.879 |
| Venus | 24.089 | 19.661 | 0.472 |
| Mars | 28.888 | 27.920 | 1.472 |
| Jupiter | 17.536 | 11.255 | 0.824 |
| Saturn | 31.562 | 38.881 | 2.051 |
| Pāta | 14.837 | 21.564 | 0.961 |
| Lunar mandocca | 14.387 | 31.778 | 10.884 |

Absolute reference origin is a common frame choice; also inspect relative-to-Sun metrics. Apsidal osculating values are noisy, not literal mean orbital elements. Overlay lunar latitude MAE 0.425°, from native 0.577° / seed 1.249°. Seeded mean-phase drift +0.0965°/century, pāta +0.5951°, lunar mandocca +0.9971°. Venus and Mercury (śīghrocca relative to Sun) +0.9209° and −0.8368°/century respectively. Full daily per-body longitude/latitude/speed metrics, annual results, biases, RMSE, max error, stations, and 1920 seasonal transfers are retained. Overlay solar first/last contact MAE 16.81/8.71 min, duration 20.97 min, all 60 paired; lunar umbral contacts 7.93/12.36 min, duration 14.99 min, all 40 paired. These are paired-event statistics; missed events excluded, so report event detection separately.

## 2027 forecast (NOT validated)

365 daily noon positions, 25 new/full moons and separate native, seed-only and historical overlay event candidates. Historical overlay forecasts three supported candidates: Feb 6 annular solar, Feb 20 partial lunar, Aug 2 total solar; the classification and timings are predictions, and may be wrong. There is no validation against Swiss 2027 or NASA 2027. The exact sealed predictions and all three profiles are available in the JSON and atlas. The 2027 test must not be used to fit the model.

## Reproduction

Acquire/build the official source and twenty matching files separately (observe Swiss license terms). Use `make libswe.so` in the pinned source tree; use a directory with `seplm36.se1`, `semom36.se1`, ... through `sepl_18.se1`, `semo_18.se1`. Do not mix versions or permit Moshier fallback. Run from repository root:

```sh
make
python swiss_full_scale.py --lib /path/to/libswe.so --ephe /path/to/ephe --out /tmp/swiss_raw.json
python swiss_full_scale_review.py /tmp/swiss_raw.json validation/swiss_full_scale.json
python -m unittest discover -s tests -p test_swiss_full_scale.py
```

Raw runtime traces go to .aryabhatiya/logs and are excluded from Git. Review logs compare each sample, seed, model selection, seal before validation, all phases including none, actual contacts and NASA reference data; only compact reviewed evidence is published.
