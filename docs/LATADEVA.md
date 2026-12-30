# Laṭadeva's true eclipse clock — III.5 and IV.38

## Witness and scope

Only eclipse accuracy is investigated in this run. The GRETIL electronic
edition of Āryabhaṭīya with Bhāskara I and Someśvara (Danielle Feller after
K. S. Shukla, 1976) is [publicly accessible](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm).
The entire embedded 7,296-line Sanskrit witness is SHA-256 checked, and
the following phrases and associated prose are read in context. Laṭadeva
is known here through the quotation, not a newly located or collated
standalone manuscript. No observer, new astronomical constants,
initialization, rate/epoch fit, or extra dynamical rule is used.

| Passage | Witness lines | Text cue | Reading |
|---|---:|---|---|
| III.5 | 4500–05 | ravibhagaṇāḥ ravyabdāḥ | Sun revolutions give years; conjunctions give lunar months; Earth–Sun meetings give civil days; stellar turns give sidereal days. |
| III.5 | 4569–76 | madhyamagatyā adhikāvamānām | Mean motion for intercalations and omitted tithis; true for practical phenomena. |
| III.5 | 4588–90 | raveḥ ardhodayāt | Civil day from half-risen Sun to the next. This requires a rise convention; no actual local sunrise invoked here. |
| III.5 | 4623–34 | darśāt darśaḥ cāndraḥ; triṃśat divasāḥ tu sāvanaḥ māsaḥ; sauryaḥ arkarāśibhogaḥ; nākṣatraḥ ca indumaṇḍalakam | Laṭadeva: true new Moon to new Moon; thirty civil days; passage through a solar sign; a whole lunar circuit. One thirtieth of the lunar circuit is the lunar sidereal day. |
| III.5 | 4636–53 | nākṣatrasya anekalakṣaṇam | Bhāskara distinguishes the cycle of the stellar sphere from the Moon's circuit, and explains the two senses and their uses. |
| III.5 | 4674–78 | ācāryalāṭadevena tu sphuṭagatyā eva pratipāditāni | Laṭadeva states the time measures directly in true motion. This is not a second rate table. |
| IV.38 | 6998–7006 | sphuṭaśaśimāsānte; pakṣānte | Someśvara explains true month-end as new Moon, pakṣa-end as full Moon, with Moon close to node. Eclipse middle may be before/after parva; the local solar lambana described there is not used in this observer-free comparison. |

The primary passage thus does not identify the arithmetic halfway point
of a true lunation as its opposition, nor redefine mean civil time as
true solar longitude. Śukla's history of Indian astronomy additionally
describes other works attributed to Laṭadeva with different day-origin
conventions; these are not instructions to transplant their origins
into this Āryabhaṭīya computation.

## Independent true-clock inversion

With frozen counts D civil days, S solar turns, M Moon turns, E Earth
turns, the mean measures in civil days are D/(12S), D/(M−S), 30, D/M,
and D/E (solar month, lunar month, civil month, lunar sidereal month,
stellar rotation day respectively). The last two are distinct.

Let d be the elapsed civil day, E_S and E_M the *existing* signed
manda equations in degrees, and n_S=360S/D, n_M=360M/D the fixed
mean rates. Express native angular progress in equivalent mean civil
days (coordinate labels, not UT):

    u_S(d) = d + E_S(d)/n_S
    u_M(d) = d + E_M(d)/n_M
    u_L(d) = d + [E_M(d)−E_S(d)]/(n_M−n_S)

At true conjunction/opposition, u_L = k D/[2(M−S)]. Independently invert
this equation rather than call the existing longitude-equality root.
The mean epoch coordinate convention is kept: the true native angles
at zero are not artificially set to zero. Test solar sign boundaries,
lunar circuit boundaries and new Moon boundaries independently via
inversion. Counted thirty-day civil months and the stellar-day ratio
remain separate; without an observer horizon there is no new sunrise
clock. Use mean revolution counts only for mean measures; converting
back to d is compulsory before evaluating physical trajectories.

A true lunation with endpoints a,b and full phase p has unequal
half-lunation durations p−a and b−p. Calculate (a+b)/2 as a rejected
calendar approximation, not a proposed phase formula. The largest
error from this shortcut over the 74 full phases is 1162.293621 min
(19 h 22 min), and NASA phase MAE rises from 215.094519 to
770.106758 min over those full phases. It cannot be selected simply
because some single events happen to look closer.

## Eclipse geometry check

For each of the 148 syzygies, evaluate the three previously frozen
geometry profiles (original cone, later second-distance full transfer,
later literal linear-jyā latitude). These remain distinct rather than
selecting a preferred formula by the NASA outcome. Compute the cone
minima and contacts on the existing ±0.35 civil-day physical window,
then map both endpoints into the monotonic u_L coordinate and
independently minimize each gap on that mapped window. Invert all
contact times to elapsed days before computing physical durations.
The numerical reparameterization only changes the variable in a
search, never the paths of the native Sun, Moon, pāta or mandocca.

The results: 444 paired geometry checks, no classification changes,
max gap difference 1.333182e−6 yojana, maximum contact-duration
difference 1.341105e−6 min (80.47 µs), maximum phase-root difference
and round-trip error 40.233 µs. The earlier attempt with a ±1.5-day
solar inversion bracket failed; retained in runtime logs, corrected
to a conservative numerical ±4-day solar bracket (no change in model).

| Native true interval | Min days | Max days |
|---|---:|---:|
| Solar sign transit | 29.350761 | 31.607145 |
| Lunar sidereal circuit | 27.302609 | 27.340264 |
| Synodic lunar month | 29.282317 | 29.818959 |

## NASA downstream only

Reference types use the [solar catalogue](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html)
and [lunar catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html);
phase times from [NASA phases](https://eclipse.gsfc.nasa.gov/phase/phases2001.html).
NASA eclipse greatest times and phase times are distinct. Compare phase
roots with phases, lunar duration with lunar catalogue duration; no
observer-dependent solar contact or greatest-eclipse time equivalence
is claimed. Penumbral events remain labelled as such, whereas the
native geometry is umbral. Predictions hash before opening reference
files, including duration and catalogue data.

| Window | Phases | Reported eclipses | All-phase MAE min | Eclipse-phase MAE min | Baseline matches | Later full | Later literal |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2021–22 | 49 | 8 | 217.641456 | 220.129802 | 40 | 41 | 41 |
| 2023–24 | 50 | 8 | 221.527666 | 221.537168 | 41 | 41 | 41 |
| 2025–26 | 49 | 8 | 217.863061 | 220.808476 | 39 | 40 | 39 |
| All | 148 | 24 | 219.027734 | 220.825149 | 120 | 122 | 121 |

Matches include no-eclipse controls. The original native mean phase
MAE on the eight recent eclipses is 484.026246 min; applying the
already implemented true motion reduces it to 220.808476 min.
All 148 true phases lead NASA; neither the new clock inversion nor
the alternate charting changes this result.

| Recent reference phase | ID | NASA | Frozen | Later full | Later literal | Native phase lead min |
|---|---|---|---|---|---|---:|
| 2025-03-14 | LE09706 | total | none | none | none | 321.723 |
| 2025-03-29 | SE09563 | partial | total | total | total | 113.708 |
| 2025-09-07 | LE09707 | total | none | none | none | 171.367 |
| 2025-09-21 | SE09564 | partial | annular | annular | annular | 309.699 |
| 2026-02-17 | SE09565 | annular | none | none | none | 225.579 |
| 2026-03-03 | LE09708 | total | partial | total | partial | 210.150 |
| 2026-03-19 | Extra | none | partial | partial | partial | 186.141 |
| 2026-08-12 | SE09566 | total | none | none | none | 125.467 |
| 2026-08-28 | LE09709 | partial | total | total | total | 288.775 |
| 2026-09-11 | Extra | none | total | total | total | 186.222 |

LE09708 remains partial under the literal latitude and marginally
total for only the later full profile: 2.441901 min versus NASA
58.3 min (−55.858099 min). LE09709 remains falsely total, 37.840913
min in the later full transfer; NASA reports partial. Four misses
and two extras remain in all profiles. Ten physical discrepancies
remain, with nine conditional class mismatches only in the later
full profile. No new case is resolved by Laṭadeva's clock.

**Conclusion:** the source distinction is verified and rules out
a change of mean/true calendar coordinates as a remedy for the
NASA eclipse disagreement. It cannot repair phase position, node
intersection or disc geometry. This is a negative diagnostic
result, not improved predictive accuracy.

Reproduce: `python latadeva_audit.py > validation/latadeva.json`
and `make test`. The reviewed data include all 148 phases, the
complete ten-case table, both angular and civil coordinate labels,
frozen state digest and native prediction hash. Local
`latadeva_true_eclipse_clock` JSONL records each paired cone search,
phase state, source interval, rejected midpoint, original failure,
reference comparison and summary; raw logs are omitted from Git.
