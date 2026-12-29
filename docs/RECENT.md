# Kali zero to the NASA eclipses of 2025 and 2026

[Interactive comparison](../index.html#commentary-recent) · [NASA inputs](../evidence/nasa_recent.json) · [49 phase checks](../validation/recent.json)

Four of eight catalogue events have a model eclipse on the corresponding new or full moon. All four differ in type when solar eclipses are tested on the surface of Earth. There are four misses and two extra predictions. Using the Earth-centre solar result alone gives two partial eclipses in 2025 and hides both extra predictions in 2026.

## What was fixed

The requested origin is Friday, 18 February 3102 BCE Julian, 06:00 mean time at the model meridian 75°43′ E, JD 588465.539675926 UT. It is an input to this test. The [independent calendar audit](HISTORY.md) discusses its evidence. The endpoint is the end of 28 December 2026 UT, Gregorian. The trace uses the unchanged ABH_ROOT numerical profile. No bīja, fitted phase, year adjustment, node shift, modern position or intervening calendar reset enters the calculation.

Gītikāpāda I.3–5 gives 1,577,917,500 civil days and 53,433,336 relative lunar revolutions. The initial mean Sun and Moon are at zero, the lunar apogee at 90° and the node at 180°. The corrected Sun and Moon are already separated at day zero. For half-cycle k, compute k × 1,577,917,500 / (2 × 53,433,336) directly from the origin. Within a day on either side, bisect the wrapped error between the corrected elongation and 0° for even k or 180° for odd k. The mean daily relative motion exceeds the combined maximum manda corrections. This avoids both stepwise rounding drift and any dependence on a modern phase date.

The native traversal accepts positive roots 1 through 126,847 in order, comprising 63,424 full moons and 63,423 new moons. The maximum root residual is below 0.000000007°. The historical screening counts in the JSON use a 2.5° latitude prefilter outside the comparison window. They are candidate counts, without a worldwide path or catalogue validation of the earlier centuries. All 49 phases in the requested years undergo the full calculation regardless of latitude, followed by an independent Python replay. Across these 49 phases, model conjunction and opposition times are 79 to 379 minutes early.

## Comparison

[GSFC solar catalogue](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html) · [GSFC lunar catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html) · [GSFC phase tables](https://eclipse.gsfc.nasa.gov/phase/phases2001.html)

All dates and times below are Gregorian UT. The greatest-eclipse column uses the catalogue's TD minus its tabulated ΔT of 75 seconds for these eight rows. The phase tables already use UT to the minute. Pair in chronological order by new or full moon, requiring less than 24 hours of phase error and matching every reference event once. The phase error compares conjunction to conjunction or opposition to opposition. It never uses greatest eclipse as a substitute for a phase.

| Date and reference | NASA type and greatest UT | Model outcome | Phase error, min |
|---|---|---|---:|
| 2025-03-14 LE09706 | Total lunar 06:58:41 | Miss by 8.91′ | −321.7 |
| 2025-03-29 SE09563 | Partial solar 10:47:21 | Total at a model site | −113.7 |
| 2025-09-07 LE09707 | Total lunar 18:11:43 | Miss by 0.88′ | −171.4 |
| 2025-09-21 SE09564 | Partial solar 19:41:49 | Annular at a model site | −309.7 |
| 2026-02-17 SE09565 | Annular solar 12:11:51 | Miss by 13.10′ | −225.6 |
| 2026-03-03 LE09708 | Total lunar 11:33:37 | Partial, maximum 08:11:47 | −210.2 |
| 2026-03-18 model | No eclipse at 19 March new moon | Extra partial solar | −186.1 |
| 2026-08-12 SE09566 | Total solar 17:45:51 | Miss by 6.24′ | −125.5 |
| 2026-08-28 LE09709 | Partial lunar 04:12:49 | Total, maximum 27 August 23:32:51 | −288.8 |
| 2026-09-11 model | No eclipse at 11 September new moon | Extra total solar | −186.2 |

The two model dates that cross midnight are paired by lunar cycle. There is no calendar-day correction. In March 2026 the minimum separation exceeds the difference of the umbra and lunar radii by 0.090′, just short of totality. In August the inner clearance is −2.355′, so the model instead predicts totality. The engine checks umbral lunar eclipses. Neither catalogue year includes a penumbral-only event.

## Checking a global solar report

[Golapāda IV.3, 33–34, 37–42](GOLA.md) supplies the latitude, parallax, shadow and contact framework. The following numerical screen extends the reader's tangent-plane calculation to test whether an eclipse is possible somewhere on Earth. It leaves the reader’s local equations unchanged.

Let d be the angular separation in arcminutes and a and b the two radii. For lunar events the clearance is d − a − b. For solar events, the maximum projected displacement is P = 3438 × (1050/2) × (1/M − 1/S) with M and S the model distances in yojanas. Minimize d − P − a − b over ±0.35 day. A positive minimum rules out a solar overlap in this approximation. A negative result requires a check at a real point on the model sphere.

Minimize d/P for a closest-axis time. Choose an observer with transverse projection d/P along the offset when the axis reaches Earth. Otherwise choose the midpoint between (d − a − b)/P and the limb. Invert the projection for coordinates and rerun the existing local solver with its tabulated jyā. Require above-horizon maximum and actual contacts. Only the coordinate inversion uses ordinary trigonometry. A test location demonstrates a model prediction. It does not establish the true geographic track, eclipse magnitude or exact global greatest-eclipse time.

| Model date | Latitude | East longitude | Local model maximum UT | Type |
|---|---:|---:|---|---|
| 2025-03-29 | +7.62437° | +40.53858° | 09:02:09 | Total |
| 2025-09-21 | +0.89819° | −45.49321° | 14:42:49 | Annular |
| 2026-03-18 | +29.13852° | −169.01576° | 21:59:37 | Partial |
| 2026-09-11 | −45.81331° | +143.85890° | 00:13:20 | Total |

At the four rounded NASA coordinates, the March 2025, February 2026 and August 2026 gaps are +1.17′, +24.21′ and +19.56′. For September 2025 the local gap reaches −4.08′, but first contact, maximum and last contact lie below the model horizon. The comparison does not establish an observed eclipse at any proposed site. Do not use these historical calculations for observation planning.

## Reproduce

Run from the repository root. The first program needs the native library and never loads NASA data. The second reads the completed trace, rechecks its modern interval and only then pairs the predictions with the source tables.

```sh
make
python3 kali_transit.py > /tmp/kali-scan.json
python3 recent_eclipses.py /tmp/kali-scan.json > /tmp/recent.json
diff -u validation/recent.json /tmp/recent.json
make test
```

To reproduce the NASA extract, save the linked solar, lunar and phase pages as SE.html, LE.html and PH.html in one directory. Run `python3 evidence/extract_recent.py DIRECTORY` with lxml installed. Full diagnostic logs stay local. The public register contains the reviewed results. Times displayed to seconds are numerical outputs and do not imply second-level accuracy.
