# Coupled pāta, mandocca, phase clock and shadow clearance

[Commentaries](../index.html#commentary-pipeline) · [Reproduce](../lunar_coupling_audit.py) · [Reviewed ledger](../validation/lunar_coupling.json)

## Disposition and witnesses

The frozen historical combined baseline remains **144/148** syzygy
classifications, **70/74** lunar and **49/49** for 2025–26 (including
non-eclipse controls). Strict ABH_ROOT and its constants, orbit counts,
epoch and code are unchanged; the combined profile is a separately
labelled historical extrapolation, not an original-Āryabhaṭa-only
forecast. No additional correction, observation, parameter adjustment,
observer or predictive equation is introduced. NASA is a reference
after the native ledger is hashed. This is an electronic edition review,
not a new physical manuscript collation.

- [Āryabhaṭīya IV.3 with Bhāskara I](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm):
  *sphuṭacandramasaḥ pātaḥ viśodhyate* — subtract the node from the
  corrected Moon. The same witness (IV.39–42) uses the changing true
  distances to determine the Earth-shadow diameter and contacts.
- [Mahābhāskarīya IV.1 commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/):
  चन्द्रतच्चुङ्गपाताः — the three quantities for the already-transmitted
  historical corrections. The online edition has transcription defects;
  the source reading is checked against the prior [historical audit](REVERSE_SAMSKARA.md).
- [Parameśvara, Siddhāntadīpikā excursus after MB V.77, 5 and 93](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/13/):
  राहोर्द्वादशांशहीनास्तुङ्गस्य केवलः — retain eleven twelfths of
  Haridatta's nodal correction and the whole apsidal correction;
  कालान्तरे तु संस्कारश्चिन्त्यताम् — reconsider corrections as time passes.
  The wording does not authorize a new time-independent shift.
- [Tantrasaṅgraha VIII.6–7, with commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/08/):
  द्वितीयस्फुटं विना — use the first longitude for the nodal argument,
  and transfer latitude by first/second distance. This later historical
  geometry is already in the opt-in combined profile, not a root rule.

## 1. Exact phase identity

Let L1 be the first true lunar longitude, S the true Sun, P the
corrected pāta, and u=L1−P the nodal argument. In the already-tested
second-longitude construction the longitudinal correction vanishes
at opposition. Thus at the native lunar phase

    u = S + 180° − P (mod 360°).

The mean Moon and mandocca affect the phase time through manda; neither
appears as a direct additional term in this identity. Compare any
historical correction mask to the zero mask at **their respective**
solved phases t_m, t_0. Keep the frozen angle convention:

    Δu = [S(t_m)−P_root(t_m) − S(t_0)+P_root(t_0)]
         − [P_m(t_m)−P_root(t_m)].

The bracket is rephasing; the last term is the direct nodal correction.
This is an algebraic identity modulo 360°, not a changed rule.

All eight masks, including none and the complete historical correction,
are evaluated on **all 74 independent lunar phase indices** (592 states).
The masks are negative controls, not proposed alternative sources.
All previously published mask phase roots, edge gaps and classes
reproduce within 1e−7 yojana; closure of the angular identity is
1.4211e−13°. The full historical correction shifts the native phases
by at most 393.503 minutes relative to no corrections, producing at
most **0.293567°** of rephased nodal-argument displacement, whereas
the direct node contribution is **9.297483–9.334722°**.

## 2. First height versus second distance and taper

For the existing later latitude transfer β2=β1 K1/K2 and literal
angular diameter in IV.39–42, at opposition the linear chord margin
in yojanas can be written

    G_chord = K2 |β2|_arcmin/R − (D_shadow+D_moon)/2
            = K1 |β1|_arcmin/R − (D_shadow+D_moon)/2.

So the second karṇa cancels out of the first term but not the shadow
taper; this is a linear chord identity, not the exact finite-cone
separation. All 592 cases close within 9.095e−13 yojana.

At each moving minimum the existing exact signed-cone geometry
separates as

    gap = h sqrt(1−q²) ± q x − R_E − R_M

for an outer edge (− for penumbra, + for umbra); the inner edge uses
+R_M. Here x is axial distance, h perpendicular height, and q the
appropriate fixed-radius ratio to true solar distance. All gap terms
are evaluated from the same moving state at that edge's own minimum.
The negative values below indicate overlap. Averaging each historical
term's marginal contribution over all six possible orderings of the
three terms gives an exact attribution of the full-minus-empty change.
This diagnostic allocation shares nonlinear interactions; it is not a
claim of observationally unique causation or a predictive formula.
Attributions of radial and axial parts sum to the attributed gap;
maximum sum closure is 5.684e−14 yojana.

| Date / relevant edge | Mean Moon contribution | Mandocca contribution | Pāta contribution | Total change | Final gap |
|---|---:|---:|---:|---:|---:|
| 2023-04-06 penumbra | −8.254 | −15.465 | −417.120 | −440.839 | −4.939 |
| 2023-05-05 LE09702 umbra | +8.096 | −9.695 | +435.443 | +433.845 | −20.616 |
| 2023-09-29 penumbra | −7.052 | +8.439 | −369.175 | −367.789 | −6.237 |
| 2024-10-17 penumbra | +7.543 | −3.045 | +389.943 | +394.441 | −57.493 |

Pāta dominates by hundreds of yojanas, with opposite signs on the two
pairs; the apsidal and mean-Moon contributions oppose each other in
LE09702. Its entire change in radial contribution is +437.601
yojanas and axial contribution −3.756 yojanas. At the frozen umbral
minimum: +539.569302 radial +122.314439 axial −682.5 fixed radii =
−20.616259 yojana. This independently reproduces the previous overlap.
Aperture, height, and node are coupled; no term is arbitrarily omitted.

## 3. Can the remaining phase bias explain the boundary errors?

Only after hashing the ledger, compare the native local solar-minus-node
rate (symmetric 0.01-day check) with the NASA phase-time residual and
the earlier [fixed-state latitude inverse](LUNAR_BOUNDARIES.md).
The latter supplies the smallest signed node displacement to reach
tangency at the native minimum. Its absolute magnitude divided by
the native local rate is a **clock-equivalent scale**, not a solved
clock or corrected event time. The prior inverse holds other
quantities fixed; shifting a real clock also breaks opposition and
changes the geometry, so the numerical scale is not an impossibility
proof. No reference instant is injected into any forward evaluation.

| Date | NASA/frozen | Phase bias min | Required node shift ° | Equivalent clock scale min | Magnitude ratio |
|---|---|---:|---:|---:|---:|
| 2023-04-06 | none/penumbral | +43.309 | +0.106562 | −147.911 | 3.42 |
| 2023-05-05 LE09702 | penumbral/partial | +34.518 | −0.453868 | +641.058 | 18.57 |
| 2023-09-29 | none/penumbral | +39.768 | +0.152683 | −212.281 | 5.34 |
| 2024-10-17 | none/penumbral | +36.950 | −1.425097 | +1958.966 | 53.02 |

The measured phase lag has the right *local direction* for the April
and September controls if removed, but not enough magnitude. For May
and October the equivalent first-order displacement is in the
opposite time direction. The timing-error scale alone is therefore
not a supported explanation. For LE09702 NASA explicitly reports no
umbral eclipse (umbral magnitude −0.0457; see [NASA catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html));
the frozen predictor still has a finite umbral overlap.
The three others are false penumbral events in the extended taxonomy,
not resolved by the absence of an explicit penumbral classification
in the root text.

## 4. Reproduction and standing diagnostic rule

    python lunar_coupling_audit.py > validation/lunar_coupling.json
    python -m unittest discover -s tests -p test_lunar_coupling.py -v

The investigation logs every mask's source terms, mean/true state,
first/second distance, latitude, edge decomposition, all minima,
phase/node closure and exact term attribution. It hashes native rows
before reference access, logs comparisons separately, verifies prior
per-mask outputs and frozen-file digests, then records completion.
The reviewed ledger contains every case and 592 states. Raw JSONL is
local and remains excluded from version control.

**Next unresolved point:** the original source-state accuracy of pāta
and lunar distance, not an independently tunable clock error. The
transmitted later saṃskāra was intended for a historical period, not
guaranteed for modern dates. No source-authorized new correction has
been found in this run; no accuracy increase is claimed.
