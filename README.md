# Āryabhaṭīya astronomical engine

This standalone package implements the ABH_ROOT historical longitude profile of the ICRE V5.8.5 archive. It runs offline with Python 3.10 or newer. A C11 implementation is included for native use. The Python path needs only the standard library.

## Commentaries

[Lunar gati and four-contact constraints](docs/LUNAR_GATI.md): independently trace the native relative motion and moving shadow; IV.41–42 chord iteration and conditional dual-duration inverse; no rate or constant change.

[Observer-specific lunar reconstruction](docs/LUNAR_OBSERVER.md): four recorded sites, three eclipses, local horizon and visible-cap contact geometry, and independent altitude constraints; geocentric baseline frozen.
[Local clock and apakrama joint constraints](docs/LUNAR_FRAME_CLOCK.md): independently close sidereal/mean/apparent clocks and test the common time-offset interval against the reported elevations and contacts; no predictive correction.

[Reverse engineering recorded lunar contacts](docs/LUNAR_OBSERVED_PHASE.md): independently reported 2025 limb contacts isolate both midpoint and duration errors, and native phase/chord inverses bound the 2026 observations. All six profiles replayed without changing baseline or constants.

[Recent recorded lunar eclipses](docs/RECENT_LUNAR_OBSERVATIONS.md): all eight 2023–26 events corroborated by post-event observations; 7/8 types and 46/50 phases, exact observation-stage constraints reveal persistent late contacts. No constants or baseline changes.

[Lunar contact reverse engineering](docs/LUNAR_INVERSE_GEOMETRY.md): exact solar and lunar distance inverses, independent normal-clearance interval controls, full-century literal umbral replay, and reference-only LE09702 clearance partition. No change to baseline or constants.

[Kakṣā and yojana-karṇa](docs/KAKSA_KARNA.md): I.6–9 and IV.39–40 original circumference/radius and shadow arithmetic, all 1,237 lunar phases replayed with source-example integer mean radii. Constants and baseline unchanged.

[Native lunar shadow-axis and radius budget](docs/LUNAR_AXIS_BUDGET.md): all 1,237 native axis minima, 228 NASA gamma comparisons; shadow radius term dominates mean center term in every season for both shadows. Native paired-radius midpoint 1.074530 vs reference-derived 1.012605 Earth radii; first / second karṇa and tangent / literal differences are small. No prediction changed.

[Continuous century lunar seasonal migration](docs/LUNAR_SEASON_MIGRATION.md): 1,170/1,237 class matches against 228 NASA events, no missed events; 67 discrepancies across six native ṛtus, all within the existing descriptive contact-proximity band. 2001–26 and future catalogue predictions separated. No original constant or baseline change.

**Frozen seasonal and ayana audit.** [Seasonal recurrence controls](index.html#commentary-seasonclock) and [pipeline diagnostics](index.html#commentary-pipeline) record 222 native lunar phases: all ten mismatches occur in Vasanta or Śarad, with 146 other phases matching. Every subsequent eclipse investigation must log native seasons and ayana, their boundaries and Sun–Moon–pāta state, without seasonal tuning. [Source ledger](docs/LUNAR_SEASONAL.md).

[All findings](index.html#commentaries) indexes 440 findings linked across 121 verses. Filter by chapter or evidence type and export matching records with source ranges. The [verse index](index.html#commentary-index) opens the original IAST or generated Devanagari beside each English study reading. Direct links use `#c2.5` for a commentary and `#v2.5` for the root verse. The [epoch evidence](index.html#commentary-epoch), [numerical checks](index.html#commentary-checks) and [open questions](index.html#commentary-issues) keep external evidence and software choices distinct from the Sanskrit. II.5 and IV.40 retain the electronic readings even where recomputation differs.

The [22 reviews](index.html#commentary-issues) contain 18 decisions on the cited readings or computations, two conditional chronological inferences and two open textual questions. V04 [decodes the five lunar records](docs/EPOCH.md#the-night-ending-at-sunrise) and tests both adjacent nights. V17 [separates the computed diameter from the transmitted figures](docs/GOLA.md#iv40-and-the-printed-example). Each entry has numbered IAST excerpts from the composite edition. Selected entries also link to the corresponding page of [Sūryadeva’s commentary](https://sa.wikisource.org/wiki/ARYABHATIYA_OF_ARYABHATA). These are comparisons of editions. They do not establish a manuscript genealogy.

[Historical eclipse correction · reverse audit](index.html#commentary-reversesamskara): separate opt-in Parameśvara/full profile matches 49/49 recent phases and 145/148 across 2021–26, no NASA input or original constant edits; historical corrections change effective mean rates. Phase and contact residuals remain. [Source ledger](docs/REVERSE_SAMSKARA.md).

[Laṭadeva · true eclipse clock](index.html#commentary-latadeva): true lunar calendar inversions and 444 remapped geometric searches; no cases resolved by changing clock coordinates. [Source ledger](docs/LATADEVA.md).

[Bhāskara I · direct tithi & phase clock](index.html#commentary-tithiclock): 2,372 native boundary checks, 2,378 exact civil-day round trips, 296 reference phases including 148 new quadratures. Later visual quadratures improve MAE 21.2%; syzygy lead persists. [Source ledger](docs/TITHI_CLOCK.md).

[Tantrasaṅgraha VIII · second lunar correction](index.html#commentary-evection): 148 native phases, 8 profiles, 1,184 cone searches and 592 angular checks. Phase invariant; 2021 solar classification improves; 2026 lunar totality is conditional and far too short. All ten recent cases remain physically unresolved. [Source ledger](docs/EVECTION.md).

[Grahaṇanirṇaya · eclipse midpoint](index.html#commentary-grahananirnaya): double textual witness, 148 phases, 280 valid re-centred searches, eight domain rejections per jyā method and eight native lunar contact midpoints. All ten recent discrepancies remain open. [Source ledger](docs/GRAHANANIRNAYA.md).

[Nīlakaṇṭha · instantaneous gati and bimbāntara](index.html#commentary-nilakantha): 148 independently generated phases, 444 phase iterations and 444 classification controls, exact jyā-cell derivative, full anomaly-cycle closure, and spherical centre separation. All ten recent discrepancies remain open. [Source ledger](docs/NILAKANTHA.md).

[Śakābda, dhruva and bhujāntara](index.html#commentary-samskara): exact reconstruction of Parameśvara’s Kali 1,651,700 historical checkpoint (4/4 within 30″), Haridatta’s transmitted kāṭapayādi corrections and 1,480 native clock-coordinate classifications. Historical formulas never enter predictions; ten recent cases remain open. [Source ledger](docs/SAMSKARA_DHRUVA.md).

[Mahābhāskarīya IV–V · eclipse rules](index.html#commentary-mahabhaskariya): 24 source/control profiles, 148 phases, 3,552 phase classifications and lunar endpoint tests, 3,552 parva iterations, true-distance vikṣepa and shadow comparison. No constants changed; all ten recent discrepancies retained. [Source ledger](docs/MAHABHASKARIYA_IV_V.md).

[Pratyabdaśodhana · annual correction](index.html#commentary-pratyabda): exact Mahābhāskarīya fractions, 5,130 annual checkpoints, 41,040 rational closures, two corrected calendar borrow failures and all 148 eclipse phase comparisons. [Source ledger](docs/PRATYABDA.md). No physical reset, constants change or claimed eclipse fix.

[499 CE · 3600-year checkpoint](index.html#commentary-epoch499): exact source chronology, 136 zero-error rational rebase checks, 464 DE441 comparisons, and the non-unique near-zero phase residual. [Source ledger](docs/EPOCH_499.md). No reset or constants change.

[Ṛtu, ayana and revolution clock](index.html#commentary-seasonclock): 148 phases, all 12 reported lunar eclipses across 2021–26, native ingress times, six-lunation pairs, 29 historical windows, and the seasonal-independent phase lead. [Source ledger](docs/SEASON_CLOCK.md).

[Daily motion and iterative contact audit](index.html#commentary-contactclock): 98 phase clocks, 49 lunar phases, source chord iteration, and all eight reported lunar discrepancies. [Source ledger](docs/CONTACT_CLOCK.md).

[Kali-only pāta and mandocca](index.html#commentary-kalistate) independently reduces the Bhāskara counts and equal-quarter residues with exact rational arithmetic. The uninitialized forward transfer matches 79/98 phase classifications (1/16 actual eclipse types), and all four source-rule profiles miss LE09699. [Source ledger and limits](docs/KALI_STATE.md). No observational initialization or constants change; the previous observational screen is separate.

[Planetary backtracking](index.html#commentary-sky) tests the seven published positions of 28 December 2026 at 12:00 UTC without assuming a calendar origin. No common solution survives 1° per Sun-relative angle. [Method and reproducible bounds](docs/SKY.md) explain why this cannot independently date Kali day zero.

[Kali day zero and corrections](index.html#commentary-history) compares the 1955 tables with an [independent search of 1–1500 CE](docs/HISTORY.md), Haridatta’s annual corrections and Parameśvara’s starting positions. Run `python3 historical_audit.py` to reproduce the reviewed record.

Every subsequent finding must appear in Commentaries, including negative results and unresolved discrepancies. See [AGENTS.md](AGENTS.md).

[NASA eclipses in 2025–2026](index.html#commentary-recent) compares the unchanged engine from Kali day zero with all eight NASA eclipse entries. [Run details](docs/RECENT.md) include the four misses, two extra predictions and separate Earth-centre and site calculations.

[Accumulated errors from Kali zero](index.html#commentary-drift) separates mean motions, solar and lunar mandocca, pāta, latitude, shadow and parallax using 531 independent DE441 vector epochs and ten event decompositions. [Method and limitations](docs/DRIFT.md). No constants or predictions change.

[Five-area combined eclipse audit](index.html#commentary-combined) tests all 24 combinations and 1,176 phase classifications, including 48 independently generated daylight witnesses. All twelve refined interpretations retain the ten native disagreements; a first-pass karṇa shortcut is rejected. See [methods and source decisions](docs/COMBINED.md).

[Pāta & vikṣepa](index.html#commentary-pata) replays all 49 phases with Someśvara’s direct latitude and separate-body parallax, tests the observation-based node inverse, and compares all ten discrepancies. [Sanskrit source decisions and findings](docs/PATA.md). Native constants and baseline remain frozen.

The [eclipse phase audit](index.html#commentary-phases) separates geocentric times, projected contacts and the historical reports. [Methods and source pages](docs/PHASES.md) include the three control centuries and the comparison with Parameśvara’s reference day.

## Diagnostic logging

Logging is required for subsequent investigations. See [AGENTS.md](AGENTS.md). The engine CLI, independent epoch audit, archive comparison and station audit automatically append timestamped JSON Lines in `.aryabhatiya/logs/YYYY-MM-DD.jsonl` under the working directory. Set `ARYABHATIYA_LOG_DIR` to change the destination. If a file cannot be written, the command reports it and writes the diagnostic records to standard error. Standard output remains the requested JSON. The optional `--trace` flag still controls the extra fields in snapshot output. Direct library and native function calls have no logging side effects.

Each run has a unique ID. Logs include arguments (including coordinates), profile or evidence, intermediate checks, results and errors. Keep them local and review them before sharing. Use `with diagnostics.investigation("question", verses=[...]) as event:` in new Python investigations and emit checkpoints with `event("comparison", expected=..., actual=..., residual=...)`. The independent epoch test does not read the engine date.

The browser [diagnostics panel](index.html#diagnostics) displays the last 100 records and exports the entire current page session, including the fixed profile, coordinates, numerical checks and discrepancies. Export before clearing or reloading. No browser log is uploaded or embedded in the published site.

## Sanskrit Verses

Open the [research atlas](https://jayakumarpommala.github.io/Aryabhatiya/) or save [index.html](index.html) for offline use in a modern browser. The **Sanskrit Verses** menu has four chapters, 121 original verses, new English study translations, explanations and 110 illustrative calculations or procedures. Browse [patterns](index.html#patterns), [rules](index.html#rules), the [calendar explorer](index.html#wheel), [local sunrise and eclipse search](index.html#gola) and [epoch audit](index.html#epoch). The [comparison worksheets](index.html#parallel) use the Lagadha atlas conventions separately. Other traditions and external PDFs link to their source sites.

| Chapter | Verses |
|---|---:|
| [Gītikāpāda](index.html#ch1) | 13 |
| [Gaṇitapāda](index.html#ch2) | 33 |
| [Kālakriyāpāda](index.html#ch3) | 25 |
| [Golapāda](index.html#ch4) | 50 |

The segmented text adapts T. Hayashi’s [GRETIL e-text](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya.htm) of K. S. Shukla’s 1976 edition under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Verse-level notes document changes. The [composite commentary](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm) was entered by Danielle Feller after Shukla’s edition. The same CC BY-NC-SA 4.0 terms apply to both electronic texts and their adaptations, including the English readings. The original IAST is retained and Devanagari generated. These are study translations awaiting independent philological review.

Bhāskara I survives through IV.5. Someśvara supplies IV.6–50 in this edition. See [Yano on IV.45](https://www.jstage.jst.go.jp/article/ibk1952/26/2/26_2_1046/_pdf/-char/en). II.32–33 share one continuous exposition. The 120 ranges include all 7,296 nonempty text lines from Āryabhaṭakṛtam onward, including the closing passages for both commentators. These are text transcriptions without the printed illustrations. The builder verifies the normalized text digest and line coverage. Edit `reader/english.txt` in verse order using pipe-separated number, translation, explanation, rule and illustration fields.

To regenerate, save the two linked GRETIL HTML files as `root.htm` and `comm.htm`, respectively. Install lxml and indic-transliteration. Run the following commands from the project root.

```sh
make
python3 station_pairs.py > validation/station_pairs.json
python3 variant_audit.py root.htm comm.htm > validation/variants.json
python3 reader/build.py root.htm comm.htm
make test
python3 reader/check.py
```

The last check requires Playwright and Chromium (set CHROME to the executable if needed). It checks the local HTML at desktop and mobile widths, all menu routes, the 121 commentary panels and browser calculations against Python. The embedded commentary uses gzip and the browser DecompressionStream API. The browser model uses the fixed-node profile and no remote runtime dependencies. The historical estimates are intended for research.

## Run from the repository root

```sh
python3 aryabhatiya.py --days 0 --trace
python3 aryabhatiya.py --date=-3101-02-18T00:57:08Z --calendar julian
python3 aryabhatiya.py --jd 2451545 --phase 0 --span 60
python3 aryabhatiya.py --days 0 --stations Mars --span 810
python3 aryabhatiya.py --days 0 --moving-nodes --trace
python3 aryabhatiya.py --date 2026-06-21 --solar-day --lat 22.5 --east 75.7166666667
python3 aryabhatiya.py --days 0 --eclipses --span 730 --lat 22.5 --east 75.7166666667
python3 epoch_audit.py
```

[Golapāda methods and assumptions](docs/GOLA.md) explain the latitude and contact calculations. Latitude uses fixed planetary nodes by default. The moving option selects the alternative recorded in the commentary. Solar-day date-only input names a local mean calendar date. A timestamp, JD or day count selects the local day containing that instant. Eclipse searches use a half-open interval of maxima. Without coordinates solar geometry is Earth-centred and can miss local events. Check the horizon flags for local circumstances.

[Independent epoch audit](docs/EPOCH.md) recovers 18 February 3102 BCE conditionally using medieval eclipse counts and a separate catalogue. Five lunar comparisons retain a one-day offset. The mean clock and physical conjunction are separate questions.

The first command prints JSON. At day zero look for Sun 2.101125°, Moon 5.019391741°, elongation 2.918266741° and Śukla Pratipadā. The mean longitudes of the Sun and Moon are both zero there. Inspect `trace_deg` for their corrections. A full example is in `validation/kali_zero.json`.

On Linux or macOS with Make and a C compiler, run the following commands.

```sh
make test
python3 aryabhatiya.py --native --days 0 --trace
make bench
```

On Windows with MinGW-w64, build from the repository root using `gcc -std=c11 -O3 -shared native/arya.c -o arya.dll -lm`. Run `py -m unittest discover -s tests -v`. Only the Linux build was exercised here. Build the library locally from source. A missing native library causes native mode to report an error. Python mode works independently.

## Interfaces

```python
from aryabhatiya import Engine, calendar_jd, EPOCH_UT, track

engine = Engine()                  # Engine(native=True) after compiling
d = calendar_jd("0499-03-21", "julian") - EPOCH_UT
print(engine.snapshot(d, trace=True)["bodies"]["Mars"])
print(track("MoonApsis", d))
print(engine.latitude("Mercury", d))
print(engine.solar_day(d, 22.5, 75+43/60))
print(engine.eclipses(d, d+730, 22.5, 75+43/60))
print(list(engine.events(d, d + 35, target=180)))
print(list(engine.events(d, d + 800, planet="Jupiter")))
```

C users can compile `native/arya.c` with the application and link libm. The public header is `native/arya.h`. No heap allocations or mutable global state are required. The two output buffers may be omitted independently.

```c
#include "native/arya.h"

double x[AR_COUNT];
uint8_t q[AR_COUNT];
double d = 2451545.0 - arya_epoch_jd_ut();
int tithi = arya_snapshot(d, x, q);
```

The native snapshot returns nine longitudes, nine optional pāda bytes and a tithi. Speeds and latitudes are available separately via `arya_speed` and `arya_latitude`. Sunrise, sunset and eclipse searches run in Python with either backend. In native mode Python handles dates, annotations, event bracketing and the audit trace. Each traced longitude is checked against the native calculation. The code distinguishes two enumerations. Output indices 7 and 8 represent Rāhu and Ketu. Mean track indices 7 and 8 represent the lunar apogee and ascending node.

## Time and output conventions

- Inputs are fractional Kali ahargaṇa, Julian Day UT, or a proleptic calendar date in UT. Dates default to Gregorian midnight. Specify Julian explicitly. Year 0 is 1 BCE, year −3101 is 3102 BCE. Use an equals sign before a negative date. No historical calendar cutover, ΔT or observer sunrise is applied.
- The inherited Laṅkā/Ujjain convention uses 75°43′ E and 06:00 local mean time. Thus JD UT at day zero is 588465.75 − (75 + 43/60)/360 = 588465.539675926. This epoch is an input convention. See the separate day-count audit for the date and its limitations.
- Angles follow the historical zodiac, increasing from Meṣa, normalized to [0°,360°). No modern ayanāṃśa, star identification, fitted rates or bīja corrections are applied. Rāhu is the mean ascending node, Ketu its antipode.
- Tithi is 1 + floor(elongation/12°). For phase searches, 0° is conjunction and 180° is opposition. Tithi 30 is the interval leading up to conjunction. Exact conjunction starts tithi 1. Searches use [start, end) and return UT Julian Day and Kali days.
- The equal-sector annotations are derived conveniences. The zero-based byte q = floor(3λ/10) ranges from 0 through 107, starting with Aśvinī. Rāśi index is q // 9, nakṣatra index is q // 4 and pāda is 1 + q % 4. The ordinal within a rāśi is 1 + q % 9. The navāṃśa zodiac sign uses q % 12. These annotations make no claim about physical star positions.

## Source choices and reproducibility

| Evidence | Implementation |
|---|---|
| Gītikāpāda I.2–5 | `canon.py` decodes segmented Sanskrit numerals. Earth rotations 1,582,237,500 less 4,320,000 solar revolutions give 1,577,917,500 civil days. Three quarters of the cycle place the lunar apogee at 90° and node at 180° at Kali zero. Integer day products are reduced modulo the period before conversion to degrees. |
| I.9–11 | The adopted odd and even quadrant beginning convention varies each circumference with absolute jyā divided by 3,438. Mars manda remains 63° and 81°. The Sun uses 13.5° and the Moon 31.5°. |
| I.12 | The saved working CSV has *bhaki* at the second difference. That decodes to 124. The commentary witness reads *bhakhi*, giving 224. The latter gives a cumulative radius of 3,438 and matches the archived table. The engine interpolates all 24 tabulated intervals, each 225 arcminutes. |
| Kālakriyāpāda III.17–25 | The ICRE adopted procedure uses opposite anomaly orientations for manda and śīghra. Mars, Jupiter and Saturn use half manda, half śīghra, full manda applied to the original mean, then full śīghra. Mercury and Venus use the Sun’s mean and shift their apsis by subtracting half śīghra. Their individual fast tracks are śīghroccas. |
| Numerical event search | Centered speed uses ±0.05 day. The default grid is 0.125 day. Bisection refines bracketed crossings. The opposition discontinuity is rejected during a conjunction search. |

The planetary procedure is a commentary-based reconstruction. For a position P and apsis U, manda is −arcjyā(c × jyā(P−U)), with c the local circumference divided by 360. For śīghra use k = śīghrocca − P, b = c × jyā(k), K = hypot(b, 3438 + c × jyā(90°−k)), and correction arcjyā(3438 × b/K). The inverse uses the same piecewise linear table. No floating-point trigonometric library supplies planetary angles.

The table interpolant has changes of slope. Near a turn, the estimated speed can cross zero multiple times. The default station report groups successive crossings up to three days apart, drops groups with no net reversal and selects the strongest longitude extremum in the net direction. It includes six days of context on either side. Each grouped candidate is checked on a day-aligned local grid with step min(requested step, 1/64 day). The nearest group in the same direction supplies the reported extremum. D2R means direct to retrograde and R2D means retrograde to direct. Use `--raw` with `--stations` to see every sampled crossing. Change `--step` to examine grid sensitivity. This grouping is a numerical reporting choice. Individual station times can depend on step and interpolation.

### Sources

- [GRETIL, Āryabhaṭīya with Bhāskara I and Someśvara](https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/6_sastra/8_jyot/aryabhcu.htm), especially I.12 and III.22–24.
- [Walter Eugene Clark, 1930 translation](https://en.wikisource.org/wiki/The_Aryabhatiya_of_Aryabhata). The numbered ten gīti verses omit the two introductory verses in that numbering.
- The project’s ICRE V5.8.5 archive, specifically its historical `production_core()` and V5.8.3 epoch policy. The optional modern diagnostic profiles are excluded.

### Verification

`python3 -m unittest discover -s tests -v` runs portable tests and skips native tests until the library is built. `make test` exercises all 62 tests. Run `python3 canon.py` to regenerate the checked-in C constants after editing the source data.

- `validation/archive.json` records 84,312 monthly epochs from 5000 BCE through 2026 CE, using the 15th at 00 UT in the proleptic Julian calendar. Each backend passed 674,496 angular comparisons covering the seven luminaries and planets plus the ascending node. Maximum difference was below 4.63 × 10⁻⁹ degrees. The comparison also checks tithi and the node byte relation. To reproduce, compile the library and run `python3 compare_archive.py /path/to/trusted/core_pkg` using the unpacked historical archive. The optional script imports Python code from the supplied directory.
- `validation/stations.json` is reproducible with `python3 station_audit.py` after compiling. The 1–2026 CE sweep gave the same grouped counts on 1-day and 0.125-day grids. Mercury 12,772, Venus 2,536, Mars 1,897, Jupiter 3,711 and Saturn 3,915. Direction alternated for all five. That audit checks counts and directions.
- [Paired station times](validation/station_pairs.json) compare chronological pairs in each direction. Before refinement, 116 Venus and 27 Mars pairs differed by more than one second. The maximum differences were 84,629.78 and 151,721.17 seconds respectively. After refinement, the paired grids agree for all 24,831 turns. Rechecking the 143 affected cases at 1/128 day produces no further change. This tests grid repeatability. It provides no external observational validation.
- `make bench` checks one million nine-body C snapshots, verifies ranges and the node relationship, and prints a checksum. It excludes Python, trace generation, speed and event searches.

These comparisons measure numerical agreement with the archived profile. The eclipse and horizon tests check geometry, contact residuals, and consistency between backends. Modern observational accuracy remains unverified.

[Observer-free Sun–Moon–pāta intersection audit](index.html#commentary-intersection) separately solves 49 phase roots and both moving node crossings, then reverses cone tangency bounds for all ten cases. All ten forward discrepancies remain; inverse intervals and reference-clock manda constraints are diagnostic only. See [source decisions and calculations](docs/INTERSECTIONS.md).

[Total / annular pattern and joint inverse](index.html#commentary-solarpattern) independently reconstructs the 49 phases and native pāta/mandocca counts, derives the diameter threshold and six-lunation recurrence, then transfers the 2025 classification-conditioned set to 2026. 22 of 25 held-out categories are forced; 3 possible. A shared apsis shift is impossible even for the six feasible reference clocks; four discrepancy clocks exceed the lunar manda bound. See [method](docs/SOLAR_PATTERN.md). No shifts or constants are applied.

[Someśvara IV.48 · observational states](index.html#commentary-somesvara)
independently initializes pāta and mandocca from earlier regular Earth-center
DE441 position surrogates, with the original jyā and all numerical constants
unchanged. The primary weekly profile resolves ten original disagreements
and matches 48/49 classifications; one new false positive remains. Literal
pre-2025 eclipse-contact inversion is separately evaluated with all branches
and resolves at most eight of ten. A single initialization resolves only
four. See [source, method and limitations](docs/SOMESVARA_OBSERVATIONS.md).

[IV.48 · near-syzygy contact screen](index.html#commentary-refinement)
extends the observation-initialized investigation with independent regular
quarter-day position surrogates. A conservative two-state occurrence screen
matches 49/49 2025–26 development classifications and 48/49 2021–22 transfer
classifications. It is a decision policy, not a unique physical solution:
both state outputs are retained, the 2021-11-19 mismatch remains, and the
frozen Kali engine is untouched. See [method](docs/LATITUDE_REFINEMENT.md).


[Remaining eclipse residuals](index.html#commentary-eclipseresidual) — eleven frozen-source/finite-geometry alternatives, 148 phase controls, 22 direct recent lunar contact comparisons; hybrid proven on the near surface, MB V.6–7 diameter shortcut improves recent duration without universal class closure. See [source ledger](docs/ECLIPSE_RESIDUALS.md).

### Sun–Moon phase residual: higher-order jyā and lunar ecliptic projection

[Detailed source audit](docs/LUNAR_PROJECTION.md) · [Interactive Commentaries](index.html#commentary-lunarprojection) · [Reviewed results](validation/lunar_projection.json). Govindasvāmin MB IV.22 interpolation preserves all 25 knots; Acyuta's later orbit-to-ecliptic longitude reduction and an exact-plane control are separate historical diagnostics. Across 296 phases and 740 location-free cone searches, no class changes; recent finite-tangent phase MAE 31.201→30.540 minutes, 49/49 classes retained. All 148 corrected syzygies are late. Same-clock DE441 osculating-proxy decomposition gives −15.848′ mean relative elongation and −15.656′ total true relative elongation mean with both. These are diagnostic reference proxies, not fitted secular corrections. The original constants and previous historical profile are untouched; no new observation initialization or geographic coordinates.

The static reader now losslessly packs its growing embedded validation register as gzip/base64 (as already used for Sanskrit commentaries). The reader decodes locally before starting the unchanged atlas runtime; no network request is needed. The full source build and incremental refresh support the same encoding, and a round-trip test verifies every reviewed JSON record, including the historical audit data.

### Mean relative elongation and exact calendar closure

[Commentaries](index.html#commentary-meanclock) · [Source and arithmetic ledger](docs/MEAN_CLOCK.md) · [Reviewed data](validation/mean_clock.json). Exhaustively verified all 1,872,939 native elapsed dawns, including the 936,373 cases that require an excess-month quotient carry. Fractional-year extrapolation of the existing historical śaka correction shifts phase roots by at most 15.47 seconds, worsens recent mean absolute error from 30.544 to 30.627 minutes, and preserves all classes. Not adopted. The 144 independent same-clock DE441 proxy samples show a late-era negative mean-relative bias after the existing historical correction. The Dṛggaṇita's distinct ratios and Kali-zero positions are documented but excluded. No new correction to ABH_ROOT.

### Solar manda — independent geometry and mandocca audit

[Commentaries](index.html#commentary-solarmanda) · [Source ledger](docs/SOLAR_MANDA.md) · [Reviewed data](validation/solar_manda.json). Reconstructed Bhāskara I's supplementary solar mandocca period (13 revolutions in 119,167,416,000 years); 78° exactly at 3600 elapsed years, just +0.216″ by 2026. Tested direct signed arc and literal fixed-offset circle without changing the original q=3/80. All four profiles retain 49/49 recent and 144/148 extended classes. Reference-only solar equation attribution across 49 recent samples yields 9.256′ amplitude/native-shape MAE versus 1.324′ orientation MAE; 464 fixed samples in 29 epoch windows confirm a growing amplitude discrepancy. No new correction installed.

### Apakrama — lunar plane and BCE chronology

[Commentaries](index.html#commentary-obliquity) · [Source ledger](docs/OBLIQUITY.md) · [Reviewed JSON](validation/obliquity.json). Nīlakaṇṭha IV.46 distinguishes variable maximum lunar equatorial declination (19.5°–28.5° from frozen 24° and 4.5°) from fixed ecliptic inclination. Laskar and VCW reference-only 24° crossings are around 2771/2768 BCE; 3102 BCE is within 1.82′, but the whole-degree rounding interval is broad. Repeated rotated finite-cone scans preserve 144/148 classes (49/49 recent), contact shifts under 0.000041 s. Ordinary declination subtraction is rejected (68/74 lunar classes versus 70/74); four unresolved thresholds require +0.470′, +2.082′, +0.702′, +6.615′ absolute latitude locally at native boundary minima. No prediction correction installed.

### Lunar shadow boundary inverse — opposing pāta constraints

[Commentaries](index.html#commentary-obliquity) · [Source ledger](docs/LUNAR_BOUNDARIES.md) · [Reviewed JSON](validation/lunar_boundary.json). All four lunar discrepancies demand alternating signed node displacement at their fixed native minima; exact inverse-jyā intervals plus four previously correct no-eclipse controls prove no common post-state latitude-only node displacement on the full circle. Seven near-contact phases (half lunar radius clearance scale) all lie in the 25 native equinoctial-sector lunar phases. Uniform MB latitude variant repairs two but regresses two; no promotion. Frozen 70/74 lunar and 49/49 recent full-phase classifications remain.

### Joint sphuṭa–karṇa–pāta–vikṣepa

[Commentaries](index.html#commentary-jointsphuta) · [Source and proof ledger](docs/JOINT_SPHUTA.md) · [Reviewed data](validation/joint_sphuta.json). Exact common-origin translation witness of TS IV/VIII preserves whole transverse axis height at 3,423 states (closure 3.94e−11 yojana), preserves all 144/148 classes with inherited latitude, and proves 3/4 residuals cannot clear under any half-jyā amplitude in ±1719 yojana at the fixed first state. Nine uniform variants including conditional mean-circle convention (two repairs / twelve regressions) and second argument negative control are retained, not promoted. Frozen constants, root and historical combined profile unmodified.

### First sphuṭa — initial manda triangle and reference circle

[Commentaries](index.html#commentary-firstsphuta) · [Source and proof](docs/FIRST_SPHUTA.md) · [Reviewed JSON](validation/first_sphuta.json). Bhāskara III.21 repeated karṇa converges on all 5,762 anomaly samples; triangle inversion and coherent lunar reference-plane choices are compared uniformly on 148 syzygies. The exact ideal latitude-coordinate difference is bounded by 0.321′ at fixed argument, without changing inclination or node. All twelve profiles retain the four lunar residuals; six introduce a solar regression. The best recent phase MAE is 30.380 min (literal bhujā), with matched lunar contact MAE 25.395→21.005 min, but no class repair. All evidence is retained; no source numerals, production predictor, or Kali epoch edited.

### End-to-end eclipse trace · IV.39–42

[Commentaries](index.html#commentary-pipeline) · [Source and forensic ledger](docs/ECLIPSE_PIPELINE.md) · [Reviewed JSON](validation/eclipse_pipeline.json). Actual Python computation call tracing with explicit per-phase and per-contact checkpoints, strict Python/C11 parity, independent signed cone and original angular contact checks. No constants, epoch or frozen baseline modified.

Full classes remain 144/148 and recent 49/49. Twenty saturated boundary minima are corrected in the diagnostic witness, with 64 independent contact roots matching to 0.000061 s. All eight historical-term subsets are retained as diagnostic ablations (72/74 lunar classes for mask 6, but phase MAE worsens to 218.938 min); none installed.

### Lunar phase, node and apsis coupling

[Commentaries](index.html#commentary-pipeline) · [Calculation ledger](docs/LUNAR_COUPLING.md) · [Reviewed JSON](validation/lunar_coupling.json). All eight historical term masks at 74 oppositions; exact phase-node identity, height/taper separation and moving-boundary attribution. No new forward correction.

### Pāta and mandocca revolution recurrence

[Commentaries](index.html#commentary-pipeline) · [Source and transfer ledger](docs/LUNAR_REVOLUTION.md) · [Reviewed JSON](validation/lunar_revolution.json). Independent pair-count reconstruction, exact recurrence arithmetic, and three 74-phase windows (past, anchor and future NASA catalogue predictions); no constants or baseline changes.

### Lunar karṇa and contact threshold obstruction

[Commentaries](index.html#commentary-pipeline) · [Source and interval proof](docs/LUNAR_KARNA.md) · [Reviewed JSON](validation/lunar_karna.json). Conditional distance/latitude bounds, IV.41–43 contact iteration, and 18 uniform joint source profiles across all 74 lunar phases. No new constants or baseline changes.

### Sūryadeva manuscript-apparatus and penumbral investigation

[Commentaries](index.html#commentary-pipeline) · [Source analysis](docs/LUNAR_MANUSCRIPTS.md) · [Reviewed JSON](validation/lunar_manuscript.json). Five reported palm-leaf witnesses, photographed printed apparatus, independent exact epoch residues, sequential quarter manda, and proportional latitude. Six uniform profiles × 222 lunar phases. Two contemporary repairs but two regressions for the proportional reading, with three future-window regressions; no promotion. Seven false penumbral-only cases have weak normalized magnitudes, but no source-authorized threshold is found. All four contemporary discrepancies remain in the unchanged baseline. Original leaves were not directly inspected.

### Pre-syzygy lunar displacement and shadow reference partition

[Commentaries](index.html#commentary-pipeline) · [Source and findings](docs/LUNAR_DISPLACEMENT.md) · [Reviewed JSON](validation/lunar_displacement.json). 222 independently solved landmarks, 74 lunar phases, 180 seasonal transfers and 50 regular-vector reference controls; separates inherited phase lag, cancelling intra-lunation displacement and reference-only shadow convention. Four class discrepancies and three recorded cases remain unresolved; no constants, epoch, historical witness or baseline changed.

### Focused four-case decision — classification limitation

[Commentaries](index.html#commentary-pipeline) · [Decision and source ledger](docs/LUNAR_FOCUS.md) · [Reviewed JSON](validation/lunar_focus.json). Fresh 592 native phase-profile evaluations, full reference-vector coverage of all 74 lunar cycles, exact inverse thresholds, apsis/karṇa inversion, coupled solar ratios and all seasonal transfers. Native 70/74 extended and 73/74 historical umbral, strict original 61/74 umbral. The reference controls explain all four cases but no authenticated tested native rule satisfies the no-regression gate; no repair, constants or baseline changes. This focused investigation is closed under the present evidence and constraints rather than repeating variants.

### Swiss eclipse discrepancy trace

The isolated [Swiss discrepancy audit](docs/SWISS_ECLIPSE_TRACE.md) traces
all twenty prior mismatches. Sun-facing cone geometry improves the class
match from 648 to 650 of 668; a separate historical-only mean node/apogee
candidate reaches 651/668 (17 remain). Neither replaces the frozen native
engine or the sealed 2027 forecasts. All 668 classifications and case-level
margins are published in `validation/swiss_eclipse_trace.json`.

### Ujjain local validation and reverse constraints

The [Ujjain residual audit](docs/SWISS_UJJAIN_AUDIT.md) checks all 668
phases at the representative city centre: 32 supported Swiss-visible
events, all detected by the historical mean candidate, nine extra
predictions and one local type mismatch (658/668). Global controls do
not repair the remaining 17; latitude-only inverse constraints obstruct
five solar types at the frozen common-clock distances. An exhaustive
16-mask reference diagnostic separates direction, parallax and disc
radii effects. No source constant, baseline or 2027 forecast was changed.

### Sphuṭa-karṇa and shadow apex

[Karṇa/apex audit](docs/SWISS_KARNA_APEX.md): III.21 literal inverse
recovers one global class but regresses one and loses two Ujjain
visible events. The complementary control repeats 651/668 global and
658/668 local. Independent angular radius / horizontal parallax distance
inversions prove a structural incompatibility with the frozen physical
radius ratios. Native karṇa bounds and moving axial margins are published
for all 17 global residuals. Neither control is promoted. Constants,
baseline and the sealed 2027 forecast remain unchanged.

### Lambana, avanati, lunar plane and gati

[Source and Ujjain audit](docs/SWISS_PARALLAX_PLANE.md): two inclined
plane controls regress two global classes; separate signed solar
parallax and literal angular bimba yield unchanged 658/668 Ujjain
classes. All 668 phases and 1,920 recurrence pairs logged. Relative
gati MAE 0.399838°/day, bias −0.291529°/day at reference phase times.
Reference-only latitude decomposition isolates inclination as the
largest contribution; 199 phases exceed the source 4.5° bound.
Inclination substitution diagnoses eight false positives but is
not a source-authorized forecast and no constant is changed.
Prior 651/668 global and 658/668 local, baseline and 2027 seal retained.
