# Local clock, apakrama and lunar eclipse joint constraints

## Scope and frozen source policy
Follow the [observer reconstruction](LUNAR_OBSERVER.md) with the original Āryabhaṭīya and Bhāskara I's commentary. No change to the original constants, geocentric baseline, existing historical combined witness, ephemeris, epoch, observer position, eclipse contact rule, or seasonal definition. ALPO reports and previous NASA classifications are compared only after the native 2023–2026 predictions and reference-free clock checkpoints are hashed. The inversions below diagnose errors; they neither initialize the native system nor produce corrections.

### Source boundaries
Consult the [Sanskrit text and Bhāskara commentary](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm) (the reader's frozen 7,296-line corpus). The exact ranges, cues and excerpt digests are in the reviewed JSON.

| Verse / witness | Sanskrit cue (IAST) | Implemented interpretation |
|---|---|---|
| I.3–5; III.2–5 | ravi-bhū-yogāḥ divasāḥ (III.5 gloss); ṛtutrayam ayanam | Sidereal revolution count equals civil plus solar; fixed native seasons/ayanas remain unchanged. |
| IV.13 and gloss | udayaḥ yaḥ laṅkāyām | Quarter-circle meridians differ by one quarter day at the same instant. |
| IV.14 Bhāskara | deśāntaraphalam apanīyate | East sees sunrise earlier; subtract eastward elapsed fraction when converting local dawn to the reference clock. West is opposite. This is not a second correction at an already specified UTC instant. |
| IV.23–24 | krāntijyā bhujā | Equatorial/day-circle radius follows from the declination triangle. |
| IV.26 | kṣitijyā | Declination and latitude give the displacement of the horizon relative to the equatorial circle. |
| IV.27 | raveḥ lagnasya ca antarakālasādhanam | Use true solar direction and ascensional arcs for time from sunrise, not civil hours treated as apparent solar hours. |
| IV.28 Bhāskara | sūryavat karma kartavyam | The lunar śaṅku is constructed by the same day-circle/horizon method, using the Moon's own daily circle. |
| IV.32 Bhāskara | candrasya vikṣepayutaviyutāḥ | The lunar meridian altitude includes vikṣepa. Test the scalar addition of signed lunar latitude as a separate approximation; do not equate it to the exact tilted-circle rotation. |

### Independent closure of the clocks
Let t be elapsed reference Kali civil days, E the original Earth/sidereal revolutions, S solar revolutions and D=E−S civil days. The modular angle from E is identical to the native mean solar rotation:

    θ = 360 E t/D − 90° + (L − L₀) mod 360°
      = 360 t + λmean(Sun) − 90° + (L − L₀) mod 360°.

With L east longitude and L₀ native Laṅkā longitude, local elapsed day is t+(L−L₀)/360. Converting it back by subtracting the same fraction restores t exactly (rational arithmetic). It does not shift the physical shadow.

Let αS, αM be true equatorial right ascensions from the native obliquity and lunar latitude, Hmean the native mean-Sun hour angle, and EOT = λmean(Sun)−αS (apparent minus mean angular time). Then Htrue=Hmean+EOT, and HMoon=θ−αM=αS+Htrue−αM. Exact sine expressions of the IV.23–28 triangles independently produce the altitude:

    sin(h) = cos(φ) [cos(δ) cos(HMoon) + sin(δ) tan(φ)].

For existing spherical finite-distance parallax, htop=atan2(M sin(h)−RE, M cos(h)), equivalent to the vector result. These are coordinate identities for the existing geometry; no modern empirical parameters. Test native phase, axis minimum, edge minima and contact endpoints at three fixed reference-free sites; then all 50 phases at four actual observer sites. Retain the original combined shadow calculations and seasonal/ayana state, including non-eclipses.

**Result:** 876 native clock checkpoints, 200 site/phase controls, 432 recurrences; maximum closure residual 1.14×10⁻¹³ degrees. All 46/50 historical combined NASA class matches remain as before. Mean/apparent solar clock conversion cannot repair a physical eclipse. Treating mean solar clock as apparent solar clock without conversion is an explicitly invalid control: it makes March altitude look closer by ~3.8–4.1° only because time conventions have been mixed. The independently computed EOT at those timestamps is about −17.56 min; it must not be added a second time. IV.32 scalar latitude addition differs from exact declination by up to 0.3602° over controls and changes the five Shanos altitudes by at most 0.0063°, far too little.

## Joint reversal of actual observed altitudes and stage
The [Shanos report](https://alpo-astronomy.org/content/Eclipse/Reports/2026-03-03/2026-03-03-GrgShns.pdf), figures 1–4, provides UTC captions and approximate elevations; the 11:04 image is a totality stage constraint, not a precision limb timing. For every altitude solve the unchanged, evolving native geometry for an offset in time. Check monotonicity on ±60 min; intersect the individual offset intervals at explicitly assumed ±0.5°, ±1° and ±2° tolerances. These are diagnostic sensitivities, not independently calibrated measurement errors. The exact reported angle inverses are 24.30–26.01 min. At fixed native declination, shifting lunar hour angle requires about +5.9–6.3°; holding hour angle fixed instead requires a lunar declination shift of about −11.45° to −11.99°. Neither is a documented correction or unique explanation; one scalar altitude cannot determine both sky coordinates.

| Assumed elevation tolerance | Common advance for five altitudes (min) | Common physical stage constraints (min) | Joint interval? |
|---|---:|---:|---|
| ±0.5° | 23.717–26.603 | 32.294–78.718 | No |
| ±1° | 21.424–28.909 | 32.294–78.718 | No |
| ±2° | 16.837–33.525 | 32.294–78.718 | Yes, 32.294–33.525 |

Even the prior earliest **visible-cap** onset requires 32.268 min advance relative to the 11:04 caption; at that shifted instant the native topocentric altitude is 8.404°, versus reported 10°. Because the elevations are approximate, this is only a conditional incompatibility at tight tolerances. At ±2° the intervals overlap, so the altitude alone does not prove a precise error partition. Nothing authorizes a uniform shift.

### Three-eclipse consistency
The Hays four UT contacts on 2025-03-14 require advances of 31.220, 27.350, 18.324 and 14.924 minutes; their spread is 16.296 minutes. A uniform offset cannot correct these four contacts simultaneously or change their durations. The Shanos and Teske stage records are inequalities, not precise limb contacts; all eight stage inequalities collectively allow 32.294–40.112 minutes of advance, but that fails the Hays contacts. The August crater immersions cannot be equated to whole-disc contact times. Original three-eclipse disagreement remains, no new correction adopted.

## Seasonal controls (standing)
Native Makara/Karkaṭa boundaries are retained, not Gregorian months or modern tropical solstices. All six ṛtus, both ayanas, every native non-eclipse, 6/12/24-lunation transfers including opposite-ayana cases, and edge minima/contacts are logged. Seasonal EOT varies but algebraic closure holds; no ayana-dependent fix justified. Native oldest-to-current epoch and constant hashes remain unchanged. Reference labels and reports are downstream checks, not prediction inputs.

## Disposition
Ruled out: an arithmetic inconsistency between the original Earth/Sun revolution clock and mean clock, a double longitude shift, omission of the mean/apparent coordinate conversion, and the tested scalar declination approximation as solutions. The existing observer-independent Sun–Moon phase and shadow-contact duration discrepancy remains. The absolute fixed-zodiac orientation relative to an external equatorial reference, time-scale/epoch realization, accumulated orbital phase and relative angular-speed errors cannot uniquely be separated from these approximate reports. Further source-only evidence is required. Do not promote the diagnostic inverse offsets to a predictive correction.

```bash
python lunar_frame_clock_audit.py > /tmp/lunar-frame.json
python -m unittest discover -s tests -p test_lunar_frame_clock.py
```

The reviewed JSON contains the native hash, file digests, exact closure results, all site/phase controls, seasonal groups, transfers, and observed inversion intervals. Raw structured logs remain local per AGENTS.md.
