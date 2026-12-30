# Sun–Moon phase residual — inclined orbit and higher-order jyā

[Commentaries](../index.html#commentary-lunarprojection) · [Audit](../lunar_projection_audit.py) · [Reviewed results](../validation/lunar_projection.json)

## Source evidence and boundaries

- Āryabhaṭīya IV.3, Bhāskara I, [GRETIL composite](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm), cached lines 6085–6114: *apamaṇḍalasya candraḥ pātāt*, *tasmin candramāḥ bhramati*. He makes the lunar circle intersect the ecliptic at the moving node, with *ardhapañcama* (4½°) separation at right angle. He also supplies the proportional latitude jyā. This establishes the inclined-circle construction, not a distinct explicit longitude-reduction formula. Prior source profile treats first true longitude as ecliptic; do not silently replace it.
- Mahābhāskarīya IV.22, Govindasvāmin, [prakaraṇa 08.73–75](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/), गच्छद्यातेत्यादिना and त्रिभिस्ताडिताद् वेदैः द्वितीयराशौ षड्भिश्च. Source distinguishes the first, second and third signs of the quadrant, and asks for inverse-arc repetition until unchanged. Compare the independent Sanskrit quotation and explanation in K. V. Sarma, [A History of the Kerala School of Hindu Astronomy (1972), pp. 14–15](https://www.rarebooksocietyofindia.org/book_archive/196174216674_10153030067961675.pdf#page=29).
- Acyuta Piṣārati, Sphuṭanirṇaya IV.2, quoted in his Rāśigolasphuṭānīti 47, Sanskrit quoted by Sarma [1972 p. 13](https://www.rarebooksocietyofindia.org/book_archive/196174216674_10153030067961675.pdf#page=28): *antyakṣepaśarāhatam ... vikṣepakoṭyā haret*; subtract/add according to the nodal quadrant. This is a later independent treatise, **not** an Āryabhaṭīya commentary or a root formula. Verified its transmitted Sanskrit quotation, not the original manuscript. Treat it as an opt-in historical geometry sensitivity.
- Tantrasaṅgraha VIII.1–7 and Yuktidīpikā, [prakaraṇa 07](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/07/), *bhagolasthaṃ hi sarvatra pātendrāntaram iṣyate*: nodal difference uses zodiacal first longitude. For this controlled experiment the projected first longitude feeds the existing TS second-distance, node and contact calculation. This mixed later composition is not claimed to be explicitly taught in AB or TS. The combined alternative updates interpolation only in the first Sun/Moon manda/karṇa computations; subsequent source geometry retains its existing table. No observation initialization.

## 1. Source jyā correction

For the existing 225′ table interval, let f be the elapsed fraction, d the current difference and p the preceding difference (at the origin use the mirrored first difference). The linearly interpolated value is J_i+d f. Govindasvāmin's additional term is

    (3/4)(p−d) f(1−f)         first rāśi, 0–30°
    (3/6)(p−d) f(1−f)         second, 30–60°
    [d/(2j+1)] f(1−f)         third, 60–90°, j=0 at last cell

All 25 nodes, including zero, are unchanged. Inverse is repeatedly evaluated against this same monotone interpolant; code uses bisection as numerical control, not a new source formula. Apply to signed manda -arc(qJ(k)) and same source triangle karṇa. On a fixed 1/16° grid, max deviation from R sin x is 1.689055 linear vs 0.748918 jyā units, 55.66% decrease; inverse closes within 6.3e−12°. Yet maximum syzygy shift is only 0.392 min over 148 and recent phase MAE slightly worsens. Interpolation is not the timing solution.

## 2. Nodal projection

For F=first lunar orbit longitude minus pāta, i=4.5°, use the first-orbit latitude β from the existing inverse-jyā latitude rule. The correction's signed jyā is

    y = J(F) J(90°−F) [R−J(90°−i)] / [R J(90°−β)]
    λ_ecliptic = λ_orbit − arc(y).

The sign restores even/odd quadrants automatically. Conversion by inverse jyā rather than treating a small chord as an arc is the declared implementation; no other coefficient. Independently compare exact inclined-plane rotation atan2(cos i sin F, cos F)−F. This is a diagnostic geometric control, not an additional textual rule. At node and quadrature the correction is zero. The earlier historical śakābda profile alone is the comparison baseline; original ABH_ROOT remains unchanged, as do the existing five kernel files and five previous source-audit modules (hash recorded). No fitted phase shift or change to mean rates beyond the pre-existing historical profile.

## 3. All phases and eclipse classes

Forward loops cover 296 four-quarter phases over 2021–26; five predeclared profiles = 1,480 phase solutions, 740 full finite-tangent cone searches. Phase and visual phase solved independently, with 148 syzygies per profile, including 124 no-eclipse controls. Native hashes before any evidence or validation read. NASA calculated [phase timestamps](https://eclipse.gsfc.nasa.gov/phase/phases2001.html), [solar](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html) and [lunar](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html) catalogues and previous reviewed contact data are downstream only.

| Profile | 2025–26 syzygy MAE min | 2021–26 syzygy MAE min | 2021–26 quarter MAE min | Classes all / recent |
|---|---:|---:|---:|---:|
| Prior finite tangent | 31.201 | 30.572 | 36.275 | 144/148 · 49/49 |
| Govindasvāmin | 31.217 | 30.586 | 36.260 | 144/148 · 49/49 |
| Acyuta | 30.540 | 30.548 | 35.904 | 144/148 · 49/49 |
| Combined | 30.544 | 30.556 | 35.888 | 144/148 · 49/49 |
| Exact-plane control | 30.566 | 30.543 | 35.889 | 144/148 · 49/49 |

The Acyuta-profile phase shifts reach 12.336 min for syzygies, 12.420 min over all phases. All 148 syzygies are late in the Acyuta/combined/exact-plane profiles (recent combined range +4.653 to +49.502 minutes). Previous historical finite-tangent profile had 147/148 late and one early. This **removes the residual early-sign exception but does not remove the bias**. Recent eclipse-greatest MAE changes 27.484→27.736 min; recent 22-contact MAE 25.255→25.395 min with both, i.e., slightly worse. Recent umbral/totality duration MAE 8.079/4.153→7.705/3.973 min. This is against the finite-tangent baseline, not the previous MB V.6–7 diameter-shortcut alternative (4.568/2.643 min). No new class repairs, no new regressions. The complete finite taxonomy still has four remaining discrepancies (three extra penumbral, one wrongly umbral). Earlier hybrid-only 146/148 is a different limited taxonomy, not replaced.

## 4. Same-clock inversion and mean-motion pattern

At each NASA phase timestamp evaluate the frozen and alternative native models **after** the forward hash. The signed gap is true lunar minus solar longitude minus target angle. For each case the alternate gap closes by adding the first lunar longitude change, subtracting the solar longitude change, and adding the change in second longitude; wrapped closure < 1e−8 arcmin. No residual is applied to a predicted trajectory.

The existing DE441 state-vector evidence contains all 49 recent syzygies in geometric J2000 coordinates, with EMB orbital plane for the reference angle. Read the nearest exact-stored epoch within 2e−8 day, difference due to float representation only. The reference phase separation at NASA apparent phase times averages −0.388′, because the catalogue phase definition, finite light-time and geometric reference differ. Distinguish this from the model-minus-reference residual.

Let ε = wrapped(native − reference) and E be signed equation. The **reference-only** two-body osculating mean proxy is true longitude minus its instantaneous equation; it is not a unique modern mean element. Relative longitude cancels the common yaw reference. For the combined alternative the exact algebra is

    ε(true elongation) = ε(mean Moon − mean Sun)
                         + ε(lunar manda) − ε(solar manda)
                         + (native projection) + (native second longitude)

| Term (arcmin, 49 same-clock phase samples) | Signed mean | MAE |
|---|---:|---:|
| Mean Moon − mean Sun | −15.848 | 16.397 |
| Lunar manda | +0.197 | 5.076 |
| Negative solar manda | +0.027 | 9.280 |
| Acyuta longitude reduction | +0.192 | 3.687 |
| Second lunar longitude | −0.224 | 0.535 |
| True elongation | −15.656 | 15.656 |

For the previous historical profile mean relative elongation has the identical −15.848′ bias and true elongation −15.847′. Thus the mean-relative term dominates the **signed average within this proxy decomposition**; the solar equation dominates the periodic equation MAE, larger than lunar manda. The signed residual node relative to Sun +1.156′, MAE 63.141′; apsis +83.273′, MAE 563.644′ compared with **instantaneous osculating** directions, not evidence of an 83′ actual mean apsis error. These cannot uniquely identify a correction to the mean Sun versus mean Moon, or establish a new epoch. The fixed-angle decomposition does not prove that a changed mean motion is permissible or needed by the Sanskrit author.

Native sidereal solar longitude quadrants (not true tropical seasons/solstices), recent 49:

| Native Sun longitude | Count | Prior phase bias min | Combined min |
|---|---:|---:|---:|
| 0–90° | 13 | +32.814 | +33.293 |
| 90–180° | 12 | +23.657 | +23.778 |
| 180–270° | 12 | +31.016 | +30.486 |
| 270–360° | 12 | +35.977 | +34.390 |

All four quadrants have positive mean timing residual. No season-specific or ayana offset has been inferred or applied. The source methods improve angular arithmetic and expose a persistent mean-relative residual. They cannot resolve it without additional independently justified source information. Parameśvara's own warning in Siddhāntadīpikā after MB V.77 v.93 (*kālāntare tu saṃskāraś cintyatām*) does not authorize us to fit a modern correction.

## Reproduction

    python lunar_projection_audit.py > validation/lunar_projection.json
    make test

Local JSONL `lunar_projection_phase` records source context, knot checks, native root and eclipse geometry, full forward hash, every same-clock inverse, DE441 component decomposition and exceptions. No raw logs published. All 296 phase rows and 49 matched DE441 diagnostics are visible in the reviewed JSON and linked Commentaries, including unsuccessful variants and every error.
