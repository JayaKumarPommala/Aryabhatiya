# Karṇa, sphuṭa-vikṣepa and lunar contact threshold obstruction

[Commentaries](../index.html#commentary-pipeline) · [Audit](../lunar_karna_audit.py) · [Reviewed results](../validation/lunar_karna.json)

## Source and boundaries

The underlying strict Āryabhaṭīya and historical combined engines are unchanged.
No altered counts, inclinations, diameters, epoch, observer or observed initialization;
no corrective offset. The historical profile includes separately documented later
rules, not an assertion that they belong to the original text. The four historical
extended eclipse discrepancies remain tracked.

- [I.6, Bhāskara I; IV.3](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm):
  the corrected yojana karṇa divides by the original jyā radius in the
  proportion; true lunar longitude minus pāta supplies the latitude argument.
- [IV.39–43, Parameśvara, Bhaṭadīpikā 1906 edition](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.4):
  *bhūgolasya madhyātprabhṛti* establishes centre-of-Earth origin;
  *candrasya sphuṭayojanakarṇena* specifies true lunar distance;
  *kevalasya candravikṣepasya* specifies lunar latitude alone for the
  lunar contact chord. Parameśvara's IV.41 explicitly distinguishes the
  solar parallax terms. IV.43 yields uncovered lunar diameter.
- Someśvara IV.41–42, *yāvat aviśeṣam*: repeat calculation at the separately
  determined contact instants until unchanged, with Sun, Moon and node
  recomputed. See [full earlier source contact audit](ECLIPSE_PIPELINE.md);
  this audit adds the actual daily-motion iteration to the historical
  combined profile and a conditional interval proof.
- [Tantrasaṅgraha VIII.1–7](EVECTION.md), later source: existing
  half-jyā displacement and first/second distance transfer.
- [Mahābhāskarīya V.14–16](MAHABHASKARIYA_IV_V.md) is separately
  tested as a later latitude reading, not an original ABH formula.

These are electronic printed editions (GRETIL after Shukla; Parameśvara
1906 transcription), not a fresh manuscript collation. The compiler
retains the original Sanskrit source ranges. Three extras concern
penumbral-only classification, a later finite-cone geometric extension
rather than a separately transmitted Āryabhaṭīya eclipse category.

## 1. Contact threshold and literal source iteration

Write S, M for true Sun/Moon distance in yojanas, R for the original
jyā radius, and R_S, R_E, R_M for the half-diameters. The shadow
diameter is W = 2R_E − 2(R_S−R_E)M/S. Angular Moon and shadow
radii are a = R R_M/M and b = R W/(2M). IV.41–42 gives the chord
radicands (b+a)²−v² and (b−a)²−v², with v the true lunar latitude in
arcminutes. IV.43 gives uncovered diameter |v|−(b−a) at exact
opposition; physical coverage is bounded between zero and the full
lunar diameter.

For every 74 historical native lunar oppositions, derive the daily
relative motion from true longitudes at consecutive integer Kali-day
boundaries. Recalculate the chord radicand, both distances and corrected
latitude at the next proposed contact t = t_phase ± sqrt(radicand)/B.
Check phase-day rate, contact-day rate, and actual accumulated-longitude
secant as a numerical control. These use the existing first/second
longitude formulas and constant frozen phase solar increment, not
observed contacts. A negative initial radicand is reported and not forced
into a real square root. Independently solve the moving angular roots.

At each of the three methods' 148 outer/inner pairs, 17 converge and
131 have no initial chord; no other outcome. Phase-day and contact-day
iteration differ from moving-root duration by at most 1.475528 minutes;
the exact accumulated-motion secant differs by less than 0.000001 minute.
The latter is a numerical control, not an additional Sanskrit rule.
This is internal numerical closure, not NASA accuracy.

## 2. Distance/latitude coupling and a conservative bound

At the fixed first opposition, define H = M1 |β1| in radians times
yojanas. Existing historical second-distance transfer requires
β2 = β1 M1/M2. The first linear height is therefore invariant under
second-distance transfer. The exact cone uses x = M2 cos(β2)cos(e)
and h = M2 hypot(sin(β2),cos(β2)sin(e)), with e the small residual
longitude from opposition. Its signed clearance is

    g = h sqrt(1-q²) ± q x − R_E − R_M
    q = (R_S ± R_E)/S2

with the minus sign in clearance and plus sign in q for penumbra;
plus in clearance and minus in q for umbra. Add 2R_M for the inner
umbral boundary. These expressions are the unchanged tangent cone
already implemented; the interval analysis is not a new predictor.

A finite positive overlap at this particular instant precludes a
no-contact result over the whole search window. The following
necessary-condition tests deliberately leave the first longitude
and phase unchanged; they do not prove that an independently
recalculated first longitude or phase cannot repair a case.

1. Loosen the actual signed second correction to the full independent
   intervals M2 ∈ [M1−R/2, M1+R/2], S2 ∈ [S1−R/2,S1+R/2],
   even allowing combinations the source would never permit. M1
   and β1 stay fixed.
2. Broaden M1 and S1 to the interval between both audited first
   fixed-centre and iterated-centre karṇa values at the same anomaly,
   and β1 to the interval between direct linear and inverse-jyā
   readings at that same first angle. Apply the same independent
   second-distance over-allowance.
3. Keep that broad first-state interval but restore the actual
   source-defined second displacement: M2 = hypot(M1+C,B),
   S2 = S1+A, where B, C and A are already computed from the
   unchanged first longitudes and apsis at opposition.

For each first-distance subinterval (64 equal intervals in the broad
tests, one in the fixed test), let H_hi be the max first height,
e_max twice the absolute first phase residual in radians, and
M_lo/M_hi the second distance bounds. The existing VIII.1–3
phase preservation bound guarantees |e| ≤ e_max here. Then

    h ≤ H_hi + M_hi e_max
    x ≥ M_lo cos(H_hi/M_lo) cos(e_max),  x ≤ M_hi
    q_lo = (R_S ± R_E)/S_hi
    q_hi = (R_S ± R_E)/S_lo.

For the penumbra, an upper bound on signed gap is
h_hi sqrt(1−q_lo²) − q_lo x_lo − R_E − R_M.
For umbra, use h_hi sqrt(1−q_lo²) + q_hi M_hi − R_E − R_M.
Taking the maximum of enclosed upper limits covers the full interval,
not just sampled points. The lower enclosure similarly uses
M_lo sin(H_lo/M_lo), monotonic in M for this small positive latitude,
and opposite conservative extrema. Independent sample tests check
both enclosure inequalities at endpoints and interior states.
No numerical optimization against the reference or offset installed.

| Date | Forbidden edge | Native moving gap | Second-only upper | Broad free-amplitude upper | Broad signed-source upper |
|---|---|---:|---:|---:|---:|
| 2023-04-06 | Penumbra | −4.938522 | +13.700858 | +14.368975 | −1.082433 |
| 2023-05-05 LE09702 | Umbra | −20.616259 | −12.035886 | −11.582119 | −18.364667 |
| 2023-09-29 | Penumbra | −6.237288 | −1.498604 | −0.845917 | −2.862342 |
| 2024-10-17 | Penumbra | −57.493016 | −54.658666 | −54.039020 | −54.253238 |

All margins in yojanas. Negative upper bound certifies overlap
*even at the most favourable bound* under the specified fixed-angle
assumptions. Positive upper bound is inconclusive, not a proposed
distance or a repair. Three failures cannot be removed by second
distance alone even with unphysical independent amplitudes; the
same three remain obstructed under the broader first-distance/latitude
interval. Restoring signed source amplitude leaves **all four** blocked.
These are conditional impossibility certificates, not evidence of a
specific numerical value to substitute for pāta or mandocca.

## 3. Independent forward variants

Uniformly replay six previously documented first-sphuṭa constructions
with three previously documented latitude conventions at their own
oppositions and moving minima for all 74 lunar phases. This includes
the later MB reading as a labelled historical control. The full
classification uses the existing extended taxonomy; no site, phase or
latitude is selected by NASA. The historical baseline remains frozen.

| First construction | Inverse latitude | Linear latitude | MB latitude | Phase MAE min |
|---|---:|---:|---:|---:|
| full | 70/74 | 70/74 | 70/74 | 31.356265 |
| triangle_bhuja | 70/74 | 70/74 | 70/74 | 31.375671 |
| triangle_stable | 70/74 | 70/74 | 70/74 | 31.359991 |
| fixed_lunar | 70/74 | 70/74 | 70/74 | 32.166378 |
| fixed_both | 70/74 | 70/74 | 70/74 | 32.088215 |
| source_ecliptic | 70/74 | 70/74 | 70/74 | 31.350543 |

All 18 produce 70/74 classifications; none improves the baseline.
All six MB-latitude variants repair 2023-09-29 and 2024-10-17
but regress 2021-11-19 partial→total and 2024-03-25 penumbral→partial.
The remaining twelve repair nothing. The source-ecliptic control
improves phase MAE slightly, from 31.356265 to 31.350543 minutes,
without changing any eclipse class; no variant is promoted. No
case-specific switching. The 2025–26 baseline and solar ledger remain
unmodified. The literal historical umbral-only comparison is 73/74,
not a claimed full penumbral match or the strict ABH_ROOT result.

## Reproduce and conclusion

    python lunar_karna_audit.py > validation/lunar_karna.json
    python -m unittest discover -s tests -p test_lunar_karna.py -v

The run emits the source ranges, 888 per-side/method IV.41–42 iteration
traces, 74 phase and enclosure records, 1,332 joint forward variant
records, native fingerprint and separate NASA reference comparisons.
(The 888 iteration records are one record per side for 74 × 2
edges × 2 sides × 3 methods.) Raw JSONL logs remain private.
The native ledger is frozen before reading the existing matched
NASA reference data, whose original records come from the
[NASA catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html).
The four discrepancies persist. A distance correction within this
first-angle envelope or contact-time iteration is not the answer.
A different independently attested nodal/first-position construction
would be needed; no rate or arbitrary correction is inferred from
the catalogue. All earlier validation ledgers and the constants
remain untouched. The finite-cone penumbral cases are still visible
rather than reclassified away.
