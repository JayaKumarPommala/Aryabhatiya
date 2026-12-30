# Remaining eclipse timing, duration and type — reverse audit

[Commentaries](../index.html#commentary-eclipseresidual) · [Prediction and inverse audit](../eclipse_residual_audit.py) · [Reviewed results](../validation/eclipse_residual.json) · [Reference-only catalogue and contacts](../evidence/nasa_eclipse_residual_contacts.json)

## Scope and source readings

Both strict ABH_ROOT (original constants and arithmetic) and the previous
Parameśvara/full profile remain byte-for-byte unchanged. The latter uses
later historical saṃskāras that change effective mean longitude and rates;
these are not modern fits or pure ABH_ROOT. All 148 half-lunations
(2021–26), including non-eclipse control dates, are evaluated with eleven
predeclared profiles. The full native ledger of 1,628 searches is hashed
before reading any NASA reference or previous validation results. Only
reviewed compact values, not local runtime logs, are in the HTML.

The following are printed-edition electronic readings, not a new physical
manuscript collation:

* [Āryabhaṭīya IV.37–42 and Someśvara](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm):
  *bhūchāyāṃ pakṣānte*, *tadādhikonaṃ grahaṇamadhyam* — at the
  end of a half-month the Moon enters Earth's shadow; the eclipse middle
  need not be exact opposition. IV.39–40 construction tapers the shadow
  by similar triangles. IV.41–42 subtract latitude squared and repeat
  contacts. The preceding audit verifies Someśvara's *yāvat aviśeṣam*.
  These passages establish umbral geometry, not an explicit separate
  penumbral classification or a hybrid surface-track algorithm.
* [Mahābhāskarīya IV.4–6, IV.9–12, Govindasvāmin](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/):
  स्वपरिध्याहतेऽशीत्या and यावत्तुल्यो भवेत्कर्णः — direct
  bhujāphala in arcminutes and iterative epicycle hypotenuse. These
  variants are independently reapplied to the corrected historical mean
  state, one variant at a time; no replacement revolution count.
* [Mahābhāskarīya V.6–7, Govindasvāmin, prakaraṇa 13 lines 31–35](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/13/):
  चन्द्रभोगदशांशः षोडशांशविलिप्तिकायुक्तः — shadow angular
  diameter from lunar karṇabhukti in arcminutes, one tenth plus
  one sixteenth in arcseconds. The Moon-disc rule uses one twenty-fifth
  minus a quarter of that result in arcseconds. The commentary interprets
  Rāhu here as Earth's shadow. V.14–16's latitude rule, previously
  documented in [MB IV–V](MAHABHASKARIYA_IV_V.md), uses lunar karṇa.
* [Tantrasaṅgraha IV.12–17, VIII.1–7, Laghuvivṛti](EVECTION.md):
  second distance and first true longitude for the node; lunar
  visibility and rate transfer. The historically later geometry is
  held fixed apart from explicitly identified source variants.
* [Nīlakaṇṭha, Golapāda IV.44 / Grahaṇanirṇaya](GRAHANANIRNAYA.md):
  the quadrant-signed midpoint rule is replayed on the corrected state.
  This is a literal-reading diagnostic, not a change of clock origin.

## 1. Finite-sphere extension; hybrid proven rather than relabelled

For fixed physical source and occulter radii R_s and R_o, separation d,
the straight tangent of IV.39–40 has slope (R_s−R_o)/d. The opposite
side ray uses (R_s+R_o)/d and produces the diverging penumbra. This second
ray construction and its classification are **geometric extensions**;
no Sanskrit penumbral formula established. Exact common tangent to the
two circles uses q=(R_s±R_o)/d, intercept R_o/sqrt(1−q²) and slope
q/sqrt(1−q²); the apex is unchanged. Embed the same source computed
longitudes and latitudes in space. Search moving cone contacts throughout
a bracket ±0.35 days; no observer coordinate or Earth rotation input.
For the solar central line the near surface is

    x_near = x − sqrt(R_E²−h²), h ≤ R_E
    z = x_near − apex.

Negative z is on the umbral side, positive on the antumbral side. Only
a sign change over the connected central-axis interval proves a central
hybrid; mere intersection of two solid cones is not enough for this
test. On SE09559 (2023-04-20) the signed range −358.264 to +166.513
yojanas and two bracketed crossings prove annular–total–annular on the
surface, without determining geographical path or local contacts.
Numerical proof is of the native predicted geometry, not exact NASA
transition times. The former "both" category now has a separately
verified hybrid explanation. The hybrid-only comparison is deliberately
still umbral-limited; it is not a complete five-category ephemeris.

| Profile | Recent 2025–26 | All 2021–26 | Repairs / regressions vs prior |
|---|---:|---:|---:|
| Previous historical profile | 49/49 | 145/148 | 0 / 0 |
| Hybrid-only extension | 49/49 | 146/148 | 1 / 0 |
| Penumbra + hybrid, straight | 49/49 | 144/148 | 2 / 3 |
| Penumbra + hybrid, true tangents | 49/49 | 144/148 | 2 / 3 |
| Raw jyā | 49/49 | 144/148 | 2 / 3 |
| Raw jyā + epicycle karṇa | 49/49 | 144/148 | 2 / 3 |
| Literal latitude | 48/49 | 143/148 | 2 / 4 |
| Strict root finite geometry | 37/49 | 116/148 | 0 / 29 |
| MB V.14–16 latitude transfer | 49/49 | 142/148 | 1 / 4 |
| MB V.6–7 diameter shortcut | 49/49 | 143/148 | 2 / 4 |
| MB latitude + shortcut | 49/49 | 141/148 | 1 / 5 |

Every profile is retained. The finite tangent profile recovers LE09704
(2024-03-25 penumbral; 287.265 min vs 279.1) but predicts LE09702
(2023-05-05 penumbral) as a partial umbral event lasting 59.372 min.
Three extra penumbral predictions (2023-04-06, 2023-09-29, 2024-10-17)
have signed clearances at the native minimum axis of −5.518, −6.730 and
−57.972 yojanas, respectively. The intended catalogue class is none.
LE09702's umbral signed clearance is −21.024 yojanas. A mere taxonomy
addition cannot fix these physical margins; hiding faint penumbral
predictions selectively would be fitting. Literal MB latitude can remove
two of these extras but generates other errors. No global penumbral
profile has been validated for promotion.

## 2. Width correction by source karṇabhukti

For the MB V.6–7 shortcut, use the already-computed second distance M
from TS, the frozen mean radius M0, and mean lunar rate n:

    g = (60 n) M0/M                     arcmin/day
    D_M = (g/25)(1−1/240)              arcmin
    D_U = g(1/10+1/960)                arcmin

The 1/240 and 1/960 terms are seconds converted to minutes, not
calibration. Use the existing spherical chord at each instant for lunar
umbral contact and totality, solve both endpoints. This is an
alternative transmitted **angular diameter** approximation, never a
replacement of physical radii. Finite penumbra stays physical.
MB V.14–16 provides the distinct latitude transfer
β_first = 270 J(u)/K_first arcmin; after TS VIII.6–7 ratio M_first/M_second
this equals β = 270 J(u)/K_second arcmin. Both are tested separately and
jointly; multiplication does not create a new inclination constant.

| Recent lunar | Earlier umbral min | MB shortcut | NASA | Earlier total min | MB shortcut | NASA |
|---|---:|---:|---:|---:|---:|---:|
| LE09706 Mar 2025 | 201.397 | 208.377 | 218.3 | 56.245 | 66.238 | 65.4 |
| LE09707 Sep 2025 | 214.030 | 210.060 | 209.4 | 81.655 | 77.076 | 82.1 |
| LE09708 Mar 2026 | 201.946 | 203.284 | 207.2 | 51.285 | 53.591 | 58.3 |
| LE09709 Aug 2026 | 192.568 | 194.327 | 198.1 | 0.000 | 0.000 | 0.0 |

Recent umbral-duration MAE 8.080 → 4.568 min, totality-duration MAE
4.154 → 2.643 min (including the partial eclipse's zero totality).
MB latitude alone gives 7.099 and 3.173 min respectively; both together
give 3.601 and 4.159. No single variant wins every case. March 2025
totality is near the reference, but September 2025 worsens and LE09699
2021-11-19 changes from partial to total with the shortcut. Thus this is
a separately selectable source sensitivity, not a universal fix.
For exact tangent alone the umbral/totality MAE barely changes (8.079,
4.153); geometry precision cannot explain large width errors.

The four NASA [individual eclipse plots](../evidence/nasa_eclipse_residual_contacts.json)
report measured-model angular radii (their calculated ephemeris, Danjon
rule). Compare at the respective greatest times, not at an identical
instant. For March 2025 native lunar/umbra radii 14.117′/34.290′ vs
NASA 14.880′/39.222′. For September 2025 native 16.780′/43.591′ vs
16.163′/44.184′. Native umbral radius is too small by 0.593′–4.932′
across the four. The two-chord fixed-speed diagnostic still demands
about +15% radius product for March 2025. These are radius/motion/latitude
residuals; no modern Danjon or atmospheric multiplier is introduced.

## 3. Timing — do not compare unlike events

NASA catalogue greatest is in TD: subtract catalogue ΔT for UT.
NASA phases are UT, rounded to the minute. The four detailed NASA plots
give actual calculated UT P1, U1, U2, U3, U4 and P4 times, **not**
inferred from a duration or assumed symmetric. 22 paired contacts in
2025–26. Compare same type, same clock. Greatest eclipse is the instant
of minimum distance to shadow axis, not necessarily phase or minimum
contact margin. This is location-free for both solar and lunar; local
solar contact time, local magnitude and path are not predicted by this
audit.

| Recent lunar | Phase residual min | Greatest residual min | U1 error min | U4 error min | Midpoint error min |
|---|---:|---:|---:|---:|---:|
| LE09706 | +25.224 | +24.466 | +32.748 | +15.896 | +24.322 |
| LE09707 | +28.649 | +28.232 | +25.855 | +30.486 | +28.171 |
| LE09708 | +25.505 | +26.554 | +28.986 | +23.766 | +26.376 |
| LE09709 | +19.396 | +20.400 | +23.191 | +17.644 | +20.418 |

If e1 and e4 are contact time residuals in minutes, their midpoint
residual is (e1+e4)/2 and width residual e4−e1. This is an algebraic
separation, not a fitted clock translation. All 22 recent paired
contacts are late in the full geometric profile, with MAE 25.255 min.
Recent eclipse greatest MAE 27.484 min (eight solar/lunar reported
events), relative to phase MAE 31.201 min over all 49 phases. These
compare different quantities and denominators. Literal AB IV.44
commentarial midpoint shifts are −0.086 to +0.142 min on the four;
native moving axis shifts −4.180 to +2.926 min. Neither can erase
the phase bias. MB raw jyā raises recent phase MAE to 31.213 min;
its apparent greatest MAE 27.412 min is almost unchanged. Recent phases
range −7.230 to +59.551 min, so even an unrestricted common timestamp
translation has worst-case absolute error at least 33.391 min.
Mean absolute adjacent phase-interval residual is 14.858 min; a uniform
clock shift cannot change it. Nothing is fitted or subtracted from
predictions.

## 4. Reproduction and limits

    python eclipse_residual_audit.py > validation/eclipse_residual.json
    make test

The evidence file references NASA's [lunar catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html),
[solar catalogue](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html),
and four individual NASA diagrams; all 24 catalogue greatests and 12
lunar duration triplets are compared after hashing. NASA Danjon radii
are references only, not model inputs. Two older classes are recovered
in a finite geometry experiment, at the cost of three new false
penumbral events; hybrid verification alone is regression-free.
Width improvements are source-specific and nonuniform. The previously
matched 49/49 recent classifications remain matched with full tangent
and MB shortcut variants, but timings, widths, residual penumbral
classes, literal latitude issue and original strict ABH_ROOT remain
unresolved. No new observation initialization, constants, or observer
locations were applied. Source profile choice not selected event by event.
