> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 39 preregistration: wheel-diagram geometry (issue #182)

Written and merged before any measurement. Descriptive geometry against nulls. No meaning is assigned to any ring, division or symbol.

## Questions (owner's words, issue #182)

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger] (about f57v ring 3, f -> p slot).

## Material

Images: `library/manuscripts/voynich/source/`. Folio-to-file mapping (panels are identified by content and listed in the report): `0114-f57v`, `0121-f67r` (f67r1 left, f67r2 right), `0122-f67v` (f67v1, f67v2), `0123-f68r` (three panels), `0124-f68v` (three panels), `0125-f69r`, `0126-69v-and-70r` (f69v, f70r1, f70r2), `0127`/`0128` (f70v), `0129-f71r`, `0130-71v-and-72r`, `0131`/`0132` (f72v), `0133-f73r`, `0134-f73v`, foldout `0155`-`0158` (f85-86 rosettes). Rziha grids: `data32/masons_grids/png`. f57v symbol positions: `results26/f57v_symbols/positions.json`.

## Part 1: per-wheel measurements

Definitions, fixed now.

- **Ring** = a ruled, continuous, closed circle line visible over at least 60% of its circumference. Dashed ruling counts. Painted colour bands, figure outlines and text do not count as rings. A wheel with no ruled circle has ring count 0 (its outer text circle is recorded separately as a "text circle", not a ring).
- **Ring radii**: centre and radii fitted by least squares to points picked on ruled lines (automatic radial-profile peaks with angular coherence >= 0.5, checked and corrected by eye). One shared centre per wheel; if a per-ring centre differs from the shared one by more than 3% of the outer radius, that is reported and per-ring centres are used. Ratios r(i+1)/r(i) between successive rings, and r(i)/r(outer).
- **Division number D**: count of radial divisions in the outermost divided zone, with a recorded `kind`: `spoke` (ruled radial lines), `sector` (coloured wedge or text panel), `petal`, `figure` (zodiac figures in the outer ring), `ray`. Inner zones get their own D (`D_inner`). Counts are made by eye on enlarged crops with numbered overlays; where a count is not certain it is reported as a range and the lower/upper value is tested in both.
- **Centre compass point** yes/no: a pin-prick or dot at the fitted centre (within 1.5% of outer radius) visible on a 4x zoom crop. "Covered" if a painted or drawn object sits on the centre.
- Overlay PNGs for every wheel are written; at least 6 are checked by eye and named in the report. Wheels that fail the check are marked and excluded from the tests that need them, not silently kept.

## Part 2: families and ratios

Families for D: **S** = 2^k with k >= 2 (4, 8, 16, 32); **T** = 3*2^k, k >= 0 (3, 6, 12, 24, 48); **O** = everything else (5, 7, 9, 10, 11, 13, ...). Also reported, not part of the primary test: D divisible by 3, D divisible by 5, D = 30 (the zodiac count) as its own bin.

- Primary statistic: counts of wheels in S, T, O (one D per wheel: the outermost divided zone). Null: D drawn uniformly from integers 3..32 (S 4/30, T 4/30, O 22/30); exact binomial probability for the observed S+T count (upper tail). Secondary null: D drawn from the empirical set of D values observed in this battery, shuffled with the wheel identity (no information: reported only to show the family test is not driven by a single repeated value). Repeats in a wheel set (the 12 zodiac wheels share D by design) are collapsed: the zodiac wheels count as one entry per distinct (D, kind), and the test is also run with each zodiac wheel counted once and with all collapsed to one.
- Ratio test: constant set C = {sqrt(2), sqrt(3), 2, golden (1.618)}, tolerance +-3% on a ratio. Statistic = number of successive-ring ratios (r(i+1)/r(i)) that match any member of C. Null A ("freehand uniform"): for a wheel with k rings, k radii drawn iid uniform on (0.15, 1) of the outer radius, sorted, same k and same matching rule; 20000 simulations. Null B ("freehand equal-spacing"): equal-spaced radii with Gaussian jitter of 5% of the spacing. Both nulls are reported. Tail p for the summed match count over all wheels with >= 2 rings. The match windows cover a large share of the plausible ratio range, so power is low; this is stated in the report with the null's expected hit rate.
- Lodge geometry reference: ratio in/out of the incircle to circumcircle of a regular n-gon is cos(pi/n): triangle 1/2 (outer/inner 2), square 1/sqrt(2), hexagon sqrt(3)/2, octagon 0.924. The concentric circles in the Rziha grid PNGs are measured with the same radius fitter where at least two are visible; otherwise the theoretical ratios are used and that is stated. Caveat carried in the report: Rziha's grids are 19th-century theory.
- Ordinary medieval rota / volvelle diagrams: used as a comparison set only if images are in the repository. Searched in `library/`, `data32/`, `docs/`; if none, the report states "not available" and no external image is fetched.

## Part 3: f57v

- Centre: the fitted centre in `results26/f57v_symbols/positions.json` (1726, 1463) px. Angles: degrees clockwise from +x with y down, as in that file.
- **Figure angles**: for each of the 4 human figures, the angle of the head centre about the centre, marked by hand on an enlarged crop and written to `results39/f57v_quadrants.json` before any alignment statistic is computed. Figure boundaries = midpoints (shorter arc) between neighbouring figure angles.
- **Repeat starts**: `angle_deg` of seq_index 0 of each repeat in ring 3, and of the last symbol (index 17) as repeat end.
- Statistic A (start alignment): mean over the 4 starts of the circular distance to the nearest figure angle (one-to-one assignment, best of the 4 cyclic assignments). Null: rotate the 4 observed start angles together by a uniform random offset (10000 draws, fixed seed), keeping both configurations' spacing. p = fraction of draws with mean distance <= observed. Also stat A' with figure boundaries instead of figure angles.
- Statistic B (f -> p change): the change lies between slot 9 of repeat 2 (f) and slot 9 of repeat 3 (p); the same change reversed lies between repeat 4 and repeat 1 (the sequence wraps). Report these two angular intervals (centre line = midpoint) and the circular distance of each midline to the nearest figure boundary and figure angle; same rotation null. A change that falls on both midlines at figure boundaries within 10 degrees counts as "at a quarter boundary".
- Statistic C (other slot changes): for each of the 18 slots, skeleton chamfer distances (the method of `scripts26/f57v_symbols_analyse.py`: Zhang-Suen skeleton, centroid alignment, +-10 px shift search) among the 4 repeats. Score = mean of the distances inside the split {R1,R2 | R3,R4} divided by the mean of the cross-split distances; the same score for the other two splits {R1,R3 | R2,R4} and {R1,R4 | R2,R3}. A slot is flagged "systematic 12|34" only if its {R1,R2 | R3,R4} score is the lowest of the three splits AND below 0.7 AND an eye check of the 4 crops agrees. Null: for each slot, the score under all 3 splits is the empirical reference (a random 4-crop set gives each split equal chance); the number of flagged slots is compared with the number expected if the best split were uniform on 3 splits (1/3 of the 18 slots have 12|34 as best, 6 expected, before the 0.7 criterion). Also reported: the same count for the other two splits, so any 12|34 excess has the comparison it needs. The f / p slot is expected to flag (positive control).
- Also (issue #182, comparison of wheels): the repeat-start angle relative to the wheel's other text (does ring 3's start coincide with the start of the other text rings on f57v?). Reported descriptively from `positions.json` only if the other rings' start points can be read from the transcription layout; otherwise stated as not done.

## What counts as a result

- Wheel measurements are descriptive. A family or ratio "match" is reported with its null probability and is not called a finding below p = 0.01 uncorrected on the primary tests; there are two primary tests (family S+T count, ratio match count) so the bar is p < 0.005 each.
- f57v tests: statistic A and B are the primary ones; with n = 4 starts the smallest attainable p is limited by the null grid and is reported as is.
- "Empty rings": the number of ruled ring bands that carry no writing, listed per wheel with their radial position as r(inner)/r(outer); no inference beyond co-location.
- Limits written in the report: freehand, hand-picked line points, folded and cropped foldouts distort geometry, panels identified by content, 12-wheel zodiac counts cannot be treated as independent.
