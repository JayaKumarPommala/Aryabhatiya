# Reverse-engineering the eclipse discrepancies with transmitted saṃskāras

## Strict separation of profiles

All original Āryabhaṭīya revolution counts, Kali origin, jyā table, epicycle
parameters, inclination, diameters and original numerical kernel remain
byte-for-byte unchanged. The ten strict **ABH_ROOT** discrepancies remain.
A separate historical escape from the strict mean-state freeze is tested:
the already-attested date-dependent corrections of Haridatta and
Parameśvara. They change the effective calculated mean longitude and
its long-term rate, even though original constants are never edited.
These historical corrections were originally related to observations,
but no modern observations, initialization, observer location, NASA
label, inferred nodal shift or fitted parameter enters the predictions.
No modern precision is claimed. The corrected profile is opt-in only.

### Original Sanskrit source

* [Mahābhāskarīya IV.1, commentary, prakaraṇa 08, lines 11–14](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/):
  वाग्भावोनाच्छकाब्दाद् — the quoted Śaka-year correction. The
  digits and denominators are independently decoded by kāṭapayādi;
  [Haridatta attribution and English cross-check](https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/ocr/1621529/199).
* [Parameśvara's Siddhāntadīpikā after MB V.77, vv.4–7](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/13/):
  तत्रेन्दोः शाकजा लिप्ताः ... राहोर्द्वादशांशहीनास्तुङ्गस्य केवलः.
  Remove one fifth of the lunar correction, one twelfth of the nodal
  correction, retain the apsidal correction; Sun excluded. The
  contemporary correction was meant to reconcile observations.
  Verses 87–95 give an independent dated historical checkpoint;
  कालान्तरे तु संस्कारश्चिन्त्यताम् cautions that later corrections
  need reconsideration. Extrapolation to 2021–26 is a test, not a universal
  guarantee. See [prior source and checkpoint audit](SAMSKARA_DHRUVA.md).
* [Āryabhaṭīya III.21, IV.38–42, IV.48](../index.html#c4.48):
  reconstruct manda, karṇa and eclipse chord after changing the mean
  positions; invert the chord only for diagnosis, not to supply a new
  planet position.
* [Tantrasaṅgraha IV.12–17; VIII.1–7](EVECTION.md):
  second lunar distance, solar radius correction at parva, first
  longitude for nodal argument and latitude transfer via distance ratio.
  Both inherited inverse-jyā latitude and literal linear-jyā latitude
  remain separate. No retrospective selection of individual events.

Electronic printed-edition readings are cross-checked; not a new
manuscript collation. These are later historical rules rather than an
unattested correction attributed to Āryabhaṭa.

## 1. Independent derivation

Let y = floor(d S/D) − 3179 − 444, the completed Śaka years since the
specified source anchor (d is frozen elapsed Kali civil days). The same
arithmetic gives Śaka 1343 at Parameśvara's historical ahargaṇa 1651700;
all four reconstructed mean positions round to the witness within 30″.

| Track | Haridatta arcmin/year | Parameśvara arcmin/year |
|---|---:|---:|
| Sun | 0 | 0 |
| Moon mean | −9/85 | −36/425 |
| Mandocca | −65/134 | −65/134 |
| Pāta | −13/32 | −143/384 |

Multiply by y and divide by 60 for degrees. Recalculate lunar anomaly,
manda and karṇa from the corrected **mean** Moon and apsis; node is
corrected as the longitude (not the positive retrograde accumulated arc).
The Sun stays fixed. Do not add the correction after the true Moon
is already computed. In elapsed Śaka 1947 (most of 2025–early 2026),
Parameśvara gives the source-only values near −2.12°, −12.15°, −9.33°.
These are historical data, not the earlier inverse interval for a fit.

Test root, Haridatta, Parameśvara against all three pre-existing cone
profiles (original, full later geometric transfer, literal later latitude)
at all 148 native integral half-lunation indices. In addition test all
six nonempty proper-subset masks of the Parameśvara terms across the 49
recent phases with the same full geometry. The eight masks including
empty/full are diagnostic attribution, not proposed astronomical rules.
All 1,626 searches are completed and SHA-256 hashed before reading NASA
phase/type/duration records. No model or case-specific parameter is
selected for the forward run after this comparison.

## 2. Accuracy — global eclipse class, not local contacts

| Profile | 2021–22 | 2023–24 | 2025–26 | All | Recent phase MAE min | Recent eclipse-only phase MAE min |
|---|---:|---:|---:|---:|---:|---:|
| root/baseline | 40/49 | 41/50 | 39/49 | 120/148 | 217.863 | 220.808 |
| root/full | 41/49 | 41/50 | 40/49 | 122/148 | 217.863 | 220.808 |
| root/literal_latitude | 41/49 | 41/50 | 39/49 | 121/148 | 217.863 | 220.808 |
| haridatta/baseline | 46/49 | 47/50 | 47/49 | 140/148 | 93.569 | 89.888 |
| haridatta/full | 46/49 | 47/50 | 47/49 | 140/148 | 93.569 | 89.888 |
| haridatta/literal_latitude | 46/49 | 47/50 | 47/49 | 140/148 | 93.569 | 89.888 |
| paramesvara/baseline | 49/49 | 47/50 | 47/49 | 143/148 | 31.201 | 27.242 |
| paramesvara/full | 49/49 | 47/50 | 49/49 | 145/148 | 31.201 | 27.242 |
| paramesvara/literal_latitude | 49/49 | 47/50 | 48/49 | 144/148 | 31.201 | 27.242 |

Matches include non-eclipse controls. Class-only success: Parameśvara/full
49/49 recent (10/10 original errors resolved, 0 regressions); 145/148
overall (25 of 28 original errors resolved). On the 2021–22 transfer
the 49 phases all match; 2023–24 has three strict discrepancies:
SE09559 hybrid versus native “both” (both umbral and antumbral
intersections, not a solved geographic hybrid track); LE09702 NASA
penumbral versus partial umbral; LE09704 NASA penumbral versus none
(the source native lunar geometry has no penumbral event class).
None of these is silently relabelled as a match. This is a historical
transfer test against already available reference windows, not a new
blind catalogue or a proof of general validity.

| Case / reference date | NASA | Frozen | Corrected full | Corrected literal | Frozen phase Δ min | Corrected phase Δ min |
|---|---|---|---|---|---:|---:|
| LE09706 2025-03-14 | total | none | total | total | -321.723 | 25.224 |
| SE09563 2025-03-29 | partial | total | partial | partial | -113.708 | 31.531 |
| LE09707 2025-09-07 | total | none | total | total | -171.367 | 28.649 |
| SE09564 2025-09-21 | partial | annular | partial | partial | -309.699 | 1.760 |
| SE09565 2026-02-17 | annular | none | annular | partial | -225.579 | 47.467 |
| LE09708 2026-03-03 | total | partial | total | total | -210.150 | 25.505 |
| Extra 2026-03-19 | none | partial | none | none | -186.141 | 29.395 |
| SE09566 2026-08-12 | total | none | total | total | -125.467 | 38.400 |
| LE09709 2026-08-28 | partial | total | partial | partial | -288.775 | 19.396 |
| Extra 2026-09-11 | none | total | none | none | -186.222 | 16.639 |

### Source ablation: which track matters?

| Parameśvara terms included (full geometry) | Matches / 49 | Original errors classified correctly | Regressions |
|---|---:|---:|---:|
| None | 40 | 1 | 0 |
| moon_mean | 40 | 1 | 0 |
| mandocca | 39 | 0 | 0 |
| moon_mean, mandocca | 39 | 0 | 0 |
| pata | 48 | 9 | 0 |
| moon_mean, pata | 48 | 9 | 0 |
| mandocca, pata | 48 | 9 | 0 |
| moon_mean, mandocca, pata | 49 | 10 | 0 |

Node alone explains nine of the ten with full geometry; mean Moon and
mandocca are needed together to resolve the remaining case in this
finite experiment. The all-term full profile improves recent phase MAE
217.863 → 31.201 minutes (85.68% reduction); across reported eclipses
only 220.808 → 27.242 minutes (87.66%). Mean solar correction is zero.
Literal latitude still makes SE09565 partial; the inverse-jyā transfer
makes annular. This is a model-dependence, not a source-independent
resolution.

## 3. Durations are a stronger test

| Lunar eclipse | Native corrected umbral min | NASA | Native corrected total min | NASA |
|---|---:|---:|---:|---:|
| LE09706 | 201.397 | 218.3 | 56.245 | 65.4 |
| LE09707 | 214.030 | 209.4 | 81.655 | 82.1 |
| LE09708 | 201.946 | 207.2 | 51.285 | 58.3 |
| LE09709 | 192.568 | 198.1 | 0.000 | 0.0 |

IV.41 and IV.48 supply outer and inner chords. For a fixed-speed
symmetric chord with relative rate B in arcmin/min, lunar radius m,
shadow radius u, latitude β, and full umbral/total durations T_o,T_i:

    (B T_o/2)^2 = (u+m)^2 − β²
    (B T_i/2)^2 = (u−m)^2 − β²
    u*m = B² (T_o² − T_i²)/16

This eliminates latitude and yields a source-chord diagnostic of the
radius product, not a new forward rule. Use native relative motion at
native parva and native disc sizes, NASA durations only after hashing.
The approximation assumes fixed speed and radii; moving-contact
durations above are calculated separately and not forced by it.
For three total lunar eclipses:

| ID | Required minus native radius product, % | Outer radicand-derived β², arcmin² |
|---|---:|---:|
| LE09706 | +15.113 | -105.482 |
| LE09707 | -5.366 | +372.830 |
| LE09708 | +2.868 | +274.113 |

For March 2025 β² remains negative in the fixed-speed diagnostic
even after the classification is repaired, so a simple node shift is
insufficient for its measured duration under that approximation.
March 2026 totality improves from 2.442 min in the uncorrected later
geometry to 51.285 min vs 58.3 min reference (7.015 min short).
There is no claim of exact contact times, magnitudes, solar path,
or all ten physically resolved. The original strict freeze has zero
new verified classification repairs; the historically corrected profile
has ten class repairs but residual phase and duration errors. The
effective rate change is specifically disclosed.

NASA [phase times](https://eclipse.gsfc.nasa.gov/phase/phases2001.html);
[solar catalogue](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html);
[lunar catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html).
Phase and greatest-eclipse timestamps are not interchangeable.

## Reproduce or predict without reference data

    python reverse_samskara_audit.py > validation/reverse_samskara.json
    python reverse_samskara_audit.py --predict 2026-02-01 2026-04-01 --profile paramesvara/full

Prediction mode is opt-in; omit --profile for root/baseline.
The end date is exclusive. A separately requested historical profile
is not silently substituted for the strict engine. No reference file
access occurs in prediction mode. This example independently gives
2026 Feb 17 annular and Mar 3 total, with no extra March 19 eclipse.

Local `reverse_transmitted_samskara` JSONL logs retain the source check,
all native states, all cone/ablation outputs, the prediction hash,
downstream comparison, two-chord inverse and results. Raw logs are
excluded; reviewed values and executable code are published.
