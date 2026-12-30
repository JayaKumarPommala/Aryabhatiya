# Reverse engineering lunar contact geometry — exact inverse constraints

[Commentaries](../index.html#commentary-pipeline) · [Reproduce](../lunar_inverse_geometry_audit.py) · [Reviewed JSON](../validation/lunar_inverse_geometry.json)

**Scope:** unchanged strict ABH_ROOT and historical combined profile. The latter uses subsequently transmitted position rules and an existing geometric penumbral extension. This investigation inverts its equations; it does not create a predictive law, fit a correction, change an orbital count, modify a distance or diameter constant, or initialize from NASA. Original Sanskrit electronic editions are reviewed; no new physical manuscript collation.

## Textual evidence

* Āryabhaṭīya I.6–9 and Bhāskara I, [GRETIL composite](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm): the independently verified circumference-to-radius construction fixes the mean yojana-karṇas. See [KAKSA_KARNA](KAKSA_KARNA.md).
* IV.3, Bhāskara: *sphuṭacandramasaḥ pātaḥ viśodhyate*. Nodal subtraction; latitude and distance transfer retain the original and previously reviewed later rules. The prior inverse [boundary audit](LUNAR_BOUNDARIES.md) rules out a common node-only post-state displacement with the non-eclipse controls.
* IV.39–40, [Golapāda](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya.4): *chāyāgracandravivaram*, subtract the Moon's distance from the shadow length, then obtain the physical diameter. [Parameśvara](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.4): *candrasya sphuṭayojanakarṇena*, true lunar distance.
* IV.41–42, Parameśvara: *kevalasya candravikṣepasya vargaṃ viśodhayet*, square of the lunar latitude in the chord, no terrestrial observer location. Someśvara/Bhāskara's cached discussion is already logged, including convergence at contacts (*yāvat aviśeṣam*). The umbral sum/difference of radii does not specify an independent penumbral eclipse category.
* III.2–5: native seasons and ayanas (not Gregorian-month switches), true and mean Sun, boundary distances, lunar node and mandocca logged.

[Sanskrit source ranges and SHA-256 hashes](../validation/lunar_inverse_geometry.json) refer to the cached Bhāskara/Someśvara electronic commentary, not a new manuscript reading.

## 1. Exact tangent inverse

For the unchanged signed cone at each independent moving clearance minimum, let S and M be true distances, x and h axial and transverse positions, θ = atan2(h,x), α = asin(Q/S), Q = R_S + R_E (penumbra) or R_S − R_E (umbra). Let C = R_E + R_M for the outer edges or R_E − R_M for the inner edge.

    G = M sin(θ ± α) − C
    θ* = asin(C/M) ∓ α             [contact]
    α* = ± (asin(C/M) − θ)
    S* = Q/sin(α*)                 [when the root is in the positive domain]

Minus in G for penumbra, plus for umbra. This is an exact rewrite of the existing signed normal, not a new source prescription. It reproduces the native gap and the critical-distance boundary to 1e-7 yojana. A negative native gap means contact. A zero gap is tangency, not positive clearance. At each *original* minimum any complete absence must clear that instant as well; hence the solar-scale constraints are necessary (not sufficient for a whole moving contact to vanish). No hypothetical distance is installed.

For P, increasing S decreases α and increases G; for U, increasing S decreases α and decreases G, in the near-opposition domain. Therefore a common positive solar-distance multiplier cannot satisfy both required directions. This conclusion does not require a modern solar distance.

## 2. Exact moving-minimum inverse for lunar scale and normal offsets

Holding *all angles and S* fixed at every instant, hypothetical common M multipliers satisfy

    G_λ(t) = λ (G(t)+C) − C
    min G_λ = λ (min G + C) − C  (λ > 0).

The moving minimum is preserved exactly. For positive native coefficient G_min+C, absence requires λ > C/(G_min+C) and presence requires λ ≤ this ratio. A nonpositive coefficient cannot clear for any positive λ. This is a geometric sensitivity, not a physically consistent recalculation of first/second karṇa or an authorized source correction. In particular it holds the latitude transfer fixed, unlike a changed ephemeris.

For arbitrary independent additive constant clearance shifts d_P, d_U, d_T, min(G+d) = min(G)+d. An absent edge requires d > −min(G); a present edge requires d ≤ −min(G). Even letting each edge have its own constant offset is a weaker diagnostic than source geometry. Every label imposes bounds; no choice of offset is fitted. The extremal lower/upper constraints determine exact feasibility for this diagnostic. They are compared separately in all six native seasons, both ayanas and the three recurrence windows. An interval with strict lower ≥ inclusive upper is empty.

## 3. Literal source umbral inversion

Under the original IV.39–40 taper and IV.41–42 angular chord, evaluate the already-existing literal-state function on the same historical kinematics (not strict root predictions):

    G_arc = separation_arcmin − R*C/M + R*(R_S−R_E)/S.

Here R is the frozen jyā radius, and C is sum/difference as above. This gives S* = R*(R_S−R_E)/(R*C/M−separation) whenever denominator is positive. It is evaluated at an independently solved minimum of the literal angular chord, with the corresponding ingress and egress. The source-only umbral classification is reported against a projected reference taxonomy in which NASA penumbral counts as **no umbral contact**, not as a correct prediction of a full penumbral event. The extended classifications remain visible.

## 4. Blind prediction and reference separation

The native 2001–2100 ledger was verified by hash before performing all inversions. Native phase, three tangent minima, contacts, literal two edge minima and their contacts, all seasonal/ayana and Sun–Moon–pāta states are logged using the unchanged clock. Native results are hashed before the reference-labelled ledger is opened. NASA supplies comparison labels only. The catalogue is [NASA GSFC 2001–2100](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html), Eclipse Predictions by Fred Espenak and Jean Meeus. For May 2023 only, the earlier independent normalized gamma/radius attribution is read *after* the native inverse freeze. Its reference radii are reconstruction conventions, not measured physical radii; the three non-events have no reference gamma and no imputed positions.

## 5. Results: four recent cases

| Date | Ṛtu / ayana | Edge | Gap yojana | S*/S | M*/M | Angular deficit arcmin | Literal umbra gap arcmin |
|---|---|---|---:|---:|---:|---:|---:|
| 2023-04-06 | Vasanta / Uttarāyaṇa | penumbra | -4.938522 | 1.023491402 | 1.007288670 | 0.468513 | 32.505200 |
| 2023-05-05 | Vasanta / Uttarāyaṇa | outer | -20.616259 | 0.855752874 | 1.031147856 | 2.075875 | -2.075466 |
| 2023-09-29 | Śarad / Dakṣiṇāyana | penumbra | -6.237288 | 1.035716225 | 1.009223173 | 0.699466 | 32.067370 |
| 2024-10-17 | Śarad / Dakṣiṇāyana | penumbra | -57.493016 | 1.473798285 | 1.091987798 | 6.595604 | 26.547818 |

The necessary common solar scale must exceed 1.473798285 (2024-10-17) **and** be below 0.855752874 (LE09702), an empty set. These numbers are zero-contact inverses, not proposed changed constants. LE09702 literal umbral chord has negative gap −2.075466 arcmin; its analogous solar scale is 0.855785373, independently confirming the exact cone direction. No ambiguity between the angular chord and the extended tangent implementation explains the remaining umbral overlap.

## 6. Century and recurrence controls

| Group | Phases | Extended matches | Baseline umbral matches | Literal umbral matches | Common lunar scale interval |
|---|---:|---:|---:|---:|---|
| century | 1237 | 1170 | 1206 | 1206 | empty |
| 2001–2026 | 322 | 302 | 314 | 314 | empty |
| Śiśira | 200 | 179 | 189 | 189 | empty |
| Vasanta | 207 | 195 | 201 | 201 | empty |
| Grīṣma | 215 | 213 | 214 | 214 | nonempty |
| Varṣā | 211 | 201 | 206 | 206 | empty |
| Śarad | 205 | 193 | 200 | 200 | empty |
| Hemanta | 199 | 189 | 196 | 196 | empty |
| Uttarāyaṇa | 622 | 587 | 604 | 604 | empty |
| Dakṣiṇāyana | 615 | 583 | 602 | 602 | empty |
| -1 | 74 | 70 | 73 | 73 | empty |
| 0 | 74 | 70 | 73 | 73 | empty |
| 1 | 74 | 72 | 73 | 73 | empty |

Literal umbral class equals the projection of the combined extended class for all 1,237 phases. Both give 1,206/1,237 in the umbral-only reference comparison; the full classes remain 1,170/1,237. The 36 extra extended penumbral events are not proof of 36 correctly calculated penumbral events. All 31 remaining umbral mismatches survive.

| Hypothetical change | Strict lower (date / edge) | Inclusive upper (date / edge) | Feasible |
|---|---|---|---|
| century: lunar scale | 1.127635921 (2016-08-18, penumbra) | 0.965484714 (2015-04-04, inner) | no |
| century: penumbra | 77.251455340 (2016-08-18, penumbra) | 70.070825804 (2096-06-06, penumbra) | no |
| century: outer | 54.765202000 (2100-02-24, outer) | 37.267641855 (2088-05-05, outer) | no |
| century: inner | 6.688891773 (2086-11-20, inner) | -13.137823446 (2015-04-04, inner) | no |
| 2001–2026: lunar scale | 1.127635921 (2016-08-18, penumbra) | 0.965484714 (2015-04-04, inner) | no |
| 2001–2026: penumbra | 77.251455340 (2016-08-18, penumbra) | 71.256793381 (2013-05-25, penumbra) | no |
| 2001–2026: outer | 33.796252356 (2017-02-11, outer) | 64.893266813 (2013-04-25, outer) | yes |
| 2001–2026: inner | -15.022723298 (2026-08-28, inner) | -13.137823446 (2015-04-04, inner) | yes |
| 0: lunar scale | 1.091987798 (2024-10-17, penumbra) | 1.068665031 (2021-05-26, inner) | no |
| 0: penumbra | 57.493016223 (2024-10-17, penumbra) | 341.697571959 (2023-05-05, penumbra) | yes |
| 0: outer | 20.616259430 (2023-05-05, outer) | 77.974313717 (2024-09-18, outer) | yes |
| 0: inner | -15.022723298 (2026-08-28, inner) | 23.613010669 (2021-05-26, inner) | yes |

Even the present 74-phase window requires M/M0 > 1.091987798 to clear the October false eclipse but M/M0 ≤ 1.068665031 to preserve the May 2021 totality. The century interval is empty for each independent additive edge shift. The present-window independent offsets have nonempty intervals, demonstrating why a case-local tuning can appear successful but fails the wider controls. This is not authorization to select any offset, including a season-specific one. Historical 2001–26 controls alone already conflict for penumbra (2016-08-18 vs 2013-05-25); the future catalogue predictions provide an additional independent control.

## 7. LE09702: reference-only clearance partition

Native center clearance -20.616226053, reference-normalized clearance 13.076277186 yojana. Source gamma and eclipse magnitudes are taken from the previous verified NASA ledger, not fed into the native model. Differences in effective shadow radii, disc normalization and centers are described at their respective minima.

| Component(s) | Increase in clearance (yojana) | Remaining clearance (yojana) | Clear? |
|---|---:|---:|---|
| axis | 3.749770 | -16.866456 | no |
| shadow | 15.509224 | -5.107002 | no |
| disc | 14.433510 | -6.182716 | no |
| axis + shadow | 19.258993 | -1.357233 | no |
| axis + disc | 18.183280 | -2.432946 | no |
| shadow + disc | 29.942734 | 9.326508 | yes |
| axis + shadow + disc | 33.692503 | 13.076277 | yes |

None of the three measured reference-normalized differences is sufficient alone. Only the combined shadow and lunar-disc difference clears the native overlap without the axis term. This is a diagnostic attribution — not an independently authorized change to the transmitted lunar diameter or shadow. No modern distance, radius, or node was incorporated. The three false penumbral phases have no NASA eclipse gamma; no residual position is invented.

**Disposition:** no new source-authorized repair. All four extended discrepancies remain visible. A uniform Sun-only scale, fixed-angle Moon-only scale, arbitrary independent constant normal offsets across the century, and the literal angular chord do not furnish a repair; prior common one-node-only obstruction also remains. This does not exhaust physically coupled or historically attested time-dependent ephemerides. Do not equate a reference-only inverse boundary with a valid correction.

Reproduce:

```bash
python lunar_season_migration_audit.py > /tmp/arya-migration-native.json
python lunar_inverse_geometry_audit.py /tmp/arya-migration-native.json > /tmp/arya-inverse-geometry.json
python -m unittest discover -s tests -p test_lunar_inverse_geometry.py
```

Native predictions SHA-256: `d09c8b38f7f62450d91f8bf65ddc0be62e9a5b83bcff076c59013a4d118fffe8`. Logs reviewed locally; not published.
