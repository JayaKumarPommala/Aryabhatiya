# Accumulated error audit — Kali day zero to 29 December 2026

**Frozen model** ABH_ROOT. No correction to the astronomical constants, epoch, jyā table, ahargaṇa, mandocca, pāta, solar or lunar disc, or eclipse search. The 3102 BCE reset is a stipulated input from the existing engine — not an independent result. The plotted endpoint is 2026-12-29 12:00 UT (a specified clock within today's date).

## Evidence and reproducibility

- [Āryabhaṭīya root](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya.htm), [Bhāskara I and Someśvara](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm), numbering as in the atlas.
- [NASA/JPL Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html) — DE441 geometric state vectors, J2000 ecliptic, KM-S, labeled JDUT. Sun (10) and Moon (301) relative to Earth (399); Earth–Moon barycentre (3) relative to Sun (10). Each returned batch was checked for DE441, UT labels, dates and row count.
- [NASA solar catalogue](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html), [lunar catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html), [lunar phases](https://eclipse.gsfc.nasa.gov/phase/phases2001.html). The external phase table uses apparent phases and limited minute resolution. The geometric residual need not be exactly zero then.
- [JPL astronomical parameters](https://ssd.jpl.nasa.gov/astro_par.html), [planetary physical parameters](https://ssd.jpl.nasa.gov/planets/phys_par.html), [NASA's shadow enlargement](https://eclipse.gsfc.nasa.gov/LEcat5/shadow.html). Mean equatorial cone comparison uses Earth radius 6378.137 km, Moon radius 1737.4 km, nominal Sun radius 695700 km, and two-body gravitational parameters in the audit only. The external radii are conventional values; oblateness, atmospheric attenuation, topocentric contact geometry, light-time and catalog-specific shadow models are not replicated. A separate 1% Earth-radius sensitivity is recorded, never added to Āryabhaṭīya.
- 531 unique vector epochs, including 29 windows of 16 samples separated by 24 days, the traditional epoch (Julian 18 February 3102 BCE, 06:00 Laṅkā mean time), 499 CE, the modern endpoint, all 49 2025–26 phase records, the ten model event phases and eight NASA catalogue maxima. Intermediate windows are approximately 200 years apart. Ancient DE441 UT conversion depends on modeled Earth rotation/ΔT; ancient results are reference calculations, not measured historical positions. Astronomical year −3101 = 3102 BCE. Window means are sample summaries rather than continuous integrals or tuned fits.

```sh
# From the repository root; raw cache and JSONL logs remain local.
PYTHONPATH=. python3 evidence/fetch_de441.py
python3 drift_audit.py > validation/drift.json
make test
```

The committed [reference vectors](../evidence/de441_drift.json) permit offline replay. [Audit code](../drift_audit.py) and [reviewed results](../validation/drift.json) are independent of the prediction path. Each sample, epoch aggregate, phase and eclipse component is logged under `accumulated_drift`; fetch attempts use `horizons_reference`. The site logs route selection and export separately. No local raw logs are published.

## Separate clocks, origins and angular terms

Let Δ be signed principal angle in (−180°,180°]. Native track means follow I.3–5. For the reference, the instantaneous Earth–Moon barycentre orbital pole defines the ecliptic plane. Project the J2000 x-axis into it to define longitude zero. The native sidereal zero need not equal that axis; the absolute residual includes an arbitrary origin. The across-window **change** in that residual is diagnostic only. Relative angles subtract the Sun and cancel the arbitrary origin.

For a state (r,v), h = r × v, e = (v × h)/GM − r/|r|. The osculating lunar apogee is the direction −e; the terrestrial orbital eccentricity vector points toward the apparent solar apogee from Earth. Lunar ascending node = ecliptic pole × lunar angular momentum. Osculating eccentricity gives ν (true anomaly), eccentric anomaly E, M = E − e sin E, and equation proxy ν − M. Projected mean proxy = projected true longitude − equation. These instantaneous two-body proxies fluctuate under perturbations. Their sampled means are diagnostic and are not identical to fitted DE441 mean elements.

At a common clock, native-minus-reference true elongation satisfies the **exact wrapped decomposition**:

```
Δ(λMoon−λSun) = Δ(meanMoon−meanSun) + Δ(mandaMoon) − Δ(mandaSun)
```

Here each Δ term denotes the model-minus-reference residual of that quantity. Maximum per-sample circular closure is below 2 × 10⁻¹³ degrees. No solar-origin rotation or epoch adjustment is used. Do not interpret subtraction of a baseline for reporting drift as a correction.

| Quantity | Kali window | 499 CE window | 2026 window |
|---|---:|---:|---:|
| Absolute Sun mean proxy residual | −13.227° | −20.657° | −24.081° |
| Change in Sun mean residual from Kali | 0° | −7.43° | −10.854° |
| Mean Moon relative to mean Sun | −9.000° | −0.08° | +1.869° |
| True Moon relative to true Sun | −9.039° | −0.13° | +1.818° |
| Lunar mandocca relative to Sun | −11.246° | −0.47° | +13.035° |
| Lunar pāta relative to Sun | −24.291° | −0.13° | +9.476° |
| Solar mandocca relative to Sun | +4.327° | +0.63° | −0.935° |
| Inclination residual | −0.664° | −0.66° | −0.645° |
| Umbra radius residual | −1.354′ | −1.336′ | −1.296′ |
| Differential parallax residual | −8.407′ | −8.390′ | −8.347′ |

Mean lunar absolute proxy changes by only +0.015° between the first and last windows (subject to within-window variation of ~1.25°). The relative Sun–Moon mean residual changes by +10.87°. Solar equation residual averages close to zero in both windows but has a periodic deviation of up to about 0.25° in the latest window. The osculating lunar apogee has wide periodic excursions (latest ±28.37° about the sampled average); lunar equation latest within-window deviation is 3.82°. A constant apogee offset inferred from one date is not justified. Near 499 CE the window averages of mean elongation and the node approach zero without fitting or changing any constants. This is evidence of a relatively favorable historical calibration era, not proof of when or how the numbers were originally selected.

At the individual Kali instant the true elongation is already −9.196° relative to DE441. At the specified modern endpoint the mean-elongation residual is +2.189°, lunar equation error −3.873°, solar equation error +0.020°, true elongation −1.704°; node relative to Sun +10.799°, lunar apogee +29.541°. The instantaneous errors differ from the window estimates.

## Sanskrit constraints

- **I.3–5** transmits revolution counts for the Sun, Moon, moving lunar ucca and retrograde pāta; the same ahargaṇa applies to all tracks. Native periods 365.258680556 d, 27.321668483 d, 3231.987079569 d and 6794.749511252 d respectively. Bhāskara's exposition of the cycle specifies the counting process, without a modern epoch-dependent correction.
- **I.7–12, III.17–25** give the diameters, inclinations, fixed solar mandocca 78°, varying epicycles, jyā and the karṇa procedure. The root phrase *śaśi-vikṣepas apamaṇḍalāt ... jha-ardham* supplies 4½° for lunar maximum latitude. Bhāskara's IV.3 discussion locates lunar north/south motion from the node (*apamaṇḍalasya candras pātāt*). The adopted tabular latitude is preserved. Reference osculating inclinations average ~5.15°; this difference is a parameter limitation, not a sign error.
- **IV.2–3, IV.33–34, IV.37–42**, with Someśvara's parallax, eclipse opposition, shadow cone and chord explanations. IV.38–39 give L = S Dearth/(Dsun−Dearth), W = Dearth(L−M)/L. Algebraically W = Dearth−(Dsun−Dearth) M/S. Both forms agree at every checkpoint. This confirms geometry and units; it does not validate empirical scale.
- Ratios give the reason: mean solar/lunar distance ratio is ~13.36 in the native geometry and ~389.23 in the latest DE441 window. Although the resulting native solar and lunar semidiameters are close (mean residuals +0.52′, +0.21′), the Sun's modeled parallax is much too large, reducing differential parallax. The native shadow cone is also narrower. These biases occur at both ends of the interval and are structurally persistent; they do not accrue as elapsed-day drift. The radius code retains the earlier IV.40 witness audit, including its inconsistent printed arithmetic.

## Ten case diagnoses

At respective model and NASA phases, signed cross-track Y, longitudinal X and radius/parallax terms contribute to
`clearance = hypot(X,Y) − target_radius − cover_radius − available_parallax`.
For solar events the available parallax is a simple optimistic global screen. It cannot compute local visibility, central path or type. For lunar events it is zero; the covered disc is the Moon and cover is the umbra. Negative clearance denotes overlap in this screen. The model's refined nearest-approach results remain separate. The reference cone is geometric (unenlarged). Catalog maxima are separately sampled in the JSON.

| Event | NASA/model | Phase error (min) | Model/ref phase gap (′) | Centre separation contribution (′) | Radius + parallax contribution (′) |
|---|---|---:|---:|---:|---:|
| 2025-03-14 LE09706 | total / none | -321.7 | 9.1 / -34.4 | +41.7 | +1.9 |
| 2025-03-29 SE09563 | partial / total | -113.7 | -71.8 / -29.9 | -49.6 | +7.7 |
| 2025-09-07 LE09707 | total / none | -171.4 | 1.1 / -43.4 | +42.2 | +2.2 |
| 2025-09-21 SE09564 | partial / annular | -309.7 | -69.9 / -27.1 | -50.5 | +7.6 |
| 2026-02-17 SE09565 | annular / none | -225.6 | 13.4 / -32.9 | +37.0 | +9.3 |
| 2026-03-03 LE09708 | total / partial | -210.2 | -31.8 / -35.2 | +3.0 | +0.4 |
| 2026-03-18 extra-2026-03-18 | none / partial | -186.1 | -29.6 / 14.6 | -53.0 | +8.8 |
| 2026-08-12 SE09566 | total / none | -125.5 | 6.5 / -37.9 | +37.9 | +6.6 |
| 2026-08-28 LE09709 | partial / total | -288.8 | -32.2 / -27.8 | -7.6 | +3.2 |
| 2026-09-11 extra-2026-09-11 | none / total | -186.2 | -36.5 / 11.0 | -54.0 | +6.5 |

Across the 49 phase clocks, native mean-elongation errors are +1.55° to +2.20° (absolute range), lunar equation errors up to 1.04° and solar equation errors up to 0.251°. The phase-time errors remain −79 to −379 minutes from the prior investigation. Native node errors relative to Sun at the 49 phase clocks range in absolute value from 7.58° to 10.96°. At the eight catalogue cases and two extras a controlled latitude decomposition at the *same* clock changes one input at a time:

1. Substitute reference elongation while retaining native node relative to Sun and the 4.5° coefficient.
2. Substitute reference node relative to the Sun.
3. Replace tabular inverse-jyā latitude by exact projected-longitude geometry tan β = tan i sin(λ−Ω), still with native inclination.
4. Substitute instantaneous reference inclination.

Closure is below 2 × 10⁻¹² arcminutes for the ten cases. The node substitution changes signed lunar latitude by roughly 37–46′, the phase term by roughly 5–12′, the geometric projection by less than 0.4′ and the inclination term by roughly 2–15′. These are ordered diagnostic sensitivities, not independent variance estimates or a recommendation to use reference positions in predictions. This rules out the choice between the adopted jyā calculation and exact spherical projection as the dominant error.

**Classification sensitivity.** Substituting just reference centre separation at the respective phase clocks while retaining native disc/parallax geometry restores overlap for all four misses and removes overlap for both extras. Conversely substituting radii/parallax alone retains both extras and does not rescue all misses (the 2025 September lunar and 2026 August solar boundary cases approach or cross zero). The test diagnoses the centre geometry as the dominant source. Radius bias remains material for near-contact cases. No new astronomical result is produced by substitution, and none of these reference inputs feeds the engine. In the two paired lunar eclipses, signed offset reverses across the shadow axis, so proximity alone cannot establish the right total/partial type. The native six incorrect existence classifications and four paired type disagreements remain under the freeze.

**Resolved:** accounting, phase signs, the dominant pāta/phase sensitivity, the contribution of mandocca via the equation proxy, distance scale versus accumulated angular drift, and cone algebra. **Unresolved under the frozen model:** numerical agreement with the eight modern eclipses, contact accuracy, a unique native longitude origin, and proof of the calendar date of Kali zero. A separate later historical profile would require explicit authorization and textual justification; the present audit does not apply one.
