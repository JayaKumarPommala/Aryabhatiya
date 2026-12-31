# Pāta: Kali-zero origin, retrograde rate and world eclipse observations

**Scope:** retain the strict Āryabhaṭīya (ABH_ROOT), historical mean overlay, Ujjain site, all prior validation data and sealed 2027 forecast. The baseline mean overlay was historically trained through 1900 with Swiss initialization; it is not an uncorrected original-text prediction. This audit is a separate experiment, not a new forecast calibration. Swiss Ephemeris 2.10.04 (strict SWIEPH flags and pinned ephemeris files) supplies comparisons only after the native prediction ledger is sealed.

## Textual sources and calculation

- [Āryabhaṭīya with Bhāskara I and Someśvara, GRETIL](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm), I.4 **buphinaca pāta-vilomās**, 232,226 retrograde revolutions in the yuga; I.5 **pātasya ṣaḍrāśayaḥ**, the six-sign Kali offset; the commentary describes the three elapsed quarters, not an arbitrary adjustment.
- IV.3 **sphuṭacandramasaḥ pātaḥ viśodhyate**: subtract the node from corrected true Moon, not mean Moon; use the lunar maximum inclination as distinct from planetary latitudes. IV.33–34 gives separate parallax proportions for each body.
- IV.48 **candrasya pātabhagaṇasādhanam** and **grahaṇadvayakālāntarajā tatpātabhuktiḥ**: observe eclipse middle and both half-durations, derive the lunar displacement from the contact chord, use the quadrant and signed displacement, repeat at a second eclipse to determine nodal motion. It is an observational inverse, not a new ephemeris constant. IV.48 also describes a meridian-shadow/declination route; it needs suitable measured altitude/declination, not assumed modern data.
- [Nīlakaṇṭha Golapāda commentary](https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_golapAdaH_saTIkaH/), IV.3, IV.46, IV.48, distinguish ecliptic motion and inclined-circle motion; he records historical loss of precision and subsequent corrections, not authorization to introduce bīja into this experiment. See [PATA.md](PATA.md) and [SWISS_GATI.md](SWISS_GATI.md). The source ledger hashes local GRETIL excerpts; this is not a new manuscript collation.

Let D = 1,577,917,500 days, N = 232,226 and t = elapsed fractional Kali days:

```
Ω(t) = −360 frac(N t/D + 3N/4) mod 360°
u(t) = λMoon,true(t) − Ω(t)
β = arc(J(4.5°) J(u)/R), R = 3438
```

Use exact rational arithmetic for an independent modular closure. Preserve the 180° native node (3N/4 has fractional part 1/2). The already existing Swiss mean-element seed is separate, as is its fixed projected frame. Do not mistake a node longitude relative to the Sun for a node measured relative to the projected J2000 x-axis. Reconstruct the Earth–Moon barycentric heliocentric orbit plane and project J2000 x into it. Swiss mean node is the projected mean-node vector; instantaneous node is the intersection of the lunar angular-momentum plane with the projected reference plane, choosing the ascending crossing. Use annual steps below 45° to unwrap each track independently, calculate the cumulative difference; compare the endpoints, not just wrapped differences. Signed Moon-node u and latitude are separately tested on a common clock. Annual dates use proleptic Gregorian astronomical year numbering (year 0 = 1 BCE), and Kali itself is labelled by its frozen JD rather than assuming a Gregorian date.

## Native prediction experiments

Everything except pāta is fixed to the existing 2000–2026 mean-profile phase and geometry. In the first candidate, transfer the original **Swiss mean-seed** node advanced at the fixed Ārya rate from Kali zero into the mean overlay's native frame. In the second, use the already frozen trained node on 1900-12-31 and continue the unchanged rate. That is a diagnostic counterfactual using the existing pre-1901 training state, not a freshly fitted calibration and not a strict-root prediction. No reference data in 2000–2026 or 2027 is used to initialize either candidate. Both retain the original inclination, original true Moon, solar and lunar distance, physical radii, phase, season/ayana and visibility rules. Evaluate all 668 phases globally and at Ujjain, logging minima and contacts and sealing before reference comparisons.

On the union of global and local mismatches of the original mean profile and full later second-sphuṭa profile, compare three diagnostics: Swiss mean node relative to Sun, Swiss instantaneous node relative to Sun, and instantaneous node motion anchored to the original native phase in the projected inertial frame. These are reference-only controls, **not predictions**. Keep the native inclination and all other states (or the separate previously tested later second-karṇa profile). Count recovered and regressed cases separately; this is not all-phase accuracy for the reference controls.

## Actual observing locations

- [ALPO Hays (Worth, Illinois)](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf), four reported limb contacts on March 14, 2025; the PDF's date supersedes the misfiled index path. [ALPO Will](https://alpo-astronomy.org/content/Eclipse/Reports/2025-03-14/2025-03-14-MttWill.pdf), Springfield area, observed totality. [ALPO Shanos](https://alpo-astronomy.org/content/Eclipse/Reports/2026-03-03/2026-03-03-GrgShns.pdf), Longboat Key photographs; [ALPO Teske](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/DavidTeske-LETimingReport.pdf), Louisville, Mississippi crater crossings. Use published or representative localities, not invented private telescope coordinates.
- [Pasachoff et al., Solar Physics 238 (2006), §2–3](https://web.williams.edu/Astronomy/eclipse/eclipse2005/2005hybrid/ecl05_SolarPhysics.pdf), observed totality from Galápagos Legend and World Discoverer, April 8 2005, both published ship positions. Measured durations 29.5±1 and 33±1 seconds. The paper's listed contact times, including predicted duration for the first ship, are **timing context**, not independent observed limb times.
- [Neuquén scientific expedition, Solar Physics (2023), §1.1](https://link.springer.com/article/10.1007/s11207-023-02231-5), December 14 2020, published coordinates, approximate site elevation and reported totality. Use the reported maximum as stage context, not an independently measured contact.
- [Robert Hawley Exmouth report](https://robhawley.net/2023Australia/index.html), April 20 2023, reported observing position and timestamped corona photo. The Baily's beads and diamond-ring images are not smooth-disc limb contacts.
- [Surabaya photograph](https://commons.wikimedia.org/wiki/File:Penumbral_Lunar_Eclipse_2023_May_5-6.jpg), May 5 2023, explicit UTC timestamp (one local-hour caption is inconsistent, so treat time as approximate evidence); [GeoNames](https://www.geonames.org/1625822/surabaya.html) representative city coordinates. Penumbral observation is distinct from a partial *umbral* eclipse.

All native observer calculations retain the project's spherical zero-height horizon, with actual latitude and longitude and the same mean solar clock. Swiss uses the published elevation when supplied, otherwise zero-height. The lunar physical shadow is geocentric; changing observing location cannot change physical lunar eclipse type. Solar occultation requires local parallax. Compare the sightline Moon-node argument computed from geometric topocentric vectors in the same projected orbital frame; do not assign the sightline direction to the physical node. Reference apparent local contact API (rounded seconds) and smooth-disc local geometry are distinct, especially at grazing totality. The evidence is not exhaustive worldwide; only documented sites are included.

### IV.48 inverse and identifiable limits

For an observed limb contact with the native distances, elongation and radii, solve the moving native geometric contact gap for signed lunar latitude within ±4.5°. For a lunar edge use the even latitude symmetry; for a solar totality constraint search both sides of the signed topocentric latitude minimum. No real root or positive minimum gap is a finding, not permission to change constants. Invert latitude through the original inverse-jyā or Someśvara direct proportion:

```
J(u) = R J(β)/J(4.5°)  or  R β/4.5°
Ω = λMoon,true − u
ΩKali(projected) = Ω − native rotation − native rate × elapsed days
```

Enumerate both inverse-sine branches and both lunar latitude signs. Transport each to Kali using the fixed rate; report the minimum span of the discrete branches (not a fitted offset). One-minute timing sensitivity is explicitly not an asserted observational clock accuracy. Also apply the IV.48 source chord to Hays' two outer half-durations about the *inferred* inner-contact midpoint: half-travel = relative true daily motion × half-duration, then square-root of sum-radius squared minus travel squared. A negative radicand cannot be solved by changing node alone. The other visual stage/crater/photo constraints do not identify independent full limb timings or a signed ecliptic latitude; a unique observed revolution count cannot be inferred from them.

## Reproduction

```sh
python swiss_pata_epoch_audit.py --lib /path/to/libswe.so --ephe /path/to/ephe --out evidence/swiss_pata_epoch_full.json
python swiss_pata_review.py --lib /path/to/libswe.so --ephe /path/to/ephe --data evidence/swiss_pata_epoch_full.json
python swiss_pata_compact.py evidence/swiss_pata_epoch_full.json validation/swiss_pata_epoch.json
```

Logs include sources, annual fractional epoch and phase states, all relevant minima and ingress/egress, signed Moon-node geometry, solar longitude, declination, six ṛtus and both ayanas, and 6/12/24-lunation recurrence pairs. The raw local logs are not published.

## Reviewed numerical findings

### 1. Epoch, rate and frame

5,130 native annual/endpoint checks; independent modular closure max 5.68×10⁻¹⁴ degrees. Native count 232,226 and rate −0.052982085565310°/day (period 6,794.749511252 d) reproduce the implementation. The native node is 180° at Kali zero. The *separate frozen mean seed* transformed to projected J2000 is 217.573337°: exactly the Swiss projected mean element at that epoch. Instantaneous projected node there is 216.400863°; confusing these two is already a ~1.17° displacement.

| Epoch | Cumulative fixed-rate seed minus Swiss mean node (°) | Cumulative difference versus osculating motion (°) |
|---|---:|---:|
| Kali zero, JD 588465.539675926 | 0 | 0 |
| 499-01-01 | +16.864960 | +16.691686 |
| 1000-01-01 | +18.894783 | +16.957179 |
| 1500-01-01 | +20.837105 | +18.617990 |
| 1900-12-31 | +22.332762 | +19.762538 |
| 2000-01-01 | +22.693435 | +22.608618 |
| 2026-12-31 | +22.791184 | +23.039378 |

These are unwrapped differences in accumulated motion (the osculating epoch initial offset is deliberately excluded), not independently derived dates of Kali. Fixed-rate seed cumulative travel −99,232.265237°; Swiss mean −99,255.056421°. Dividing by elapsed days yields a *descriptive* mean Swiss rate −0.052994254233°/day, not a proposed constant. From 1900-12-31 to 2026-12-31 the mean-node drift increases by 0.458422°.

### 2. All 668 phases: isolated fixed-count candidates

| Profile | Global matches | Recovered / regressed | Ujjain matches | Recovered / regressed |
|---|---:|---:|---:|---:|
| Frozen historical mean overlay | 651 | — | 658 | — |
| Kali-seeded node with fixed rate | 492 | 3 / 162 | 604 | 5 / 59 |
| Frozen-1900 anchor, fixed rate | 648 | 3 / 6 | 659 | 2 / 1 |
| Earlier separate full second-sphuṭa control | 655 | 5 / 1 | 659 | 1 / 0 |

Counts include non-eclipse phases. The pure fixed-rate Kali node is inadequate on modern timescales even though its computation is correct. A new 1900-based forward reset is not a general improvement. It recovers the original 2015-04-04 total lunar type and two false-positive global phases but adds six global errors. No transplant is adopted.

| Mean absolute error at common UT (degrees) | Frozen mean overlay | Kali fixed node | Cutoff fixed node |
|---|---:|---:|---:|
| Projected node vs Swiss mean | 0.022701 | 22.742325 | 0.391953 |
| Projected node vs Swiss osculating | 1.033057 | 22.736706 | 1.062473 |
| True Moon minus mean node | 0.144015 | 22.796491 | 0.446119 |
| True Moon minus osculating node | 1.113427 | 22.790872 | 1.148540 |
| Lunar latitude | 0.318447 | 1.234064 | 0.319104 |

The mean-overlay rate MAE relative to Swiss mean node is about 0.0000001°/day; relative to instantaneous node it is 0.076508°/day. The mean element, osculating element, lunar absolute latitude and local apparent angle are different measurements. The already existing historical overlay correctly tracks the projected **mean** node closely; remaining instantaneous orbital-plane residual is real, not simply a wrong initial epoch.

### 3. Targeted reference-only node controls (21 phases in union)

| State | Reference control | Global recovered / original residuals | Global regressions | Ujjain recovered / residuals | Ujjain regressions |
|---|---|---:|---:|---:|---:|
| Mean | Mean node | 2/17 | 0 | 1/10 | 0 |
| Mean | Osculating node | 4/17 | 0 | 0/10 | 0 |
| Mean | Osculating motion only, anchored | 0/17 | 0 | 0/10 | 0 |
| Earlier full second-sphuṭa | Mean node | 3/13 | 0 | 0/9 | 0 |
| Earlier full second-sphuṭa | Osculating node | 5/13 | 1 | 0/9 | 1 |
| Earlier full second-sphuṭa | Osculating motion only, anchored | 0/13 | 0 | 0/9 | 0 |

The latter reference-only osculating-node control recovers 2003-05-31, 2003-11-09, 2014-04-29, 2015-04-04 and 2026-02-17, but regresses 2006-03-14 into a spurious umbral eclipse. It is not a native predictive solution, nor a full-sample score. The rate-only anchored controls fix none. The unchanged 4.5° inclination and karṇa/contact geometry still matter.

### 4. Nine sites, seven distinct recorded eclipses

| Reported site | Date | Recorded stage/type | Mean profile visible | Earlier full second-sphuṭa visible | Swiss local |
|---|---|---|---|---|---|
| Galápagos Legend | 2005-04-08 | Total | Partial | Partial | Total |
| World Discoverer | 2005-04-08 | Total | Partial | Partial | Total |
| Neuquén | 2020-12-14 | Total | Partial | Partial | Total |
| Exmouth | 2023-04-20 | Total | Partial | Partial | Total |
| Surabaya | 2023-05-05 | Penumbral | Partial umbral | Partial umbral | Penumbral |
| Worth, IL (Hays) | 2025-03-14 | Total | Total | Total | Total |
| Springfield area (Will) | 2025-03-14 | Total | Total | Total | Total |
| Longboat Key (Shanos) | 2026-03-03 | Total | Total | Total | Total |
| Louisville, MS (Teske) | 2026-08-28 | Partial | Partial | Partial | Partial |

Four solar observer checks: even an arbitrary latitude within the frozen inclination cannot reproduce totality at the published time context with the other native quantities held unchanged. Full later profile also fails. Minimum signed totality gaps in degrees (positive = impossible):

| Location | Frozen mean | Full later | Measured duration where available |
|---|---:|---:|---|
| Galápagos Legend | +0.093099 | +0.092053 | 29.5±1 s |
| World Discoverer | +0.185698 | +0.185001 | 33±1 s |
| Neuquén | +0.135769 | +0.130849 | Stage only |
| Exmouth | +0.190432 | +0.189541 | Stage only |

Both native profiles predict zero totality seconds at the two 2005 ship sites; Swiss smooth-disc gives 37.23 and 37.52 seconds, and Swiss official local API rounded contacts give approximately 33 seconds at both. Observed timing/elevation, lunar terrain, model convention and moving ship limitations must not be conflated with a node error. These results do not claim the same reported observed maximum is an exact limb contact. Global classification may be correct while a particular local totality is wrong.

Hays true Moon-node angle at observed U1 is 175.559° native and 175.671° Swiss; nevertheless native U1 is +12.83 min late and Swiss +0.40 min versus reported. At U2, U3, U4, native offsets are +8.43, +1.60, −2.12 min; Swiss +0.017, −0.15, +0.05 min. The physical lunar shadow is observer independent. Even zero latitude at Hays U1 leaves +18.896 yojanas exterior clearance; all other three contacts have four inverse-jyā branches, but U1 has no real branch. The independent half-chord inversion about the inferred U2/U3 midpoint gives both negative radicands (−88.51 and −60.27 arcmin² for mean; −131.52 and −105.33 for full later). No fixed epoch or nodal displacement alone can satisfy all four contacts with unchanged geometry and phase.

Local altitude remains an independent issue: at the Shanos 2026-03-03 11:04 UT stage, observed caption is about 10°, Swiss geometric topocentric 10.22°, native 15.56°. At Hays U1, native 58.24° vs Swiss 49.33° (no independent observed altitude supplied for that instant). These are signs of remaining clock/reference geometry and parallax/distance differences; they do not justify changing the frozen model. The evidence lacks a second independent full lunar limb-contact pair with signed latitude and independently observed eclipse middle; Someśvara's unique observational nodal rate cannot be newly determined from these reports.

## Decision

No production changes to epoch, nodal count, inclination, observer clock or radii. All 1,920 recurrence pairs, six native ṛtus and both ayanas are included; no seasonal formula switch. All previous validation ledger hashes and forecast seal `c7ab02711513aa7ab13006711e31621a6ab640713146b40a1e4cfc0ac16fc4d0` remain unchanged. The next discriminating investigation is fixed-clock local solar longitude/zenith, separate lunar/solar apparent radii and their distance coupling, evaluated at the documented solar sites; do not claim node-only resolution.

The [full reviewed ledger](../evidence/swiss_pata_epoch_full.json) preserves all annual and per-phase state vectors; the [compact reader ledger](../validation/swiss_pata_epoch.json) preserves all annual drift measurements, classification, common-clock angle/rate metrics, observation and residual evidence. Its SHA-256 pointer verifies the complete separate file. This serialization boundary keeps the single-file HTML upload within the transport limit; no numerical result is changed.
