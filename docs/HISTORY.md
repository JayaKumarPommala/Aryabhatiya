# What dates Kali day zero?

[Interactive tests](../index.html#commentary-history) · [Numerical evidence](../evidence/history.json) · [Run results](../validation/history.json)

**Friday, 18 February 3102 BCE in the proleptic Julian calendar** is the single civil date that passes the strict eclipse screen below. The result depends on how transmitted day numbers are attached to events. The 1955 report uses this date as a premise. Today's seven positions alone still fail the [independent longitude test](SKY.md).

## A calendar calculation independent of the 1955 date

[origin_search.py](../origin_search.py) takes no date from the engine or the report. It runs before the historical model is loaded. The [eight solar counts and five lunar counts](EPOCH.md#independent-calendar-test) come from the published record of Parameśvara’s Siddhāntadīpikā. We use their elapsed day numbers and withhold proposed civil dates. The [earlier audit](EPOCH.md) used two centuries. This one searches 1–1500 CE and assigns dates after conversion to local time. This span includes the historical observers and a long earlier interval to test chance matches.

1. Read 3,539 solar and 3,611 lunar maxima from the [NASA solar](https://eclipse.gsfc.nasa.gov/SEcat5/SEcatalog.html) and [lunar](https://eclipse.gsfc.nasa.gov/LEcat5/LEcatalog.html) catalogues by Espenak and Meeus. For each, subtract the row’s ΔT in seconds and add 240 seconds per degree east. Carry midnight crossings into the date. Use 75° E as a reference meridian. Catalogue maxima are global. A time screen alone cannot establish local visibility.
2. For each solar count k, form the set of all local date numbers J minus k. Intersect the eight sets. This yields 93 candidate dates for day zero. Gītikāpāda I.3–5 and Bhāskara on I.5 give Wednesday plus 3 × (1,582,237,500 − 4,320,000) / 4 days, hence Friday. Twelve candidates survive.
3. Apply the earlier 06:00–18:00 daylight proxy to all eight events. Only JDN 588466 passes. For example, SE08087 on 9 November 1398 has local date number 2,231,990. Subtracting its elapsed count of 1,643,524 gives 588,466. This association is a search output. JDN identifies a date here, with no claim about the exact starting instant.
4. As a separate check on all twelve Friday candidates, count lunar maxima from 18:00 on the preceding date to just before 06:00 on each labelled date. The same origin alone passes all five. Two of those five maxima have the labelled local civil date. All five are on the preceding UT date. This convention was explored previously, so this is a consistency check using separate events. It cannot prove the historical meaning of the label.

| Origin in the wider solar screen | Strict solar | Solar 04–20 | Lunar nights |
|---|---:|---:|---:|
| 11 December 3927 BCE | 7/8 | 8/8 | 3/5 |
| 5 April 3402 BCE | 6/8 | 8/8 | 4/5 |
| 18 February 3102 BCE | 8/8 | 8/8 | 5/5 |

The strict and night results persist at 73° and 77° E. Removing elapsed day 1,647,156 gives three strict candidates. Each other single omission leaves the original one. The ninth solar date, Nīlakaṇṭha’s 1,668,478, coincides with a catalogue eclipse for every Friday solution. Its date alone cannot separate them. The older [phase disagreements](PHASES.md) remain open. Counting the first day as one shifts the inferred zero by one day.

## What the committee actually computed

I previously relied on [A. K. Bhatnagar’s review](https://insa.nic.in/writereaddata/UpLoadedFiles/IJHS/Vol50_2015_2_Art13.pdf#page=2). The [1955 committee report, pp. 253–254](https://archive.org/download/dli.csl.963/963.pdf#page=265) gives the premise and the direction of the calculation explicitly. The report discusses a possible historical back-calculation. Its numerical demonstration proceeds **forward**. The report’s own comparison longitudes and precession are input data. We reproduce the transformations and differences, without claiming to regenerate its underlying modern orbital elements from observations.

* Table 25. At the end of 17 February, Ujjayinī mean time, add 49°32′39″ to the report’s tropical means. Wrap to a turn, round to the nearest arcsecond and take the signed assumed minus rotated differences. The assumptions are 0° for seven mean tracks, 90° for the lunar apogee and 180° for the node. The scan shows a dash before Saturn’s 282°24′15.07″. Reading it as a negative sign gives 127°08′24″ after rotation. The positive reading yields the printed 331°56′54″ and +28°03′06″ error. The comparison reuses the midnight values even when discussing the sunrise convention.
* Table 26. Kālakriyāpāda III.10 supplies 60 × 60 elapsed years. Divide by 4,320,000 years to obtain 1/1,200. For each track, add its signed revolution count times 360°/1,200 to the phase at Kali zero. Mercury and Venus here denote śīghrocca. The [midnight witness, Mahābhāskarīya VII.21–22](https://www.wilbourhall.org/pdfs/BSS_VOL_I.pdf#page=128) supplies a separate period and the Mercury and Jupiter totals. The engine’s sunrise totals remain unchanged.

| Quantity | Midnight system | Sunrise system |
|---|---:|---:|
| Civil days per yuga | 1,577,917,800 | 1,577,917,500 |
| Mercury revolutions | 17,937,000 | 17,937,020 |
| Jupiter revolutions | 364,220 | 364,224 |
| Days for 3,600 years | 1,314,931.50 | 1,314,931.25 |
| Start in local mean time | 00:00 | 06:00 |
| Mercury at the end | 180° | 186° |
| Jupiter at the end | 186° | 187°12′ |

Both paths arrive at 21 March 499 CE, Ujjayinī mean noon. Subtracting either interval from that noon gives the corresponding starting time six hours apart. The reverse arithmetic inherits the report’s date. In the JSON, the local clock uses the civil date number plus the fraction elapsed since local midnight. These are not UT Julian dates. All 18 calculated entries of table 25 and 27 of table 26 agree with print to the second.

## Haridatta’s correction experiment

[K. V. Sarma, chapter I, p. 9 and Sanskrit footnote 1](https://www.rarebooksocietyofindia.org/book_archive/196174216674_10153030067961675.pdf#page=24) transmits the annual rule. Use Śaka 1948 − 444 = 1,504 completed years for 28 December 2026. Multiply each signed rate in arcminutes by 1,504, then divide by 60 to add degrees to the mean track. Sarma excludes the Sun. [Nambrath and Pai’s study of the Malayalam Parahitakaraṇam](https://doi.org/10.1177/00218286251346592) tabulates a solar term of +10/85. We keep that reading separate. The nodal correction applies to the retrograde amount before subtraction. It has no effect on the six longitude errors.

We pass the resulting means through the frozen longitude equations at 12:00 UTC using the same [seven inputs](../evidence/sky_20261228.json) and the calendar origin selected earlier. This isolates Haridatta’s mean rule within our implementation. A full reconstruction of his tabular system would also require its own manda and śīghra tables. The experiment has no role in selecting the date.

| Track | Annual arcminutes | Original error | Experimental error |
|---|---:|---:|---:|
| Sun | 0 | reference | reference |
| Moon | −9/85 | −1.902° | −3.952° |
| Lunar apogee | −65/134 | — | — |
| Lunar node | −13/32 | — | — |
| Mercury | +420/235 | −2.682° | +9.156° |
| Venus | −153/235 | +0.669° | −0.254° |
| Mars | +45/235 | −10.276° | −3.764° |
| Jupiter | −47/235 | +7.749° | +2.466° |
| Saturn | +20/235 | −10.341° | −8.102° |

All errors are signed geocentric model minus input relative to the Sun. The Jupiter–Saturn discrepancy falls from 18.090° to 10.568°. Mercury’s mean input changes by 44°48′. Its final error reverses sign and grows. No common agreement results.

## Parameśvara’s Kali-zero terms

Read [Dṛggaṇita I.i.24 and I.ii.1–6, Sarma edition, printed pp. 5–6](https://archive.org/download/dli.ernet.496115/496115-Drgganita.pdf#page=21). The mean rule adds the initial terms (dhruvas) after division. The values below show the starting terms before any subsequent nodal reversal. They do not replace the engine phases.

| Verse | Track | Reading | Wrapped starting value |
|---|---|---|---|
| 1 | Sun | +20′22″ | 0°20′22″ |
| 1 | Moon | +3°15′02″ | 3°15′02″ |
| 2 | Lunar apogee | 90° − 4°15′34″ | 85°44′26″ |
| 3 | Mars | +3′ | 0°03′ |
| 3 | Mercury | −3°44′ | 356°16′ |
| 3–4 | Jupiter | −(3° − 1′) | 357°01′ |
| 4 | Venus | −4° with no minutes | 356° |
| 4–5 | Saturn | +4°08′ | 4°08′ |
| 5 | Lunar node | 180° + 2°36′ | 182°36′ |

The Jupiter reading *ekakalonaṃ bhāgatritayam* gives three degrees less one minute. The numerical gloss reads 2°29″, inconsistent with the verse and with subtraction. We retain 2°59′ in the calculation. Sarma’s introduction, pp. xii–xiii, also identifies revised mean rules and sine tables. Substituting these initial values alone would mix two systems. They specify the assumed state at an origin and do not determine its date.

## Reproduction

Run from the repository root. Diagnostic logs stay local.

```sh
python3 origin_search.py
python3 historical_audit.py > /tmp/history-check.json
diff -u validation/history.json /tmp/history-check.json
make test
```

To regenerate [the catalogue extract](../evidence/eclipse_span.csv), save both NASA series for each century starting 0001, 0101, …, 1401. For example use [SE0001-0100.html](https://eclipse.gsfc.nasa.gov/SEcat5/SE0001-0100.html) and [LE0001-0100.html](https://eclipse.gsfc.nasa.gov/LEcat5/LE0001-0100.html). Run `python3 evidence/extract_span.py DIRECTORY` with lxml installed. Only event ID, Julian date, seconds of day in TD and ΔT in seconds are retained.
