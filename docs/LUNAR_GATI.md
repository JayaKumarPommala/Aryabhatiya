# Lunar relative gati and the four-contact constraint

**Disposition:** diagnostic only. No imported rate, offset, radius, observer initialization, constant change, or baseline change. The frozen historical combined witness is not the strict original Āryabhaṭīya. The modern exact cone is the existing extension and the historical chord is a distinct source comparison. All 50 full-moon predictions, including negative controls, are hashed before opening catalogue labels or observed reports.

## Original source

The Sanskrit and Bhāskara I commentary are available in the reader and the [GRETIL edition](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm). The reproducible source ledger locates and hashes the exact local excerpts; this is not a new manuscript collation.

| Passage | Original cue (IAST) | Meaning for this audit |
|---|---|---|
| III.20, Bhāskara | sphuṭabhuktiḥ | Corrected motion is distinct from mean motion; the commentary discusses motion corrections generally. |
| IV.3, Bhāskara | sphuṭacandramasaḥ pātaḥ viśodhyate | Subtract pāta from the corrected Moon for vikṣepa. |
| IV.39–40 | bhūcchāyādīrghatvam | Shadow length and taper based on true distances; use the lunar karṇa for apparent size. |
| IV.41 | tacchaśisamparkārdhakṛteḥ śaśivikṣepavargitam śodhyam / sthityardham asya mūlam jñeyam candrārkadinabhogāt | Subtract squared lunar deviation from squared sum of radii, take the square root, convert longitudinal travel to time by relative daily motion. |
| IV.41, Bhāskara | dinagatyantareṇa trairāśikam karma | Ratio using difference of daily motions: 60 nāḍīs per day, corresponding to 1440 minutes. |
| IV.42 | candravyāsārdhonasya vargitam yat tamomayārdhasya / vikṣepakṛtivihīnam tasmāt mūlam vimardārdham | Inner chord uses the difference between umbral and lunar radii. |
| IV.42, Bhāskara | punar sparśamokṣayoḥ vikṣepau ... yāvat aviśeṣam | Recompute Sun, Moon, pāta and two endpoint vikṣepas until unchanged, not a single midpoint correction. |
| IV.44, Bhāskara | bhuktyantaraguṇam ṣaṣṭihṛtam | Relative travel plus latitude in the instantaneous chord. |

The later second-sphuṭa karṇabhukti shortcut for comparison belongs to the already separate Tantrasaṅgraha VIII.4–5 witness, not to original Āryabhaṭīya. No later rate is substituted.

## Diagnostic method

At each node of the native prediction compute signed relative longitude as mean elongation + lunar manda − solar manda + historical longitude projection + second correction. Compute centered differences at ±0.5 and ±0.25 minute for all angular components. Separate first latitude into corrected lunar-motion and pāta-motion terms by symmetric endpoint evaluation of the existing jyā mapping, then add the second distance scaling term. This avoids spuriously attributing all latitude variation to motion of pāta.

For the already implemented finite cone, write E = signed opposition longitude, B = lunar latitude, M and S = distances in yojana, x = M cos(B) cos(E), h = M hypot(cos(B) sin(E), sin(B)), q = (RS−RE)/S. Outer margin is h sqrt(1−q²) + q x − RE − RM, inner margin adds 2 RM. Penumbra uses negative q = −(RS+RE)/S. The independent formula closes against the frozen cone.

For each step, change the nine inputs one at a time in forward and reverse coordinate order and average their signed changes. These telescope exactly; the allocation is order-dependent and descriptive, not a unique causal attribution. Integrate along the unchanged native trajectory from the reported contact UT to the predicted contact UT (steps ≤ 1 min). This explains how *the native state moves to its own boundary*, not why its absolute ephemeris disagrees with nature.

For the IV.41–42 source chord: at opposition, r_o = shadow radius + lunar radius, r_i = shadow radius − lunar radius. The one-pass full duration is 2 sqrt(r²−β²)/v, v = corrected Moon−Sun arcmin/min. Compare this with moving literal chord roots, and explicitly iterate the endpoint chord and interval-averaged relative travel; interval averaging is an algebraic diagnostic, not a claim that a modern numerical derivative is written in the Sanskrit. Preserve absent contacts and non-convergence. Also compare the later karṇabhukti shortcut at one pass.

For total eclipses with two measured durations, **conditional** inverse using the same frozen angular radii at native syzygy and straight constant-speed motion: with outer and inner half-durations T_o,T_i, v²=(r_o²−r_i²)/(T_o²−T_i²), b²=r_o²−v²T_o². Native cone durations go through the *same* inverse to quantify the approximation. This is not a unique physical velocity or pāta estimate: variable distances, radius, path orientation, acceleration and visual shadow boundary can trade off. The partial eclipse lacks T_i and therefore has no unique two-chord inverse.

## Results

- 50 full moons (2023–26), 292 phase/axis/minimum/contact checkpoints; 108 6/12/24-lunation transfers, both ayanas and all six ṛtus; 39 native non-eclipses included. Catalogue types remain 46/50, timed observational stages 2/8. No observer-specific shift in the forward path.
- Exact cone finite-change closure max 5.83e−11 yojana/min; centered angular rate sensitivity max 2.66e−6 arcmin/min between the two step sizes. These are numerical closure/sensitivity, not astronomical accuracy. Native phase rate range 0.440504–0.588344 arcmin/min.
- IV.41 one-pass versus fully moving literal chord duration: max 2.338 min over 10 comparable durations. This cannot explain the 16.296-minute outer-duration deficit in March 2025. All 20 iterable endpoints converged to the moving literal roots within 0.000141 second; the later karṇabhukti shortcut differs from the direct one-pass durations by at most 0.859 min. These are numerical comparisons within the model, not observation-level accuracies.

### Hays, March 14 2025 (timings as documented in the [contact ledger](../evidence/lunar_contact_observations.json))

| Contact | Delay min | Native relative motion arcmin/min | Native signed margin rate yojana/min | Margin at observed time yojana |
|---|---:|---:|---:|---:|
| U1 | +31.220 | 0.45176 | −4.77993 | +151.075 |
| U2 | +27.350 | 0.45142 | −3.20485 | +105.372 |
| U3 | +18.324 | 0.45117 | +3.20724 | −43.992 |
| U4 | +14.924 | 0.45085 | +4.78994 | −70.853 |

Native relative motion at syzygy (arcmin/min): mean 0.507948, lunar manda −0.037296, negative solar manda −0.000531, projection −0.001698, second −0.017113; sum 0.451309. First latitude changes −0.040198: Moon component −0.040024 and pāta component −0.000173; latitude scaling +0.001469 gives −0.038728. Mandocca motion +0.004641 and pāta −0.002208 arcmin/min; these are the existing historical witness rates, not newly adjusted values. Across all four native contacts, relative rate changes by only ~0.20%. Integrated signed margin changes close to native contact roots; the dominant motion is mean relative longitude, countered by manda and second correction, with latitude material especially at the inner contacts. This identifies a native sensitivity, **not** an observationally proven error in any one term.

| Quantity | Hays observed | Native |
|---|---:|---:|
| U1–U4 (min) | 218.583 | 202.288 |
| U2–U3 (min) | 65.500 | 56.474 |
| Conditional effective chord speed (arcmin/min) | 0.421888 | 0.452934 |
| Conditional impact magnitude (arcmin) | 14.6923 | 15.5948 |
| Inner minus outer midpoint (min) | 0.291667 | 0.056009 |

A constant rate multiplier (with path/radii fixed) would need to be 0.92545 for outer duration but 0.86220 for inner duration. A uniform shift cannot fix either duration; a uniform rate change alone cannot fix both. Conditional dual-chord inverse requires ~6.85% lower effective speed and ~0.90 arcmin smaller impact. Do not install either; both depend on assumed native radii and the constant-speed chord approximation. U1–U4 midpoint delay ~23.07 min remains independent of duration.

### Independent downstream NASA controls

[NASA catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html), duration minutes; values here are catalogue calculations not measured limbs. No new measurements claimed.

| Event | Native outer/inner (min) | Reference outer/inner (min) | Native / reference conditional chord speed (arcmin/min) |
|---|---:|---:|---:|
| LE09706 March 2025 | 202.288 / 56.474 | 218.3 / 65.4 | 0.452934 / 0.422426 |
| LE09707 Sep 2025 | 214.731 / 82.008 | 209.4 / 82.1 | 0.545049 / 0.561516 |
| LE09708 March 2026 | 202.897 / 51.425 | 207.2 / 58.3 | 0.505998 / 0.499491 |
| LE09709 Aug 2026 | 192.926 / absent | 198.1 / absent | unavailable |

September 2025 demands the opposite conditional velocity direction from March 2025. Thus a universal gati scale is not a source-supported remedy. Native and reference numerical durations are distinct from the Hays contact observations and Shanos and Teske stage/visibility constraints. The two totality-stage cases and August crater bounds remain unresolved.

## Reproducibility and limits

Run `python lunar_gati_audit.py > /tmp/lunar_gati.json`. Native fingerprint, source hashes, per-phase controls, recurrences, signed finite increments and findings are in [validation/lunar_gati.json](../validation/lunar_gati.json). Local diagnostic log contains source ranges, native season/ayana context, moving shadow and midpoint/endpoint states, both step sizes (sensitivity), and reference comparison after the fingerprint. The frozen files are hash-checked before and after. No new uniform scaling, geometry repair or predictive formula was adopted.

Next distinguish *relative motion accumulated before syzygy* from actual local derivative and shadow radius/impact degeneracy with independently attested source rules. The present data do not uniquely identify an error in pāta, mandocca or karṇa.
