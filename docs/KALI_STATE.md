# Kali-only pāta and mandocca — exact state audit

[Interactive findings](../index.html#commentary-kalistate) · [Full numerical ledger](../validation/kali_state.json)

**Result: the source-only clocks are determined; the eclipse discrepancy is not resolved.** No constants, epoch, native kernel, observation-based initialization, local observer, or empirical correction are used to alter the historical prediction. The previous near-syzygy screen is a separate observational research profile, not a substitute for this result.

## Cached source verification

The existing reader contains the original Sanskrit text of Bhāskara I and Someśvara after the [Shukla/Feller GRETIL edition](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm). The audit decompresses the 120 ranges, verifies all 7,296 lines and the frozen SHA-256 digest, then extracts the explicit decimal counts supplied in Bhāskara's commentary. No new manuscript collation is claimed. These cached ranges can be reused without repeatedly retrieving the edition.

| Source | Cached lines | Reading / interpretation |
|---|---|---|
| [I.3](../index.html#c1.3) | 455–464 | Solar 4,320,000, lunar 57,753,336, Earth rotations 1,582,237,500. Civil days = rotations − Sun = 1,577,917,500. |
| [I.4](../index.html#c1.4) | 510–515, 548–556 | *rjuṣkhidha* gives 488,219 lunar apogee revolutions; *buphinaca* gives 232,226 retrograde nodal revolutions. |
| [I.5](../index.html#c1.5) | 634–642 | From elapsed Kali days, lunar apogee has three signs and pāta six. Three of four equal yuga quarters have elapsed, not three quarters of an independently chosen Purāṇic unequal yuga. |
| [IV.3](../index.html#c4.3) | 6108–6114 | Subtract pāta from **true** lunar longitude to form the latitude argument. |
| [IV.34](../index.html#c4.34) | 6937–6938 | Someśvara's direct proportion of signed jyā and 4½°. Alternative to inverse-jyā of IV.3, not a correction to the apsis or node. |
| [III.21](../index.html#c3.21) | 5468–5628 | Retain the convergent distance triangle. Its direct and eccentric-complement longitude readings were already reviewed in COMBINED.md. |
| [IV.48](../index.html#c4.48) | 7231–7238, 7240–7252 | The lunar apogee inverse needs a sequence of true/mean lunar differences (moonrise observations); the pāta inverse needs observed half-durations, sign and quadrant, or a meridian-shadow observation. These cannot be supplied by a self-generated calculation as independent evidence. |

## Exact count derivation

Let D be the civil days in the yuga, n the **signed** revolution count, and t the fractional days since the existing Kali origin. Bhāskara's three-fourths residue and the current elapsed count give

    longitude(t) = 360 × frac(3n/4 + nt/D)

This is an exact rational reduction. For mandocca, 3 × 488219 / 4 = 366164 + 1/4; for pāta, 3 × (−232226) / 4 = −174170 + 1/2. Thus their zero points are respectively 90° and 180°, with daily rates +2929314/26298625° and −1393356/26298625°. The exact rates, not rounded decimals, are used. The reference-meridian civil-date conversion already in canon.py is retained, not re-derived here; all contact geometry is location-free.

The independent rational tracks agree with the frozen library at all 392 profile-phase evaluations to at most 5.6844e−14°. Advancing from the absolute yuga count is therefore equivalent to starting at the three-sign and six-sign quarter residues (the latter is half a circle). No omitted quarter or node sign remains to be corrected in the implementation. Swapping nodes by 180° changes the latitude sign rather than the absolute distance to the axis.

## 98-phase independent transfer

Enumerate half-lunations from the historical mean-motion rational clock and solve corrected conjunction/opposition in a ±1.5-day bracket. Run four profiles using the two already reviewed longitude and latitude rules, fixed refined karṇa, native dimensions, and existing shadow-cone geometry. The contact minimization uses ±0.35 day about each **predicted** phase. The solar sphere target is Earth itself, not a terrestrial observer. All forward rows are hashed before any NASA reference clock or class is read. The reference is the existing reviewed [NASA lunar catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html), [solar catalogue](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html) and [lunar phase table](https://eclipse.gsfc.nasa.gov/phase/phases2001.html). The lunar comparison is umbral; solar "both" means both umbral and antumbral sphere contact, not a computed geographical hybrid track.

| Period | Class agreement | Actual eclipse types correct | Miss | Extra | Wrong type |
|---|---:|---:|---:|---:|---:|
| 2021–2022 | 40/49 | 1/8 | 4 | 2 | 3 |
| 2025–2026 | 39/49 | 0/8 | 4 | 2 | 4 |
| Combined | 79/98 | 1/16 | 8 | 4 | 7 |

All four profiles agree on classifications, not identical phase times. The direct/inverse phase MAE is 217.64 min in 2021–22 and 217.86 min in 2025–26. The no-eclipse controls dominate these totals. This is deliberately **not** the earlier 97/98 observation-initialized screen. Removing that initialization returns 19 unresolved classifications, including eight misses.

### LE09699, 19 November 2021

At the independently generated opposition, the direct/inverse profile gives 02:59:54 UT (−358.10 min from reference *full-Moon phase*, not greatest eclipse), mandocca 62.327806°, pāta 46.698680°, true Moon 32.505381°, beta −1.102440°. Minimum outer umbral clearance is +169.218 yojanas; the native Moon never touches the umbra within the search interval. All four profiles miss, with positive minimum clearance +168.561 to +169.742 yojanas.

At the native syzygy and fixed distances, partial overlap occurs between absolute latitudes 21.10377′ and 50.25824′, whereas native |beta| is 66.14641′. Using the existing inverse of the source latitude geometry, partial contact would conditionally require a node displacement in [−9.7080°, −3.4597°] or [−24.9269°, −18.6786°] modulo 180°. These **label-conditioned diagnostic intervals** refer only to the exact syzygy with distances fixed. They are not a proposed correction or a bound on all conceivable models. No displacement is applied. The alternative rules change the conditional minimum only slightly. The previous observation-initialized disagreement between partial and total therefore cannot be resolved by removing initialization alone.

## Patterns: why recurrence is not exact

On the mean half-lunation lattice, a full lunation advances the Sun relative to the node by 30.67001768°, and the Moon relative to mandocca by 25.81611524° modulo a turn. These are identities from the unchanged rates and the synodic interval, not additional astronomical formulas. The draconic month is 27.21224811 d, anomalistic 27.55460187 d, synodic 29.53058181 d, eclipse year 346.62547510 d.

| Full lunations | Days | Sun relative to node axis (mod 180°, signed) | Lunar anomaly (mod 360°, signed) |
|---:|---:|---:|---:|
| 1 | 29.530582 | +30.670018° | +25.816115° |
| 6 | 177.183491 | +4.020106° | +154.896691° |
| 12 | 354.366982 | +8.040212° | −50.206617° |
| 223 | 6585.319743 | −0.586057° | −3.006301° |

Six mean lunations nearly return to the opposite nodal axis, while lunar anomaly shifts substantially. 223 lunations nearly return both, but the mean solar longitude differs by +10.509969°. This explains why near-cycle eclipses may differ in occurrence and size, not why an observed eclipse is missing. No repetition count is imposed as a correction.

## Reproduction and limits

    python3 kali_state_audit.py > /tmp/kali-state.json
    diff -u validation/kali_state.json /tmp/kali-state.json
    make test

Local JSONL traces include source digest, rates, every phase, mandocca/pāta, latitude, distances and contact margins, the forward ledger hash and post-freeze comparisons. They stay local. The four profile variants and geometric construction are inherited interpretations, not a claim of unique ancient physical geometry. The two source-fixed affine clocks are mathematically unique **given their transmitted counts, offsets and the frozen time argument**. The source passage IV.48 specifically requires independent evidence to change their inferred phase or rate. No source-supported extra term has been established in this run; it would be misleading to claim the eclipse is fixed. An independent historical datum or legitimately different transmitted forward rule would be needed to investigate further.
