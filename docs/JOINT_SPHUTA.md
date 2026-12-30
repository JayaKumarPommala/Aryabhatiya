# Joint first/second sphuṭa, karṇa, pāta and vikṣepa

**Disposition:** no correction promoted. Strict ABH_ROOT and the frozen
combined historical profile stay byte-for-byte unchanged. The latter is
144/148 classifications (74/74 solar, 70/74 lunar; 49/49 recent). Three
penumbral extras and LE09702 remain. Penumbra is a geometric extension,
not an independent class explicitly transmitted by Āryabhaṭa.

## Sanskrit and commentary witnesses

Bhāskara I and Someśvara's cached [GRETIL edition after Shukla (1976)](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm)
is checked against the existing digest of all 7,296 lines and the
[IV.3, IV.34, IV.39–42 and IV.48 witness ranges](LUNAR_BOUNDARIES.md).
These are published electronic readings, not a new manuscript collation.

Later sources are separately labelled: Nīlakaṇṭha's Tantrasaṅgraha and its
Yuktidīpikā and Laghuvivṛti (published edition as electronically presented),
and Govindasvāmin's treatment of the Ārya jyā table:

- [TS IV.12–14; Yuktidīpikā 25–37, lines 346–360](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/07/):
  the Earth/sky displacement is along the solar and shadow line; signed
  half of the koṭijyā of Sun minus lunar apsis contributes both radial
  and transverse terms by projected components. At parva the transverse
  term vanishes. The exact common-origin 3D translation below is a
  geometrical verification of this account, not an asserted newly
  transmitted astronomical formula.
- TS IV.15–17, Laghuvivṛti lines 658–663: the second Sun/Moon distances
  enter apparent diameters and Earth-shadow taper. The AB physical
  radii and mean distances remain unchanged; do not import later numbers.
- TS IV.18–19, Yuktidīpikā 61–67, lines 1033–1040: *paṭhito grahavṛtte cet*,
  an explicitly **conditional** alternate construction if the inclination
  is prescribed on the mean planet circle: use the mean argument and
  divide by first manda karṇa. The standard branch uses first true
  longitude and inclination on the manda circle. Transfer subsequently
  to the second distance. The convention is not established for the
  original AB inclination by the reviewed evidence.
- Yuktidīpikā IV.159–163, lines 2715–2763 and [TS VIII.6–7 commentary,
  lines 4143–4149](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/08/):
  *dvitīyasphuṭaṃ vinā*, use first zodiacal longitude minus pāta
  before the second sphuṭa. Apply R-normalized jyā and scale the
  latitude by the first/second distance ratio. Do not use the second
  longitude in the first nodal argument. Apparent motion likewise
  transfers by a distance ratio; it is not a new phase clock.
- TS VIII.1–3, Yuktidīpikā lines 3917–3919: signed radial and transverse
  components are combined before finding the distance and the second
  longitude. [Earlier detailed reconstruction](EVECTION.md).
- [MB IV.22, Govindasvāmin](https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/):
  apply existing second-order interpolation to fractional jyā cells.
  The earlier manda-only interpolation is extended to the composed
  Acyuta longitude reduction, first latitude and TS components.
  All 25 original knots and radius are unchanged. This is a composition
  experiment, not a claim that these authors explicitly prescribed it.

## Exact common-origin geometry, jointly preserving the latitude height

Use solar-aligned axes, first lunar longitude L, Sun longitude S, first
latitude b, first lunar distance K1 and first solar distance S1:

    D = L − S
    A = J(90° − (S − lunar apsis))/2
    x = K1 cos b cos D
    y = K1 cos b sin D
    z = K1 sin b

Translate both luminary vectors by A along the solar axis. Then lunar
vector is (x+A,y,z), solar distance S2=S1+A, and K2 is its norm.
Read L2 and b2 by the same inverse coordinate transformation. This
reduces to the planar signed radial and transverse construction when
b=0 and jyā is geometrically exact. The continuous A for the solar
distance is a witness of the stated geometry, not a claim that the
parva-only source explicitly transmits this off-parva solar formula.

It preserves both K2 sin b2 = K1 sin b and the complete transverse
axis distance h = hypot(y,z) exactly, even off-parva. Across 3,423 vector
witnesses at phase, greatest point and minima, closure is
3.940e-11 yojana (axis distance) and 1.365e-12 yojana (latitude height).
The actual taper changes despite fixed transverse height, because
lunar axial distance and solar distance change. The four exact
vector-inverse edge minima differ from frozen combined by less than
0.008 yojana, and retain all four incorrect classes.

## Exact amplitude obstruction across the entire allowed range

At each original native lunar exterior minimum, freeze first state
(including first longitude, latitude, first distances and instant).
Consider even **every** A in [-R/2,+R/2] = [-1719,+1719] yojana, not only
the one prescribed by the half-koṭijyā. This is a necessary-condition
diagnostic, not a choice of A or a fitted parameter. The actual
transmitted amplitude remains fixed.

Let x0 be positive lunar distance measured along the antisolar direction
before translation; h is the invariant perpendicular height. In this
meridian the exterior signed gap for the physical tangent is

    g(A) = h sqrt(1−q²) + s q (x0−A) − R_E − R_M
    q = C/(S1+A)
    C = R_S+R_E, s=−1 for penumbra
    C = R_S−R_E, s=+1 for umbra

For this interval, S1+A>C and x0−A>0; the projected cone-side distance
is checked against the existing finite-cone implementation.
The derivative is

    dg/dA = h C² / ((S1+A)^3 sqrt(1−q²))
            − s C(S1+x0)/(S1+A)^2.

For penumbra it is positive; for umbra verify
h C / ((S1−R/2) sqrt(1−(C/(S1−R/2))²)) < S1+x0,
which gives strictly negative derivative over the entire interval.
Thus the maximum is attained at the appropriate endpoint; no sampled
search or freely fitted value is required. At both native exterior
minima of all 74 lunar phases check the two endpoints, actual source A,
and tangency root if bracketed, for both first-latitude conventions.

| Reference date | Edge | Source A yojana | Exact source gap | Best gap over full A range (inverse) | Best gap (literal) |
|---|---|---:|---:|---:|---:|
| 2023-04-06 | penumbra | -704.844 | -4.941 | +10.504 | +11.161 |
| 2023-05-05 LE09702 | umbra | +38.315 | -20.616 | -13.837 | -13.440 |
| 2023-09-29 | penumbra | +1398.229 | -6.230 | -4.214 | -3.582 |
| 2024-10-17 | penumbra | +1685.373 | -57.486 | -57.272 | -56.680 |

Positive gap is separation. **Three cases cannot be cleared even at
any permitted amplitude** with either inherited inverse or literal
linear first latitude held fixed. Since the prohibited contact exists
at this one fixed instant for every A in the range, it cannot be removed
by another contact-time search alone within this constrained construction.
This is not a proof about arbitrary changes of the first state.

April alone has a bracketed local tangency at +67.807068 yojana
(inherited) or -35.102119 (literal). Neither is the transmitted
-704.843596, and a positive gap at this one instant would not establish
absence of eclipse globally. Do not install these diagnostic inverses.
October is especially informative: actual A is already very near its
maximum (+1685.373 / +1719), leaving only +0.214 yojana additional
clearance with inherited first latitude, versus 57.486 required.

## 148 syzygies — uniform joint profiles

Independent roots and moving finite-cone minima and contact brackets for
nine predeclared uniform profiles. All later source transfers are
separate from ABH_ROOT. No site, local parallax, new constant, modern
initialization or fitting. The native prediction ledger is hashed before
opening the previous NASA-labelled register. The first and second phase
roots are numerically identical at day representation precision for all
eight alternatives. Uniform jyā changes first sphuṭa projection and
shifts whole phases by at most 1.264041 minutes, not a new timing cure.

| Profile | All 148 | Lunar 74 | Solar 74 | Recent 49 | Repairs / regressions |
|---|---:|---:|---:|---:|---:|
| Frozen combined | 144 | 70 | 74 | 49 | 0 / 0 |
| Uniform jyā, inverse latitude | 143 | 70 | 73 | 48 | 0 / 1 |
| Uniform jyā, direct latitude | 143 | 70 | 73 | 48 | 0 / 1 |
| Exact translation, inverse | 144 | 70 | 74 | 49 | 0 / 0 |
| Exact translation, direct | 143 | 70 | 73 | 48 | 0 / 1 |
| Exact translation, uniform jyā/direct | 143 | 70 | 73 | 48 | 0 / 1 |
| Inclined orbit argument control | 143 | 70 | 73 | 48 | 0 / 1 |
| Conditional mean-circle reading | 134 | 68 | 66 | 44 | 2 / 12 |
| Second argument (negative control) | 144 | 70 | 74 | 49 | 0 / 0 |

The conditional mean-circle construction clears LE09702 and 2023-09-29,
but introduces twelve regressions (ten net fewer matches). Changing the
argument to second sphuṭa is explicitly contrary to the reviewed source
and also repairs none. The uniform variants cause a recent annular
solar event 2026-02-17 to become partial. Exact vector reconstruction
with the inherited latitude keeps all baseline classes. Reject all
variants for promotion rather than choosing case-specific formulas.
The original constants, Kali epoch, root and combined historical
prediction implementations remain unchanged.

## Reproduce

    python joint_sphuta_audit.py > validation/joint_sphuta.json
    python -m unittest discover -s tests -p test_joint_sphuta.py -v

Use diagnostics.investigation. The completed run logs source boundary,
148 native joint phases, prediction hash, 148 reference comparisons,
four unresolved boundary details and summary. Local raw logs stay
untracked. All case predictions, variant phases, contacts, state
witnesses, amplitude ranges and failed controls are preserved in the
reviewed JSON, searchable Commentaries and export.
