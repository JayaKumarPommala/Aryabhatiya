# Reverse engineering the three recorded lunar eclipses

[Commentaries](../index.html#commentary-pipeline) · [Audit program](../lunar_observed_phase_audit.py) · [Reviewed JSON](../validation/lunar_observed_phase.json) · [Observation evidence](../evidence/lunar_contact_observations.json)

## Scope and provenance

Do not alter the frozen Kali epoch, mean revolutions, inclination, diameters, jyā table, or baseline. Original Āryabhaṭīya and its commentaries define the strict source tests. The previously published historical combined profile additionally contains later historical mean-state corrections and other historically transmitted procedures, including a distinct geometric penumbral extension. It is not an original-only model. Its existing alternate readings are evaluated for diagnosis, not installed as repairs. No observer coordinates are used. No NASA position, contact, correction or observed clock enters prediction. No fresh physical manuscript collation is claimed.

Primary source: [Shukla's Sanskrit edition of Āryabhaṭīya with Bhāskara I and Someśvara](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm). The project's verified electronic corpus and individual cited spans are hashed in the native ledger. III.6 supplies mean position counts and epoch treatment, III.18–21 the manda triangles and iterative karṇa, III.25 the true relative daily motion, IV.3 the corrected Moon's nodal argument, IV.38 the distinction between corrected parva and eclipse middle. IV.39–40 specify shadow length and diameter; IV.41–42 use sum and difference of radii and the latitude squared. Someśvara's *yāvat aviśeṣam* prescription recomputes both ends separately. IV.43 uses latitude at middle; IV.44 computes instantaneous obscuration from the corresponding relative travel and latitude. See original passages in the Sanskrit reader. The physical penumbral class of the combined profile is distinct from the original explicit umbral rules.

### New direct contact evidence

The [Robert H. Hays Jr. ALPO report, p. 1](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf) records four telescope contact timings for **March 14, 2025**, visually checked against the report form. Although the ALPO index and file directory misleadingly associate the file with August 2026, the signed-name form itself explicitly dates the observations 03/14/2025. Times reported to five seconds; the form does not describe the observing method beyond telescope selection, nor independently establish timing precision. This is stronger than using calculated catalogue contacts. The remaining reports provide stages and crater bounds only, not four direct limb contact times.

| Contact | Hays observed UT | Frozen combined UT | Lag (min) |
|---|---|---|---:|
| U1 | 05:09:15 | 05:40:28 | +31.22 |
| U2 | 06:26:05 | 06:53:26 | +27.35 |
| U3 | 07:31:35 | 07:49:54 | +18.32 |
| U4 | 08:47:50 | 09:02:45 | +14.92 |

| Interval | Observed duration (min) | Native duration (min) | Native minus observed | Midpoint lag (min) |
|---|---:|---:|---:|---:|
| U1–U4 | 218.583 | 202.288 | -16.296 | +23.072 |
| U2–U3 | 65.500 | 56.474 | -9.026 | +22.837 |

With ingress and egress errors e1 and e2, the midpoint lag is (e1+e2)/2, and the duration residual is e2−e1. These are exact identities. A uniform relabeling of time leaves each duration unchanged, and cannot satisfy the four reported contact times. Even the best hypothetical uniform clock translation must leave at least 8.148 minutes maximum absolute discrepancy (half the range of the four residuals). No translation is chosen. This is not a calibrated error bar for the observer.

## Invert the received contact chord at a recorded time

Let x be signed apparent Sun–Moon opposition residual in arcminutes, b the lunar vikṣepa, u and m the apparent umbral and lunar semidiameters derived with the existing native karṇas. Under IV.41–42, r = u+m for outer contact, u−m for totality. The instantaneous condition is x²+b² ≤ r², equality for a limb contact. IV.44 independently supports the instantaneous travel/latitude chord; use actual native relative longitude rather than a constant rate approximation. The native linear obscuration in lunar diameters is clamp((u+m−sqrt(x²+b²))/(2m), 0, 1), not a photometric or area magnitude.

At fixed latitude and radii, the allowable longitude increment is

    dx in [−sqrt(r²−b²)−x, +sqrt(r²−b²)−x]

provided |b| ≤ r. At fixed phase and radii the analogous latitude increment exists only if |x| ≤ r. These are rearrangements of the original chord, not new predictive rules. No inferred correction, distance, latitude, or clock shift is propagated.

| Record | x (′) | b (′) | r (′) | Gap (′) | Minimum positive phase change at held b,r (′) | Can latitude alone reach contact? |
|---|---:|---:|---:|---:|---:|---|
| 2025-03-14 06:35 totality (Will) | -19.745 | +17.342 | 20.181 | +6.098 | 9.424 | yes |
| 2026-03-03 11:04 totality (Shanos) | -30.961 | -17.276 | 23.753 | +11.702 | 14.660 | **no** |
| 2026-08-28 02:50:19 Campanus immersion (Teske) | -52.456 | +19.624 | 52.362 | +3.645 | 3.910 | **no** |

The August angular obstruction is small if latitude is set to zero (0.094′); the statement holds for this exact frozen literal chord, not all possible coupled changes or clock uncertainties. For March 2026, even zero latitude leaves 7.208′ excessive separating longitude at 11:04. These two cases require a change beyond latitude at held phase and apparent radii; a coupled node/longitude/radius change remains possible. The independent inner/outer chord test is not a proof that the node is universally correct.

For Hays's U1 the phase increment must be ≥14.635′; at U4 it must be ≤6.591′ to reach the fixed-state boundary. This interval is empty, even allowing either algebraic root. Thus neither a single longitude offset at held latitude/radii nor a single clock translation can explain the measured limb contacts. Latitude alone is impossible at U1 and U2 under the same fixed-state model.

Additional conditions: Shanos's 09:50 and 11:09 UTC images corroborate partiality and totality respectively. Teske's observed Tycho and Censorinus emersion times establish that umbral contact had not ended before 05:30:09 and 05:31:32 UTC. Crater contacts do not measure the first/last global limb contacts. Across the eight stage inequalities alone there is a nonempty **diagnostic** common event time shift from -40.112 to -32.294 min; the measured Hays endpoints contradict a simple shift, so choosing it would be unjustified.

## Sun–Moon phase decomposition

At each validation timestamp, explicitly distinguish uncorrected mean elongation, historical mean Moon correction, strict lunar manda, the recomputed lunar manda difference (changes both mean Moon and mandocca), negative solar manda, nodal projection, and second-sphuṭa longitudinal increment. All quantities are evaluated from the native clock at the reported time, after the blind prediction; their signed sum closes to the apparent elongation within 1e-8 degrees.

| Component (arcmin unless marked) | 2025-03-14 06:35 | 2026-03-03 11:04 | 2026-08-28 02:50:19 |
|---|---:|---:|---:|
| Strict mean elongation minus opposition | +38.149 | -93.640 | +252.827 |
| Historical mean Moon | -127.228 | -127.313 | -127.398 |
| Strict lunar manda | +226.655 | +295.125 | -259.720 |
| Recomputed lunar manda difference | -37.883 | +5.782 | -22.537 |
| Negative solar manda | -120.948 | -110.293 | +104.182 |
| Nodal longitude projection (historical) | +0.762 | -0.734 | -0.846 |
| Second longitude correction (historical) | +0.749 | +0.111 | +1.036 |
| Apparent phase gap | -19.745 | -30.961 | -52.456 |
| Historical mandocca correction (°) | -12.143 | -12.151 | -12.159 |
| Historical pāta correction (°) | -9.322 | -9.329 | -9.335 |

The second longitude correction in the historical profile does not move the independently solved opposition root (zero at exact opposition), though it changes contact travel slightly. The historical mean Moon changes the mean phase root; first manda then changes the true root. The distance and latitude corrections change axis minimum and contact durations. None of the signed terms reflects a measured modern longitude error; they are native contributions, not independently estimated orbital residuals.

## Comparative native interpretations and controls

All six profiles are declared before reference use. Recompute fifty consecutive lunar phases (including negative controls) in 2023–26, all moving minima/contact times and their seasonal, ayana, and state contexts. Evaluate 6-, 12-, and 24-lunation transfers across the window, retaining full classes for the extended families and explicitly projecting the reference to umbral-only for the literal families. Preserve the prior century and offset controls unchanged; this new replay is the 50 recent phases only.

| Profile | Phase matches (50) | Recorded stage constraints (8) | Hays max contact lag (min) |
|---|---:|---:|---:|
| Historical combined (extended) | 46 | 2 | 31.22 |
| Same historical state, literal IV.39–42 umbra | 49 (umbral-only) | 2 | 31.22 |
| Strict original (umbral-only) | 41 | 0 | no contacts |
| Strict Sūryadeva (umbral-only) | 41 | 0 | no contacts |
| Existing historical + Sūryadeva karṇa (extended) | 47 | 2 | 29.32 |
| Historical triangle with literal chord (umbral-only) | 49 | 2 | 33.33 |

The Sūryadeva karṇa reading improves 2025 totality duration to 61.754 min (observed 65.500); umbral duration 203.757 min (observed 218.583). It does not repair the three critical observed-stage discrepancies, so is not promoted to the baseline. Penumbral category matches are not directly comparable to the umbral-only counts. No candidate passes all recorded contacts or stages. Both March eclipses are native Śiśira / Uttarāyaṇa; August is Varṣā / Dakṣiṇāyana. The directional timing deficit exists in both ayanas. No month- or season-dependent formula switch.

## Disposition

**Unresolved as a predictive correction.** The measurements decisively separate clock and duration errors. The three observations are not sufficient to recover a unique physical decomposition among mean Sun/Moon, manda, pāta and the distance model. No manuscript-supported new predictive branch passes the observations and negative controls. Do not substitute inverted bounds for the original constants. The strictly original and combined forward engines are untouched; the added contact evidence and inverse diagnostics are reproducible.

```bash
python lunar_observed_phase_audit.py > /tmp/arya-observed-phase.json
python -m unittest discover -s tests -p test_lunar_observed_phase.py
```

The native SHA-256 freeze is in the reviewed JSON. Local diagnostic log records contain the phase ladder, source-range attestations, native checkpoints, source geometry, reference comparisons and inverse obstructions; raw logs remain private.
