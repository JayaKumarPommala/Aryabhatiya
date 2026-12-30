# Pāta and mandocca revolution rules — lunar shadow recurrence

[Commentaries](../index.html#commentary-pipeline) · [Audit](../lunar_revolution_audit.py) · [Reviewed JSON](../validation/lunar_revolution.json) · [NASA reference extract](../evidence/nasa_lunar_recurrence.csv)

## Scope and result

No astronomical constant, epoch, baseline kernel, inherited historical
correction, or existing geometry is changed. The strict source profile
and the later historical combined profile remain distinct. No observer,
modern planetary position, fitted parameter, or new predictive formula
is used. The comparison uses 74 native 2021–26 lunar oppositions and
the corresponding 74 oppositions one derived recurrence earlier and
later. The future NASA catalogue is a prediction, not observation.
The four anchor discrepancies persist; the original 144/148 combined
solar/lunar classification result is unchanged.

## Sanskrit source and independent count construction

The source count ledger is digest-checked against Bhāskara's explicit
numerals in the cached GRETIL critical-edition transcription.
No fresh manuscript collation is claimed.

* [I.4, Bhāskara I](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm),
  *yaḥ eva karaṇāgatapātaḥ candramasi kṣipyate*. The positive
  accumulated retrograde arc can be added directly to the corrected Moon,
  or converted to the eastward node and subtracted. The two routes are
  equivalent. I.5 gives three signs for mandocca and six for pāta if
  counting from Kali, as also derived from three equal yuga quarters.
* III.3, *bhagaṇāḥ dvayoḥ dvayoḥ ye viśeṣaśeṣāḥ yuge dviyogāḥ te*:
  the difference of the two revolution counts provides their pair
  conjunction count in a yuga. Bhāskara explicitly describes applying
  the remainder to get the relative signs and adding it to the slower
  track to reconstruct the faster one. His two-rider illustration is
  for mean uniform motion, not true eccentric motion.
* IV.3 requires the corrected lunar longitude for latitude; IV.39–42
  supplies the shadow taper from true distances, and the outer/inner
  contact chords. The earlier [shadow witness audit](GOLA.md) keeps
  the inconsistent example numeral separate from the consistent verse
  arithmetic. The source does not explicitly give a separate penumbral
  category. The historical penumbra/finite-cone category is an extension.

Write S=4,320,000, M=57,753,336, A=488,219 and P=−232,226 signed
revolutions, D=1,577,917,500 civil days. At fractional Kali day t
let z=t/D+3/4. Calculate the mean angles independently from the relative
count remainders (degrees):

    Sun = 360 frac(z S)
    Moon − Sun = 360 frac(z (M−S))
    Moon − mandocca = 360 frac(z (M−A))
    Moon − pāta = 360 frac(z (M−P))
    retrograde arc = 360 frac(z (−P))
    eastward pāta = −retrograde arc (mod 360°)

The historic combined variant applies the **differences of the same
existing annual terms** to the relative angles, without changing
their values or calendar rule. Then it passes its reconstructed mean
state through the exact same frozen manda, karṇa, projection and
shadow algorithms. The independent pair clock solves its own
opposition; all 222 phase roots agree at represented precision.
At each of 666 moving edge minima the two routes yield max:

| Check | Maximum absolute difference |
|---|---:|
| Mean/true longitude and anomaly | 1.137e−13° |
| Add/subtract pāta argument | 1.137e−13° |
| First solar/lunar distance | 2.183e−11 yojana |
| Signed moving-cone margin | 5.344e−12 yojana |
| IV.40 taper vs exact algebraic subtraction | 2.274e−13 yojana |

The taper check uses W=D_E−(D_S−D_E) K_M/K_S, the same arithmetic
as IV.39–40. The strict original profile also reconstructs its
mean/true states via the pair counts at both umbral minima.
This rules out a missing quarter, retrograde sign, double correction,
relative-count subtraction or shadow taper arithmetic error in these
paths, not every possible source-model deficiency.

## Derive a near-recurrence without fixing a cycle in advance

N=M−S=53,433,336 mean lunar months per yuga. III.3 gives
D/N for a mean lunation; D/(M−P) for the draconic month;
D/(M−A) for the anomalistic month. At an integer number j of mean
lunations the Sun−node and lunar-anomaly increments are

    Δu = 360 j (S−P)/N
    Δa = 360 j (M−A)/N.

For a diagnostic finite search of 360 lunations (30 mean lunar years),
use the maximal absolute wrapped residual of Δu modulo 180°
(node-axis symmetry) and Δa modulo 360° (distance symmetry).
This is a declared mathematical comparison of two angles, not a rule
ascribed to Āryabhaṭa. Every strict record in the finite scan is logged.

| Record (lunations) | Node-axis residual ° | Anomaly residual ° | Max absolute ° |
|---:|---:|---:|---:|
| 1 | +30.670018 | +25.816115 | 30.670018 |
| 29 | −10.569487 | +28.667342 | 28.667342 |
| 41 | −2.529275 | −21.539275 | 21.539275 |
| 70 | −13.098762 | +7.128067 | 13.098762 |
| 153 | +12.512706 | −10.134368 | 12.512706 |
| 223 | −0.586057 | −3.006301 | 3.006301 |

The finite scan independently selects 223 lunations = 6585.319743
days, with mean solar displacement +10.509969°. It is the familiar
near-cycle, not exact repetition and not an assertion that III.3
names a Saros. For exact repetition solve the congruences
N divides 2j(S−P) and N divides j(M−A). Their least positive
solutions individually are 430,914 and 53,433,336 lunations.
The LCM is **53,433,336 lunations = 1,577,917,500 civil days**,
the full frozen yuga. A short-cycle reset of the node or apsis would
therefore violate the source count arithmetic.

For each actual phase pair explicitly include the difference between
its physical phase interval and the mean 223-lunation interval,
and the inherited annual corrections at the two instants. These
corrected relative changes close at 2.502e−12°. The 12 source states
in the four problem families are recomputed, not copied from a
previous eclipse.

## Three-cycle transfer, all phases including no-eclipse controls

The checked-in [NASA catalogue extract](../evidence/nasa_lunar_recurrence.csv)
contains the 36 lunar eclipses in these three windows. Data were
transcribed from [NASA's 2001–2100 catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html),
catalogue rows 09657–09668, 09698–09709, and 09739–09750.
Match same event within one civil day of the native predicted
opposition after converting catalogue TD to UT by its own ΔT.
One-to-one matches consume all 36 rows. The anchor also reproduces
all 74 earlier labels and all signed minima. Greatest eclipse and
opposition are distinct instants; no timing residual is inferred from
their difference in these additional windows.

| Window | Historical extended full class | Historical literal umbral only | Strict source umbral only | Extra / miss / wrong type |
|---|---:|---:|---:|---:|
| 2003–08 | 70/74 | 73/74 | 63/74 | 3 / 0 / 1 |
| 2021–26 | 70/74 | 73/74 | 61/74 | 3 / 0 / 1 |
| 2039–44 (calculated reference) | 72/74 | 73/74 | 62/74 | 1 / 0 / 1 |

Total historical extended: **212/222**. A narrower umbral-only
comparison collapses penumbral and none; it does not repair false
penumbral events. The past window's type disagreement is LE09658
(2003-11-09 total versus partial); the future reference disagreement
is LE09746 (2042-09-29 penumbral versus partial). These remain
recorded rather than selected away.

## The four anchor families

Moving minimum relevant-edge gaps, yojanas (negative = overlap):

| Anchor | Relevant edge | Prior phase / gap | Anchor / gap | Future phase / gap |
|---|---|---|---|---|
| 2023-04-06 | Penumbra | 2005-03-25 / −29.750 | −4.939 | 2041-04-16 / +23.051 |
| 2023-05-05 LE09702 | Umbra | 2005-04-24 / +6.338 | −20.616 | 2041-05-16 / −51.060 |
| 2023-09-29 | Penumbra | 2005-09-18 / −25.405 | −6.237 | 2041-10-09 / +9.768 |
| 2024-10-17 | Penumbra | 2006-10-07 / −40.249 | −57.493 | 2042-10-28 / −71.721 |

The first and third false penumbral families clear the boundary
in the later native cycle, whereas October's overlap grows. All
three dates in each false-penumbral family have no listed NASA
eclipse, including the future comparison. A one-direction shift
or cycle rebasing cannot be taken as a supported remedy for this
mixed pattern. At LE09702 the correctly predicted prior penumbral
class switches to partial **one cycle too early** in this profile.

### Saros 141 magnitude trend

Use the signed cone clearance -gap divided by the unchanged native Moon
diameter to express the margin in lunar diameters. This normal-distance
diagnostic is comparable in threshold/sign but is not exactly the
[NASA greatest-eclipse magnitude definition](https://eclipse.gsfc.nasa.gov/LEcat5/LEcatkey.html).
NASA also uses its own [shadow enlargement convention](https://eclipse.gsfc.nasa.gov/LEcat5/shadow.html).
Neither is applied to the native geometry.

| Case | NASA type | Historical type | NASA umbral magnitude | Native normalized clearance | Difference |
|---|---|---|---:|---:|---:|
| LE09661 2005-04-24 | Penumbral | Penumbral | −0.1436 | −0.020122 | +0.123478 |
| LE09702 2023-05-05 | Penumbral | Partial | −0.0457 | +0.065448 | +0.111148 |
| LE09743 2041-05-16 | Partial | Partial | +0.0645 | +0.162096 | +0.097596 |

NASA magnitude trends toward greater immersion; the model follows
the trend but overestimates threshold penetration. Across 12 events
in every window the mean descriptive umbral difference is
+0.032474, +0.033272, +0.033838 lunar diameters; penumbral differences
are +0.060248, +0.061119, +0.061775. Individual differences are
signed and mixed, so neither mean is a constant to subtract.
This is a reference diagnosis, not a fit, and cannot uniquely assign
the magnitude difference to apsis, node, inclination or geometry.

In the native Saros 141 transfers the corrected first node argument
changes −0.654501°, then −0.722656°, and shadow diameter changes
−0.325124, then −0.518387 yojana. The umbral margins move −26.954620
and −30.444033 yojana. Geometry changes continuously with those
source states, rather than repeating unchanged each cycle.

## Reproduce and disposition

    python lunar_revolution_audit.py > validation/lunar_revolution.json
    python -m unittest discover -s tests -p test_lunar_revolution.py -v

The diagnostic run logs source exact count/period and every finite
recurrence record, each independent phase and state reconstruction,
moving edge minima and contacts, relative-count closure, full shadow
terms, native ledger hash, then the separate NASA comparison.
The magnitude summary is reproduced from the frozen ledger after
its hash is verified. Raw JSONL remains private and local.
The four remaining anchor cases are not resolved by these equivalent
source revolution forms. IV.48's historical observational
re-estimation cannot supply new state or rates under the user’s
constraints. No rate or magnitude correction is installed.
