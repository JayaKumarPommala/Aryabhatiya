# IV.48 — near-syzygy pāta and outer-contact screening

## Status and distinction

The prior weekly profile stays frozen: 48/49 classifications, ten original
disagreements corrected, and one false-positive partial solar eclipse on
2025-02-28. The new **conservative screening research policy** matches 49/49
2025–26 classifications and 48/49 independent 2021–22 transfer classifications.
It does **not** establish that one physical state predicts every eclipse
correctly. The policy was developed after seeing the 2025–26 failures, so
49/49 is a retrospective development-set result, not blinded validation.
The original ABH_ROOT and weekly observational profile remain unmodified.

## Textual basis

- [Someśvara IV.48](../index.html#c4.48), [GRETIL edition](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm):
  *candrasya pātabhagaṇasādhanam*. With eclipse-chord latitude in arcminutes,
  multiply by the radius and divide by 270; recover the argument by inverse
  jyā and choose the quadrant. The alternate meridian-shadow method would
  require a location and is not used. The observation-initialized experiments
  substitute a prior geometric geocentric latitude for the measured latitude.
  This is an adaptation, not a reproduction of the original observing apparatus.
- [I.8](../index.html#c1.8) fixes the maximum latitude at 4.5°; [I.10](../index.html#c1.10)
  fixes manda circumference. [IV.38](../index.html#c4.38) requires the Moon to
  approach the node and intersect the Sun or Earth's shadow; [IV.41–42](../index.html#c4.41)
  distinguish outer contact from eclipse extent. The existing three-dimensional
  sphere/cone intersection is the explicitly labeled geometry extension of IV.39–40.
  The new screening **decision policy** is not a Sanskrit formula.

## Reproducible causal protocol

1. Fetch regular six-hour DE441 geometric Sun and Moon positions, Earth center
   (500@399), UT, J2000 ecliptic. The complete position-only grids cover
   2024-11-01–2026-12-29 (3,153 samples) and 2020-11-01–2022-12-31 (3,161 samples).
   No orbital elements, modern distance, surface coordinates, actual phase clock
   or eclipse label enters a forward calculation. These ephemerides are
   observation-constrained mathematical surrogates, not actual instrument readings.
2. For each native mean-phase index, initialize the earlier 5-day-lead
   state from 28 preceding daily longitude differences and the latest latitude
   zero. Compute a preliminary true-phase root using the frozen model.
3. Update on the last regular quarter-day grid point at least 0.5 day before
   that preliminary modeled root. The final root is solved again with the
   same frozen rates and jyā, manda and karṇa. If the final modeled phase
   search interval starts before the data cutoff, move backward one quarter day.
   The search radius is 0.35 day, unchanged from the earlier geometry audit.
   The comparison reveals the last used sample actually preceded every reference
   syzygy by at least 0.370833 day (8.9 hours).
4. Obtain two node states at the same anchor:
   - zero crossing: signed latitude crossing interpolated on the six-hour
     grid, propagated with the frozen pāta rate;
   - direct IV.48: inverse jyā of R·|β|/270′, choosing the branch nearest the
     independently derived zero-crossing node. Signed β is used.
     If |β| exceeds 270′, no real inverse exists and the zero-crossing
     state is retained, not clipped. 35/49 anchors are valid in each period.
   Propagate each state independently and minimize the same native intersection
   gaps. Numerical linear/inverse latitude variants and nominal 0.75/1-day
   refresh leads stay in the register.
5. **Screening decision**: report an eclipse only if both state estimates
   indicate outer overlap; where both predict an eclipse, retain the
   zero-crossing type. Otherwise report no eclipse. At an invalid direct
   inverse the second estimate is the zero-crossing fallback, so agreement
   is not independent there. Always retain both original type outputs and
   both sets of geometry gaps; type disagreement is not erased.

The screen is a conservative classification policy. In particular, a negative
classification does not mean the zero-crossing state has no physical
intersection. Disagreement is an uncertainty signal. The choice to retain
zero-crossing types is empirical, not established by IV.48. No rate, epicycle,
inclination, length, epoch, or geometry formula was fitted or changed.

## Initial daily loop (all 48 profiles)

Four nominal leads (1, 2, 3, 5 days), three past-longitude windows (7, 14, 28 days),
two latitude readings (linear and inverse jyā), and two node methods (zero and
direct). All 24 zero variants retain the February false positive. Direct
variants match 39–45/49, sometimes creating other disagreements.
[Reviewed summary](../validation/daily_latitude_sweep.json) and
[reproduction](../daily_latitude_sweep.py). No variant is silently omitted.

## Development and transfer results

| Protocol | 2025–26 | 2021–22 transfer |
|---|---:|---:|
| Quarter-day zero crossing | 48/49 | 46/49 |
| Quarter-day direct inverse | 45/49 | 48/49 |
| Conservative outer-contact screen | 49/49 | 48/49 |

Mean absolute phase error from the shorter horizon: 23.37 min for 2025–26
and 24.33 min for 2021–22, versus the prior weekly 114.09 min; maximum
2025–26 absolute phase error 62.48 min. This is a phase clock, not contact
timing or local visibility. The development and transfer sequences are
predicted before either reference catalogue is loaded by the audit. The
screening rule was developed on the former and frozen before the latter
comparison; the second period is a transfer test, not a fully blind new
astronomical discovery.

### 2025-02-28

The preceding regular sample (2025-02-27 12:00 UT) gives observed lunar
latitude −2.267°, direct-pāta displacement +5.281° relative to the crossing
estimate. At the independent modeled phase, zero-crossing β −1.3293°
produces minimum penumbral clearance −61.385 yojanas (partial); direct
β −1.7191° produces +174.084 yojanas (none). The screen vetoes the occurrence.
Reference phase is 00:45 UT, about 12.75 hours after the last sample.
The previously reviewed reference phase β −1.608° and tangent-plane
clearance +3.962′ corroborate the non-eclipse; they were never used as
inputs. The native distance ratio and frozen 4.5° inclination still differ
from the reference.

Four other 2025–26 events have conflicting central/partial types between
the two independent state estimates: 2025-03-14, 2026-02-17, 2026-08-12, and
2026-08-28. The screen retains the zero-crossing type for each. Their
disagreement and the February occurrence disagreement remain visible.

### Independent 2021–22 transfer residual

The screen rejects two additional spurious partial solar predictions
(2021-11-04 and 2022-11-23). It predicts total for **2021-11-19**, where NASA
reports a deep partial lunar eclipse (LE09699). The two state estimates give
native inner gaps −30.803 and +112.734 yojanas respectively. Both agree on
outer contact but disagree on totality, and the decision policy retains the
incorrect total type. On 2021-05-26 the direct inverse gives partial whereas
the zero crossing correctly predicts total. It would be outcome-fitting to
choose a different type rule for the November event.

Total: 97/98 retrospective/transfer classifications for the screen. Physical
state inconsistency, exact contact timing, standalone Kali propagation,
and the one transfer discrepancy remain open.

## Evidence / commands

- [Regular recent positions](../evidence/geocentric_quarter_recent.json)
- [Regular transfer positions](../evidence/geocentric_quarter_transfer.json)
- [NASA transfer reference](../evidence/nasa_transfer.json) from
  [solar catalogue](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html),
  [lunar catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html),
  and [phase catalogue](https://eclipse.gsfc.nasa.gov/phase/phases2001.html).
- [Reviewed results](../validation/latitude_refinement.json)
- [Executable audit](../latitude_refinement.py)

```sh
PYTHONPATH=. python evidence/fetch_quarter_day.py
# Optional: download official NASA SE.html, LE.html, PH.html to a local folder,
# then regenerate the transfer reference:
PYTHONPATH=. python evidence/extract_transfer.py /path/to/nasa-pages
python daily_latitude_sweep.py
python latitude_refinement.py
make test
python reader/refresh_commentaries.py HEAD
python reader/check.py
```

Diagnostic JSONL records input provenance, state calculations, preliminary
and final clocks, rejected updates, geometry, all mismatches, the two-state
screen and both results. Only reviewed evidence is published.
