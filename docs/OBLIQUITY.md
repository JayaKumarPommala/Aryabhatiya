# Apakrama, pāta and vikṣepa — frozen plane and epoch audit

**Disposition:** no new prediction correction. The original 24° solar
apakrama, 4½° maximum lunar vikṣepa, 232,226 retrograde node revolutions,
all other constants and the existing Kali epoch remain frozen. The
historical combined profile is compared separately from ABH_ROOT. The
modern models below are downstream references, not initializations.

## Text and interpretive boundaries

The cached original Sanskrit has all 7,296 lines checked against the
existing source digest. These line numbers refer to the GRETIL electronic
edition after Shukla (1976), not a physical manuscript collation.

| Passage | Sanskrit witness (short cue) | Reading |
|---|---|---|
| I.8, Bhāskara I 809–837 | bha caturviṃśatiḥ; ardhonapañcabhāgāḥ | 24° from equatorial circle; 4½° from ecliptic for Moon. |
| I.8, Parameśvara (Singh 1906 I.6) and Sūryadeva | paramāpakrama ityarthaḥ; apakramaḥ apayānam | Maximal separation of two circles; lunar latitude distinct. |
| I.4–5, Bhāskara 548–556, 630–643 | pātasya vilomā; pātasya ṣaḍrāśayaḥ | Retrograde node; at Kali origin 180°, apsis 90°. |
| IV.2–3, Bhāskara 6066–6114 | vikṣepāpakramamaṇḍalayoḥ saṃyogaḥ | Moving intersection of lunar circle/ecliptic; Earth-shadow opposite Sun. Describes signed addition/subtraction of arcs for the schematic declination construction. |
| IV.30, Someśvara 6843–6849 | caturviṃśatibhāgajyā 1397 | 1397 is explicitly the jyā of 24°, not a second measured inclination. |
| IV.35–36, Someśvara 6965–6986 | vikṣepaḥ tātkālikaḥ; apakramaḥ ca paramāpakramaḥ | Akṣa/ayana dṛkkarma at rising/setting, explicitly **not noon or midnight**. Do not insert into location-free eclipse phase. |
| IV.46, Nīlakaṇṭha, extended discussion, online lines 740–759 | चन्द्रस्य प्रतिक्षणं परमापक्रमभेदेऽपि सायनपातात् | Lunar maximum declination varies with the tropical node; ecliptic traversed longitude is distinct from inclined-circle traversed arc. Pole-circle jyā products, sum/difference, root. |
| IV.46, Nīlakaṇṭha, online line 828 | भगोलस्य अयनचलनवशात् ... विक्षेपः सर्वदापि नियत एव | Stellar declination varies with ayana motion; latitude held fixed in that construction. Not a rule for secular solar obliquity. |
| IV.48, Someśvara 7240–7252 | dinārdhacchāyayā krāntim ... vikṣepaḥ | Eclipse-chord inverse and meridian-shadow alternative. Test ordinary declination subtraction synthetically; no observed declination or site used. |

Sources: [GRETIL](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm);
[Parameśvara edition](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya%21paramesvara%2Asingh1906.1.6);
[Sūryadeva](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya%21suryadeva.1.8);
[Nīlakaṇṭha Gola, TSS text](https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_golapAdaH_saTIkaH/).
No identified passage provides a secular solar-obliquity rate. This is a
bounded edition review, not proof that no later tradition considered it.

## Nodal plane, not a changing 24°

With original ε=24°, i=4.5°, and native ascending-node longitude Ω, the
pole-circle construction explained by Nīlakaṇṭha uses the components
A=sin ε cos i, B=cos ε sin i cos Ω, C=sin i sin Ω.
His jyā form is reconstructed using R=3438 and the existing tabular jyā J:
A_R=J(ε)J(90−i)/R, B_R=J(90−ε)J(i)J(90−Ω)/R²,
C_R=J(i)J(Ω)/R. Hence the maximum declination jyā is
K=sqrt((A_R+B_R)²+C_R²); recover its arc via the original inverse table.
The phase offset is inverse-jyā(R C_R/K). The angle is an offset in the
inclined-circle/declination construction, **not** a displacement of
the Sun or ascending node in the ecliptic. For the exact spherical
witness, the corresponding formulas use ordinary trigonometry solely
for verification. No new formula used to predict eclipses.

* 361 nodal samples, 72 orbital-arc witnesses each (25,992).
* Exact extrema 19.5° at Ω=180° and 28.5° at Ω=0°; independent
  equator–lunar-plane pole separation closes within 2.85e−14 degrees.
* Original jyā reconstruction differs from exact reference geometry by
  at most 1.254016′ across the nodal grid. The largest inclined-circle
  phase offset is 11.121960°. The latter is not an eclipse timing shift.
* 1397 is the linearly interpolated J(24°) and native inverse is exactly
  24°. Using arcsin(1397/3438) with a different sine system gives 23.975182°;
  that is interpolation discrepancy, not independent precision evidence.
* Nodal revolution period D/232226 = 788958750/116113 days =
  6794.749511 days. Bhāskara's Kali node = 180°; after 3600 original solar
  years it is 352.2°, not reset to zero. The native coordinate convention
  identifies the equinoxes with 0° and 180°; no measured tropical zodiac
  origin is inferred for BCE.

## BCE chronology — independent reference comparison, not an epoch fit

Before comparing references, fix the search interval at astronomical years
−5000..2026, and freeze native predictions. Evaluate Laskar 1986 Table 8
(mean obliquity polynomial) and Vondrák, Capitaine & Wallace 2011 Eq. (10)
and Table 3 (polynomial + periodic terms); the latter's printed cubic
coefficient is −110×10⁻⁹ in Julian centuries. Reference coefficients are
isolated below the native pass. Annual values use nominal Julian years,
not precise historical observation instants.

| Epoch | Laskar deg | VCW deg | Native deg |
|---|---:|---:|---:|
| 3102 BCE | 24.029983 | 24.030247 | 24 |
| 499 CE | 23.632570 | 23.632676 | 24 |
| 2026 CE (nominal year) | 23.435910 | 23.435897 | 24 |

A search that does not target 3102 BCE finds exact crossings at Julian
years −2770.024 (about 2771 BCE) and −2767.107 (about 2768 BCE),
respectively. As a whole-degree rounded value, 24° matches every integer
year from the search start (5001 BCE) through 1532 CE (6,533 years,
lower endpoint truncated by search). Under an artificial nearest-minute
precision assumption, ranges are around 2861–2683 BCE and 2858–2680 BCE,
excluding 3102 BCE. The text does not state such precision. Both models
give ~1.8′ error at 3102 BCE and ~22.0′ at 499 CE. Thus BCE consistency is
strong as a rounding statement; 24° does **not** independently derive
Kali day zero or an observational source date.

Further DE441 downstream check: 29 independently scheduled windows of
16 samples (464) compare ecliptic longitude of pāta relative to true Sun,
true Sun–Moon elongation and ecliptic latitude. The common longitude
origin cancels from angular differences. The strict native pāta–Sun
mean residual is −24.291° in the Kali window, −0.132° at the 499 window,
and +9.476° in 2026. Lunar latitude MAEs 59.754′, 26.260′, 36.925′,
respectively. These are sparse same-clock osculating proxies; no
independent ancient observations or refitted state. The near-24° tilt
does not make the BCE lunar phase or node accurate.

References: [Laskar 1986, Table 8](https://relojesdesol.info/files/Astronomy-and-Astrophysics-1986-J-Laskar-Obliquity.pdf);
[Vondrák, Capitaine and Wallace 2011, Eq. 10 and Table 3](https://doi.org/10.1051/0004-6361/201117274);
[DE441 data](../evidence/de441_drift.json).

## Eclipse geometry: coordinate invariance and the four residuals

The frozen combined historical profile is evaluated at all 148 native
syzygies (2021–26); no NASA event time enters root finding. Construct
Sun and Moon vectors from their existing ecliptic longitude/latitude
and rotate both by ε. The cone axial coordinate and perpendicular
distance depend on inner and cross products, invariant under an
orthogonal rotation. Reuse the existing finite tangent cones and repeat
the complete minima and contact brackets in the rotated frame; test the
same solar hybrid criterion. Compare 796 native phase, extremum,
contact and hybrid-root witnesses against unrotated geometry.
Maximum discrepancy = 2.865e−11 yojana; maximum contact shift =
0.000041 seconds. No classification changes or new phase-time correction.

| Window | Existing | Rotated | Timing MAE min |
|---|---:|---:|---:|
| 2025–26 | 49/49 | 49/49 | 30.543768 |
| 2021–26 | 144/148 | 144/148 | 30.555666 |

Ordinary equatorial declination difference δ(λ,β)−δ(λ,0) differs from
ecliptic β; a full vector inverse using both coordinate angles is exact.
The synthetic fixed-circle grid demonstrates up to 23.391035′ error
for directly substituting the declination difference. As a deliberately
invalid negative control (not a literal reconstruction of the entire
IV.48 observational procedure), use this difference in otherwise fixed
lunar geometry. Across 74 lunar full moons, 70/74 baseline classifications
become 68/74; two formerly correct cases fail, and all four unresolved
cases remain. This tests the coordinate confusion, not an actual
meridian observation or a falsification of Someśvara's instrument method.
No control installed.

At each relevant **native** minimum edge, invert the same cone for the
absolute latitude needed to reach tangency while holding the event
instant, distance and longitude fixed. The threshold differences below
are local sensitivity diagnostics, not corrections or sufficient
conditions to eliminate a global eclipse.

| Reference date | NASA / native | Relevant edge gap yojana | Additional absolute latitude to tangency ′ |
|---|---|---:|---:|
| 2023-04-06 | none / penumbral | −4.939 | +0.470 |
| 2023-05-05 LE09702 | penumbral / partial | −20.616 | +2.082 |
| 2023-09-29 | none / penumbral | −6.237 | +0.702 |
| 2024-10-17 | none / penumbral | −57.493 | +6.615 |

All four lie within 30° of native λ=0° or 180° (25 of 74 lunar phases
lie in those two longitude sectors). No outside-sector classification
fails. The naive meridian subtraction reduces |β| in all four cases,
so it moves them the *wrong* way. This descriptive native seasonal-sector
association is not independently verified tropical season dating or an
authorization to add a season correction. The penumbral boundary is
already labelled as a geometric extension beyond the root taxonomy.
NASA only after prediction hash: [reference phases](../evidence/nasa_quarter_phases_2021_26.json).

## Reproduce

Run `python obliquity_audit.py > validation/obliquity.json`.
The diagnostic logger records source hashes, 361 node-plane samples,
every phase with rotated contacts and boundary witness, 464 native
epoch samples, downstream reference chronology and residuals. The local
JSONL logs remain untracked. The source text and both existing prediction
profiles remain unchanged. No new observer, constant, phase offset,
secular formula or reference initialization installed.

## Focused recheck after the four-case decision (74 full moons)

Replayed the exact signed-cone historical baseline independently at all 74 lunar phases, logging 286 phase/minimum/contact checkpoints and 180 seasonal 6/12/24-lunation transfers. The native 24° and zero-angle representations give the same tangent margins (max checkpoint difference 4.070e−11 yojana). Native roots sealed before NASA labels and downstream mean obliquity of date (VCW 2011, 23.435770–23.436537° over the sampled phases) are evaluated. No constants or clock changed.

At every trial date rotate both the native Sun and Moon by the *same* reference angle. The geocentric shadow separation depends on their common-frame dot/cross products; the axial and transverse distances, existing tangent-cone equation and true distances remain invariant under that orthogonal rotation. Repeat minima and ingress/egress searches; the maximum common-frame difference in minimized clearance is 3.638e−12 yojana, maximum contact-time difference 0.000040233 seconds (floating-point differences). All 74 classes unchanged: 70/74. This is not a new solar-obliquity law or a physical change to lunar inclination.

| Date | Wrong native boundary gap (yojana) | Common reference-tilt gap (yojana) | Moon equatorial declination change at phase (arcmin) |
|---|---:|---:|---:|
| 2023-04-06 | −4.938522 | −4.938522 | −3.985640 |
| 2023-05-05 | −20.616259 | −20.616259 | +10.917487 |
| 2023-09-29 | −6.237288 | −6.237288 | +9.611772 |
| 2024-10-17 | −57.493016 | −57.493016 | +0.376742 |

A deliberately **invalid** mixed-frame negative control rotates Sun at 24° and Moon at reference mean obliquity of date. All four target errors remain and six new regressions arise (64/74). The fact that equatorial declination changes is not evidence that ecliptic vikṣepa or geometric shadow distance changes. The 24° value matters for declination, local altitude, rising/setting, gnomon readings and local visibility, not a geocentric spherical-shadow correction with fixed orbital trajectories. In a full physical modern model Earth's oblateness and atmosphere can affect the real shadow; no dependence on that orientation is part of the frozen spherical source. No new source-backed secular obliquity correction found. The earlier solar and lunar distance/latitude limitation in [the focused decision](LUNAR_FOCUS.md) remains.

Reproduce: `python lunar_obliquity_focus.py > validation/lunar_obliquity_focus.json`. [Reviewed result](../validation/lunar_obliquity_focus.json). VCW date is approximate Julian epoch derived from UT; TT−UT has negligible effect on this diagnostic common rotation, whose invariance holds for any angle. No modern obliquity values inserted into native propagation. Runtime trace remains local.
