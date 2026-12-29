# Sun–Moon–pāta: observer-free reverse intersection audit

**Profile:** ABH_ROOT, fixed Kali clock and transmitted constants. 2025–2026;
49 consecutive half-lunations. All ten discrepancies retained in the native
forward calculation. No observer coordinates, terrestrial observations,
local parallax, hour angle, horizon, daylight, or visibility test is used.
NASA classification/phase clocks are external reference labels only.

## Source decisions

Read the root verses and the corresponding original Sanskrit commentary
through the [chapter IV reader](../index.html#ch4) and its verse-specific
commentary ranges. The edition is the GRETIL composite electronic reading
after K. S. Shukla (Bhāskara I and Someśvara); this is a comparison of the
published textual witnesses, not a fresh collation of manuscript images.

| Passage | Role |
|---|---|
| [I.3–5](../index.html#c1.3), [IV.2–3](../index.html#c4.3) | Fixed revolution counts, ahargaṇa, and retrograde node. Bhāskara IV.3 distinguishes the node and the opposite node. Preserve both quadrants. |
| [I.6–8](../index.html#c1.8), [II.10](../index.html#c2.10) | Native orbital dimensions, diameters and maximum lunar vikṣepa. Preserve all lengths and units. |
| [I.10–12](../index.html#c1.10), [III.17–21](../index.html#c3.21) | Manda epicycle and jyā table; Bhāskara's karṇa refinement continues until no difference. Maintain the direct refined profile. |
| [IV.34](../index.html#c4.34) | Someśvara gives 4½ degrees times the jyā divided by radius. Audit this direct relation and the existing inverse-jyā reading separately. |
| [IV.37–38](../index.html#c4.37) | Root distinguishes solar obscuration by Moon, lunar obscuration by Earth shadow and eclipse phase timing. True longitudinal alignment and sufficient proximity to pāta are separate requirements. |
| [IV.39–40](../index.html#c4.39) | Similar-triangle shadow construction and native distance scaling. |
| [IV.41–44](../index.html#c4.41) | Exterior and interior contact conditions from diameters and displacement along/off the chord. |
| [IV.48](../index.html#c4.48) | Reverse latitude and distance from node; Someśvara explains how observed eclipses could constrain the count. Here reverse only the geometric inequalities, not an observed duration or fitted revolution count. |

Original Sanskrit: [root and composite commentary edition, GRETIL](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm).
Reference only: [NASA solar eclipse catalogue](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html),
[NASA lunar eclipse catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html).
The previously reviewed reference phase clocks and catalogue associations
are read from the tracked validation data only after the native phase search.

## Forward geometry

1. Independently solve true lunar longitude minus true solar longitude = 0°
   (solar) or 180° (lunar). Independently reduce the rational retrograde pāta
   count. Identify the nearest node (ascending or descending) and solve
   the Moon and Sun/antisolar axis crossings of that **same moving node**.
   Signed offset u is reduced relative to that branch. The time difference
   between these three roots is a direct diagnostic: the eclipse need not
   occur at an exact node crossing.
2. With native radius R, inclination I = 4.5°, and tabular jyā J, compute
   β = J⁻¹[J(I) J(u)/R] or β = I J(u)/R. Invert the relations as
   |u| = J⁻¹[R J(|β|)/J(I)] or |u| = J⁻¹[R |β|/I].
   Here J⁻¹ returns an angle on the first quadrant; restore both signs
   and both nodes before deriving the set of permissible displacements.
3. Use the IV.39–40 straight similar-triangle shadow. With source radius
   r_s, obscurer radius r_o, centre separation d and axial coordinate x
   measured behind the obscurer, k = (r_s − r_o)/d,
   L = r_o/k, and signed shadow radius w(x) = r_o − kx.
   Penumbral width radius uses k_p = (r_s + r_o)/d.
   A negative umbral radius beyond L corresponds to the antumbra.
   Lunar: Sun → Earth → Moon sphere. Solar: Sun → Moon → Earth sphere.
   Applying the same straight-cone construction to the Moon's shadow is
   an explicitly labelled spatial geometric derivation, not a claim that
   IV.39 transmits a second solar formula.
4. Transform native longitude, latitude and karṇa distances into the
   axial meridian (x,h). Exact numerical sine/cosine here merely embeds
   previously derived tabular angles into Euclidean coordinates; it does
   not replace the native jyā or epicyclic rules. The distance from the
   centre of the target sphere to the solid cone, minus the target radius,
   is the exterior gap. Negative means overlap, positive a miss. A centre
   inside the solid cone has distance zero, hence the negative margin
   saturates at minus the target radius; it is not penetration depth.
   For lunar totality the corresponding containment margin is target
   radius minus the signed shortest distance to the umbral side/base.
   For solar types, penumbra only is partial; umbral contact is total;
   antumbral contact is annular; both is reported as “both”, not a claim
   to have computed a geographical hybrid eclipse track.
5. Independently minimize each gap in a ±0.35 day window around native
   syzygy, using the existing deterministic bracket/minimum routine.
   Earth radius enters solar geometry solely as the physical target
   sphere, not as an observer, observation or local topocentric correction.
   The Earth-centre disc type is separately reported; an Earth-centre
   disc has no direct equivalence to the NASA global classification.
   The lunar comparator is an umbral-only native classification.
   No exact solar path or local contact schedule is claimed.

## Results

Both modes produce identical categories for all 49 phases: **39 matches
(all no-eclipse controls), four missed events, two extra events and four
incorrect types**. Native and prior forward results are identical.
The independently reduced node closes to 5.69e-14°, both node crossing
roots to 6.38e-9°, and first-quadrant jyā inverse to 5.98e-13°.
Dates are reference catalogue dates or native date for the two extras.
Positive crossing time means after the native phase. Gap order: lunar
exterior/containment; solar penumbra/umbra/antumbra. Units yojana.

| Date / ID | Catalogue | Native | u (°) | β (arcmin) | Moon-to-node time (h) | Solar-axis-to-node time (d) | Minimum gaps | Required manda at reference phase (°) |
|---|---|---|---:|---:|---:|---:|---|---:|
| 2025-03-14 LE09706 | total | none | -13.0253 | +60.79 | +25.17 | +12.43 | +94.458, +409.458 | +1.210 |
| 2025-03-29 SE09563 | partial | total | +3.0051 | +14.15 | -5.08 | -2.88 | -525.000, -387.530, +252.316 | -3.585 |
| 2025-09-07 LE09707 | total | none | -12.5526 | -58.63 | +21.99 | +12.23 | +8.561, +323.561 | -6.215 |
| 2025-09-21 SE09564 | partial | annular | +1.7993 | -8.47 | -3.37 | -1.75 | -525.000, +2156.519, -443.209 | +2.061 |
| 2026-02-17 SE09565 | annular | none | -20.1122 | -92.70 | +36.81 | +18.97 | +146.167, +3197.526, +488.135 | -6.731 |
| 2026-03-03 LE09708 | total | partial | -5.2586 | +24.73 | +9.39 | +4.98 | -157.500, +0.896 | +3.111 |
| 2026-03-18 extra-2026-03-18 | none | partial | +11.1627 | +52.25 | -20.09 | -10.61 | -317.318, +1120.884, +23.072 | -6.506 |
| 2026-08-12 SE09566 | total | none | -19.8643 | +91.61 | +34.03 | +19.59 | +62.734, +384.368, +1459.753 | +1.988 |
| 2026-08-28 LE09709 | partial | total | -4.3321 | -20.39 | +8.22 | +4.26 | -157.500, -24.742 | -6.693 |
| 2026-09-11 extra-2026-09-11 | none | total | +9.9909 | -46.81 | -17.30 | -9.78 | -379.822, -43.475, +34.437 | +2.817 |

## Reverse inequalities, not a new constant

At each **exact native syzygy**, hold native Sun/Moon distances fixed,
solve each tangency boundary over 0 ≤ |β| ≤ 4.5°, classify the intervening
open bands, and invert both jyā readings. Let an unknown displacement δΩ
describe the diagnostic difference between the frozen node and a node
that would satisfy the target **type**. Then u' = u − δΩ modulo 180°.
All allowed intervals, including opposite sides of the node, are
retained. Negative δΩ is westward. Endpoints are limiting tangencies,
not guaranteed eclipse interiors. No selected value is inserted into the
engine and no catalogue-coincident date or contact time is implied.

| Case | Allowed absolute node arc for target (inverse jyā, °) | Least displacement on same side (°) |
|---|---|---:|
| LE09706 | 0.000000 – 4.665426 | -8.359868 |
| SE09563 | 11.284358 – 18.570643 | -8.279279 |
| LE09707 | 0.000000 – 5.376043 | -7.176581 |
| SE09564 | 10.238294 – 16.897632 | -8.438978 |
| SE09565 | 0.000000 – 10.387090 | -9.725092 |
| LE09708 | 0.000000 – 5.220775 | -0.037863 |
| extra-2026-03-18 | 17.660289 – 90.000000 | -6.497574 |
| SE09566 | 0.000000 – 11.338741 | -8.525559 |
| LE09709 | 4.818142 – 11.243049 | +0.486076 |
| extra-2026-09-11 | 17.998355 – 90.000000 | -8.007406 |

Taking the intersection of each case's complete allowed displacement sets:

| Scope | Inverse jyā δΩ (°) | Direct jyā δΩ (°) |
|---|---|---|
| Ten discrepant types | −10.479413 to −9.725092 | −10.475533 to −9.732848 |
| All 49 phase classifications | −9.732761 to −9.725092 | −9.746628 to −9.732848 |

This is a new constraint result: the ten type discrepancies could share
a westward shift in an exact-phase inverse model with native distances,
but the 39 other phase classifications constrain the range to hundredths
of a degree. The two 49-phase limiting intervals are disjoint. This
does not recover a transmitted law, nor authorize a shift. In particular,
zero is absent, and no source justifies replacing the count or node
initialization. No forward simulation with these inferred offsets is
performed. The intervals are **classification constraints**, not a fit to
eclipse clocks, durations, magnitudes or locations. They must not be used
as an ephemeris correction. The previous IV.48 observed-duration
diagnostic tested a different, more restrictive condition.

## Manda inversion at separate reference phase clocks

Holding native mean lunar longitude, Sun and pāta fixed, diagnose the
true-phase requirement at the reference phase clock, not a local maximum.
Let q be the original lunar manda epicycle fraction. The required lunar
correction is e = wrap(λ_s + phase − mean λ_m). For the native direct
equation e = −J⁻¹(q J(k)), solve J(k) = −J(e)/q. This has no real solution
if |e| exceeds J⁻¹(Rq) = 5.019392°. Otherwise retain both k and 180°−k,
derive the required mandocca = mean λ_m − k, and evaluate the same native
karṇa and shadow geometry. These are counterfactual constraints, not
altered apsides in the engine.

Four cases have no real solution at the reference clock: LE09707
(−6.215°), SE09565 (−6.731°), extra March 2026 (−6.506°), LE09709
(−6.693°). The six remaining cases give twelve candidate apsides per
latitude reading, none equal to the frozen apsis; only one candidate
gives the reference type at the frozen pāta (LE09708). The native
LE09708 is near grazing totality, +0.896 yojana containment gap.
No candidate is applied.

The modern reference relative node and latitude are reported separately
for comparison at the same clock; they do not enter any native geometry
or inverse band computation. The geometry remains tied to native
distances (Sun/Moon ~12–15), not modern distances (~367–422).

## Reproduce

```sh
python3 intersection_audit.py > validation/intersection.json
make test
python3 reader/check.py
```

The audit logs begin with 49 independent native computations, then 98
inverse constraints, ten reverse case records and the summary. Logs are
local only (`.aryabhatiya/logs`); the published JSON excludes runtime
logs and includes reviewed intermediate calculations, all inverse
branches and freeze hashes. The test verifies exact replay, kernel hashes,
independent root closure, cone geometry, all categories, all common
intervals, the four impossible manda values and twelve possible branches.

The historical root and commentary edition and the frozen kernel remain
byte-for-byte unchanged. The separately labelled geometry and inverse
diagnostics do not alter eclipse predictions, constants or epochs.
