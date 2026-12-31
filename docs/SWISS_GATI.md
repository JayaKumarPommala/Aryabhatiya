# Sphuṭa-bhukti, manda-karṇa and eclipse duration — 2000–2026

**Scope.** Continue the frozen Swiss-Kali-initialized mean-overlay experiment at Ujjain (23.18239° N, 75.77643° E), not the strict Aryabhatiya root profile. No change to astronomical constants, observer, mean clock, initial state, original prediction ledger or 2027 forecast. Swiss is downstream comparator. The later source transfer and reference-rate experiment are separate diagnostic controls, not published forecasting formulas.

## Textual witnesses

- [Āryabhaṭīya with Bhāskara I and Someśvara](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm), III.20 and III.25: **sphuṭabhuktiḥ**, **sphuṭabhuktyantaraliptābhiḥ**. Distinguish true angular motion from the mean; the difference of corrected daily motions converts longitudinal motion to elapsed time.
- IV.41–42: **dinagatyantareṇa trairāśikam karma**, the chord/time proportion, with endpoint vikṣepa recomputed **yāvat aviśeṣam** (until no difference). The exterior and interior lunar shadow chords are separate, and an instantaneous rate by itself is not an eclipse classification.
- IV.3: subtract pāta from true lunar longitude; IV.39–40: use corrected distances for the shadow. The frozen local source ledger records hashes of 14 relevant GRETIL ranges, not a new manuscript collation.
- [Nīlakaṇṭha's Kālakriyāpāda commentary III.22–25 (TSS 110, 1931)](https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_dvitIyo_bhAgaH/): **जीवाभुक्तिरेव वास्तवी**; distinguishes instantaneous angular velocity and the karṇa proportion used for apparent size. See [NILAKANTHA.md](NILAKANTHA.md).
- [Tantrasaṅgraha VIII.1–7 with later commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/08/): **चन्द्रोच्चविरहितस्फुटार्ककोटिज्यार्धेन**, use half the cosine-jyā of true Sun minus lunar apsis, with radial and transverse components. IV.12–14 relates the same signed correction at parva to the two apparent distances. VIII.6–7 begins the latitude from the first longitude minus pāta, then scales by the distance ratio. These are later siddhāntic witnesses, not rules attributed to Āryabhaṭa. Existing [EVECTION.md](EVECTION.md) and the earlier 50-phase [LUNAR_GATI.md](LUNAR_GATI.md) considered different historical profiles; this run is on the current 668-phase mean overlay.

## Reproducible investigation

1. Native true longitude = mean longitude minus inverse-jyā of q J(anomaly), where q is the fixed manda ratio, and anomaly is mean minus apsis. Differentiate the piecewise-linear native jyā and its inverse inside their cells: v = n − (n−u) q J′(a)/J′(inverse magnitude). Right derivative at knots; centered finite-difference checks at ±0.5 and ±0.25 minute, divided by the actual representable JD span. Compare the Nīlakaṇṭha jyā derivative n − (n−u) q J(90−a)/sqrt(R²−q²J(a)²), pure karṇa proportion nR/K, and an apsis-aware karṇa diagnostic u+(n−u)R/K. All evaluate the same unchanged phase equation in independent Newton iterations.
2. Later second sphuṭa: D = Moon−Sun; U = Sun−lunar apsis; A = J(90−U)/2; B = A J(D)/R; C = A J(90−D)/R; K₂ = hypot(K₁+C,B); e = −R B/(60 K₂) degrees. No amplitude fit or imported jyā table. Two controls: corrected longitude alone; and full later distance transfer (Moon K₂, Sun +A at parva held during the contact window, β₂ = β₁ K₁/K₂). Physical bimba unchanged. Using the positive lower bound of native K₁ and max jyā slope proves the transverse correction cannot create a new phase root. This is a source transfer to the frozen mean model, not identification with the later author's own constants.
3. Preserve actual moving geometry, local visibility, and separate outer/inner intervals. Log native phase, minimum, contacts, true/mean Sun, ṛtu, ayana, mandocca, pāta, margins and rates. Classifications across all 668 phases are sealed before opening reference labels. Compare fixed-cycle six-, twelve-, twenty-four-lunation recurrences; no formula switches at ayana boundaries.
4. After native sealing: common-clock Swiss relative and latitude motion; compare against native and later controls. Anchor the Swiss change in Sun–Moon elongation to native syzygy for 17 original global mismatches and all supported visible Ujjain phases. This isolates off-phase rate/curvature while keeping native phase, distances, latitude and Earth rotation. It is a reference-only counterfactual, never a forecasting input. Pair contact metrics only when both models have the given visible contact interval; clipped horizon durations are not full physical eclipse durations.

Run:
```sh
python swiss_gati_audit.py --lib /path/to/libswe.so --ephe /path/to/ephe --out validation/swiss_gati_audit.json
```

## Reviewed results

| Profile | Global match | Repaired / regressed | Ujjain match | Repaired / regressed |
|---|---:|---:|---:|---:|
| Frozen mean | 651/668 | — | 658/668 | — |
| Second longitude only | 650/668 | 0 / 1 | 658/668 | 0 / 0 |
| Later full second sphuṭa | 655/668 | 5 / 1 | 659/668 | 1 / 0 |

The full later-source experimental profile reduces global mismatches to 13 (seven false positives, six type mismatches) and Ujjain mismatches to nine (eight false positives, one type mismatch). Four of its five recovered global cases are solar central-type distinctions, and the fifth is a March 2006 false umbral eclipse. The lunar full/partial regression prevents adopting the profile as an unqualified correction. The longitude-only control also introduces a different solar type regression. Both controls are kept separate from the frozen prediction.

| Date (reference phase UT) | Native ṛtu / ayana | Mean | Full second sphuṭa | Reference |
|---|---|---|---|---|
| 2002-12-04 | Hemanta / Dakṣiṇāyana | Annular | Total | Total |
| 2003-11-09 | Śarad / Dakṣiṇāyana | Total | Partial | Total (regression) |
| 2006-03-14 | Vasanta / Uttarāyaṇa | Partial | None | None (also Ujjain) |
| 2013-11-03 | Śarad / Dakṣiṇāyana | Annular | Hybrid | Hybrid |
| 2020-12-14 | Hemanta / Dakṣiṇāyana | Annular | Total | Total |
| 2023-04-20 | Vasanta / Uttarāyaṇa | Annular | Hybrid | Hybrid |

Longitude-only additionally regresses the 2003-11-23 global total into partial. No seasonal trigger was used or inferred. The five full-profile recovered phases span both ayanas; the regression is in Dakṣiṇāyana. All 1,920 recurrence pairs included (656 six-lunation, 644 twelve-lunation, 620 twenty-four-lunation; respectively 636, 38, 74 in opposite ayanas).

### Instantaneous rate and phase

| Common reference clock | Mean absolute error (deg/day) | Signed bias |
|---|---:|---:|
| Mean relative longitude rate | 0.399855 | −0.291577 |
| Second longitude/full relative rate | 0.218669 | −0.218669 |
| Mean latitude rate | 0.130098 | −0.000670 |
| Full second latitude rate | 0.126414 | +0.000547 |

The later correction improves relative-rate MAE by 45.3%, but has a remaining negative bias on the common clock. Its transverse phase-gap ratio bound is 0.0575372; the maximum actual phase shift is 0.000000671 minute, JD numerical resolution. Therefore it is not a remedy for the accumulated syzygy clock offset.

Against the native trajectory at 668 phases, the derivative of the frozen piecewise table agrees with Sun finite differences to recorded precision and lunar rate to 0.0000170 deg/day MAE. The maximum lunar error is 0.01138 deg/day at a piecewise-table crossing, not a general rate correction. The later jyā derivative's lunar MAE vs native is 0.012780, the plain karṇa shortcut 0.023162, apsis-aware karṇa 0.021388 deg/day. With the same phase equation, all five Newton derivative choices converge (2–4 iterations maximum) to within 0.0000135 minute of the baseline phase. This validates the phase solver and daily motion differentiation, not the absolute astronomical ephemeris.

### Ujjain paired outer visible intervals (minutes MAE)

| Profile | Lunar midpoint (22) | Lunar duration (22) | Solar midpoint (10) | Solar duration (10) |
|---|---:|---:|---:|---:|
| Frozen mean | 7.14 | 17.57 | 15.10 | 19.90 |
| Second longitude | 7.25 | 14.73 | 15.45 | 18.10 |
| Full second sphuṭa | 7.09 | 18.92 | 14.91 | 19.48 |
| Anchored Swiss rate only | 7.27 | 15.29 | 15.74 | 18.69 |

The reference-rate-only experiment covered 48 phases (17 original global residuals and 32 supported visible local events, one overlap). It recovers **zero of 17** original global mismatches and remains 31/32 on supported Ujjain types. The rate alone improves some durations, but not types. Likewise the full later model improves classification through distance/latitude coupling but worsens paired lunar duration. This is the trade-off; no one-dimensional correction resolves the remaining disagreements.

**Decision.** Preserve the original and mean-profile baselines. The later correction is a useful source-derived experiment for solar central type, not a complete repair. Next isolate signed radial karṇa contributions independently (Moon only vs Sun only vs latitude scaling) before considering any later-source candidate for adoption; applicability to the original Āryabhaṭīya must be kept distinct. The forecast seal remains `c7ab02711513aa7ab13006711e31621a6ab640713146b40a1e4cfc0ac16fc4d0` (365 daily and 25 phase records; no 2027 reference used). All earlier validation artifact hashes were verified unchanged before/after.
