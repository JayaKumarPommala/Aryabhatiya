# First sphuṭa, first manda-karṇa and the moving reference circle

[Commentaries](../index.html#commentary-firstsphuta) · [Audit](../first_sphuta_audit.py) · [Reviewed results](../validation/first_sphuta.json)

## Source boundaries

This is a controlled investigation of the historical combined profile, with
its previously documented historical mean-state correction retained.
Strict ABH_ROOT remains separate. No new constants, epoch, observer, modern
initialization or fitted data are used. Exact coordinate embeddings and
alternate inverse methods are geometric/numerical verification, not new
Sanskrit predictive formulas.

- Āryabhaṭīya III.18–19 and Bhāskara I, [GRETIL after Shukla (1976)](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm),
  cached lines 5395–5432: *pratimaṇḍalabhūvivaram vyāsārdham*.
  The two circles have equal radii, and the offset of the eccentric
  centre is the radius of the low/high circle. Bhāskara explicitly
  converts the lunar circumference of 31½° into an offset.
- III.21, cached lines 5493–5532: *yāvat aviśeṣaḥ*; the commentary
  explicitly repeats the offset and karṇa until agreement. The inverse
  proportion uses the radius as multiplier and karṇa as divisor of bhujā.
  Corrected koṭi is retained for the geometric quadrant, especially when
  its sign changes near the old mean quadrant. The text's quadrant
  restoration is not asserted to transmit the numerical complementary
  inversion; the latter is a well-conditioned control using the other
  leg of the very same triangle.
- I.8 and IV.3 with Bhāskara I, cached lines 6085–6114:
  *sphuṭacandramasaḥ pātaḥ viśodhyate*. The lunar circle intersects
  apamaṇḍala at the moving nodes, with latitude 4½° at a quarter revolution
  from the node. The node is subtracted from the corrected Moon.
- Parameśvara, [Bhaṭadīpikā III.18–21 (Udaya Narayana Singh, 1906)](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.3):
  reinforces the distinction between the mean planet in kakṣyā and the
  apparent planet in pratimaṇḍala, and describes a single manda correction
  for each luminary. The geometry description alone does not override
  Bhāskara's iterative prescription.
- [Bhaṭadīpikā I, gloss of AB I.8](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.1)
  identifies the 4½° as maximum latitude from the ecliptic. The edition's
  own section numbers are not identical to the Shukla verse numbers.
  [Bhaṭadīpikā IV.3](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.4):
  *sphuṭacandro yadāpamaṇḍalasthapātasamo bhavati*; when corrected Moon
  equals the node it lies on the ecliptic. This argues against a universal
  substitution of mean longitude for this nodal argument. It does not
  identify all the later conditional latitude conventions as erroneous.

The cited witnesses are printed electronic editions, not new manuscript
collation. The GRETIL composite's full 7,296-line digest is checked and the
specific source ranges are independently hashed. Parameśvara is read from
the named 1906 edition reproduced electronically. English explanations
here are study readings, not an attributed translation.

## 1. First corrected triangle and precise inversion

Let q be the transmitted manda circumference divided by 360, J the
project's already-implemented Govindasvāmin interpolant on the original
25 jyā knots, and a the mean longitude minus mandocca. Then

    B = J(a), C = J(90°−a)
    K_next = sqrt(B² + (C + q K)²)

The previous combined direct construction already uses the exact
positive algebraic root

    K = (q C + sqrt(C²+(1−q²)B²))/(1−q²).

The direct manda equation is -J⁻¹(q B). The III.21 inversion instead uses
J⁻¹(R B/K), restoring the quadrant from signed corrected koṭi X=C+qK.
For numerical conditioning also invert R X/K when the koṭi is the
smaller absolute leg. A separate exact atan2 angle of the same *tabulated*
triangle checks angle inversion only. In exact circular trigonometry
these express the same direction; with a piecewise rounded historical
jyā table they can differ. All 25 table knots, R and q remain frozen.

The literal III.18–19 fixed centre control uses X=C+qR, not C+qK; the
resulting K and longitude come from the same triangle. This is not
Bhāskara's iterative procedure, nor is it licensed as a case-specific
alternative. The Sun-only and earlier raw-profile tests are not
substituted for this lunar+solar joint replay.

Full 0.125° spacing over both anomaly circles (2,881 samples per body).
The repeated form closes against the algebraic root in at most 10 solar
and 13 lunar iterations; max absolute differences 3.638e−12 and
8.186e−12 jyā units respectively.

| Quantity | Sun | Moon |
| --- | ---: | ---: |
| Max literal bhujā inverse vs direct, arcmin | 5.686560 | 5.756502 |
| Max complementary inverse vs direct, arcmin | 0.799755 | 1.151069 |
| Max exact triangle angle vs direct, arcmin | 0.891107 | 1.034114 |
| Max fixed centre vs direct, arcmin | 2.699257 | 13.918263 |
| Max fixed centre vs iterated K, jyā units | 5.023052 | 28.846233 |

Near the corrected quadrature the inverse bhujā is ill-conditioned.
The complementary inversion limits the geometry error without introducing
a changed astronomical numeral. No longitude offset is installed.

## 2. Reference-circle ambiguity and exact constrained bound

The two ideal geometrical coordinate interpretations must not be mixed:

- If L is already **ecliptic** longitude, the latitude of the inclined
  great circle at that longitude is beta = atan(tan i sin(L−P)).
- If L is **orbital** longitude along the inclined circle, rotate
  (cos u, cos i sin u, sin i sin u) with u=L−P about the nodal
  diameter and recover both ecliptic longitude and latitude from that
  one vector. This uses the original i=4½°.

Both are tested as geometric controls, not as additional transmitted
formulas. Historical variants retain Acyuta or omit that later
longitude reduction according to the predeclared frame. The exact
plane-control variants use the second common-origin translation from
the preceding joint audit: the transverse height is preserved exactly.

In the ideal comparison of equal angular arguments, write
s=sin u, a=sin² i. The difference

    f(s) = atan(tan i s) - asin(sin i s)

is zero at s=0 and 1. Setting the derivative to zero gives
a w²+3(1−a)w−(1−a)=0 for w=s². There is one positive root in [0,1]:
w=2(1−a)/(3(1−a)+sqrt(9(1−a)²+4a(1−a))).
The maximal angular difference is 0.3208545235 arcmin at argument
35.2504663372°. At fixed first karṇa with the exact ideal-circle maximum
MR/(1−QM), the height difference is bounded by 3.516205734 yojana.
This is **not** a bound on a moving phase, a rounded tabulated jyā
state or changes of first karṇa. It explains why a coordinate-label
change alone is small, without ruling on the other source branches.

## 3. Native and external phase comparison

All 148 native phases (74 solar, 74 lunar; 49 recent 2025–26) were
re-solved under each of twelve predeclared constructions. Occurrence,
class, phase root, shadow minimum, contacts and threshold distances were
computed without access to the reference labels. The complete native
ledger was hashed before opening NASA reference data. The baseline is
the previously reviewed **historical combined** construction, not strict
ABH_ROOT. NASA comparison is downstream only.

| Profile | Total /148 | Solar /74 | Lunar /74 | Recent /49 | Repairs | Regressions | Recent phase MAE (min) | Matched lunar contact MAE (min) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `full` | 144 | 74 | 70 | 49 | 0 | 0 | 30.544 | 25.395 |
| `triangle_bhuja` | 144 | 74 | 70 | 49 | 0 | 0 | 30.380 | 21.005 |
| `triangle_stable` | 144 | 74 | 70 | 49 | 0 | 0 | 30.767 | 26.150 |
| `triangle_angle_control` | 144 | 74 | 70 | 49 | 0 | 0 | 30.636 | 26.110 |
| `fixed_lunar` | 143 | 73 | 70 | 48 | 0 | 1 | 33.078 | 35.309 |
| `fixed_both` | 143 | 73 | 70 | 48 | 0 | 1 | 32.944 | 39.858 |
| `source_ecliptic` | 144 | 74 | 70 | 49 | 0 | 0 | 31.448 | 26.024 |
| `plane_ecliptic` | 143 | 73 | 70 | 48 | 0 | 1 | 31.217 | 25.271 |
| `plane_orbit` | 143 | 73 | 70 | 48 | 0 | 1 | 30.570 | 25.383 |
| `triangle_plane_ecliptic` | 143 | 73 | 70 | 48 | 0 | 1 | 31.448 | 26.021 |
| `triangle_plane_orbit` | 143 | 73 | 70 | 48 | 0 | 1 | 30.794 | 26.138 |
| `fixed_plane_orbit` | 144 | 74 | 70 | 49 | 0 | 0 | 32.945 | 39.844 |
The literal bhujā inversion has the lowest recent timing/contact MAE
in this sweep, but no classification improvement: all four residuals
persist. The 22 matched contacts are retained across all variants; they
are not a complete contact census. The three recent lunar duration MAEs
(penumbral, umbral outer, umbral inner) are respectively 5.349, 7.705,
3.973 min for the baseline and 5.085, 7.512, 3.682 min for literal
bhujā inversion. Duration errors do not establish a unique textual
interpretation. Fixed lunar centre and four exact-plane profiles
downgrade the 2026-02-17 annular solar eclipse to partial; fixed centres
for both luminaries produce a new false partial eclipse on 2025-02-28.
All observed improvements remain diagnostic only.

## 4. Four surviving classification discrepancies

Signed threshold clearances below are in yojana at each profile's
own re-solved minimum. Negative means overlap with the relevant boundary.
A correct classification in each of these cases requires clearance
nonnegative at that boundary. Best means largest signed clearance among
these twelve globally tested profiles, **not** a per-case prediction
choice.

| Date (UT) | Reference | Baseline | Boundary | Baseline gap | Best gap | Best profile |
|---|---|---|---|---:|---:|---|
| 2023-04-06 | none | penumbral | penumbra | -4.939 | -2.268 | `fixed_plane_orbit` |
| 2023-05-05 | penumbral | partial | outer | -20.616 | -19.281 | `plane_orbit` |
| 2023-09-29 | none | penumbral | penumbra | -6.237 | -3.463 | `plane_orbit` |
| 2024-10-17 | none | penumbral | penumbra | -57.493 | -55.313 | `plane_orbit` |
The 2024 October phase remains the dominant unresolved shadow-clearance
error, even after jointly recomputing Sun, Moon, first manda-karṇa,
node argument, reference plane and location-free finite geometry.
Neither the iterative karṇa rule, nor the fixed-centre construction,
nor either ideal reference-plane interpretation explains all four.
No constants, epoch, initial positions, or existing prediction profile
have been changed; no contextual per-eclipse switching is introduced.

## 5. Next discriminating test

The surviving negative clearances require investigation of the actual
historical time-dependent lunar latitude argument and/or the
distance-to-shadow conversion at first and second correction states.
Re-examine the original IV.38–42 contact/distance construction and
parallel commentarial readings for a globally applicable rule that
preserves the correct solar and no-eclipse controls, before considering
any production change. Do not infer a node offset from NASA or replace
historic revolution numbers. A source rule must be independently specified
before validation. The four cases remain open.

The logger records iteration convergence, quadrants, each phase and
boundary state, ideal-circle residuals, a native prediction fingerprint
and post-freeze reference comparisons. See the JSON for all twelve
profiles, geometric states, timings, contact counts and residuals.
