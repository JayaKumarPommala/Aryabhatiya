# Lambana, avanati, lunar plane, gati and bimba controls

[Commentaries](../index.html#commentary-parallaxplane) ·
[Phase replay](../swiss_parallax_plane_audit.py) · [Node decomposition](../swiss_node_factor_audit.py) ·
[Phase results](../validation/swiss_parallax_plane.json) · [Latitude factors](../validation/swiss_node_factors.json)

The existing historical mean-element experimental profile, frozen
Earth/Sun/Moon diameters, revolution counts, jyā table, epoch, apsis
and node training models, native 24° obliquity and 4½° inclination,
all previous reviewed artifacts, and 2027 forecast are unchanged.
Ujjain 23.18239° N, 75.77643° E, spherical geometric centre horizon at
zero observer height. 2000–2026 has already been examined in prior
runs, so this is a diagnostic replay rather than a new blind holdout.
Swiss 2.10.04 is a computational comparator, not a historical observation.

## Original source register

The GRETIL [Bhāskara I and Someśvara, after Shukla (1976)](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm)
edition is already embedded in the reader; line ranges and phrase
hashes are checked. This is not a claim of new manuscript collation.

- [I.7](../index.html#c1.7) **मध्यमयोजनकर्णेन मध्यमः, स्फुटेन स्फुटः**:
  mean and true apparent sizes, respective own distance.
- [I.4](../index.html#c1.4), [I.8](../index.html#c1.8),
  [IV.3](../index.html#c4.3): **स्फुटचन्द्रमसः पातः विशोध्यते**.
  Bhāskara's true-Moon-minus-node argument, original inclination.
- [III.25](../index.html#c3.25): **स्फुटभुक्त्यन्तरलिप्ताभिः**;
  true daily relative motion is used in time conversion.
- [IV.33–34](../index.html#c4.34), commentary lines 6922–47:
  **स्फुटयोजनकर्णः भागहारः**; per-body parallax divisor.
  **अवनतिविक्षेपयोः**: signed combination of relative parallax and
  actual latitude. The longitudinal difference converts to time using
  the actual daily relative motion. Repeat beginning/end independently.
- [IV.35–36](../index.html#c4.36) rise/setting corrections:
  **न मध्याह्नार्धरात्रयोः**. Their horizon-specific corrections are
  not simply a global longitude offset or a second parallax correction.
- [IV.38](../index.html#c4.38): **स्फुटशशिमासान्ते**; near-node
  conjunction/opposition and local solar eclipse middle versus
  geocentric lunar month end. The witness explicitly distinguishes the
  local time correction on two sides of the meridian.
- [IV.41–42](../index.html#c4.41): sum/difference radii and **यावत्
  अविशेषम्**; separate moving ingress/egress.
- [IV.48](../index.html#c4.48): observational inverse establishment of
  pāta. Infer from signed latitude and quadrant; not a licence for
  fitting reference inclinations or per-event corrections.
- Earlier review of Parameśvara IV.3 and Nīlakaṇṭha IV.46 in
  [FIRST_SPHUTA](FIRST_SPHUTA.md), [PATA](PATA.md): true lunar motion
  is interpreted as ecliptic longitude. A second projection conflicts
  with the latter commentarial interpretation; hence the orbital
  projection below is a labelled geometric control rather than an
  accepted rule.

## 1. Other parameters: ecliptic versus orbital circle

Use I=4.5°, node Ω and original corrected Moon angle λ.
If λ already ecliptic, the exact geometry of the fixed inclined plane is

    β = atan(tan(I) sin(λ−Ω)).

Alternatively treat λ as argument on the orbital circle; rotate once,

    λ' = Ω + atan2(cos(I) sin(λ−Ω), cos(λ−Ω))
    β' = asin(sin(I) sin(λ−Ω)).

These are geometrical verifications of a plane, not newly transmitted
Sanskrit forecasting rules. The former does not move conjunction;
the latter re-roots conjunction and opposition. Both preserve the
same karṇa, physical radius and source mean tracks and are run uniformly
for all 668 phases, both global physical geometry and Ujjain horizon-
clipped local contacts. Check the oriented unit-plane normal residual

    sin(β) cos(I) − cos(β) sin(λ−Ω) sin(I).

## 2. Lambana and avanati, isolated from bimba

For each body with centre direction (λ,β), observer zenith Z, local
tangent east E and latitude tangent N, each projected jyā is R times
the signed component of Z. Use Someśvara's same per-body proportion:

    l = R R_E (Z·E) / K
    n = R R_E (Z·N) / K.

Both l and n in arcminutes, K the object's own existing true yojana
distance. The apparent shift is opposite observer displacement.
Form the relative correction Moon minus Sun and subtract it from
the geocentric longitude and latitude difference. Re-evaluate at
all contacts; the exact numerical root/minimum is a moving-chord
control, not a literal reimplementation of every sexagesimal
iteration. The projected tangent components are a geometrical
realization of the commentarial proportions.

Three distinct meanings of bimba must not be conflated:

1. Physical radius: original yojana radius, unchanged.
2. Angular apparent radius: source R*r/K arcminutes; the vector
   comparison instead uses asin(r/K_observer).
3. Effective contact extent: angular sum for exterior touch and
   absolute difference for interior touch; the disc-size ordering
   distinguishes total from annular. Not a new physical diameter.

The centre-only control retains exact observer angular radii and
horizon while replacing ray separation by the signed planar chord.
The literal-bimba control changes only the angular radius rendering
to the source geocentric per-body proportion. Each uses the same
mean-state clock and all 334 solar phases. Lunar physical contacts
and local visible results are explicitly unchanged for both.
A named terrestrial observer is not imported into global classification.

## 3. Separate relative motion and latitude error

Use a one-minute symmetric derivative of the unchanged native
Sun–Moon relative longitude and latitude, with separate one-day
relative motion. Compare the same common clock against Swiss
geometric vectors after the native replay seal. The phase residual
and relative-rate error are different measurements; a descriptive
longitude-error/time conversion is not a clock correction.
For paired local visible outer contacts, midpoint residual and duration
residual are kept separate: a common shift cannot change duration.

## 4. Reference-only IV.48-inspired latitude attribution

Use the Moon's instantaneous geometric position and velocity angular-
momentum normal, projected into the same Sun-centred reference
basis as the previous audit. Intersection of the two plane normals
gives the osculating ascending node relative to the Sun; their dot
product gives inclination. The basis includes the tiny solar latitude
via its Sun-aligned axis; this reference node is not the historical
mean node. Reconstruct reference latitude from the exact plane and
verify closure.

Construct 8 finite counterfactual masks on each common-clock latitude:
bit 1 reference relative longitude, bit 2 reference node orientation,
bit 4 reference instantaneous inclination. Average each marginal
increment over all six substitution orders to partition the difference
between the two exact-plane latitudes. Add the separate native
plane-approximation increment to close the total difference.
At all 17 original global discrepancies evaluate moving shadow
geometry for all 8 latitude-only masks, holding the native elongation,
ray lengths, physical sizes and clock fixed. This reveals the
latitude contribution but is not a native forecast. Reference
inclination is never a source constant or a prediction parameter.

All phases are included in six native ṛtus and two ayanas; all
1,920 six-, twelve-, twenty-four-lunation pairs logged in both audits.
Local logs include phase states, minima, contacts and horizon intersections.
The four predecessor artifacts and all native hashes are verified.
No 2027 reference row is used.

## Reproduce

    python swiss_parallax_plane_audit.py --lib /path/to/libswe.so --ephe /path/to/ephemeris --out /tmp/parallax-plane.json
    python swiss_node_factor_audit.py --lib /path/to/libswe.so --ephe /path/to/ephemeris --out /tmp/node-factors.json

Runtime logs stay local. Reviewed results in the repository.

## Reviewed latitude factor outcome

Exact source-plane approximation differs from inherited jyā latitude by
only 0.004077° mean absolute contribution over 668 phases. The
six-order finite attribution gives these mean absolute values:

| Quantity | MAE degrees | MAE on 17 global residuals (degrees) |
| --- | ---: | ---: |
| Entire inherited source latitude error | 0.318446 | — |
| Plane approximation contribution | 0.004077 | — |
| Relative longitude in the latitude argument | 0.005564 | 0.007466 |
| Node orientation | 0.058292 | 0.041234 |
| Reference inclination | 0.377272 | 0.121650 |

Individual absolute contributions need not sum to total MAE, because
signed terms can cancel. The reference plane reconstructs latitude
within 2.55e−13 degrees. The osculating reference inclination ranges
4.983082°–5.300995°, mean 5.144900°; these are not source constants.
At 199 of 668 phases (100 new and 99 full) the reference absolute
latitude exceeds 4.5°; no node-only adjustment can reach these angles
on the native fixed plane, since |sin u|≤1 implies |atan(tan I sin u)|≤I
for I=4.5°. The inherited inverse-jyā expression is likewise bounded
by I because the signed jyā argument cannot exceed J(I). They occur in all six native seasons.

| Latitude-only mask | Correct of 17 |
| --- | ---: |
| Exact native plane (0) | 0 |
| Relative longitude (1) | 3 |
| Node (2) | 4 |
| Longitude + node (3) | 1 |
| Inclination (4) | 8 |
| Longitude + inclination (5) | 8 |
| Node + inclination (6) | 8 |
| All (7) | 8 |

Inclination alone removes the eight global false positives in this
counterfactual, but does not repair any of the nine remaining types.
This is significant negative evidence against a purely pāta-based
repair. It is not a fitted or deployable inclination adjustment, and
does not establish that those classified eclipses could never be
reproduced by a different source-attested procedure.

## Reviewed predictive replay outcome

| Procedure | Global exact classes | Global repaired / regressed | Ujjain exact classes | Ujjain repaired / regressed |
| --- | ---: | ---: | ---: | ---: |
| Previous mean experimental profile | 651/668 | — | 658/668 | — |
| Ecliptic-plane geometry | 649/668 | 0 / 2 | 658/668 | 0 / 0 |
| Orbit-circle projection | 649/668 | 0 / 2 | 658/668 | 0 / 0 |
| Signed lambana/avanati, fixed observer angular bimba | Not applicable | — | 658/668 | 0 / 0 |
| Signed lambana/avanati, own-karṇa bimba | Not applicable | — | 658/668 | 0 / 0 |

Both exact-plane variants downgrade the correct 2003-11-09 and
2003-11-23 total lunar eclipses to partial. Plane closure is
1.064e−16 in unit-normal projection, but geometric closure does not
establish classification improvement. Maximum phase displacement
is zero for the ecliptic plane and 11.519 min for the orbit-circle
projection. The latter has no source warrant for universal adoption.
Both local solar controls retain the same ten local classification
residuals. The angular bimba control is not a new physical size, and
the previous size/parallax incompatibility is not removed.

### Relative motion and phase

| 668 common-clock phases | MAE | Signed bias | Max absolute |
| --- | ---: | ---: | ---: |
| Native-minus-reference phase time (min) | 12.029 | +6.447 | 37.938 |
| Relative longitude gati (deg/day) | 0.399838 | −0.291529 | 1.066590 |
| Latitude gati (deg/day) | 0.130080 | −0.000682 | 0.288880 |
| Latitude (deg) | 0.318446 | −0.000808 | 0.511411 |

The speed difference is independently measured at reference syzygy
times, not a claim of a uniform long-term mean-rate error. The
signed relative speed bias is a clue for duration error, not a
license to alter revolution counts or add a constant speed offset.

### Paired Ujjain visible outer contact MAE (minutes)

| Procedure | Solar first / last / duration | Lunar first / last / duration |
| --- | --- | --- |
| Previous mean | 19.81 / 18.31 / 19.90 | 9.93 / 13.61 / 17.57 |
| Ecliptic plane | 19.83 / 18.26 / 19.93 | 9.88 / 13.51 / 17.36 |
| Orbital plane | 19.61 / 17.95 / 19.96 | 10.04 / 13.24 / 17.51 |
| Signed parallax only | 20.10 / 18.39 / 20.37 | 9.93 / 13.61 / 17.57 |
| Literal bimba with same signed parallax | 20.07 / 18.23 / 20.46 | 9.93 / 13.61 / 17.57 |

10 paired solar and 22 paired lunar reference-visible supported
events throughout. Lunar contacts of the two local solar controls
are identical to the previous mean profile. The separate midpoint
and duration metrics are available in the reviewed JSON.
None of these procedures produces a classification gain without
regressions, nor uniformly improves contact MAE. Do not select a
new profile on previously examined validation labels.

**Disposition:** preserve the prior 651/668 global and 658/668 local
results (17 global and 10 local residuals), frozen baseline and 2027
forecast. Fixed inclination explains a substantial latitude limitation;
remaining solar type and contact-duration errors also require distinct
distance/relative-motion/shadow geometry investigations. No claimed
complete resolution, no per-event fitted correction.
