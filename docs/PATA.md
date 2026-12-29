# Lunar pāta, vikṣepa and eclipse type — commentary-rule audit

**Freeze retained.** ABH_ROOT, its epoch, the revolution counts, diameters, distance scale, epicycles, 4½° lunar inclination and jyā table are unchanged. This investigation adds executable alternatives for auditing exact commentary rules. It does not replace the existing engine or use NASA as a predictive input. All 49 syzygies from 2025-01-01 to 2026-12-28 inclusive are regenerated from their native integral half-lunation indices and classified before catalogue comparison.

## Sanskrit source decisions

| Witness and passage | Short source locator | Implication |
|---|---|---|
| Āryabhaṭīya I.4 and Bhāskara I | *buphinaca pāta-vilomās* | 232,226 retrograde revolutions in the yuga. The karaṇāgata retrograde arc is added to the Moon; equivalently subtract its complement, the actual node longitude. |
| Bhāskara I on I.5 | *pātasya ṣaḍrāśayaḥ* | At Kali zero the node is six signs (180°). Three equal quarters of the yuga have elapsed. Do not reset the lunar node independently to 0°. |
| Āryabhaṭīya I.8 and Bhāskara I | *jhārdham* | The lunar latitude limit is 4½° = 270 arcminutes. |
| Bhāskara I on IV.3 | *sphuṭacandramasaḥ pātaḥ viśodhyate* | Use true corrected lunar longitude, subtract the node, and find latitude from the jyā of the angular difference. North after ascending node and south after descending node. |
| Someśvara on IV.34 | *ardhapañcamena guṇitā trijyābhaktā vikṣepaḥ* | Direct proportion in angular units: multiply the signed jyā of the true Moon–node arc by 4½° and divide by the radius. Separate solar and lunar dṛkkṣepa / dṛggati using each body's true yojana distance; subtract or add according to signs, then combine the relative parallax with lunar vikṣepa. |
| Someśvara on IV.41–42 | Contact sum and difference chords | The outer and inner contact criteria are distinct; solar inner overlap uses the signed disc-radius ordering to distinguish total and annular. |
| Someśvara on IV.48 | *candrasya pātabhagaṇasādhanam*; *grahaṇadvayakālāntarajā tatpātabhuktiḥ* | Derive latitude from lunar eclipse duration and then recover a quadrant of the node argument; a pair of eclipses yields nodal movement. This is an observational inverse, not an extra forward correction. |
| Parameśvara, Bhaṭadīpikā, IV.3, Kern (1874), pp. 72–73 | *sārdhāś catvāro 'ṃśā ity arthaḥ* (p. 72) | Confirms 4½° and the two node crossings; the discussion of corrections to Jupiter/Mars/Saturn and Mercury/Venus on p. 73 refers to the five planetary nodes, not the lunar node. |
| Nīlakaṇṭha Somayājī, Golapāda IV.3 and IV.46 | *prathamapātāt ... uttarataḥ*; *apakramamaṇḍalagatir eva sphuṭagatiḥ* | Confirms retrograde nodes and treats the computed lunar longitude as travel on the ecliptic, rather than arc-length along an inclined great circle needing another longitude correction. |
| Nīlakaṇṭha, IV.48 | *ṣaṣṭivargaparimite* (Kali 3600) and subsequent gradual loss of precision | He says the numbers approximately agreed with observation around the epoch of Āryabhaṭa and later became less exact; recounts historical saṃskāras/bījas. This is historical testimony, not authorization to apply bījas. |

Sources: [Root Sanskrit, Śukla/Hayashi](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya.htm), [Bhāskara I and Someśvara, Śukla/Feller](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm) (1976; e-text CC BY-NC-SA 4.0); [Bhaṭadīpikā, printed p.72](https://archive.org/details/aryabhatiyawithc00arya/page/n83/mode/1up), [p.73](https://archive.org/details/aryabhatiyawithc00arya/page/n84/mode/1up) (visually inspected); [Nīlakaṇṭha Golapāda, Trivandrum Sanskrit Series 185 (1957) transcription](https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_golapAdaH_saTIkaH/) (read the Sanskrit sections indicated, not a fresh palm-leaf collation). In the atlas verse numbering is 4.34 for the per-body correction, 4.46 for the color/geometry discussion, 4.48 for observation. Where Kern numbers the ten gītikās separately, use the verse wording, not its chapter index.

## 1. Native pāta arithmetic closes exactly

Let D = 1,577,917,500 civil days, N = 232,226 and t = fractional Kali days. From I.4–5 and Bhāskara's interpretation:

```
retrograde_arc = 360 frac(N × t/D + 3N/4)
ascending_node Ω = −retrograde_arc mod 360°
u = (λMoon_true + retrograde_arc) mod 360°
  = (λMoon_true − Ω) mod 360°
```

3N/4 has fractional part 1/2, yielding the six-sign Kali offset. The native period is 6794.749511252 days, rate −0.052982085565310°/day. Independent rational arithmetic over all 49 phases agrees with the engine's modular pāta below 5.7 × 10⁻¹⁴°. Adding 180° to the node flips the latitude sign but leaves absolute latitude unchanged, so swapping ascending and descending nodes cannot repair global eclipse existence or umbral type. It would wrongly change the north/south path.

## 2. Latitude and per-body parallax

Bhāskara IV.3 supports the inverse-jyā construction already used by ABH_ROOT:

```
β_root = arc(J(4.5°) × J(u)/3438)
```

Someśvara's direct calculation on IV.34, reinforced by the inverse rule of IV.48, gives an executable alternative:

```
β_direct = 4.5° × J(u)/3438
```

Keep both interpretations auditable rather than silently overwrite the earlier baseline. Over a 0.01° grid in u, their greatest difference is 0.166779′. At the 49 syzygies it is 0.166329′. Their event outcomes are identical. A spherical projected-longitude control uses the same native inclination and exact trigonometry (external geometry control, not a new prediction rule). It also has identical discrepancy counts. The mean-Moon argument and distance-scaled lunar coefficient are rejected controls: they either contradict Bhāskara's explicit true-Moon wording or extend the five-planet karṇa rule to the distinct Moon rule without justification.

For IV.33–34, solar and lunar angular parallaxes individually equal R × Dearth/(2 × Kbody) arcminutes, Kbody in yojanas. Project each using its own longitude and latitude, with the native tabulated jyā, onto its east and north tangent directions at the observer. Subtract the solar displacement from the lunar displacement. The pre-existing common-solar-tangent implementation gives the limit d − p for a global contact screen; the new audit solves the separate two-component projection over the observer sphere. The linear image of that sphere is an ellipse. The closest point is a lower bound over the visible hemisphere; a calculated sunlit point is an upper bound. If they straddle zero the audit returns uncertain. Search both exterior and interior gaps over ±0.35 day, with a grid and refinement. No uncertain classifications occurred. The maximum difference in minimum exterior and interior gaps due to separate parallax is under 0.186′ across all phases. This is an independent geometry audit, not a full Besselian path solver; topocentric radii and hybrid paths are not modeled. Neither the mean-Moon nor distance-divisor rejected control supports correcting all ten outcomes.

| Interpretation | Missing eclipses | Extra eclipses | Wrong type | Matched phase/type or no eclipse |
|---|---:|---:|---:|---:|
| ABH_ROOT: inverse jyā, common solar tangent | 4 | 2 | 4 | 39 |
| Someśvara IV.34: direct 4½° × J(u)/R | 4 | 2 | 4 | 39 |
| Someśvara IV.34: direct latitude and separate solar/lunar parallax | 4 | 2 | 4 | 39 |
| Exact projected-longitude geometry, same inclination; control only | 4 | 2 | 4 | 39 |
| Mean Moon argument, contradicted by IV.3; negative control | 2 | 2 | 6 | 39 |
| Transfer planetary distance divisor to Moon, unsupported by IV.3; negative control | 4 | 2 | 4 | 39 |

## 3. All ten cases, with reference-only counterfactuals

Use native discs at the native phase and DE441 geometric centre separation at the NASA phase, then optionally use the DE441 differential parallax. These are separate-clock sensitivity tests, not forecasts. They diagnose the cause of the type discrepancy as well as the occurrence discrepancy. All four paired type mismatches are recovered by centre separation alone; the missing 2026 solar annular and total eclipses would still be partial with native parallax. Adding reference parallax reproduces all ten expected classifications while keeping the native disc radii. No reference value enters the native scan.

| Date / ID | NASA | Native baseline | Direct + separate parallax | Exterior gap (′) | Interior gap (′) | Reference centre only | Reference centre + parallax |
|---|---|---|---|---:|---:|---|---|
| 2025-03-14 LE09706 | total | none | none | +8.958 | +38.681 | total | total |
| 2025-03-29 SE09563 | partial | total | total | -33.471 | -0.376 | partial | partial |
| 2025-09-07 LE09707 | total | none | none | +0.920 | +33.187 | total | total |
| 2025-09-21 SE09564 | partial | annular | annular | -31.591 | -1.171 | partial | partial |
| 2026-02-17 SE09565 | annular | none | none | +13.211 | +43.862 | partial | annular |
| 2026-03-03 LE09708 | total | partial | partial | -31.916 | +0.108 | total | total |
| 2026-03-18 extra-2026-03-18 | none | partial | partial | -29.677 | +2.222 | none | none |
| 2026-08-12 SE09566 | total | none | none | +6.357 | +38.383 | partial | total |
| 2026-08-28 LE09709 | partial | total | total | -32.301 | -2.340 | partial | partial |
| 2026-09-11 extra-2026-09-11 | none | total | total | -32.629 | -0.134 | none | none |

Exterior gap > 0 means no overlap; interior gap < 0 means one disc can be fully contained. Solar gaps use the closest available projected observer and clamp separation to zero (unlike the earlier signed optimistic screen, which can become negative before subtracting the radii). The refined solar geometry is a global screen and does not give an eclipse path. For lunar cases no parallax is added. The 2026 March 3 eclipse is particularly instructive: the native interior gap +0.090′ becomes +0.108′ under the direct rule, remaining partial. The earlier 2026 September extra remains total in the candidate. The type mismatch is not a mistaken comparison of geocentric solar type with global type because the whole observer sphere is screened.

## 4. Someśvara's observation-based inverse

IV.48 inverts the IV.41 chord:
```
l = relative daily angular speed × half-duration in days
|β| = sqrt((rMoon + rUmbra)^2 − l^2)
|J(u)| = 3438 × |β| / 270     (β in arcminutes)
u = inverse jyā with the quadrant supplied by signed observation and approach/recession
Ω = λMoon_true − u
rate = wrapped difference of two Ω values / elapsed days
```
The text discusses distinguishing quadrants by the first and last half-durations as well as sign. A total catalogue duration alone cannot provide all this information. 72 synthetic angle/latitude/duration round trips close within 4.1 × 10⁻¹³ arcminutes and 2.9 × 10⁻¹⁴ degrees. Two independent native-phase synthetic chord times (2026 March 3 and August 27 UT) recover the original rate and 232,226 revolutions to within 2 × 10⁻⁹ revolutions. This establishes correct implementation of the inverse under its constant-speed approximation; it does not establish a new nodal rate.

For the four NASA lunar eclipses, use the catalogue's U1–U4 duration divided by two as a symmetric approximation with native speed and native discs at the reference maximum. The DE441/NASA data are comparator input only; no inferred node or rate enters a prediction. The gamma sign is recorded but cannot by itself determine the quadrant of the ecliptic node argument. All four possible longitude candidates are reported where the inverse is real.

| Case | NASA umbral duration (min) | Native half-chord (′) | Native sum radii (′) | Inferred unsigned latitude (′) |
|---|---:|---:|---:|---:|
| 2025-03-14 LE09706 | 218.3 | 51.927 | 51.434 | No real solution |
| 2025-09-07 LE09707 | 209.4 | 55.008 | 57.721 | 17.489 |
| 2026-03-03 LE09708 | 207.2 | 53.492 | 56.353 | 17.727 |
| 2026-08-28 LE09709 | 198.1 | 48.112 | 52.821 | 21.800 |

In March 2025 the native half-chord implied by the reference duration exceeds the native sum of radii, giving a negative radicand (−50.905 square arcminutes). No node change alone can satisfy that reference duration using this fixed-speed chord and fixed radii. This is a separate diagnostic of distance/speed/size limitations, not evidence of a faulty square root. The other three cases produce ambiguous node candidates. A single duration cannot justify a correction; the procedure using independent signed observational input is documented historically. NASA reference substitution is not such an independent Āryabhaṭīya forecast.

## 5. Conclusions and reproducibility

**Resolved accounting:** retrograde sign, six-sign Kali origin, 4½° value, true rather than mean lunar longitude, direct versus inverse jyā, distinct per-body parallax signs, exterior versus interior classification, and the observational inverse. The explicit lunar count and the scoped passage in Parameśvara support keeping the lunar count separate from the later five-planet corrections. Nīlakaṇṭha's report of gradual error after Kali 3600 is consistent with the 499 CE comparison in [DRIFT.md](DRIFT.md); the testimony by itself does not prove that epoch or mechanically fix the modern node.

**Not resolved as a native forecast:** all six existence errors and four type mismatches persist under the textually supported rules and constant freeze. Reproducing all ten classifications using centre + parallax substitutions confirms the dominant causes but would contaminate the forward model if applied. No bīja, new epoch, re-fitted revolution count, substituted state or modern inclination is applied. No claim is made to have exhausted every historical manuscript or every possible later siddhānta. A separate observational profile would require explicit new input and authorization.

Reference: [NASA eclipse catalogues — lunar](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html), [solar](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html); [NASA/JPL Horizons](https://ssd-api.jpl.nasa.gov/doc/horizons.html). The four catalogue durations and gamma signs are recorded in [evidence/nasa_umbral_durations.json](../evidence/nasa_umbral_durations.json). The DE441 vector data and phase comparisons are those in the preceding drift audit.

```sh
python3 pata_audit.py > validation/pata.json
make test
```

The audit records every independently generated phase, all six interpretations, signed roots and bounds, the inverse controls, ten case comparisons, and a completion summary in the local JSONL log under `pata_viksepa`. [Results](../validation/pata.json) and [code](../pata_audit.py) permit exact offline replay. Native kernels, old validation files and prior findings are intact.
