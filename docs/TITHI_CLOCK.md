# Bhāskara I's direct sphuṭatithi — ahargaṇa and phase-clock audit

[Interactive Commentary](../index.html#commentary-tithiclock) · [Reproducible audit](../tithi_clock_audit.py) · [Reviewed data](../validation/tithi_clock.json)

**Status:** original Āryabhaṭīya constants, elapsed Kali origin, native Jyā and manda are frozen. All ten recent eclipse discrepancies remain physically unresolved. The independent direct tithi route gives identical native roots; the later second corrected Moon improves the geometric quarter-phase comparison, not syzygy time.

## Original Sanskrit and witness

[Bhāskara I, Kālakriyāpāda III.3, III.5–6, III.10](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm), Shukla 1976 / Feller transcription, verified complete 7,296 lines and SHA-256. The online GRETIL edition was also checked for the exact III.5 passage. This is printed-edition verification, not independent manuscript collation.

| Cached lines | Sanskrit cue | Computational reading |
|---|---|---|
| 4383–86 | viśeṣaśeṣāḥ | Difference of the revolution counts gives the pair conjunction count. |
| 4588–90 | raveḥ ardhodayāt | Civil day from half-rise of the Sun to next half-rise. |
| 4679–87 | sa atītaḥ; śeṣaḥ vartamānaḥ | Separate elapsed count from current day label; no unconditional physical one-day offset. |
| 4688–91 | candrādityābhyām vinā sphuṭatithyānayanam | Direct true tithi without calculating the individual Sun and Moon longitudes. Lunar years: 4,452,778; reduce fractional year into months and tithi days. |
| 4691–96 | trirāśirahitam; phalasya dvādaśabhiḥ bhāge | Lunar anomaly from anomalistic turns minus three signs; phala in arcminutes / 12 gives tithi-nāḍīs. |
| 4697–4704 | adhikavarṣāṇi; ṛṇadhanavyatyāsam | Excess lunar years 132,778; subtract for solar years. Subtract two solar months and eighteen degrees for solar anomaly; reverse solar phala sign in tithi. |
| 4705–15 | madhyamabhuktyantareṇa; sphuṭabhuktyantareṇa | Mean/true relative speed proportion converts the remaining portion of tithi to civil time. |
| 4724–37 | ekopāyatā | The routes with and without omitted tithis/intercalary months are mathematically equivalent. |
| 4975–85 | kaliyugāhargaṇaḥ | Retain the epoch residues for apsis and node; quotient gives completed revolutions, remainder gives the angle. |

The III.6 line 4751 GRETIL parenthetical **5343336** is inconsistent with the independently transmitted 4,452,778 lunar years × 12 = **53,433,336** months, and I.3–4 Moon-minus-Sun revolutions. Treat the inconsistent decimal gloss as a transcription issue, not a new revolution count. No claim about its reading in every manuscript.

## Independent exact arithmetic

Use D = 1,577,917,500 civil days, L = 4,452,778 lunar years, X = 132,778 excess years, S = L−X = 4,320,000 solar years. N = 12L = 53,433,336 synodic months; T = 30N = 1,603,000,080 tithis. The mean synodic month D/N = 131493125/4452778 days; one mean tithi is D/T. No constants are inferred from reference data.

For fractional elapsed civil days d, the mean tithi count (not cyclic index) is n=360Ld/D. The lunar anomaly is (360(M−A)d/D−90°) modulo 360, using original lunar and apsis revolutions M and A. The solar anomaly is [360(L−X)d/D−78°] modulo 360; 78° comes from 2 × 30 + 18 in III.5. Reuse the original signed manda phalas P_M and P_S (arcminutes) with the preserved table and direct inverse-jyā equation.

For target tithi number q, the signed gap in **tithi-nāḍīs** is

    g(d) = 60(n−q) + P_M/12 − P_S/12.

These are fractions of a tithi, not fixed-length civil nāḍīs. The Bhāskara I rule converts the residue by mean/true relative gati, which in the implemented units is d_next = d − 12g/B, where B is the source-model true daily relative motion (arcminutes/day) evaluated across the native day. The one-step computation is the textual approximation; repeated evaluation and bisection are numerical controls, not a new transmitted rule.

The exact omitted-tithi share is n(T−D)/T. Subtract it from n to recover d. At an exact dawn d=integer, the elapsed day is already that integer; the ordinal current-day label floor(d)+1 must not be propagated as a one-day shift. All 2,378 fraction/label checks close exactly.

## Native results, reference blind

2021-01-01 to 2026-12-29 (exclusive, same frozen end window as recent audit). From the unchanged civil-date schedule, calculate every integer tithi boundary plus both quadratures. This is 2,224 integer tithi boundaries and 148 additional quadratures = 2,372 total. Each direct tithi root exactly matches the native engine root at representable precision. Max angular closure 1.28e−13°, max iterative discrepancy 0.0000805 seconds. A single gati step may differ by 14.220 minutes; refinement does not shift the native solution. All inputs, signed phalas, residues, daily rates, iterations and omitted fractions were logged. Hash native predictions before opening the NASA file or prior reference summaries.

## All four phases — independent reference comparison

[NASA GSFC Moon phases, 2001–2100](https://eclipse.gsfc.nasa.gov/phase/phases2001.html), UT to the minute. New and full phases rechecked against all 148 existing timestamps; 148 first/last quarters are new holdout observations of the tabulated calculated reference. No modern longitude, time or duration enters the forward pass. Per VIII.4–5, second lunar longitude is a **later geometry control**, not a replacement for calendar tithi. See [EVECTION.md](EVECTION.md). It vanishes exactly at 0°/180° but affects quadratures. A NASA quarter is geometric ecliptic longitude separation 90°/270°, not physical illumination fraction.

| Phase | Count | First MAE min | Later visual MAE min | Improved / regressed |
|---|---:|---:|---:|---:|
| New | 74 | 222.960948 | 222.960948 | 0 / 0 |
| First quarter | 74 | 290.865785 | 231.927154 | 48 / 26 |
| Full | 74 | 215.094519 | 215.094519 | 0 / 0 |
| Last quarter | 74 | 265.215143 | 206.202999 | 49 / 25 |
| Both quadratures | 148 | 278.040464 | 219.065076 | 97 / 51 |
| All | 296 | 248.534099 | 219.046405 | 97 / 51 |

Quadrature MAE improves 21.21%; maximum visual root displacement 337.600478 min. 254/296 original phases early, 295/296 visual phases early. The corrected **signed mean** remains −219.020937 minutes; the new correction is mostly periodic. No reference is used to select a profile. The later geometry does not change either syzygy, so it cannot close any of the ten recent eclipse discrepancies.

## Epoch-translation-independent diagnostic

For successive phase predictions p_i and reference times r_i, the interval difference is (p_{i+1}−p_i)−(r_{i+1}−r_i), invariant under a common translation of predicted timestamps. This is a diagnostic of the existing predictions, **not** a rerun of the physical orbit with a revised epoch.

Over 295 intervals, mean absolute interval residual is 236.260719 min first and 169.574337 min second (28.2% reduction); the latter ranges −331.540096 to +287.084994 min. A single common shift cannot correct every prediction. For any translation x the worst absolute residual is at least half the original residual range: for the visual phases that bound remains **240.159408 minutes**. This does not rule out every conceivable alternative astronomical epoch, and no such epoch is fitted or installed.

Existing century summaries (previously verified NASA phase tables; not regenerated from raw historical phase rows in this audit):

| Window | Number | Mean signed true-phase residual (min) |
|---|---:|---:|
| 401–500 | 2473 | +26.649327 |
| 1301–1400 | 2474 | −139.974086 |
| 1401–1500 | 2473 | −151.786977 |
| 2021–2026 | 148 | −219.027734 |

The century/window means differ by 245.677061 min across the range; no common translation can simultaneously reduce all mean absolute signed residuals below 122.838531 min. Historical NASA UT depends on uncertain ΔT (see [NASA ΔT](https://eclipse.gsfc.nasa.gov/SEpath/deltat.html)); do not interpret the differences as direct measurements of ancient phase or fit a new revolution rate. The audit excludes a mere constant output timestamp shift, not every model of secular variation.

## Reproduce

    python tithi_clock_audit.py --native-only > /tmp/tithi-native.json
    python tithi_clock_audit.py > validation/tithi_clock.json
    make test

The versioned evidence contains all 296 NASA UTC/UT phase timestamps, only calculated reference data. Logs remain local. Review both the first and later-geometric profiles including regressions. The clear next distinction is between invariant native arithmetic and actual accumulated orbital/rotational evolution; source-only evidence has not supplied a validated physical correction for the systematic lead.
