# Frozen seasonal, ṛtu and ayana requirement

[Commentaries](../index.html#commentary-pipeline) · [Full source seasonal clock](SEASON_CLOCK.md) · [Reproduce](../lunar_seasonal_audit.py) · [Reviewed JSON](../validation/lunar_seasonal.json)

Every subsequent Āryabhaṭīya eclipse discrepancy investigation must report
native ṛtu, Uttarāyaṇa/Dakṣiṇāyana, solar longitude and distance to their
boundaries, solar declination and direction, lunar node axis, mandocca,
latitude and relevant contact geometry. Compare all phases, including
non-eclipses and opposite-ayana recurrences. This is a standing project
rule in AGENTS.md. No seasonal corrections, fitted constants, date offsets
or case-specific model selection. NASA stays downstream as reference only.

## Original source and boundary convention

Use the unchanged verified Sanskrit corpus, Bhāskara I on III.2
(*ṛtutrayam ayanam*), III.3 (relative revolutions), III.5
(*makarakarkaṭāditaḥ*; Laṭadeva's *makarāt rāśidvayagatadinakarabhogasthitisamānāḥ*)
and the distinction of true and mean solar motion.
Sources: [GRETIL critical-edition transcription](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm)
and [III.5 reader passage](../index.html#c3.5). The cached witness is
digest-verified; this is a computational rereading, not fresh physical
manuscript collation.

| Ṛtu | Native Sun longitude (half-open, mod 360°) | Ayana |
|---|---|---|
| Śiśira | [270°,330°) | Uttarāyaṇa |
| Vasanta | [330°,360°) plus [0°,30°) | Uttarāyaṇa |
| Grīṣma | [30°,90°) | Uttarāyaṇa |
| Varṣā | [90°,150°) | Dakṣiṇāyana |
| Śarad | [150°,210°) | Dakṣiṇāyana |
| Hemanta | [210°,270°) | Dakṣiṇāyana |

Let a = (true solar longitude − 270°) mod 360°. The seasonal index is
floor(a/60), ayana index floor(a/180). Distance forward/backward to the
season boundary follows a mod 60°; ayana follows a mod 180°. Solar
declination uses the existing tabulated jyā of the fixed obliquity,
not modern seasonal dates. Uttarāyaṇa means increasing declination
during its interior; Dakṣiṇāyana means decreasing declination. At the
exact boundary the half-open category denotes the ensuing course.
Neither term is merely a sign of declination. The native fixed-zodiac
convention is not the modern tropical solstice. IV.36's local rise/set
correction is not applied to geocentric lunar contacts.

## Replay all 222 lunar phases (36 NASA eclipses)

The 74 anchor lunar phases and their previous/next source-derived
223-lunation recurrence windows are independently rephased with the
unchanged historical combined geometry. Native source labels, true/mean
season, declination, nodal argument and axis modulo 180°, lunar anomaly,
latitude, distances, shadow diameter and signed gaps are logged at
syzygy, moving edge minima and any existing first/last contacts, before
opening the NASA catalogue. The old baseline classifications and
gap residuals are unchanged. Historical combined is not strict ABH_ROOT:
it already includes disclosed later rules. No new rule is installed.

| Date | True Sun ° | Ṛtu | Ayana | Native lunar latitude ° | NASA → baseline |
|---|---:|---|---|---:|---|
| 2023-04-06 | 351.998 | Vasanta | Uttarāyaṇa | +1.416 | none → penumbral |
| 2023-05-05 | 20.803 | Vasanta | Uttarāyaṇa | −0.908 | penumbral → partial |
| 2023-09-29 | 161.392 | Śarad | Dakṣiṇāyana | −1.607 | none → penumbral |
| 2024-10-17 | 179.981 | Śarad | Dakṣiṇāyana | +1.542 | none → penumbral |

The four contemporary mismatches are 2/37 in each ayana.
They are 2/12 in Vasanta and 2/13 in Śarad, with zero mismatches among
the other 49 phases. Across all 222:

| Ṛtu | Phases | NASA eclipses | Mismatches |
|---|---:|---:|---:|
| Śiśira | 36 | 5 | 0 |
| Vasanta | 37 | 7 | 3 |
| Grīṣma | 39 | 6 | 0 |
| Varṣā | 37 | 6 | 0 |
| Śarad | 39 | 9 | 7 |
| Hemanta | 34 | 3 | 0 |

Uttarāyaṇa: 3/112 mismatches; Dakṣiṇāyana: 7/110. All ten
classification discrepancies (seven extras, three type mismatches)
occur within Vasanta or Śarad, despite 20 reference eclipses in the
other seasons. These are opposite 60° bands centred on native
0° and 180°. They are not evidence of a seasonal correction law:
recurrence neighbours are intentionally correlated and the node moves.
Nine phases have different mean versus true season labels; one differs
in ayana, supporting the need to label true and mean separately.

## Half-year transfer

All 204 within-window six-lunation pairs are checked, not just the
known errors. 198 pairs have opposite ayanas and 198 opposite signed
lunar latitudes. Two pairs are mismatched at both ends:
2005-03-25 → 2005-09-18 and 2023-04-06 → 2023-09-29.
In the latter, the native Sun advances 169.394° and latitude changes
from +1.416° to −1.607°; both are weak false penumbral contacts with
clearances −4.938522 and −6.237288 yojanas. This is a source-count
Sun–Moon–pāta recurrence diagnostic, not a date-specific adjustment.

**Conclusion:** seasonal concentration is a genuine pattern in these
three recurrence windows. It does not establish causation by season
or justify tuning the eclipse bounds. Preserve the four contemporary
discrepancies and the unchanged 70/74 lunar result.

Reproduce:

    python lunar_seasonal_audit.py > validation/lunar_seasonal.json
    python -m unittest discover -s tests -p test_lunar_seasonal.py -v

NASA reference: [Lunar Eclipse Catalog](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html).
Raw logs are private and ignored by version control.
