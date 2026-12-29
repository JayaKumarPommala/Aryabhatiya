# Five-area eclipse investigation: combined source-rule loop

**Freeze retained.** This run leaves the stored epoch, all revolution counts, apsides, inclination, jyā values, diameters, orbits, Python and C kernels, and existing predictions unchanged. The earlier [PATA.md](PATA.md), [DRIFT.md](DRIFT.md), [RECENT.md](RECENT.md) and [PHASES.md](PHASES.md) results remain available. [Executable loop](../combined_audit.py) and [reviewed output](../validation/combined.json). NASA/DE441 data are read only after native global, local witness and observation-control calculations. There is no target-driven fitting, borrowed longitude, epoch adjustment, or new astronomical formula. The loop exhausts the finite listed interpretations, not every possible lost manuscript or astronomical model.

## Source decisions

The root and Bhāskara I/Someśvara commentary are in the [Śukla critical edition, original Sanskrit](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya.htm) and [composite commentary](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm). Parameśvara and Nīlakaṇṭha's corroboration of the lunar node and inclination from the earlier audited printed facsimiles and [Golapāda Sanskrit transcription](https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_golapAdaH_saTIkaH/) is retained. The following are source locators, not claims to have collated every manuscript.

| Area | Sanskrit source | Decision |
|---|---|---|
| 1. Geocentric vikṣepa | I.8, IV.3; Someśvara IV.34, *ardhapañcamena guṇitā trijyābhaktā* | 4½°, true Moon minus retrograde node. Direct angular proportion and the earlier inverse-jyā construction both replayed. No lunar karṇa divisor imported from the distinct five-planet rule. |
| 2. Pāta–Sun | I.3–5; IV.2–3; Bhāskara I.5, *pātasya ṣaḍrāśayaḥ* | Independently reduce the exact rational count and node-minus-mean-Sun difference from the same day zero. No instantaneous offset or new rate. |
| 3. Manda-karṇa | III.17–21, III.25; Bhāskara III.21, *yāvat aviśeṣaḥ* (repeat until no difference) and inverse proportional construction | Recompute koṭi plus signed eccentric offset, then hypotenuse, until convergence. Contrast the direct epicycle and Bhāskara's explicit eccentric-circle calculation; use the complementary jyā of the same triangle as a numerical consistency control. |
| 4. Parallax/contacts | IV.33–34, IV.38, IV.41–42; Someśvara IV.34, *evam etat karma tāvat kriyate yāvat aviśeṣaḥ* | Signed longitudinal lambana and nati from each body's own distance; repeat phase and half-chord contact correction; confirm at a native geographic witness, not the NASA observing site. IV.47's one-eighth notice is a visibility convention, not a physical contact rule. |
| 5. Observational pāta | IV.48, Someśvara's *candrasya pātabhagaṇasādhanam* and alternative *dinārdhacchāyayā* | Two measured eclipses can derive motion; signed latitude and separate first/last durations are required to choose a quadrant. A meridian-shadow alternative gives a declination difference. Neither is an extra forward correction available from ahargaṇa alone. |

### 1–2. Latitude and relative pāta through the epochs

I.3–5 gives 1,577,917,500 civil days, 4,320,000 Sun revolutions, 232,226 retrograde lunar node revolutions, 180° at Kali zero. The independently reduced rational node and node minus *mean* Sun agree across all 531 cached DE441 clocks within **5.69 × 10⁻¹⁴° and 8.53 × 10⁻¹⁴°** respectively. This is arithmetic consistency, not modern accuracy. For a shared reference clock, the Sun cancels out of the argument difference through elongation minus the node relative to the true Sun. Keeping the native 4½° and jyā unchanged, apply the previous [DRIFT](DRIFT.md) diagnostic decomposition at all 29 historical windows (16 spaced samples each) and at the 49 modern phase clocks. Reference substitutions exist only in the diagnostics.

| Window | Mean node–Sun residual | Native latitude RMS error | RMS after reference elongation | RMS after reference node too | Mean absolute node contribution |
|---|---:|---:|---:|---:|---:|
| 3102 BCE | -24.291° | 65.064′ | 92.904′ | 29.418′ | 71.525′ |
| 499 CE | -0.132° | 29.535′ | 28.924′ | 29.007′ | 2.734′ |
| 2026 CE | +9.476° | 42.736′ | 44.504′ | 28.003′ | 27.287′ |

The sampled mean node-relative-to-Sun error changes by +33.766° between the Kali and 2026 windows. The favorable 499 CE window is independently visible, but residual latitude RMS remains about 29.5′ even there: the native 4½° inclination versus instantaneous osculating reference inclination is material. The ordered sensitivities do not add in RMS; the phase-only step can worsen agreement because two errors can cancel. These are sampled ecliptic diagnostics and not fitted secular terms. Ancient reference dates have ΔT uncertainty.

### 3. Manda-karṇa, longitude and shadow

For the two bodies with no śīghra correction, I.10 fixes the epicycle circumferences at 13½° and 31½°. In the eccentric description of Bhāskara III.21, let b = J(M−U), a = J(90°−(M−U)), q = epicycle circumference / 360. Begin K = R. Repeat the source's offset and right triangle:

```
K_next = sqrt(b² + (a + q K)²)
J_true = R b / K
```

Restore the quadrant of the corrected koṭi (the commentary explicitly discusses the koṭi being smaller than the added/subtracted offset). The existing direct manda longitude uses M − arc(q J(M−U)), while this alternative uses U plus the quadrant-restored angle of the eccentric triangle. In exact coherent circular geometry these constructions agree; with interpolated integer jyā, using inverse bhujajyā very near ±R amplifies interpolation error. The complementary representation of the **same triangle** inverts the smaller koṭi near quadrature instead (90° complement of its arc), not a new astronomical correction. This is explicitly a numerical consistency check, not a separate transmitted equation.

All 531 checkpoints reproduce the prior refined karṇa; maximum fixed-point closures 2.59e-11 jyā units for Sun and 6.96e-11 for Moon. The maximum same-clock differences from the direct manda longitude are 0.889435° (Sun) and 0.883956° (Moon) in literal bhujajyā inversion; the stable complementary evaluation reduces them to 0.027167° and 0.029408°. Over 49 phases the literal form moves phase by up to 95.753 min while the complementary form moves it by only 3.412 min. No accepted classifications change. The first unrefined karṇa pass with literal bhujajyā happens to turn the March 2026 partial lunar eclipse into total, but Bhāskara’s III.21 *yāvat aviśeṣaḥ* requires refinement, which removes the apparent improvement. Reject the shortcut; it is not evidence of a new prediction.

I.6 and II.10 derive mean orbital radii (Sun 459585.370512, Moon 34377.387319 yojanas) from the revolution ratio and the circumference-to-diameter approximation; the amended source text is not required. The same IV.39–40 shadow cone in both algebraic forms closes within 2.27e-13 yojanas at all 531 clocks. The maximum/minimum distance ratios in that sample remain radically different:

| Window | Native Sun/Moon distance ratio | Reference ratio |
|---|---:|---:|
| 3102 BCE | 12.018–15.026 | 364.937–415.955 |
| 499 CE | 11.928–14.849 | 365.267–421.271 |
| 2026 CE | 12.112–15.041 | 367.280–422.001 |

No revaluation of yojana can alter a dimensionless ratio. The fixed solar parallax, relative parallax and shadow cone remain physical-model limitations, not elapsed-day indexing errors. Do not adopt the inconsistent numerals of Someśvara's printed IV.40 worked example in place of its correctly stated rule.

**Clock check.** Bhāskara's III.25 bhujāntara converts solar equation to elapsed time. At Kali zero it gives +8.404 minutes relative to mean sunrise, while the existing full sphere gives +7.674 minutes (obliquity also matters). Both are time-convention checks on the same frozen origin, not a new epoch. At the two modern sampled civil days the bhujāntara and full-sphere offsets differ by about 5.28 and 6.40 minutes. Do not apply the bhujāntara twice or interpret it as a free day-zero adjustment.

### 4. Local parallax / lambana iteration

Someśvara distinguishes each body's own dṛggati and dṛkkṣepa, subtracts the projected displacements, and iterates the time displacement and contact half-chords. The loop uses the common tangent or the separate per-body jyā projection from the preceding audit; the numerical global screen finds the closest signed projection and an attainable sunlit witness. The inverse rotation from the existing witness method yields a fixed geographic site. If a limb witness lies too close to the mathematical horizon, move it slightly sunward while verifying the required overlap. This is a numerical solver, not a new physical law or catalogue-derived path. At that site, solve equal projected longitude by repeated relative daily motion and recompute first/last and second/third half-chords with signed local latitude.

- 48 independently chosen native daylight witnesses: all 48 local alignment iterations converged, all reproduce their global candidate type.
- 168 converged contact iterations, maximum chord-gap residual 1.51e-07 arcminutes; 24 inner contacts correctly have no real chord for partial eclipses. The output includes individual horizon flags; the global screen does not provide full eclipse tracks.
- Both false positives remain physical overlaps with the frozen geometry. Minimum covered diameter fraction among their witnesses is 0.872, above one-eighth. IV.47's anādeśya rule cannot suppress them.
- These witnesses are generated only from native state, not the reported NASA eclipse coordinates. Local iteration cannot alter the geocentric node error or turn a global total eclipse into a global partial eclipse simply by selecting a noncentral observing site.

### 5. IV.48 observational inverse and forward propagation

The prior 72 synthetic constant-chord controls verified the inverse algebra. This time, reconstruct from actual **synthetic, continuously varying native contact times** (not real observations), using both the exact phase and closest outer-contact gap as candidate middle clocks. At the phase, the unequal half-durations select the correct quadrant for both native lunar eclipses. The inferred node from each half differs from the true native one by approximately 0.84–0.96° because speed, latitude and radii change and the half-chord inversion assumes one local speed. At the closest-gap middle of March 2026, the source's first-versus-last test selects the wrong quadrant, creating a ~169° error. This demonstrates why a total duration or an unspecified maximum clock is insufficient. It is not a failure of the synthetic constant-chord identity.

The alternate meridian observation in Someśvara's IV.48 uses the Moon's declination from its measured shadow and compares it with the declination without latitude. A native synthetic test at all 49 phases finds a maximum difference of 19.548′ (RMS 9.211′) between that declination difference and true ecliptic latitude. They are distinct coordinates; the simple difference is an approximation and is not a hidden correction in the forward model.

In the reference-only control from [PATA.md](PATA.md), the 14 March 2025 umbral duration gives a negative radicand −50.905 arcmin² under the native constant-speed chord. In the other three cases each of four quadrants supplies a possible node. If even a constant node reset were permitted, propagating it at the **unchanged** rate would require the same wrapped node difference at every observation. All 4³ = 64 quadrant combinations are enumerated; the smallest maximum pairwise spread is 0.720420°, not zero. This is not a fit or an exact modern observational inversion (catalogue duration does not specify both halves or true node quadrant). It precludes claiming a unique native reset from these proxies. More fundamentally, IV.48 expressly derives a new revolution count from independent observations, which is outside the user's freeze. No observed offset or count enters the predictors.

## Finite combined loop and all ten cases

Cartesian product: 3 longitude evaluations × 2 karṇa stages × 2 latitude rules × 2 signed parallax treatments = 24 diagnostic combinations. The 12 refined combinations, including the numerically complementary representation of the same triangle, are the source-rule tests; the 12 first-pass combinations are excluded convergence controls. Each regenerates all 49 phase roots from the same exact native half-lunation index, then classifies with unchanged radii and epoch. All 1,176 classifications ran before NASA validation. All 12 refined combinations give 39 matches (all no-eclipse phases), four misses, two extras and four wrong types. No accepted combination resolves any of the ten. The reported bounds are numerical extrema for these tested profiles over ±0.35 day, **not** a rigorous bound over every imaginable manuscript interpretation.

| Case | Expected | All refined kinds | Exterior clearance range (′) | Interior clearance range (′) |
|---|---|---|---:|---:|
| 2025-03-14 LE09706 | total | none | +8.836 to +8.958 | +38.558 to +38.681 |
| 2025-03-29 SE09563 | partial | total | -33.473 to -33.471 | -0.378 to -0.376 |
| 2025-09-07 LE09707 | total | none | +0.625 to +0.966 | +32.897 to +33.233 |
| 2025-09-21 SE09564 | partial | annular | -31.592 to -31.588 | -1.174 to -1.170 |
| 2026-02-17 SE09565 | annular | none | +12.981 to +13.327 | +43.630 to +43.977 |
| 2026-03-03 LE09708 | total | partial | -31.972 to -31.898 | +0.056 to +0.126 |
| 2026-03-18 extra-2026-03-18 | none | partial | -29.750 to -29.098 | +2.149 to +2.814 |
| 2026-08-12 SE09566 | total | none | +6.244 to +6.361 | +38.270 to +38.387 |
| 2026-08-28 LE09709 | partial | total | -32.347 to -32.278 | -2.387 to -2.316 |
| 2026-09-11 extra-2026-09-11 | none | total | -32.629 to -32.629 | -0.134 to -0.133 |

Exterior >0 means no overlap. Interior <0 means one disc fully inside the other at some point, with radii deciding total versus annular. The tight March 3 2026 lunar inner gap is **positive** for all refined variants. The September 11 extra remains inner overlap; the March 18 extra remains exterior overlap. No NASA substitutions enter the native operation. The earlier reference-only centre and parallax sensitivities account for all ten without establishing an independent forecast.

**Resolution status:** the five investigative areas have been executed together; the numerical ambiguity of literal inverse jyā near quadrature, karṇa convergence, signed local contact iteration, and observation-clock/quadrant limitations are now quantified. The ten native prediction errors are still open under the strict freeze. Neither a corrected date, a fitted node rate, a borrowed modern position, nor an unrefined intermediate is authorized.

## Reproduce

```sh
python3 combined_audit.py > validation/combined.json
make test
```

Diagnostics log every profile, all phase roots, signed exterior/interior gaps, iterative site/time steps, shadow closure, historical components, observational candidates and failures via `diagnostics.investigation('combined_five_area', ...)`. Files recorded in the output have unchanged SHA-256 digests. The public result is the reviewed JSON, not the local runtime log. [NASA solar catalogue](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html) · [NASA lunar catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html) · [DE441 reference API](https://ssd-api.jpl.nasa.gov/doc/horizons.html).
