# Pratyabdaśodhana — Bhāskara I's annual correction

## Source decision and scope

The purpose is to recover the elapsed civil days since the mean solar revolution completed, when the year count and civil-day count instead begin at Caitra bright-first dawn. This is an arithmetic conversion, **not** an observation-based displacement of the Sun, Moon, pāta or mandocca.

### Bhāskara I, Āryabhaṭīyabhāṣya III.10

Verified original IAST cache, lines 4986–5047 (Shukla/GRETIL). The definition at 4988–4989 is:

> caitraśuklapratipadi ardhodayāt ārabhya yāvat ādityaudayikasya maṇḍalagantavyasya bhogakālaḥ

Translation: the interval of the remaining circuit of the sunrise Sun, reckoned from the sunrise of bright-first Caitra. The word ardhodaya is treated here as the half-risen solar disc in the established sunrise clock, not a midnight epoch. The next lines explicitly use the rule of three: solar revolutions as divisor, yuga civil days as dividend; after division carry the remainder into ghaṭikās. Lines 4993–5000 distinguish remaining from elapsed time, before or after Caitra dawn. Lines 5002–5027 cite his Mahābhāskarīya I.22–23, 27–28, 30–31; lines 5028–5047 derive the planetary advances from the solar-day count. The annual elapsed-year count is not reset to zero.

[Verified commentary (GRETIL)](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm)

### Mahābhāskarīya I.22–35 and 40

The Sanskrit root and Govindasvāmin's commentary with Parameśvara's notes are presented in the [1957 Kuppanna Sastri edition transcription](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/01/); the [Shukla root edition](https://sa.wikisource.org/wiki/महाभास्करीयम्) provides a separate printed-text witness. The source is an electronic transcription of printed editions, not a fresh manuscript collation.

* I.22: **रुद्रैः ... रन्ध्रवसुवह्नि** = 11, and 389 divided by six thousand. Obtain total intercalary tithis, then whole intercalary months by division by 30.
* I.23–26: **रन्ध्रयमलैः ... रसराम** = 29 and 36; then 43/72000 (agni=3, veda=4; zero-zero-zero-two-seven). Add to five complete omitted tithis per year. The 1125 divisor converts the remainder to time since the most recent omission on a 64-tithi interval. If subtracting the remaining intercalary tithis crosses the omission, borrow one avama (I.24). I.25–26 give the weekday and omission accounting.
* I.27–28: **रन्ध्रकृतचन्द्र ... षट्सप्तपञ्च** = 149/576; combine with ten days per year, the fractional omitted-day quotient, and subtract 30 times intercalary months. A negative remainder is added rather than subtracted: **यदि तदधिकशुद्धं क्षेप्यमेवोपदिष्टम्** (the cached Bhāskara I reading).
* I.29–31: retain the completed solar revolutions as the grahatanū (360 times elapsed years); from Caitra's day count subtract the signed annual correction. Convert the resulting civil interval to solar days.
* I.32–35: Moon, node, apogee mixed fractions are detailed below. I.40 retains the three-sign apogee and six-sign Rāhu offsets, and discusses a one-day inclusivity correction for a whole-tithi input. Do not add a second day to an already exact sunrise timestamp.

### Govindasvāmin, Mahābhāskarīyabhāṣya

Commentary on I.22–23 (chapter transcription lines 85, 88–89): explicitly reduces the intercalary and sixth-avama fractions by the rule of three; on I.24 (97–101), specifies preceding Phālguna's end rather than the Sun's revolution end when counting omitted tithis. At I.27–28 (112–114), shows that the adjustment changes sign according to which sunrise/mean solar return precedes the other. At I.31 (123), calls the shortcut **स्थूलं, न सूक्ष्मम्** (coarse, not precise) and indicates that other factor/divisor combinations are more precise. At I.32–34 (127–129), explicitly gives the lunar correction sign, 270 and 113 for the nodal calculation, and the units of the mandocca terms. These numbers exactly reconcile with the frozen counts, not a modern calibration.

### Parameśvara, Siddhāntadīpikā

The supercommentarial notes printed with Govindasvāmin on I.29–30 (117, 120–121) distinguish the completed-revolution body of 360y from the local year fraction. The adjusted count gives elapsed fractional civil days after the solar revolution; if the correction is negative it is added. I.33–34 (130) specifies that the solar twentieth is that of the total containing 360 times the year count, and explains *vipūrvā liptikā* as arcseconds. I.40 (149) explains the limitation of the whole-tithi input and the non-universal character of the one-day addition. This supports a precise fractional route without a new day-origin or epoch.

### Śaṅkaranārāyaṇa, Laghubhāskarīya vivaraṇa

[Laghubhāskarīya I.4–8, 12–15](https://sa.wikisource.org/wiki/लघुभास्करीयम्_(शङ्करनारायणकृतविवरणेन_समलङ्कृतम्)): explains that lunar months minus solar months give intercalary months; lunar days minus civil days give avamas; subtract elapsed avamas from elapsed tithis to obtain the Kali civil-day count and count weekdays from Friday. He also warns that mixed lunar/solar month counts need care near an intercalation. Our test uses the exact mean solar-return count and mean lunation, not mixed month labels. The electronic text's parenthetical OCR numerals include inconsistent values; e.g. the digits printed adjacent to the civil-day verse do not match the number words. We use the verified Āryabhaṭīya revolution ledger and the exact fractions independently corroborated by the commentary, not the OCR digits.

## Exact reconstruction

Let D=1,577,917,500 civil days, S=4,320,000 solar revolutions, N=53,433,336 synodic months (Moon minus Sun). Then lunar tithi count T=30N=1,603,000,080, intercalary months A=N−12S=1,593,336, omitted tithis V=T−D=25,082,580.

I.22 yields the total excess tithis per solar year:

    30 A/S = 11 + 389/6000.

The I.23 omitted tithis per solar year:

    V/S = 5 + 29/36 + 43/72000.

The I.27 solar-civil difference:

    D/S − 360 = 5 + 149/576.

For elapsed year y:

    R = yD/S                           exact mean solar return
    M = floor(y(11+389/6000)/30)        elapsed intercalary months
    L = 360y + 30M                      tithi count of preceding mean new moon
    B = L D/T                          mean new-moon boundary
    C = ceil(B)                         first mean civil dawn on/after B

This is an explicitly chosen **mean** Caitra boundary; the first dawn can fall in the second mean tithi, and these dates are not claimed to be the true observed Caitra calendar. Equivalently C=L−floor(LV/T). Derive I.23–24 by splitting the sixth omitted-day fraction:

    (q,r)  = divmod(29y,36)
    (q2,r2)= divmod(2000r+43y,72000)
    v      = 5y+q+q2
    f      = r2/72000

The true interval between omitted tithis in mean tithi units is T/V=26716668/418043=63.9088993238. If fT/V is less than the intercalary tithis remaining at R, one omission falls between L and R: borrow one. Call this integer b. Thus the I.27–28 reconstruction is:

    Q = 10y + 149y/576 + q + q2 − b − 30M = R−C.

No new formula for an astronomical position is introduced; this is a rational reduction of the source fractions. Positive Q is subtracted from days since C; negative Q is added. At any fractional civil day t let g=t−C. Then g−Q=t−R exactly. I.29 and the exact III.10 rule of three produce total elapsed solar degrees:

    G = 360y + (g−Q)*360S/D = t*360S/D.

This retains the annual revolution count. Using the I.32–34/35 fractions, in degrees per solar day:

| Track | Source fraction reduction | Equals original |
|---|---|---|
| Sun | 1 | 1 |
| Moon | 13 + 83/225 − 11/(50×3600) | 2406389/180000 |
| pāta (retrograde) | −(1/20 + 1/270 + 113/(600×3600)) | −116113/2160000 |
| mandocca | 1/10 + 7/(9×60) + 11/(60×3600) − 1/(20×216000) | 488219/4320000 |

Note the subtractive arcseconds for Moon, retrograde node direction and the final tatpara term in apogee. These all reduce exactly to signed original revolutions divided by S. Multiply G by the coefficient and retain the I.4–5 quarter residues (0°, 0°, 90°, 180°); the original longitudes result.

## Actual findings: calendrical boundary errors, not a new orbital correction

The audit covers Kali solar years 0–5129 inclusive (through 2028 as two forward calendar-control years beyond 2026). It checks all four exact angles at both C and R, for 41,040 zero-error rational closures. There are 87 negative annual corrections and 81 instances in which the first mean dawn after the chosen new moon falls in mean tithi 2. These counts are specific to the stated mean calendar convention.

The historical 64-tithi approximation (I.23–24) causes missed borrowing at two checkpoints in this sweep:

| Kali solar year | Exact Q (days) | 64 approximation (days) | Error |
|---|---:|---:|---:|
| 813 | 4667/192 | 4859/192 | +1 day |
| 2764 | 1727/144 | 1871/144 | +1 day |

The exact borrow resolves both without changing any count. Neither occurs in 2021–26. At Kali year 3600, the exact native Caitra dawn is 22.25 days before the solar return; in Kali years 5126 and 5127 the differences are 5183/288 and 5425/192 days respectively. Treating Caitra dawn as a new mean solar origin would discard Q; treating all Q as positive is also wrong.

Bhāskara's I.31 shortcut subtracts one seventieth civil day and twice one fifth of the count in vighaṭikās (3600 per day). The exact factor is 207360/210389 solar days per civil day; the shortcut is 62093/63000. The excess is 4177/13254507000 solar days per civil day. This is the documented coarse rule, not a fitted astronomical constant. Apply only to the local annual interval, not cumulative Kali civil days. Use the precise ratio for the exact profile.

## Eclipse replay

All predictions are generated and hashed before opening NASA reference labels. The same direct jyā manda, inverse-jyā latitude and existing spatial cone classification are used for the baseline, exact annual and MB I.31 shortcut. No observer or modern initial state. NASA phases and catalogue types are references afterwards. Lunar penumbral-only events are outside the native umbral model; the native solar 'both' screen is not promoted to a validated hybrid path.

| Period | Phases | Exact matches (including non-eclipses) | Miss | Extra | Wrong type | All early |
|---|---:|---:|---:|---:|---:|---:|
| 2021–22 | 49 | 40 | 4 | 2 | 3 | 49 |
| 2023–24 | 50 | 41 | 2 | 3 | 4 | 50 |
| 2025–26 | 49 | 39 | 4 | 2 | 4 | 49 |
| Total | 148 | 120 | 10 | 7 | 11 | 148 |

All 148 exact phase times, geometries and classifications equal baseline. I.31 shortcut moves phase times by at most 9.976732 seconds; shifts lie from −9.976732 to +0.487827 seconds. Mean absolute phase lead/error is 219.027734 minutes (exact) and 219.106380 minutes (shortcut). It changes no class, and moving-cone gap differences are at most 0.00000134 yojana (numerical minimization). The shortcut moves all coordinates on the same one-dimensional native time path: it cannot materially change the syzygy geometry.

**2025–26 remaining ten**: LE09706 and LE09707 missed; SE09563 total vs NASA partial; SE09564 annular vs partial; SE09565 missed; LE09708 partial vs total (inner gap +0.896342 yojana); extra 2026-03-19 partial; SE09566 missed; LE09709 total vs partial; extra 2026-09-11 total. Every row is retained, including no-eclipse controls, in the JSON and Commentaries. No correction was fitted, no constants were changed and no discrepancy was suppressed.

## Reproduce

`python3 pratyabda_audit.py` generates `validation/pratyabda.json`. `AnnualClock(...)` is an executable exact alternative computation path; `AnnualClock(..., shortcut=True)` independently tests I.31. Diagnostic logs include the 5,130 annual checkpoints, source closure, frozen prediction hashes and case-by-case comparisons. Runtime logs are private. Both historical borrow discrepancies are resolved by exact source arithmetic; the astronomy discrepancies remain open.
