# Three eclipse phases

[Open Commentaries → Eclipse phase audit](../index.html#commentary-phases). The numerical discrepancy persists with the original mean motions, epicycles, jyā table, node, epoch and time conversion. All signed time residuals below are engine minus catalogue. The catalogue values are calculated references, with minute precision.

| Record | Julian day | Computed UT | Catalogue phase UT | Phase error (min) | Greatest minus catalogue phase (min) |
|---|---|---|---|---:|---:|
| SE08157 | 1430-08-19 | 00:11 | 04:06 | −235.25 | +3.27 |
| SE08159 | 1431-08-08 | 00:45 | 04:34 | −229.13 | −5.58 |
| LE08277 | 1431-01-28 | 10:32 | 14:16 | −224.35 | +12.78 |

The old V04 comparison uses greatest eclipse for a calendar check. The last column shows why that choice cannot explain the multi-hour phase errors. Subtract ΔT only from the catalogue’s dynamical greatest-eclipse times. The phase tables already use UT.

## Checks from the text

The [root verses](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya.htm) and [composite commentary](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm) are linked by number in the reader. Line numbers here follow the embedded transcription.

1. I.3–5 fix the mean cycle at 1,577,917,500 / 53,433,336 days. Solve the true Moon minus Sun longitude for 0° or 180° near each mean phase. Separate searches from k − 3 to k + 3 use the existing Python and C routines.
2. II.31 (3106–3117) and Bhāskara on III.25 (5919–5934) distinguish elapsed from future alignments. At the tested sunrise or previous sunset the signed gaps are +20.675′, +4.199′ and +70.995′. Estimate the step in nāḍīs as −60 times the gap divided by relative daily motion in arcminutes. Repeating this step is our numerical refinement. All three routes agree within 0.01 seconds. Bhāskara’s solar equation and local horizon discussion (5871–5899) concerns the reference instant. We evaluate the moving horizon directly and never add a second sunrise correction.
3. IV.33–34 motivate the local parallax projection. In IV.38 Someśvara (7003–7006) and [Sūryadeva](https://sa.wikisource.org/wiki/पृष्ठम्:आर्यभटीयम्.djvu/221) subtract morning lambana. At Aśvattha the projected solar alignments are earlier by 82.97 and 88.12 minutes. The geometry below the horizon is a diagnostic extrapolation. Solar parallax cannot delay geocentric conjunction. IV.35–36 concern rising and setting. For LE08277 we also solve for the rising Moon, which places opposition 158.42 minutes before moonrise and 152.89 minutes before sunset.
4. IV.37–42 distinguish an alignment from occultation. Test the squared half-chord and then independently minimize separation minus the radii sum within ±0.35 day. Positive clearance precludes overlap in this search. Test contact altitudes separately.

## Historical checks

The observations come from the Sanskrit Siddhāntadīpikā on Mahābhāskarīya V.77, Kuppanna Sastri’s 1957 edition, [pp. 329–332](https://archive.org/details/tdl.58526-mahabhaskariya-of-bhaskaracarya-with-the-bhas-ya-of-govindasvamin-and-/page/n465/mode/1up). These are scans of print. The present [Gokarṇa location](https://www.geonames.org/1271064) and the [Aśvattha projection](EPOCH.md#the-night-ending-at-sunrise) are proxies.

* **SE08157, vv. 70–71.** An eclipse was reported at Gokarṇa. At the Nilā estuary the account distinguishes suspected limb discoloration from a definite observation. Minimum computed clearances are +8.96′ at Gokarṇa and +11.42′ at Aśvattha. The positive Gokarṇa report remains a mismatch.
* **SE08159, v. 81.** The entry gives a 5½ foot-shadow measure at release. The verse leaves the observing coordinates unspecified. The modeled partial eclipse begins 151.17 minutes before sunrise at Aśvattha and ends 39.34 minutes before sunrise. At sunrise the discs are separated by a clear 19.02′. A shadow at release remains unexplained for this location.
* **LE08277, v. 83.** The record says the eclipse was unseen. The Moon clears the modeled umbra by 27.57′. NASA’s penumbral classification agrees on the absence of umbral overlap. This engine has no penumbral visibility model.

## What the Sanskrit reference day explains

[Verses 87–95](https://archive.org/details/SsdP_mahabhaskariya-of-bhaskaracharya-with-bhashya-of-govinda-swami-and-siddhanta-dip/page/n470/mode/1up) give eclipse-derived positions on day 1,651,700 and discuss corrections. Read the printed signs ghaṭa (Aquarius) and karkaṭa (Cancer), contrary to the [online English rendering](https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/ocr/1621529/55). The print gives 15′ for the Sun. Using those figures as a mean-position comparison, the engine at integer k differs by −0.42′ for the Sun, +75.86′ for the Moon, +436.24′ for the lunar apogee and +334.36′ for the node. The node affects latitude.

The first-order angular comparison is a modern diagnostic of I.10 and the engine’s lunar equation. It assumes these differences persist at event time. With A the mean Moon minus apogee, q = 31.5 / 360 and s = q cos A / √(1 − q² sin² A), compare the phase gap against (ΔMoon − ΔSun) + s(ΔApogee − ΔMoon). This uses the smooth derivative with tabular sines. It neglects the solar equation response, higher orders and any change of the differences over time. The historical values derive from eclipses, so agreement is not independent proof.

| Record | Engine gap at catalogue phase | Mean term | Apogee term | Unexplained at integer k | Unexplained using model sunrise |
|---|---:|---:|---:|---:|---:|
| SE08157 | 108.71′ | 76.28′ | 30.75′ | +1.68′ | −5.17′ |
| SE08159 | 108.66′ | 76.28′ | 23.45′ | +8.93′ | +1.91′ |
| LE08277 | 104.11′ | 76.28′ | 28.54′ | −0.70′ | −7.60′ |

The reference clock matters. Neither comparison is applied to any position, phase or contact. All 13 cases are in the reader. The three control centuries comprise 7,420 phases. The fifteenth-century mean lead is already present in the uniform mean phase before the manda equation. The difference between centuries depends on the assumed epoch clock and historical UT estimates. No unique physical correction follows.

## Reproduction

Download Fred Espenak’s NASA/GSFC UT phase tables for [401–500](https://eclipse.gsfc.nasa.gov/phase/phases0401.html), [1301–1400](https://eclipse.gsfc.nasa.gov/phase/phases1301.html) and [1401–1500](https://eclipse.gsfc.nasa.gov/phase/phases1401.html). The audit selects only the new and full moon columns and checks the sequence. With those HTML files in the current directory run the following before rebuilding the reader.

```sh
make
python3 phase_audit.py phases0401.html phases1301.html phases1401.html > phases-check.json
diff -u validation/phases.json phases-check.json
make test
```

Review the diagnostics and any differences before replacing validation data. The offline tests repeat the three cases and the 13 angular comparisons using only the selected reference times stored in the reviewed file.
