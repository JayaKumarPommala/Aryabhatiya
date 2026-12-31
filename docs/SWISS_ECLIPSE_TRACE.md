# Swiss eclipse discrepancy trace · frozen source and forecast

## Scope and reproducibility

This investigation follows [the sealed Kali experiment](SWISS_FULL_SCALE.md).
It retains every native source constant, the original native profile, the Swiss
Kali seed profile, the original historical overlay, and the 365 daily states /
25 phases predicted for 2027. The original compact validation JSON SHA-256 is
`be96fb89711323eaeaa286b2bce838e26d73051813587720b7b2a14e986ff45d`; the
original prediction seal is
`10941b5a4cba0e4fbee7e5e71a8dae971624198d3faf9681d9536ecdc34c7c18`.
No 2027 reference observations are queried. This is a **post-holdout diagnostic
investigation**, not fresh prospective model discovery. Swiss 2.10.04 and the
same twenty hashed Swiss ephemeris files are reused.

Run:
```sh
python swiss_eclipse_trace.py --lib /path/to/libswe.so --ephe /path/to/ephe --out validation/swiss_eclipse_trace.json
python -m unittest discover -s tests -p 'test_swiss_eclipse_trace.py'
```

Input evidence and the original Sanskrit/commentary sections are in the
reader, with verse links. I.3–5 = revolutions and elapsed civil days;
I.6–9 = dimensions, karṇa, vikṣepa and apogees; III.2–5 = season and ayana;
III.10 and IV.48 = dated epoch and observational inverse procedure;
III.17–25 and IV.3 = true corrections and lunar node geometry;
IV.37–44 = obscuration, Earth shadow and chord contacts.
[Source discussion of I.6–9 and IV.39–40](KAKSA_KARNA.md),
[pāta](PATA.md), [Someśvara](SOMESVARA_OBSERVATIONS.md),
[intersection geometry](INTERSECTIONS.md). The historical cone extension is
not a transmitted Sanskrit formula for global solar eclipse types.

## 1. Clock, longitude frame, apsis and node

The fixed epoch is JD 588465.539675926 UT, −3101-02-18 Julian
(3102 BCE), −3101-01-23 proleptic Gregorian, at about 00:57:08 UT.
Do not apply another Ujjain offset or confuse the calendars. The original
reference call uses UT, and Swiss internally applies ΔT; 76,407.61 seconds at
Kali (model-based ancient extrapolation), −1.94 s in 1900, 63.83 s in 2000,
69.14 s on 2026-12-31. The BCE log exposed a Python datetime range error;
the new diagnostic records the ancient epoch by JD, avoiding a spurious date.
No TT correction enters the source revolution clock.

The common rotation −8.879086° cancels from all four independently checked
phase, nodal and solar/lunar manda arguments (numerical zero). A common
origin change cannot fix the eclipse discrepancy. True-position inversion
once at Kali requires mean Sun −0.044398° and mean Moon +1.034169° relative
to their osculating-state seed. Thus merely matching a modern osculating
mean state does not initialize native true longitude exactly. These are
diagnostics, not installed offsets or a replacement epoch.

The old osculating proxies at Kali are node 216.400863°, lunar apsis
132.964539° in the chosen projected reference frame. The projected Swiss
mean points (objects 10 and 12) are 217.573337° and 115.461142°. Rebuild
the node and apsis residual targets using the same 832 historical sample
dates, with the same fit family and selection rule, through 1900 only.
Other tracks retain their old training residuals. A separate alternative
mean-element state clock is trained and sealed before holdout labels are
compared. It is **not** adopted as a source correction or a new 2027 forecast.

## 2. Confirmed research geometry defect

The earlier cone extension tested overlap with the entire Earth sphere.
For an eclipse seen from Earth, a ray intersection on the far side alone
does not establish a visible central type. Keep the same native radii, axis,
slope and apex. At a candidate meridional surface point
`P=(x+R_E cos θ,h+R_E sin θ)` and Sun centre `S=(-d,0)`, require
`(P-C)·(S-P) >= 0`. This restricts the minimization to the sun-facing
spherical arc. Evaluate the endpoints, stationary values and all pairwise
intersections of each affine-trigonometric cone-boundary constraint.
Record the witness, signed margin, contact times and all original source
stages. This implements visibility in the *research* spatial extension
without a new source formula, an observer location, or altered constants.
A Sun-centre horizon condition is an approximation, not a local visibility
prediction. Two false hybrid classifications now become total:
2012-11-13 and 2016-03-09. No new class discrepancies across the 668 phases.
The isolated mean-element candidate additionally changes 2003-11-09 from
partial to total, with inner contact margin changing +0.5755 to −0.0909
yojana. This is a marginal improvement, not proof of an exact source rule.
The candidate phase MAE is slightly worse (12.0287 versus 12.0140 min).

## 3. All-phase and individual-case diagnosis

| Profile | Exact class matches / 668 | False positives | Type mismatches | Missed supported eclipses | Phase MAE min |
|---|---:|---:|---:|---:|---:|
| Original historical overlay (frozen) | 648 | 8 | 12 | 0 | 12.0140 |
| Sun-facing cone extension | 650 | 8 | 10 | 0 | 12.0140 |
| Mean-element candidate + surface restriction | 651 | 8 | 9 | 0 | 12.0287 |

All 20 original cases are traced. Two code-geometry corrections and one
experimental initialization improvement yield three recovered classes;
17 remain. The original forecast remains unchanged. The eight false
positives include seven penumbral-only references; the native umbral cone
does not classify penumbral-only lunar eclipses and they count as unsupported.
All eight have lower absolute native lunar latitude at the Swiss geometric
phase; the source inclination is 4.5° (I.8), versus osculating Swiss ~5.27–5.30°
on the affected phases. Even substituting the true Moon longitude and the
reference node into the source fixed-inclination jyā does not in general
recover the reference latitude. This is a limitation of the frozen state
and orbit description, not evidence of an arithmetic error in the jyā.

The source lunar karṇa / physical-radii ratios differ systematically:
the affected native lunar distances are ~60–72 Earth radii, Swiss ~56–64;
native Sun ~844–903 Earth radii versus Swiss ~23,064–23,780. The source
diameter ratios partially compensate angular radii but not global parallax
and shadow type. A common yojana rescaling cannot change these ratios.
The old oscillating mandocca target has errors of order 20° in some cases;
the alternative mean target is much smoother, but that does not restore
actual anomalistic distance or true lunar latitude. No rate, parameter,
radius or latitude adjustment is justified by these comparisons.

**Counterfactuals, reference-only:** inject exact Swiss true Sun–Moon
angular separation throughout the search interval while retaining all
native distances and radii. Ten of the original 20 cases then match the
supported Swiss class: all eight false positives plus the two solar
geometry corrections. The remaining ten indicate independent distance
and/or contact geometry differences. With actual Swiss vector distances
and modern radii in the isolated spherical cone, 19/20 agree. The final
case, 2015-04-04, is a nearly grazing lunar total: simplified geometric
inner margin +63.80 km, whereas the pinned Swiss apparent-shadow
`swe_lun_eclipse_how` at 12:01 UT returns total (flag 4), umbral magnitude
1.000425. The pinned [swecl.c](https://github.com/aloistr/swisseph/blob/06678c788c5e944fae05c808113d55b88ece3733/swecl.c)
`lun_eclipse_how` enlarges the shadow for atmosphere by 1/50, then applies
the 0.99405 umbral and 0.98813 penumbral factors for NASA convention,
and uses apparent rather than geometric positions. This is a reference
model difference, not a proposed Āryabhaṭīya correction. These counterfactuals
explain the sources of the discrepancies; they are **not predictive fixes**
or permission to introduce modern values into the source engine.

## 4. Diagnostic and seasonal coverage

The structured investigation logs seed, frame arguments, deg/UT/yojana units,
historical fit, sealed candidate predictions, 668 phase residuals, all named
contact minima and ingress/egress with source Sun–Moon–pāta and manda stages,
native six ṛtus, both ayanas, boundary angles, declination direction, and
visibility witnesses. Swiss reference quantities are recorded separately.
1920 recurrence pairs (6, 12, 24 lunations) are logged, including 636
opposite-ayana six-lunation pairs. The reviewed JSON retains all 668
classifications and the full case-wise signed margins; detailed runtime
logs remain local and Git-ignored. No seasonal switch, fitted constants,
or case-by-case modern corrections. See the Commentaries panel for the
case register, residuals and contact metrics.
