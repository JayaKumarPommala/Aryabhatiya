# Solar manda — source-only audit

**Disposition:** no new correction installed. ABH_ROOT, Kali epoch, original
revolution counts, solar manda circumference (13½°, q = 3/80), radius and
78° solar mandocca remain unchanged. This is an ablation of the already
published combined historical profile, not a claim that its historical
corrections belong to the root text.

## Source witnesses

* Āryabhaṭīya I.9–10 and Bhāskara I ad loc., Sanskrit
  [GRETIL composite edition](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm)
  (cached lines 919–955): the solar apsidal longitude is 78°; slow motion is
  discussed separately. The supplementary muktaka (941–952) contains
  *aṣṭikṛtādryaṣṭinavājaiḥ* and *viśvān ... bhagaṇān*. Follow K. S.
  Shukla's printed Āryabhaṭīya (1976), Gītikā section, Table 8, reading
  119,167,416,000 years and 13 revolutions. The text explicitly gives
  1,986,123,730 elapsed kalpa years for the commentary checkpoint.
  This is an edition-based reading, not an independent manuscript collation
  or a fresh decoding of all ambiguous number words.
* Āryabhaṭīya III.18–19, [Nīlakaṇṭha commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_dvitIyo_bhAgaH/):
  the distance of the eccentric centre and the manda-circle radius are
  related. Test the literal equal-radius fixed-offset construction separately;
  the commentary also discusses variable circumference, so do not identify
  the entire commentary with the control.
* [Mahābhāskarīya IV.4–6,9–12,19–22, Govindasvāmin](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/):
  direct signed jyā proportion, repeated karṇa scaling, arc-conversion
  differences and interpolation refinement. MB is a later exposition.

## Traditional solar mandocca period

Let Y = 1,986,120,000 + elapsed native solar years, using AB day and solar
revolution counts, with 3600 elapsed years at the 499 CE checkpoint.
The traditional control is 360 × 13 × Y / 119,167,416,000 modulo 360.
The period equals sixty times the kalpa year at that checkpoint, hence
13 × 360 / 60 = 78° exactly. Shukla's account regards the rate as a
traditional construction around the checkpoint, not an independent
determination of actual apsidal motion.

| Checkpoint | Longitude (deg) | Difference from frozen 78° (arcsec) |
|---|---:|---:|
| Kali day zero | 77.999858619 | −0.508971 |
| 3600 elapsed solar years | 78.000000000 | 0 |
| Commentary kalpa year 1,986,123,730 | 78.000005105 | +0.018380 |
| 2026-12-29 12:00 UT | 78.000059997 | +0.215988 |

The root canon supplies no such solar apsidal revolution count; this
supplementary motion is a separate historical sensitivity, never installed.

## Native geometry

Let J be the existing Govindasvāmin interpolated jyā, R = 3438, A the
native solar anomaly, q = 3/80. Signs follow the existing engine.

* Combined: E = −J⁻¹(q J(A)); existing karṇa of the distance-scaled
  epicycle is preserved. Direct signed arc E' = −q J(A)/60 degrees
  is numerically identical because qR = 128.925 is below the first
  tabulated jyā 225 at 3.75°; the inverse is linear there. The
  second-order interpolation has zero correction in that first cell.
* Fixed-offset-circle control: x = R + q J(90°−A), y = q J(A),
  K = sqrt(x²+y²), E = −J⁻¹(R y/K). This is existing geometric
  construction tested as an interpretation, not a new predictive rule.
* Repeated distance scaling: K_next = hypot(qJ(A)K/R,
  R+qJ(90°−A)K/R). On the 2,881 anomaly samples (0.125° spacing)
  convergence takes at most ten steps; tabulated interpolation does not
  conserve the exact circle, so the maximum karṇa difference from the
  closed-form baseline is 0.641327 jyā units. This is diagnostic only.

Maximum fixed-offset change in E = 2.449841′; maximum change in karṇa =
5.384661 jyā units. Direct arc vs inverse agrees within 4.14e−13′.

## Downstream NASA phase and classification checks

148 consecutive native conjunctions/oppositions (2021–26), four profiles,
592 full finite-tangent geometry searches. Reference read only after
native output fingerprint. NASA categories include no-eclipse controls.

| Profile | 2025–26 MAE min (49) | 2021–26 MAE min (148) | Max shift s (148) | Correct classes (148) |
|---|---:|---:|---:|---:|
| Existing combined | 30.543768 | 30.555666 | 0 | 144 |
| Direct arc | 30.543768 | 30.555666 | 0 | 144 |
| Fixed circle | 30.534999 | 30.550662 | 319.457692 | 144 |
| Traditional mandocca | 30.543771 | 30.555667 | 0.017501 | 144 |

All profiles preserve 49/49 recent and 144/148 extended classes; no repairs.
Fixed circle changes individual times but improves aggregate MAE by only
0.30 seconds across the extended set. No control adopted.

## Reference-only attribution

After native prediction is frozen, compare its solar equation E(A_n)
with the instantaneous EMB DE441 two-body proxy E_r(A_r). Define the
reference first-harmonic proxy H = −2e sin(A_r) (radians). The identity
E(A_n)−E_r = [E(A_n)−E(A_r)] + [E(A_r)−H] + [H−E_r]
separates anomalistic orientation, amplitude/native shape and reference
higher order. None of these modern quantities enters a native root.

49 recent same-clock comparisons:

| Term | Mean absolute arcmin |
|---|---:|
| Orientation | 1.324419 |
| Amplitude/native shape | 9.255517 |
| Reference higher order | 0.767517 |
| Total equation residual | 9.280293 |

MAEs are not additive; pointwise closure is within 1.8e−15′.
The source amplitude is 128.925′; reference first harmonic averages
114.548345′ in these samples. The 464 independently scheduled comparison
samples in 29 epoch windows (16 per window) show the reference first
harmonic decreasing from 127.072′ at Kali zero to 119.089′ around 499
and 114.562′ in 2026. The corresponding orientation MAE is 5.974′,
0.886′, 1.387′, while amplitude/native-shape MAE is 1.217′, 6.442′,
8.719′. These are sparse instantaneous osculating proxies, not unique
mean elements or an independently established secular law. They do not
justify changing q or installing a correction.

## Reproduce

Run `python solar_manda_audit.py > validation/solar_manda.json` from the
repository root with the checked-in reference files and source corpus.
The native pass uses no evidence or validation files; source counts are
read from the cached Sanskrit text. The reviewed JSON contains all native
phase rows, summary and reference decomposition; local JSONL diagnostics
remain untracked. The original model and existing historical profile
remain frozen. Four extended classifications and the timing bias remain
unresolved; solar manda amplitude is the main sampled solar residual.
