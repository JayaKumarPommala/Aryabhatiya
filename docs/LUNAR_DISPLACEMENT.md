# Pre-syzygy displacement and independent shadow controls

**Disposition:** diagnostic only. Original constants, epoch and strict baseline remain unchanged; historical combined witness also unchanged. No observational initialization, fitted angular shift, new forward formula, or source-supported repair. NASA apparent phase clocks and DE441 geometric vectors are opened only after native roots and contacts are fingerprinted.

## Sanskrit rule boundaries

- I.3–5 (revolution counts), III.5–6 (mean and true time/motion), IV.3 (sphuṭacandramasaḥ pātaḥ viśodhyate): lunar deviation follows corrected Moon minus node. The existing first-sphuṭa calendar clock and historical visual second-sphuṭa clock are distinct. The second correction at quadrature is a historical witness, not a new rule attributed to Āryabhaṭa.
- IV.39–40 (bhūcchāyādīrghatvam): shadow geometry depends on actual distances; IV.41–42 (candrārkadinabhoga; vimardārdha) distinguishes outer and inner chords. Bhāskara's IV.42 commentary recomputes endpoint deviations until unchanged. IV.44 (bhuktyantaraguṇam ṣaṣṭihṛtam) uses relative travel. These already-transcribed passages and checked line ranges are preserved in the source ledger. No new manuscript collation claimed.
- III.2–5 and Bhāskara's Laṭadeva citation: seasonal labels use the native solar zodiac, not Gregorian months. Native seasonal contexts at phase, relevant minima and contacts and the pre-phase grid are logged.

## Native phase and angular displacement

For each full moon in 2021–26, independently solve preceding new moon, first quarter and full moon using the strict, combined first and combined visual paths. At the downstream apparent phase times, the signed first elongation residual (arcminutes) is the sum of strict mean gap, historical mean correction, strict lunar manda, recomputed-manda difference, negative solar manda and projection; the visual residual includes the existing second term. The difference of residuals between consecutive landmarks gives the model's mismatch in angular travel across those reference landmarks. No reference time is passed into a native root solver.

74/74 new moons and 74/74 full moons are late. Mean new Moon delay 29.755 min, full Moon delay 31.356 min. The full-minus-new duration error averages +1.601 min, but ranges −29.256 to +39.275 min (mean absolute 14.296 min). First-quarter first-sphuṭa delays span −294.062 to +351.710 min; historical visual second-sphuṭa spans −37.426 to +71.321 min. This is evidence for strong cancelling intra-lunation angular errors, not proof of a specific textual correction, and no first-calendar rule is changed. All 222 landmarks matched downstream clocks; 180 recurrence transfers of 6/12/24 lunations; all 6 ṛtus and both ayanas. Mean full delay 33.687 min in Uttarāyaṇa and 29.026 min in Dakṣiṇāyana. No seasonal formula switch.

## Geometric reference diagnostic

Regular six-hour geocentric geometric J2000 ecliptic positions in the existing DE441 caches (2021–22 and 2025–26 only) are interpolated with six points; four-point comparison and a withheld-grid test bound numerical sensitivity. The same signed tangent-cone algebra is evaluated on those reference vectors, in Earth-radius units with the already-documented reference physical radii. At matched independent opposition roots, the outer signed margin G = h − rho_eff − r_m: rho_eff = h − G − r_m, includes tangent normal and axial projection, and differs from the literal taper radius. The native−reference budget closes by subtraction. Compare also the native state at the geometric reference opposition to retain the clock displacement. Native and geometric latitude refer to distinct fixed ecliptic conventions; no unique pāta or mandocca is inferred from that comparison.

Reference-only enlargement by 1+1/85 of Earth radius is a separate control motivated by [NASA's lunar shadow enlargement discussion](https://eclipse.gsfc.nasa.gov/OH/OHres/LEshadow.html), not a claim to reproduce NASA's exact calculation. No oblateness or detailed optical model. NASA [catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html) is a predicted reference, not an observation. Apparent phase clocks and geometric opposition are not identical. Comparisons of interpolation orders (<0.033 s contact difference) demonstrate numerical robustness only, not accuracy of ephemerides or observations.

50 cached full moons: physical geometric cone gives 49/50 catalogue classes, enlarged proxy 50/50. May 26 2021 is partial in the physical proxy but total with enlargement, matching the catalogue. Native agrees with catalogue at all 50 vector-covered phases. **None of the four 2023–24 classification mismatches has vector coverage in these caches.** This must not be read as resolving them. Across all 74 phases, native remains 70/74, 59 non-eclipses; all four unresolved.

At matched opposition for March 2025 the native lunar distance is 73.085 Earth radii versus geometric 62.950; native signed outer clearance is smaller by 0.064958 Earth radii: axis difference −0.016862, effective shadow radius difference +0.020495, lunar radius difference +0.027601. This is a normalized clearance budget, not a unique identification of distance error or duration prediction: native versus reference relative speed and changing contact geometry also differ. The native and reference Earth-radius units use their respective models.

## Duration separation (minutes)

| Event | Edge | Native | Geometric proxy | Enlarged proxy | NASA catalogue |
|---|---|---:|---:|---:|---:|
| 2025-03-14 | Outer | 202.288 | 215.821 | 218.789 | 218.3 |
| 2025-03-14 | Inner | 56.474 | 61.824 | 66.329 | 65.4 |
| 2025-09-07 | Outer | 214.731 | 207.246 | 209.866 | 209.4 |
| 2025-09-07 | Inner | 82.008 | 79.584 | 82.697 | 82.1 |
| 2026-03-03 | Outer | 202.897 | 204.739 | 207.576 | 207.2 |
| 2026-03-03 | Inner | 51.425 | 54.193 | 58.897 | 58.3 |
| 2026-08-28 | Outer | 192.926 | 195.457 | 198.548 | 198.1 |

Exact descriptive duration partition: native−catalogue = (native−geometric)+(geometric−enlarged)+(enlarged−catalogue). March 2025 outer native is 13.534 min shorter than physical geometric reference, which in turn is 2.968 min shorter than enlarged proxy. September native outer duration is instead 7.485 min longer than physical geometric reference. Reference shadow convention is meaningful but neither explains nor repairs inherited phase delay or all duration discrepancies.

### Hays measured limb contacts (signed computed minus observed, minutes)

| Contact | Native | Geometric proxy | Enlarged proxy |
|---|---:|---:|---:|
| U1 | +31.220 | +2.318 | +0.834 |
| U2 | +27.350 | +2.488 | +0.235 |
| U3 | +18.324 | −1.189 | +1.064 |
| U4 | +14.924 | −0.444 | +1.039 |

The downstream ephemeris and radius convention account for most of the observed residual **in the reference experiment**. Native remains 2/8 timed stage inequalities; both proxies 6/8. Stage photos and crater bounds are not exact global limb contacts; no new measurements or observer-specific corrections inferred. Hays' clocks are reported observations, not initialization.

## Remaining work

The phase lag is already present at the preceding new moon; the first-quarter mismatch is much larger and then largely cancels. That rules out using a single contact-duration correction as a phase fix. The native–reference geometric distance, angular path and shadow convention all matter. Neither the displacement decomposition nor the radius control uniquely identifies a textual error in mandocca, pāta, lunar karṇa or shadow theory. Four classes and three recorded cases remain unresolved in the frozen engine. Next obtain independent regular-position coverage of the four 2023–24 cases, isolate native distance, node and mean/anomalistic phase residues under the same source-backed constraints, and preserve holdout negatives. Do not insert modern shadow enlargement or use observed positions as inputs.

Reproduce: `python lunar_displacement_audit.py > /tmp/lunar_displacement.json`. [Reviewed validation](../validation/lunar_displacement.json) includes source checks, fingerprints, per-phase displacement, seasonal transfer, matched phase margin budgets, contacts and controls. Full runtime traces remain local.
