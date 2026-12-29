# Mahābhāskarīya IV–V — true motion, vikṣepa, and eclipses

## Scope, witnesses, and source decisions

Chapter IV has 64 verses in the Shukla numbering and deals with true longitude
and motion; Chapter V (78 verses) applies these quantities to eclipses. This
audit follows both where they concern the requested ten discrepancies. The
baseline is the source-only Kali clock from [the earlier audit](KALI_STATE.md),
not the previous observationally initialized screening experiment. No epoch,
initial state, revolution count, epicycle, inclination, diameter or original
jyā value changes. No surface observer, modern position or fitted bīja enters
any forward calculation. NASA phases and global types are opened only after
the complete native ledger is hashed. Solar types use the existing
site-independent sphere/cone extension of Āryabhaṭīya IV.39–40, **not**
Bhāskara's observer-specific solar procedure.

Read the ancient Sanskrit text in two printed-edition electronic witnesses:
[Shukla edition](https://sa.wikisource.org/wiki/महाभास्करीयम्) (Sanskrit and
English apparatus); [Kuppanna Sastri 1957 edition](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/)
with Govindasvāmin's bhāṣya and Parameśvara's Siddhāntadīpikā.
The web transcription divides material into differently numbered prakaraṇas,
not original adhyāyas; e.g. its 11.63 is IV.64 in the Shukla text. These are
reviewed edition readings, not fresh physical manuscript collation. OCR
imperfections are not used to create numbers. Separate source extracts and
our own translations/interpretations follow.

### Bhāskara I — Chapter IV

* IV.4–6 — **स्वपरिध्याहतेऽशीत्या**: multiply jyā by the tabulated
  epicycle and divide by 80. For the Sun 3/80, Moon 7/80, already encoded
  in Āryabhaṭīya I.10. Read the result as arcminutes (direct bhujāphala),
  subtract in the first anomalistic half and add in the second. Compare
  with the existing inverse-jyā reading rather than silently replacing it.
* IV.9–12 — **यावत्तुल्यो भवेत्कर्णः**: repeat the hypotenuse construction
  until consecutive values agree. IV.19–23 gives the eccentric construction.
  For signed b=J(k), a=J(90°−k), q=3/80 or 7/80, R=3438, the literal
  iterations are K_next=hypot(q b K/R, R+q a K/R) and
  K_next=hypot(b,a+q K), respectively. Use the original jyā table, not a
  modern sine for positions. They agree for exact circular sines; tabular
  linear interpolation does not exactly conserve b²+a²=R². This distinction
  must stay explicit; neither is a new astronomical parameter.
* IV.13 — **स्वेनाविशेषकर्णेन**: multiply mean motion by R and divide by final K.
  This is karṇabhukti. IV.14 uses the current solar jyā difference, and
  IV.15–17 sums the Moon's elapsed jyā segments, subtracting the apsidal
  motion from lunar mean motion first. In the code, signed differences of
  the piecewise interpolant implement the same segment sum including
  crossed quadrants.
* IV.18 — past daily motion is today's longitude minus yesterday's; future
  daily motion is tomorrow's minus today's. Do not mistake the daily
  displacement for an independently calibrated instantaneous velocity.
* IV.7,24,29–30: bhujāntara is a conversion between mean and true solar dawn.
  The signed solar equation of center in arcminutes is converted to time
  by the day/21600 ratio. All mean tracks refer to the same physical instant.
  At explicit fractional Kali day/UT, do not apply that dawn conversion a
  second time. Deśāntara and cara belong to the chosen local clock; neither
  supplies an autonomous geocentric correction.
* IV.31–32,64: for parva tithi, multiply the signed remaining/elapsed arc
  by the relevant motion, divide by relative daily motion. With phase
  residual e=wrap(Moon−Sun−target), step t_next=t−e/(g_M−g_S).
  The target is 0° or 180°, not a NASA reference clock. One step is a
  local interpolation; the repeated evaluation is a numerical control
  that converges to the same modeled phase, not a historically asserted
  new formula or cumulative state alteration.
* IV.35–36 distinguishes vyatīpāta / vaidhṛta (sum of longitudes and declination)
  from parva (difference). A vyatīpāta is not automatically a node crossing.
  IV.37–63 primarily concerns the five star-planets and does not supply
  a new secular Sun–Moon–pāta initialization.

### Govindasvāmin — separate commentary

[Prakaraṇa 08](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/),
lines 22–29: the even-quadrant reverse jyā must be subtracted from R to
recover the ordinary sine; the two signed bhujāphala routes agree. Lines
33–35 identify bhujāntara as a dawn-time adjustment. Lines 44–54 explain
the repeated distance by proportion, and the inverse proportion for motion
(same linear length traversed spans fewer angular minutes on a larger
circle). Lines 54–57 and 125–128 distinguish elapsed and following daily
motion; the elapsed Moon segment uses the mean motion minus ucca motion.
[Prakaraṇa 09](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/09/),
lines 29–40 distinguishes sampling times and tithi interpolation.
[Prakaraṇa 11](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/11/),
lines 29–30 and 52–54 explicitly connects the parva rule with Āryabhaṭīya II.31/32.

### Parameśvara — separate supercommentarial caution

The accompanying Siddhāntadīpikā material in prakaraṇa 08 at the beginning
of IV explicitly notes that longitude, bhujāntara and cara corrections still
leave deviations from observed positions, then quotes additional correction
verses. Those are **not** purely mathematical restatements of the frozen
Kali clock. They are outside this investigation: no observational corrections
or new rates are applied. In the commentarial material on true daily motion
(lines 49–57) the karṇa-based rate is recognized as a local approximation;
the elapsed increment and the following increment must remain distinct.
The exposition accompanying V.30–31 in prakaraṇas 12–13 distinguishes
computationally convenient nati from the more exact iterative nati.
The solar lambana and nati involve local horizon/zenith — not independent
global eclipse-state changes. The text additionally notes correction by
comparison with what is seen; that is not permission to retune constants
under the present freeze.

## Chapter V continuation — genuine distance-dependent vikṣepa

[V.30–31](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/12/)
reads **ज्यां खसप्ताश्विभिः क्षुण्णां कलाकर्णेन संहरेत्**:
multiply the jyā of the Moon minus its node by 270 and divide by the lunar
karṇa in arcminutes. Govindasvāmin (lines 74–76) derives this by two
proportions whose common R cancels; the supercommentary in
[prakaraṇa 13, lines 84–88](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/13/)
discusses the eccentric-plane quantity and its angular conversion. Retain
the signed argument u=λ_M−pāta.

    β_MB (arcmin) = 270 J(u)/K_M
    β_fixed (deg) = arc(J(4.5°) J(u)/R)

At K_M=R, 270/R=15/191, exactly the ratio in V.14–16. This is an
important connection: distances are not extraneous to vikṣepa. In the
small-angle linear projection, if d_M=d̄_M K_M/R,

    d_M β_MB(rad) = d̄_M (270 arcmin in radians) J(u)/R.

Karṇa cancels analytically. Thus the transverse linear height in the
source approximation is governed by nodal argument rather than the
apparent angular latitude amplitude. This is not an assertion that the
exact spatial height d_M sin β, orbital inclination, or eclipse shadow
margin is invariant with distance. The actual audit uses the spatial cone
with β_MB, not the linear-height approximation to classify solar eclipses.

Across the 148 phases the maximum difference from fixed inverse latitude
is 23.551653 arcmin, and cancellation closes to 9.1e−13 yojana as a
numerical check. At some phases it improves a gap, at others worsens it.

## Disc diameter and shadow

V.2–5 gives rounded mean distances 459585 (Sun) and 34377 (Moon) yojanas.
The original frozen radii from I.6 and II.10 are 459585.370512 and
34377.387319; the rounded numbers are consistent. Retain the exact existing
ratios, not replacement distances. Diameters 4410, 315 and 1050 yojanas
(Sun, Moon, Earth) agree with Āryabhaṭīya I.7. V.5 angular diameters
are R times physical diameter / true yojana distance.

V.6–7 gives a speed-based angular shortcut. If g_S, g_M are
karṇabhukti in arcminutes per day, the angular diameters in arcminutes
are:

    D_S = (5/9) g_S (1+1/240)
    D_M = (1/25) g_M (1−1/240)
    D_shadow = g_M (1/10+1/960).

The 1/240 factors are quarter of the first result **in arcseconds**
converted to arcminutes; the shadow's 1/16 of lunar motion is also
in arcseconds. These are transmitted approximations, not adjusted
physical diameters. Govindasvāmin explicitly distinguishes the shadow
from a material Rāhu. The shortcut shadow uses only lunar motion
and omits the dependence on solar distance.

V.71–73 and Govindasvāmin (prakaraṇa 13, 183–195) recover the lamp/shadow
similar-triangle geometry already in Āryabhaṭīya IV.39–40:
L=d_S D_E/(D_S,physical−D_E);
shadow diameter=D_E(L−d_M)/L; multiply by R/d_M to obtain minutes.
The shortcut and full triangle differ by up to 3.122263 arcmin at the
148 modeled phases. They are tested separately, never selected by case.

V.74–76 and Govindasvāmin (prakaraṇa 13, 195–200) offer a simpler lunar
calculation without ten observer jyās: recompute lunar latitude at first
and last contact and repeat half-duration. The audit implements the
source local chord iteration with phase node, distance, diameters and
daily motions held fixed as an explicit interpolation approximation; a
separate search recomputes the moving native position and dimensions.
The literal iteration cannot begin when the initial chord radicand is
negative. No clipping or fictitious contact is used. Twelve combinations
of latitude, diameter and motion generate 3,552 endpoint checks (74 lunar
phases × 2 boundaries × 2 endpoints × 12). 264 converge, 3,288 have no
initial chord; all convergent pairs are compared with moving-chord
durations. Max native-to-native duration difference 2.470 min; with
karṇabhukti max 1.027 min. This is internal method comparison, not
NASA contact timing accuracy.

## Full reproducible loop

4 longitude/distance routes (direct inverse-jyā; IV.4–6 raw jyā using
eccentric K; IV.19–23 eccentric inversion, including the corrected quadrant;
IV.4–6 raw jyā using literal IV.9–12 epicycle K)
× 2 latitude routes (fixed inverse, true-distance)
× 3 geometry routes (native cone, V.71–76 angular chord, V.6–7
shortcut angular chord) = 24 profiles. For solar phases the three
geometry routes intentionally share the existing cone: only lunar angular
chords are location-free V.74–76 procedures. These are all disclosed
sensitivity combinations, not 24 independent astronomical theories.
No profile or parameter is selected according to NASA labels.

At each phase, test 3 motion methods from both adjacent mean Kali dawns
for each longitudinal route: 3,552 parva iterations. Largest one-step
error 30.873 min; largest converged difference from the bracketed root
0.000021 s; max 7 iterations. The eccentric karṇa iteration agrees with
the prior analytic positive root within 6.6e−11 arcmin; literal epicycle
vs eccentric differs by up to 1.742714 arcmin due to table closure.
All phase and geometry predictions precede opening the NASA catalogue.

| Period | Native phases | Match incl. no-eclipse | Miss | Extra | Type mismatch |
|---|---:|---:|---:|---:|---:|
| 2021–22 | 49 | 40 | 4 | 2 | 3 |
| 2023–24 | 50 | 41 | 2 | 3 | 4 |
| 2025–26 | 49 | 39 | 4 | 2 | 4 |
| All | 148 | 120 | 10 | 7 | 11 |

All 24 profiles yield exactly the same class for every phase. 3,552
classification predictions; 0 improvements, 0 regressions. All 148 modeled
phase clocks still lead NASA; across profiles MAE 219.0265–219.0734 min.
The maximum shift relative to baseline in any profile is 4.265687 min.
The 2025–26 ten cases therefore remain open. Match counts include controls;
none of the eight actual 2025–26 eclipse *types* match in this Kali-only
baseline. Penumbral-only lunar eclipses are outside the umbral scope.

| Case | NASA → native | Boundary | Baseline gap (yojana) | IV jyā + V distance gap (yojana) |
|---|---|---|---:|---:|
| LE09706 | total → none | outer | +94.458 | +58.864 |
| SE09563 | partial → total | umbra | −387.530 | −377.067 |
| LE09707 | total → none | outer | +8.561 | +22.753 |
| SE09564 | partial → annular | antumbra | −443.209 | −446.343 |
| SE09565 | annular → none | penumbra | +146.167 | +119.222 |
| LE09708 | total → partial | inner | +0.896 | +5.043 |
| 2026-03-19 | none → partial | penumbra | −317.318 | −309.975 |
| SE09566 | total → none | penumbra | +62.734 | +125.255 |
| LE09709 | partial → total | inner | −24.742 | −34.961 |
| 2026-09-11 | none → total | umbra | −43.475 | −24.096 |

Negative gap means intersection; positive means clearance. The two extras
and four type mismatches are not rounded away. A noteworthy case,
LE09708, actually moves *away* from totality under V.30; 5.043398
yojana inner gap vs 0.896342. The full angular chord gives +0.511336′
and the shortcut chord +0.466′ for the same jyā/distance profile. The
small difference cannot be promoted to totality. The literal
karṇabhukti correction and the tithi iteration correct computational
procedure but cannot create a multi-hour secular phase shift or reset
the lunar node. Historical observations and explicit bījas are an alternate
research path only if the user allows relaxing the frozen constraints.
No claim is made that every conceivable historical method has been exhausted.

## Reproduction and diagnostics

`python mahabhaskariya_audit.py > validation/mahabhaskariya.json`
runs every declared profile and iteration before reading NASA reference.
Run `make test`. Runtime JSONL records every karṇa pass, daily-motion
step, source selection, latitude cancellation, chord radicand, phase and
gap, all comparison outcomes and the freeze digest. Logs remain local.
The reviewed records include all-phase class/residual/gap summary, full
detail for each discrepant case, and all rate/contact summaries. Source
texts are cited above; no unsupported manuscript variants are invented.

**Follow-up:** [Śakābda, dhruva and bhujāntara](SAMSKARA_DHRUVA.md)
decodes the quoted Haridatta correction, reconstructs Parameśvara's own
four-body historical checkpoint within its displayed minute precision
without introducing those corrections into the forward model, and
tests the repeated bhujāvivara clock conversion.
