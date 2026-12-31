# Ujjain: vikṣepa, karṇa, shadow and local eclipse validation

## Scope and freeze

Follows [the Swiss Kali validation](SWISS_FULL_SCALE.md) and
[the 20-case discrepancy trace](SWISS_ECLIPSE_TRACE.md). Only separate
diagnostic profiles are calculated. The original Sanskrit-derived constants,
native engine, old historical overlay, previous mean-node/apogee candidate
and all sealed 2027 predictions remain byte-identical. Swiss 2.10.04 and
the same twenty ephemeris files are used for comparison, not as a new
forecast initialization. No 2027 reference event or position is used.
The 2000–2026 holdout was already examined, so this is retrospective
diagnosis rather than a new blind prospective test.

## Fixed observer

GeoNames [Ujjain, India](https://www.geonames.org/1253914/ujjain.html):
23.18239° N, 75.77643° E. This is a representative city-centre location,
not the position of a surveyed historical instrument. Both computations
use a zero-height geometric centre horizon, no terrain. For the original
profile keep the source's Laṅkā meridian 75°43′ E and original epoch,
not a new epoch or longitude offset. A local mean time of UT + 5 h
3 min 6.34 s applies to the chosen coordinates; civil time IST is UT + 5:30.
Do not mistake either for an extra correction to the input UT clock.

For local equatorial zenith longitude in the native source frame use
the profile's own mean Sun + 360° fractional Kali day − 90° +
observer longitude − Laṅkā longitude. Rotate the unit zenith through the
unchanged 24° apakrama. Exact vector projection is a geometric control
of the existing observer calculation. A fixed native zodiac and
obliquity are not a modern tropical equinox or modern obliquity; these
differences can affect local altitude and hour angle. No observer-specific
offset is fitted.

## Sanskrit evidence, original verses and commentaries

Verified from the repository's GRETIL composite Bhāskara I / Someśvara
Sanskrit corpus, after Shukla, with source-range hashes. The electronic
text is not a new physical manuscript collation. View the complete
passages in the reader:

* [I.6](../index.html#c1.6) **चन्द्रमसः लिप्ता दशयोजनानि** — ten yojanas
  per lunar orbital minute. Common travel divided by each body's rotations
  determines its own circumference, not its physical radius. The I.6/II.10
  conversion is independently derived in [Kakṣā and karṇa](KAKSA_KARNA.md).
* [I.7](../index.html#c1.7) **मध्यमयोजनकर्णेन मध्यमः, स्फुटेन स्फुटः** —
  Bhāskara distinguishes mean and true angular diameter by that body's
  distance. The five-planet distance convention is not to be extended
  arbitrarily to the luminaries.
* [I.8](../index.html#c1.8) **भापक्रमः ग्रहांशाः, शशिविक्षेपः अपमण्डलात् झार्धम्** —
  original coded 24° apakrama and 4.5° lunar inclination remain fixed.
* [IV.3](../index.html#c4.3) **अपमण्डलस्य चन्द्रः पातात् याति उत्तरेण दक्षिणतः ।**
  Bhāskara's text says *sphuṭacandramasaḥ pātaḥ viśodhyate*: subtract
  the pāta from the true lunar longitude; the corresponding jyā gives
  vikṣepa. No additional distance scaling of the lunar angle is authorized.
* [IV.14](../index.html#c4.14), [IV.33](../index.html#c4.33),
  [IV.34](../index.html#c4.34) distinguish deśāntara and body-specific
  sightlines. **क्षितिजे स्वा दृक्छाया भूव्यासार्धम् नभोमध्यात्**;
  Someśvara specifies the native Earth radius 525 yojanas at the horizon.
  See [prior separate parallax derivation](PATA.md).
* [IV.39](../index.html#c4.39)–[IV.40](../index.html#c4.40) set the
  Earth-centred umbral similar triangle.
* [IV.41](../index.html#c4.41) **तच्छशिसम्पर्कार्धकृतेः शशिविक्षेपवर्गितम् शोध्यम् ।**
  Someśvara: **रविग्रहणे अवनतियुतवियुतः स्फुटविक्षेपः गृह्यते ।**
  The solar eclipse uses latitude with the appropriate observer correction;
  the lunar Earth-shadow contact does not import solar parallax.
  [IV.42](../index.html#c4.42) **यावत् अविशेषम्** — repeat at the separate
  moving first and last contact until unchanged. The literal lunar chord
  is tested as a separate angular profile, never a substitute for the
  finite-cone extension in the frozen baseline.
* [IV.48](../index.html#c4.48) gives observational establishment of the
  Sun and Moon and the inverse procedure for pāta. A direction from a
  reference ephemeris is not an independent historical instrument reading;
  do not use an eclipse label to derive a corrective state.

## Native-only variants and reference method

1. Reconstruct the frozen previous mean state with its original saved
   history-only model, plus the previous original native and historical
   overlay clocks. Preserve source ray lengths. The direct lunar latitude
   comparator is `4.5° J(u)/3438` instead of inverse jyā
   `arc(J(4.5°) J(u)/3438)`; both use the true longitude argument.
2. The native global exact-cone diagnostic uses the same source sphere
   radii and apex as the previous centre-plane cone. For Earth shadow,
   set `q=(R_S−R_E)/S`; side normal margin is
   `h sqrt(1−q²) + q x − R_E`, with ± lunar radius for inner/outer
   margins. Penumbra uses the sum of radii and negative slope. For
   solar cones retain the sun-facing spherical arc and solve all
   affine-trigonometric boundary minima. This is exact tangent geometry,
   not an added Sanskrit physical law. For h < R_M the outer normal
   gap is a conservative lower bound in the deep interior, not a
   precise point-to-solid-cone distance.
3. The original lunar chord control calculates native angular radii
   `a=3438 R_M/M`, `b=3438 [R_E−(R_S−R_E)M/S]/M` and
   separation `sqrt((60 Δλ)²+(60 β)²)`, recomputed at contacts.
   Use the native signs for exterior and inner boundaries.
4. At Ujjain, for each solar instant subtract the same observer vector
   from both Sun and Moon vectors. Compute the apparent separation and
   angular semidiameters by exact spherical angles, then intersect
   physical contact intervals with above-geometric-horizon intervals.
   This is the exact vector extension of separate dṛkkṣepa/dṛggati.
   Lunar physical shadow contacts are unchanged by the observer; the
   Moon's geometric altitude clips visibility. A penumbral-only extension
   is reported separately, never silently counted as a supported umbral
   event. Local visible type and global eclipse type are different quantities.
5. All 668 native-predicted phase records are sealed, with local and
   global stage traces, before reference labels are compared. Swiss
   global non-events logically cannot be local eclipses. For the 121
   reference events (60 solar, 61 lunar including penumbral-only),
   Swiss apparent topocentric vectors with strict SWIEPH flag and geometric
   centre horizon give local solar ray/contact intervals; Swiss lunar
   global contact API gives physical contacts, clipped using Swiss
   topocentric Moon altitude. The official local eclipse API is
   separately called for verified visible overlaps and its apparent-horizon
   output retained. Near horizon the official API's visibility convention
   differs from the common geometric-centre criterion. This is a comparison
   against Swiss ephemeris computations, not historical observations.
6. For each of the 17 original residuals, all 16 reference-only masks are
   tested across the event search window. Bits 1/2/4/8 substitute,
   respectively, reference relative longitude, exact Sun-centred lunar
   latitude, distances in Earth radii (parallax), and angular semidiameters.
   The dimensionless radius ratios are derived from the selected distance
   and angular radii, keeping length scales internally consistent. This
   separates interacting factors; it does not fit any parameter. The final
   all-reference result uses simplified tangent shadow, not Swiss's
   atmospheric/apparent correction. No mask is installed into a forecast.
7. The separate inverse review at exact alignment sweeps the unsigned
   latitude over 0–4.5° at the saved common-clock native distances.
   Find each contact boundary and admissible latitude intervals; invert
   the direct jyā rule to find the minimum nodal-axis shift, where possible.
   This is an instantaneous feasibility diagnostic, not an evolving
   eclipse forecast or an accepted epoch or node offset.

All six native ṛtus and both ayanas, phase/minimum/physical and
visibility-contact states, declination direction, season ingress
distances, native Sun–Moon–pāta, karṇa and shadow margins, and all 1,920
six-, twelve-, twenty-four-lunation recurrence pairs enter the local
structured logs. No seasonal switch or modern constants installed.
Runtime logs remain Git-ignored.

## Reproduce

```sh
python swiss_ujjain_audit.py --lib /path/to/libswe.so --ephe /path/to/ephe --out validation/swiss_ujjain_audit.json
python swiss_ujjain_inverse_review.py validation/swiss_ujjain_audit.json
python -m unittest discover -s tests -p 'test_swiss*.py'
```

The public [reviewed result](../validation/swiss_ujjain_audit.json) retains
all classifications, local visible-event/contact details, the 17 factor
tables, inverse constraints and reference/source hashes.

## Reviewed results

### Global controls (668 phases)

| Profile | Correct | Miss | False positive | Wrong type | Original 17 recovered | New discrepancies |
|---|---:|---:|---:|---:|---:|---:|
| Previous historical mean candidate | 651 | 0 | 8 | 9 | 0 | 0 |
| Direct jyā | 649 | 0 | 8 | 11 | 0 | 2 |
| Exact tangent, original inverse jyā | 651 | 0 | 8 | 9 | 0 | 0 |
| Direct jyā + tangent | 649 | 0 | 8 | 11 | 0 | 2 |
| Literal moving lunar chord + direct solar comparator | 649 | 0 | 8 | 11 | 0 | 2 |

The direct formula regresses two previously correct categories: 2003-11-09
lunar total → partial and 2003-11-23 solar total → partial. The exact tangent
geometry alone does not change the class ledger. **No new global predictive
repair is justified. All 17 remain.** The previous 2027 forecast is unchanged.

### Ujjain visible supported eclipses (all 668 phases)

| Profile | Exact class match | Reference occurrence found / 32 | Predicted visible | Miss | Extra | Wrong type |
|---|---:|---:|---:|---:|---:|---:|
| Native | 613 | 7 | 33 | 25 | 26 | 4 |
| Historical overlay | 658 | 32 | 41 | 0 | 9 | 1 |
| Historical mean candidate | 658 | 32 | 41 | 0 | 9 | 1 |
| Direct + tangent candidate | 658 | 32 | 41 | 0 | 9 | 1 |

Swiss visible reference: 10 solar (9 partial, 1 total) and 22 umbral
lunar (13 partial, 9 total). The additional penumbral extension gives
53 visible reference cases; 21 have penumbral as the deepest visible
phase. The separately calculated official Swiss local API agrees with all
53 non-none local visible classes. This is not an independent recorded
observation. The local-contact maximum reported in the reviewed vector
calculation is minimum outer clearance within the visible interval,
not necessarily maximum apparent obscuration.

For the mean candidate, 31/32 supported local eclipses have correct
visible type; including non-events, 658/668 = 98.50% exact class match.
Occurrence precision 32/41 = 78.05%, recall 32/32 = 100%. The native
baseline's 613/668 includes 610 true none/non-events; it should not be
interpreted as comparable event-detection precision. Adding the
geometric penumbra extension gives 655/668 for the mean candidate,
with six extras, seven type mismatches, zero misses. Nine local extras
and the one local type mismatch must not be conflated with the 17
global discrepancies.

| Local discrepancy date (Swiss syzygy UT) | Swiss visible supported | Historical mean visible |
|---|---|---|
| 2003-05-31 | none | partial solar |
| 2006-03-14 | none (penumbral) | partial lunar |
| 2009-02-09 | none (penumbral) | partial lunar |
| 2009-07-22 | total solar | partial solar |
| 2011-01-04 | none | partial solar |
| 2016-09-01 | none | partial solar |
| 2016-09-16 | none (penumbral) | partial lunar |
| 2017-02-11 | none (penumbral) | partial lunar |
| 2020-01-10 | none (penumbral) | partial lunar |
| 2023-05-05 | none (penumbral) | partial lunar |

Seven of these local disagreements belong to the 17 global-error cases;
three (2009-07-22, 2011-01-04, 2016-09-01) have correct global labels
but wrong local visibility/type. Only one of the 17 is a supported
Swiss-visible eclipse at Ujjain: 2015-04-04, globally total lunar but
locally visible only in partial stage, which the mean candidate does
correctly classify locally. Eight including penumbral-only have Swiss
visible phases. Location does not repair the unseen global classes.

For the historical mean candidate, paired **visible** outer contacts
are 10 solar, 22 umbral lunar:

| Event | Visible-start MAE min | Visible-end MAE min | Visible-duration MAE min |
|---|---:|---:|---:|
| Solar | 19.81 | 18.31 | 19.90 |
| Lunar | 9.93 | 13.61 | 17.57 |

These include contacts clipped by the horizon and are not local
unclipped physical contact errors.

### Four-factor counterfactual (17 cases)

| Swiss reference inputs used | Class matches / 17 |
|---|---:|
| None | 0 |
| Relative longitude only | 2 |
| Latitude only | 8 |
| Parallax distance only | 5 |
| Angular radius only | 6 |
| Latitude + distance | 12 |
| Latitude + angular radius | 13 |
| Latitude + distance + angular radius | 15 |
| All four | 16 |

These are controlled reference substitutions, not corrections. A single
factor can affect multiple cases and combinations interact; do not add
the counts. The remaining 2015-04-04 lunar total depends on the apparent
and atmospheric shadow convention of Swiss already established in the
previous trace. For pure source computations, original fixed inclination,
native karṇa/diameter ratios and phase limitations are still present.

The instantaneous inverse latitude-band test finds five cases impossible
to obtain by altering only the nodal argument within native 4.5° at
the fixed native distances and exact alignment:

| Date | Required class | Apex from Earth centre at axial alignment (yojana) |
|---|---|---:|
| 2002-12-04 | total solar | −694.22 |
| 2005-04-08 | hybrid solar | −921.50 |
| 2013-11-03 | hybrid solar | −888.28 |
| 2020-12-14 | total solar | −714.41 |
| 2023-04-20 | hybrid solar | −530.29 |

The native Earth radius is 525 yojanas. For these five at exact axial
alignment even the nearest Earth surface lies beyond the umbral apex;
the computed interval sweep confirms no required type in the permitted
latitude range. This is a statement at the common-clock native
distances, not a proof over every possible date or changing karṇa.
For the remaining twelve, the inverse latitude intervals are feasible,
but feasibility alone cannot establish an independently determined pāta.
For several, zero shift at exact alignment still fails the evolving
phase/contact search. All signed inverse intervals are retained in
the JSON. No modern initialization, radius adjustment, or change to
the fixed 2027 forecast has been adopted.
