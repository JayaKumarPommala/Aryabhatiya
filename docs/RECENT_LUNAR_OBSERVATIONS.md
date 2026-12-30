# Recent recorded lunar eclipses: 2023–2026

[Commentaries](../index.html#commentary-pipeline) · [Observation register](../evidence/recent_lunar_observations.json) · [Reviewed JSON](../validation/recent_lunar_observation.json)

**Scope:** verify actual reported lunar eclipses, not just the NASA prediction catalogue. Every catalogue-listed lunar eclipse through 2026 in this window has a post-event photograph or observing report. The frozen historical combined model has later transmitted corrections and an explicit penumbral extension; it is not original-only ABH_ROOT. Strict ABH_ROOT umbral class is shown separately from the prior pipeline. No observation, observer location, modern ephemeris, new formula or constant entered the native replay. The full century and recurrence controls are retained; this new observation search is restricted to 2023–26.

## Method and source boundary

Āryabhaṭīya III.2–5 supplies native seasonal/ayana context, IV.3 latitude and IV.39–42 umbral shadow and contacts. Use the pre-existing pipeline without changes. The [prior inverse ledger](LUNAR_INVERSE_GEOMETRY.md) and source hashes are unchanged, and the century native ledger is reverified. Recompute all 50 lunar phases and the three independent moving minima, ingress/egress and minimum axis. Log native season, ayana, true/mean Sun, distance to native season/ayana boundaries, solar declination direction, signed node and lunar latitude, mandocca and shadow contacts. Hash the native predictions before opening reference observation sources and catalogue results. The independent native center minimum is compared to catalogue greatest in UT (catalogue TD minus integer ΔT); this is not equating greatest to opposition. UT/UTC is treated nominally at the precision of this check; timestamps and phase observations are not a revised time calibration.

NASA GSFC [catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html) greatest and duration are **reference calculations** (Eclipse Predictions by Fred Espenak and Jean Meeus). They are not substitutes for actual measured contact times. Photographs and field reports corroborate the event class. Camera times are not guaranteed precision contact observations; a crater immersion is a lunar-surface event, not a whole-disc U1. The May 2023 Moscow timestamp is conditional on a camera set to local time; no calibrated photometry asserted. The three non-event controls have no catalogue event and no independent photographic proof of absence. No negative observation invented.

## Recorded events and timings

| Date | Recorded class | Historical combined | Strict umbral | Native greatest UT | Catalogue greatest difference (min) | Source |
|---|---|---|---|---|---:|---|
| 2023-05-05 | penumbral | partial | total | 17:59:56 | +37.07 | [Pruthu Vanara, EarthSky Community Photos](https://earthsky.org/earthsky-community-photos/entry/58373/) |
| 2023-10-28 | partial | partial | total | 20:48:26 | +34.36 | [EarthSky post-event image collection](https://earthsky.org/todays-image/hunters-moon-eclipse-photos-october-28-29-2023/) |
| 2024-03-25 | penumbral | penumbral | none | 07:47:52 | +35.12 | [West Jersey Astronomical Society / SJAstro observation](https://wasociety.us/SJAstro/penumb_25-March-2024.htm) |
| 2024-09-18 | partial | partial | none | 03:19:49 | +35.63 | [Prairie View A&M Solar Observatory](https://www.pvamu.edu/pvso/cosmic-corner/total-lunar-eclipse-1/) |
| 2025-03-14 | total | total | none | 07:21:41 | +23.00 | [ALPO field report, Matthew L. Will](https://alpo-astronomy.org/content/Eclipse/Reports/2025-03-14/2025-03-14-MttWill.pdf) |
| 2025-09-07 | total | total | none | 18:38:35 | +26.86 | [NASA astronaut photograph ISS073-E-611649](https://eol.jsc.nasa.gov/SearchPhotos/photo.pl?frame=611649&mission=ISS073&roll=E) |
| 2026-03-03 | total | total | partial | 12:02:02 | +28.41 | [ALPO field report, Greg Shanos](https://alpo-astronomy.org/content/Eclipse/Reports/2026-03-03/2026-03-03-GrgShns.pdf) |
| 2026-08-28 | partial | partial | total | 04:35:05 | +22.27 | [ALPO David Teske crater timings](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/DavidTeske-LETimingReport.pdf) |

Every date is detected, seven of eight event types match. Three additional predicted penumbral events (2023-04-06, 2023-09-29, 2024-10-17) lack a catalogue entry; the full 50-phase comparison is 46/50. In 2025–26 four of four event types and all 25 lunar phases match, but all greatest times are late by 22.27–28.41 min (mean 25.14 min). Overall greatest-time bias +30.34 min. Strict umbral matches 41/50 across the window; in 2025–26 all four recorded eclipses have incorrect strict umbral class. Do not present combined results as pure original-constant Arya predictions.

| Date | Native / catalogue penumbral duration (min) | Native / catalogue umbral duration | Native / catalogue totality |
|---|---:|---:|---:|
| 2023-05-05 | 272.8 / 257.5 | 58.9 / 0.0 | 0.0 / 0.0 |
| 2023-10-28 | 286.9 / 264.6 | 115.6 / 77.4 | 0.0 / 0.0 |
| 2024-03-25 | 288.0 / 279.1 | 0.0 / 0.0 | 0.0 / 0.0 |
| 2024-09-18 | 274.0 / 246.3 | 113.1 / 62.8 | 0.0 / 0.0 |
| 2025-03-14 | 355.0 / 362.6 | 202.3 / 218.3 | 56.5 / 65.4 |
| 2025-09-07 | 336.0 / 326.7 | 214.7 / 209.4 | 82.0 / 82.1 |
| 2026-03-03 | 341.5 / 338.6 | 202.9 / 207.2 | 51.4 / 58.3 |
| 2026-08-28 | 336.2 / 337.8 | 192.9 / 198.1 | 0.0 / 0.0 |

## Actual timestamped stage evidence

| Observation UT | Record | Predicted stage at observation | Comparison | Native boundary later than observation (min) |
|---|---|---|---|---:|
| 2023-05-05T17:22:00 | [penumbral](https://commons.wikimedia.org/wiki/File:Penumbral_Lunar_Eclipse_2023_May_5-6.jpg) — minute precision; author's explicit UTC | penumbral | match | — |
| 2023-05-05T17:50:27 | [penumbral](https://commons.wikimedia.org/wiki/File:Penumbral_lunar_eclipse_05.05.2023_from_Moscow,_Russia_(02).jpg) — conditional camera time assuming Moscow local UTC+3; author's phase description, not calibrated photometry | partial | mismatch | — |
| 2024-03-25T07:13:00 | [penumbral](https://wasociety.us/SJAstro/penumb_25-March-2024.htm) — photograph at 03:13 EDT; minute precision | penumbral | match | — |
| 2024-09-18T01:25:00 | [penumbral](https://www.pvamu.edu/pvso/cosmic-corner/total-lunar-eclipse-1/) — observed faint shading; not P1 measurement | penumbral | match | — |
| 2025-03-14T06:35:00 | [total](https://alpo-astronomy.org/content/Eclipse/Reports/2025-03-14/2025-03-14-MttWill.pdf) — observer's totality description; minute precision | partial | mismatch | 18.43 |
| 2025-09-07T17:26:31 | [partial](https://eol.jsc.nasa.gov/SearchPhotos/photo.pl?frame=611649&mission=ISS073&roll=E) — NASA ISS acquisition time and partial-phase caption; compare phase only, no spacecraft geometry applied | partial | match | — |
| 2026-03-03T11:04:00 | [total](https://alpo-astronomy.org/content/Eclipse/Reports/2026-03-03/2026-03-03-GrgShns.pdf) — ALPO report labels photograph onset of totality; minute precision | partial | mismatch | 32.29 |
| 2026-08-28T02:50:19 | [umbra_present](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/DavidTeske-LETimingReport.pdf) — observed Campanus immersion by David Teske; global U1 must be no later than this, not a direct U1 datum | penumbral | mismatch | 8.40 |
| 2026-08-28T02:57:06 | [umbra_present](https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/DavidTeske-LETimingReport.pdf) — observed Tycho immersion; global U1 must be no later than this | penumbral | mismatch | 1.62 |

Important independent bounds: Matthew Will describes totality at 06:35 on March 14 2025, but native U2 is 06:53:26; Greg Shanos documents totality at 11:04 on March 3 2026, but native U2 is 11:36:18. David Teske records Campanus entering the umbra at 02:50:19 on August 28 2026, before native whole-Moon U1 at 02:58:43. The immersion is **not** the U1 measurement: it establishes that U1 had occurred by the observed immersion, so the native U1 is at least 8m24s too late, subject to the reported clock. Tycho gives a second constraint. The ISS image at 17:26:31 on September 7 2025 correctly falls within native partial contact; one matching phase snapshot does not establish full timing accuracy. The May 2023 photographic clock assumption is explicitly conditional.

Published observatory U1 reports (not independently synchronized contact measurements): 2024-09-18 02:12 versus native 02:23:19; 2025-03-14 05:09 versus native 05:40:28. They are separate from field-observation bounds.

## Seasonal controls

| Group | Phases | Native events | Correct phases | Strict umbral matches | Mean greatest residual (min) |
|---|---:|---:|---:|---:|---:|
| all | 50 | 11 | 46 | 41 | 30.34 |
| 2025–26 | 25 | 4 | 25 | 21 | 25.14 |
| 2023 | 13 | 4 | 10 | 11 | 35.72 |
| 2024 | 12 | 3 | 11 | 9 | 35.37 |
| 2025 | 12 | 2 | 12 | 10 | 24.93 |
| 2026 | 13 | 2 | 13 | 11 | 25.34 |
| Śiśira | 8 | 2 | 8 | 6 | 25.71 |
| Vasanta | 8 | 3 | 6 | 6 | 36.09 |
| Grīṣma | 8 | 0 | 8 | 8 | — (no event) |
| Varṣā | 8 | 2 | 8 | 6 | 24.57 |
| Śarad | 9 | 4 | 7 | 6 | 35.00 |
| Hemanta | 9 | 0 | 9 | 9 | — (no event) |
| Uttarāyaṇa | 24 | 5 | 22 | 20 | 30.90 |
| Dakṣiṇāyana | 26 | 6 | 24 | 21 | 29.78 |

Native ṛtus and ayanas describe the frozen source zodiac. Failures occur in Vasanta/Śarad, yet timing lags persist in both ayanas in 2025–26. No seasonal switch or shift inferred. The recorded evidence reinforces the need to investigate timing and phase/contact geometry rather than treating a matched type as a correct eclipse prediction. No change to constants or baseline.

Reproduce:

```bash
python lunar_season_migration_audit.py > /tmp/arya-migration-native.json
python recent_lunar_observation_audit.py /tmp/arya-migration-native.json > /tmp/arya-recent-recorded.json
python -m unittest discover -s tests -p test_recent_lunar_observation.py
```

Native digest: `d343c1c7be434a61aded813e9781a46a130ab7ed7a0fbaeb7893154db10c6802`. Local logs reviewed; raw logs not published.
