# Sūryadeva manuscript-apparatus, quadrant manda and penumbral audit

[Commentaries](../index.html#commentary-pipeline) · [Reproduce](../lunar_manuscript_audit.py) · [Reviewed JSON](../validation/lunar_manuscript.json)

## Scope and manuscript access

This completes the three remaining **investigation passes**, not a
four-case repair. No new constants, initialization, observer location,
NASA-driven phase correction, or selected threshold; strict root and
the historical combined baseline remain byte-for-byte frozen. The
historical baseline already includes the separately disclosed later
Parameśvara mean terms and geometric extensions, so it is not strict
Āryabhaṭīya. No additional secular term is applied in this run.

K. V. Sarma's 1976 critical edition, Part III, of Sūryadeva Yajvan's
Bhaṭaprakāśikā is the independent commentary witness. Its introduction
(pp. xvii–xxiv) identifies five Malayalam-script palm-leaf manuscripts
held at the Kerala University Oriental Research Institute and Manuscripts
Library, Trivandrum:

| Siglum | Shelfmark | Family | Physical description |
|---|---|---|---|
| A | C. 224-A | I | 75 folios; Edappally collection |
| B | 5957-B | I | 72 folios; Suchindram collection |
| C | C. 2320-A | I | 84 folios; Agni Śarman Bhaṭṭatiri collection |
| D | C. 2475-A | II | 59 folios; Edappally collection |
| E | C. 2121 C and D | II | 54 folios; Āranmuḷa collection |

[Introduction and textual genealogy](https://sa.wikisource.org/wiki/ARYABHATIYA_OF_ARYABHATA).
They are five distinct witnesses, not five independent traditions:
the editor reconstructs two families descending from a common defective
archetype. Three Madras manuscripts (13390, 13392, 13393) were examined
and excluded by the editor on account of pervasive errors. The
[British Library Mackenzie VIII 46](https://searcharchives.bl.uk/catalog/032-003720634)
is a further palm-leaf witness, Gola beginning at fol. 24; the catalogue
also describes its text as particularly inaccurate. It requires onsite
consultation.

**Access limitation:** the five original leaves and the British Library
leaf images were not obtainable in this run. The evidence here is the
editor's witness-specific critical apparatus, with direct inspection of
the photographed printed pages below, not fresh direct manuscript
collation or a claim of universal agreement.

### Targeted apparatus readings (not new constants)

* [IV.3, printed p.125, scan /177](https://sa.wikisource.org/wiki/पृष्ठम्:आर्यभटीयम्.djvu/177).
  The critical text's *स्वपातोन्नतचन्द्रज्या* and the D/E
  *चन्द्रभुजज्या* reading describe the lunar jyā from its node.
  Note 2 D *स्वपातोन्नत*; note 3 D/E *चन्द्रभुजज्या*; note 4 D
  *विक्षेपज्या*; note 5 E *भागहारः*. The operative proportion is
  **परमविक्षेपो गुणः, कर्णो हारः**: multiply by maximum latitude
  and divide by true karṇa. This is not evidence for another node rate.
  The reading is independent confirmation of the proportional siddhānta
  rule previously tested from Mahābhāskarīya. The first corrected Moon,
  not the mean Moon, supplies the nodal argument.
* [IV.37–38, p.169, scan /221](https://sa.wikisource.org/wiki/पृष्ठम्:आर्यभटीयम्.djvu/221).
  Note 1 E *शशी* instead of *चन्द्रः*; note 2 D/E expanded introductory
  wording; note 3 E haplographic omission of *अमावास्यान्ते*; note 4
  A/B/C *एवमधश्चन्द्रः*, E *एवंविधश्चन्द्रः*; note 5 E *मास्यन्ते*;
  note 7 E *प्रक्षिप्यते*; note 10 A omits a prose phrase about covering
  the Sun. These are contextual variants, not a transmitted alternative
  lunar phase origin or penumbral threshold.
* [IV.38–39, p.170, scan /222](https://sa.wikisource.org/wiki/पृष्ठम्:आर्यभटीयम्.djvu/222).
  The root shadow-length rule specifies Earth diameter and Sun–Earth
  distance divided by the difference of diameters. Note 9 A omits
  *लब्धं*; note 10 A omits *भूच्छाया*, E omits *भू*; note 11 B/C/D/E
  use *प्रमाणं* for *मानं*. No different numerical diameter or
  separate penumbral-contact formula emerges.
* [III.6 and III.10, Sanskrit commentary](https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!suryadeva.3).
  The commentator expressly describes add three rāśis to the lunar
  apsis and six rāśis to the reverse-running node, then subtract from
  a circle. At Kali 3600 he describes the mean positions from the
  Gītikā proportions as correct and says subsequent mean positions and
  ayanas need traditional corrections. He cites Lalla and explains
  Śaka 420 versus 421 as a one-year discrepancy. This is a historically
  explicit admission of secular correction, not permission to change
  the frozen effective rates. The new terms are not extrapolated and
  no external observations initialize our state. The online transcription
  of the Lalla quotation is incomplete.

## 1. Independent first corrected longitude

On elapsed day d and unchanged yuga civil count D, calculate each
whole-revolution remainder directly. The Sūryadeva III.6 reconstruction
of the apsis and east-positive node is

    A = (360 d a/D + 90) mod 360
    P = (-360 d p_abs/D - 180) mod 360.

These are exactly the three-quarter-yuga residues from the original
Gītikā counts; exact rational equality is asserted at every evaluated
state, before existing historical terms when those are enabled. No
assumed offset was obtained from eclipse observations.

III.21 explicitly interpolates the 225-arcminute jyā cells, uses
kramajyā in odd quarters and utkramajyā in even quarters, and returns
the arc of the value multiplied by epicycle circumference and divided
by 80. The commentary also discusses applying the even-quarter
correction from the preceding endpoint. For the Sun and Moon, write
a for absolute anomaly reduced to the first/two quadrants, q for the
unchanged effective epicycle ratio, J for the original tabulated
linear jyā and A_J for its tabular inverse (degrees).

    direct magnitude = A_J(q J(a))
    literal sequential magnitude in second quadrant
                     = A_J(q R) - A_J(q (R - J(a))).

For the lower half-circle reflect signs. The literal sequential
interpretation is tested rather than silently asserting the two are
identical. For each set of 2,881 anomaly samples, max difference is
approximately zero for Sun, 0.005641741° for Moon (0.3385045′).
The source III.24 karṇa iteration is independently executed as
K_next = hypot(J(a), J(90-a) + q K); stop when numerical agreement
is reached. No increased inclination or altered diameter.

For lunar latitude, Sūryadeva IV.3 explicitly gives

    beta_first = i J(first corrected longitude - P) / K_first
    beta_second = beta_first M_first / M_second.

Here K is in jyā units, M in yojanas. The second equation belongs
to the already-reviewed later TS VIII historical transfer only,
not to an additional Āryabhaṭīya rule. The strict Sūryadeva control
uses the first latitude and original IV.39–43 umbral chord without
this later transfer, Acyuta's longitude reduction or Parameśvara's
mean terms.

## 2. Full recurrence replay, no reference inputs

Six uniformly applied profiles over all 222 lunar oppositions:
74 contemporary and two source-count recurrence neighbouring
windows (2003–08 and 2039–44). Each is rephased and moving contacts
solved independently; 1,332 profile evaluations. All are hashed
before the NASA CSV is read. The catalogue contains 36 events.
Comparison includes every non-eclipse phase.

| Profile | Earlier /74 | 2021–26 /74 | Later /74 | Largest contemporary phase displacement vs baseline |
|---|---:|---:|---:|---:|
| Frozen historical | 70 | 70 | 72 | 0 min |
| Sūryadeva linear jyā, direct arc, historical inverse latitude | 70 | 70 | 72 | 0.346612 min |
| Literal quadrant arc, historical inverse latitude | 70 | 70 | 72 | 0.733267 min |
| Literal quadrant arc, Sūryadeva proportional latitude | 72 | 70 | 69 | 0.733267 min |
| As above without later Acyuta projection | 72 | 70 | 69 | 11.936296 min |
| Strict Sūryadeva first position, umbral-only | 62 | 61 | 62 | 400.866249 min |

The first five rows compare full extended classes; the strict
row compares the distinct umbral-only taxonomy, not the same
denominator of classes. The two proportional candidates repair
2023-09-29 and 2024-10-17, regress 2021-11-19 and 2024-03-25,
and regress three phases in the following recurrence window.
They do not solve 2023-04-06 or LE09702. No promotion.

| Contemporary case | NASA | Frozen | Proportional candidate |
|---|---|---|---|
| 2023-04-06 | none | penumbral | penumbral |
| 2023-05-05 LE09702 | penumbral | partial | partial |
| 2023-09-29 | none | penumbral | none |
| 2024-10-17 | none | penumbral | none |

## 3. Penumbral interpretation: distinguish taxonomy and physical geometry

IV.37–40 describes Earth shadow and gives the taper of **one** shadow;
the scanned Sūryadeva commentary explains the shadow as darkness
rather than specifying a second semi-shadow contact class. The
extended finite tangency cone used by our historical predictor is
geometric supplementation, not a separately attested Sanskrit
penumbral classification. IV.47's one-eighth reporting convention
is solar; transferring it to the lunar penumbra would be unsupported.

A diagnostic on the unchanged exact tangent cone defines dimensionless
signed eclipse magnitude = -minimum signed penumbral clearance /
lunar diameter. The comparison uses native moving minima; the
NASA magnitudes use the catalogue's own geometry, so the numbers
are not asserted identical. Across all 222 phases, seven native
penumbral-only predictions are absent from the reference. Their
magnitudes are 0.094446, 0.015678, 0.080652, 0.019801, 0.127773,
0.182518 and 0.227686. Four genuine penumbral-only matches have
magnitudes between 0.997824 and 1.202468. Two reference penumbral
events are predicted partial (LE09702 and the 2042-09-29 recurrence).

Mathematically, if a *hypothetical* filter retained penumbral-only
events when magnitude >= threshold, every false penumbral-only
event above would be suppressed while those four true penumbral
matches would survive for thresholds in (0.227686..., 0.997824...].
There is no source basis for choosing a threshold in that interval;
it comes from the reference labels, and it cannot repair the two
wrong umbral overlaps. Even an inadmissible transfer of IV.47's
1/8 threshold suppresses only four of the seven. **No filter is
installed.** Report the full physical discrepancy, not a relabelled
pass. The native historical umbral-only result from the earlier
audit remains 73/74 in the contemporary window, while historical
full result remains 70/74.

## Reproducibility and evidence boundary

    python lunar_manuscript_audit.py > validation/lunar_manuscript.json
    python -m unittest discover -s tests -p test_lunar_manuscript.py -v

The structured private JSONL trace logs source witness IDs and limits,
grid comparisons, all native states/angles, karṇa and latitude, moving
contact minima and individual roots, exact ledger fingerprint, then
each separate reference record and threshold diagnosis. The original
canon, baseline and earlier validation files remain unchanged.
The complete source-only variant loop yields no defensible four-case
repair; all four remain visible in the frozen historical extended
profile. Scientific closure requires a new independently attested
reading or access to additional manuscript folios, not optimizing
a threshold against NASA. Catalogue: [NASA Lunar Eclipse Catalog](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html).
