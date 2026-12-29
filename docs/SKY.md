# Can seven present positions determine Kali day zero?

[Interactive comparison](../index.html#commentary-sky) · [input](../evidence/sky_20261228.json) · [reviewed results](../validation/sky.json)

**No common solution was found within 1° per Sun-relative longitude anywhere in the current Kali quarter.** This concerns the frozen ABH_ROOT implementation and the selected positions. A mismatch does not invalidate a historical civil era. The [calendar calculation](EPOCH.md) answers a different question.

## Independent input and scope

Use the published geocentric tropical ecliptic longitudes at **28 December 2026, 12:00 UTC**, corresponding to 06:00 CST. [Noviluna](https://noviluna.app/en/ephemeris/2026-12-28) supplies hundredths of a degree. The [EsperOwl](https://esperowl.com/tools/planet-positions/2026-12-28) table agrees within combined rounding to a minute and 0.01°. The two tables may share an underlying source. These are computed positions, not eyewitness observations. No modern past positions, motions, precession rule, zodiac correction, eclipse list or known historical day count enter the search.

Subtract the Sun from each other longitude, modulo 360°. A common change of longitude origin cancels. This is a necessary condition for any alignment under a uniform frame rotation. It does not correct for differences in the ecliptic plane, observational conventions or model error. No planetary latitude is needed to reject a longitude mismatch. The Moon’s node and apogee are model parameters, not additional observed planets.

| Body | Input longitude | Input from Sun | Error at the separate eclipse count |
|---|---:|---:|---:|
| Sun | 276.75° | 0° | reference |
| Moon | 158.12° | 241.37° | −1.902° |
| Mercury | 274.32° | 357.57° | −2.682° |
| Venus | 230.04° | 313.29° | +0.669° |
| Mars | 159.40° | 242.65° | −10.276° |
| Jupiter | 146.64° | 229.89° | +7.749° |
| Saturn | 8.21° | 91.46° | −10.341° |

Error is the shortest signed model minus input angle. The final column was evaluated only after the searches.

## What is fixed by the Sanskrit

[Āryabhaṭīya I.3–5](../index.html#v1.3) gives 1,582,237,500 rotations and 4,320,000 solar turns. Their difference is 1,577,917,500 civil days. [Bhāskara on I.5](../index.html#c1.5), lines 631–639, gives *kaliyugādeḥ śukrāt* and the three- and six-sign offsets of the lunar apogee and node. Under the equal-quarter reading the fourth quarter lasts 394,479,375 days. The first three quarters supply relative initial phases. The mean longitudes at day zero need not be the true longitudes.

The native solver uses the existing I.9–12 and III.17–24 longitude rules. It receives six angles and, only for a second test, a weekday residue and a time fraction. It never calls the calendar adapter or epoch getter. A civil epoch is an output only if an elapsed time is independently identified. Generating the input with the atlas’s dated calculator would already use its stored origin.

## Search without a clock

1. Mean Moon minus Sun advances by 53,433,336 turns per yuga, hence 13,358,334 returns in this quarter. For each mean passage through the requested angle, search one day on each side, clipped at both ends of the quarter. The maximum lunar and solar manda magnitudes together plus 1° are smaller than the mean daily relative motion. Every possible match is in one of these windows.
2. For an interval of half-width h days, evaluate the errors at its centre. If an absolute error exceeds the test tolerance plus the body's rate bound times h plus 0.001° of numerical margin, discard that interval. Otherwise split it in two. A centre passing every test or an interval below 0.0000001 day half-width is conservatively retained. Every window was excluded, for both 0.01° (decimal rounding) and 1° (sensitivity). These are tests of the model, not asserted accuracy of historical astronomy.
3. The tolerances apply to all six differences simultaneously. The scan permits any time of day. It makes no weekday or reference-meridian assumption.

### Checking the speed bounds

The [bounds test](../tests/test_sky.py) recomputes the limits from the table. For normalized jyā, let a be its greatest segment slope per degree and b the maximum length of the paired sine and cosine at the knots. Linear interpolation bounds the vector norm by b on every segment. Let S(z) be the greatest inverse-jyā slope up to normalized input z. Write q for the larger epicycle fraction and d for the absolute difference between the two fractions.

* The manda slope is bounded by S(q) a (q + d).
* For śīghra the vector differs from (1,0) by at most bq. Its length is at least 1 − bq and the absolute sine of its direction is at most bq. Normalization thus bounds the equation slope by S(bq) a (√2 q + bd) / (1 − bq).
* Propagate these bounds through the half-steps, full equations and subtraction of the Sun. The resulting upper bounds in degrees per day, rounded upward, are 15.37, 8.05, 21.92, 12.58, 1.56 and 1.29 in table order. The search uses looser limits of 16, 256, 256, 256, 4 and 4. These bounds concern the table implementation, including its corners.

## Separate fixed-clock ranking

Monday is three weekdays after Friday. Test all 56,354,196 integer counts congruent to three modulo seven, each at fraction 0.25 + (75 + 43/60)/360 after the model's mean dawn. This longitude is an engine convention. We minimize the largest absolute Sun-relative error. The mean Saturn–Sun difference can skip uncompetitive days because their combined equations are bounded by 20°. Remaining bodies can only increase a running maximum.

| Rank | Elapsed days | Largest error |
|---|---:|---:|
| 1 | 360,865,914 | 3.089° |
| 2 | 367,361,816 | 5.054° |
| 3 | 384,035,018 | 5.388° |

These are mathematical near matches. None qualifies as a recovered historical date. Under a 5° limit there is one grid day, under 10° there are 19 and under 15° there are 212. No limit was used to change any motion, phase or clock.

## Controls and reproduction

A synthetic snapshot generated at arbitrary day 12,345,678 and uniformly rotated 37° returns the original day. That validates the recovery procedure for consistent inputs. Only then does the audit load the separate [calendar result](../validation/kali_day.json) and evaluate day 1,872,937. Its 10.341° maximum error cannot identify that day from the planetary input.

Run from the repository root with Python 3.10+ and a C11 compiler. The two complete searches take longer than the unit tests. Runtime diagnostics stay local.

```sh
python3 sky_audit.py > sky-check.json
diff -u validation/sky.json sky-check.json
make test
```

Inspect residuals and tolerances when comparing platforms. The browser recomputes the selected candidate in JavaScript, using the saved scan for counts and rankings.
