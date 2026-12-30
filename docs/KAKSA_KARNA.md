# Kakṣā and yojana-karṇa: I.6–9, II.10 and IV.39–40

**Investigative branch only.** Neither strict ABH_ROOT nor the frozen historical combined model is changed. This is an electronic-edition comparison, not a fresh palm-leaf manuscript collation. NASA's catalogue is downstream reference only; no modern positions, observer location, or fitted correction enter the native replay.

## 1. The original scale (I.6 and Bhāskara I)

Bhāskara's original Sanskrit commentary, [GRETIL composite edition](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm), cached lines 647–715:

> candramasaḥ liptā daśayojanāni

The minute of the *lunar* orbit is 10 yojanas. The multiplicative travel rule is 12 signs × 30 degrees × 60 minutes × 10 yojanas. The common yuga travel is therefore 57,753,336 × 216,000 = 12,474,720,576,000 yojanas. Sūryadeva [I.6](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!suryadeva.1.6.1) explicitly gives the same integer and 10 yojanas per lunar minute. Do not read the automated English numeral gloss of I.6 as 96 yojanas.

> iṣṭagrahakakṣyābhiḥ iṣṭagrahayojanakarṇāḥ ānīyante

The circumference of each orbit is common travel divided by **that body's** revolution count. Bhāskara immediately invokes Gaṇita II.10 (circumference 62,832 for radius 10,000), so the mean yojana-karṇa is that circumference × 10,000 / 62,832. The true karṇa is then the mean yojana distance multiplied by the settled dimensionless karṇa / jyā radius. Neither kakṣā itself nor an arbitrary scale factor is the radius.

| Quantity | Moon | Sun |
|---|---:|---:|
| Revolutions in yuga | 57,753,336 | 4,320,000 |
| Kakṣā (yojana) | 216,000 | 2,887,666.8 |
| Mean yojana-karṇa | 34,377.387319 | 459,585.370512 |
| Bhāskara example integer | 34,377 | 459,585 |

M/S = 4,320,000 / 57,753,336 = 0.0748008738404 exactly as a ratio of integers. The example gives 0.0748000913868, a difference of −0.000000782454. This tests the native conversion independently of the engine, rather than selecting a solar scale from NASA.

## 2. The five-planet exception is not for the luminaries (I.7)

Bhāskara explicitly says solar and lunar angular diameters use the corresponding true distance: *madhyamayojanakarṇena madhyamaḥ, sphuṭena sphuṭaḥ* (cached 757–759). For the five other planets he names *candrakakṣyāpramāṇaparimāṇāni* (775–803). His worked denominators are exactly 34,377 × (5,10,15,20,25) = 171,885, 343,770, 515,655, 687,540, 859,425. That reference construction is not authority to replace the Sun's or Moon's own karṇa.

The I.7 inverse-parallax illustration is an additional dimensional check, not initialization: 3′56″ and 52′30″ give an implied M/S = 236/3150 = 0.074920635; earth radii k×p/3438 are 525.800598 (Sun), 524.960103 (Moon) near the text's 525. Roundoff in that illustration is expected; no reference observation used in the replay.

The encoded *ghriñā* and the spelled Sanskrit numeral give 4,410 yojanas solar diameter; the GRETIL bracketed 4490 at line 756 conflicts with both, and IV.39 explicitly uses 4410. Earth diameter 1050 and Moon diameter 315 are retained.

## 3. I.8–9: metrology and angle versus distance

I.7–8 define 8,000 puruṣas per yojana, 96 aṅgulas / four hastas per puruṣa, 24° apakrama and 4.5° lunar vikṣepa. A simultaneous common change of length units multiplies the distances, diameters, axial height and signed cone margins by the same positive factor. The signs and normalized contact geometry cannot change. Changing only one distance would alter the source construction.

I.9 describes the five planets' first nodes (the opposite node six signs later), and gives the solar mandocca as 78°. Bhāskara discusses slow apsidal motion and extra transmitted periods, separately from I.6's karṇa rule. [Parameśvara I](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.1) and [Sūryadeva I](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!suryadeva.1.6) likewise discuss nodes and apsides. No new distance law follows; the original constants and historical profile remain frozen.

## 4. IV.39–40: independently reproduce the arithmetic

Original verses: [Golapāda IV.39–40](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya.4). Bhāskara's example (cached 7009–7032), with solar distance S and lunar distance M in yojanas, gives

    L = S D_E / (D_S - D_E)
    W = D_E (L - M) / L = D_E - (D_S - D_E) M/S

Parameśvara [IV.39–40](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.4) explicitly places the apex distance origin at the Earth's centre (*bhūgolasya madhyātprabhṛti*), and subtracts the true lunar distance (*candrasya sphuṭayojanakarṇena*). Both commentaries use the same law.

* S = 459,585; D_E = 1,050; D_S = 4,410.
* L = 143,620.3125; transmitted rounded L = 143,620.
* M = 34,377; L − M = 109,243 using transmitted L.
* W = 798.671146 using those transmitted integers, or 798.671693 without rounding L.
* The displayed W = 689 is inconsistent, as is the later solar karṇa 457,585. The latter gives W = 797.573194, not 689; it is not a competing source law. At the rounded inputs, shadow angular semidiameter is about 39.94′ (using 3438), Sun diameter 32.99′, Moon diameter 31.50′. No textual emendation asserted without manuscript collation. The code already implements the formula, rather than either inconsistent digit.

## 5. Blind rounding test

Only the integer *mean* radii visible in Bhāskara's example are substituted in a diagnostic replay (nearest and truncation coincide here). The first corrected angles, pāta, mandocca, jyā, original counts and diameters stay fixed; the existing first/second distance transfer and finite-cone contact minima are recalculated. This evaluates the historical combined profile (including its later corrections and existing penumbral extension), not a claim that Āryabhaṭīya itself defines a penumbral class. All native results and a SHA-256 digest precede the comparison to the frozen 2001–2100 catalogue matches. The local diagnostic logs keep each phase, each minimum, ingress and egress, six native seasons, ayana, boundary distances, declination direction, distances, lunar latitude, node and margins. No NASA label is used to choose a setting.

## 6. Results and decision

| Date | Native season / ayana | NASA | Frozen / rounded | Required edge | Frozen gap (yojana) | Rounded gap |
|---|---|---|---|---|---:|---:|
| 2023-04-06 | Vasanta / Uttarāyaṇa | none | penumbral / penumbral | penumbra | -4.938522 | -4.946377 |
| 2023-05-05 | Vasanta / Uttarāyaṇa | penumbral | partial / partial | outer | -20.616259 | -20.623620 |
| 2023-09-29 | Śarad / Dakṣiṇāyana | none | penumbral / penumbral | penumbra | -6.237288 | -6.244960 |
| 2024-10-17 | Śarad / Dakṣiṇāyana | none | penumbral / penumbral | penumbra | -57.493016 | -57.500088 |

| Group | Phases | Frozen / rounded matches | Changes | Max absolute gap shift |
|---|---:|---:|---:|---:|
| century | 1237 | 1170 / 1170 | 0 | 0.034517 |
| Śiśira | 200 | 179 / 179 | 0 | 0.034517 |
| Vasanta | 207 | 195 / 195 | 0 | 0.034458 |
| Grīṣma | 215 | 213 / 213 | 0 | 0.034470 |
| Varṣā | 211 | 201 / 201 | 0 | 0.034207 |
| Śarad | 205 | 193 / 193 | 0 | 0.034293 |
| Hemanta | 199 | 189 / 189 | 0 | 0.034334 |
| Uttarāyaṇa | 622 | 587 / 587 | 0 | 0.034517 |
| Dakṣiṇāyana | 615 | 583 / 583 | 0 | 0.034334 |
| -1 | 74 | 70 / 70 | 0 | 0.034447 |
| 0 | 74 | 70 / 70 | 0 | 0.034462 |
| 1 | 74 | 72 / 72 | 0 | 0.034469 |

All four remain open; none is repaired and no regression occurred. The largest shift is 0.034517 yojana across all 1,237 phases, and for the wrong edges the shifts are negative (slightly greater overlap). The three recurrence windows have 70, 70 and 72 correct of 74 each. Seasonal and ayana labels are not correction switches. The original construction fixes the scale; a common unit conversion is invariant. The earlier radius budget remains structural within the tested combined profile. This rules out circumference/radius confusion and example rounding as explanations under the frozen model, not every possible interpretation of the astronomical tradition. No unauthorized change was installed. The printed 689/457585 inconsistencies are source observations, not established manuscript readings.

Reproduce from the reference-blind century ledger:

```bash
python lunar_season_migration_audit.py > /tmp/arya-migration-native.json
python kaksa_karna_audit.py /tmp/arya-migration-native.json > /tmp/arya-kaksa.json
python -m unittest discover -s tests -p test_kaksa_karna.py
```

Native predictions SHA-256: `8b3d775379ebe2c98658827ce6d45bb5d879ffa618262a4c22f3742feafc9827`. Source passage hashes and all comparisons: [validation](../validation/kaksa_karna.json). Local structured logs are not published.
