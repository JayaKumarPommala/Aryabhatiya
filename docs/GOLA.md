# Golapāda implementation notes

The [reader](../index.html) follows the numbering in the [Shukla–Hayashi Sanskrit e-text](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya.htm). The procedural source is the [Sanskrit commentary of Bhāskara I and Someśvara](https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/6_sastra/8_jyot/aryabhcu.htm). This is an executable interpretation of those passages. The event solvers and coordinate projections are implementation choices. No modern orbit model or star identification enters this path.

## Latitude and distance

I.7–9 supply diameters, maximum declination, latitude coefficients and first nodes. III.17–25 and the commentary on III.25 specify the distance divisor. IV.2–3 distinguish the reference angles.

| Body | Reference | First node | Latitude coefficient |
|---|---|---:|---:|
| Moon | Corrected longitude | Retrograde lunar node | 4.5° |
| Mercury | Śīghrocca | 20° | 2° |
| Venus | Śīghrocca | 60° | 2° |
| Mars | Corrected longitude | 40° | 1.5° |
| Jupiter | Corrected longitude | 80° | 1° |
| Saturn | Corrected longitude | 100° | 2° |

Let J be the tabular jyā, R = 3438, and u the reference minus the ascending node. For the Moon use inverse J of J(4.5°) × J(u)/R. For the five planets use coefficient × J(u)/K in degrees. K is the product of manda and śīghra karṇas divided by R. A distance-scaled coefficient need not bound the apparent latitude. The Sun lies on the ecliptic. The nodes themselves have latitude zero.

For manda anomaly k and circumference fraction f, iterate K′ = hypot(J(k), J(90°−k) + f K) from R until the difference is below 10⁻⁹ radius units. For śīghra use hypot(f J(k), R + f J(90°−k)) without iteration. The final correction arguments of the original longitude profile supply these anomalies. The unchanged longitude equations avoid introducing a second correction.

The default is the explicit fixed-node reading in I.9. The optional commentary muktaka starts from 1,986,120,000 elapsed kalpa years, with 1, 3, 2, 4 and 5 revolutions respectively in 35,750,224,800 years. Only the five planetary nodes change. The lunar node and all apsides keep the original profile.

## Local horizon

I.8 gives 24° obliquity. IV.13–14 and IV.18–32 motivate the local meridian, declination and horizon. IV.24–27 supply the frozen-declination check. Declination jyā D equals J(24°) × J(solar longitude)/R. The diurnal radius is √(R²−D²). The ascensional difference has sine D tan(latitude) divided by that radius. Its arc plus 90° gives the noon half-day diagnostic.

For event times the engine solves the moving Sun’s horizon crossing. It projects the observer’s zenith onto the ecliptic and finds where its scalar product with the solar direction vanishes. Earth rotation comes from the mean Sun plus the mean daily turn, with longitude measured eastward from the reference meridian. All sine and cosine components use the original jyā table. A numerical scan with extrema and bisection returns the centre crossings in the local mean day. No refraction, terrain, horizon dip, time zone or daylight saving correction is supplied. Latitude 22.5° is the IV.14 idealized Ujjayinī geometry.

## Solar and lunar contacts

I.6–7 and II.10 give 216,000 yojanas for the lunar circumference, the orbital ratio from revolution counts, and circumference 62,832 for diameter 20,000. Scale each mean orbital radius by its manda karṇa divided by R. Convert diameters to apparent semidiameters using R in arcminutes. Distances stay in yojanas.

IV.37–40 give the eclipse geometry. For solar distance S and lunar distance M, the terrestrial shadow length is L = S × 1050/(4410 − 1050). The umbra diameter at the Moon is 1050 × (L − M)/L. The online commentary numerical example gives S = 459585 and M = 34377. These yield L = 143620.3125 and a width of 798.671693. The e-text prints 689 for the width. The engine retains the verse arithmetic and flags the discrepancy, without silently editing the witness.

A conjunction or opposition seeds the search. For a local solar eclipse IV.33–34 motivate the difference of the lunar and solar parallaxes. The observer’s vector is projected along and across the ecliptic in a common tangent plane, multiplied by R × 525 × (1/M − 1/S) arcminutes. For lunar eclipses the shadow and lunar disc share a geocentric plane. Coordinates only add horizon diagnostics to lunar events.

IV.41–44 give the outer and inner chord half-times √(r² − y²)/v using the radius sum or absolute difference, cross-track offset and relative daily motion. The reported chord estimates use the instantaneous speed at maximum. Actual contacts are found by repeatedly updating the geometry and solving separation equal to the radius sum or difference. This implements the commentary’s refinement intent with bisection. Maximum minimizes the exterior clearance. IV.47 supplies the solar one-eighth flag. This historical criterion is separate from whether an event lies above the horizon.

A geocentric solar search misses eclipses only visible away from Earth’s centre. Supply coordinates for a local search. Local results retain below-horizon alignments with explicit flags at the contacts and maximum. No worldwide path, penumbral-only lunar events, atmospheric visibility or modern predictive precision is claimed. This historical engine is unsuitable for planning eclipse observations.

## IV.40 and the printed example

[Śukla, pp. 278–279](https://archive.org/details/AryabhatiyaWithBhaskaraSomeshwarCommentary/page/n398/mode/1up) gives ३४३८ where the electronic first radius reads 3439. The print already contains ६८९, ८०० । १९ and ३१ । १०. See the [second scan](https://archive.org/details/aryabhatiyaofaryabhattacommentaryofbhaskaraisomeshvarakripashankarshuklavol2_820_s/page/n405/mode/1up) of that edition. The printed solar distance changes from 459585 to 457585 within the example.

[Mahābhāskarīya V.72–73, p. 318](https://archive.org/details/tdl.58526-mahabhaskariya-of-bhaskaracarya-with-the-bhas-ya-of-govindasvamin-and-/page/n454/mode/1up) supplies the equivalent subtraction W = 1050 − 3360 M/S. For this example the two expressions agree as exact fractions. The full angular diameter W × 3438/M is 79.874139′ and the radius is 39.937070′. Carrying 143620 gives 798.671146 yojanas. Even treating 689 as the diameter would give a radius of 34.453006′. Interpreting the printed pair as 800′19″ cannot reproduce either result. Bhāskara’s II.18 exercise uses diameters 80 and 32, consistent with the nearest whole minutes for the shadow and Moon. This supports the scale only.

[Śukla, p. cxiii](https://archive.org/details/AryabhatiyaWithBhaskaraSomeshwarCommentary/page/n116/mode/1up) describes Bombay University 335 (accession 2495) as complete but defective. [Yano, note 1](https://www.jstage.jst.go.jp/article/ibk1952/26/2/26_2_1046/_pdf/-char/en#page=4) calls it an incomplete copy of 329. No original leaves were available for direct comparison. Attribution to a particular copyist or editor remains open. The printed values, electronic text and calculations are separate in V17.
