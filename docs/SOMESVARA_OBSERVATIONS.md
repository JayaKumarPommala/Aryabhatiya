# Someśvara IV.48 — observation-initialized pāta and mandocca

**Research profile, not a replacement for ABH_ROOT.** Independent location-free
ephemeris surrogates can initialize phases while all numerical constants,
epoch, and native forward rules remain frozen. They are not raw instrument
measurements, and periodic initialization is not a standalone Kali-era forecast.
The earlier native and label-conditioned investigations remain intact.

## Original evidence and scope

- [IV.48, Someśvara, original Sanskrit](../index.html#c4.48);
  [GRETIL electronic edition](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm)
  (Danielle Feller after K. S. Shukla's 1976 edition).
  The sections *candroccaparidhisādhanam* and *candrasya pātabhagaṇasādhanam*
  describe recovering mean/true longitude differences and eclipse-chord latitude.
  The lunar longitude observing procedure uses waning moonrise after sunset
  and a water clock. A second node method uses meridian shadows. Neither
  location-dependent implementation is used here.
- [I.3](../index.html#c1.3), [I.4](../index.html#c1.4), [I.5](../index.html#c1.5),
  [I.8](../index.html#c1.8), [I.10](../index.html#c1.10), [I.12](../index.html#c1.12):
  integer rates, epoch quarter, inclination 4½°, native epicycles and jyā.
  [III.21](../index.html#c3.21) Bhāskara's refined karṇa; [IV.34](../index.html#c4.34),
  [IV.38–42](../index.html#c4.38) latitude, obscuration, and shadow geometry.
  The preexisting three-dimensional Earth-sphere intersection is an explicitly
  labeled geometric extension of IV.39–40, not a new transmitted historical formula.
- [JPL Horizons](https://ssd.jpl.nasa.gov/api/horizons.api): 789 regular daily
  geometric Earth-center Sun and Moon position vectors, J2000 ecliptic, UT,
  2024-11-01 through 2026-12-29. See [query evidence](../evidence/geocentric_daily.json).
  No osculating elements, modern physical lengths, target phase clocks, local
  observer vectors, terrestrial latitude, longitude or visibility enter the predictor.
  Modern ephemeris states themselves are derived from observations and dynamical
  models, not direct observations.
- Prior contact proxies: [2023-10-28 USNO/HMNAO](https://aa.usno.navy.mil/downloads/eclipses/eclipse_moon_2023_10.pdf)
  and [2024-09-18 USNO/HMNAO](https://aa.usno.navy.mil/downloads/eclipses/eclipse_moon_2024_09.pdf).
  These are predicted contacts, with stated rounding, not measured light curves.
  [2023 phases](https://aa.usno.navy.mil/calculated/moon/phases?date=2023-03-07&format=p&nump=50&submit=Get+Data)
  and [2024 phases](https://aa.usno.navy.mil/calculated/moon/phases?date=2024-08-31&format=p&nump=8&submit=Get+Data).
  NASA's 2025–26 labels and phase clocks are loaded strictly after forward predictions.

## Method A — independent positional inverse (adaptation of IV.48)

At anchor t₀, compare each earlier observed longitude difference with the
fixed native uniform mean motion. For body B, with mean speed n and apsis rate a,
and native manda E(k) = −inverse-jyā(q·jyā(k)):

    observed difference − n(t−t₀)
      = E(k₀+(n−a)(t−t₀)) − E(k₀)

Search anomaly k₀ on the circle using native jyā, then locally minimize the
squared discrepancies. Keep separated alternatives, residuals and traces.
This numerical inverse implements the true-minus-mean comparison principle;
the least-squares computation is a modern numerical choice, not a quotation
of Someśvara. The longitude frame rotates as a whole by the inferred solar
anomaly, preserving the fixed solar apsis. The lunar mean is true longitude
minus its manda, and mandocca is lunar mean minus inferred anomaly. Neither
solar apsis nor any mean motion or amplitude is changed.

For pāta, signed geocentric lunar latitude is interpolated across its last
preceding zero. A rising zero gives the node, and a falling zero gives its
opposite. Advance the node at the frozen retrograde rate. A direct IV.48
inverse-jyā branch check at the anchor is also retained; it has no real
solution outside ±4½°, and is not clipped. This is a location-free geometric
adaptation, not the literal eclipse-duration procedure. The daily positions
are in a fixed J2000 plane; the original sidereal zero is not independently
derived. The rotation is a common coordinate choice, not a change to the epoch.

Advance all four state clocks using the original rates; evaluate native
manda, karṇa, latitude and existing sphere intersection. The primary schedule
is a 28-day past window refreshed on a regular 7-day calendar grid, at least
five days before the native **mean** phase, never based on reference times.
All 49 predicted phases are found around independent native mean phase indices.
The lead at the predicted true phases is 4.85–12.43 days. The forward results
are hashed and logged before the comparison catalogue is loaded.

## Method B — literal contact inverse

For each prior eclipse, both contact halves h₁, h₂ are retained. The source
prescribes arc x = h·(true Moon rate − true Sun rate), then

    |β| = sqrt(C² − x²)
    jyā(u) = R |β| / 270′

where C is the sum of the native lunar and umbral angular semidiameters and
the relative motion is obtained from prior geometric positions. Unphysical
radicands or |β| > 270′ are rejected, not clamped. The sign is independently
read from geocentric positions. The first half larger indicates an odd
quadrant; the second larger an even quadrant; indistinguishable halves
preserve both. Both USNO MID and ecliptic opposition are tested as center
clocks since they differ and actual greatest eclipse can have nearly equal
halves, rendering the source branch rule ambiguous.

Both 2023 and 2024 contacts are inverted. Their node separation divided by
the elapsed days is compared with the frozen node rate; no inferred rate
is used. Propagate *every* physically admissible 2024 candidate (six) with
the unchanged pāta rate. Keep Method A's manda and means for the comparison.
None of these profiles uses a later eclipse contact for initialization.
The best literal candidate matches 47 of 49 and resolves eight of ten,
but that is a post-comparison description, not a chosen predictor. Greatest
eclipse halves are ambiguous, with some branches producing more errors.

## Reviewed results

Primary weekly/28: 48/49 reference classifications, all ten original cases
resolved; one of the 39 former controls becomes a false positive. The
native baseline is 39/49 and the single 2024-12-01 initialization is 43/49
(4/10 original cases resolved). Counts refer to solar global intersection
type and lunar umbral type, not local visibility. The phase MAE improves from
217.86 to 114.09 minutes, but individual error reaches 354.02 minutes.
Solar eclipse contacts or observed timing have **not** been solved.

| Reference phase UT date | Catalogue | Native → initialized | Expected | Residual min |
|---|---|---|---|---:|
| 2025-03-14 | LE09706 | none → total | total | -43.2 |
| 2025-03-29 | SE09563 | total → partial | partial | +90.4 |
| 2025-09-07 | LE09707 | none → total | total | -22.9 |
| 2025-09-21 | SE09564 | annular → partial | partial | +63.7 |
| 2026-02-17 | SE09565 | none → annular | annular | -14.1 |
| 2026-03-03 | LE09708 | partial → total | total | -48.0 |
| 2026-03-19 | no eclipse | partial → none | none | -5.0 |
| 2026-08-12 | SE09566 | none → total | total | +154.9 |
| 2026-08-28 | LE09709 | total → partial | partial | -180.3 |
| 2026-09-11 | no eclipse | total → none | none | +27.4 |

The new false positive is 2025-02-28: partial vs no reported eclipse.
The model lunar latitude at its phase is −1.3360°, independent DE441 latitude
at the reference phase is −1.6076°. The modeled minimum penumbral gap is
−57.9945 yojanas, while the independent reference tangent-plane clearance
is +3.9618 arcmin. Native Sun/Moon distance ratio 14.0385 versus reference
406.3491; these are distinct geometries and units, not a proposed scale fit.
No new constant or corrective formula is introduced to erase the discrepancy.
An observation-free derivation of all ten and 49/49 independent coverage
remain unresolved.

## Reproduction and diagnostic logs

```sh
PYTHONPATH=. python evidence/fetch_observations.py
PYTHONPATH=. python evidence/fetch_contact_observations.py
python somesvara_audit.py
make test
python reader/refresh_commentaries.py HEAD
python reader/check.py
```

The fetch scripts verify Horizons headers and time tags. The audit logs
every state initialization, contact inverse and candidate pair rate,
forward result, held-out comparison, residual, and digest of the frozen
kernel. Local JSONL logs are excluded from git. The
[reviewed JSON](../validation/somesvara.json) contains all 12 profiles
and all 49 phases, full anchors and inverse candidates, and file hashes.
The [Commentaries menu](../index.html#commentary-somesvara) exports the
reviewed records and offers per-case traces.
