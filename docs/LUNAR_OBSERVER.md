# Observer-specific reconstruction of three recorded lunar eclipses

[Commentaries](../index.html#commentary-pipeline) · [Reproduce](../lunar_observer_audit.py) · [Reviewed results](../validation/lunar_observer.json) · [Site and altitude evidence](../evidence/lunar_observer_sites.json)

## Source and model boundary

The geocentric historical combined profile and strict original engine, epoch, astronomical constants, native jyā and the previous observation ledger remain unchanged. The historical combined profile includes previously reviewed later historical corrections and an explicit geometric penumbra extension; it is not original-only. The native replay uses no observer coordinates or observational/reference times until all 50 predictions are frozen. Native classifications/contact roots must match the prior ledger independently. Observe only after the native freeze. No NASA position or correction is used; previous NASA-derived labels are downstream comparison only.

Original [Āryabhaṭīya, Bhāskara I and Someśvara, Shukla/GRETIL](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm), source spans verified and hashed against the project's frozen Sanskrit corpus:

- IV.14: deśāntara, different local solar time east/west of the reference meridian.
- IV.28, IV.32: local altitude/śaṅku, latitude and lunar vikṣepa. IV.33–34: dṛkkṣepa and dṛggati, distinct sightline corrections for Sun and Moon; at horizon Earth radius 525 native yojanas.
- IV.37: Earth's shadow obscures the Moon, while the Moon covers the Sun during solar eclipse. IV.39–40 define Earth-centered shadow dimensions.
- IV.41: Someśvara explicitly qualifies the correction *ravigrahaṇe avanatiyutaviyutaḥ* for a **solar** eclipse. IV.41–44 describe shadow contact by radii, relative travel, latitude, and moving endpoints. Applying the solar Moon-versus-Sun parallax to a lunar shadow would double-count an apparent displacement.

No fresh physical manuscript collation. The observer frame uses the existing fixed Laṅkā mean solar clock and 24° source obliquity (exact trigonometric unit vector for coordinate geometry; the existing tabulated-jyā altitude is cross-checked). Modern civil timezone labels only present the reported UT instants, not a change in the native day count. No modern ephemeris, precession fit, atmospheric shadow enlargement, refraction, terrain, altitude of telescope, crater selenography/libration, or light-time model is added. The visible-cap calculation below is an explicitly labelled geometric diagnostic extension of the existing shadow cone, **not** a newly discovered Sanskrit formula.

## 1. Actual reported sites and precision

| Observer | Eclipse | Site | Latitude N | Longitude E | Availability |
|---|---|---|---:|---:|---|
| Robert H. Hays Jr. | 2025-03-14 | Worth, IL | 41.6873 | -87.7900 | locality approximation |
| Matthew L. Will | 2025-03-14 | Springfield area, IL | 39.7087167 | -89.78275 | report gives coordinates |
| Gregory T. Shanos | 2026-03-03 | Longboat Key, FL | 27.3912 | -82.6355 | GNIS locality point; photo overlay rounded |
| David Teske | 2026-08-28 | Louisville, MS | 33.1224 | -89.0554 | GNIS locality point |

Source report links and coordinate provenance are in the [evidence register](../evidence/lunar_observer_sites.json). Hays's form is explicitly dated March 14, 2025 although linked from a misleading archive directory. No private address geocoding. Three telescope positions are not known to exact precision; ±0.1° in both coordinates is a deterministic corner sensitivity test, not a claimed location confidence interval. Will's coordinates are reported, not independently surveyed. All observers use spherical Earth surface (unknown elevation). Teske crater crossings remain bounds, not modelled lunar-surface landmarks.

## 2. Local viewing geometry

With C the physical lunar center, O the observer vector of length RE and W the unit antisolar axis, the apparent Moon ray is C−O. Use the shadow-axis point Q = (C·W)W at the axial depth of the Moon, and its apparent ray Q−O. The apparent separation between those rays is a viewing diagnostic. Using C−O but retaining W for the comparison is explicitly retained as an **invalid Moon-only** parallax control, not a lunar contact solution.

At each native phase, minimum and contact, retain the moving solar longitude, seasonal boundaries/declination, lunar latitude, pāta, mandocca, shadow/karṇa and signed margins. For the four sites log topocentric lunar altitude, azimuth, disk radius, local mean clock and local civil time, shadow and Moon ray displacements, and horizon crossings in the ±8 h observation window.

Physical contact is independent of the observer. A finite lunar surface does introduce a tiny distinction between physical totality and the visible near side. For the existing conical side write the signed cone margin of a point X as

    F(X) = sqrt(1−q²) |X−(X·W)W| + q(X·W) − RE,

with q=(RS−RE)/S for umbra or −(RS+RE)/S for penumbra, the same unchanged tangent geometry already used. On the Moon sphere X=C+RM*u, |u|=1. The finite-distance visible cap satisfies u·v ≥ RM/|O−C| with v=(O−C)/|O−C|. At relevant contacts the transverse center radius exceeds RM; unconstrained extrema are C±RM*n, with n the cone normal at C. If that extremum is hidden, extremize F on the apparent limb circle, sampling then refining every local extremum and checking an independent denser limb grid. Outer contact is the minimum over the cap, visible totality the maximum. This preserves actual shadow intersection; no apparent solar parallax is imported. If the center is below the horizon contact is not observable even if the visible-cap geometry gives a mathematical boundary. The solver checks all target roots and verifies agreement with unchanged physical margins. All recorded-state constraints used here have full-sphere or apparent-limb extrema rather than the fallback cap witness.

## 3. Results

Native predictions: 46/50 full lunar phase classes, unchanged. 200 site/phase controls and 432 six-, twelve-, and twenty-four-lunation transfers; all six ṛtus and both ayanas included and negative controls retained. Site cannot turn a non-eclipse into a physical eclipse.

| Case | Recorded UT | Site Moon altitude (topocentric) | Moon parallax (arcmin) | Shadow-axis parallax (arcmin) | Native stage |
|---|---|---:|---:|---:|---|
| Will totality | 2025-03-14 06:35 | 61.79° | 22.24 | 22.50 | partial |
| Shanos totality | 2026-03-03 11:04 | 15.28° | 50.38 | 50.24 | partial |
| Teske Campanus immersion | 2026-08-28 02:50:19 | 21.61° | 46.24 | 46.46 | penumbral, no umbra |

At these three timestamps the physical axis separation in arcminutes is 26.279, 35.455, 56.007; viewing both Moon and corresponding shadow axis gives 26.600, 35.598, 56.309. Both rays are displaced almost together. These angles alone are not substitutes for the three-dimensional contact margin.

Across 22 site/contact computations the largest modeled difference between a physical boundary and visible-cap boundary is **1.533 seconds** (Longboat Key U2, earlier), including the locality sensitivity corners the maximum is 1.534 seconds. This is only the modeled geometry, not a bound on visual, atmospheric, terrain, clock or measurement errors. Every timestamped report has the modeled Moon center above its geometric horizon. Stage constraints remain **2/8** (same as geocentric); none of the three critical cases is resolved.

| Observed case | Physical native contact UT | Visible-cap UT | Residual |
|---|---|---|---|
| Hays U1 05:09:15 | 05:40:28 | 05:40:28 | 31.22 min late |
| Hays U2 06:26:05 | 06:53:26 | 06:53:26 | 27.35 min late |
| Hays U3 07:31:35 | 07:49:54 | 07:49:54 | 18.32 min late |
| Hays U4 08:47:50 | 09:02:45 | 09:02:45 | 14.92 min late |
| Shanos totality 11:04 | 11:36:18 | 11:36:16 | at least ~32.27 min late, minute-precision photograph |
| Teske Campanus 02:50:19 | U1 02:58:43 | 02:58:43 | at least 8.40 min late, crater is not U1 |

Hays outer umbral duration still 16.296 min short; site visibility does not change U1/U4. At Shanos's site native center moonset 12:16:21 UTC is after predicted U2 but before U3 (12:27:44 visible-cap mathematical boundary); observer reports only beginning of totality visible before the Moon disappeared behind buildings. No actual precise moonset time is asserted. Native August local civil time for Campanus is August 27 21:50:19 CDT; Shanos 11:04 UTC = 06:04 EST, exactly the caption. Hays UT already recorded as UT, no extra zone or local longitude correction applied.

## 4. New observational altitude constraint (Shanos)

The [actual ALPO report](https://alpo-astronomy.org/content/Eclipse/Reports/2026-03-03/2026-03-03-GrgShns.pdf) documents approximate Moon altitude in each image caption. This is independent of the phase classification:

| UT | Reported altitude | Native topocentric altitude | Difference | Native time advance giving that altitude (diagnostic only) |
|---|---:|---:|---:|---:|
| 08:44 | 40° | 45.67° | +5.67° | 26.01 min |
| 08:45 | 40° | 45.45° | +5.45° | 25.01 min |
| 09:50 | 26° | 31.28° | +5.28° | 24.30 min |
| 11:04 | 10° | 15.28° | +5.28° | 24.74 min |
| 11:09 | 9° | 14.21° | +5.21° | 24.45 min |

Locality corner variation is only about ±0.11°. The source altitude equation at fixed native sky state can be inverted for longitude: it would require an eastward offset +5.916° to +6.331° (23.66–25.32 min local meridian time), incompatible with the reported island. A separate inversion of the unchanged evolving native altitude has the 24.30–26.01 min range above. These are descriptive timing-equivalent comparisons from rounded reported altitudes, **not** unique inferences of an epoch, mean solar time, or physical error. The offset is comparable to the late lunar events but differs from the March 2026 U2 lower bound (~32.27 min), and shifting the Hays clock does not repair duration. Do not adopt it as a correction. The fixed textual zodiac/orientation, native clock and orbital motions require joint investigation. The measured elevations are approximate and not instrument-calibrated observations; we cannot separate their residual into those components uniquely. This is the new independent evidence from incorporating location.

## Disposition

No new predictive repair authorized. Observer visibility/coordinate handling is implemented and tested without altering the geocentric baseline. The three residuals survive, and the local altitude mismatch is an additional constraint for future work. The existing original/witness separation, seasonal patterns, full-class ledger and previous timing/geometry evidence are preserved.

```bash
python lunar_observer_audit.py > /tmp/arya-observer.json
python -m unittest discover -s tests -p test_lunar_observer.py
```

The native prediction hash and frozen file digests are in the reviewed JSON. Structured logs contain the source ranges, all native checkpoints and site views/contacts, local longitude/clock and altitude inversions, seasonal transfers and residuals; raw logs stay local.
