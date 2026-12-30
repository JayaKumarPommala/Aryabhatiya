# Grahaṇanirṇaya — parvānta versus eclipse midpoint

## Witnesses and scope

- Nīlakaṇṭha's [Golapāda IV.44 commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_golapAdaH_saTIkaH/), TSS 185 (1957), p. 102, transcription lines 683–685. He explicitly distinguishes common longitude from the moment of nearest approach and quotes his own Grahaṇanirṇaya. Key phrases: परमक्षेपकोटिघ्नः, स्वेष्टविक्षेपकोट्याप्तः, and पर्वान्ते युक्पदे क्षेपे शोधयेत् विषमे पदे.
- Śaṅkara Vāriyar's [Laghuvivṛti on Tantrasaṅgraha IV.27](https://archive.org/details/tantrasangrahagargayanilakanthasomastuvanlaghuvruttisankarwariersuranandkunjanpi_688_g), TSS 188 (1958), pp. 106–107, [OCR transcript](https://archive.org/stream/tantrasangrahagargayanilakanthasomastuvanlaghuvruttisankarwariersuranandkunjanpi_688_g/Tantra%20Sangraha%20Gargaya%20Nilakantha%20Somastuvan%20Laghu%20Vrutti%20Sankar%20Warier%20Suranand%20Kunjan%20Pillai%20Travancore%20188%20%28Miss%2063%2C101%2C139%29_djvu.txt), lines 5055–5099, independently repeats the calculation and cites the same work. The prose and quoted verse support the division, root, arc and quadrant order. The OCR is noisy; the page image could not be retrieved through the search interface. No complete independent Grahaṇanirṇaya manuscript or new manuscript collation was verified.
- [Tantrasaṅgraha IV.23–27](https://ganita.souravkulkarni.com/tantrasangraha/content/chapter_04.html): separately refine half-durations to first and last contact; the midpoint is the time of greatest grasp (मध्ये स्यात् परमग्रहः). This is a distinct computational route. Its real moving contact roots are tested rather than assuming equal half-durations. This edition is machine OCR; corroborated by the Laghuvivṛti OCR.
- K. V. Sarma (ed.), Jyotirmīmāṃsā, introduction (1977), records these references to the work; absence of a separate manuscript in that edition is not proof that none survives.

## Literal calculation

At the existing native phase t, let u=(Sun−pāta) mod 360°, p=floor(u/90°)+1, b=min(u mod 180°,180°−u mod 180°), i the frozen lunar maximum latitude, and β the native signed lunar latitude. For opposition, the shadow axis differs by 180° without changing b or quadrant parity. Read the iṣṭavikṣepa as the already-calculated latitude at the uncorrected parva; this is a stated interpretation, not an established manuscript variant. All quantities under the root have jyā units, not degrees.

    B=J(b); K=J(90°−i); L=J(90°−|β|); V=J(|β|)
    a=J⁻¹(√((BK/L)²+V²))
    Δt_nāḍī = (−1)^p × 60 × |a−b| / (g_M−g_S)

The text gives a difference and separately supplies the sign; use the magnitude, retaining the raw difference in the trace (nine inherited-table evaluations have a negative raw difference). Divide by the earlier independently reconstructed instantaneous gati. 1 nāḍī = 24 min. One-pass correction only; no iterative feedback into orbital positions. Two variants differ solely in evaluating the jyā and its inverse: inherited table vs exact trig as geometric control. Neither changes the canonical table, rates or state used by the frozen predictor.

With ideal spherical β satisfying sinβ = sin i sin b, let z=sin b and h=sin i. The exact normalized square of the reconstructed jyā is z²(1−h⁴z²)/(1−h²z²). The expression exceeds unity at quadrature for nonzero i; this is why applying an eclipse-midpoint rule indiscriminately to far-from-node phases is unsafe. Near the node the arc difference is of order h²b³, whereas the first-order closest-approach shift of the inclined path is of order h²b (angles in radians, small b and i). This explains the direction agreement but magnitude discrepancy for this literal input interpretation. The ideal algebra is a control, not a replacement of the inherited latitude rule.

Log all intermediate jyās, quadrant, raw difference, time shift, independent separation minimum, moving contacts, classification minima and reference residuals. Reject a jyā greater than R rather than forcing a root. For valid times, repeat the native dynamic cone search centred on the shifted seed (±0.35 day); keep the original stationary phase and physical positions. Record point-in-time classification independently; invalid seeds retain baseline class with explicit domain_rejected status. The solar centre minimum is geocentric only, not the observer-dependent or global greatest solar eclipse. Lunar contact midpoint uses outer/inner dynamic spherical roots separately; no local visibility assumption.

## Results

| Period | Phases | Matches (incl. non-eclipses) | Miss | Extra | Wrong type | Valid per jyā variant |
|---|---:|---:|---:|---:|---:|---:|
| 2021–22 | 49 | 40 | 4 | 2 | 3 | 47 |
| 2023–24 | 50 | 41 | 2 | 3 | 4 | 47 |
| 2025–26 | 49 | 39 | 4 | 2 | 4 | 46 |
| Total | 148 | 120 | 10 | 7 | 11 | 140 |

Each jyā variant agrees in direction with the numerical closest approach in all 140 evaluable phases. The eight rejected phases cluster at folded arguments 86.306°–89.315°, with zero native eclipses there. Of 280 re-centred native searches, none changes the baseline class; maximum minimum-gap difference is 3.19e−11 yojana. The largest shifts at native eclipses are 0.884311 min (table) and 0.469051 min (exact jyā). Among the eight native lunar umbral eclipses they are only 0.259634 and 0.128165 min, with up to 8.281151 and 8.412620 min error relative to the independently computed centre minimum. The outer-contact midpoint moves by up to 8.411737 min and agrees with the centre minimum within 0.218041 min (13.083 s). Contact midpoint and maximum overlap remain distinct quantities if disc-radius variation is significant.

| Recent case | NASA | Frozen | Literal table shift (min) | Exact-jyā shift (min) | Centre shift (min) |
|---|---|---|---:|---:|---:|
| LE09706 | total | none | +0.525966 | +0.258686 | +10.556895 |
| SE09563 | partial | total | -0.034173 | -0.004127 | -2.170294 |
| LE09707 | total | none | +0.434206 | +0.211880 | +9.209777 |
| SE09564 | partial | annular | -0.034068 | -0.001174 | -1.460235 |
| SE09565 | annular | none | +1.545731 | +0.912118 | +14.921191 |
| LE09708 | total | partial | +0.005368 | +0.016963 | +4.018549 |
| Extra 2026-03-19 | none | partial | -0.312171 | -0.155887 | -8.457240 |
| SE09566 | total | none | +1.356497 | +0.794236 | +13.158604 |
| LE09709 | partial | total | +0.025828 | +0.011282 | +3.556792 |
| Extra 2026-09-11 | none | total | -0.215934 | -0.106729 | -7.323514 |

All ten cases remain open. All 148 longitude-equality phase roots are still early relative to reference; MAE 219.027734 min. Neither midpoint procedure changes the mean clock or eclipse latitude/size trajectory, nor is a midpoint residual interchangeable with a phase residual. The new source evidence resolves the transcription and quadrant rule, not the input geometry ambiguity or secular phase discrepancy. Do not promote the literal correction into the predictor. Retain the contact midpoint as a documented diagnostic.

Native predictions are hashed before reference JSON is opened. Run `python grahananirnaya_audit.py > validation/grahananirnaya.json` and `make test`. Local JSONL logs are excluded from publication.
