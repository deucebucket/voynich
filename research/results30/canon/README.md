# Canonical Voynich glyph set (v2)

**Project request:** root out mistaken duplicates, compare the font against the transliterated letters and the project's additions, and build a cleaned master of each symbol from its best instances. [project hypothesis, see Research Questions in the ledger]

Tool: `tools/glyphs/eva_canon.py` (stages `dedupe masters choose check build`; CPU, about 45 minutes, most of it the check). v1 stays where it was (`results30/voynich_eva.ttf`, `results30/glyphs/`, `results30/parts/`); v2 is in `results30/v2/` (`voynich_eva_v2.ttf` / `.woff2` / `_workshop.ttf`, `glyphs/`, `parts/`, `glyph_table.json`). No meaning is assigned to any glyph.

![v1 vs v2](specimen_v1_v2.png)

## 1. Doubles

Every pair of traced v1 glyphs was compared by shape (aspect-preserving raster, IoU and symmetric chamfer, times a size ratio); 18 pairs reached similarity 0.62 or were named in the task. Recommendation rules (in the tool): same round-35 same-shape group -> merge; odd code that looks like an EVA glyph AND RF1b reads it as that glyph -> merge; round-28 gallows variants -> keep (that is round 28's question); two EVA letters -> keep (the transcription separates them). Sheet: `doubles.png`; data: `doubles.json`.

**Merged in v2 (7 rows, 6 codes):** @216 -> @132, @133 -> @196, @187 -> @138, @192 and @206 -> @243, @150 -> ch. In v2 the merged code keeps its code point and draws its target's shape (status `alias`, `alias_of`, reason in `glyph_table.json` / `glyphs/index.json`); group members' crops are pooled into one master. Every round-35 same-shape group draws one shape in v2, so G7 @201 -> @166 and G8 @175, @210 -> @174 as well (9 aliases in all); G6 (@252/@253) has no traced member and @244 (only close to G4) stays separate.
**Kept (11):** c / o, p / p_mixed, p / p_hook, p / p_flatbar, t / t_hook, t / t_flatbar, f / f_hook, f / f_flatbar, k / t_hook, lig_ckh / lig_cth (different letters; v2 re-traces both, cth two loops, ckh one), @148 / lig_cph (RF1b reads @148 as cph once and @148 once, but the shapes differ: similarity 0.23).

| A | B | similarity | recommendation | reason |
|---|---|---|---|---|
| @132 | @216 | 1.0 | **merge** into at132 | round-35 same-shape group G1a (checked by eye) |
| @133 | @196 | 1.0 | **merge** into at196 | round-35 same-shape group G1b (checked by eye) |
| @138 | @187 | 1.0 | **merge** into at138 | round-35 same-shape group G5 (checked by eye) |
| @206 | @243 | 1.0 | **merge** into at243 | round-35 same-shape group G4 (checked by eye) |
| c | o | 0.734 | **keep** | different EVA letters/ligatures (the transcription separates them) |
| p | p_mixed | 0.671 | **keep** | round-28 gallows variants: whether they are separate signs is round 28's open question |
| t | t_hook | 0.599 | **keep** | round-28 gallows variants: whether they are separate signs is round 28's open question |
| @150 | lig_ch | 0.593 | **merge** into lig_ch | @150 looks like lig_ch (shape 0.59) and RF1b reads it as ch |
| lig_ckh | lig_cth | 0.515 | **keep** | different EVA letters/ligatures (the transcription separates them) |
| f | f_hook | 0.413 | **keep** | round-28 gallows variants: whether they are separate signs is round 28's open question |
| @192 | @206 | 0.408 | **merge** into at243 | round-35 same-shape group G4 (checked by eye) |
| @192 | @243 | 0.408 | **merge** into at243 | round-35 same-shape group G4 (checked by eye) |
| p | p_hook | 0.4 | **keep** | round-28 gallows variants: whether they are separate signs is round 28's open question |
| t | t_flatbar | 0.389 | **keep** | round-28 gallows variants: whether they are separate signs is round 28's open question |
| k | t_hook | 0.373 | **keep** | different EVA letters/ligatures (the transcription separates them) |
| f | f_flatbar | 0.301 | **keep** | round-28 gallows variants: whether they are separate signs is round 28's open question |
| p | p_flatbar | 0.266 | **keep** | round-28 gallows variants: whether they are separate signs is round 28's open question |
| @148 | lig_cph | 0.229 | **keep** | odd code vs EVA glyph; RF1b reads @148 as @148, cph: not merged |

## 2. Masters, exemplars, negatives

Candidates per glyph: round-22 aligned crops (up to 300, full resolution, gallows taken whole), round-28 gallows crops (eye labels first, then the round-28 feature), round-35 odd-glyph boxes (high/medium confidence), f57v ring crops, and the v1 picks; the 10 held-out pages are excluded. Each crop is scored (shape agreement with the v1 glyph 0.55, stroke contrast 0.2, stray ink 0.15, ink cut by the edge 0.1). The top 20-50 (all, if fewer than 20) are registered (translation by correlation, then OpenCV ECC with euclidean motion over scales 0.92-1.08), twice: to the best crop, then to the first majority. **Master** = pixel majority of the registered ink masks. **Exemplar** = the kept crop with the highest IoU to the master. **Negative** = the master as a zero-mean, unit-norm template with a blank margin of 0.3 x-height (`negatives/*.png`, `templates.npz`).

Which shape v2 draws (`v2_choice.json`): the master if at least 20 crops registered with mean IoU >= 0.55; otherwise the best exemplar; the split-gallows pieces (@132, @196), the f57v ring glyphs (@169-@171) and the six gallows variants keep their v1 picks (round-35 boxes cut the tall stems; the ranked exemplars of the variants lost the hook / bar). 17 round-35 single boxes were rejected by eye (neighbouring glyphs or fragments): @130, @139, @146, @149, @151, @159, @167, @168, @175, @177, @178, @183, @184, @193, @195, @199, @207.
Counts: 17 masters, 53 exemplars, 11 v1 picks, 17 rejected. v2 status: {'good': 17, 'untraced': 40, 'derived': 2, 'fair': 57, 'alias': 9, 'poor': 4, 'composite': 1} (untraced 70 -> 40).

**Master quality** (mean / minimum IoU of the kept crops with the master; ECC = mean registration correlation):

| glyph | candidates | kept | IoU mean | IoU min | ECC |
|---|---|---|---|---|---|
| `i` | 300 | 50 | 0.826 | 0.697 | 0.989 |
| `o` | 300 | 50 | 0.813 | 0.731 | 0.983 |
| `e` | 300 | 50 | 0.786 | 0.698 | 0.978 |
| `a` | 300 | 50 | 0.782 | 0.652 | 0.972 |
| `ch` | 300 | 50 | 0.738 | 0.617 | 0.95 |
| `y` | 300 | 50 | 0.718 | 0.553 | 0.947 |
| `d` | 300 | 50 | 0.715 | 0.577 | 0.938 |
| `l` | 300 | 50 | 0.714 | 0.479 | 0.952 |
| `q` | 61 | 20 | 0.684 | 0.552 | 0.928 |
| `r` | 300 | 50 | 0.647 | 0.458 | 0.911 |
| `n` | 300 | 50 | 0.642 | 0.524 | 0.917 |
| `k` | 291 | 50 | 0.638 | 0.533 | 0.893 |
| `t` | 294 | 50 | 0.626 | 0.444 | 0.888 |
| `m` | 146 | 36 | 0.61 | 0.446 | 0.89 |
| `ckh` | 157 | 39 | 0.602 | 0.473 | 0.862 |
| `cth` | 261 | 50 | 0.59 | 0.46 | 0.847 |
| `sh` | 300 | 50 | 0.576 | 0.388 | 0.852 |

## 3. Template check on 10 held-out pages

Pages: f29r, f40r, f44r, f4v, f51v, f52r, f6v, f7v, f81r, f87r (seeded draw from the 90 aligned pages; never used for any master).

**(b) Classification at aligned spots.** 2423 glyph spots (round-22 aligner, 1:1 / 2:1) whose ZL unit has a template. Score = the smaller of template-in-crop and crop-in-template correlation. **Agreement with ZL 37.2%**; null (ZL labels shuffled within page, 30 seeds) 6.9% (sd 0.6%), z = 54.4, ratio 5.42. Top confusions (ZL -> template): o→n 54, ch→e 52, o→@204 48, y→@204 39, ch→o 38, sh→e 35, r→i 32, n→i 31, d→m 31, y→e 28.

| ZL unit | spots | agreement |
|---|---|---|
| `o` | 370 | 45% |
| `y` | 320 | 38% |
| `ch` | 215 | 33% |
| `d` | 206 | 31% |
| `a` | 163 | 37% |
| `k` | 156 | 31% |
| `l` | 156 | 60% |
| `e` | 135 | 46% |
| `i` | 134 | 63% |
| `r` | 134 | 26% |
| `t` | 115 | 30% |
| `sh` | 105 | 12% |
| `n` | 69 | 17% |
| `s` | 55 | 0% |
| `cth` | 28 | 50% |
| `m` | 18 | 39% |
| `ckh` | 14 | 29% |
| `q` | 13 | 54% |

Reading: far above chance but low in absolute terms. Part of the gap is the spots themselves: the round-22 aligner is wrong about one unit in two on these pages (held-out error 0.57, REPORT22), so many "spots" are not the glyph ZL names; part is template competition (e / i / n / @204 win on parts of bigger glyphs, s and sh are seldom recognised). A first run without blank margins and the two-way score gave 27.4%.

**(a) Sliding detection** along every held-out line (threshold 0.55, greedy non-maximum suppression across templates): 4250 detections vs 3930 ZL units; correlation of per-glyph counts r = 0.73. Over-detected: e, i, l, n, @204, @140; under-detected: ch, sh, d, k, t, r, s, cth, ckh, p.

| glyph | detected | ZL count |
|---|---|---|
| `o` | 639 | 683 |
| `y` | 276 | 460 |
| `e` | 840 | 366 |
| `d` | 116 | 298 |
| `ch` | 92 | 290 |
| `a` | 211 | 253 |
| `i` | 825 | 230 |
| `l` | 306 | 212 |
| `k` | 33 | 209 |
| `r` | 55 | 170 |
| `t` | 10 | 142 |
| `sh` | 30 | 139 |
| `q` | 125 | 121 |
| `n` | 171 | 111 |
| `s` | 6 | 84 |
| `cth` | 9 | 49 |
| `p` | 3 | 33 |
| `m` | 60 | 30 |
| `ckh` | 2 | 26 |
| `@140` | 90 | 0 |
| `@154` | 28 | 0 |
| `@185` | 20 | 0 |
| `@204` | 166 | 0 |

**(c) Disagreements.** 523 spots where the best template beats the template of the ZL unit by >= 0.15 (score >= 0.6). RF1b at the same place (unit-aligned line): agrees with ZL in 504, with the template in 0. So none of the flags is supported by the second transcription; they are template or alignment errors, not transcription mistakes. The top 40 are in `flags.png`, all in `flags.json`.

## Limits

- Exemplar glyphs are single crops: real shapes, one scribe, one moment. Masters exist only for the 17 most frequent units.
- The shape score uses the v1 glyph as reference, so v2 crops are chosen to look like v1 where v1 was a median; it removes outliers but cannot fix a v1 shape that was wrong (the @196 case was fixed separately).
- The matched-filter check is a sanity check of the shapes, not a transcription tool: 37% per-spot agreement is not enough to read text.
- Round-35 boxes are eye placements; 17 were rejected here and the rest are used as they are.

## 4. Clipping audit and re-crop of single-crop glyphs (issue #181)

Tool: `tools/glyphs/v2_clipfix.py` (stages `audit sheet fix ba`, then `eva_canon.py build`, then `mark`). 59 v2 glyphs are drawn from one crop; 41 of them are page-image boxes (round-35 boxes and v1 picks), the rest are line-geometry / gallows crops (not fixed boxes) and f57v ring crops. The pipeline keeps only the components centred in the box and seen through box + pad (12 or 30 px). **24 were clipped** (the glyph's own ink, same threshold, runs past that window, or crosses the box edge and runs on >= 4 px), plus @165, which the strict test misses because its descender is faint (flagged by eye, 2026-11-21). Sheet: `clipping_audit.png` (box red, pipeline window blue, own ink green, faint extension orange); data: `clipping_audit.json`.

Fix: re-crop in a window of the box grown by 16 px per side (0.6 x-height), own connected ink kept (plus whatever the old rule kept), per-glyph erase rects only where decided by eye (`OVR` in the tool); same vectorizer as v2 (`clean_patch`, then `eva_canon.py build`). Flagged `recropped: true`, `recrop_box`, `recrop_old_box` in `v2/glyphs/index.json` and `v2/glyph_table.json`; log in `recrop_log.json`; sheet `recrop_before_after.png` (real crop | old v2 | new v2, @165 first). 23 glyphs re-cropped. Left alone: @132 (v2 draws the v1 pick with the tall stem, not the round-35 box recorded as exemplar) and `v` (f57v ring crop: a masked rotated crop, cannot be expanded).

**Ambiguous (10):** @135, @138, @145, @148, @162, @165, @180, @194, @200, @245. Their own ink touches neighbouring glyphs or the next line; the 16 px limit stops the worst of it but a stroke shared with a neighbour cannot be split automatically, so neighbour ink may remain (it did in the old v2 too). @165: descender kept to its end (~y 2790) and cut where it meets the next line's `o`; the long diagonal from the line above is erased above y=2697 only, inside the glyph body the diagonal and the `<` share ink (ownership ambiguous, kept). Convention kept from v2: ink bottom sits on the baseline (so @165's descender hangs from the baseline).

## Foreign strokes (issue #181, the project owner's report on @165 and f4r)

Tools: `tools/glyphs/v2_foreign.py` (`sheet audit ba`), `tools/glyphs/interline_text_pages.py` (`run sheet`), `tools/glyphs/pair_hudd.py` (`ONLY165=1`). Files: `foreign_strokes_audit.json` / `.png`, `foreign_strokes_before_after.png`, `interline_text_pages.json`, `interline_joins.png`, `pair_165_hudd93.json`.

**@165 (f54r line 11 cho@165).** The long diagonal entering from the upper right, and the '<' it ends in, belong to the glyph above: the tail of the y of `oky` (ZL line 10, before the drawing gap). Evidence: one connected component with that y at threshold 12 (strict 20 leaves a faint ~4 px gap near y 2695); a straight 75 px stroke at 44 deg from vertical, collinear with the y's right stroke; 4.6 px wide and darkness 61 against 3.8 px / 36-44 for @165's own strokes (the y: 5.5 px / 51); it ends in a pen-landing blob (the apex of the '<') and a short down-right flick (the lower arm), so both arms of the '<' are the foreign stroke. @165's own small left curl and base bar stay. Re-traced without it (`AT165_FOREIGN` in `v2_clipfix.py`); v2 svg, font and index.json rebuilt, `foreign_stroke_removed: "foreign tail from line above removed"`. New shape: head (ring with a left curl) on a stem, stem ends ~y 2790.

**The stem and the 'o' of line 12 (`,o,` between `air` and `ldam`).** The stem thins from ~8 px to ~2.5 px and fades, then touches the top of the o's ring at its apex (x ~1331, y ~2792): the ink is continuous at low threshold, the pressure is not (the stem is faint, the ring is dark), and there is no dent in the ring where it lands. The o is 29 x 27 px (w/h 1.07, area 481) against a median w/h 0.88, width 21 px, area ~300 for the 20 ring glyphs on lines 10-13 (three others reach 1.04-1.18): wider and heavier than usual, not unique. Readings: ZL `air,o,ldam` and v101/GC `az,o,e8ap` (uncertain spaces both sides), RF1b `airoldam` (no spaces: the o is inside one word), FG `AIR.OE8AK` and CD `OE8AJ` (the o fused to `ldam`). v101 writes @165 as `Q` (`1oQ`) and `dam` on the same line as `8aQ`. Two candidate traces were scored (below): head + stem, and head + stem + foot (stem plus the o ring, one sign over two lines).

**Provenance correction (2026-11-21, `PROVENANCE_165.md`).** The pair scores below compare @165 with Hudd 93 *alone*, as a single-mark lookalike. That was not the project owner's idea. The idea is a **composite** under a trade-book hypothesis: a merchant mark (Hudd 93, a B with a feathered arrow) merged with the Voynich 8 (EVA `d`) turned at an angle. The single-mark numbers stay as they are, but they do not test it. The composite test is preregistered in `PREREG_composite_165.md`, with results in `composite_165/` (branch `exp/165-composite`). Plain alternative still open: v101 codes @165 like the final glyph of `dam` on the same line (issue #376).

**Single-mark pair score vs Hudd 93 (not the project owner's composite idea, see above; exploratory, not preregistered; same round-45 method, 8 orientations, 488 marks, null = 830 letters of 37 scripts).** Rank of Hudd 93 among 488 marks / p_pair (share of null letters at least as close to Hudd 93):

| @165 trace | clean rank / D / p_pair | fast-hand rank / D / p_pair |
|---|---|---|
| with the diagonal (old v2) | 58 / 0.975 / 0.64 | 87 / 1.036 / 0.58 |
| diagonal partly erased (the earlier "without", rank 3) | 3 / 0.529 / 0.032 | 96 / 0.826 / 0.29 |
| corrected head + stem (new v2) | 29 / 0.806 / 0.34 | 115 / 1.005 / 0.53 |
| corrected head + stem + foot | 45 / 1.061 / 0.76 | 161 / 1.552 / 0.94 |

Positive control (Hudd 93 warped and rotated) ranks 1 in both runs. The earlier rank 3 came from a ragged partial erasure that left part of the diagonal; with the foreign stroke removed cleanly @165 vs Hudd 93 is rank 29 (clean) and 115 (fast-hand), p_pair 0.34 / 0.53: no match above chance, with or without the foot loop.

**Composite test: [Hudd mark] + [rotated EVA d] vs @165 (the project owner's idea; exploratory, preregistered in `PREREG_composite_165.md` with amendment 1 and deviations 1-2; issues #181, #183; review 3 PR #379).** Tools `tools/glyphs/composite_165.py`, `tools/glyphs/composite_165_traces.py`; numbers `composite_165/composite_165.json`, `composite_165/traces.json`, per-search tables `composite_165/work/`; image `composite_165/best_93_d_vs_165.png`. For each of the 488 marks: v2 `d` drawn with the mark's pen, rotated 0-355 deg (step 5), scaled 0.5-1.5 x the mark, moved on a 7 x 7 offset grid, the whole in 8 orientations (141,120 composites per mark); vectorised skeleton-chamfer proxy, then the 20 best scored with the round-45 D, clean and fast-hand. The project owner picked the pair by eye after looking, so nothing here can confirm it.

- **Positive control failed:** a planted composite (random mark + d, off-grid parameters, mild warp) put its mark in the top 5 in 6 of 15 plants (clean) and 5 of 15 (fast-hand); the gate was 24 of 30, and the control was stopped once that could not be reached (deviation 1). Planted ranks ran from 1 to 214. With this much freedom (rotation, scale, offset, orientation) the round-45 metric cannot pick out the right mark. **By the preregistered rule the test is uninformative.** Everything below is descriptive.
- **Hudd 93 + d, rank among 488 marks (clean / fast-hand):** head + stem (the v2 glyph) **33 / 22** (D 0.611 / 0.263; best marks Hudd 161 0.331 / Hudd 418 0.111); head + stem + foot 72 / 274; old trace with the partial diagonal (reference only, contains foreign ink) 38 / 224. The single-mark ranks for the same traces were 30 / 105, 45 / 161 and 3 / 96.
- **Null (a), 830 letters of 37 scripts in place of the mark:** letters + d fit @165 better than marks + d (median D 0.49 vs 1.05 clean, 0.41 vs 0.59 fast-hand). Hudd 93's p_a = 0.81 clean, 0.11 fast-hand (foot trace 0.74 / 0.82, partial-diagonal 0.92 / 0.88).
- **Null (b), Hudd 93 + a random v2 glyph instead of d (30 glyphs; Hudd 93 only, deviation 2):** p_b = 0.77 clean (23 of 30 glyphs fit at least as well, best `i`), 0.26 fast-hand (7 of 30, best @134). The 8 does not help Hudd 93 more than other Voynich glyphs.
- **Null (c), is @165 special among the 23 single-example glyphs?** Best composite of any mark: @165 is 5th of 23 clean and 1st fast-hand. Hudd 93's rank for @165 against its rank for each of the 22 others: 3rd of 23 clean (33 vs mean 134), 1st fast-hand (22 vs mean 279, z -3.2). So, in fast-hand, @165 is the single-example glyph that mark + d composites reproduce best, and Hudd 93 + d does better on @165 than on any other. But the same is true of letters + d, and of Hudd 93 + other glyphs. The special condition (amendment 1) holds for head + stem fast-hand only, fails clean, and fails for the foot trace.
- **Reading:** conditions met per mode (control, top 5%, p_a, p_b, special): head + stem clean 0 of 5; fast-hand 2 of 5 (top 5% and special). Head + stem + foot: 0 of 4 in both modes. **Not closer than chance, and uninformative because the positive control failed.** In the best Hudd 93 + d composite the mark is turned on its side (the arrow becomes the stem, the B becomes the head) and the 8 hangs at the foot.
- **Plain alternative (review 3; issue #376, not tested here):** v101 gives @165 the same code as the final glyph of `dam` on the same line, and @165 ends an ordinary word (`cho` + @165). An embellished ordinary final glyph has not been ruled out. That test comes before any trade-book reading of this one sign.

**f4r reference case.** the project owner's screenshot: the two-legged gallows (EVA t) of f4r line 11 word 1 `qotchoiin`, under `odal` of line 10. The tail runs from the last glyph of `odal` down-left into the gallows' right loop: at threshold 20 the e-like glyph and its tail are one component down to y ~1376 and the gallows a separate one (joined at 15); tail 3.8 px / darkness 28, gallows leg 5.7 px / 28. ZL, RF1b, FG, CD and GC/v101 all read an ordinary t; none treats it as a variant. v2 `t` is a registered median of the best 50 of 294 crops (exemplar f22v), so one crop with an extra stroke cannot enter it (per-crop ids are not stored, f4r.11 membership cannot be listed). No glyph change.

**Audit of the 41 image-box single-crop glyphs** (`foreign_strokes_audit.png`, by eye; an automatic Hough screen was tried and dropped: it fired on neighbouring letters everywhere). Clear foreign interline stroke: @165 only (fixed). Own ink reaching into the next / previous line, probably the glyph's own (q-type descender or tall staff), left unchanged: @137, @145, @162, @180. Same-line neighbour letters kept in the box (not an interline stroke, left unchanged): @131, @161, @162, @176, @200.

**How common are interline joins? (partial, rough).** The automatic line geometry of `results22/transcription_auto.json` is wrong on pages with drawings (first attempt: most "joins" were plant outlines), so the census was redone on two text-only pages with own line detection (`interline_text_pages.py`; f1r failed the line detector, f66r and f76r ran): f66r 7 joins in 23 consecutive line pairs (30 per 100), f76r 47 in 42 (112 per 100). By eye on the sheet most are descending stems and tails (q / gallows-type descenders, y / l / r tails) touching a letter of the next line; diagonal 5 / 25 and near-vertical 2 / 22 by principal axis. So an accidental contact between lines is common on a cramped page and not rare: it does not by itself separate @165's join from an accident. The loop test (does a stem end in a closed loop on the next line) fired on neighbouring letters in every tile and was dropped, so the number of "vertical stem ending in a loop on the next line" cases book-wide, and the readings at both ends per case, are NOT produced here; two pages are not the book.
