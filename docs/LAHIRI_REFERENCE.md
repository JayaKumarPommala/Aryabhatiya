# Lahiri reference-frame comparison: 2009 and 2020

This is a comparison of the strict `ABH_ROOT` Python engine with Swiss Ephemeris, not the calibrated historical overlay. Āryabhaṭīya's native zodiac is compared with Swiss Lahiri as an explicit coordinate hypothesis, not as evidence that Āryabhaṭa prescribed Lahiri. No constant, epoch, model or sealed prediction is changed.

## Conventions

- Swiss Ephemeris 2.10.03, `SIDM_LAHIRI` (1), `FLG_SIDEREAL`, geocentric, geometric (`TRUEPOS`), no nutation (`NONUT`), ecliptic of date. `calc_ut` uses UT; its internal ΔT is Swiss's convention.
- The installed Moshier backend (`FLG_MOSEPH`) was explicitly requested and its returned flags checked. This is **not** the Swiss-file/DE441 backend used in prior research. No unsupported precision comparison across profiles is claimed.
- Swiss conjunctions are roots of geometric ecliptic Moon minus Sun longitude. Ārya roots use the project's existing longitude and ahargaṇa conventions. UT dates are proleptic Gregorian. Other flags, observed conjunctions, and light-time conventions produce different values.
- Satellite acquisition timestamps and navigated original frames were unavailable. The comparison cannot measure the satellite shadow, local contacts, nor the eclipse type in an observed frame.
- Gītikāpāda I.4–8; Kālakriyāpāda III.2–5; Golapāda IV.3 and IV.33–42; see Bhāskara I and Someśvara in the [GRETIL edition](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm). Their source-defined native axes and parameters are not retroactively identified with Lahiri.
- Swiss's [programming documentation](https://www.astro.com/swisseph/swephprg.htm) describes `SE_SIDM_LAHIRI` and `SEFLG_SIDEREAL`.

## Geometric conjunctions

| Event | Swiss UT | Strict Arya UT | Arya minus Swiss |
|---|---|---|---:|
| 22 July 2009 | 02:35:07 | 00:54:57 | −100.16 min |
| 21 June 2020 | 06:42:05 | 02:18:34 | −263.52 min |

Earlier reported +7.27/+8.36 minute differences came from the separate historically calibrated overlay, not this strict-native profile. They are not satellite measurement residuals.

## Same-instant sidereal position comparison

| Swiss conjunction | Lahiri ayanāṃśa | Arya native Sun | Swiss Lahiri Sun | Arya native Moon | Swiss Lahiri Moon | Arya Moon latitude | Swiss Moon latitude |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2009-07-22 02:35 UT | 23.99055° | 95.15389° | 95.45302° | 96.08347° | 95.45302° | +0.71846° | +0.07093° |
| 2020-06-21 06:42 UT | 24.14305° | 66.04063° | 66.22426° | 68.19391° | 66.22426° | −0.45721° | +0.11460° |

## Reverse comparison: Swiss first

Values are degrees in the selected Lahiri comparison, at the Swiss geometric conjunction. Signed residual is Arya minus Swiss, wrapped to [−180°, 180°); latitude is ordinary subtraction. The Arya node and mandocca are the native `track` outputs, not fitted states.

| Quantity | 2009 Swiss | 2009 Arya | Residual | 2020 Swiss | 2020 Arya | Residual |
|---|---:|---:|---:|---:|---:|---:|
| Sun longitude | 95.45302 | 95.15389 | −0.29913 | 66.22426 | 66.04063 | −0.18362 |
| Moon longitude | 95.45302 | 96.08347 | +0.63046 | 66.22426 | 68.19391 | +1.96965 |
| Mean ascending node | 276.26611 | 285.27792 | +9.01182 | 64.97793 | 74.02926 | +9.05133 |
| Mean apogee / mandocca | 268.14966 | 280.75210 | +12.60244 | 352.21474 | 4.86952 | +12.65477 |
| Lunar ecliptic latitude | +0.07093 | +0.71846 | +0.64753 | +0.11460 | −0.45721 | −0.57181 |

Swiss `MEAN_NODE` and `MEAN_APOG` have Swiss-specific mean-element definitions; an Arya mandocca is not automatically identical to Swiss mean apogee. These numbers are therefore convention-dependent comparisons, not direct measurements or independent proof of a specific faulty constant. The Swiss source in this run is Moshier, not an independent instrument observation.

The solar–lunar angles are frame-invariant under a common longitude rotation: at the two Swiss roots Arya's Moon−Sun is +0.92958° and +2.15328°, respectively, versus approximately 0° in Swiss. The Moon−mean-node arguments are +170.80555° versus +179.18691° (2009) and −5.83535° versus +1.24633° (2020). Their signs and differences cannot be removed by changing a shared ayanāṃśa.

The native-zodiac versus Lahiri residuals depend on the frame-equivalence hypothesis. A common rotation of both Sun and Moon leaves their elongation unchanged, as do Moon–node and Moon–mandocca arguments when all are rotated together. Applying Lahiri does not itself fix physical contact timing, latitude or an eclipse classification.

The native seasonal contexts at Swiss geometric conjunction are Varṣā/Dakṣiṇāyana (2009) and Grīṣma/Uttarāyaṇa (2020). The JSON and private diagnostic log retain true and mean solar positions, boundaries, declination, node and mandocca arguments, native latitude, karṇa and a geocentric chord screen. The screen is neither a global eclipse type calculation nor an observed satellite contact.

Reproduce with `python lahiri_reference_audit.py`; locally review `.aryabhatiya/logs/`. Run `python -m unittest -v test_lahiri_reference_audit.py`. The audit intentionally fails if Swiss falls back from the explicitly requested Moshier backend.
