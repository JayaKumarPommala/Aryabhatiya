# Nīlakaṇṭha Somayājī — instantaneous motion, centre separation and eclipse middle

## Frozen scope

No astronomical count, origin, jyā entry, radius, epicycle, inclination,
mean distance or physical diameter has changed. No observer location, modern
initialization, bīja or observational saṃskāra enters the predictor. The
native longitude model is unchanged. NASA is opened only after the complete
native phase and geometry ledger is hashed. This is a reproducible
investigation, not a new ephemeris profile.

## Original Sanskrit witnesses

- [Kālakriyāpāda, TSS 110 (1931), III.22–25 commentary, transcription
  lines 722–801](https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_dvitIyo_bhAgaH/):
  **जीवाभुक्तिरेव वास्तवी**. Nīlakaṇṭha distinguishes the true angular
  velocity from a simplistic karṇa-scaled mean motion. The quoted verse
  beginning **चन्द्रबाहुफलवर्गशोधित** gives a square-root denominator
  for the instantaneous correction. The final paragraph explicitly retains
  karṇabhukti for disc-size shortcuts and uses the actual rate for temporal
  interpolation. This belongs to the commentary on the final group of
  Kālakriyā verses, not to Āryabhaṭa's root verse itself.
- [Golapāda, TSS 185 (1957), IV.43–44, lines 678–685](https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_golapAdaH_saTIkaH/):
  **शशिग्रहणमध्यस्य पक्षान्ताच्चलनम्**. The author introduces the
  displacement of eclipse middle from full moon and quotes his own
  Grahaṇanirṇaya correction with different signs by quadrant. The literal
  multi-stage verse and its exact definition of the intermediate vikṣepa
  are not independently reconstructed here. We test the described
  distinction by computing the closest-centre time from our existing
  continuous native state, without identifying it with his literal algorithm.
- Same Golapāda, IV.46 discussion, lines 721–727:
  **अपक्रममण्डलगतिरेव स्फुटगतिः**. The computed corrected longitude is
  ecliptic motion, not arc-length along a separate inclined great circle.
  Thus a second longitude projection is not warranted.
- Same Golapāda, illumination discussion, lines 821–823:
  **बिम्बान्तरसमस्तज्या**. The centre separation of Sun and Moon is
  constructed using the jyā and śara of the longitudinal separation and
  the lunar latitude, as seen from the centre of Earth. The corresponding
  spherical chord is checked in the lunar-eclipse setting with the
  antipodal shadow instead of the Sun. This is a geometrical control of the
  commentarial construction, not a claim that the excerpt gives another
  eclipse dynamical equation or authorizes an altered node.

These are Sanskrit readings in electronic transcriptions of printed
editions, the Golapāda transcription expressly marked for proofreading.
No fresh manuscript collation or new scan collation is claimed; ambiguous
readings are retained as open rather than converted into corrections.

## 1. Instantaneous manda velocity

Using the frozen radius R=3438, epicycle proportion q, mean rate n,
apsidal rate a (zero for Sun) and anomaly A:

    B = q J(A)
    C = q J(90°−A)
    g = n − a
    instantaneous rate = n − g C/sqrt(R²−B²)

The signed C selects the sign automatically. This restates the koṭiphala
and bhujāphala rule in the held-fixed Āryabhaṭīya model, using its existing
jyā table. It is the smooth-jyā proportion, not the exact derivative of a
piecewise-linear interpolated table. Independently differentiate the
existing forward equation E=−arc(q J(A)) within each table cell:

    n_table = n − g q J'(A) / J'(|E|)

Use symmetric finite differences of the original longitude only as a
numerical comparator; no observed positions or velocities. At a knot use
the outgoing cell. This derivative control is not a newly transmitted
astronomical formula. Compute phase from the original half-lunation index,
starting all three iterations at its integer day, until the residual closes.
The karṇa-scaled rate is also evaluated but is not substituted for the
physical diameter calculation.

| Rate method | Max discrepancy vs native finite difference (deg/day) | Max single step error (min) | Max iterations |
|---|---:|---:|---:|
| Karṇa proportion | 0.086925883 | 44.453151 | 6 |
| Nīlakaṇṭha jyā proportion | 0.037753547 | 36.108160 | 5 |
| Exact table-cell slope control | 0.000000003951 | 30.433296 | 4 |

Every iteration converges to the identical representable true phase in
148 cases. The smooth-jyā proportion is a legitimate rate improvement
relative to the distance shortcut, not a correction to the integrated
mean motion.

Partition the complete native anomaly cycles at every forward and inverse
jyā-cell boundary, and sum the instantaneous table derivative's correction
to the mean rate across all pieces.

| Track | Period (days) | Pieces | Positive correction (°) | Negative correction (°) | Net |
|---|---:|---:|---:|---:|---:|
| Sun | 365.258680556 | 96 | 4.297500 | −4.297500 | −4.3e−15° |
| Moon relative to mandocca | 27.554601870 | 100 | 10.038783 | −10.038783 | 0° |

The signed integral of the manda correction equals the endpoint difference
of its bounded equation. It telescopes rather than accumulating across
successive anomalistic cycles. Improving the local velocity solver cannot
supply the missing secular phase.

## 2. Centre distance and eclipse middle

The original planar chord rule uses signed longitude difference x from
opposition and latitude β: d=60 hypot(x,β) arcmin for angles in degrees.
The exact spatial chord of the same two angular directions has, on a unit
sphere, components

    X = cos(β) sin(x)
    Y = sin(β)
    Z = 1−cos(β)cos(x)
    d = 2 asin(sqrt(X²+Y²+Z²)/2).

Here ordinary trig is solely the geometric embedding of source-computed
angles, never new planetary dynamics. Use a stable versed-sine expansion
for Z. Convert d into arcminutes before applying the unchanged
sum/difference radii. Compare with the plane rule and the existing
spatial cone. For solar eclipses all three profiles use the same frozen
global cone; we do not manufacture a site-specific parallax or claim
three distinct solar geometry methods.

For the 74 full phases the greatest difference between planar and spherical
minimum angular boundary margins is 0.000415397 arcmin, and the greatest
difference in paired durations is 0.248601 s. The maximum shift from
opposition to minimum sphere-centre separation is 25.544643 min over all
full phases, including non-eclipses; among native predicted umbral eclipses
it is 8.540785 min. This is minimum centre separation, not necessarily
the maximum magnitude if radii change, nor a reproduction of NASA's
greatest-eclipse definition.

## 3. Complete reference-only comparison

| Period | Phase count | All three geometry versions agree with reference* | Miss | Extra | Wrong type |
|---|---:|---:|---:|---:|---:|
| 2021–22 | 49 | 40 | 4 | 2 | 3 |
| 2023–24 | 50 | 41 | 2 | 3 | 4 |
| 2025–26 | 49 | 39 | 4 | 2 | 4 |
| All | 148 | 120 | 10 | 7 | 11 |

*Includes non-eclipses. 444 classifications (including repeated identical
solar controls) and 444 rate iterations; all classification versions
have zero changes from the cone baseline. The 148 phase residuals are
all early, mean absolute error 219.027734 min. Reference clocks from the
already cached NASA phase lists, not the engine initialization. NASA
[solar](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html) and
[lunar](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html) catalogues
are only used in the post-prediction comparison.

| Reference phase date (UT) | NASA ID | NASA | All native versions |
|---|---|---|---|
| 2025-03-14 | LE09706 | total | none |
| 2025-03-29 | SE09563 | partial | total |
| 2025-09-07 | LE09707 | total | none |
| 2025-09-21 | SE09564 | partial | annular |
| 2026-02-17 | SE09565 | annular | none |
| 2026-03-03 | LE09708 | total | partial |
| 2026-03-19 | — | none | partial |
| 2026-08-12 | SE09566 | total | none |
| 2026-08-28 | LE09709 | partial | total |
| 2026-09-11 | — | none | total |

The March 2026 false positive is March 18 on the native clock and March
19 on the reference clock. For the two missed recent lunar eclipses,
closest-centre times shift by 10.556895 and 9.209777 min from native
opposition, but their minimum exterior margins remain positive.
For March and August 2026, those shifts are 4.018549 and 3.556792 min;
neither changes type.

**Resolution:** Nīlakaṇṭha's distinction improves the computation of gati
and excludes double longitude projection. Varying angular separation
and closest-centre time are too small to fix the observed residuals
under the frozen mean tracks. No claim of ten solved eclipses. Historical
rate corrections remain separate; the literal Grahaṇanirṇaya middle
correction is a textual research gap. The original engine remains intact.

## Reproduce

    python nilakantha_audit.py > validation/nilakantha.json
    make test

The local JSONL diagnostic operation
`nilakantha_instantaneous_gati_bimbantara` records the source locations,
148 independently generated phase states, both rate comparisons,
each iterative step, each contact margin, centre minima, cycle closure,
prediction SHA-256 and post-freeze reference comparisons. Local runtime logs
stay off GitHub and the public site. [Reviewed data](../validation/nilakantha.json)
and [audit code](../nilakantha_audit.py) are published.

**Follow-up:** [Grahaṇanirṇaya audit](GRAHANANIRNAYA.md) now reconstructs the quoted literal rule with the Śaṅkara parallel and tests it against the contact midpoint. The source reading and signs are established at printed-edition/OCR level; the magnitude does not work as an accurate native eclipse-middle correction under the stated latitude interpretation. No model change.
