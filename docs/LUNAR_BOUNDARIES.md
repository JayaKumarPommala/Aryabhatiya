# Pāta–vikṣepa and lunar shadow boundaries — frozen inverse audit

**Disposition:** 2021–26 combined historical profile stays unchanged:
144/148 syzygy classifications, 70/74 lunar, 49/49 recent (25/25 lunar).
This is not the strict ABH_ROOT profile. No modern initializations, observer
locations, new predictive formula, constant or epoch change. The three
penumbral extras and LE09702 remain. Penumbral taxonomy is a geometric
extension, not explicitly transmitted as a separate class by Āryabhaṭa.

## Sanskrit witnesses

The cached 7,296-line [GRETIL edition after Shukla (1976)](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm)
is digest-verified, with exact ranges and cues logged. This is an electronic
edition review, not independent folio collation.

- IV.3 Bhāskara (6108–6109): *sphuṭacandramasaḥ pātaḥ viśodhyate*,
  subtract node from true Moon.
- IV.34 Someśvara (6937–6938): *ardhapañcamena guṇitā trijyābhaktā
  vikṣepaḥ*, direct multiplication by 4½ and division by radius.
- IV.39–40 (7009–7027): *chāyāgracandravivaram*, taper of shadow by
  similar triangles. Retain verified proportional arithmetic, not the
  inconsistent printed example numeral 689 (see [Gola](GOLA.md)).
- IV.41–42 (7035–7059): *yāvat aviśeṣam*, recompute angular motion and
  latitude at contacts to convergence; distinguish sum and difference of
  radii. Re-evaluate moving minima, not just phase.
- IV.48 (7240–7250): *dakṣiṇavikṣepe*, restore direction and correct
  quadrant in inverse latitude; the eclipse-derived angle is not uniquely
  the ascending node without signs and quadrant. No observed chord used.
- Later MB V.14–16 and TS VIII.6–7: [source details](MAHABHASKARIYA_IV_V.md)
  and [first/second lunar distance transfer](EVECTION.md). The alternate
  source latitude and diameter rules are tested uniformly, never selected
  case by case.

## Full lunar scan and exact fixed-state inverse

Repeat all 74 native lunar phases with the historical combined clock and
four uniform profiles. The source text, native clock, moving minima and
contact brackets are hashed before reading the previous NASA-labelled
phase register. Physical cone lengths unchanged. Exterior tangent-plane
clearance, where the orthogonal projection lies on the cone side, is

    g = h sqrt(1-q²) ± q x − R_E − R_M
    q = (R_S ± R_E)/S

where x and h are axial distance and height, with -q x for penumbra
(q uses the sum) and +q x for umbra (q uses the difference).
Saturation of solid-cone distance inside the cone is max(-R_M,g).
The diagnostic recovers each existing cone gap at its native minimum
within 1e-7 yojana. No new forward formula installed.

Holding longitude, distance, instant and other calculated quantities fixed,
invert the existing beta-only geometry for tangency. The historical
combined latitude is J^-1(J(I)J(u)/R) times K1/K2, so invert the very same
table to obtain folded |u|, restore both branches and solve for displacement
sets of the node only. Equality reaches tangency; complete absence requires
strict positive clearance. A necessary inclusive set is conservative.

| Reference date | Edge | Signed gap yojana | Smallest signed node displacement ° |
|---|---|---:|---:|
| 2023-04-06 | penumbral | -4.939 | +0.106562 |
| 2023-05-05 LE09702 | umbral | -20.616 | -0.453868 |
| 2023-09-29 | penumbral | -6.237 | +0.152683 |
| 2024-10-17 | penumbral | -57.493 | -1.425097 |

No common shift in [-10°,10°] satisfies all four necessary local
inequalities. Restore all quadrants: the four alone leave only remote
ranges [-140.935°, -39.893°] and [39.065°, 140.107°]. Enforce necessary
absence of forbidden contacts at the native minima of previously correct
non-eclipses from 2021-01-28, 02-27, 03-28, 04-27 successively. The
intersection becomes empty over the entire [-180°,180°] circle. Thus
no single post-state node displacement (affecting only latitude) fixes
all four while retaining those four controls. This proves a constrained
inverse obstruction, not impossibility of every time-dependent correction
or of recalculating all longitudes with a distinct source clock. No offset
is installed, no reference state propagated.

## Distance transfer and near-boundary pattern

For the transmitted TS scaling beta2 = beta1 K1/K2, the linear height
proxy K2 beta2 = K1 beta1 (radians) closes for all 148 exterior-edge
witnesses within 1e-8 yojana. Exact sine height changes by at most
0.291770 yojana when transferring the same arc. This algebraic coupling
prevents treating karṇa and latitude as independent tunable errors:
the distance still changes taper and axial geometry.

All four failures are in the 25 native equinoctial-sector lunar phases
(within 30° of the 0/180° convention). At a diagnostic near-boundary scale
of half the native Moon radius, 78.75 yojana, 7/74 lunar phases lie within
that absolute signed exterior clearance of either edge. All seven are
within those same 25 phases. Four of seven are mismatches. This shows why
the seasonal-sector association is confounded with proximity to contact,
not independently dated tropical seasons or evidence for a seasonal
correction. The scale is a descriptive diagnostic, not a decision rule.

## Uniform source-variant results

| Historical combined profile | All lunar | Recent lunar | Repairs / regressions |
|---|---:|---:|---:|
| Existing inverse latitude | 70/74 | 25/25 | 0 / 0 |
| Someśvara direct latitude, TS transfer | 70/74 | 25/25 | 0 / 0 |
| MB V.14–16 latitude, TS transfer | 70/74 | 25/25 | 2 / 2 |
| MB latitude plus MB V.6–7 diameter | 69/74 | 25/25 | 2 / 3 |

MB latitude removes extra penumbral predictions 2023-09-29 and 2024-10-17,
but changes 2021-11-19 partial to total and 2024-03-25 penumbral to partial.
With the diameter shortcut, 2021-05-26 total becomes partial as well.
No universal improvement; rejected for promotion. Recent accuracy has
not improved because those classes were already matched.

## Reproduce

    python lunar_boundary_audit.py > validation/lunar_boundary.json
    python -m unittest discover -s tests -p test_lunar_boundary.py -v

Every native phase, boundary inverse, reference comparison and interval
eliminator is logged through diagnostics.investigation; local logs are not
published. The JSON includes 74 phase records, 148 exterior edge witnesses,
four variants' contact roots, complete signed inverses, controls and frozen
file hashes. No modern catalogue data feeds the native prediction.
