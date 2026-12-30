# Continuous century seasonal migration and contact diagnostic

[Commentaries](../index.html#commentary-seasonclock) · [Native sweep](../lunar_season_migration_audit.py) · [Downstream join](../lunar_season_migration_compare.py) · [Reviewed JSON](../validation/lunar_season_migration.json)

## Text and method

The frozen requirements in [AGENTS.md](../AGENTS.md) apply. Reuse the
digest-verified Bhāskara I critical-edition transcription on I.4–5,
III.2–5 (*ṛtutrayam ayanam*, *viśeṣaśeṣāḥ*, *makarakarkaṭāditaḥ* and
Laṭadeva's two-sign seasonal divisions), IV.3 and IV.37–42.
[Source](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm).
No fresh physical manuscript collation is claimed. Original Sanskrit
count extraction and previously reviewed geometric algorithms remain
exactly unchanged. The historical combined predictor still includes
previously disclosed later corrections and finite-cone penumbral
extension; it is not the strict Āryabhaṭīya profile.

With S=4,320,000, P=−232,226, D=1,577,917,500, III.3 gives
D/(−P) = 6794.749511 days for a mean retrograde node revolution, or
18.602568 native sidereal years. Successive opposite mean Sun-node
alignments are separated by D/[2(S−P)] = 173.312737549 days.
After two such intervals, the native mean Sun advances 341.635059419°:
a residual −18.364940581° relative to a whole zodiac turn. These are
derived relative mean clock quantities, not corrections and not
guarantees of actual contacts.

Replay all 1,237 oppositions between 2001-01-01 and 2101-01-01.
Log native true/mean season, ayana, boundary distance, declination
direction, node, mandocca, latitude, radii, signed minima and contact
roots with seasonal contexts at each point. SHA-256 of complete
native ledger before retrieval of NASA results:
`6df1690c466a24960ee44c85b2dafacd7610c0373aae3d9c6f1093f38bf06cb7`.
Join the frozen phases to NASA greatest-eclipse TD converted using
the catalogue ΔT, within one day. All 228 catalogue entries consumed
once, with no duplicate/ambiguous matches. Opposition minus catalogue
greatest is recorded only as a pairing diagnostic, not phase error.

NASA catalogue [2001–2100](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html)
contains 228 eclipses (86 penumbral, 57 partial, 85 total). IDs
09651–09878. Previous 36-row recurrence extract matches exactly.
The reference catalogue contains predictions, and the 2027–2100
portion is future as of this investigation. Its description explicitly
uses Danjon shadow enlargement and extrapolated post-2006 ΔT; no
NASA parameters used in the native calculation.
**Eclipse Predictions by Fred Espenak and Jean Meeus (NASA's GSFC).**
[Transcribed numerical reference](../evidence/nasa_lunar_century.csv).

## Results: seasonal recurrence is not fixed

| Period | Matches / phases | Extra events | Missed events | Wrong types |
|---|---:|---:|---:|---:|
| 2001–2026 | 302/322 | 12 | 0 | 8 |
| 2027–2100 (future calculated reference) | 868/915 | 24 | 0 | 23 |
| All | 1170/1237 | 36 | 0 | 31 |

All 228 catalogue events detected and 197 correctly typed; 973 of
1009 non-event phases correctly classified. Overall 94.58% phase
classification agreement includes non-eclipse phases. This is not
an eclipse timing/duration accuracy score.

| Ṛtu | All phases | Reference eclipses | Mismatches |
|---|---:|---:|---:|
| Śiśira | 200 | 32 | 21 |
| Vasanta | 207 | 35 | 12 |
| Grīṣma | 215 | 47 | 2 |
| Varṣā | 211 | 36 | 10 |
| Śarad | 205 | 38 | 12 |
| Hemanta | 199 | 40 | 10 |

Uttarāyaṇa 35/622 and Dakṣiṇāyana 32/615 mismatches. The prior
three approximately 18-year recurrence windows were intentionally
correlated. Their 10/10 Vasanta–Śarad concentration matches exactly
on replay but does not generalize; 43/67 century disagreements lie
outside those two seasons. Seasonal categorization remains mandatory,
not a predictor switch.

## Signed contact geometry: all 67 failures near a boundary

The already-reviewed proximity diagnostic uses half a Moon radius
= 78.75 yojana (= one quarter of original diameter 315). This is
only a descriptive band, not a new contact threshold. All 67 failures
occur among the 221 phases inside that band (154 near-edge matches);
the other 1,016 phases all match, including 84 catalogue eclipses.

| Contact edge | Wrong signs | False crossings | Missing crossings | Median absolute wrong gap (yo) | Largest (yo) |
|---|---:|---:|---:|---:|---:|
| Penumbra | 36 | 36 | 0 | 25.245629 | 77.251455 |
| Outer umbra | 27 | 27 | 0 | 20.616259 | 54.765202 |
| Inner umbra | 4 | 1 | 3 | 5.767163 | 13.137823 |

Wrong classes: 36 none → penumbral; 27 penumbral → partial;
1 partial → total; 3 total → partial. No single direction of contact
shift repairs every edge; near misses also occur in totality.
The four 2021–26 outstanding discrepancies remain unchanged.

Evaluate simultaneous native P and U normalized signed overlaps
(-signed gap / transmitted lunar diameter) at the **native** outer
minimum for every phase and freeze their hash before joining labels.
This is the existing geometry, not a fitted magnitude law. Compare
at each model's own maximum convention; the difference P−U provides
a diagnostic of relative penumbra/umbra width, not an exact causal
separation of radius and center error in different finite-cone
conventions or instants.

| Ṛtu | Mean P residual | Mean U residual | Mean difference P−U residual |
|---|---:|---:|---:|
| Śiśira | +0.073465 | +0.064310 | +0.009155 |
| Vasanta | +0.098743 | +0.045530 | +0.053213 |
| Grīṣma | +0.084315 | +0.103546 | −0.019231 |
| Varṣā | +0.091669 | +0.053625 | +0.038044 |
| Śarad | +0.077769 | +0.069919 | +0.007850 |
| Hemanta | +0.118847 | +0.046666 | +0.072181 |
| All 228 | +0.091135 | +0.065668 | +0.025468 |

Mean overlap excess in both shadows exists in **all six** ṛtus.
188/228 positive P residuals, 160/228 positive U residuals. NASA
enlarges the shadows under its own reference conventions, so do not
interpret this as proof of an omitted traditional enlargement; the
native mean overlap is already excessive. The predominance of common
overlap excess over width difference motivates a focus on source
transverse displacement, corrected lunar latitude/karṇa, and
shadow chord rather than a season-specific adjustment. It does not
prove which individual parameter is deficient. The relative width
difference reverses in Grīṣma. No source-authorized correction has
been identified or installed. Do not treat the proximity band as a
filter to hide cases.

Reproduce with native/reference stages separated:

    python lunar_season_migration_audit.py > /tmp/native_migration.json
    python lunar_season_migration_compare.py /tmp/native_migration.json > validation/lunar_season_migration.json
    python -m unittest discover -s tests -p test_lunar_season_migration.py -v

Only reviewed compact comparison rows are public; full native contact
logs remain local. Source digest, prediction digest, baseline hashes
and comparative rows are preserved. The same 222 classifications and
minima are tested against the previous ledger.
