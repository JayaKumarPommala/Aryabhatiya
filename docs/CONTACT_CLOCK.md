# Source daily-motion clock and lunar contact audit

## Freeze and provenance

The existing Kali epoch, count ledger, constants, native kernel, direct manda and both inherited latitude interpretations are unchanged. No observer site or observed initial state is used. The composite GRETIL edition (Danielle Feller after K. S. Shukla, 1976; Bhāskara I and Someśvara) is the same embedded 7,296-line Sanskrit witness; the program checks its complete digest and the exact witness ranges. This is verification of the cached edition, not a new collation of manuscripts.

Run `python contact_clock_audit.py > validation/contact_clock.json`. The structured investigation logs each phase step, daily motions, original latitude, moving radii, pāta, chord radicands, endpoint iterations, exceptions and reference residuals. Local logs are not published. Predictions are frozen by SHA-256 before reference files are read. NASA [lunar catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html) supplies reported eclipse type/duration, with previously cached reference true phases and ΔT conversions for greatests. The comparison uses UT presentation, not an observed initialization.

## Source rules and tested interpretations

| Passage | Verified textual cue | Computational reading |
|---|---|---|
| [II.31](../index.html#c2.31), Bhāskara | gatyantareṇa; sthūlaḥ kālaḥ (lines 3106–07, 3141–44) | The daily relative motion gives coarse elapsed time. |
| [III.25](../index.html#c3.25), Bhāskara | sphuṭabhuktyantaraliptābhiḥ (5923–24) | Use the true daily motion difference in arcminutes. |
| [III.25](../index.html#c3.25) | savituḥ bhujāphalena (5873–74) | Solar equation in arcminutes corresponds to prāṇas of time; test as a dawn sampling shift, not a clock-origin change. |
| [IV.41](../index.html#c4.41), Someśvara | śaśivikṣepavargitam (7035–36) | Subtract squared lunar latitude from squared contact radius and take square root. |
| [IV.42](../index.html#c4.42) | yāvat aviśeṣam (7049–51) | Recompute Sun, Moon and pāta individually for contact beginning/end until unchanged. |
| [IV.43–44](../index.html#c4.43) | grahaṇamadhye; bhuktyantara (7063–65, 7077–80) | Magnitude and relative motion belong to the same native state. |

Let t be elapsed Kali days, δ the signed angular separation from the target new/full phase in arcminutes, and B the true daily Moon advance minus Sun advance in arcminutes per day. The ratio update is t' = t − δ/B (60 nāḍīs per day). Daily advance is measured with the unchanged source state at consecutive integer day arguments. This is an iterative evaluation of the transmitted rule, not a claim that the source states a modern root algorithm. The alternative initial argument uses the solar manda arcminutes / 21,600 day; both converge to the same representable phase.

For lunar contact, use shadow diameter D_E − (D_S − D_E) r_M/r_S; angular radii a = R D_M/(2r_M), b = R D_shadow/(2r_M), R the source sine radius. At each endpoint use H = sqrt((a±b)^2 − β²) and update t_contact = t_phase ± H/B. The outer and inner chords are separately evaluated, including the radicand and varying radii and latitude. A negative initial radicand is retained rather than forced into a contact. Cross-check against moving angular separation roots and the independently implemented 3-D cone. The secant longitudinal rate is a numerical control only, not a proposed Sanskrit formula. No solar local-contact timing is asserted from these lunar rules.

## Phase results

98 conjunctions/oppositions; all native true phases lead their reference by 79.01–382.81 min (mean absolute 217.75 min). A single daily rate step is off the exact native root by up to 13.7093 min; after iteration the two starting arguments both have zero representable-day difference from the native root. Dawn sampling shifts the starting argument by at most 8.5854 min. Manda improves 73/98 absolute mean-to-reference true-phase residuals, but does not eliminate the systematic lead.

We also solve four native longitude combinations (mean pair, Moon manda only, Sun manda only, both). The intermediate one-manda states are diagnostic controls, not alternative models. Moon-first changes time by up to 592.41 min, Sun-second by up to 274.17 min; the largest interaction across the two orders is 23.54 min. The contributions close to the full manda time change by construction; they are not independently measured modern orbital errors. This disaggregation identifies which terms move the native prediction, not which constants to fit.

## Lunar results

49 full phases in two periods, each evaluated with inverse and linear latitude. Each profile has 41/49 class matches: all non-eclipse controls, zero of the eight reported lunar eclipse types. Both angular and cone models predict four eclipses. Per profile there are 98 outer/inner pairs: 5 converge and 93 have negative initial chord radicands. No other outcomes. Fixed phase-day relative motion differs from moving angular-root duration by at most 1.655 min; recomputing each contact day's relative motion reduces that to 0.798 min. Secant control differs by less than 0.000001 min. These are native-to-native numerical residuals, not NASA timing accuracy.

| NASA identifier | Date | NASA → native | Mean phase Δ min | Manda clock min | True phase Δ min | Minimum outer gap arcmin | Native / NASA umbral duration min |
|---|---|---|---:|---:|---:|---:|---:|
| LE09698 | 2021-05-26 | total → none | -263.88 | +171.06 | -92.83 | +7.15 | — / 187.4 |
| LE09699 | 2021-11-19 | partial → none | +136.35 | -494.45 | -358.10 | +15.66 | — / 208.4 |
| LE09700 | 2022-05-16 | total → partial | -755.43 | +626.49 | -128.94 | -30.61 | 192.32 / 207.2 |
| LE09701 | 2022-11-08 | total → partial | +540.80 | -798.62 | -257.82 | -23.61 | 178.50 / 219.8 |
| LE09706 | 2025-03-14 | total → none | -95.10 | -226.62 | -321.72 | +8.91 | — / 218.3 |
| LE09707 | 2025-09-07 | total → none | -504.88 | +333.51 | -171.37 | +0.88 | — / 209.4 |
| LE09708 | 2026-03-03 | total → partial | +150.35 | -360.50 | -210.15 | -31.93 | 195.90 / 207.2 |
| LE09709 | 2026-08-28 | partial → total | -585.42 | +296.65 | -288.78 | -32.32 | 200.06 / 198.1 |

The four positive outer margins cannot be resolved by recomputing contact time; even an independent root search finds no umbral contact in the reviewed window. The other four cases have the wrong eclipse type. In LE09709 the native geometry predicts 41.46 minutes of totality even though the catalogue reports partial. The native peak time errors in the four paired events are approximately −122, −250, −202 and −280 min. Thus phase / moving chord procedure is verified within the source model, but no source-grounded astronomical correction has been established. Neither the older observation-initialized screen nor the counterfactual one-manda clocks should be represented as a Kali-only solution. The wider solar discrepancy ledger remains unchanged.
