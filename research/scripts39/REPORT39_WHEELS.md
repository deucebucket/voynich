> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 39: wheel-diagram geometry (issue #182)

Preregistration: `PREREG39_WHEELS.md` (merged first, PR #213). Numbers are counts and fits against nulls. No meaning is assigned.

The project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger]

## Verdict

1. **Empty rings: only f57v has them among the wheels where rings could be fitted.** f57v has 4 written bands separated by 3 ruled bands with no writing (ink fraction 0.0004, 0.0007 and 0.0016, against 0.12-0.16 in the written bands). The empty bands sit at 0.51-0.575, 0.66-0.74 and 0.78-0.86 of the outer radius and are 0.065-0.085 wide. No other fitted wheel has an empty band (one sparse band on f67r2, ink 0.005, between the central compass circles and the moon disc). That is a description of f57v, not evidence of function.
2. **Matching wheel with "opposite" writing: none found by geometry.** No other wheel has 4 written bands separated by empty bands. The nearest in layout are the zodiac wheels (2-3 ruled rings, figures between) and f67r1 (3 text rings). A text comparison of ring words was not run in this round (see Limits).
3. **Division numbers and lodge families: not significant.** Counted divisions (resolved wheels only) fall in the square family (4, 8, 16) 4 times, the triangle family (12) 2 times and elsewhere 3 times (7, 28, 15 for the zodiac). Primary test p = 0.014, above the preregistered bar of 0.005. Counting each zodiac wheel separately gives p = 0.45. Not a finding. f67r1 and f67r2 have 12 divisions each, f68v1 has 16 rays, f67v1 has 8 arms, a foldout rosette has 8 petals; f68v2 has 7 petals and f69v about 28 pegs.
4. **Ring-radius ratios do not match simple lodge ratios.** 1 of 35 successive ratios (16 wheels) falls within 3% of sqrt2, sqrt3, 2 or the golden ratio (f70v1, 1.634), against 5.6 expected under random freehand radii (null A) and 8.9 (null B). Fewer than chance, because most fitted ruled lines come in close pairs and narrow bands (ratios 1.02-1.3). No Rziha-style ratio of 2 or 1.414 between rings appears.
5. **f57v quadrants: each of the 4 repeats of the ring-3 sequence covers one quarter and is centred on a figure.** Starts lie 6.6 degrees on average from the boundaries between figures (null mean 22.6, p 0.09 by rotation; not significant at n = 4), and the repeat mid-points lie 9.2 degrees from the figure angles (p 0.18). The preregistered statistic A (starts versus figure angles) is 38.4 degrees, the worst possible, because the repeats start at the quarter boundaries, not at the figures. The f -> p change falls at repeat junctions R4|R1 (3.1 degrees from a figure boundary) and R2|R3 (19.6 degrees): the preregistered "within 10 degrees on both lines" is not met. The skeleton score does not detect the f/p slot (positive control failed), so no systematic slot change can be asserted or excluded by it.

## Part 1: wheels

Rings are ruled circles fitted by dynamic-programming path snapping and circle fit (`scripts39/wheelfit.py`, `wheels_cands.py`, `wheels_measure.py`). Candidates were accepted by rule (fit rms <= 2.4 px and strength >= 0.55) plus eye curation in `scripts39/wheels_curate.json` (add/drop by candidate index; adds are marked there). Pairs closer than 4% of radius are merged as one "double rule" (the preregistered definition did not say how to treat double lines; this is that choice). Radii are relative to the outermost fitted ring. Source: `results39/wheels.json`; overlays `results39/overlays/*.jpg`.

| wheel | file | rings | radii (relative to outer) | divisions D (kind, confidence) | centre point |
|---|---|---|---|---|---|
| f57v | 0114 | 8 | .436 .510 .575 .664 .738 .823 .923 1 | 4 figures (high) | yes (dot in rosette) |
| f67r1 | 0121 L | 4 | .772 .860 .924 1 | 12 rays (strip count, high) | covered (moon face) |
| f67r2 | 0121 R | 6 | .309 .327 .386 .882 .938 1 | 12 sectors (high) | covered (compass star) |
| f67v1 | 0122 L | 2 (faint) | .477 1 | 8 arms (medium) | covered |
| f67v2 | 0122 R | 1 (double outer band) | 1 | unresolved | covered |
| f68r1, f68r2 | 0123 | 0 (star scatter) | | none | no |
| f68r3 | 0123 | 2 | .938 1 | unresolved (about 9-12) | covered |
| f68v3 | 0124 L | 2 | .937 1 | unresolved (spiral, about 7-9 arms) | no |
| f68v2 | 0124 M | 2 | .958 1 | 7 petals (high) | covered |
| f68v1 | 0124 R | 3 | .771 .848 1 | 16 rays (high) | covered |
| f69r | 0125 | 2 | .318 1 | unresolved (about 16-17 bars) | covered |
| f69v | 0126 L | 1 | 1 | about 28 pegs (+-1, medium) | covered |
| f70r1, f70r2 | 0126 M, R | 0 fitted | | unresolved | covered |
| f70v1 (Pisces) | 0127 | 5 | .392 .432 .706 .749 1 | 15 outer figures (low; 30 in 3 rings by eye) | covered |
| f70v2 | 0128 | 3 | .584 .649 1 | 10 outer figures (medium; 15 total) | covered |
| f71r | 0129 | 3 | .629 .686 1 | 10 outer figures (medium) | covered |
| f71v, f72r1 | 0130 | 0 fitted | | 10 (eye) | covered |
| f72r2, f72r3 | 0130 | 2 | .558 1 / .885 1 | 15 (eye, low) | covered |
| f72v1, f72v2, f72v3, f73r, f73v | 0131, 0132, 0133, 0134 | 0, 1, 2, 0, 3 | see wheels.json | 15 (eye, low) | covered |

Notes. "Covered" means a drawing sits on the centre, so no pin-prick could be seen. f57v's centre dot is the rosette's. Zodiac figure counts (5+10 for the 15-figure diagrams, 5+10+15 for the 30-figure ones) are by eye on thumbnails and are the least certain entries; 10 and 15 both fall in "other", so the family test is insensitive to a +-2 error unless the true outer count is 12 or 16. The foldout rosettes (0155-0158) were counted for only 2 of 9: the bottom-middle rosette has 8 blue petals (square family); the top-middle has about 15 blue rays (14-16, unresolved) with about 10 outer lobes. The other 7 were not counted. The 0155-0157 wheels (f85r/f86v) were not measured. Eye checks: candidate-ring overlays for all 27 wheels were inspected by eye; those named here were judged good fits on that view: f57v, f67r1, f67r2, f68r3, f68v1, f68v3, f70v1, f70v2, f71r, f72v3 (10). f67v1, f67v2, f69r, f69v rings are plausible but faint and flagged "medium". f71v, f72r1, f72v1, f73r have no accepted ring: the scan found none that fit.

f57v empty bands (ink fraction between rings): .0004 (.510-.575), .0007 (.664-.738), .0016 (.776-.857 against the single line; the table's merged .923 ring raises it to .016). The four written bands are .436-.510, .575-.664, .738-.823(.857), .871-1.0.

## Part 2: families and ratios

| test | result |
|---|---|
| D in S (4, 8, 16, 32) / T (3, 6, 12, 24) / O, one entry per wheel, zodiac collapsed (n = 9: 4, 12, 12, 8, 7, 16, 28, 15, 8) | S 4, T 2, O 3; S+T = 6 against 2.4 expected; binomial p 0.014 (null: uniform D in 3..32, p(S or T) = 8/30) |
| zodiac wheels counted individually (n = 20) | S+T = 6 against 5.3 expected, p 0.45 |
| zodiac excluded (n = 7) | S+T = 5 against 1.9, p 0.017 |
| f57v removed (its 4 are figures; n = 8) | S+T = 5 against 2.1, p 0.036 |
| ratio hits (sqrt2, sqrt3, 2, golden, +-3%), 16 wheels, 35 ratios | 1 hit (f70v1 1.634); null A mean 5.56, P(>=1) 0.997; null B mean 8.94, P(>=1) 1.0 |
| lodge reference, outer/inner circle of a regular n-gon | triangle 2.000, square 1.414, hexagon 1.155, octagon 1.082 |

Reading. The family excess exists only when the 12 zodiac wheels are collapsed to one entry; once they count, there is none. With 7-9 resolved wheels and an all-integers null that gives 27% to S or T, 7 or more of 9 in S or T would pass the preregistered p < 0.005 (binomial p 0.0020 for 7 of 9); 6 of 9 (p 0.014) does not. The ratio test shows the opposite of a match: ring spacing here is dominated by double lines and thin bands, which the freehand nulls (uniform radii, equal spacing) do not reproduce, so a low count is expected and says nothing about intent. Rziha's grids were not measured by the fitter (only theoretical ratios above are used); they are 19th-century theory. No images of ordinary medieval rotae or volvelles are in `library/`, `data32/` or `docs/`: not available, nothing fetched.

## Part 3: f57v

Figure angles (head centres, marked by hand on a 10-degree grid, +-8 degrees; `results39/f57v_quadrants_marks.json`): bottom 86, left 188, top 280, right 355 (degrees clockwise from +x, y down). Boundaries (midpoints): 40.5, 137, 234, 317.5.

| repeat | start (o) | slot 9 (f/p) | end (@172) | centre | figure nearest the centre |
|---|---|---|---|---|---|
| 1 | 46.0 | 85.1 | 126.8 | 86.4 | bottom 86 (0.4 off) |
| 2 | 130.8 | 165.1 | 209.3 | 170.1 | left 188 (17.9 off) |
| 3 | 219.6 | 260.2 | 311.6 | 265.6 | top 280 (14.4 off) |
| 4 | 317.1 | 354.8 | 41.2 | 359.1 | right 355 (4.1 off) |

| statistic (rotation null, 3600 rotations) | observed | null mean +- sd | p (<=) |
|---|---|---|---|
| A: starts vs figure angles | 38.4 | 22.8 +- 11.6 | 0.91 (anti-aligned) |
| A': starts vs figure boundaries | 6.6 | 22.6 +- 12.1 | 0.093 |
| ends vs boundaries | 10.4 | 22.6 +- 11.7 | 0.22 |
| repeat centres vs figure angles | 9.2 | 22.8 +- 11.6 | 0.18 |
| B: f -> p lines (junctions R2|R3 at 214.4, R4|R1 at 43.6) vs boundaries | 11.3 (19.6, 3.1) | 22.6 +- 11.9 | 0.25 |
| all four junctions vs boundaries | 8.5 (8.2, 19.6, 3.1, 3.1) | 22.6 +- 11.9 | 0.17 |

Jittering the four marks by 8 degrees gives a mean start-boundary distance of 8.1 (95th percentile 12.1), so the near-boundary result survives the marking error but not a significance test. The quarters are not equal: repeat spans are 81, 79, 92, 84 degrees.

Slot splits (`results39/f57v_slot_splits.json`): for each of the 18 slots the skeleton score of {R1,R2 | R3,R4}, {R1,R3 | R2,R4}, {R1,R4 | R2,R3}. Best split counts 5, 9, 4 (expected 6 each if random); the 12|34 split is best in slots 8 m, 9 f, 12 t, 16 y, 17 c. Only slot 17 (c) passes the preregistered flag (score 0.688 < 0.7), and its crops are nearly blank in repeats 1-3, so it is an artefact. The positive control (slot 9, f vs p) scores 0.894 and is not flagged: the score cannot see a one-loop versus two-loop change at this crop size, so this analysis is uninformative about slot changes. Eye check on `results26/f57v_symbols/sheet.png`: at slot 9 repeats 1, 2 and 4 look alike (loop plus S stroke) and repeat 3 is the odd one (cross-like); the crops by themselves do not separate repeats 3-4 from 1-2, so the "f in 1-2, p in 3-4" split rests on the transcription. Slot 14 (@170): repeats 3-4 show a dot, repeats 1-2 a thicker stroke (the weak crops make this unreliable); slot 11 (v) and slot 12 (t) differ in repeat 2 only; slot 13 (r) differs in repeat 1 only.

## Limits

- Ring detection is not an automatic wheel finder: it needs an eye centre, and faint zodiac lines are often missed (9 of 27 wheels have 0-1 fitted rings). Ring counts are lower bounds. Curation was by eye on the overlays; the choices are in the repository.
- Divisions: 8 wheels unresolved, zodiac counts by eye, 7 of 9 foldout rosettes not counted, f85r/f86v wheels not measured. Counts are small-n and the family test has little power.
- Ring text comparison between wheels (shared ring words or sequences against a shuffled-circle null, "opposite" wheels) was not done; no wheel other than f57v has a transcribed symbol ring in this repository's results. Only geometry was compared.
- Folds and cropping of the foldouts distort geometry. Panels were identified by content (f68v1-3 order right to left, f72r panels left to right); the file names do not list panels.
- 4 starts and 4 figure marks give a coarse null (p cannot go below about 0.02 for a start-alignment statistic).
- Per-ring fitted centres agree with the shared centre within 0.8% of the outer radius for every wheel with 2+ rings (`centre_scatter_rel_outer` in `wheels.json`), so the shared-centre assumption holds where rings were found. Rings were fitted from a common eye-centre start, which biases this check toward agreement.
