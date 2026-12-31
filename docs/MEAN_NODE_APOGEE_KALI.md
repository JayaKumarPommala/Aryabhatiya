# Swiss Lahiri mean pāta and mandocca: Kali-zero seed experiment

This is an isolated seed sensitivity experiment. It neither edits ABH_ROOT constants nor resets the mean Sun or mean Moon, and does not alter the existing historical baseline or sealed 2027 forecasts. The project epoch is UT JD 588465.539675926; Swiss mean ascending node and mean apogee are calculated once there in Lahiri mode 1. The Arya native axes are *assumed* comparable to that sidereal frame; this is not a textual assertion that Lahiri was used by Aryabhata.

| Mean track | Arya at Kali zero | Swiss Lahiri seed | Seed − native |
|---|---:|---:|---:|
| Pāta (ascending mean node) | 180.000000° | 193.714313° | +13.714313° |
| Mandocca (mean lunar apogee) | 90.000000° | 91.604548° | +1.604548° |

Swiss Ephemeris 2.10.03 `MEAN_NODE` and `MEAN_APOG`, Moshier, geometric ecliptic of date, no nutation and `SIDM_LAHIRI` are used. The returned flags are recorded. The epoch lies roughly 102 years before the 3000 BCE boundary of the lunar fit interval described in [Swiss documentation](https://www.astro.com/swisseph/swisseph.htm), so this is an extrapolated ancient mean-element seed, not an observation or a high-confidence reconstructed physical orbit. Swiss's mean apogee and mean node are definition-dependent and not automatically identical to the historical quantities.

Seven same-clock January checkpoints show both-seeded node residuals of +16.863° in 499 CE, +22.327° in 1900 and +22.786° in 2026. The corresponding apogee residuals are +4.926°, +13.454° and +14.411°. These are wrapped Arya-minus-Swiss mean-element comparisons, not measured drift rates and not independent validation of the assumed sidereal frame. Twelve monthly controls in 2025 (48 profile states) cover all six native ṛtus and both ayanas.

## Conjunction trace

| Date | Swiss geometric conjunction UT | Native Arya UT | Mean node only UT | Mean apogee only / both UT |
|---|---|---|---|---|
| 22 Jul 2009 | 02:35:07 | 00:54:57 | 00:54:57 | 01:10:01 |
| 21 Jun 2020 | 06:42:05 | 02:18:34 | 02:18:34 | 02:11:25 |

On the two dates the seeded apogee moves the phase 15.07 minutes later and 7.15 minutes earlier, respectively. Node-only leaves the longitude phase unchanged, by construction. The 2009 seeded phase is still 85.1 minutes earlier than Swiss; the 2020 seeded phase is about 270.7 minutes earlier. These are model-to-model differences, not satellite contact residuals.

At Swiss conjunction, the mean-node residual Arya−Swiss is +9.0118° and +9.0513° for native versus +22.7261° and +22.7656° for the node-seeded profile (2009, 2020). The corresponding apogee residual is +12.6024° and +12.6548° native versus +14.2070° and +14.2593° seeded. This is not a full attribution: both Swiss mean-element conventions and the common-axis assumption matter.

At those same instants, native lunar latitude is +0.7185° and −0.4572°; with both seeds it is +1.7592° and −1.4998°. Swiss lunar latitude is +0.0709° and +0.1146°. The difference demonstrates that this seed does not improve these two tested latitude checkpoints; it does not establish universal failure across dates.

## Ujjain local screening

Ujjain city centre (23.18239° N, 75.77643° E, geometric horizon, zero elevation) is used for a local tangent-plane screen based on the repository's IV.33–34 formulas. Solar minimum clearance is searched ±0.35 days about each profile's conjunction. This is a screen at minimum, not a full visibility/contact calculation.

| Date | Native screen | Node-only screen | Apogee-only screen | Both seeds screen | Swiss local search |
|---|---|---|---|---|---|
| 2009-07-22 | overlap at minimum below horizon | no overlap | overlap at minimum below horizon | no overlap | visible total, maximum 00:53:40 UT |
| 2020-06-21 | no overlap | no overlap | no overlap | no overlap | visible partial, maximum 06:22:06 UT |

For 2009, a minimum below the horizon does **not** prove every contact was below the horizon. The native Moshier local search uses Swiss's own solar-eclipse solver and specified location; it is not a satellite frame observation. Native and seeded screening use different models. Original Chandrayaan TMC and INSAT-3D calibrated frames and navigational metadata remain unavailable.

Original rules: Āryabhaṭīya I.4–8, III.2–5, IV.3, IV.33–34 and IV.39–42; Bhāskara I and Someśvara's commentary in the [GRETIL text](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm). Exact native season, ayana, solar longitude, declination, node angle, karṇa, local screen and shadow traces are recorded through `diagnostics.investigation` and the reproducible JSON. Run `python mean_node_apogee_seed_audit.py`; test with `python -m unittest -v test_mean_node_apogee_seed_audit.py`. Local diagnostic logs remain private.
