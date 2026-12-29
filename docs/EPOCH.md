# Does the evidence recover 3102 BCE?

See the [expanded search over 1–1500 CE](HISTORY.md) for the sensitivity to date range, time windows and individual records.

**Yes, conditionally, for the calendar origin.** A search that never reads the engine date recovers Friday, 18 February 3102 BCE in the proleptic Julian calendar. The evidence does not uniquely establish a physical conjunction, an observed sunrise instant or the date of a war. Five lunar records have a systematic one-day discrepancy.

Run `python3 epoch_audit.py` offline to reproduce [the full results](../validation/epoch.json). The program imports neither the constants module nor the engine. The epoch enters the regression test as an expected result only. No mean motion, apsis, node, latitude or epoch constant was tuned.

## What the Sanskrit establishes

[Gītikāpāda 3–5, Kālakriyāpāda 5 and 10](../index.html#v1.3) give a relative chronology. The [commentary on I.5](https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/6_sastra/8_jyot/aryabhcu.htm) explicitly distinguishes the Wednesday at the start of the first quarter from the Friday at the beginning of Kali.

1. Earth rotations less solar revolutions give 1,582,237,500 − 4,320,000 = 1,577,917,500 civil days.
2. Three equal quarters give 1,183,438,125 days. The remainder modulo seven is two. Wednesday advances to Friday.
3. The seven mean longitudes return to zero. The lunar apsis advances to 90° and the retrograde node to 180°. The corrected Sun and Moon differ by 2.918266741° at this instant. A universal reset of true longitudes would contradict this calculation.
4. III.10 gives 60 × 60 elapsed years and age 23. Using 499 CE to infer Kali would be circular if 499 itself came from the conventional Kali date. Here 499 is an output. The Sanskrit alone supplies no Julian calendar label.

## Independent calendar test

The input is eight solar day counts from Parameśvara’s Siddhāntadīpikā as tabulated in [Indian Records of Eclipses, p. 4](https://www2.nao.ac.jp/~mitsurusoma/WS2014/subbarayappa.pdf#page=4). See also the [solar](https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/ocr/1621529/54) and [lunar](https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/ocr/1621529/55) records. The code discards the tabulation’s CE conversions. These are transmitted readings. No independent manuscript collation is claimed.

The [catalogue subset](../evidence/catalogue.csv) contains every solar and lunar eclipse from 1301 through 1500 CE in Fred Espenak and Jean Meeus’s NASA five-millennium catalogues. This date window surrounds the historical observers. To re-extract, save the following four HTML pages with their original filenames into one directory and run `python3 evidence/extract.py DIRECTORY` with lxml installed.

- [Solar 1301–1400](https://eclipse.gsfc.nasa.gov/SEcat5/SE1301-1400.html) and [solar 1401–1500](https://eclipse.gsfc.nasa.gov/SEcat5/SE1401-1500.html)
- [Lunar 1301–1400](https://eclipse.gsfc.nasa.gov/LEcat5/LE1301-1400.html) and [lunar 1401–1500](https://eclipse.gsfc.nasa.gov/LEcat5/LE1401-1500.html)

For each of 451 solar eclipses convert greatest eclipse TD to UT using that row’s ΔT. Subtract each elapsed Kali day from the civil Julian day number of the eclipse. Twelve candidate origins match all eight counts. Requiring Friday leaves three. The daytime screen uses the catalogue instant at 75° E as a rough Indian daylight proxy. It is independent of the engine’s longitude and does not compute local eclipse visibility.

| Candidate Julian origin | JDN | Matches at 06–18 local mean | Matches at 04–20 |
|---|---:|---:|---:|
| 26 October 3106 BCE | 587255 | 1/8 | 3/8 |
| **18 February 3102 BCE** | **588466** | **8/8** | **8/8** |
| 8 December 3034 BCE | 613596 | 3/8 | 5/8 |

The result depends on the historical window, the zero-based elapsed-day reading, the accuracy of the transmitted numbers and the rough daylight screen. An inclusive day-one labelling shifts the corresponding day-zero inference by one day. No day-count adjustments were applied. This is a retrospective consistency test. Other centuries were not searched.

| Solar Kali day | NASA ID | Julian date of greatest eclipse |
|---:|---|---|
| 1,643,524 | SE08087 | 1398-11-09 |
| 1,647,156 | SE08109 | 1408-10-19 |
| 1,648,722 | SE08118 | 1413-02-01 |
| 1,652,000 | SE08138 | 1422-01-23 |
| 1,653,387 | SE08147 | 1425-11-10 |
| 1,655,130 | SE08157 | 1430-08-19 |
| 1,655,484 | SE08159 | 1431-08-08 |
| 1,655,662 | SE08160 | 1432-02-02 |

**Separate check.** Nīlakaṇṭha’s day 1,668,478 was withheld. The selected offset maps it to SE08238, 6 March 1467 Julian. It supports this mapping but cannot by itself discriminate between every candidate.

**Lunar control.** For all five lunar counts the nearest catalogue event falls on the preceding UT civil date. The records are 1,652,694 (LE08260), 1,653,403 (LE08264), 1,654,614 (LE08272), 1,655,293 (LE08277, penumbral, reported unseen) and 1,655,647 (LE08279). Some events remain before midnight in India, so a simple conversion to Indian local time cannot explain the whole difference. The night ending at the named sunrise fits every catalogue maximum. The historical labelling rule remains open.

**Separate year check.** The [Aihole inscription](https://ignca.gov.in/Asi_data/67531.pdf#page=10) pairs 3,735 years from Bhārata with Śaka 556. If the Bhārata count denotes the same elapsed era, 78 + 556 − 3,735 = −3101 in astronomical numbering, or 3102 BCE. The equivalence is an assumption. The inscription supplies no independent sunrise instant.

## Testing night labels without changing the epoch

[Bhāskara on III.5](../index.html#c3.5), lines 4679–4687, distinguishes the elapsed count from the current day in a particular conversion. [Nīlakaṇṭha on the solar example](https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/ocr/1621529/56) takes the preceding sunrise for 1,643,524. The [lunar records](https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/ocr/1621529/55) do not specify an equivalent boundary. The online source book is unproofread OCR.

For greatest eclipse at 75° E let t be UT seconds plus 18,000, retaining any carry. Let d be the original integer UT residual. For each event test all five rules uniformly. A match means zero residual.

| Day label | Residual in days | Solar matches | Lunar matches |
|---|---|---:|---:|
| UT date | d | 8/8 | 0/5 |
| Local midnight | d + floor(t/86400) | 8/8 | 2/5 |
| Elapsed from 06:00 | e = d + floor((t−21600)/86400) | 8/8 | 0/5 |
| Current from 06:00 | e + 1 | 0/8 | 5/5 |
| Nearest 06:00 | d + floor((t+21600)/86400) | 8/8 | 5/5 |

Any local boundary later than 15:11:54 and no later than 19:28:47 gives the same matches when the evening takes the next date. The mean-clock rule is a retrospective diagnostic. These records cannot identify a unique historical convention. Greatest eclipse times need not coincide with recorded contact times. No record, epoch or engine result uses the proposed relabelling. See V04 in the [review](../index.html#commentary-issues).

## Clock boundary

JDN 588466 corresponds to Julian midnight JD 588465.5. Applying the existing 06:00 mean time and 75°43′ east convention gives JD UT 588465.539675926. The independent test selects a date. The fraction still comes from the inherited clock convention. The engine's geometric sunrise is a separate output.

## The night ending at sunrise

The [Siddhāntadīpikā on V.77, p. 331](https://archive.org/details/tdl.58526-mahabhaskariya-of-bhaskaracarya-with-the-bhas-ya-of-govindasvamin-and-/page/n467/mode/1up) gives the five lunar counts in verses 82–85. Reverse the word groups, preserving the two places of manu in 85a. All agree with the edition’s parenthetical numerals. The apparatus reports a non-numerical reading at 83. The editor describes the Travancore palm leaf 274 and T.931 transcript in the introduction, pp. lix–lxi. Neither a second scan nor the absence of a reported variant establishes unanimity of the manuscripts.

[Grahaṇamaṇḍana 26–30](https://archive.org/details/dshk_grahana-mandana-by-paramesvara-edited-and-translated-by-k-v-sarma-sanskrit-/page/n35/mode/1up) uses sunrise at new moon and sunset at full moon. A computational starting point leaves the calendar label of a night unspecified. Use vv. 14–15 to project Aśvattha onto the fixed engine meridian, 18/3240 turn west and latitude atan((2 + 18/60)/12). This is a test location, without any change to the motions or epoch.

In eclipse_review.py compare each catalogue maximum JD = 588466 − 0.5 + k + residual + UT seconds/86400 against the modeled horizon. For count k all five lunar maxima occur between sunset of k−1 and sunrise of k. None occur in the night beginning at sunset of k. Eight of eight solar maxima occur in daylight on k. The [NASA umbral magnitudes](https://eclipse.gsfc.nasa.gov/LEcat5/LE1401-1500.html) distinguish the slight eclipse in v.84 (+0.0362) from the penumbral event reported unseen in v.83 (−0.1089). Visibility depends on further conditions.

Separately compute conjunction or opposition with the unchanged engine. SE08157 and SE08159 precede sunrise, and LE08277 precedes the previous sunset by about 2.55 h. Ten of thirteen phases lie in those intervals. A phase time differs from the time of greatest eclipse. No record is shifted. The explicit rule connecting an observation at night to the count at dawn remains unverified.

The [phase audit](PHASES.md) compares SE08157, SE08159 and LE08277 with catalogue phases in UT and checks local contacts separately. The original greatest-eclipse comparison remains available in V04.

## Backtracking a Gregorian date

[Commentaries → Kali epoch evidence](../index.html#commentary-epoch) opens on today’s Chicago date. Use the date field to choose another day, or run `python3 kali_day.py 2026-12-28`. Omitting the date uses America/Chicago. The returned number labels the day from sunrise. An instant before local sunrise belongs to the previous count. The browser shows the engine’s geometric sunrise at the Laṅkā reference, independently of the choice of date label.

Start with the [recorded pairing attributed to Nīlakaṇṭha](https://www2.nao.ac.jp/~mitsurusoma/WS2014/subbarayappa.pdf#page=4) and [SE08238](https://eclipse.gsfc.nasa.gov/SEcat5/SE1401-1500.html). On 6 March 1467 Julian (15 March Gregorian), JDN 2,256,944, the reported Kali count is 1,668,478. The day number for 28 December 2026 Gregorian is 2,461,403. The intervening 204,459 days give 1,872,937 elapsed days. This is 267,562 weeks and three days, taking Friday to Monday. The ordinal label is 1,872,938.

Subtracting the elapsed count gives JDN 588466, Friday 18 February 3102 BCE Julian. This arithmetic is conditional on the recorded pairing. It neither assumes the engine epoch as input nor proves a physical conjunction. The eight solar controls agree. Using the five lunar UT dates without night relabelling gives 1,872,938 as an elapsed count, one too many. That numerical coincidence with the ordinal is a separate issue.

## Independent position check

The [planetary backtrack](SKY.md) uses seven positions from 28 December 2026, excluding the recorded day counts from the search. It finds no common match even within 1° per Sun-relative angle. The historical result above remains conditional on its calendar evidence.
