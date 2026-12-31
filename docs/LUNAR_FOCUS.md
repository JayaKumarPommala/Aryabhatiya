# Focused four-case eclipse decision — terminal evidence audit

[Commentaries](../index.html#commentary-pipeline) · [Run](../lunar_focus_audit.py) · [Reviewed evidence](../validation/lunar_focus.json)

**Disposition:** all four cases receive a quantitative reverse-engineering decision. No original count, epoch, distance/diameter, inclination, source kernel, observer initialization, or historical combined predictor is altered. The completed audit does **not** claim four repaired native predictions. It closes the focused investigation as an identified structural/model limitation under the tested, authenticated source readings. It is not a mathematical proof about every possible undiscovered manuscript or historical rule.

## 1. Original rules and source boundary

The original Sanskrit and Bhāskara I / Someśvara printed commentary corpus is independently hash-checked (7,296 cached lines), including I.3–9, III.5–6, III.18–21, IV.3 and IV.39–44. The independent Sūryadeva critical-apparatus readings remain separate historical witnesses; no new physical leaf collation claimed. See [manuscript ledger](LUNAR_MANUSCRIPTS.md), [kakṣā/karṇa scale](KAKSA_KARNA.md), [contact chord](LUNAR_KARNA.md), and [GRETIL Sanskrit](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm).

- I.6: Bhāskara's *candramasaḥ liptā daśayojanāni* fixes lunar arcminute travel at ten yojanas. The reciprocal revolution-count construction and II.10 circumference-to-radius conversion give mean lunar 34,377.387319 and solar 459,585.370512 yojanas. The mean ratio is exactly 4,320,000/57,753,336 = 0.0748008738404. I.7 gives the physical diameters 1050, 4410 and 315 yojanas (Earth, Sun, Moon). Bhāskara's solar parallax example is about 3′56″; this is **not** modern solar parallax.
- III.18–21: first manda and true karṇa are calculated from the same corrected triangle. An alternate apsis would change both distance and longitude. III.5–6 time and revolution rules and IV.3 (*sphuṭacandramasaḥ pātaḥ viśodhyate*) establish the signed nodal argument; no phase- or case-specific shift is attested.
- IV.39: *bhūravivivaram vibhajet bhūguṇitam tu ravibhūviśeṣeṇa* gives shadow length as Sun distance × Earth diameter / difference of diameters. IV.40 tapers to true lunar distance; IV.41–42 uses the sum/difference of apparent radii and lunar deviation; IV.44 relative travel. The literal source distinguishes umbral contacts, not the modern standalone penumbral category. Three modern-category mismatches are thus in the separately disclosed finite-cone extension, while LE09702 remains a real literal umbral mismatch in the historical combined witness.
- The frozen historical combined profile contains later mean and second corrections. It is **not** strict root Āryabhaṭīya. Both profiles are validated separately; neither is promoted or modified.

## 2. Native-first loop and complete independent references

Freshly loop over 74 full moons in 2021–26, six previously declared source/historical profiles and two literal/strict controls (592 phase-profile evaluations). Compute actual phase roots and moving signed contact minima and contacts, with seasonal context at each. Verify the source variants against their independently archived 74-phase ledger; all agree. Only after the complete native prediction fingerprint is sealed open reference labels and positions.

New, independently scheduled Earth-centre JPL Horizons DE441 vectors from 2022-11-01 to 2025-01-01 at six-hour cadence (3,169 Sun/Moon paired vectors; geometric J2000 ecliptic km, UT). This fills the 2023–24 hole, including non-events, not a query for the four problem dates. The two cache joins have 241 and 245 overlapping rows, with identical values. The existing 2021–22 and 2025–26 caches provide all other phases. Source [Horizons API](https://ssd.jpl.nasa.gov/api/horizons.api), [documentation](https://ssd-api.jpl.nasa.gov/doc/horizons.html). Six- versus four-point interpolated phase root difference ≤0.029129 s. The geometry is a reference proxy, not exact NASA catalogue computation.

All 74 phases have independent reference vectors. Physical geometric cone matches 73/74 NASA classes; a reference-only Danjon-style radius enlargement (1+1/85) matches 74/74. It changes the geometric May 2021 partial prediction to total, not one of the four current cases. Both proxies agree with NASA in all four target cases. Source: [NASA century catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html) and [2023 May 5 diagram](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2023May05N.pdf), umbral magnitude −0.0457; reference enlargement [NASA](https://eclipse.gsfc.nasa.gov/OH/OHres/LEshadow.html). No external positions or enlarged radius enter a forward native prediction.

## 3. Exact reverse threshold (native moving minimum)

Use Earth-radius-normalized distances and radii. Let e be signed relative longitude from opposition, b lunar latitude, M lunar distance, S solar distance, r_s the solar radius, r_m the lunar radius. The already implemented cone side is

    x = M cos(b) cos(e)
    h = M hypot(cos(b) sin(e), sin(b))
    q_p = -(r_s+1)/S
    q_u = (r_s-1)/S
    G = h sqrt(1-q²) + q x - 1 - r_m

Inner margin changes the final −r_m to +r_m. With theta = acos(cos b cos e), an outer tangent satisfies theta = asin((1+r_m)/M) − asin(q). Invert at the actual native minimum, holding other inputs fixed; the required angle increase is necessary for no overlap there, not sufficient for removing every possible contact on the path. Invert the tabulated IV.3 latitude and existing distance transfer to obtain a *conditional* pāta change. Its zero-margin closure is independently evaluated with the existing calculator. No candidate nodal angle is installed.

| Date | Required boundary | Native gap (Earth radii) | Physical reference gap | Required axis increase (arcmin) | Pāta-only change (deg) |
|---|---|---:|---:|---:|---:|
| 2023-04-06 | Penumbra | −0.00941 | +0.16200 | 0.46851 | +0.10656 |
| 2023-05-05 | Umbra outer | −0.03927 | +0.03538 | 2.07588 | −0.45387 |
| 2023-09-29 | Penumbra | −0.01188 | +0.14241 | 0.69947 | +0.15268 |
| 2024-10-17 | Penumbra | −0.10951 | +0.05035 | 6.59560 | −1.42510 |

The four required changes do not agree in sign or size; they are neither new rates nor inferred observations. For the May case the literal source chord remains negative (about −2.075 arcmin); exact modern cone implementation versus the historical angular chord is not a repair. The phase-aligned comparison separates inherited clock offset from path/radius disparity; a uniform translation of the entire trajectory cannot change its minimum clearance. All four native oppositions are 33.84–43.10 minutes late relative to the independent geometric roots.

The reference lunar osculating node/apogee from the local derivative of the DE441 position are compared with native node/apogee relative to the Sun (nodal axis modulo 180°). They are **instantaneous osculating**, not a uniquely defined mean node or apsis and not an observational initialization. The fixed native ecliptic and J2000 frame are distinct. For each case the conditional apsis-only inversion at the same native clock holds Sun, lunar mean and node fixed, recomputes first manda, first true distance, projection, and second distance, and records *all bracketed* roots for matching reference lunar distance along with residual longitude/latitude. This is inverse sensitivity, not an adopted angle or a fit to NASA.

## 4. Separate angular path, lunar karṇa and the coupled solar scale

At each model's independent edge minimum, evaluate all 64 component replacements and average the marginal contributions over all 6! orders. The sum equals the reference minus native margin; this is an exact descriptive decomposition, not uniquely causal dynamics. A separate regrouping uses the two natural solar ratios a = r_s/S and p = 1/S, so q_p = −(a+p) and q_u = a−p. Swapping a raw radius while holding the other model's solar distance produces meaningless mixed scales; grouped solar ratios are the interpretable diagnostic.

A uniform change of yojana units cancels out of a, p, r_m and M in Earth-radius units. In the original scale the Sun's distance is roughly 875 Earth radii and solar radius 4.2 Earth radii, whereas reference Sun distance is roughly 23,500 Earth radii and solar radius 109.076 Earth radii. The actual solar angular radius ratio is of the same order, but the Earth/Sun ratio p is roughly 26–27 times larger in the frozen source scale. This broadens the penumbra and reduces umbral taper for a fixed lunar angular path. It is intrinsic to the transmitted scale, not a numerical division mistake.

Across all 74 opposition roots, native S/R_E = 840.752–912.370; reference S/R_E = 23,063.151–23,845.577. The ratio of native p to reference p ranges 26.1319–27.4319.

The original III.21 triangle itself bounds the possible change: if both table legs have magnitude ≤R and epicycle fraction q_s=3/80, K ≤ sqrt(2)R + q_s K, so K/R ≤ sqrt(2)/(1−q_s). Even this very generous bound gives S/R_E ≤ 1,286.24, vastly below the reference Sun distance in all 74 phases. No change of mandocca phase or true-karṇa numerical solver can make the original scale a modern one while retaining the same source parameters. This proves a specific intrinsic scale mismatch, **not** that no possible source-based method could ever match 74 classifications.

At the wrong boundary, the grouped attribution to the relative latitude and Earth/Sun ratio is positive in all four cases, in Earth radii:

| Date | Relative longitude | Latitude | Lunar distance | Solar radius/distance | Earth radius/solar distance | Lunar radius | Total gap change |
|---|---:|---:|---:|---:|---:|---:|---:|
| Apr 2023 | +0.00371 | +0.22128 | −0.16243 | +0.00961 | +0.07163 | +0.02760 | +0.17140 |
| May 2023 | +0.00218 | +0.09555 | −0.11217 | −0.00564 | +0.06713 | +0.02760 | +0.07465 |
| Sep 2023 | +0.00271 | +0.09434 | −0.04030 | +0.00711 | +0.06283 | +0.02760 | +0.15429 |
| Oct 2024 | +0.00260 | +0.08217 | −0.02365 | +0.00866 | +0.06248 | +0.02760 | +0.15986 |

The apsis-only inverse finds two distance-matching branches in April and May 2023, but their longitude residuals are +6.687/+541.726 and +74.486/+523.811 arcmin respectively. Neither branch matches both relative longitude and distance. September 2023 and October 2024 have no bracketed root on the 0.5° sampled apsis sweep: reference lunar distances at the native clock are 56.697 and 56.034 Earth radii, below sampled minima 56.947 and 56.941. This is a sampled inverse range, not a proof of global absence. This rules out a simple apsis-only diagnosis on the computed branches.

Native and reference curves are aligned at their independently found opposition roots. Single and grouped component substitutions are then evaluated over the full common relative time window on all 74 phases, with a grid bracket and golden refinement of each minimum. These are deliberately non-native counterfactual negative/positive controls; not installed. Source-only alternatives and diagnostics are never mixed up.

| Counterfactual reference-only path substitution | Correct / 74 | Target repairs | Regressions |
|---|---:|---:|---:|
| None — frozen native | 70 | 0 | 0 |
| Relative longitude | 70 | 0 | 0 |
| Relative latitude | 73 | 3 | 0 |
| Lunar true karṇa | 66 | 0 | 4 |
| Moon-radius ratio | 72 | 2 | 0 |
| Solar angular radius ratio | 71 | 1 | 0 |
| Earth/Sun distance ratio | 72 | 3 | 1 |
| Both solar ratios | 72 | 3 | 1 |
| Latitude + both solar ratios | 71 | 4 | 3 |
| All physical reference geometry | 73 | 4 | 1 |
| All reference geometry plus atmospheric-radius proxy | 74 | 4 | 0 |

The combined latitude + solar control causes three regressions (2021-05-26, 2025-03-14, 2026-03-03). The full geometric reference corrects those except May 2021, where the separately labeled enlarged reference matches the catalogue. A selective swap on four dates would be fitting and is prohibited.

## 5. Completion gates

- 74 phases and all 6 ṛtus/2 ayanas; 180 6/12/24-lunation recurrence controls. Complete reference coverage.
- Historical extended baseline: 70/74; its literal umbral component: 73/74. Strict original source-only umbral clock: 61/74. Do not represent those differing taxonomies as equivalent or claim 73/74 original ABH.
- Sūryadeva proportional variant repairs September 2023 and October 2024 but regresses November 2021 and March 2024; no net improvement. Neither quadrant inversion nor unprojected variant satisfies a no-regression gate.
- Reference latitude path alone eliminates three target mismatches without regressions (73/74); the remaining October 2024 case needs other geometry. A longitude path alone leaves 70/74. This narrows the practical error; it is not a source-authorized latitude correction.
- The native original source calculations, exact inverses, and every previously declared source profile have been rechecked. The tested source variants do not improve the frozen extended baseline. No repair is installed. The reference-only experiments validate the diagnosis, not a new engine.

**Stopping decision:** do not start another unconstrained variant sweep. Within the current evidence and frozen constraints, preserve all four extended mismatches, of which three are in the non-original penumbral extension and one is historical literal umbral. Future work should reopen only on newly authenticated Sanskrit evidence for a materially different rule or an explicit change in the permitted objective. No claims that all possible interpretations or manuscripts are exhausted.

Reproduce `python lunar_focus_audit.py > /tmp/lunar_focus.json`. Full native and inverse traces are local only; reviewed results and all reference cache provenance are in the repository.
