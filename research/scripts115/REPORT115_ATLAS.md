> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 115: Symbol Atlas, usage explorer, ink-based transcription

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger]

The plan and acceptance checks are in `scripts115/PLAN115_ATLAS.md`, committed before any output (7bcc5cc6). The goal issue is #447. This round is descriptive and geometric. It makes no decipherment claim and assigns no meaning.

## Verdict

1. **Atlas: done.**
   - 141 types cover 100% of the 123 glyph types in corpus 10b and all 90 @-codes (ZL3b text and comments, corpus 10b, font v3).
   - Every one of round 112's 131,960 located instances sits in exactly one type.
   - Usage tables and the compare-two null pass their controls.
2. **Ink transcription: built.** It reads all 3,462 mapped lines on 171 pages. As a location-plus-type reading of the ink it is **weak**:
   - **CER vs ZL on held-out pages:** 0.162 [0.119, 0.218] (385 lines, 27 pages). The round 108 reader alone scores 0.167 [0.120, 0.228], so fusing in the ink adds no measurable gain.
   - **By-eye gold set (320 glyphs, design-weighted to the book):** only **33%** of the ink reading's glyph boxes hold one whole glyph. Where they do, the type is right **63%** of the time, against ZL's 64% on the same glyphs. So about **21%** of the ink reading's glyphs are the right glyph in the right box.
   - **Agreement:** a blind second pass (100 items) agreed on "one glyph vs not" for 79 of 100 items, but the kappa over full labels is only 0.11. The second reviewer called 95 of 100 "not one glyph".
3. **Missed symbols: one class of flags is usable.**
   - **Strong spots** (orphan ink outside every ZL glyph window, which the reader also read as a glyph): **96 book-wide**, by-eye precision **0.79 [0.52, 0.92]** (11 of 14). That is about **75 spots of ink no transcription unit window covers**.
   - **The other classes are mostly noise:**

     | Class | By-eye precision |
     |---|---|
     | orphan ink alone (2,830) | 0.09 [0.03, 0.22] |
     | reader-only glyphs (3,670) | 0.07 [0.02, 0.22] |
     | extra ink inside a unit (2,732) | 0.25 [0.10, 0.50] |
     | all non-r flags together (94 judged) | 0.21 [0.14, 0.31] |

   - **The reverse flag**, a ZL unit whose window holds no glyph ink (2,434): precision 0.65 [0.41, 0.83]. Most of these are windows placed on drawings, folds or the binding, which is a localisation error, not a ZL error.
4. **The cause is the same as round 112's.** The windows come from a forced alignment to ZL. About two thirds of them do not frame one glyph. So the machine reading cannot yet stand as "the book as the ink says". It stands as a navigable candidate layer, labelled "Ink reading (machine, unconfirmed)". Every low-confidence glyph is queued for the project owner's eye ("Which symbol is this?"). The fix (glyph segmentation from the ink, not from ZL) is the next step.

## 1. Atlas coverage (A1, A2)

`results115/atlas_coverage.json`; built by `scripts115/1150_atlas.py`, which asserts both checks.

| | |
|---|---|
| Corpus 10b glyph types (tokenizer units, `voynich_all`) | 123 / 123 covered |
| @-codes (ZL3b text 85, ZL comments or later alternative readings only: @209 @252 @253 @254 @255, corpus 10b, font v3 89) | 90 / 90 covered |
| Atlas types | 141: atomic letters, benches, plume, `?`, 90 @-codes, 17 odd-bench forms (`{c@NNN;h}`), 6 compound corpus units (`qo tch pch dch fch sch`, their instances are the adjacent pairs) |
| Instances | 131,960 / 131,960 in exactly one atomic type |
| Font placeholders (flagged, never merged) | u, w, z, @211, @212, @213, @214 |
| Types with no located instance (corpus or ZL only; labels, rings, comments) | 37, including the plume (round 46's alphabet drops it) and 28 @-codes |
| Rare (≤ 3) / unique (1) | flagged per type in `data115/atlas/index.json` |

**Shape-outlier score:** each instance's 32 × 32 own-ink image (hull-masked; `1151_crops.py`) is compared with its type's median image of flagged-clean instances, as a robust z. It is a sort key for the wall, not a verdict.

**The clean / mess split** uses round 112's flag, with its 0.46 precision warning shown in the tab.

## 2. Usage explorer (A3, A4) and the strongest patterns

**Precomputed tables:** `data115/atlas/usage/<key>.json`, using the definitions in the `1150_atlas.py` docstring. The browser computes pairs and sequences from `data115/atlas/corpus.json`. The workshop agent's vitest reproduces every precomputed single-type table on all 117 usage records.

**Compare-two null (A4):** total-variation distance with a 200-permutation label null.

| Comparison | Table | TV | z |
|---|---|---|---|
| `a` vs `o` (positive control) | word position | 0.241 | 81.5 |
| `a` vs `o` | line position | 0.089 | 26.5 |
| `a` vs `o` | paragraph | 0.016 | 3.0 |
| two random halves of `o` (null control) | each table | | -1.0 / 0.1 / -0.2 |

`results115/usage_patterns.json`.

**Strongest patterns** (`1156_patterns.py`):
- Each glyph's most extreme cell is shown against the own-shuffle null: glyph identities permuted within each page over the same slots, 30 seeds.
- Controls under identical processing: Bede's Latin and Dante.
  - Positive control: Latin word-final `m` comes out at ratio 3.31, z 103, and `s` at 2.45, z 78. The machinery finds known word-position structure.
- Descriptive only.

| Glyph (n) | Strongest cells: ratio obs / exp (z vs own-shuffle) |
|---|---|
| y (17,919) | word-end 4.0 (z 230); line-final 3.9 (z 75) |
| q (5,436) | word-start 4.6 (z 175); never word-middle or word-end |
| n (6,186) | word-end 4.6 (z 138) |
| m (1,071) | line-final 21.7 (z 137); word-end 4.4; last word of line 5.9 |
| e (20,430) | word-middle 1.76 (z 122); almost never at a word edge |
| r (7,599) | word-end 3.5 (z 116) |
| i (11,970) | word-middle 1.78 (z 109) |
| sh (4,534) | word-start 3.3 (z 108) |
| ch (11,087) | word-start 2.6 (z 90) |
| l (10,659) | word-end 2.5 (z 88) |
| p (1,465) | paragraph first line 4.0 (z 63); line-initial 8.5 (z 55) |
| f (429) | paragraph first line 3.8 (z 24) |
| cph (211) | paragraph first line 3.0 (z 17); word-start 2.7 |
| s (2,825) | one-glyph word 14.8 (z 62); line-initial 5.7 (z 47) |
| g (154) | word-end 3.9; last word of line 6.0 (z 22) |
| d (13,215) | line-initial 1.85 (z 23); rarely word-end |
| t (6,085) | line-initial 2.2 (z 19) |

These reproduce known positional regularities of the script (q/ch/sh openers; y/n/r/l/m closers; the p/f/cph paragraph-first-line bias; m and g at line end). They are listed so the explorer's numbers can be checked against them, not as new findings. The full tables, with 8 cells per glyph, are in the JSON.

## 3. Ink-based transcription

**Method** (`1152_ink.py`; the plan's section 3; deviations below):
- **Reader:** round 108 OCR v2 (reader `v1map_v2`, greedy, WIP @ 8da036dd) units are aligned to round 112's ZL ink windows by a monotone DP, using unit cost and x distance.
- **Typing:** each glyph carries the reader's confidence, multiplied by a shape check.
- **Shape check:** a k-nearest-neighbour vote (k = 15) over the 16 × 16 own-ink images of flagged-clean instances from *other pages*.
  - Leave-page-out accuracy against ZL on flagged-clean instances: top-1 0.776, top-3 0.903.
- **Crosswalks:** each glyph carries the aligned ZL, RF1b (folded @152→d, @222→y) and v101 units.
  - The v101 map comes from a hard-EM crosswalk learned from 18,934 ZL/GC2a word pairs (`data115/v101_eva_map.json`; for example 9→y, 1→ch, h→k, e→l, m→in, M→iin).

**Output:** `data115/ink_transcription/`.

| | Glyphs |
|---|---|
| Located by reader + window (match) | 121,373 |
| ZL windows with own ink the reader skipped, typed by shape (ink) | 7,599 |
| Reader-only | 4,794 |
| ZL units dropped (no own ink and not read) | 2,988 |
| Disagreeing with ZL, RF1b and v101 at confidence ≥ 0.5 | 8,891 (3,115 on lines the reader did not train on) |

### T1: CER vs ZL on held-out pages

Lines on the 27 pages with no reader-training line (385 lines); 2,000-page bootstrap.

| Reading | CER (glyphs) | 95% CI | CER (with spaces) |
|---|---|---|---|
| Ink reading | 0.162 | [0.119, 0.218] | 0.161 |
| Round 108 reader alone | 0.167 | [0.120, 0.228] | 0.167 |

On training pages the reader saw ZL, so CER there is not reported.

### T2: by-eye gold set (320 glyphs)

**Design.**
- The sample is stratified by hand × confidence tercile × flagged (seeded), so each stratum is weighted by population / sampled count.
- Glyphs were shown blind, with no reading, on `var/round115/sheets/gold_NN.png` (examples in `results115/examples/`).
- The legend is strict: "one glyph" means the box holds one glyph, mostly whole. Several glyphs, part of a glyph, an empty box, a drawing or a folio number count as "not".
- Labels: `results115/gold_labels.json`. Scores: `results115/gold_eval.json`.

| Estimate | Value |
|---|---|
| Book-wide share of ink-reading boxes holding one glyph (weighted) | **0.33** (not one glyph 0.56, unclear 0.11) |
| Type accuracy where the box holds one glyph (weighted) | **0.63** (ZL 0.64 on the same glyphs) |
| Right glyph in the right box (weighted) | **0.21** |
| Unweighted, the 56 one-glyph items | ink 0.52 [0.39, 0.64]; ZL 0.61 [0.48, 0.72]; RF1b 0.61; v101 0.59 |
| Highest stratum (conf ≥ 0.9, no flag) | 26 / 60 boxes hold one glyph |
| Flag "disagrees with all transcriptions" | ink right 2 / 15 (0.13): these flags are mostly machine errors, not transcription errors |
| Second blind pass (items 1-100, independent agent) | agreement 0.58, kappa 0.11; on "one glyph vs not" 79 / 100 agree (pass 1: 24 one-glyph boxes; pass 2: 5) |

**Calibration.** At conf ≥ 0.9, accuracy is 0.61 (n = 36). At 0.5-0.9 it is 0.31 (n = 16). The confidence ranks glyphs, but is over-confident.

**Most common confusions:** a / o (both ways), s / r, d / r.

**Caveat on blindness.** For items 1-40, the key was printed by mistake *after* their labels had been recorded. The labels were not changed.

### T3: missed-symbol precision (120 spots)

**Design.**
- Sheets `var/round115/sheets/spots_NN.png` show the spot in red and the line's ZL unit windows in blue.
- Readings are hidden; the class is known, because the question for `r` differs.
- Labels: `results115/spot_labels.json`.

| Class (book count) | Judged y / n (u) | Precision [95% CI] |
|---|---|---|
| a1-edge + reader ("strong") (96) | 11 / 3 (1) | **0.79 [0.52, 0.92]** |
| a1-edge, orphan ink alone (2,830) | 3 / 32 | 0.09 [0.03, 0.22] |
| a2, reader-only glyph conf ≥ 0.5 (3,670) | 2 / 27 (1) | 0.07 [0.02, 0.22] |
| a1-excess, extra ink inside a unit window (2,732) | 4 / 12 (4) | 0.25 [0.10, 0.50] |
| all a1/a2 (100 shown, 94 judged) | 20 / 74 (6) | 0.21 [0.14, 0.31] |
| r, ZL unit window with no glyph ink (2,434) | 11 / 6 (3) | 0.65 [0.41, 0.83] |

**Where the confirmed spots sit.**
- 12 of the 20 confirmed a1/a2 spots are at a line end or line start, for example f1r:5, f56r:5, f78r:37, f103r:12, f108r:38 and f112r:22/36.
- 5 are on lines the reader did not train on.

**What a "yes" means.** It means *ink that no ZL unit window covers*. It does not by itself prove that ZL omits a glyph:
- the window layout comes from a forced alignment, which can stop short of the last word;
- each spot needs a look against the ZL line before it is called a missed symbol.

The 96 `strong` spots are the queue for that look; about 75 of them are expected to be real.

### T4: controls for the orphan-ink detector

| Control | Result | Reading |
|---|---|---|
| Shuffle: every cell shifted 1-3 pitch at random | 0.886 orphan clusters per line, against 0.845 with the real layout | Unclaimed ink is not specifically outside the windows. The orphan detector alone carries little signal, which matches its 0.09 precision |
| Planted: 200 random ZL units removed, their strokes released | recall 0.63 (112 of 179 with own ink) | The detector finds most glyph ink that loses its window |

## 4. Dashboard

The workshop part was built on the workshop development branch; its PR and deploy are in the round's PR body.

| Piece | Where |
|---|---|
| Atlas tab | `#/m/voynich/atlas`: type grid with font masters and flags; per type `#/m/voynich/atlas/<key>` with the virtualised Instances wall (Flagged clean / Mess-labelled), Usage and Compare (with the permutation z) |
| Ink layer | text layer `ink115`, "Ink reading (machine, unconfirmed)", in the page view's layer picker. It renders in any scribe's font; per-glyph flags are marked |
| Explore | "Which symbol is this?" (kind `pick`): the 300 lowest-confidence glyphs, answered by tapping the type grid. Answers become `atlas_label` records |

**Feedback.** `scripts115/1157_feedback.py` pulls the answers into `data115/confirmed_labels.json`, and the next `1152_ink.py` run applies them (confirmed > machine). "Doesn't belong" flags go to `data115/atlas_flags.json`.

## Deviations from the plan (all made before the measured outputs they affect)

- **D1, thresholds rescaled.** The plan wrote its ink thresholds (0.15, 0.25, 0.35 pitch) before the own-ink scale was measured. On round 112's own_len scale, `i` has a median of 0.26, so the thresholds became:
  - orphan / keep: 0.2;
  - no-ink: 0.08;
  - cluster height: 0.2 p.

  This was done before any detector output.
- **D2, shape evidence changed.** Median-image prototypes gave top-1 0.34 on a dev check. They were replaced by a leave-page-out kNN, which gave 0.77 on 30 held-out pages, before the book run.
- **D3, reverse flag.** The question shown for `r` spots asks whether the window holds glyph ink.
- **D4, file name.** The feedback script is `1157_feedback.py` (1156 holds the patterns); only that name was changed in the plan's text.
- **D5, no generated control.** Corpus 10b carries no generated corpus, so the pattern controls are Bede's Latin and Dante.

## Limits

- The reader trained on ZL lines of most pages. Only 27 pages (385 lines) are independent.
- The windows are round 112's forced alignment to ZL. A glyph ZL omits has no window, and a misplaced window makes a glyph look missed or inkless. This one fact drives the low gold numbers.
- One reviewer labelled the gold set and the spots, plus a second blind pass on 100 gold items with poor agreement (kappa 0.11). Treat the gold numbers as order-of-magnitude.
- @-codes and rare glyphs have too few clean instances for the shape vote, so they are never predicted by shape.
- v101 is aligned through a learned crosswalk, not a published table.

## Next

- Glyph segmentation from the ink (stroketrace v2 components and junctions) independent of ZL, so the windows stop inheriting ZL's layout.
- A reader trained with cross-validated folds, so that every page has an independent reading.
- The project owner's answers in "Which symbol is this?" become the first confirmed labels.
