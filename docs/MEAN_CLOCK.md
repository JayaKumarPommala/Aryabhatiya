# Mean Sun–Moon clock: bhagaṇa, ahargaṇa, avama, adhikamāsa

[Interactive Commentaries](../index.html#commentary-meanclock) · [Reproducible diagnostic](../mean_clock_audit.py) · [Reviewed results](../validation/mean_clock.json)

**Result: no new eclipse fix.** The strict ABH_ROOT remains frozen. The existing combined historical profile retains 49/49 recent and 144/148 full 2021–26 type classifications. The remaining mean-relative timing bias is not explained by a dropped calendar carry or a completed-year rounding convention. The fractional-year control is not adopted.

## 1. Source layers and scope

* Āryabhaṭīya I.3–5 and III.3, 5–6, 10 with Bhāskara I, [Shukla/Feller GRETIL edition](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm): cached commentary lines 4383–86 (difference of revolution counts), 4688–4715 (direct tithi), 4724–37 (equivalence of routes with/without intercalation and omitted tithis). The full cached 7,296-line digest was rechecked. See the earlier [tithi audit](TITHI_CLOCK.md).
* [Parameśvara, Siddhāntadīpikā after Mahābhāskarīya V.77, vv.5–7, 93–94](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/13/), read the Sanskrit online. The lunar correction retains four fifths, nodal eleven twelfths, apsidal the whole; no solar śaka correction. At v.93, *kālāntare tu saṃskāraś cintyatām* — consider corrections at a later time. V.94 explicitly discusses different civil-day counts in other schools. This is historical correction, not permission to adjust Āryabhaṭa's original rates. Haridatta's rule is for completed years; [Sarma, Kerala School of Astronomy, 1972, pp.8–9](https://www.rarebooksocietyofindia.org/book_archive/196174216674_10153030067961675.pdf#page=24).
* [Parameśvara's Dṛggaṇita, I.i.10–24, I.ii.1–2, K. V. Sarma ed., 1963, pp.2–5](https://exhibits.cooponscitech.in/files/original/38994/Drgganita_of_Paramesvara.pdf): a separately revised observational canon. Checked the printed OCR numerals and page image of p.5 (I.i.22–24, I.ii.1–2). Some earlier page images could not be retrieved. Compare the [dual-notation transcription](https://sankara.net/katapayadi/source-notes/drgganita/screen.html) for the earlier ratios; no new manuscript collation or independent full-page verification is claimed. The operative words in I.i.24 specify multiplying the day count, dividing by the body's divisor, and including Kali-origin offsets. I.ii.1 explicitly gives additive solar and lunar zero positions. The distinct rule is not a missing ABH step.

## 2. Every elapsed dawn, 3102 BCE to 2026-12-29

Original counts: D = Earth rotations − solar revolutions = 1,577,917,500 civil days; S = 4,320,000; M = 57,753,336. N = M−S = 53,433,336 synodic months, T = 30N = 1,603,000,080 tithis. A = N−12S = 1,593,336 excess lunar months and V = T−D = 25,082,580 omitted tithis over a mahāyuga. The zero mean elongation follows from the frozen three-quarter residues. Mean year = 210389/576 days; month = 131493125/4452778 days; tithi = 26298625/26716668 days.

At integer native elapsed day d, use Euclidean division with common denominator D:

    (q_s,r_s) = divmod(12 S d,D)
    (q_a,r_a) = divmod(A d,D)
    (q_l,r_l) = divmod(N d,D)
    (q_t,r_t) = divmod(T d,D)
    (q_v,r_v) = divmod(V d,D)

Because N = 12S + A, q_l = q_s + q_a + floor((r_s+r_a)/D), r_l = (r_s+r_a) mod D. **The carry is not an extra month to be inserted into the engine.** It is the necessary algebraic carry when separate fractional shares are added. The first case is day 30, where both separate whole counts are zero yet one full lunar month has elapsed. There are 936,373 such carries over 1,872,939 native dawns (including day zero).

Since T = D + V, q_t−q_v = d and r_t=r_v. The inverse from the completed tithi count alone also closes on this grid:

    d = q_t − floor(q_t V/T) = ceil(q_t D/T).

This identity is for **integer elapsed dawns** and must not be confused with assigning the current ordinal day label to a fractional instant. Because q_t = floor(Td/D), the upper endpoint q_t D/T lies in (d−1,d]. For fractional days retain the remainder (see earlier direct tithi audit). The exact sweep to day 1,872,938 inclusive gives zero failures in every identity. The current native-day label derives from the existing epoch and 2026-12-29 noon UT, not a newly observed epoch.

| Day | Whole solar months | Whole excess months | Whole lunar months | Whole tithis | Omitted tithis | Reconstructed d |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 30 | 0 | 0 | 1 | 30 | 0 | 30 |
| 1,651,700 | 54,264 | 1,667 | 55,931 | 1,677,955 | 26,255 | 1,651,700 |
| 1,872,938 | 61,532 | 1,891 | 63,423 | 1,902,710 | 29,772 | 1,872,938 |

The native phase computation already retains exact revolution remainders. Deliberately omitting the carry would cause an integer-month discrepancy, not the observed small timing residual. No output is shifted.

## 3. Completed Śaka year versus fractional-year control

Let Y = floor(d S/D) − 3179 − 444. The already transmitted historical profile applies (−36/425, −65/134, −143/384) arcminutes per Y to mean Moon, apsis and eastward pāta respectively. Reproduce the source checkpoint d=1,651,700, elapsed Śaka 1343: −76.150588′, −436.082090′, −334.783854′. This is the known historical correction, not chosen against NASA.

For sensitivity only, substitute Y*=d S/D−3179−444 (no rate or intercept change relative to the continuous convention). The unfinished-year mean Sun–Moon difference is bounded by 36/425′ = 5.082353″; apsis and node have corresponding source-rate bounds. A continuous profile is **not** asserted as a transmitted rule, and its use in predictions would extend the historical correction. It is intentionally not adopted. Recompute manda, projection, visual syzygy and finite-tangent geometry independently at every root, rather than simply adding a timing offset.

The native pass hashes all 296 phase roots and 296 finite cone searches (148 per historical profile, including no-eclipse controls) before loading external reference files. The strict root times are included independently. After freeze compare the same NASA GSFC [phase](https://eclipse.gsfc.nasa.gov/phase/phases2001.html), [solar](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html) and [lunar](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html) reference labels, with previous finite-tangent classifications cross-checked row by row.

| Window | Strict root phase MAE min | Combined historical MAE min | Fractional control MAE min | Max phase change s | Class matches historical/control |
|---|---:|---:|---:|---:|---:|
| 2021–26 (148) | 219.028 | 30.556 | 30.639 | 15.468 | 144 / 144 |
| 2025–26 (49) | 217.863 | 30.544 | 30.627 | 15.468 | 49 / 49 |

No class changes, no additional repairs, no regressions in type. Fractional control slightly **worsens** phase MAE. Historical finite-tangent full classification and the earlier limited hybrid-only 146/148 taxonomy are distinct; the latter is unchanged.

## 4. Longer-term same-clock check, NASA reference only

Independent 16-point windows, every 24 days, 600–2000 CE at 200-year intervals plus 2026, using the existing DE441 geometric state-vector cache. Historic correction is not back-extrapolated before its 522 CE anchor. Native epochs and mean-relative angles computed and hashed before accessing the 144 reference samples. For each, compare native mean Moon minus mean Sun against the instantaneous osculating two-body mean proxy, in the reference EMB orbital plane. Common longitude-zero yaw cancels. Angular wrap closure verifies that the difference between residuals is precisely the transmitted mean-Moon correction, not any fitted term.

| CE | Strict root circular mean residual ′ | Historical circular mean residual ′ |
|---:|---:|---:|
| 600 | 4.450 | −2.136 |
| 800 | 26.181 | 2.654 |
| 1000 | 45.978 | 5.510 |
| 1200 | 60.184 | 2.775 |
| 1400 | 72.734 | −1.616 |
| 1600 | 85.769 | −5.517 |
| 1800 | 99.115 | −9.113 |
| 2000 | 110.653 | −14.516 |
| 2026 | 112.123 | −15.248 |

This is consistent with the separate 49-phase estimate (−15.848′). The historical profile counteracts the original secular drift, but after 1400 its sampled mean residual becomes progressively more negative. Proxy sample ranges are large (about 128–161′); a circular mean of 16 sparse samples is not a unique physical mean element or sufficient evidence to fit a revised rate, epoch, or acceleration. Ancient UT includes uncertain Earth rotation. Do not extrapolate these trends outside the sample windows.

## 5. Why Dṛggaṇita cannot be installed under the freeze

The later treatise has *new* leading ratios of turns per day, before prescribed small periodic corrections. Compare precisely:

| Body | Original turns/day | Dṛggaṇita leading ratio |
|---|---|---|
| Sun | 576/210389 | 116/42370 |
| Moon | 78898/2155625 | 143/3907 |
| Lunar apsis | 488219/1577917500 | 74/239171 |
| Pāta (eastward signed) | −116113/788958750 | −29/197041 |

All four differ exactly. Dṛggaṇita I.ii.1 gives +20′22″ for Sun, +3°15′02″ for Moon; mean-relative Kali-zero separation = +2°54′40″, instead of original zero. This is not a common zero-longitude rotation. The manuscript-based critical edition itself prescribes altered mean motions and dhruvas, plus small correction periods, not merely a computation order. We list the leading ratios only; no Dṛggaṇita prediction, periodic corrections, offset or rate is applied. The distinction confirms why importing this later observational canon would change the original constants. It does not prove that the revised historical canon supplies accurate 2026 eclipses.

## 6. Reproduction

    python mean_clock_audit.py > validation/mean_clock.json
    make test

The diagnostic log includes 5,130 selected calendar traces (every native year boundary and selected day controls), exact full-sweep closure, independent native roots and contact geometry, source ratios, frozen prediction SHA-256, 148 phase comparisons, 144 same-clock reference analyses and completion. The all-day loop checks every integer day but does not publish millions of repetitive lines. All reviewed rows and negative findings are included in Commentaries. No constants, epoch, geometry kernel, prior reports, modern observed initialization, or observer locations changed.
