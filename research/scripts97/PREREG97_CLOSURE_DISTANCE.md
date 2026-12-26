# Round 97 preregistration: is closure at line breaks and drawing gaps a distance effect?

Written 2026-11-22 and merged before any round-97 Voynich glyph-dependence statistic is computed. Refs #370 (review 3, proposal 1) and #325 (round 86). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Only glyph-pair dependence across junctions, ink distances and their relation are measured, as numbers against nulls and controls.

## The question

K42 / C1 (no glyph dependence across the line break) and C1b (round 86: dependence across ZL drawing gaps `<->` inside a line drops to break level) are read as "the run of writing is the unit of composition". The third review's exploratory pilot (`review/checks80/explore_G_by_ink_gap.py`, numbers in issue #370) found that dependence across ordinary in-line spaces falls with the ink gap: G excess 0.31 / 0.11 / 0.03 bits (z +23.9 / +9.7 / +2.6) for narrow / middle / wide thirds, +18.3 / +16.7 / +6.6 with the gap residualised on the flanking glyphs. If junction dependence simply decays with physical distance, line breaks and drawing gaps (long distances) would look closed for that reason alone.

- **Unit reading:** in-line dependence keeps a floor at every in-line distance (a plateau); breaks and drawing gaps fall below that floor.
- **Distance reading:** in-line dependence decays to null within the in-line range; breaks and gaps sit on the decayed curve, so their closure needs no unit.

## Known before this file (disclosure)

- The pilot numbers above and round 86's numbers (G z +1.0 at 748 transcription-level gap junctions, matched within-line +8.7, breaks +0.2).
- **Geometry only, no dependence statistic**, inspected while building the data (`scripts97/common97.py`, `build()` and `text_gaps()`):
  - Round 81 junctions on the 90 imaged pages: certain spaces S 5,464 measured (440 joined), uncertain U 518, ZL drawing gaps D 242 (28 joined). Line breaks (round 51 definition: consecutive lines of one paragraph) with both edge glyphs aligned: 731 (2,308 break pairs fall on unimaged lines, 244 unmeasured).
  - The round-81 owner-span gap at D junctions is small (median 0.60 piece widths, 26% below 0.1) because the aligner often assigns plant stems and other drawing ink to glyph units (crops of 24 random D junctions checked by eye). It is not a usable drawing width. A drawing-anchored text-free width (below) finds a drawing component for 135 of the 242 D junctions, median 2.3 piece widths (quartiles 1.4 / 3.6). Faint stems are missed.
  - The text-free width at S junctions correlates with the round-81 span at Spearman 0.74; 9.6% of S junctions have text ink in the junction column (width 0; dropped). Breaks: facing-edge distance median 44 piece widths (5-95%: 15 to 68), line pitch median 2.3 piece widths.
- **Controls piloted (allowed: controls are not blind data):** the planted generators and the prose texts on the Voynich skeleton were run with the code below while it was being written. The first generator strength was too weak to show anything; the strength was then set once from the pilot's published narrow-third size (0.31 bits). The control bootstrap was changed from a page bootstrap to page half-sampling after the pilot showed that duplicated pages inflate plug-in MI (bias up to +0.03 bits on a null generator). The verdict rule below was fixed after these pilots and before any Voynich run.
- No round-97 statistic of Voynich glyph dependence (in any bin, at D or at B) has been computed.

## Data

- Records: `common97.build()`. Round 81 line alignment (aligner trained without spaces, 90 pages, 1,241 lines), in-line junctions S (certain space), U (uncertain, comma), D (ZL drawing gap) with the last unit of the word before and the first unit of the word after (round 81 / round 70 units); P units (second-last, second) where the word has them. Break records B: last unit of line n, first unit of line n+1, same paragraph (round 51 `breaks()` on corpus 10b), both aligned to image pieces.
- **Distance x (in median piece widths of the line):**
  - S: text-free width around the junction: the run of columns in the line's body zone (cy ± 0.6 x-height) without text ink. Text ink = connected components above the line's round-22 ink threshold in a window cy ± 3 x-heights, excluding components taller than 3 x-heights or wider than 5 piece widths (drawing). Width 0 (ink in the junction column) is dropped.
  - D: drawing-anchored text-free width: the drawing component crossing the body zone nearest the aligned junction (within 3 piece widths), widened to the text-free run around it. D junctions with no such component are dropped from the primary D set (135 of 242 kept).
  - B: facing-edge Euclidean distance between the last glyph box of line n and the first glyph box of line n+1 (primary: the physical separation of the two glyphs). Secondary: centre-to-centre line pitch (lower bound).
  - U junctions are not used for the curve (uncertain spaces; reported descriptively).
- **Kerning control and page fixed effects:** x is adjusted by an additive model x = mu + page + left glyph + right glyph fitted on S by backfitting (`adjust()`); xa = x − effects is used for binning and for D and B (unseen glyphs: effect 0).

## Measure

G = plug-in mutual information (bits) between left and right unit over a set of junctions (round 70 / 86 G). Excess = G − mean of a within-page permutation null (right units permuted within page inside the set). P (second-last vs second unit) reported for the curve and targets, not used for the verdict. Full-data z: 1,000 permutations, page null; bifolium null (ZL3b quire.bifolium, `lib78.bifolium_map`) as secondary.

Uncertainty: page half-sampling (1,000 replicates for the Voynich, 100 for controls; half the pages without replacement, 20 permutations per replicate null). Each quantity's sd = sd(half) / √2 around the full-data value (200 permutations); one-sided normal p.

## The curve and the targets

- In-line S junctions are cut into **five equal-count bins** of xa: E1 (narrowest) to E5 (widest), excess per bin.
- **F** = mean of E4 and E5 (far in-line level). **Decay** = E1 − F.
- **M1 curve** y = c + a·exp(−x/λ), a ≥ 0, λ on a log grid 0.1 to 1.0 piece widths, (a, c) by least squares on the five bin points (x = mean xa of the bin). Prediction at a target = mean of the curve over the target's distances. A linear fit (clipped at 0) and the flat E5 carry-forward are reported, not used.
- **D_free**: D junctions against one distance-matched in-line reference each (same page, nearest xa; fallback same section × Currier cell; without replacement): excess(D) − excess(matched).
- **B_free**: excess(B) − F.

## Tests and verdict (Voynich)

Holm family of four one-sided tests: decay (E1 > F), far (F > 0), D_free (D below its matched references), B_free (B below F).

Per target T in {D, B}:
- **ON** (distance suffices): far not significant (Holm p ≥ 0.05) and decay significant. In-line dependence is gone by the widest in-line gaps, so null dependence at longer distances needs no unit.
- **BELOW** (unit closure): far significant, T_free significant (Holm), and either a plateau (point F ≥ 0.5·E2) or T below the M1 prediction (raw p < 0.05).
- **BELOW-WIDEST**: far and T_free significant but neither plateau nor M1 support (below the far in-line level; extrapolation open). Counts as inconclusive for the closure verdict.
- **INCONCLUSIVE**: anything else.

Closure verdict: **UNIT** if D and B are both BELOW; **DISTANCE** if both ON; **MIXED** if one BELOW and one ON; otherwise **INCONCLUSIVE**. A target whose control gates fail is "inconclusive (instrument)" and the closure verdict is then given for the other target only, labelled as partial.

## Controls (30 seeds each, `972_controls.py`; same skeleton: pages, junction types, distances)

- **DIST** (positive for the distance reading): Voynich left units kept; the right unit is drawn with probability π(x) = exp(−x/0.5) from Q(·|left), else from a within-page permutation of right units. Q is the pooled in-line S pair table tempered to 0.40 bits of plug-in MI (strength only; which pairs attract follows the pooled pairs). Same law at breaks and drawing gaps at their own distance.
- **UNIT** (positive for closure; the "closed-line generator"): π(x) = 0.5 + 0.5·exp(−x/0.4) inside lines; π = 0 at breaks and drawing gaps.
- **PROSE** (positive for carry-over): Bede (`latin_bede`, natural), Pliny (`pliny_la`) and the German herbarium (`herbarium_de`) laid word by word on the imaged Voynich lines (same word counts, page order, running across breaks and gaps; random start). Last letter / first letter at the same junctions, which keep the Voynich distances. Prose dependence does not depend on the ink gap, so breaks and gaps must not read below.
- **SHUF** (negative): Voynich pairs with in-line S distances permuted within page.
- **DREL** (negative): the real D junctions removed and the same number of ordinary S junctions (same pages where possible) relabelled D with their own widths.

Gates (a target's reading is used only if all of its gates pass):
- G1 DIST: the target reads ON in ≥ 80% of seeds.
- G2 UNIT: the target reads BELOW in ≥ 80% of seeds.
- G3 PROSE: the target reads neither BELOW nor BELOW-WIDEST in ≥ 80% of seeds, in at least 2 of 3 texts.
- G4 SHUF: decay significant (Holm) in ≤ 10% of seeds (both targets).
- G5 DREL: D reads BELOW or BELOW-WIDEST in ≤ 10% of seeds (D only).

**Control pilot with the final code (30 seeds, before this file was merged; the official control run repeats it with the same seeds after merge, plus SHUF and DREL which use Voynich pairs and were not run):**

| control | D reads | B reads |
|---|---|---|
| DIST | ON 27, INCONCLUSIVE 3 | ON 27, BELOW 1, INCONCLUSIVE 2 |
| UNIT | BELOW 9, INCONCLUSIVE 21 | BELOW 30 |
| Bede | INCONCLUSIVE 30 | INCONCLUSIVE 29, BELOW 1 |
| Pliny | INCONCLUSIVE 30 | INCONCLUSIVE 30 |
| herbarium | INCONCLUSIVE 29, BELOW 1 | INCONCLUSIVE 25, BELOW 5 |

So the B instrument passes G1 to G3 (90%, 100%, 97% / 100% / 83%) and the D instrument fails G2 (30%): 135 drawing-gap junctions are too few to show a planted floor. **D is therefore expected to be inconclusive (instrument)**; its numbers (primary and secondary 6, all 242 D) are reported but the closure verdict will rest on B unless G2 for D passes in the official run.

## Secondary analyses (reported, not in the verdict)

1. Round-81 owner span as the distance (pilot's measure) for S and D (all 242 D).
2. Anchored S only (round 81 anchoring) for the curve.
3. Undecorated junctions (round 86 filter: next word starting y/s/d/t or previous ending m/g dropped) for the curve and targets.
4. Raw-gap bins with a collider-aware null (right glyph permuted within page and its kerning effect swapped into the gap before binning).
5. B at line pitch (M1 prediction at the pitch distance).
6. All 242 D against F (D_all − F).
7. Bifolium null for every full-data z; P measure.
8. Pilot replication: terciles of raw round-81 gaps, anchored S.

## Outputs

`results97/voynich.json`, `results97/controls.json`, `results97/verdict.json`, `results97/tables.md`, `results97/decay.png` (bin excess with intervals against mean distance, M1 curve, D and B placed at their distances; log distance axis). Report `scripts97/REPORT97_CLOSURE_DISTANCE.md`: verdict first, controls, figure, limits, no meanings. K42 / C1 / C1b wording updated from the verdict; `hypotheses/scoreboard.py` rerun.
