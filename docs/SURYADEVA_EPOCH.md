# Sūryadeva III.10 and IV.48 · dated observational epoch replay

**Decision:** a separate research predictor, not a replacement for the frozen
root or historical combined profile. All 74 full moons in 2021–2026 are checked.
No constants, native calendar or prior predictive code changed. No selection by
NASA eclipse type, phase time, contact time or season.

## Sanskrit and commentary witnesses

- Āryabhaṭīya III.10, III.11; Sūryadeva Yajvan, ed. K. V. Sarma (1976),
  Sanskrit p. 94: **ग्रहोच्चपातमध्यमाः शुद्धाः** (mean graha, ucca and pāta
  positions correct at the stated epoch in this commentator's interpretation).
  He connects later traditional *kṣepaśodhana* to the planetary mean positions
  and both ayanas, citing Lalla. This is historical commentary, not proof that
  the physical sky exactly matched every transmitted value in 499 CE.
  [Edition, introductory explanation and original commentary](https://www.ebharatisampat.in/pdfs/ebharati-pdf-1644218746AryabhatiyaofAryabhata-Commentary-SuryadevYajan-KVSharma-Vol-3.pdf#page=35).
- Sūryadeva IV.48, Sanskrit pp. 182–183: circular observing platform,
  gnomon sunrise/sunset markings and midday shadow; daily solar verification
  over two or three years, then conjunction verification of Moon and planets.
  Original III.2–5 and Bhāskara's Laṭadeva citation set Makara/Karkaṭa ayana
  boundaries, independent of the Gregorian calendar.
- Someśvara IV.48 (**चन्द्रोच्चपरिधिसाधनम्**, **चन्द्रस्य पातभगणसाधनम्**),
  cached Sanskrit lines 7231–7252, [GRETIL edition](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm):
  successive moonrise observations and uniform mean motion recover the manda
  difference; eclipse half durations and true relative motion give a chord;
  the square-root difference gives vikṣepa, to be multiplied by trijyā and
  divided by 270′. Quadrant is inferred from relative contact halves and
  signed latitude. Separate meridian-shadow method is stated at 7251–7252.
  No new manuscript collation claimed.

The historical checkpoint is exactly 5,259,725/4 native days after Kali zero:
mean Sun 0°, Moon 280.8°, mandocca 35.7°, pāta 352.2°. Conditional date
conversion 499-03-22 06:57:08 proleptic Gregorian nominal UT (March 21 Julian).
Retaining each coordinate and propagating with the same rational revolution
rate gives exactly the Kali arithmetic at every tested observation anchor.
Resetting all four states to zero at 499 is invalid. No annual Lalla bīja or
kṣepa correction is installed: doing so would introduce a different effective
clock. Observational state offsets are explicitly logged, not hidden constants.

## Implementation

Dated inputs are the three checked-in regularly scheduled DE441 geometric
Earth-centre J2000 ecliptic six-hourly vector series (identical overlap rows).
Choose 00:00 UT samples, independent of target eclipse dates. JPL is a NASA
institution; these are **ephemeris-derived observational proxies, not raw
independent instrument observations**. The NASA GSFC eclipse/phase catalogue
is downstream reference only and never enters the initialized predictor.
The user-approved observational workflow is not an observation-free forecast.

Primary profile **suryadeva_long**: every week choose the latest grid anchor
at least five civil days before the native mean opposition. Infer solar anomaly
from up to the preceding 730 regular daily position samples (the available
history is shorter for 22 early anchors); infer lunar anomaly and node from
28 prior days and the latest signed latitude zero crossing. The original
uniform mean rates, jyā table, epicycle sizes, retrograde pāta count,
inclination, diameters and distance scale remain fixed. A common longitude
rotation preserves the native fixed solar apsis, not a newly derived absolute
sidereal origin. The longer observing interval is Sūryadeva-inspired; the
grid search on anomaly is a disclosed numerical implementation of Someśvara's
difference principle, not a Sanskrit-prescribed optimizer. Controls:
weekly 28-day solar/lunar inference, single 2020-12-01 anchor, and frozen
first-state no-initialization with exactly the same forward kernel.

Meridian verification: for a unit gnomon at the textual 24° Ujjayinī bench,
signed shadow ratio is tan(latitude − declination), inverted by the signed
zenith arc. The ideal horizon rising/setting amplitude is evaluated from the
same declination, without atmospheric refraction. Compare the native-jyā
declination to proxy declination in the common native frame and separately
to the J2000 equatorial proxy (not true-date measured site declination).
Solar verification is retrospective, and may include training samples;
it is **not** out-of-sample validation. Record all individual synthetic
shadow samples in the local diagnostics, along with the Sun seasonal
context and extrema. 52 anchors have the full 730-day history.
The meridian lunar declination-difference variant is also exercised; ordinary
subtraction is not identical to ecliptic latitude (up to 23.6766′ discrepancy
on the primary anchors). This is a diagnostic only, not an adopted latitude
formula. The geometric position crossing, rather than a saturated/clipped
inverse, supplies the primary node branch.

For measured rather than modeled evidence, reconstruct the two whole-disc
ALPO outer contacts reported by Robert H. Hays Jr. for 2025-03-14 05:09:15
and 08:47:50 UT ([ALPO report](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf),
dated 2025-03-14 on the form). Use the prior independently initialized state
to compute relative motion and native IV.39–42 contact width. The observed
duration is genuine reported evidence, but center and latitude sign are not
measured; midpoint is conditional, not NASA greatest. Inversion yields
**negative radicand −61.727744 arcmin²**. No physical node candidate exists
for this combination of native contact geometry/clock and observed duration.
No forced clipping or assignment of a quadrant. No actual-contact forward
candidate exists to score. Separate USNO/HMNAO 2023/24 predicted contact
inversions are ambiguity diagnostics only, not raw observations or retroactive
predictors. The measured contact is not input to its own forecast.

## Full validation

NASA GSFC [lunar phases](https://eclipse.gsfc.nasa.gov/phase/phases2001.html)
and [eclipse catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html)
are read after the prediction SHA-256 is sealed. The phase clock is rounded
to minutes; greatest eclipse is not opposition. Twelve catalogue lunar
eclipses and 62 no-event phases, all six ṛtus and both ayanas. Duration
residuals for every available catalogue contact phase are retained.

| Profile | Extended correct | Literal umbral correct | NASA phase MAE min | Max abs min |
|---|---:|---:|---:|---:|
| Frozen first-state (same kernel) | 56/74 | 61/74 | 215.09 | 373.59 |
| Single 28-day dated anchor | 68/74 | 71/74 | 57.80 | 114.17 |
| Rolling weekly, 28-day Sun/Moon | 68/74 | 71/74 | 100.23 | 327.44 |
| Rolling Sūryadeva long solar / 28-day Moon | 68/74 | 71/74 | 100.22 | 330.04 |
| Existing historical combined (distinct later corrections) | 70/74 | 73/74 | not recomputed here | — |

Extended class includes the pre-existing modern penumbral extension; the
literal umbral class treats NASA penumbral as no umbral eclipse. These are
different taxonomies. No correction is chosen because it improves a score.
The single-anchor timing MAE is lower than the rolling one in this sample;
more frequent initialization does not guarantee better phase prediction.

| Date | NASA | Frozen historical | Sūryadeva long | Phase residual min |
|---|---|---|---|---:|
| 2021-11-19 | partial | partial | total | +113.8 |
| 2023-04-06 | none | penumbral | penumbral | −130.9 |
| 2023-05-05 | penumbral | partial | partial | −4.7 |
| 2023-09-29 | none | penumbral | penumbral | +141.0 |
| 2024-03-25 | penumbral | penumbral | partial | −279.6 |
| 2024-10-17 | none | penumbral | penumbral | +74.5 |

All four original historical disagreements remain with two new regressions.
The single-anchor control resolves May 2023 relative to the historical
baseline but introduces three regressions. The same-kernel comparison shows
+12 extended, +10 literal matches from state initialization; the historical
combined predictor is still better on this six-year benchmark. Declination
and both ayanas are logged at phase, minima and contacts; 180 six-, twelve-
and twenty-four-lunation comparisons cover the whole window. Because the
inferred common rotation changes the zodiac frame, seasonal group membership
can differ; group totals and comparators are emitted separately rather than
treating the categories as the same matched samples.

This result does not remove the transmitted distance/diameter limitation
established in the focused four-case audit. Recovering angular state cannot
guarantee geometrically accurate contact duration. More raw, timed,
site-qualified solar/lunar observations and an independent eclipse center
would be needed to test the literal procedures beyond current evidence.
Do not tune the native scale or force impossible inverse candidates.

```sh
python suryadeva_epoch_audit.py > validation/suryadeva_epoch.json
make test
python reader/refresh_commentaries.py HEAD
python reader/check.py
```

The trace is local under .aryabhatiya/logs and is excluded from publication.
Reviewed [JSON](../validation/suryadeva_epoch.json) includes anchors, exact
checkpoint, forecasts, phase and duration residuals, source hashes, six-season
groups, contact inversion outcomes and all 180 recurrences.
