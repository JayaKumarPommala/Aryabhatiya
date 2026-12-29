# Śakābda, dhruva and bhujāntara — an exact historical closure

[Commentaries](../index.html#commentary-samskara) · [Audit](../samskara_audit.py) · [Reviewed data](../validation/samskara.json)

## Scope

The previous Mahābhāskarīya IV–V investigation retained ten 2025–26
discrepancies. This run separates later secular corrections from the
ordinary correction of a dawn clock. No change to the engine’s
revolution numbers, phases at Kali zero, jyā table, epicycles, tilt,
diameters, physical distances or epoch; no observer and no modern
planetary state. All 1,480 forward classifications precede both
the historical comparison and opening the NASA reference files.
The documented historical formulas are evaluated **only on their own
historical checkpoint**, not injected into the frozen predictions.

## Distinct source layers

1. **Bhāskara I, MB IV.1,7**: the true-position procedure starts with
   mean Sun, subtraction of ucca and the signed manda correction;
   IV.7 converts solar bhujāphala to elapsed time by proportion.
2. **Govindasvāmin's bhāṣya and the accompanying Siddhāntadīpikā**,
   [prakaraṇa 08, lines 11–14, 80–82](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/):
   even with deśāntara, bhujāvivara and caradala, the lunar/planetary
   positions differ from sight (*dṛṣṭyā bhidyante*). They quote a later
   saṃskāra. The web transcription repeats commentary layers with
   imperfect labels; do not assign every unmarked sentence to one
   author. The source-book attribution of the quoted verse is clearer.
3. **Haridatta, Mahāmārganibandhana**, ascribed in [Indian Astronomy:
   A Source Book, §13.16.1, p.199](https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/ocr/1621529/199):
   *vāgbhāvonāc chakābdād…*, the Śaka-year correction. Shukla's
   [Laghubhāskarīya introduction, pp. ii–iii](https://sa.wikisource.org/wiki/लघुभास्करीयम्)
   records this as a single-manuscript interpolation (MS A, between
   I.17–18), gives the same fractions, and rejects attribution to Bhāskara
   I's root text. It occurs in the MB commentarial material, not a
   new original MB verse.
4. **Parameśvara, Siddhāntadīpikā after MB V.77**,
   [prakaraṇa 13, vv.2–7](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/13/):
   his recorded observations from Śaka 1315 precede his computed times.
   He then modifies the existing corrections, explicitly for agreement
   with observation. See also [Indian Astronomy, §13.16.3](https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/d/doc1621553.html)
   (English cross-check; OCR has errors).
5. **Parameśvara, same excursus vv.87–95**: the four-body checkpoint is
   constructed from past eclipses (*etān atītoparāgān…*). Reconsider
   corrections at later times. See [printed pp.329–332](https://archive.org/details/SsdP_mahabhaskariya-of-bhaskaracharya-with-bhashya-of-govinda-swami-and-siddhanta-dip/page/n470/mode/1up)
   as in the earlier [phase audit](PHASES.md). Cancer and Aquarius
   follow the Sanskrit; do not follow contradictory online OCR translations.
   Mercier, [Meridians of Reference, §4.5](https://doi.org/10.1017/S0252921100105913),
   independently identifies the same dated checkpoint but prints a different
   solar figure; the present comparison uses the Sanskrit 15 arcminutes.
   No new physical-manuscript collation or claim of manuscript unanimity.

## Independent numerical decoding

The quoted corrections employ kāṭapayādi, not Āryabhaṭa's letter
place-value scheme. Read pronounced consonants in each syllable,
conjunct's last vowel-bearing consonant, least significant digit first.

| Word | Consonants | Value |
|---|---|---:|
| vāgbhāva | v, bh, v | 444 |
| dhana | dh, n | 9 |
| śata | ś, t | 65 |
| laya | l, y | 13 |
| manda | m, d | 85 |
| vailakṣya | v, l, y | 134 |
| rāga | r, g | 32 |

Let Y = elapsed Śaka − 444. Haridatta's Sun correction is zero;
Moon, apsis and nodal corrections in arcminutes are
−9Y/85, −65Y/134, −13Y/32. For pāta this is an eastward longitude
correction, **not** an addition to the already negative signed rate.
Parameśvara multiplies Moon by 4/5, apsis by 1, node by 11/12.
The Sanskrit reading *rāhor dvādaśāṃśahīnās tuṅgasya kevalaḥ*
retains eleven twelfths of the node correction, the apsis whole.

This is an affine secular correction to mean longitude, with a nonzero
annual slope and a historical year anchor. Interpreted as rates,
the modifications correspond to −288/17 lunar revolutions,
−6500/67 apsidal revolutions and −3575/48 eastward nodal revolutions
per 4,320,000-year yuga, plus the anchor intercept (multiply
arcmin/year by 4,320,000/21,600 = 200). Thus applying them to forecasts
is effectively changing the frozen mean rates and origin offsets, even
if the integer constants in a source file are left alone. Their use
in a historical reproduction is legitimate; application to our modern
prediction would violate the requested freeze.

## Dated checkpoint: arithmetic reproduction, not observational initialization

The Sanskrit witness specifies ahargaṇa 1,651,700. Native mean solar
elapsed revolutions = 951379200/210389 = 4522.00067494023, so
floor = Kali 4522. The conventional Śaka origin is Kali 3179;
elapsed Śaka 1343 follows arithmetically without minimizing the
historical differences. Native timestamp is 1421-04-07 00:57:08 UT
(proleptic Gregorian; March 29 Julian). The elapsed Śaka 1342 alternative
is retained as a calendar-label sensitivity check. The comparison is
at the integer native day, not at an observer's actual sunrise.
The source values are eclipse-derived mean parameters, not independent
measurements of four bodies at one instant.

| Body | Frozen mean ° | Witness ° | Haridatta correction (′) | Parameśvara correction (′) | Witness − reconstructed (″) |
|---|---:|---:|---:|---:|---:|
| Sun | 0.242978 | 0.250000 | 0 | 0 | +25.277 |
| Moon | 305.364337 | 304.100000 | −95.188235 | −76.150588 | +17.420 |
| Apsis | 107.220627 | 99.950000 | −436.082090 | −436.082090 | −9.330 |
| Node | 149.489272 | 143.916667 | −365.218750 | −334.783854 | +25.653 |

All four are within ±30″, the tolerance corresponding to rounding to
the nearest whole arcminute. The alternate 1342 label yields 3/4, max
38.435″ (apsis). This is a new exact arithmetic connection between
the transmitted corrections and transmitted checkpoint, not
independent validation of eclipse forecasting.

Could the uncorrected residuals instead be a single error in the time
origin? Divide witness minus frozen mean longitude by each signed mean
motion; on the nearest angular branch the equivalent displacements are
+0.007124, −0.095955, −65.273809 and +105.179044 civil days
respectively. They do not share a common displacement; the spread is
170.452853 days. This rejects a small common clock error as explanation
of all four at this checkpoint; it is not a global modular search for
all possible epochs.

Parameśvara's statement that his historical observed eclipse times
preceded his calculated times is **not** a statement that the present
frozen engine must be late. Our calculated 2021–26 phases are early
against NASA. Different corrections, time conventions and historical
observation circumstances must not be conflated.

## The missing aviseṣa of bhujāvivara (MB IV.7)

The explanation in prakaraṇa 08, lines 35–40, says bhujāvivara should
itself be corrected again (*ato'trāviśeṣakarma kāryam*), but the
difference was considered small. It distinguishes the 60 nāḍī
conventional day from rotation of the star circle, and says the
completed-year additions and subtractions balance.

Implement the repeated mean-to-apparent clock coordinate:
let x be the nominal clock, E(t) the signed solar manda in degrees
and V the longitude-to-time divisor. Then
t_next = x + E(t)/V. The source's day/circle proportion gives V=360°/day;
a separate sensitivity route uses V=360N_E/D=360+n_S degrees/day
in view of the source's sidereal-circle discussion. The latter is a
diagnostic reading of the denominator, not a claim to compute
location-dependent sunrise. Both single and repeated evaluation are
tested, applying the same fractional t to *all* tracks. This is a
time-coordinate conversion; if the caller supplies a physical instant,
the coordinate must be inverted, not added a second time as a longitude
correction.

The finite differences in the mapped unit-day length telescope:
sum(s(d+1)−s(d)) = s(end)−s(start), s(d)=t(d)−d.
This identity applies from any start, including Kali zero, with no secular
accumulation of the solar equation of center. Tests over 366 days each,
from three epoch checkpoints and 8 routes (24 loops), close exactly in
the displayed floating arithmetic. Max daily variation 0.147856 min.

Two longitude modes (direct inverse jyā, IV raw jyā) × five clock
modes (mean, single/repeated civil divisor, single/repeated sidereal
divisor), evaluated at 148 independent native phase roots. For each
profile minimize the existing physical cone gaps in the transformed
coordinate. The root is mapped back to physical Kali day and its UT
is compared, not the nominal clock label.

- Maximum nominal vs physical coordinate shift: 8.591752 min.
- Maximum one-pass vs repeated clock-label difference: 0.027218 s.
- Maximum physical root difference from same native longitude mode:
  0 s at the represented precision in these cases.
- Maximum transformed vs original gap difference: 0.000001334 yojana
  (numerical minimizer / floating arithmetic).
- All 1,480 phase classifications preserve baseline.
- Every phase remains early; overall MAE 219.026537–219.027734 min.

| Period | Phases | Match including no eclipse | Miss | Extra | Type |
|---|---:|---:|---:|---:|---:|
| 2021–22 | 49 | 40 | 4 | 2 | 3 |
| 2023–24 | 50 | 41 | 2 | 3 | 4 |
| 2025–26 | 49 | 39 | 4 | 2 | 4 |
| All | 148 | 120 | 10 | 7 | 11 |

Neither bhujāntara iteration nor the known historical secular correction
**as evidence only** resolves the ten modern discrepancy cases. The native
baseline is preserved. No astronomical constants changed; no fit,
observation injection or post-hoc choice of forecast profile.

## Reproduction

`python samskara_audit.py > validation/samskara.json` then `make test`.
The diagnostic logger records every native phase and coordinate iteration,
all geometry minima, each day-length summation, the pre-reference hash,
each historical correction comparison and each NASA reference result.
Raw logs stay local. The reader exports the reviewed JSON and selectable
historical-year and profile/case registers.
