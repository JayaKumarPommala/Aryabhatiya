# The 3,600 solar-year checkpoint (III.10–11)

## Text and chronological inference

The checked-in composite Sanskrit edition (K. S. Shukla 1976, GRETIL electronic transcription) preserves Bhāskara I's exposition. [Root text](https://textgridrep.de/browse/49kdx.0?lang=en), [commentary](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm). The numbered lines below refer to the verified local source, not to a newly collated manuscript.

**III.10**

> ṣaṣṭyabdānām ṣaṣṭiḥ yadā vyatītāḥ trayaḥ ca yugapādāḥ |
> tryadhikā viṃśatiḥ abdāḥ tadā iha mama janmanaḥ atītāḥ ||

Independent translation: When sixty sets of sixty years and three yuga-quarters had elapsed, twenty-three years had elapsed since my birth.

Bhāskara (4963–4974) interprets sixty multiplied by sixty and names the preceding three quarters as 3,240,000 years. This is a stated age/elapsed-time relationship, not a record of a conjunction or a measured epoch. He explains that retaining the elapsed span permits past and future positions to be calculated without loss of the tradition.

Bhāskara (4975–4985) explicitly discusses the lunar apogee and node offsets if using the Kali count instead of the full Kṛta-origin count: **candroccasya rāśitrayam, rāśiṣaṭkam ca rāhoḥ kṣepaḥ**. The three signs for lunar apogee and six for Rāhu are already present in the frozen clock. The Wednesday full-yuga weekday becomes Friday at Kali zero. He explains multiply-by-revolutions and divide-by-yuga-days, keeping the remainder for the mean longitude. His subsequent pratyabdaśodhana exposition (4986–5000) computes the time of completion of solar revolutions with the same ratios, compared with the Caitra-bright calendar year boundary. This is a calendrical reduction, not authorization to reset the clock or alter a mean rate.

**III.11**

> yugavarṣamāsadivasāḥ samam pravṛttāḥ tu caitraśuklādeḥ |
> kālaḥ ayam anādyantaḥ grahabhaiḥ anumīyate kṣetre ||

Independent translation: Yuga, year, month and day commenced together from the beginning of Caitra's bright half; time is without beginning or end, and is inferred from the planets and stars in the celestial field.

Bhāskara (5053–5056) explains the coincident origins. This does not imply all annual solar-return instants are conjunctions. I.4–5 prescribe the original Laṅkā sunrise and equal quarters; I.3–4 give the revolution ledger. III.6 defines the human solar year.

## Exact arithmetic before reference access

Earth turns minus solar turns = 1,577,917,500 civil days per 4,320,000 solar years. A solar year is 210389/576 days; 3600 solar years are 5259725/4 = **1,314,931.25 days**. The full count is 3,243,600 years, and the birth-year count by subtraction is 3577 (not an independently identified birth instant).

With the project's existing conventional Kali UT mapping only, the checkpoint is JD 1903396.789675926, Julian 21 March 499 06:57:08, proleptic Gregorian 22 March 499 06:57:08 (rounded nominal UT; no historical time measurement implied). No independent date proof follows from the conditional conversion.

For revolution count n (signed for pāta), native longitude is 360 × frac(3n/4 + nt/D). At t*=3600 D/S its exact remainder is:

| Track | Kali zero | 3600-year checkpoint | Counterfactual jump if set to zero |
|---|---:|---:|---:|
| Sun mean | 0° | 0° | 0° |
| Moon mean | 0° | 280.8° | +79.2° |
| Lunar mandocca | 90° | 35.7° | −35.7° |
| Pāta | 180° | 352.2° | +7.8° |

The unchanged direct manda yields Sun 2.101125°, Moon 285.349880°, elongation 283.248755°. No mean or true conjunction. An arithmetic rebase retaining the actual checkpoint state, λ(t*) + 360n(t−t*)/D modulo 360, closes exactly in all 136 rational tests. The all-zero reset would corrupt the phase, even if a relative reference residual happened to be small. No counterfactual is propagated.

## Reference only — historical windows

The forward predictions are serialized and hashed before reading the existing JPL DE441 cache, 29 windows of 16 epochs each, 24 days apart (464 comparisons). The cache's state-vector-derived osculating mean proxies are not an analytical mean theory or a uniform ancient UT observation. Common longitude origin cancels from the relative longitude. The comparison does not refit any angle, rate, time or orientation.

| Window | Mean elongation residual ° | True elongation residual ° | Pāta relative to Sun ° | Lunar apsis relative to Sun ° |
|---|---:|---:|---:|---:|
| 3102 BCE | −9.000426 | −9.038595 | −24.290721 | −11.245517 |
| 400 CE | −0.274002 | −0.269088 | −0.749509 | −1.238452 |
| 499 CE | −0.079856 | −0.127572 | −0.132046 | −0.470565 |
| 600 CE | +0.074168 | +0.030988 | +0.553712 | +1.826664 |
| 2026 CE | +1.868724 | +1.817934 | +9.475641 | +13.035433 |

499 is second nearest zero by absolute circular mean; 600 is marginally closer. At 499 the 16 individual mean residuals span −1.022435° to +1.265801° (10 negative, 6 positive, sample SD 0.757525°, median −0.305998°). Leaving out one sample gives arithmetic means −0.169558° to −0.017009°. Four consecutive four-sample means: +0.119593°, −0.296633°, −0.097948°, −0.044403°. The closest available reference epoch precedes the exact checkpoint by 0.789676 day; the exact instant is not sampled. The window is not a precise zero-crossing date. The small relative residual is consistent with near alignment around the historical author era, but cannot establish a fitted epoch or an exact observation. The separate Sun and Moon mean-coordinate residuals in this reference frame are about −20.66° and −20.74°, and must not be interpreted as errors in a shared absolute zodiac origin.

The source clock remains continuous; the 148 early recent phases and outstanding eclipse cases are unchanged. The long-term sign change is a genuine diagnostic of the mean-state difference, not a season-dependent phase correction or permission to tune a constant. Historical eclipse geometry is not proven by mean-state proximity.

## Reproduce

Run `python3 epoch_499_audit.py` and compare to `validation/epoch_499.json`. Source, predictions and frozen kernels are hashed; the native pass is tested without file access to the reference. Every comparison, source checkpoint and exact rebase is traced through `diagnostics.investigation`; runtime logs remain local. [NASA/JPL Horizons](https://ssd.jpl.nasa.gov/api/horizons.api) is reference only.
