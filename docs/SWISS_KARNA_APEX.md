# Sphuṭa-yojana-karṇa, angular radius and shadow apex

[Commentaries](../index.html#commentary-karnaapex) · [Reproduce](../swiss_karna_apex_audit.py) · [Reviewed results](../validation/swiss_karna_apex.json)

Separate diagnostic of the historical mean-element experimental profile
from [Swiss/Ujjain](SWISS_UJJAIN_AUDIT.md), not strict Āryabhaṭīya.
Native constants, prior baselines and 2027 forecasts remain immutable.
Ujjain is the same 23.18239° N, 75.77643° E city centre, spherical zero-height
geometric horizon. Prior drift training stopped in 1900; replay of the
already examined 2000–2026 validation set is diagnostic, not a fresh
independent holdout.

## Source witnesses

* [I.6](../index.html#c1.6): **चन्द्रमसः लिप्ता दशयोजनानि**.
  Ten yojanas per lunar orbital minute; circumferences from common
  travel divided by revolution count. See [Kakṣā and karṇa](KAKSA_KARNA.md).
* [I.7](../index.html#c1.7): **मध्यमयोजनकर्णेन मध्यमः, स्फुटेन स्फुटः**.
  Mean and true angular diameter respectively use mean and true body
  distance. Frozen Earth, Sun, Moon diameters: 1050, 4410, 315 yojanas.
* [III.18–21](../index.html#c3.21): **यावद् अविशेषः**; repeat manda-karṇa.
  Bhāskara's inverse proportion uses radius times bhujā divided by
  settled karṇa. Corrected koṭi determines quadrant. See [FIRST_SPHUTA](FIRST_SPHUTA.md).
* [I.8](../index.html#c1.8), [IV.3](../index.html#c4.3):
  **स्फुटचन्द्रमसः पातः विशोध्यते**; subtract the node from true Moon.
* [IV.33–34](../index.html#c4.34) distinguish horizon sightline
  correction from physical shadow contacts. [IV.39–42](../index.html#c4.39)
  specify Earth-shadow similar triangles and separate moving contacts.
  The inconsistent printed worked example remains a textual issue, not a
  new constant. Solar apex below verifies the geometric research extension,
  not a newly transmitted formula.
* [IV.48](../index.html#c4.48) observational establishment of positions
  is separate from forward prediction; this does not authorize a modern
  atmosphere factor.

Witness: [Bhāskara I and Someśvara, GRETIL after Shukla (1976)](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm).
Parameśvara III.18–21 and IV.3 readings linked in FIRST_SPHUTA.
Source ranges verified from the existing reader, not a new manuscript collation.

## Triangle replay

Let a be mean longitude minus mandocca; B=J(a), C=J(90°−a), q existing
interpolated circumference / 360, K the iterated karṇa. X=C+qK and
K²=B²+X². Adopted direct longitude correction is −J⁻¹(qB). Compare
literal Bhāskara inverse J⁻¹(RB/K) with corrected koṭi quadrant, and
complementary inverse using the smaller absolute leg to avoid ill-conditioning
near quadrature. The latter is a numerical control, not a new source rule.
Both use unchanged native piecewise-linear jyā knots and distances, re-root
conjunction/opposition, derive lunar latitude with true longitude and find
moving global and local contacts over the same one-day phase window.
All 668 phase identifiers replayed; predictions sealed before reference
comparison.

## Independent angular-radius/parallax identity

For spherical body radius r, Earth radius e, centre distance d, angular
semidiameter ρ and horizontal parallax π:

    sin ρ = r/d
    sin π = e/d
    sin ρ / sin π = r/e.

Source ratios Sun/Earth=4.2 and Moon/Earth=0.3 are independent of yojana
length. Pinned Swiss reference radii (6378.14,696000,1738.15) km yield
about 109.12 and 0.27252. Inverse distance from angular radius is
d_ρ=r/sin ρ; from horizontal parallax d_π=e/sin π. Their ratio is
(r/e)_source/(r/e)_reference, 0.03849 (Sun) and 1.10085 (Moon).
Thus no distance-only adjustment matches both geometric quantities.
This is not a proof that matching eclipse classes is impossible, nor
does the small absolute solar parallax alone dominate timing error.
No radius fit or observational update installed.

Conservative karṇa bounds: with q_max the maximum frozen fraction
and N the uncorrected jyā legs' norm, N_min/(1+q_max) ≤ K ≤
N_max/(1−q_max). On each linear jyā segment the squared norm is quadratic;
check endpoints and orthogonal projection for lower bound. Convert
using each source mean orbit. Compare the two independent required
distances to those bounds, which are conservative rather than exact extrema.

## Solar apex and axial feasibility

At collinear alignment L=R_M(S−M)/(R_S−R_M). An umbra can reach the near
surface only if L≥M−R_E, equivalently

    M ≤ (R_M S+(R_S−R_M) R_E)/R_S.

Positive excess at reference time excludes perfect axial totality at that
instant, not necessarily nearby instants. Sample 289 points at five-minute
spacing over one day around native conjunction. Record minimum axial
excess and upper bound on apparent lunar/solar disc ratio:
(R_M/(M−R_E))/(R_S/(S+R_E)). This deliberately generous bound can exceed
one even when no common observer attains both extreme distances.
Full moving solar cone extrema are separately evaluated.

## Reproduction

    python swiss_karna_apex_audit.py --lib /path/to/libswe.so --ephe /path/to/ephemeris --out /tmp/swiss_karna_apex.json

Pinned Swiss 2.10.04 and ephemeris hashes checked. Logs include source
ranges, both phase states, settled triangle, minima, moving ingress/egress,
Ujjain horizon overlaps, six ṛtu, both ayana, true/mean Sun, declination
and ingress distances; all 6/12/24-lunation recurrence pairs. Prior three
artifacts and native file hashes checked again. 365 daily and 25 phase
2027 forecasts unchanged. Runtime logs remain local.

## Reviewed outcome

| Profile | Global exact class | Recovered / regressed | Ujjain exact class | Recovered / regressed |
| --- | ---: | ---: | ---: | ---: |
| Prior mean candidate | 651/668 | — | 658/668 | — |
| Literal bhujā | 651/668 | 1 / 1 | 657/668 | 1 / 2 |
| Complementary inverse | 651/668 | 0 / 0 | 658/668 | 0 / 0 |

Maximum triangle closure residual 7.0941e−11 jyā units. Despite that
closure, the literal inverse is poorly conditioned near quadrature:
maximum absolute phase shift 113.884 min, versus 6.522 min with
complementary inversion. The literal 2015-04-04 global partial→total
change is accompanied by a −108.644-minute phase shift and loss of
Ujjain visibility. It also downgrades the correct 2003-11-09 lunar
total to partial and misses the locally visible 2005-10-17 lunar
eclipse. It eliminates the local extra of 2016-09-01. Therefore neither
candidate is promoted; accuracy is not improved by exchanging errors.

Both candidates retain the five previous total/hybrid→annular solar
mismatches. Across the one-day axial samples, 2005-04-08 and 2013-11-03
retain positive minimum excesses (61.294 and 62.636 yojana); three
others cross zero (2002-12-04, 2020-12-14, 2023-04-20). The evolving
alignment and the apex must be assessed jointly; an instantaneous
obstruction cannot be extrapolated to every nearby time.

The source-conservative distance bounds are Sun 442748.957–477564.024
and Moon 31595.342–37679.587 yojana. Of 17 disputed phases the
reference-parallax-required Sun distance is outside the bound in 17,
the Moon in 13; angular radius–required distance lies inside for 15
Sun and all 17 Moon cases. Each case has mutually incompatible
angular/parallax inverse distances under frozen physical ratios.
This establishes a limitation independent of phase, ayana or epoch,
not a prescription to fit a new radius or a claim that all classification
errors are inevitable.

Local visible contact MAEs (first, last, duration; minutes), prior mean
versus complementary: solar 19.81, 18.31, 19.90 versus 20.16, 18.39,
20.33 (10 paired); lunar 9.93, 13.61, 17.57 versus 10.53, 13.76,
17.50 (22 paired). Literal lunar contacts are only 20 paired owing to
two missed local events, so their MAE is not directly comparable.

All 1,920 recurrence pairs were preserved. No seasonal tuning.
**Decision: no engine correction adopted; the prior mean result is still
651/668 global and 658/668 Ujjain, with 17 and 10 residuals respectively.**
