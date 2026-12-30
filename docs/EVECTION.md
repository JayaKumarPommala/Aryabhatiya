# Dvitīya-sphuṭa — second lunar correction and eclipse geometry

## Source witnesses and the historical distinction

The following are printed-edition electronic transcriptions and OCR, not a fresh manuscript collation.

* [Tantrasaṅgraha VIII.1–7](https://ganita.souravkulkarni.com/tantrasangraha/content/chapter_08.html), the beginning of śṛṅgonnati.
* Śaṅkara Vāriyar's [Laghuvivṛti on VIII.1–7](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/08/), lines 3882–3940, 4080–4081, 4137–4149. Compare [TSS188 scan/OCR](https://archive.org/details/tantrasangrahagargayanilakanthasomastuvanlaghuvruttisankarwariersuranandkunjanpi_688_g), pp.142–144, OCR lines 6687–6754.
* [TS IV.12–18 and Yuktidīpikā 25–40, 159–163](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/07/), lines 300–363, 658–664, 2715–2763. The missing p.101 in the TSS188 scan is supplemented by the online 1977 Sanskrit edition. The Yuktidīpikā explicitly notes that the transverse component vanishes at parva. The Laghuvivṛti distinguishes the first zodiacal Moon (tithi, nakṣatra and yoga) from the second apparent Moon used for sight, eclipse and lunar horns.
* [Ramasubramanian and Sriram, appendix F.7](https://iks.iitgn.ac.in/wp-content/uploads/2016/02/The-Traditional-Indian-Planetary-Model-and-its-Revision-by-Nilakantha-Somayaji-K-Ramasubramanian-MD-Srinivas-MS-Sriram-2011.pdf), pp.525–526, independent contextual support for the two distances. Their edition's constants are not adopted.

Key wording (short extracts): चन्द्रोच्चविरहितस्फुटार्ककोटिज्यार्धेन; अयनैक्ये धनं कुर्यात्; प्रथमस्फुटसिद्ध; द्वितीयस्फुटं विना. The two commentaries support the signed interpretation and the use of the FIRST longitude for the nodal argument (not an apparent longitude double correction).

## Reconstructed rule

Inputs are the frozen native first true Sun S, Moon M, lunar apsis A₀, node P and first distances S₁, K₁. Let D=M−S and U=S−A₀. Use the original jyā table J, radius R, and angular units throughout:

    A = J(90°−U)/2               [numeric jyā in yojanas as source specifies]
    B = A J(D)/R                 [signed transverse component]
    C = A J(90°−D)/R             [signed radial component]
    K₂ = hypot(K₁+C, B)
    δλ = −R B/(60 K₂)            [degrees, literal arcminute conversion]
    M₂ = M + δλ

In the bright fortnight, if S−A₀ lies in the six signs beginning in Karka (cos U negative), the angular correction is positive; in the half-circle starting Makara it is negative. Dark fortnight reverses the sign. The signed product implements these cases without further sign switching. The radial component is positive when both half-circles match, negative otherwise. The factor ½ is the transmitted operation, not an adjustable parameter. VIII.4's angular motion shortcut 10R n_M/K₂ is recorded as a diagnostic alongside the ratio-scaled previous gati; neither changes the time integrator.

At conjunction or opposition, B=0. IV.12–14 gives exactly the same lunar radial term as J(90°−(M−A₀))/2, and the solar increment is the same at conjunction and its opposite at opposition. Use that phase-derived solar increment in the local contact window; the source specifies it at parva, so hold it fixed during the window rather than inventing a general off-phase solar law. The lunar distance uses the continuous VIII rule. Preserve the frozen first distances (whose mean is not replaced by the later text's 10R). Retain native physical diameters; shadow length and apparent diameters are recomputed by the existing similar-triangle geometry.

For VIII.6–7 take β₁ from FIRST Moon−Pāta, then β₂=β₁ K₁/K₂. The literal linear jyā relation is iJ(M−P)/R; the inherited Arya inverse-jyā relation is J⁻¹(J(i)J(M−P)/R). Both are examined. Neither is selected based on matching NASA. The latter is a baseline-preserving transfer of the later proportional rule, not the exact literal TS latitude expression.

## Why the phase cannot move

For either jyā realization, the angular term contains J(D), zero at 0° and 180°. More strongly, |J(D)| ≤ L|ε|, where ε is the wrapped gap from either parva, and L bounds the forward jyā slope in units/degree. The manda triangle implies K₁ ≥ MR J(45°)/(R(1+q_M)), because at least one quadrant component has magnitude ≥ J(45°). As |C|≤R/2, K₂ ≥20,633.324 yojanas using the conservative frozen lower bound. Therefore

    |δλ| ≤ L R/(120 K₂_min) |ε| ≤ 0.083318 |ε|.

Consequently ε+δλ cannot be zero except when ε=0; it retains the sign on the local branch, and cannot wrap to another zero. This proves the invariant without NASA or numerical fitting, not merely for the 148 tested phases. The root search differs by at most 40.24 microseconds due to representable day/bracket precision; the IV/VIII radial closure is within 4.26e−8 yojana. The table samples show a 2.834252° maximum off-parva correction (samples, not a global maximum) and 5.437116% maximum radial distance change at the tested phases.

## Native before reference

Eight fixed profiles: baseline; longitude only; Moon distance; both distances; both distances and inverse-latitude scaling; full separate-source transfer; full with literal latitude; full with exact jyā geometric control. Dynamic cone contact searches use the original ±0.35-day window; global solar cones are an existing observer-free extension, not local TS solar parallax. All 74 lunar phases are also checked with planar angular chords and spherical separation in four profiles (592 angular control searches); no classification disagreement with their respective cones. Native predictions are hashed before any NASA catalogue or contact duration file is opened.

| Period | Count | Baseline | Full (inherited latitude) | Literal latitude |
|---|---:|---:|---:|---:|
| 2021–22 | 49 | 40 | 41 | 41 |
| 2023–24 | 50 | 41 | 41 | 41 |
| 2025–26 | 49 | 39 | 40 | 39 |
| All | 148 | 120 | 122 | 121 |

Matches include non-eclipses. All 148 parva roots remain early with MAE 219.027734 min. No constants, epoch, observational initialization, observer coordinates or canonical predictor edits.

### The two transitions

SE09556 (2021-12-04): baseline both umbra and antumbra intersections, NASA total; second Moon distance changes 31,703.433→30,052.891 yojanas, apparent Moon diameter 34.1594→36.0355 arcmin. All distance-corrected profiles give total. The result is robust across these profiles, but is not an independent reproduction of the entire solar path or contact timing.

LE09708 (2026-03-03): baseline partial; Moon distance changes 33,815.481→33,571.448 yojanas, Moon diameter 32.0259→32.2587 arcmin, shadow diameter 81.1317→81.9215 arcmin in full transfer. The full transfer crosses the inner boundary by −0.080398 yojana, and the literal TS latitude misses by +0.098020 yojana. Planar and spherical angular control also disagree between those two profiles (but agree with each profile's cone). No robust closure: [NASA catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html) reports totality 58.3 min; full transfer gives 2.441901 min (−55.858099 min), literal gives no totality. The umbral duration remains short by 10.874 min. The true phase still leads by 210.150 min. The earlier count of ten outstanding cases must therefore remain ten if full source-robust physical validation is required; conditional classification count is nine.

| Case | NASA | Baseline | Full | Literal | Full inner/central minimum (yojana) |
|---|---|---|---|---|---:|
| LE09706 | total | none | none | none | +414.098958 |
| SE09563 | partial | total | total | total | -394.800652 |
| LE09707 | total | none | none | none | +322.004782 |
| SE09564 | partial | annular | annular | annular | +2894.928490 |
| SE09565 | annular | none | none | none | +486.523063 |
| LE09708 | total | partial | total | partial | -0.080398 |
| Extra 2026-03-19 | none | partial | partial | partial | +961.465396 |
| SE09566 | total | none | none | none | +375.767400 |
| LE09709 | partial | total | total | total | -20.806063 |
| Extra 2026-09-11 | none | total | total | total | -47.564379 |

No attempt was made to force classification or fit a correction. The source delivers a physically distinct radial mechanism, not a secular phase correction. Recommend retaining this as a separate diagnostic profile. Reproduce via `python evection_audit.py > validation/evection.json` and `make test`; raw JSONL logs remain local.
