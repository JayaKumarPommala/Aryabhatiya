# Lunar axis, bhūcchāyā and candravyāsa — isolated overlap budget

[Commentaries](../index.html#commentary-pipeline) · [Native diagnostic](../lunar_axis_budget_audit.py) · [Reference join](../lunar_axis_budget_compare.py) · [Reviewed results](../validation/lunar_axis_budget.json)

## Source and method

All original constants, epoch and historical combined baseline are unchanged.
The historical combined model includes previously disclosed later rules; the
penumbral cone is an extension, not an independently transmitted ABH eclipse
category. No modern position, parameter, observation or geometry is fed into
any native prediction. The previous full-century 1,237-phase ledger, hash
`6df1690c466a24960ee44c85b2dafacd7610c0373aae3d9c6f1093f38bf06cb7`,
is reverified. The first phase, all three moving contact minima, ingress and
egress, season, ayana and boundary contexts were logged in that sweep.
Independently minimize the existing transverse axis distance at each native
phase, re-evaluate native outer minimum and phase, and log all native contexts.
This diagnostic selects no NASA time or event. Native new digest
`8cb08cd4a677879638ffd162dba802bd35eb33d2955a5b6347cbf0b29dcdebb8`.
First versus second karṇa at the native minimum is separately frozen for
all phases before catalogue comparison. No new predictive law.

**Original evidence:** cached, digest-verified Bhāskara I/Someśvara
[GRETIL/Shukla edition](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm),
not new physical manuscript collation.

- I.6–9: orbital radius ratio from relative revolutions and lunar
  circumference; physical diameters 1050, 315, 4410 yojana.
- IV.3, commentary lines 6093–6110: *pātaśabdena candramasaḥ
  vikṣepāpakramamaṇḍalayoḥ saṃyogaḥ*; *ardhapañcamāḥ bhāgāḥ*;
  *sphuṭacandramasaḥ pātaḥ viśodhyate*. Latitude derived from the
  moving node and transmitted 4.5° inclination.
- IV.39: *bhūravivivaram vibhajet bhūguṇitam tu ravibhūviśeṣeṇa*.
  Shadow length by similar triangles. Bhāskara lines 7011–7013 use
  S=459585 and diameters 4410, 1050; line 7025 uses M=34377.
- IV.40: *chāyāgracandravivaram bhūviṣkambheṇa tat samabhyastam*.
  Subtract lunar karṇa from cone length and scale by Earth diameter.
  Retain actual verse arithmetic; the inconsistent printed 689 is
  already separately addressed in [GOLA](GOLA.md).
- IV.41–42: *śaśivikṣepavargitam śodhyam*; independent Sun, Moon
  and pāta contact refinements *yāvat aviśeṣam*.
- III.2–5 and Bhāskara/Laṭadeva: native ṛtu and both ayanas logged.

**Reference only:** [NASA lunar catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html)
and [key to catalogue](https://eclipse.gsfc.nasa.gov/LEcat5/LEcatkey.html).
Gamma is center-to-shadow-axis separation in Earth equatorial radii at
greatest eclipse; P and U are signed linear eclipse magnitudes. The
228 rows (IDs 09651–09878) match the existing catalogue extract
except for the added gamma column. NASA reference predicts future
eclipses, uses its own shadow conventions. No event data used to
construct the native minimum. **Eclipse Predictions by Fred Espenak and
Jean Meeus (NASA's GSFC).** [Reference data](../evidence/nasa_lunar_gamma.csv).

## 1. Native radius and common midpoint

Let R_E, R_M, R_S be half the unchanged diameters, K=R_M/R_E=0.3,
x the signed-cone axial coordinate in yojanas, and h the nonnegative
transverse coordinate in Earth radii. S and M are second karṇa for
the previously frozen historical profile. In IV.39–40, the native
umbral radius in Earth radii is

    rho_U_source = 1 - (R_S - R_E) M/(R_E S).

For the already implemented finite tangent cone write
q=(R_S+R_E)/S, z=(R_S−R_E)/S. Rearrange its existing signed gaps
algebraically (not as a new predictive formula):

    rho_P = 1 + q*x/R_E + h*(1-sqrt(1-q*q))
    rho_U = 1 - z*x/R_E + h*(1-sqrt(1-z*z))
    m_P or m_U = 1/2 + (rho - h)/(2*K).

The midpoint of the two effective radii is therefore

    (rho_P + rho_U)/2 = 1 + x/S + small tangent-normal remainder.

This shows the common enlargement is structurally tied to the
native finite solar distance, not independent of source orbital
scales. The radius identities close to 1e-12. Maximum difference
of effective tangent umbra from literal IV.40 is 0.000082350
Earth radii across the 228 matched events. It cannot explain the
observed common overlap excess. The original text prescribes the
umbra; the midpoint including penumbra is our diagnostic on the
existing extended model, not a separately transmitted verse.

| Distance ratio or radius | Value |
|---|---:|
| Native mean orbital ratio S_revs/M_revs | 0.074800874 |
| Bhāskara IV.39–40 worked M/S = 34377/459585 | 0.074800091 |
| Mean first karṇa M/S at native center minima | 0.074634389 |
| Mean second karṇa M/S | 0.074527610 |
| Mean axial x/S | 0.074521370 |
| Mean tangent-normal midpoint remainder | 0.000008992 |
| Mean native midpoint | 1.074530362 |

The two independently transmitted/example ratios agree within
8e-7. First vs second karṇa changes mean M/S by ~0.000107, and
the original linear taper using first distances gives mean umbral
radius 0.761170 versus 0.761512 with second distances. This
excludes the later distance transfer and exact tangent-vs-linear
difference as the dominant mean effect. It does not imply a
unique explanation for each individual near-contact case.

## 2. Compare the same diagnostic conventions at each model's own greatest

NASA's published IAU mean lunar radius 0.2725076 Earth equatorial
radii (see [NASA mean lunar radius](https://eclipse.gsfc.nasa.gov/SEpubs/20021204/text/lunar-radius.html))
is used here **only** as a reference normalization, not a claim
that the lunar catalogue adopted that precise constant. The
reported mean-minimum radius 0.272281 is a sensitivity endpoint
for this reconstruction only; neither enters native calculation.
Native use of R_E is a source-radius normalization rather than a
claim of modern equatorial flattening. Gamma is from the lunar
catalogue itself, independent of either normalization choice.

For reference K_r, absolute gamma g_r, and catalogue magnitude
m_r, reconstruct an effective radius rho_r=g_r+(2*m_r−1)*K_r.
At the respective independent native and reference center minima,

    m_n − m_r =
       [(g_r − h) + (rho_n − rho_r) + (K − K_r)*(1 − 2*m_r)]/(2*K).

The three terms are center, effective-shadow and lunar-disc
normalization budgets, respectively. Equality is checked for
every event, not inferred from regression. Different instants,
shadow flattening/enlargement and reference convention mean the
budget is a diagnostic partition, not a measured physical radius
or calibrated correction. The maximum native center-minimum vs
outer-clearance-minimum time difference is 0.048394 min.

| Radius (Earth radii, mean over 228) | Native | Reference-derived |
|---|---:|---:|
| Penumbra | 1.387524 | 1.289976 |
| Umbra | 0.761537 | 0.735235 |
| Midpoint | 1.074530 | 1.012605 |
| Half width | 0.312994 | 0.277370 |

Reference midpoint with the alternative mean-minimum normalization
is 1.012390. The result is insensitive at that diagnostic scale.

| Mean magnitude residual component | Penumbral | Umbral |
|---|---:|---:|
| Center | +0.018659 | +0.018659 |
| Shadow | +0.162581 | +0.043836 |
| Lunar disc normalization | −0.090105 | +0.003172 |
| Total | +0.091136 | +0.065668 |

All 228 signs of gamma agree; 146 native absolute axis distances
are smaller. Mean native minus reference absolute gamma −0.011196
Earth radii. In each of the six ṛtus the reference-derived shadow
component exceeds the mean center component for both shadows.
The magnitude mean residuals in the past 59 events and future
169 catalogue events are separately included. Opposite ayanas and
natural gamma bins are controls, not switches. 197/228 correctly
typed events; 36 false positives among 1009 non-event phases; no
misses. All 67 mismatches and four contemporary failures remain.
The large common radius excess is a structural scale effect; the
source arithmetic does not authorize editing I.6–9 or IV.39–40.
A wholesale node shift is not supported by this result.

## 3. Reproduce and validate

    python lunar_season_migration_audit.py > /tmp/native_migration.json
    python lunar_axis_budget_audit.py /tmp/native_migration.json > /tmp/native_axis.json
    python lunar_axis_budget_compare.py /tmp/native_axis.json > validation/lunar_axis_budget.json
    python -m unittest discover -s tests -p test_lunar_axis_budget.py -v

Native ledger and first-distance diagnostics hashes are retained
in reviewed JSON. Full raw trace remains local. The prior
century classifications, catalogue columns, blind sample
center minima and exact decompositions are checked by tests.
No constants, predictions, contact thresholds or model rules
were changed; no source-supported repair has yet been found.
