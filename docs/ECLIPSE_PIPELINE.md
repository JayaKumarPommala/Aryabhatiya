# Eclipse pipeline: source-aligned logging and forensic checks

[Interactive Commentaries](../index.html#commentary-pipeline) · [Reviewed data](../validation/eclipse_pipeline.json)

**Disposition.** Keep both strict ABH_ROOT and the previously reviewed
historical combined profile byte-identical. The combined profile already
includes a historical mean-state correction and later commentarial geometry;
it is not strict Āryabhaṭīya. All NASA data are comparison labels, never
initial conditions or a mechanism for changing the constants.

## 1. Textual boundaries

The [GRETIL composite edition, Shukla 1976](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm)
and [Parameśvara, Bhaṭadīpikā IV, Udaya Narayana Singh 1906](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.4)
are printed electronic witnesses, not a new physical manuscript collation.

- IV.38 (cached lines 6998–7006): the corrected phase near the node
  determines eclipse occurrence; the geometric middle can differ from the
  true phase. Solar local corrections are not used for lunar events.
- IV.39 (7009–7019): shadow length from Earth centre. Parameśvara
  explicitly specifies the centre, not surface. With true Sun distance S
  and the transmitted diameters D_E and D_S, length is S D_E/(D_S−D_E).
- IV.40 (7022–7032): lunar karṇa M determines the cross-section at
  the Moon's circle. D_shadow = D_E(1−M/length). Convert all true
  diameters to angular units using the same R and their own karṇa.
  Do not copy the inconsistent numerical illustration as a new constant.
- IV.41–42 (7035–7059): outer radius sum, inner radius difference;
  half chord squared is radius squared minus vikṣepa squared.
  Someśvara's iteration *yāvat aviśeṣam* recomputes corrected Sun,
  Moon and pāta at each contact. Parameśvara distinguishes lunar
  geocentric calculation from solar contact parallax.
- IV.43–44: obscured diameter and instantaneous obscuration are separate
  from phase time. A distinct penumbral category is not explicitly
  prescribed here. The previous finite-cone penumbral taxonomy remains
  available and is still compared against the full NASA catalogue.

## 2. Logging implemented at actual call boundaries

`calculation_trace.trace_calculations` is an opt-in Python profiler
context: every monitored call and return is counted, with bounded sampled
arguments, locals and returned values. It restores the previous profiler
even on exceptions. C11 internals and C math primitives do not expose
Python frames; the C11 public boundary is logged and independently checked
against the pure Python engine. Python cache hits are not counted as
fresh function executions.

The full eclipse replay monitors 48 distinct Python function frames
(23,897,299 calls, including low-level angle wrapping and jyā evaluations),
and records 846 explicit semantic checkpoints across all 148 phase roots,
greatest, individual boundary minima and contacts. A sample of each
function's actual inputs/results is logged, rather than recording 24
million raw records. Each checkpoint logs:

- exact represented elapsed Kali day, completed śaka year and source terms;
- mean Sun/Moon, mandocca, pāta, anomalies, manda, jyā and corrected karṇa;
- first and second state, lunar longitude, signed nodal argument, latitude
  and distance transfer, shadow diameter and apparent disc diameters;
- finite geometry, signed gaps, phase root, edge minima, and contact roots.

The raw logs stay under `.aryabhatiya/logs/` and are excluded from Git.
Only reviewed numerical witnesses are embedded in the reader. Each
native prediction run is fingerprinted before NASA labels are loaded.
The backend comparison is an independent native-only run. Its results
and all contact-identity checks are included in a combined frozen hash.

## 3. A real diagnostic defect: minimum of a saturated solid distance

At a lunar phase write x for axial distance and h for transverse height,
and let q=(R_S−R_E)/S for umbra, or q=(R_S+R_E)/S for penumbra.
The same tangent-side signed distance used in the prior cone geometry
can be written

    umbral exterior gap = h sqrt(1−q²) + q x − R_E − R_M
    penumbral exterior gap = h sqrt(1−q²) − q x − R_E − R_M

The solid-cone distance returned by the frozen predictor is zero inside
the cone. Its gap therefore saturates at −R_M. A minimizer on a flat
plateau has no unique greatest-penetration instant. The signed expression
removes this reporting ambiguity. It does NOT change the contact inequality
or install a new historical model. Inside-totality margin is already signed.

A separately implemented 65-point bracket/golden-section minimizer and
contact bisection reproduce all 74 lunar phase classifications and all
64 lunar contact roots. Maximum contact difference 0.00006035 s. There
are 20 affected saturated edge minima; the largest minimum-time shift
is 67.012894 minutes. **This is a correction to the diagnostic witness,
not to the native occurrence or actual contact times.** The full previous
baseline was independently replayed for 148 phases, verified against
the previous reviewed phase and edge results, and retained unchanged.

The literal IV.39–42 angular chord was separately re-solved using the
historical combined state's true distances, and once again using strict
ABH_ROOT first distances and inverse jyā. At 56 literal contact roots,
the difference of relative longitude travel squared and the source
chord radicand closes within 0.00003293 arcmin². The root calculation
re-evaluates lunar latitude, distance and diameter at each time; it
does not assert that a numerical root solver is Someśvara's own
iteration algorithm.

## 4. Native Python/C11 parity

All 148 phase checkpoints were directly evaluated with the existing
Python and compiled C11 backends; 74 lunar phases were also passed to
the existing public geocentric eclipse entry point. Solar local
classification is not compared between the global cone and the local
Arya entry point. The strict C11 internal operations are not separately
instrumented: its returned quantities are logged at the public boundary.

| Maximum difference | Value |
|---|---:|
| Sun / Moon / nodes longitude | 0° |
| Latitude | 1.77636e−15° |
| Speed | 0°/day |
| Exact-count independent clock / Python longitude | 1.13687e−13° |
| Matched strict lunar contacts including reported maximum | 0.00004023 s |

Both backends agree on all strict lunar classes, and the independent
strict literal classification agrees with the public engine in all 74.
The discrepancy is not explained by backend arithmetic.

## 5. NASA reference comparison (downstream only)

| Profile / taxonomy | Matches |
|---|---:|
| Frozen combined full solar and lunar | 144/148 |
| Frozen combined 2025–26 | 49/49 |
| Full lunar, frozen or signed-clearance | 70/74 |
| Combined umbral-only | 73/74 |
| Literal IV.39–42 with combined state, umbral-only | 73/74 |
| Strict ABH_ROOT literal, umbral-only | 61/74 |

In the umbral-only comparison, NASA penumbral events and no-eclipse
phases both count as no **umbral** eclipse; the same mapping is applied
to all model and reference classifications. It is a source-scope
diagnostic, not an accuracy improvement or reclassification of NASA.

| UT phase | NASA | Frozen | Relevant independently re-solved gap (yojana) | Native phase minus catalogue phase (min) |
|---|---|---|---:|---:|
| 2023-04-06 | none | penumbral | −4.938522 | +43.309 |
| 2023-05-05 LE09702 | penumbral | partial | −20.616259 | +34.518 |
| 2023-09-29 | none | penumbral | −6.237288 | +39.768 |
| 2024-10-17 | none | penumbral | −57.493016 | +36.950 |

NASA [2023](https://eclipse.gsfc.nasa.gov/OH/OH2023.html),
[2024](https://eclipse.gsfc.nasa.gov/OH/OH2024.html) and the
[2001–2100 lunar catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html)
confirm the four reference outcomes. For LE09702 its tabulated umbral
magnitude is −0.0457, with no umbral contact. The native signed
outer minimum instead gives +20.616259/(2×157.5) = +0.065448 lunar
diameters. Native umbral contact duration is 58.927880 min, while the
literal angular chord produces 58.919611 min. These methods agree
on a false umbral intersection; changing a contact solver does not repair it.

At the native conjunction/opposition phase LE09702 has M=34143.930395
yojana, S=468970.296882 yojana, lunar latitude −54.507650 arcmin and
radii 15.858895 and 40.546979 arcmin. The radius sum exceeds the
absolute latitude by 1.898224 arcmin even at the nominal phase.
At the literal moving minimum its angular overlap is 2.075466 arcmin.
The native source geometry therefore predicts umbral overlap already
before refining contacts. All diagnostic profiles are source-only
or previously approved historical controls; no NASA values were
used to infer or add longitude/latitude corrections.


## 6. Causal isolation of the previously transmitted mean-state terms

The existing [historical correction ledger](REVERSE_SAMSKARA.md) is represented
by the mean Moon, lunar mandocca and pāta terms already encoded in
`reverse_samskara_audit.py`. Their rational values are unchanged.
This audit explicitly removes terms only as causal/negative controls,
not as textual variants. Use every one of the eight subsets on all
74 lunar oppositions; solve phase and moving signed boundaries anew.
No case-specific decision, fitting or reference-state initialization.

| Mask | Terms retained | Full lunar /74 | Repairs | Regressions | Phase MAE min | Umbral /74 |
|---:|---|---:|---:|---:|---:|---:|
| 0 | None | 56 | 2 | 16 | 214.996 | 61 |
| 1 | Mean Moon | 57 | 2 | 15 | 87.674 | 62 |
| 2 | Mandocca | 56 | 2 | 16 | 218.854 | 61 |
| 3 | Mean Moon + mandocca | 57 | 2 | 15 | 31.440 | 61 |
| 4 | Pāta | 71 | 1 | 0 | 215.080 | 73 |
| 5 | Mean Moon + pāta | 71 | 1 | 0 | 87.608 | 73 |
| 6 | Mandocca + pāta | 72 | 2 | 0 | 218.938 | 73 |
| 7 | All three (frozen) | 70 | 0 | 0 | 31.356 | 73 |


Mask 6 removes the mean-Moon term and clears April 6 and September 29,
with no lunar classification regression in this 74-phase comparison.
But phase MAE rises from 31.356 to 218.938 minutes. Mask 5 clears April 6
only and also worsens timing (87.608 min). Neither mask is a transmitted
replacement for the full combination; neither has been validated as an
alternative solar predictor, and neither may be installed merely because
a pair of occurrence labels improves.

For LE09702, removing any subset of the existing three corrections fails
to clear the umbral overlap. The best signed outer clearance is mask 5,
−6.800483 yojana. In the full profile the correction values are
−2.119059° mean Moon, −12.134950° mandocca, −9.316102° pāta; these are
the already-transmitted historical adjustments at that date, not new
constants or fitted offsets. The node term is the dominant leverage:
without it, the phase becomes total in all four masks without pāta;
with it, all four masks remain partial. The two small penumbral errors
are sensitive to mean-Moon state, whereas October 2024 is not cleared
by any subset. This isolates an unresolved source-state/model discrepancy;
it does not establish that one specific transmitted numeral is wrong.

## 7. Reproduction and baseline freeze

    make
    python eclipse_pipeline_audit.py > validation/eclipse_pipeline.json
    python -m unittest discover -s tests -p test_eclipse_pipeline.py -v

The full investigation can also be executed as independent native runs
for the historical pipeline, strict backend trace and historical term
trace. Each is logged and hashed before the downstream comparison; the
combined hash binds all native rows, source contact identities, strict
backend data and term rows. The source counts and the frozen prediction
files are unchanged. This run sampled actual Python calls and explicit
semantic checkpoints; not every individual call's local variables were
published. The historical correction term subsets are diagnostic only.
No final eclipse discrepancy is claimed fixed in the full NASA taxonomy.
